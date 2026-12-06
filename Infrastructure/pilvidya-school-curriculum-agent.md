# PilVidya (aividya) — School curriculum agent

The platform's shared state-board catalogue and the school-specific textbook workflow are available on Aividya UAT.

## Publish the shared Regular Curriculum

Platform admins open **Curriculum Governance → Regular Curriculum**. Choose a state and class to inspect textbooks, ordered chapter headings and edition evidence. The table shows each state's classes, school years and mediums, and each book's year and part. **Publish reviewed curriculum** publishes the entire reviewed 17-state catalogue in one transaction (see [board sources](pilvidya-board-curriculum-sources.md)). [Open Curriculum Governance on UAT](https://pilvidya.uat.pluginlive.com/admin#curriculum-governance)

On 2 December 2026 the admin publication approved 377 textbooks and 3,198 chapter headings for 2026–27. Existing and new state-board schools inherit the relevant chapters by state, class and subject. A school's own published, verified textbook for the same state, year, class and subject takes precedence. School principals can continue to manage their own books through Curriculum Setup. [Coverage by board](pilvidya-board-curriculum-sources.md#state-board-coverage-on-uat)

The agent actions `regular_state_coverage`, `regular_state_books` and `publish_regular_state_defaults` use platform-admin access. Device-session students read their assigned syllabus with `student_regular_syllabus`. Staff curriculum tools and the learning agents use the same `regular_curriculum_topics` selection rules. Republication preserves existing topic IDs and withdraws editions removed from the reviewed catalogue. The migration is `20261205010000_shared_state_regular_curriculum.sql`.

UAT verification on 2 December matched every published chapter to the reviewed catalogue, including its state, class, subject, medium, title, chapter order and edition evidence. A Maharashtra Class 10 student and teacher both opened the same mathematics chapter. Karnataka Class 10 displayed the missing-syllabus message on arrival. Temporary new schools in all seven states inherited the correct board defaults. [Curriculum release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/cd6938ad84f1bb910954452c3f6178a486468e97) · [Student screen fix](https://github.com/PluginLive-Technologies/eduspeak-india/commit/6c488f79444339c2dbed1a1c62fd355a92ec3d78)

## Teacher curriculum mapping and lesson subjects

In the teacher portal, **Curriculum → Map NEP defaults** adds defaults for the teacher's school, selected board, class and subject. The global auto-mapping action checks for a platform administrator on the server.

State Board generation takes the state from the teacher's school. When an approved source is missing, the teacher can save an unpublished draft labelled **Awaiting approved source**. **Retry failed topics** reruns the topics that failed. **Retry verification** checks a saved draft without regenerating it. In **Create Lesson**, the subject list follows the selected board and class, including Science for State Board Classes 6–8. [UAT application release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/456db2105d55477421eb555b49563e7468123bc3)

## What it does
**School Operations → Curriculum Setup** (principal of the school, or a platform admin for the school picked in School Operations;
teachers do not see it — server check `can_manage_school_curriculum(school_id)`):
1. Add the approved textbook: board (CBSE/ICSE/State + state code/IB), academic year (`2026-27`), class (NEP 2020 stage shown:
   Foundational 1–2, Preparatory 3–5, Middle 6–8, Secondary 9–12), medium, subject (subject ids already used for that board/class),
   title, authors, publisher, edition, ISBN, licence (private to the school unless "openly licensed"). PDF ≤ 50 MB, stored at
   `pilvidya/curriculum-books/<school>/<sha256>.pdf`.
2. **Duplicate check (book):** same file hash, or same title + edition + class + subject + medium + year → existing book returned.
3. **Read:** page text via unpdf. Scanned PDFs (< 100 chars/page) and **legacy Indic fonts** (text not in the medium's script, e.g.
   Kruti Dev Hindi NCERT) are read by the AI from page images (PDF slices).
4. **Draft** (one bounded step per request, client loops `step`): ≤ 10 pages / 18k chars per call → chapters, topics, subtopics,
   learning outcomes, cited pages, one verbatim quote. Contents page → `toc`.
5. **Self-repair:** chapters in the contents with no topics are re-read once (pages found by the chapter title). Topics filed under a
   chapter number the contents lack but titled like a contents chapter are moved there (Gemini read "Aged (above 59 years)" as ch. 59).
6. **Hallucination checks:** quote must be on a cited page (±1, deterministic; missing = error, blocks publish; reworded = warning);
   a **second AI from another provider** checks every doubtful topic + 8 sampled ones, batched so each topic travels with its pages
   (unsupported = error, or warning if the exact quote was found); coverage vs contents.
7. **Duplicate check (topics):** same topic in two chapters; already published from another textbook for the same scope.
8. **Review:** chapters/topics with pages, quote, issues, "show pages" (page text); edit a title, hold a topic back. Publish is
   blocked while any non-held topic has an error.
9. **Publish** (`publish_school_curriculum_build`, atomic): one `curriculum_topics` row per topic/subtopic with `textbook_*`,
   `academic_year`, `medium`, `nep_stage`, `learning_outcomes`, `build_id`; rows matching the previous version are updated in place
   (ids/progress kept, `locked` rows keep their text), others removed **unless in use** (progress, Robo assignments, portion plan,
   lessons). One published version per school + board + class + subject + medium; older ones archived.
10. **Delete / regenerate:** draft → deleted; published → unpublish (archived, in-use topics kept); regenerate = new version with a
    diff (added/removed/changed); leader edits carried over. A book with a published version cannot be deleted.
11. **Students/teachers:** a subject published from the school's textbook replaces the global topics (and generated lessons/videos
    for other topics) of that subject for that school (`preferSchoolCurriculum`).

## Data
`school_textbooks`, `school_curriculum_builds`, `school_curriculum_build_items` — read for the school's staff
(`ops_school_access` / `can_manage_school_curriculum`), no client writes (edge function with service role after the check).
Migration `supabase/migrations/20261201010000_school_curriculum_agent.sql`; DB-Scripts `EduSpeak Postgres Migration/…__pilvidya_school_curriculum_agent.sql`.

## AI (LiteLLM gateway only)
`pl/school-curriculum-extract` gemini-2.5-flash (thinking off) → gpt-6-luna, 45 s; `pl/school-curriculum-verify` gpt-5.4-mini →
gemini-2.5-flash, 40 s; key `aividya-app`. Calls go through the public UAT gateway path (≈60 s cut), hence one step per request.
Observed: 2–9 s per call; 76-page book drafted in ~90 s, 176-page book in ~95 s of calls.

## Checks
- Rules: `frontend/src/test/schoolCurriculumChecks.test.ts` (12 tests).
- AI harness without DB: `~/pilvidya-checks/curriculum-agent/harness.ts` (`INJECT=1` fabricated topic → `not_in_book`; `--fallback`).
  NCERT Class 6 Science (EN, 176 p): 16/16 chapters, 102 topics, 0 errors. Hindi NCERT (legacy font) read as images.
- UAT E2E: `e2e.mjs` (16 checks: duplicate, teacher refused, read, draft, edit/hold, publish, regenerate diff, edit kept, delete
  draft, book delete blocked) and `ui.cjs` (7 checks incl. student view) on PilVidya Test School A, NCERT Class 9 "Contemporary
  India" (QA-E2E edition) — left published there as sample data. NCERT's site TLS-fails from DEV/UAT; archive.org copies used.
- Variability: regenerating gives different topic granularity run to run — review the diff before publishing.
- Medium: students get their section's (or own) medium edition since 2026-12-06. Not yet: NCF competency codes.
- Board-wide (global) topics and their official sources: [pilvidya-board-curriculum-sources.md](pilvidya-board-curriculum-sources.md).

## Book sources and "school book wins" (`349ff5aa`, live on UAT 2026-11-17)

- **Sources** (Curriculum Setup → "Upload a file (PDF or EPUB)" or "From a link or website"):
  - **PDF or EPUB file**, at most 50 MB. EPUB is read with the platform's `DecompressionStream`, so there is no new dependency. Each spine section becomes one "page", and EPUB books are never treated as scanned.
  - **Link**, through the agent action `fetch_link { url }` in `_shared/book-sources.ts`.
    - A PDF or EPUB link is stored privately as `curriculum-books/<school>/<sha256>.<pdf|epub>` and then goes through `register_book` / `read_book` as an upload does.
    - A web-page link returns the PDF and EPUB links found on the page (up to 60) for the principal to pick from.
    - Sites that render with JavaScript or put a captcha in front of downloads (for example TN SCERT) return no links. The message tells the user to download the book and upload the file.
  - **Link safety**:
    - only http(s); ports 80 or 443; no credentials;
    - single-label and `.local`/`.internal` hosts are refused, as are hosts resolving to private, loopback, link-local, CGNAT or metadata addresses (checked with `Deno.resolveDns`);
    - every redirect is checked again, at most 4;
    - 50 MB and 60 s limits.
    - Known gap: DNS rebinding between the check and the fetch (a `ponytail` comment in the code).
  - **NCERT links do not fetch on UAT.** ncert.nic.in does not send the Let's Encrypt YE1 intermediate, and the edge runtime has neither `Deno.createHttpClient` nor `DENO_CERT` (both tried, then reverted). That doesn't matter much: NCERT books are already global topics.
- **A school's published book replaces the other topics of that subject everywhere.** `preferSchoolCurriculum` (`lib/teacherCurriculum.ts`) keeps only the rows with a `build_id` for that subject, dropping the global rows and the generic state-language rows. It is applied in My Curriculum, the teacher screens, Ask AI, Robo Teacher, Robo Classes and AI Topic Lessons.
- **UAT checks**:
  - `~/pilvidya-checks/curriculum-agent/sources-e2e.mjs`: CISCE PDF link, CBSE page listing, Standard Ebooks EPUB (64 sections), 5 internal addresses refused, teacher refused, test books deleted. 13/13.
  - `ui-sources.cjs`: 6/6.
  - vitest `bookSources.test.ts`: 8 tests.

## DIKSHA textbook source (`2c0bfae4`, live on UAT 2026-12-06; replaced Google Books)

- **Discovery.** Curriculum Setup's third source is **Search DIKSHA (NCERT / state boards)**. Action `search_diksha { board, state_code, class_level, medium, subject?, query? }` searches DIKSHA's public `content/v1/search`:
  - Filters: Digital Textbook, Live; CBSE → boards CBSE + NCERT; state → `State (<name>)`, including states outside the reviewed catalogue (e.g. Odisha); class; medium (Odia matches both Odia and Oriya); subject.
  - If nothing matches with the subject, it retries without it.
  - "All textbooks" bundles are dropped.
  - A school-year label in the title beats DIKSHA's year field.
  - ICSE and IB return 422, because DIKSHA has no such books.
- **Import.** `fetch_diksha_book { content_id }` reads `course/v1/hierarchy` and takes each chapter's textbook PDF. It handles three layouts: per-chapter eTextbook units (AP, NCERT), a whole-book eTextbook unit (Odisha), or PDFs placed directly in chapters (Punjab). Only `*.diksha.gov.in` files are accepted. Chapters download one at a time (up to 40 chapters, 50 MB in total, the same limit as uploads) and are joined with pdf-lib into one private school file. The result returns suggested title, publisher, medium (mapped to app labels), class and school year, then continues `register_book` → `read_book` → review → publish. Helpers live in `_shared/diksha.ts`, tested in `diksha.test.ts`.
- **Permissions.** Only a principal or platform admin working in that school can search or import (`can_manage_school_curriculum`).
- **LLM Config.** `GOOGLE_BOOKS_API_KEY` was removed; `admin-set-secret` now rejects that name. The panel shows **DIKSHA textbook catalogue**, which needs no key. `DIKSHA_API_BASE_URL` (default `https://diksha.gov.in/api`) can be set only by a platform admin (`ADMIN_ONLY_NAMES`), so a school cannot point the server at another host. Schools can press **Test**, which runs an NCERT Class 6 search on the stored address. Old Google Books secret rows are left unused in `app_secrets`.
- **UAT checks, 2026-12-06:**
  - `~/pilvidya-checks/diksha-medium/live.mjs`: 21/21 passed. CBSE, Odisha and AP searches; a 12-chapter NCERT import (20 MB, 260 pages) registered, read and deleted; LLM Config test and admin-only guard; section and student medium; Tamil Nadu medium; 2027-28 fallback.
  - `ui.cjs`: 10/10 passed. School setup Medium column and per-student medium, DIKSHA results in the browser, LLM Config at 390 px, no page errors. School leaders open School Operations in "focused view"; Curriculum Setup appears after **Show all operations**.

## End-to-end curriculum journey (`84f1aec7`, UAT 2026-11-17)

- **Journey run in Test School A:**
  - The principal added the CBSE AI (417) Class 10 Facilitator Handbook by link. Draft: 48 topics in 6 chapters, published 287 rows.
  - The teacher sees Class 10 AI in Robo Classes, Portion Tracker, Teach Mode and Worksheets, and assigned a Robo class.
  - The student sees the subject in My Curriculum (47 topics), Robo Teacher (assignment, class started, tutor replied), Ask AI and AI Topic Lessons.
- **Kit:** `~/pilvidya-checks/curriculum-journey/`: `principal.cjs`, `publish.cjs`, `teacher.cjs`, `student.cjs`, `subjects.cjs`. The "[QA-JOURNEY]" book and one Robo assignment are left in School A as sample data.
- **Fixed:**
  - The Curriculum Setup Subject list now shows the board's subjects for the class (subject matrix) plus the global subjects and this school's own. Before, it showed only subjects that already had topics, including other schools' rows, so new subjects such as AI could not be chosen.
  - Robo subject names come from one shared map (`_shared/robo/coach.ts`: ai = "Artificial Intelligence", ctai, computer, informatics…). Before, Robo showed and prompted "Ai".
  - Each generation step is retried twice (3 s, 8 s) before the screen asks for Continue (`stepWithRetry` in `lib/schoolCurriculum.ts`).
- **Not covered yet:** finishing the full seven-stage Robo class with its assessment, and the teacher's Results view after it.
