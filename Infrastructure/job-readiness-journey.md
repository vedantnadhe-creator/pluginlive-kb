# Job Readiness Journey in the College ATS (DEV, 2026-12)

The journey engine is Prakash's app (repo `prakashchinnadurai1408/Job-readiness-Journey`). PluginLive runs the
JD tests (Role-Based) and AI interviews (AI Interview v2); LMS V1 runs the learning plans; the college ATS shows
the outcome. **DEV only so far; UAT and PROD are not deployed.** The LMS V1-only POC is a separate thing, see
[banking-job-readiness-journey-poc.md](banking-job-readiness-journey-poc.md).

## Test accounts — rule (2026-12-16)

Use **only** these people for Job Readiness test data, on every environment:

| Role | Person | Address pattern |
|---|---|---|
| Student | Shanmugaprabha | `prabha+…@pluginlive.com` |
| Student | Sailesh | `sailesh+…@pluginlive.com` |
| TPO | Prakash | `prakash.chinnadurai@pluginlive.com` |

**Never** use Prabhakar (`prabhakar.morajkar+…`), Likkesh (`likkesh0+…`) or any `@icanio.com` address — not in
logins, enrol lists, seed data, scripts or docs. The earlier DEV test set (campus "Ruled College for the Students
UAT ENV") used those addresses; its journey logins were deactivated, its ATS readiness rows deleted, and its
LMS V1 college switched off on 2026-12-16.

DEV test college now: PluginLive campus `c06a2239-8201-4802-bc52-dc524b6ef6d8` ("Sailesh college of arts"),
students `prabha+0001tsudnetu9@pluginlive.com` and `sailesh+0222201@pluginlive.com`, TPO Prakash. Logins are on
the DEV box in `/data/jrj-app/logins-c06a2239.txt` (owner-only). Enrol with
`enrol_campus.py <campus_id> <tpo_email> --only <email1,email2>` so other people's students are never added.

Known gap: `sailesh+0222201` has mobile 9080814197, which already belongs to Sailesh's own LMS V1 learner
`sailesh@pluginlive.com`; the bridge (correctly) refuses to link a second account to that mobile, so his LMS V1
learning link needs a decision (another test student or mobile).

## DEV map

| Piece | Where |
|---|---|
| Journey app | `https://institute.dev.pluginlive.com/journey/` (nginx `location /journey/` → docker project `jrj-dev`, 127.0.0.1:8101); env `/data/jrj-app/.env` |
| Institute menu | `institute-react` side menu **Job Readiness** → `/journey/` |
| Adapter | `admin-node` scheduler job `job_readiness_sync` (`assessment.cron_config`; `settings.campusIds` = test college) |
| College ATS | `student.job_readiness` (+ role map), Job Ready badge/filter, Rule Engine criterion, recommendations |
| LMS V1 | edge function `jr-lms-bridge` (link learner, assign plan modules, one-time sign-in, progress incl. mock interviews) |
| AI | LiteLLM tasks `pl/jr-*`, key alias `job-readiness-journey-dev` |
