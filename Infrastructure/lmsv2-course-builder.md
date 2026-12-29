# LMS v2 Course Builder (DEV 2026-12-23, UAT 2026-12-24, PROD 2026-12-25)

Admin UI `admin.<env>.pluginlive.com/v2/course-builder` (sidebar "LMS courses") → admin-react-v2 BFF `/v2/api/course-builder/*`
(PluginLive admins only) → admin-node `/lms/course-builder/*` (`LMS_COURSE_API_URL`, `LMS_COURSE_BUILDER_KEY`) → lmsv2-node
`/course/builder/*` (`x-course-builder-key` = `COURSE_BUILDER_KEY`, `x-admin-id`). Learners: lmsv2 `/lms/learn/:id` (same course page
as old courses). PRD: pl-uat-public-docs/prds/PRD-course-builder-backend.html.

| Env | Route admin-node → lmsv2-node | Code |
|---|---|---|
| DEV | `http://172.17.0.1:8246` (`lmsv2-node-internal.conf`) | Development |
| UAT | `http://172.17.0.1:8240` (`location /course/builder/` in `/etc/nginx/sites-available/lmsv2-node-compat.conf`) | lmsv2-node e1b7f9d (2026-12-25), admin-node c2a3bf6, admin-react-v2 974cee9 (2026-12-25), lmsv2 6c6a846c3 (2026-12-25), corporate-node 334e95ae (2026-12-25), corporate-react-v2 8d04ae81 (2026-12-25) |

- DB: schema `course` (draft/release jsonb, topics, enrollments, topic_progress, jobs, legacy_map) — DB-Scripts
  `LMS v2 Course Builder/20261223T115449Z__course_schema.sql`. Only `service_role` touches it.
- AI tasks on the env gateway, key `lmsv2-node-<env>`: `pl/course-build` (gemini-3.8-flash → 3.5-flash, 170 s), `pl/course-draft`
  (3.5-flash → gpt-5.4-mini), `pl/course-quiz` / `-task` / `-chat` (3.8-flash → gpt-6-luna), `pl/tts-azure`. UAT registered
  2026-12-24 (policy backup `policy-backups/tasks-20261224T175007Z.json`), normal + forced fallback verified for all 5.
- ATS Assign training lists builder courses as type `course` (corporate `training_assignments` check allows `course`,
  DB-Scripts `ATS LMS Training Assignment/20261224T085512Z`). Copies of old courses (`migrated_from_group_id`) are excluded.
- Old courses: `scripts/course-migrate.js list|dry-run|migrate|verify|switch|unswitch|rollback`. UAT 2026-12-24: all 39 module
  groups copied + verified exact (topics, learners, progress), **none switched** — learners stay on the old course until
  `switch --group <id>` (one at a time, on request only). Reports `~/lmsv2-db-merge/reports/course-migrate-*.txt` on UAT.
- **PROD 2026-12-28:** the builder list was empty because old courses had never been copied. 37 of 38 module groups copied with
  learners + progress and verified exact ("Banking Testing" is an empty draft, not copied); **none switched**. The PROD image has
  no `scripts/`, so it ran `courseMigrationService` through `node -` in the lmsv2-node pod (`~/lmsv2-db-merge/course-copy-prod.js`).
- **Gotcha, copied tasks:** a copied Workspace task holds only `task.legacy.packId`, which `isGenerated` (admin-react-v2
  `builderData.ts`) counts as unwritten, so opening the course in the builder auto-writes a new AI task over the copy's link to the
  original. PROD: Client Relationship Associate (20 tasks), Wealth Management Trainee — Private Banking (14). Old courses unaffected.
  **Fixed on DEV 2026-12-28** (admin-react-v2 49c64d1; UAT 2026-12-29 f884c63; PROD pending): `isCopied` / `pregenWork` leave copied tasks alone, and the
  block and Publish dialog say they are copied. Publish stays blocked for them (server `TASK_NOT_WRITTEN`) on purpose: the new
  course player can't run `task.legacy`, it only shows the topic as a page. Each one needs a new task before publishing.
- admin-react-v2 on UAT got `src/lib/jev/adminGate.ts` (shared admin gate) and `AuthProfile.admin_role_id/is_active` without the
  Oli assistant; the design-round commit also made the floating bulk bar a pill (assessment detail, talent search).

## Assistant chat (`POST …/ai/chat`, task `pl/course-chat`) — DEV + UAT 2026-12-25
- Limits: `message`, each `history[].text` and build `instructions` up to **50,000 chars** (were 4,000 — one long earlier
  message made every later send fail with `body/history/N/text must NOT have more than 4000 characters`). Reply cut at
  50,000. The builder sends the last 20 messages; the prompt keeps the last 10. Body limit 8 MB.
- One proposed change per answer: `topic`, `chapter` (whole existing chapter), `chapter_overview`, `course_overview`,
  `course_title`, or `none`. The chat **cannot add a new chapter** — use + Add, then ask it to fill the chapter.
- Gotcha: on a whole-chapter request gemini answers `target: "chapter"` but leaves `chapter` empty (fills a blank `topic`)
  → `off-shape: chapter change malformed` → "Something went wrong" (3/3 on UAT 2026-12-25). Now lmsv2-node makes a second
  `pl/course-chat` call with the chapter schema as root (`chapterChatMessages`, same shape as Build with assistant), so a
  chapter request = 2 AI calls, ~15–25 s (deadline 90 s each, admin-node relay 200 s). Commits: Development 42d13bf, UAT 77ac2c6.
- Composer: the message box grows with its text (`field-sizing: content`, 56 → 132 px field, composer 126 → ~202 px) then
  scrolls inside; browsers without field-sizing keep the 56 px scrolling box. admin-react-v2 Development 4e2cadd + 5c331d3, UAT 8e0a068.

## Quizzes and Workspace tasks pre-generate — DEV + UAT 2026-12-25
- No click per topic: after a build, and whenever a course is opened, the builder (admin-react-v2
  `course-builder/_hooks/usePregenerate.ts`) writes every quiz with no questions and every task not generated for its mode,
  3 calls at a time, through the same endpoints as the editors (`ai/quiz`; `ai/task-brief` then `ai/task`). Results go
  through the normal edit/autosave and only into a block that is still empty (the trainer's edits win). Status line
  "Writing quizzes and tasks… n of N" above the preview.
- Quizzes get **10 questions** (at least 10; built quiz topics now default to count 10, was 5 — lmsv2-node `toItem`).
- Network drop / 5xx retried twice (3 s, 9 s); 429 (daily allowance, 200/admin) and 4xx are not. Each block tried once per
  visit; a failure leaves the manual generate button. Runs only while the builder is open (leaving stops it; the rest is
  filled on next open). Cost ≈ 1 AI call per quiz + 2 per task.
- Commits: admin-react-v2 Development 3215dbe + dec9db6 + ed29acf (UAT bd71415, 9efe709, 2d2cc2d); lmsv2-node Development
  1bd3fe0 (UAT 233dec9).
- Testing gotcha: headless Chromium on the DEV box aborts requests with `net::ERR_NETWORK_CHANGED` whenever containers churn
  veth interfaces (12-25: jr-n8n stack crash-looping, `getaddrinfo EAI_AGAIN postgres`).

## LMS bug batch #9–#16 — DEV + UAT 2026-12-25 (#13 chapter quiz deferred; PROD pending)
- **Titles (#9)**: lmsv2-node `coursePrompts.js` strips a leading chapter label ("CH 02", "Chapter 3 -", "Module 2.", "Part 1:")
  from chapter titles and a leading "1.2" (repeated too) from sub-chapter titles; titles that only look similar
  ("Chapter 1" alone, "Unit Economics", "10 Ways to Win", "2.5x Growth") are kept.
- **Named titles (#11)**: chat prompts carry `TITLE_RULE` — when the trainer names a title or a new subject, the chapter
  title is exactly that (no old title, no prefix).
- **New chapter draft (#12)**: admin-react-v2 `builderDrafts.ts` drafts a neutral "New chapter" with a generic overview
  (no banking wording, no "Drafted from <file>"); still never empty (designers' rule).
- **Publish with unwritten tasks (#10b)**: Publish dialog lists unwritten Workspace tasks and disables Publish; it warns that
  empty quizzes are written at publish without review. Server: `publishable` throws `422 TASK_NOT_WRITTEN` (up to 3
  titles) for a task section with no scenario/upload in a non-draft chapter.
- **Task results on revisit (#15)**: `GET` learner course returns `attempts[topicId].result` = the best task attempt
  `{score, passed, scores[], feedback, submission, at}`; the player (`LearnTask`) shows "Your results" from it on revisit
  (submission collapsed). Verified on DEV with a temporary attempt row (DEV/UAT have no new-format scored tasks yet).
- **Corporate course index (#14, #16)**: see `ATS/Corporate/trainings-v2.md` "Course index states".

## Google Meet links for live sessions — DEV 2026-12-28, UAT 2026-12-29 (switched OFF on both; PROD pending)
- **Now, on DEV and UAT:** the four `GOOGLE_MEET_*` settings are not set, so no real link can be made and trainers paste one. On DEV (2026-12-29, admin-react-v2 48f5d40) the Generate button always shows and a click says links can’t be generated yet; on UAT the button is hidden. Before this release Generate made up a random link that did not work; any event saved with one needs a real link and a publish.
- **When switched on:** an admin clicks **Connect Google** once per environment (popup), then **Generate** creates a Meet space owned by that account. `accessType: OPEN`, so anyone with the link joins without waiting. A space has no date: moving a session keeps its link.
- **Flow:** admin v2 `/api/course-builder/google/*` → admin-node `/lms/course-builder/google/*` → lmsv2-node `/course/builder/google/{status,start,complete,meet-link}` (`app/services/courseMeetService.js`). Google returns to `/v2/api/course-builder/google/callback`, which hands the code to `/v2/google-connected`. The state is encrypted, tied to the admin who started, and lasts 10 minutes.
- **Storage:** `course.google_connection` (one row, refresh token encrypted with AES-256-GCM). Applied on the old DEV on 2026-12-28; **UAT and PROD pending** (DB-Scripts e51e6ec). It must exist before the settings are added.
- **To switch on:** run the table script; enable the Google Meet API and create a new client secret in the `pluginalex` project (the old secret was on the hacked DEV server); register `https://admin.<env>/v2/api/course-builder/google/callback`; set `GOOGLE_MEET_CLIENT_ID`, `_CLIENT_SECRET`, `_REDIRECT_URI` and `_TOKEN_KEY` (`openssl rand -base64 32`, one per environment) on lmsv2-node and restart it.
