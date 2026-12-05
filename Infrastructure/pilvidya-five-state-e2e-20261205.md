# Aividya / PilVidya — 5-state E2E at school scale (UAT, 2026-12-05)

A full end-to-end run with a realistic volume: **5 State Board schools** (Tamil Nadu, Kerala,
Maharashtra, Karnataka, Andhra Pradesh), **500 students** (100 per school, 10 per class 1–10),
**10 teachers** (2 per school), **5 principals**, **500 parents** (one per student). Everything was
created through the real admin UI and the functions it calls; every check signs in as the real user.

Kit: `~/pilvidya-checks/e2e5/` on the DEV box.

| File | What it does |
|---|---|
| `onboard.cjs` | Admin → School onboarding wizard (details → plan 120 seats ₹1,20,000/yr → billing → principal), 2 teachers via `admin-create-teacher`, 100 students per school via **Admin → Bulk student upload** (CSV with parent mobile) + login slips. Idempotent per school. |
| `transactions.cjs [TN KL …]` | Per school, as principal/teacher/student/parent through REST/RPC: academic year + terms, Class 1–10 A, students placed, subject teachers, attendance, homework (set → due → submit → roster → mark), exam (create → marks → lock → publish → report-card arithmetic), fees (structure → 10 invoices → payments → defaulters), teacher assessment (create → assign to class → student loads/submits → server score), subscription seats, RBAC (cross-role and cross-school). `PROMOTE=1` also runs Year-end promotion on AP. |
| `crawl.cjs`, `run-crawls.sh jobs*.tsv` | Real sign-in, then every sidebar menu: crash text, error messages, page errors, failed `/sb` calls, redirects. 4 in parallel. |
| `parent-areas.cjs <mobile> <label>` | Parent app (five areas × every tab). |
| `billing.cjs` | Admin billing: GST invoice from a plan, part + full payment, overpayment refusal. |
| `dump.cjs` | Text + screenshot + chart count of given pages for one user (dashboard/calculation checks). |
| `summarize.py` | One line per log: passed/total + first failures. |
| `data.json` | School ids, principal/teacher logins, student login slips (UAT test data only). |

Test identities: schools `E2E5 <State> State School`; principals `e2e5.<tn|kl|mh|ka|ap>.principal@example.com`,
teachers `e2e5.<code>.t1|t2@example.com` (password in `data.json`); students `6099000001–6099000500`,
parents `6098000001–6098000500`. AP has been promoted to 2027-28 (current year there).

## Results

Deployed to UAT 2026-12-05 as `8b645fc4` on `feat/indian-language-programmes` (fix branch
`fix/e2e-5-state-schools`, fast-forward). Final numbers (latest run of every check): **1,153 / 1,155**;
the 2 misses were 502s while edge functions restarted (both pass on re-check). Final transaction
regression after deploy: 148/148 (TN, KL, MH, KA); AP promotion 119/119 in its run.

All 5 schools pass the transaction suite after the fixes below (setup, attendance, homework, exams and
report cards, fees, assessments, promotion, subscription seats, RBAC). Menu crawls: admin, 5 principals,
10 teachers, 10 students (two classes per state), 5 parents (19 areas/tabs each) — clean apart from
transient 502s while edge functions were restarted for deploys.

Calculations verified on screen against the entered data: report cards (totals, %, grade, rank),
teacher My Class (attendance %, exam %), school Fees summary, parent Latest result, admin MRR /
plans / students, GST invoice (IGST inter-state, CGST+SGST intra-state).

## Defects found and fixed

| # | Defect | Fix |
|---|---|---|
| 1 | Principal **Insights** and **Student Success** failed for a 100-student school: one `in.(…)` filter with every student id. PostgREST echoes the query in `Content-Location`; the 4 KB header overflowed nginx's 4 KB proxy buffer → 502 (HTTP/2 reset past ~200 ids). | Gateway (`~/eduspeak-sb/gateway.conf`) and host nginx (`/etc/nginx/sites-available/pilvidya-uat.conf`, `/sb/`) got `proxy_buffer_size 32k`, `proxy_buffers 8 32k`, `large_client_header_buffers 4 32k`. Code: `frontend/src/lib/batchedIn.ts` (50 ids per request) in Insights + attendance register; student-success-agent consent/roster lookups batched. |
| 2 | **Assign assessments** never worked: `teacher-assign-assessment` selected `teacher_profiles.class_level` (no such column) → "Teacher profile not found" for every teacher. | Column removed from the select; lookup errors logged. |
| 3 | Assigning to a class crashed: `due_at` referenced but `dueAt` defined. | Fixed. |
| 4 | `/student/assigned-assessments` loaded and submitted through the teacher-only function (always failed) and scored answers in the browser. | Route redirects to `/student/assessments` (server-scored `assessment-attempt`); page deleted. |
| 5 | School **Fees** summary: part-payments ignored (₹37,500 paid / ₹87,500 overdue instead of ₹42,500 / ₹82,500). | `FeesPanel` uses the shared `feeTotals` (already used by parent/student views). |
| 6 | Parent **Latest result** stayed "Not yet" after a marked teacher assessment and a published report card. | `parent-daily-digest` merges completed assessments and published exam report cards into the results list. |
| 7 | New parents could not sign in on UAT (no SMS key). | UAT config only: test parent numbers added to `PARENT_DEMO_OTP_MOBILES` (functions-secrets.env); the functions container must be **recreated** (`docker compose up -d --force-recreate functions`), a restart does not reload env files. |

Observations, not changed: copied classes for the next year carry no class teacher / subject teachers
(principal re-assigns each year); `school_move_students` on another school's student returns 0 moved
(no error); Student 360 "Tests taken" counts practice tests only.
