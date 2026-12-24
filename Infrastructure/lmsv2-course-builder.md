# LMS v2 Course Builder (DEV 2026-12-23, UAT 2026-12-24, PROD pending)

Admin UI `admin.<env>.pluginlive.com/v2/course-builder` (sidebar "LMS courses") → admin-react-v2 BFF `/v2/api/course-builder/*`
(PluginLive admins only) → admin-node `/lms/course-builder/*` (`LMS_COURSE_API_URL`, `LMS_COURSE_BUILDER_KEY`) → lmsv2-node
`/course/builder/*` (`x-course-builder-key` = `COURSE_BUILDER_KEY`, `x-admin-id`). Learners: lmsv2 `/lms/learn/:id` (same course page
as old courses). PRD: pl-uat-public-docs/prds/PRD-course-builder-backend.html.

| Env | Route admin-node → lmsv2-node | Code |
|---|---|---|
| DEV | `http://172.17.0.1:8246` (`lmsv2-node-internal.conf`) | Development |
| UAT | `http://172.17.0.1:8240` (`location /course/builder/` in `/etc/nginx/sites-available/lmsv2-node-compat.conf`) | lmsv2-node 126eca1, admin-node c2a3bf6, admin-react-v2 bfb156f, lmsv2 c1ba3c729, corporate-node 0632424a, corporate-react-v2 058129c9 |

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
