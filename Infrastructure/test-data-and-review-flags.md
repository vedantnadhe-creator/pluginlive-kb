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

## Hiding test data (scope decided 2026-12-23)
Test data (`is_test`) is hidden **only** in the admin **Ask OLI natural-language search** (FDN Talent Search) and
**admin analytics**. Every other screen shows it as before: Roles v2, forms, apply, invites, TPO, admin lists and the
platform's other searches/pickers.
- Viewer check: `admin.can_see_test_user(user_id)` matches `user_management.users.login_email` (or
  `admin.admin_users.user_email`) against `admin.test_viewers` (QA + Jev only; the `@pluginlive.com` rule
  was added and then removed on 2026-12-23).
- Ask OLI: FDN `POST /api/talent/search` takes header `X-Viewer-Id` (FDN 36b0043); admin-node sends the JWT user id
  (92f43fa). Live on DEV and UAT (2026-12-23); not on PROD (Ask OLI itself is not on PROD yet). DEV admin-node
  still runs another branch, so on DEV Ask OLI hides test data from testers too until 92f43fa is deployed there.
- 2026-12-23 extra campus rule (`campus_name`, note "any campus with the word test/testing"):
  `^(?!.*(test pilots?|testing skills)).*\mtest(ing)?\M` — any college named test/testing, except the two real
  colleges AIR FORCE TEST PILOTS SCHOOL and Automated Drivers Training Testing Skills Institute. Applied with
  `backfill.sql`: DEV 15 campuses/45 students, UAT 17 campuses/47 students; PROD pending (would flag
  icanio test institute, 54 students). Undo: kit `undo_20261223.sql -v since=<time in dev|uat/applied_20261223.txt>`.
- Known gap: a student at a real college whose *past* education is at a test college ("Demo College – UAT",
  "Demo Assessment") is not flagged (DEV 5, UAT 1). Junk masters (NA/nil/"-") still show; retiring them is pending.
- Analytics: not built yet.
- Roles v2 applicant hiding (corporate-node) was live 12-22 and has been **reverted** on all environments:
  DEV baf59d3c, UAT 916fa49b, PROD v2-release 09d1e2a6.
