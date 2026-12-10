# Banking LMS (LMS v1) — API Learning and Practice

Tech Practice → **API Learning and Practice**: candidates build small FastAPI services against simulated partners and are
graded by running their code. Live on UAT `d7b2a9477` (10 December 2026), all 9 library labs approved. **PROD: not deployed.**

## Who can use it
- **Corporate candidates on Advanced or Enterprise** (`private.can_use_api_labs`: organisation type corporate + menu `api_lab`).
  Not college students or people without an organisation: no menu (not even locked) and the server refuses.
- The menu is off in `menu_access_controls` and on through a `menu_access_overrides` row for `corporate`. To limit it to one
  company, remove that row and add one with the company's `institute_id`.
- Trainers and admins review and see reports: Trainer → Reports & Insights → API Labs; Admin → API Labs.

## What a candidate sees
1. **Path:** one "Start here / Next / Continue" lab (the first in order not passed), then numbered labs by domain with what each teaches.
2. **Lab:** Learn (lesson with a worked example from another story), Task (brief and endpoints), Submissions, Solution. On the right the
   Python editor (CodeMirror), Steps, Request tester and Console.
3. **Steps:** the visible tests in order; each can be run alone (`test` action with `testKey`). Help on request: nudge → hint → worked example.
4. **Solution:** opens after a pass (60). It writes `api_lab_solution_views`, and from then on `api_lab_save` stores nothing, so the score is final.
5. **Phone:** read only.

## Labs
Nine in the library (72 tests, about 40% hidden): three starters (your first endpoint, check what comes in, ask another system), three Payments, three KYC.
Source: `scripts/api-lab/labs.py`, `starters.py`, `lessons.py` (teaching text) → `build_seed.py` → seed migration.
- A lab is `in_review` until a trainer or admin presses **Check the tests** (reference solution must score 100, flawed one
  must not) and **Approve and publish**. They can also send it back with a note or take it offline. Changed content must be checked again.
- **Partner systems as data:** `api_labs.simulator_spec` = `{host: {routes: [{method, path, status, body, cases}]}}`, built by `stub()` in `harness.py`.
  `payment-network` and `kyc-vendor` stay in code because they remember things between calls.

## Labs made by the AI agent
Trainer or admin → API Labs → **Create a lab with AI**. `api_lab_draft_start` opens a job; the browser calls the `api-lab-agent` function once per round (at most 4).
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
| PROD | `banking-sb-code-runner` (v1.3.0) **has no FastAPI yet**: rebuild it before the PROD release |

After changing `functions-secrets.env`, recreate the functions container; `deploy.sh` only restarts it.
UAT check: 20 runs at the same moment all passed, slowest 10.7 s.

## Checks
`scripts/api-lab/verify.mjs`, `hostile.mjs`; `supabase/tests/api-learning-lab.sql`; `src/test/apiLearningLab.test.ts`; browser `~/banking-checks/api-lab/guided.cjs` (`AGENT=1` also creates, changes and approves an AI lab); `uat-users.cjs up|down` for temporary UAT accounts.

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
