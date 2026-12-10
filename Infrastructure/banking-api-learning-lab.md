# Banking LMS (LMS v1) — API Learning and Practice

Tech Practice → **API Learning and Practice**: candidates build small FastAPI services against simulated partners and are
graded by running their code. Live on UAT `0705632fb` (10 December 2026), all 17 library labs approved. **Live on PROD v1.1.119** (`ea0031a52`, 10 December 2026) with all 17 labs approved.
On PROD the labs are on for **QualityKiosk and AQM only** (Advanced and Enterprise) since 10 December; the corporate row is off. To open them for everyone: Admin → Plan Menu Access → Applies to: Corporate → tick Advanced and Enterprise. Staff can already open the labs.

## Who can use it
- **The plan decides, for every kind of organisation** (`private.can_use_api_labs` = menu `api_lab` + account active). There is no
  corporate-only rule in the code any more (migration `20261210130000_api_lab_plans_decide`).
- Change it in Admin → Plan Menu Access (`menu_access_overrides`). One row exists: corporate → Advanced and Enterprise (on PROD that row is off; two rows with `institute_id` switch on QualityKiosk and AQM). Colleges have no row,
  so their students have no labs. To give labs to one organisation, add a row for that institute (`institute_id` set, `organization_type` empty).
  A college student then finds the labs under Practice.
- Without the plan there is no menu, the page says the labs are not part of the plan, and they cannot be assigned.
- Staff = admins, and trainers whose `trainers.status` is approved (or who have no trainer row). They can try every lab; their results are not in the report.
- Trainers and admins review and see reports: Trainer → Reports & Insights → API Labs; Admin → API Labs.

## What a candidate sees
1. **Path:** one "Start here / Next / Continue" lab (the first in order not passed), then numbered labs by domain with what each teaches.
2. **Lab:** Learn (lesson with a worked example from another story), Task (brief and endpoints), Submissions, Solution. On the right the
   Python editor (CodeMirror), Steps, Request tester and Console.
3. **Steps:** the visible tests in order; each can be run alone (`test` action with `testKey`). Help on request: nudge → hint → worked example.
4. **Solution:** opens after a pass (60). It writes `api_lab_solution_views`, and from then on `api_lab_save` stores nothing, so the score is final.
5. **Phone:** read only.
6. **Path:** All labs, API developer (labs to build) or API tester (first steps and testing labs). Kept in the browser (`api-lab-role`).

## Labs
Seventeen in the library (140 tests, about 40% hidden). To build: three starters, three Payments, three KYC, and tokens, ownership and roles, two payments
at the same moment, paging, contract first. To test: payments API, failures, access rules.
Source: `scripts/api-lab/labs.py`, `starters.py`, `core_labs.py`, `testing_labs.py`, `lessons.py` (teaching text) → `build_seed.py` → seed migration.
- A lab is `in_review` until a trainer or admin presses **Check the tests** (reference solution must score 100, flawed one
  must not) and **Approve and publish**. They can also send it back with a note or take it offline. Changed content must be checked again.
- **Partner systems as data:** `api_labs.simulator_spec` = `{host: {routes: [{method, path, status, body, cases}]}}`, built by `stub()` in `harness.py`.
  `payment-network` and `kyc-vendor` stay in code because they remember things between calls.

- **Same moment:** a step with `parallel: n` sends the request n times at once; check `count_status`. Calls to partner systems give other requests a turn, so races are real.

## Testing labs (`api_labs.kind = 'testing'`)
The learner writes Python test functions (`def test_x(api, partner):`). They run against the correct API (`api_lab_keys.api_code`) twice and against one copy per
planted fault, in random order; the sandbox is not told which is which. Scenario specs: `{correct: true}`, `{min_tests: n}`, `{mutant: [[text, replacement]]}`.
A fault counts as found when a test fails on it and all tests pass on the correct API. Each text must fit the API exactly once (`plantFault` throws otherwise).
`api_lab_detail` sends no spec for these labs, and the harness removes the source before the learner's tests start. **Explore the API** calls the correct API.

## Assigning labs, comments, and AI explanations
- **Assign** (API Labs → Assign): labs × candidates the person manages whose plan includes API labs, with an optional due date. `api_lab_assign` is all or nothing; assigning again changes the date.
  Candidates get one in-app notification (`student_notifications`, type `api_lab`, opens the lab), and an assigned lab comes first on their path. Done = best score of 60 or more. A lab is late after its due day has ended (IST).
  No email or WhatsApp: the weekly reminder covers modules only.
- **Comments:** Candidates → a name → Read the code. `api_lab_comment` stores a comment (optionally on a line) next to the submission, which itself never changes. The candidate sees it under Submissions.
- **Who may follow whom:** `private.api_lab_follows`: admins everyone, trainers the candidates they manage. Assignable: candidates whose plan includes the labs; never staff.
- **Pilot on UAT (10 to 17 December 2026):** 7 QualityKiosk and 2 AQM candidates have the 3 starter labs, due 17 December. TNS has no accounts on UAT.
- **Explain this failure:** action `explain` of `api-lab` runs one visible test again and asks `pl/banking-api-lab-explain`. The model gets the task, the learner's code and the failure; never the model solution,
  hidden tests or a planted fault. `cleanExplanation` refuses answers that contain code (one retry). 20 per person per day (`api_lab_ai_help`); a failed call does not count. Trainers see how often it was used.

## Labs made by the AI agent
Trainer or admin → API Labs → **Create a lab with AI**, for developers or for testers. `api_lab_draft_start` opens a job; the browser calls the `api-lab-agent` function once per round (at most 4).
Each round: the model writes the whole lab (`pl/banking-api-lab-draft`), `checkDraft` checks the shape, then the correct, flawed and starter programs run against
the tests. Problems go back to the model. A lab that passes is saved `in_review`; a person must approve it. Usually 2–3 rounds, 1–3 minutes. 10 jobs per person per day.
- A trainer's lab has `audience = 'creator'`: only that trainer's candidates see it, and only that trainer and admins can review it. An admin's lab is for everyone.
- **Change this lab** works on AI labs that are not live. **Remove** archives one and keeps its submissions.
- The check proves that code and tests work, not that the banking process is right.

## Grading
`api-lab` edge function → LMS code runner → `harness.py` (learner's app in-process; simulators answer `httpx` calls; no network, no real
waiting). Expected values are checked in `_shared/apiLab.ts`, outside the sandbox. A test that crashes or never runs is a fail.
Score = passed weight / total weight; pass mark 60; best score counts, at once. Values are random per run. Limit: 40 runs in 10 minutes.
Hidden tests show the candidate only category, result and help. Submissions are append-only (trigger).

## Learning hours
Existing tracker (`student_usage_daily`), feature `api_lab`, shown as its own category. Nothing posts hours at session close, so time is
counted once. Time stops after 10 minutes without input, on this screen only.

## Where results show up
| Feature | How |
|---|---|
| SWOT | `learning-swot-report` reads submissions directly (`_shared/apiLabSwot.ts`): one best submission per lab, scored by the tests' skill tags, weight class `practice`. No skill graph needed; approving a lab approves its tags. |
| AI Coach | `withApiLabs` in `_shared/coach-safety.ts` adds tried labs and skill scores to the learner's records |
| My Progress, profile activity | `ApiLabProgress`, `my_api_lab_activity()` |
| BI | `metabase_learning_events`: `api_lab_submission` (score) and `platform_usage:api_lab` (time). No card uses them yet. |
| Download my data | `api_lab_submissions`, own rows only |
| Account deletion | `private.erase_user_data` removes submissions. It repeats up to four times, because tables that point at each other (SWOT events and evidence) were skipped in a single pass. |

## Code runner
Needs `fastapi==0.115.6`, `pydantic==2.10.4`, `httpx==0.28.1`: build `infra/code-runner-api-lab/Dockerfile` on the environment's runner image.

| Env | Runner used by the LMS |
|---|---|
| DEV | `lms-code-runner` `172.17.0.1:9091` (test only; the DEV functions are not wired to it) |
| UAT | `lms-code-runner:api-lab-1` `172.17.0.1:9091`, 1 GB / 1 CPU, own key in `~/banking-sb/functions-secrets.env`. The whole LMS uses it since 9 December; platform assessments stay on `code-runner` `:9090`. Back-out: restore `functions-secrets.env.pre-api-lab` and recreate `functions`. |
| PROD | `banking-sb-code-runner` runs `lms-code-runner:api-lab-1` since v1.1.119, built on the PROD box from `infra/code-runner-api-lab/Dockerfile` on `pl-code-runner:v1.3.0` (not in a registry: rebuild it there if the box is replaced). Set in `/opt/banking-sb/docker-compose.override.yml`. |

After changing `functions-secrets.env`, recreate the functions container; `deploy.sh` only restarts it.
UAT check: 20 runs at the same moment all passed, slowest 10.7 s.

## PROD release notes (v1.1.119)
- Gateway tasks `pl/banking-api-lab-draft` and `pl/banking-api-lab-explain` are on the v2 gateway and on the key `banking-app-prod-v2`; the functions use the `global` provider row, so there is no `api-lab-agent` row on PROD.
- New npm packages (CodeMirror): the release builds with its own `npm ci` and then replaces `/opt/banking/app/node_modules`.
- Snapshot `/data/backups/prod-v1119-20261210T162830Z` (web, functions, runner setting, database). To hide the labs quickly, switch the plans off; nothing else is needed.

## Checks
`scripts/api-lab/verify.mjs`, `hostile.mjs`; `supabase/tests/api-learning-lab.sql`; `src/test/apiLearningLab.test.ts`; browser `~/banking-checks/api-lab/guided.cjs` , `step3.cjs` and `step4.cjs` (`AGENT=1` also creates, changes and approves an AI lab); `uat-users.cjs up|down` for temporary UAT accounts.

## Not done yet (phase 2)
JD readiness, API build questions in assessments (`coding`
questions there are still AI-marked), Metabase, certificates, AML / Banking / Regulatory labs.

## Gotchas
- `has_role(x, …)` answers only when x is the signed-in person (or for the service role). Rules about somebody else ("is the lab's creator this candidate's trainer") must read `user_roles` directly.
- The runner stores the harness as `main.py`; the harness fills `linecache` with the learner's code, otherwise errors quote a line of the harness.
- New candidates and admins get a hand-listed menu set from `seed_role_menu_permission_defaults()` and the column default of
  `candidate_menu_permissions.allowed_menus`. A new menu missing from both is silently hidden.
- UAT deploys re-grant all public tables: protect tables with row security or triggers, not grants.
- A rule that blocks deletes must still let `private.erase_user_data` (runs as the database owner) through.
