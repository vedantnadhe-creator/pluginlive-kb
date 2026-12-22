# Test data (`is_test`) and unreviewed masters (`is_review`)

Status: **DEV + UAT + PROD 2026-12-22 (PROD: 21,535 test students, 39 colleges, 39 institutes, 6 corporates, 6,741 typed masters in review; undo `prod/undo_prod.sql`, backup `admin.backup_test_review_flags_20261222`).** Data is flagged only. No screen hides anything yet; that is
the next step (read layers), see "Not done yet".

## What the flags mean

| Flag | On | Meaning | Who sees the row |
|---|---|---|---|
| `is_test` | `student.students`, `institute.institutes_campuses`, `institute.institutes`, `corporate.corporates` | Demo, QA or internal data. Never deleted (QA logs in with it). | Only people in `admin.test_viewers` (planned) |
| `is_review` (+ `review_reason`, `review_source`, `reviewed_at`, `reviewed_by`) | campuses, institutes, degrees, streams, specialisations, specialisation_master, skills, universities, `student.company_master` | Master row not proven yet, e.g. created from a student's typed answer | The student who typed it; hidden from pickers and filters for everyone else until an admin reviews it, then shown (planned) |

`institutes.status` is a different thing: the onboarding state (0 = "Verification Pending", 1 = onboarded).
Old default tiers are **not** `is_review` (that would hide ~76k colleges from filters); tiers get their own evidence.

## Rules live in tables, not code

- `admin.test_data_rules (kind, pattern)`: what counts as test data. Kinds: `email`, `name`, `campus_name`,
  `corporate_name` (case-insensitive regex) and `campus_id`, `corporate_id` (exact). Shipped rules: `@pluginlive.com` /
  `@plugin.com` (all internal staff accounts are test), `@icanio.com`, `@example.*` / `@test.*`, mailinator/yopmail,
  `test…` emails, "test / testing / dummy / demo" names, demo / "don't use" / "testing college" / PluginLive college
  names, demo / test / sample / PluginLive / icanio corporates.
- `admin.test_viewers (pattern, kind)`: who may see test data. `qa`: `sailesh` and `prabha` `@pluginlive.com`
  (+ `+tag` logins). `jev`: every account in `~/jev-qa/.env` (seeded per env). A viewer's own accounts are test data too.
  Prabhakar and `@icanio.com` accounts are test data but not viewers.
- Functions: `admin.is_test_value(kind, value)`, `admin.is_test_email(email)`, `admin.can_see_test(email)`.

Add a rule or a viewer = insert one row; no deploy.

## Kept true for new data (triggers, sticky: only ever set true)

- Student: test name, test campus, or test email on `student_personal_profile.primary_email` -> `is_test`.
- Campus / corporate: test name or listed id -> `is_test`; a campus turning test takes its students with it.
- Degree / stream / specialisation_master created with `student_id` (typed by a student) -> `is_review`, source `student_typed`.
- Clearing a flag is a manual admin action. Campuses, skills, universities and companies have no creator column, so
  typed rows there are not auto-flagged yet.

## Counts

| Env | Students flagged | Colleges | Corporates | Typed masters in review |
|---|---|---|---|---|
| DEV | 31,565 / 34,334 | 58 | 5 | 145 |
| UAT | 26,848 / 47,218 | 89 | 15 | 1,218 (206 active: degrees 106, streams 78, specs 22) |

Tester-owned colleges with ordinary names (e.g. "Sailesh college of arts", the Job Readiness QA college) are added as
`campus_id` rules per env after review. "All its students are test" does **not** prove a college is a tester's (seeded
dummy students fill real colleges on DEV), so that list is report-only.

## Scripts

- Schema: DB-Scripts `Master Data Cleanup/20261222T110600Z__is_test_is_review_flags.sql` (idempotent).
- Kit `~/scripts/test_review_flags_20261222/` on the DEV box: `backfill.sql` (one transaction, backup table
  `admin.backup_test_review_flags_20261222`), `revert.sql` (clears exactly the backed-up rows), `seed_jev_viewers.sh`,
  `<env>/seed_rules.sql`, `candidates.sql` (report). Run order in its README.

## Not done yet

1. PROD: done 2026-12-22 (run as plproduction through the pl-v2-app tunnel). Corporate rule no longer matches pluginlive/icanio (real PROD corporates); trigger functions are SECURITY DEFINER.
2. Read layers hide `is_test` for non-viewers and `is_review` for everyone but the owner: admin-node, corporate-node,
   institute-node, search-service `search_engine` matviews / `*_master_view`, FDN Talent Search + analytics.
3. Admin review queue (approve / merge / reject with who + why).

## Hiding test data (live)
Login tokens carry only the user id, so services ask `admin.can_see_test_user(user_id)`. It matches
`user_management.users.login_email` (`users.email` is encrypted for portal users) or `admin.admin_users.user_email`
against `admin.test_viewers`, and is SECURITY DEFINER. It is live on DEV, UAT and PROD (2026-12-22).

| Surface | Rule | DEV | UAT | PROD |
|---|---|---|---|---|
| Roles v2 (corporate-node): applicant list, counts, facets, role cards, dashboard funnel, activity feed | `helpers/testData.js` `visibleApplicantSql(m)` leaves out `student.students.is_test` applicants unless the role's company is `is_test` or the signed-in user (auditContext actor id, checked against `^[0-9A-Za-z-]{1,64}$`) is a tester | a2e08de5 | 19c51a44f | v2-release 2fcf17c0 |
| Ask OLI / Talent Search (FDN `POST /api/talent/search`) | header `X-Viewer-Id`; no header means test students are hidden | 36b0043 | — | — (no PROD caller) |
| admin-node `/meta-dashboard/talent-search` | sends the JWT user id as `X-Viewer-Id` | 92f43fa | — | — |

PROD at release, normal user vs tester: Icanio 329/422, PluginLive 680/693, Core Integra 1/18, IndusInd 4,404/4,407.
On DEV, QA's own companies are not flagged `is_test`, so their roles look empty to anyone who is not a tester.

Not hidden yet: search-service matviews (college/student/company pickers), admin-node student/institute/report
lists, institute-node TPO lists, corporate-node v1 applicant lists and the college picker, the admin company list.
