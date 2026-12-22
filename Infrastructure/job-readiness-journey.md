# Job Readiness Journey in the College ATS (DEV, 2026-12)

The journey engine is Prakash's app (repo `prakashchinnadurai1408/Job-readiness-Journey`). PluginLive runs the
JD tests (Role-Based) and AI interviews (AI Interview v2); LMS V1 runs the learning plans; the college ATS shows
the outcome. **Live on DEV and UAT (UAT 2026-12-22, test college only); PROD is not deployed.** The LMS V1-only POC is a separate thing, see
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

## UAT map (2026-12-22)

| Piece | Where |
|---|---|
| Journey app | `https://institute.uat.pluginlive.com/journey/` → nginx `inst-react.conf` `location /journey/` → docker project `jrj-uat`, **127.0.0.1:8121** (8101 is taken on UAT). Code = journey `main` 2c9abe1 copied to `~/jrj-uat/app` (UAT cannot pull Prakash's repo), image `job-readiness-backend:uat-2c9abe1`. Settings `~/jrj-uat/.env` (600, secrets generated on UAT). Start/stop: `docker compose -p jrj-uat --env-file .env -f app/infra/compose.yaml --profile lms up -d --no-build postgres backend event-worker lms-sync-worker` |
| Journey data | Reference tables copied from DEV (role, role_profile, skill, role_skill, learning_module, assessment_question 184 incl. the 142-item psychometric bank, jd_assessment_def, journey_llm_config, config_threshold — same thresholds as DEV incl. cool-off 0); LMS links rewritten to `banking.uat` |
| Test college | PluginLive campus `c06a2239…` "Sailesh college of arts" (same id on UAT). Enrolled only Shanmugaprabha (`prabha+0001tsudnetu9`) and Sailesh (`sailesh+0222201`, journey mobile 9820000222) + TPO Prakash; logins in `~/jrj-uat/logins-c06a2239.txt` on the UAT box. Script `~/jrj-uat/enrol_campus.py` (run in the journey image, see header) |
| Adapter | admin-node `.env.uat`: `JOURNEY_API_BASE_URL=https://institute.uat.pluginlive.com/journey`, `JOURNEY_WEBHOOK_SECRET` (= journey `WEBHOOK_SECRET`), `JOURNEY_ADMIN_API_TOKEN` (= journey `ADMIN_API_TOKEN`); `SYSTEMJWT` (same token as user-management-node; **required** to assign JD tests — without it every float fails with "ADMIN_BE_BASE_URL and SYSTEMJWT are required"; added 2026-12-22); cron `job_readiness_sync` **ON**, `campusIds` + `jobFeed.campusIds` = test college, `linkBaseUrl` student.uat |
| Code | admin-node 3fff8dd, student-node 69c9e7f4, institute-node e865ba6, institute-react a4403ae0 (incl. menu), student-react 01ba9070, bankingjobreadiness ffa9ed18b; DB script applied |
| LMS V1 | `jr-lms-bridge` deployed; `JR_LMS_BRIDGE_SECRET` in `~/banking-sb/functions-secrets.env` (= journey `LMS_V1_BRIDGE_SECRET`); 5 mock-interview + 5 practice-test modules (same uuid5 ids as DEV); LMS institute "Sailesh college of arts" created |
| AI | UAT gateway task `pl/jr-learning-plan` added (other 5 `pl/jr-*` existed); key alias `job-readiness-journey-uat` ($20, the 6 tasks only; `~/litellm/job_readiness_journey_vkey.txt` on UAT). Normal + forced-fallback call verified |
| Gaps | UAT has **no approved Sales or QA Role-Based sets** (students who pick those wait at the JD step); email/WhatsApp delivery off |

## Interview scoring note

AI Interview v2 areas marked *not assessed* are not scored 0: the adapter (`admin-node`
`app/helpers/jobReadinessScores.js`) gives them the weighted average of the assessed areas, which equals
re-spreading the BRD weights over the assessed areas. An interview with nothing assessed scores 0.
(admin-node d17f729, LIVE DEV 2026-12-21.)
