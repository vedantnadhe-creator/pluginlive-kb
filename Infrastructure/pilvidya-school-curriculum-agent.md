# PilVidya (aividya) — School curriculum agent

The platform's shared state-board catalogue and the school-specific textbook workflow are available on Aividya UAT.

## Publish the shared Regular Curriculum

Platform admins open **Curriculum Governance → Regular Curriculum**. Choose a state and class to inspect textbooks, ordered chapter headings and edition evidence. Search Google Books by state, class, subject and medium for bibliographic references. **Publish reviewed curriculum** publishes the entire reviewed seven-state catalogue in one transaction. [Open Curriculum Governance on UAT](https://pilvidya.uat.pluginlive.com/admin#curriculum-governance)

On 2 December 2026 the admin publication approved 377 textbooks and 3,198 chapter headings for 2026–27. Existing and new state-board schools inherit the relevant chapters by state, class and subject. A school's own published, verified textbook for the same state, year, class and subject takes precedence. School principals can continue to manage their own books through Curriculum Setup. [Coverage by board](pilvidya-board-curriculum-sources.md#state-board-coverage-on-uat)

The agent actions `regular_state_coverage`, `regular_state_books`, `search_state_google_books` and `publish_regular_state_defaults` use platform-admin access. Device-session students read their assigned syllabus with `student_regular_syllabus`. Staff curriculum tools and the learning agents use the same `regular_curriculum_topics` selection rules. Republication preserves existing topic IDs and withdraws editions removed from the reviewed catalogue. The migration is `20261205010000_shared_state_regular_curriculum.sql`.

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
- Not yet: per-medium student filter, NCF competency codes.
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

## Google Books academic-source connector (`76d983fa`, live on UAT 2026-11-30)

- **Credential:** `GOOGLE_BOOKS_API_KEY` is a non-LLM source credential, not a direct model key. It appears in the shared **LLM API Keys, Secret Keys & Base URLs** panel on both Platform Admin → LLM and System Config and School LLM Config. The platform admin sets the global default; a school can set a masked override. The server resolves school override → global `app_secrets` row → private environment value. The browser never receives the full key. The panel's **Test** action calls the Google Books Volumes search endpoint from the server.
- **Discovery:** Curriculum Setup now has **Search Google Books** alongside Upload and Link. It sends the selected board, class, subject, medium and optional title/author search text to `school-curriculum-agent` action `search_google_books`; only a principal or a platform admin working in that school passes the existing `can_manage_school_curriculum` check.
- **Licensing boundary:** catalogue records can be viewed, but **Use source** is enabled only when Google Books reports both `accessInfo.publicDomain = true` and a direct PDF or EPUB `downloadLink`. Preview-only, paid, and otherwise restricted records remain reference-only; staff must upload an authorised copy or use a publisher link instead. A Google Books key alone is not proof that a school may import a commercial textbook.
- **Import:** `fetch_google_book { volume_id }` retrieves the current volume details and downloads the permitted source server-side through the existing SSRF/file-size checks, stores it privately, and then reuses `register_book` → `read_book` → review → publish. The returned display URL has its query/hash stripped so access tokens or keys are not exposed in the UI.
- **No schema migration:** this uses the existing `app_secrets`, textbook storage and curriculum-agent tables. Focused UAT release checks: frontend lint, 11 existing provider/book-source Vitest checks, production build/route manifest, authenticated endpoint smoke (unauthenticated callers receive 401), and container health.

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
