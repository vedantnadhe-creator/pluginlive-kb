# Job Readiness Journey in the College ATS (DEV, 2026-12)

The journey engine is Prakash's app (repo `prakashchinnadurai1408/Job-readiness-Journey`). PluginLive runs the
JD tests (Role-Based) and AI interviews (AI Interview v2); LMS V1 runs the learning plans; the college ATS shows
the outcome. **Live on DEV and UAT (UAT 2026-12-22; reverted off UAT 2026-12-23; restored on UAT 2026-12-25 with the fixes below, test college only); PROD is not deployed.** The LMS V1-only POC is a separate thing, see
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

Sailesh's journey candidate uses the DEV test mobile **9820000222** (his real 9080814197 belongs to his own LMS V1
learner `sailesh@pluginlive.com`, and the bridge correctly refuses to link two accounts to one mobile); his LMS V1
learner was created by the bridge on 2026-12-21. Use the `98200002xx` series for further test mobiles.

## Learning catalogue (DEV)

Plans are blocked (`insufficient_catalogue_hours`) when a role's pool is below the target (Track A up to 60 h,
pool = `BOTH` modules; Track B up to 80 h, pool = `BOTH` + `B`). Each pilot role therefore has, besides its LMS V1
course modules:

- **Mock interviews – <role>** (30 h, Track B, `metadata.jr_mock_interview_sessions=20`): progress = finished
  Practice Hub AI interviews since the plan start.
- **Practice tests – <role>** (30 h, `BOTH`, `metadata.jr_practice_test_sessions=20`): progress = finished
  Practice Hub AI MCQ tests since the plan start (bridge commit 637be43bd).

Pools on 2026-12-21: Track A 62–67.5 h, Track B 92–97.5 h. Topic completion and topic quizzes also count.

## DEV map

| Piece | Where |
|---|---|
| Journey app | `https://institute.dev.pluginlive.com/journey/` (nginx `location /journey/` → docker project `jrj-dev`, 127.0.0.1:8101); env `/data/jrj-app/.env` |
| Institute menu | `institute-react` side menu **Job Readiness** → `/journey/` |
| Adapter | `admin-node` scheduler job `job_readiness_sync` (`assessment.cron_config`; `settings.campusIds` = test college) |
| College ATS | `student.job_readiness` (+ role map), Job Ready badge/filter, Rule Engine criterion, recommendations |
| LMS V1 | edge function `jr-lms-bridge` in `bankingjobreadiness` `Development` (link learner, assign plan modules, one-time sign-in, progress incl. mock interviews and practice tests); `deploy.sh` syncs it from `~/banking-dev-app` |
| AI | LiteLLM tasks `pl/jr-*`, key alias `job-readiness-journey-dev` |

## JD tests use the whole approved set

The adapter assigns the student the approved Role-Based set itself (MCQ, written, video, coding), not an MCQ-only
copy. `POST /assessment/assignRoleBasedAssessment` waives `generatedQuestions` only for a Job Readiness request
(system account + `jobReadinessSourceSetId` + `JR|<stage_attempt_id>|<seq>` reference); every other caller still
needs questions. The set's own duration applies, and the stage waits for AI grading of written/video/coding before
the score goes back to the journey. Floats made before this change stay MCQ-only. (admin-node 2f3a020, DEV + UAT 2026-12-22.)

## Student flow rules (2026-12-25, DEV + UAT)

- **Behaviour first, from PluginLive.** The journey runs with `EXTERNAL_STAGES=psychometric,jd,interview` on DEV and UAT: PluginLive floats the Behaviour test, the role-based tests and the AI interview; the journey only receives scores.
- **A role-based test for every role.** When the student picks a role (`JD_ASSESSMENT`), the adapter floats an unused approved Role_Based set for it; if the role has none (e.g. a role from the Behaviour report), it **generates a paper on the spot** (`assignRoleBasedAsync`, fresher, the journey role's skills, 14-day window) and emails it. Nobody waits for a set to be approved.
- **One AI interview.** After the role-based test passes, exactly **one** AI Interview v2 is floated; that one score decides the interview gate (the journey creates one interview placeholder, `required = 1` for external stages).
- **Next step within about a minute.** The `job_readiness_sync` cron runs **every minute**, and after any score is sent it re-syncs those journeys 5 s later. The student page shows "Setting up your next step" while a float is pending (`waitingOnSync`, Behaviour / role-based test / AI interview).
- **Pass marks are frozen per attempt.** The gate uses the pass mark in force (global config + the college's `jd_pass` / `int_pass`) when it decides, and stores it in `stage_attempt.config_used`. Lowering a pass mark later does not re-decide closed attempts.
- **Jobs for you.** Once Job Ready (`ROLE_FIT` / `JOB_MATCHING`), the student page shows up to 5 open matched jobs, best first: journey `POST /portal/students/view` → `jobs` (expired / inactive postings hidden) → admin-node `jobs[{id,title,company,location,url,matchPct}]` (only http(s) links pass) → student-react `JobSuggestions` card with **View & apply** (PluginLive roles open in the same tab, outside sites in a new tab). Jobs come from the hourly feed: open `corporate.job_roles` approved for a campus in `settings.jobFeed.campusIds`. The feed sends no skills yet, so matches score on the role title (≈40). No external job sources yet (Adzuna / Jooble planned).

- **Readiness starts with the first role-test score (2026-12-30).** WF-10 no longer runs after Behaviour or role choice, so a Behaviour-only student has no index. Older Behaviour-only snapshots stay until the next score.
- **Behaviour shows competency levels, never % (2026-12-30).** admin-node sends `behaviour.traits[].level` (from `behavior_proficiency_scores`); the student page and the TPO report drawer show it.
- **View report** calls `POST /students/assessments/generatePDFReport` (POST only) and opens the tab inside the click, because the PDF takes about 5 s.
- **No learning plan yet** (`learning: null` in `LEARNING_A/B`): the page says it is being prepared. A plan needs catalogue hours for the role, so UAT has `LMS_V1_COURSE_GENERATION=on` since 2026-12-30 (gateway task `pl/jr-course-content`, granted to `banking-uat-jr-poc`), `jr-lms-bridge` restored (bankingjobreadiness UAT 287c06bc9). The student's college must exist by the same name in LMS V1 `institutes`.

2026-12-30 code: journey c6638d7; admin-node DEV ad247005, UAT b36b15a1; student-react DEV 092ea5ca, UAT 9cc4362f; institute-react DEV 89dacd74, UAT 71e37d65. UAT rollback: image `job-readiness-backend:pre-20261230`, `~/jrj-uat/backups/pre-20261230.dump`.
The new DEV server runs no `lms-sync-worker` and has no `LMS_V1_*` settings: learning plans do not reach LMS V1 there yet.

Code: journey 248c3ee + 905e8d5; admin-node DEV faa012a + da4d8e5, UAT 2ea8ec9; student-react DEV 0c8ba4ad + f5313e8b, UAT b85558cd.

## UAT map (2026-12-22, restored 2026-12-25)

| Piece | Where |
|---|---|
| Journey app | `https://institute.uat.pluginlive.com/journey/` → nginx `inst-react.conf` `location /journey/` → docker project `jrj-uat`, **127.0.0.1:8121** (8101 is taken on UAT). Code = journey `feat/job-readiness-student-portal` **905e8d5** copied to `~/jrj-uat/app` with `git archive` (UAT cannot pull Prakash's repo; previous copy kept in `~/jrj-uat/app-2c9abe1`), image `job-readiness-backend:local` built with `~/bin/uat-build-slot docker compose -p jrj-uat -f app/infra/compose.yaml --env-file .env build backend`; migrations `run --rm backend python -m alembic upgrade head` (at 0013 on 2026-12-25; backup `~/jrj-uat/backups/pre-20261225.dump`). `EXTERNAL_STAGES=psychometric,jd,interview` since 2026-12-25 (was `jd,interview`); `LMS_V1_COURSE_GENERATION` is **on** (since 2026-12-30) and `PORTAL_TEST_ACTIONS` **off** on UAT. The 2026-12-23 revert removed the nginx `/journey/` block and the images; restored 2026-12-25 (nginx backup `inst-react.conf.bak-20261225-pre-jr-restore`). Settings `~/jrj-uat/.env` (600, secrets generated on UAT). Start/stop: `docker compose -p jrj-uat --env-file .env -f app/infra/compose.yaml --profile lms up -d --no-build postgres backend event-worker lms-sync-worker` |
| Journey data | Reference tables copied from DEV (role, role_profile, skill, role_skill, learning_module, assessment_question 184 incl. the 142-item psychometric bank, jd_assessment_def, journey_llm_config, config_threshold — same thresholds as DEV incl. cool-off 0); LMS links rewritten to `banking.uat` |
| Test college | PluginLive campus `c06a2239…` "Sailesh college of arts" (same id on UAT). Enrolled only Shanmugaprabha (`prabha+0001tsudnetu9`) and Sailesh (`sailesh+0222201`, journey mobile 9820000222) + TPO Prakash; logins in `~/jrj-uat/logins-c06a2239.txt` on the UAT box. Script `~/jrj-uat/enrol_campus.py` (run in the journey image, see header) |
| Adapter | admin-node `.env.uat`: `JOURNEY_API_BASE_URL=https://institute.uat.pluginlive.com/journey`, `JOURNEY_WEBHOOK_SECRET` (= journey `WEBHOOK_SECRET`), `JOURNEY_ADMIN_API_TOKEN` (= journey `ADMIN_API_TOKEN`); `SYSTEMJWT` (same token as user-management-node; **required** to assign JD tests — without it every float fails with "ADMIN_BE_BASE_URL and SYSTEMJWT are required"; added 2026-12-22); cron `job_readiness_sync` **ON** (switched off by the 12-23 revert, back on 2026-12-25), feature `JOB_READINESS` on for the test college's institute only, `campusIds` + `jobFeed.campusIds` = test college, `linkBaseUrl` student.uat |
| Code | 2026-12-25 restore: admin-node **2ea8ec9** (all JR files at Development state; JR hunks only in shared files — Development's add-candidates access check, interview model and on-call proctoring are not on UAT), student-react **b85558cd** (student Job Readiness menu + page; the TPO-approval apply message stays reverted). Same day: admin-react **522268fd** (Assign subscription → **Job Readiness** switch per college = feature `JOB_READINESS`; any college can be switched on and the sync picks it up — only the job feed's `jobFeed.campusIds` is still a manual list) and institute-react **2fd2d52d** (college **Job Readiness** page: pass marks, attempts, progress tiles, student journey report drawer; **Students → Add to Job Readiness**; menu shown only when the feature is on). The college ATS extras (Job Ready badge, ATS filter, apply rule, recommendations — institute-react 24018f8d + student-node + institute-node) stay reverted on UAT. Tester guide: `pl-uat-public-docs/docs/job-readiness-uat-tester-guide-20261225.html`. 2026-12-22: admin-node 3fff8dd, student-node 69c9e7f4, institute-node e865ba6, institute-react a4403ae0 (incl. menu), student-react 01ba9070, bankingjobreadiness ffa9ed18b; DB script applied |
| LMS V1 | `jr-lms-bridge` deployed; `JR_LMS_BRIDGE_SECRET` in `~/banking-sb/functions-secrets.env` (= journey `LMS_V1_BRIDGE_SECRET`); 5 mock-interview + 5 practice-test modules (same uuid5 ids as DEV); LMS institute "Sailesh college of arts" created |
| AI | UAT gateway task `pl/jr-learning-plan` added (other 5 `pl/jr-*` existed); key alias `job-readiness-journey-uat` ($20, the 6 tasks only; `~/litellm/job_readiness_journey_vkey.txt` on UAT). Normal + forced-fallback call verified |
| Gaps | UAT has **no approved Sales or QA Role-Based sets** (students who pick those wait at the JD step); email/WhatsApp delivery off |

## Interview scoring note

AI Interview v2 areas marked *not assessed* are not scored 0: the adapter (`admin-node`
`app/helpers/jobReadinessScores.js`) gives them the weighted average of the assessed areas, which equals
re-spreading the BRD weights over the assessed areas. An interview with nothing assessed scores 0.
(admin-node d17f729, LIVE DEV 2026-12-21.)
