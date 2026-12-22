# Job Readiness Journey in the College ATS (DEV, 2026-12)

The journey engine is Prakash's app (repo `prakashchinnadurai1408/Job-readiness-Journey`). PluginLive runs the
JD tests (Role-Based) and AI interviews (AI Interview v2); LMS V1 runs the learning plans; the college ATS shows
the outcome. **Fully live on DEV. On UAT (2026-12-22) the code and DB are live but switched off; PROD is not deployed.** The LMS V1-only POC is a separate thing, see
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

## UAT state (2026-12-22)

| Piece | State |
|---|---|
| Code | cherry-picked (holds left out): admin-node 3fff8dd, student-node 69c9e7f4, institute-node e865ba6, institute-react 49234bdf, student-react 01ba9070, bankingjobreadiness ffa9ed18b — all deployed |
| DB | `20261215T115200Z__job_readiness_college_ats.sql` applied; `job_readiness_sync` cron row seeded **OFF** (`campusIds` empty) |
| Institute menu | **left out on UAT** (commit 5781ea5e): `/journey/` has no app on UAT yet, so the menu would lead nowhere. Cherry-pick it when the journey app is up there |
| LMS bridge | deployed, but `JR_LMS_BRIDGE_SECRET` is not set, so it refuses every call (fails closed) |
| Still needed to switch on | journey app service + nginx `/journey/`, LiteLLM `pl/jr-*` tasks + UAT key, bridge secret, LMS practice/mock modules, approved Sales/QA sets (UAT has none), then set `campusIds` and `is_enabled=true` |

## Interview scoring note

AI Interview v2 areas marked *not assessed* are not scored 0: the adapter (`admin-node`
`app/helpers/jobReadinessScores.js`) gives them the weighted average of the assessed areas, which equals
re-spreading the BRD weights over the assessed areas. An interview with nothing assessed scores 0.
(admin-node d17f729, LIVE DEV 2026-12-21.)
