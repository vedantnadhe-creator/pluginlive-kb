# LMS v2 Course Builder (DEV 2026-12-23, UAT 2026-12-24, PROD pending)

Admin UI `admin.<env>.pluginlive.com/v2/course-builder` (sidebar "LMS courses") → admin-react-v2 BFF `/v2/api/course-builder/*`
(PluginLive admins only) → admin-node `/lms/course-builder/*` (`LMS_COURSE_API_URL`, `LMS_COURSE_BUILDER_KEY`) → lmsv2-node
`/course/builder/*` (`x-course-builder-key` = `COURSE_BUILDER_KEY`, `x-admin-id`). Learners: lmsv2 `/lms/learn/:id` (same course page
as old courses). PRD: pl-uat-public-docs/prds/PRD-course-builder-backend.html.

| Env | Route admin-node → lmsv2-node | Code |
|---|---|---|
| DEV | `http://172.17.0.1:8246` (`lmsv2-node-internal.conf`) | Development |
| UAT | `http://172.17.0.1:8240` (`location /course/builder/` in `/etc/nginx/sites-available/lmsv2-node-compat.conf`) | lmsv2-node 77ac2c6 (2026-12-25), admin-node c2a3bf6, admin-react-v2 8e0a068 (2026-12-25), lmsv2 c1ba3c729, corporate-node 0632424a, corporate-react-v2 058129c9 |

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
