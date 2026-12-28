---
type: reference
tags: [service, frontend, uat, supabase, lovable]
---

# Banking Job Readiness (Candidate Job Readiness Journey)

**Repo:** `PluginLive-Technologies/bankingjobreadiness` — branches per environment, see *Branching strategy* below
**UAT path:** `/home/ubuntu/bankingjobreadiness` (on the UAT box, directly under `~/`)
**Live URLs:** DEV `https://banking.dev.pluginlive.com/` · UAT `https://banking.uat.pluginlive.com/` · PROD `https://lms.pluginlive.com/`
**Stack:** Vite + React + shadcn/ui SPA — not part of the PluginLive Node/Prisma stack.

> **What the app is (roles, features, content model, AI layer, risks):** see
> `Infrastructure/banking-application-overview.md`. This page is the deploy/incident log.

## Corporate Candidate learning and reports on UAT, 28 December 2026

**V1.1.201** is live on UAT at [a056b5125](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/a056b51257b7f9c75a30ffad805d01b5512ddd25). The public entry is `index-CwjGsfkq.js`. The UAT rollback snapshot is `~/banking-sb/snapshots/20261228T115227Z`.

- **My learning** opens with **Continue where you left off** and brings together Learning path, Trainer curriculum, Module groups, Modules and Journey workspace. The lesson player owns the completion control. Topic progress displays the saved state.
- **Reports** groups Assessments, My SWOT, BI dashboard, Practice history, Proctoring and Projects. Saved report links open the corresponding tab. Locked features show the access reason and the relevant upgrade or trainer request. AI practice shows progress, retry and completion feedback.
- An isolated corporate candidate signed in on UAT and reached all five learning options and six report tabs. The learner marked a topic complete, resumed the same topic after reloading, and reversed the completion. The database showed one saved topic record. Practice history retained its tab after a bookmarked reload, and the trainer contact link opened. Eleven public routes and assets matched the UAT build. The temporary accounts and private module were removed.
- Production was still serving V1.1.200 when UAT verification finished. Its database and application backup is on the Banking production VM at `/data/backups/prod-before-v1201-20261228T115319Z`. Archive checksums and a full database archive read passed.
- The [production candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/02c207e298d3ca7d2f968ee901bd640f546eb3a2) is built on the production VM in `/opt/banking/staged-candidate-ux-v1201-02c207e2`, with entry `index-B70m39KD.js`. All 297 targeted checks and 27 Chromium scenarios passed on the production branch. TypeScript reported 26 existing diagnostics, down from 36 on V1.1.200.
- Production’s older quiz grader needs the [review-history SQL](https://github.com/PluginLive-Technologies/DB-Scripts/blob/4ab4a0397d4df115e70264832673e8569d3b753b/Banking%20LMS%20Corporate%20Candidate/20261228T120819Z__quiz_attempt_review_snapshot.sql) before web activation. It preserves the question, choices, answer key and explanation for learners reviewing a completed attempt. The correction was applied on DEV and was already present on UAT. An isolated PostgreSQL 16 check verified scoring and that retrying a submission produces one attempt. The [OCI v2 release workflow](https://github.com/PluginLive-Technologies/pl-oci-v2-infra/blob/f3e9e328d69c444e84686c9f5dd88027af93fc20/.github/workflows/v2-release.yml) has no Banking LMS v1 target. At staging time, production activation through the dedicated driver was awaiting an explicit exception to that release procedure.

## College course workspace and lesson availability on UAT, 28 December 2026

UAT is live at [`bc4325829`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/bc4325829a246bf0e709c19d11eefe9533d46537), public entry `index-Bwnsmay_.js`, with rollback snapshot `~/banking-sb/snapshots/20261228T102331Z`. My Courses now groups the college workspace into **Study**, **Academic record**, and **Career**. Share with employers is available only within Career alongside Job readiness, avoiding duplicate navigation. On small screens the same groups are available through a compact selector rather than wrapped tabs.

College Today prioritises the nearest dated assessment, class, assignment, or lesson action. Academic Curriculum cards that do not yet contain learner-visible lessons now show the planned/review date and faculty where available, plus a learner-controlled notification option instead of a generic “Lessons coming soon” state.

Migration `20261228055100_college_lesson_availability.sql` adds four authenticated-only functions: `my_academic_subjects()`, `set_my_college_lesson_watch(uuid, boolean)`, `my_college_lesson_alerts()`, and `dismiss_my_college_lesson_alert(uuid)`. They reuse the existing enrolment and approved-content rules, store a watch only on the signed-in student profile, create at most one unread readiness notification per subject, and discard obsolete watches. UAT verification confirmed all four functions exist and `/today`, `/my-courses`, and `/academic-curriculum` return HTTP 200.

## College course workspace and lesson availability on PROD, 28 December 2026

Production activated [V1.1.200](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.200) at commit [`2b28289ee`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/2b28289ee9e47ad6f658f1a24d32d91c6e9776b9), a scoped production port of the UAT workspace change. The public entry is `index-CzgRMfGy.js`; the recovery snapshot is `/data/backups/prod-v1200-20261228T104812Z` and the active release controls are in `/opt/banking/staged-course-workspace-v1200-2b28289e`.

The frontend was rebuilt on the production host using its own environment. Before activation, the function-only migration was executed in a transaction and rolled back. Activation then saved a database and application recovery snapshot, installed the four authenticated-only functions, and verified the live package. Post-release checks matched 12 public routes/assets to the staged build, confirmed `4|4|0` for present functions, authenticated execute grants, and anonymous execute grants respectively, and returned HTTP 200 for `/today`, `/my-courses`, and `/academic-curriculum`.

## Visual Learning on PROD, 27 December 2026

At 16:53 UTC the payment gateways migration committed first and the Visual Learning migration committed second on `banking_prod`. The permission checks passed for the credential table, payment settlement, learner access and private guide data. The Visual Learning entry in Admin LLM Config was enabled. Individual checkout requires an active payment gateway and a priced organisation contract. At release time PROD had zero active payment gateways. [Payment gateways SQL](https://github.com/PluginLive-Technologies/DB-Scripts/blob/main/Banking%20LMS%20Payments/20261208T032401Z__payment_gateways.sql) · [Visual Learning SQL](https://github.com/PluginLive-Technologies/DB-Scripts/blob/main/Banking%20LMS%20Institute%20Plans/20261227T144821Z__visual_learning.sql)

PROD activated V1.1.198 at 16:54:59 UTC, Git commit `7da0b8642`. The production release passed 79 branch-specific automated checks. After activation, the public entry `index-BAomi1c_.js` and all 32 checked routes and assets matched the build. A college student and a corporate candidate each signed in, opened their assigned lesson, requested and received a sponsored seat, answered a walkthrough exercise, reloaded their saved scene, received a cited answer in Video Guide and signed out. The college quiz returned the expected score. The corporate reader recovered from an interrupted request. The playback checks used a controlled player. Both browser runs finished without a page error or failed LMS API response. The temporary organisations, four accounts, scoped roles and test lessons were removed. [Tagged release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.198)

The verified database backup from before the migrations is `/data/backups/prod-before-visual-v1198-20261227T165237Z/banking_prod.dump`. The application rollback snapshot is `/data/backups/prod-v1198-20261227T165349Z`. The release directory is `/opt/banking/staged-visual-v1198-7da0b8642`. On the dedicated LMS v1 host, `python3 publish.py verify` in that directory verifies the live schema, permissions, source, Edge functions, routes and assets.

## Visual Learning on UAT, 27 December 2026

Visual Learning V1.1.198 is live on UAT at Git revision `eef3780b0`. College Academic Curriculum and corporate Modules each open a reviewed guide for the selected topic. Reloading the corporate reader restores its topic and step. Opening a guide or checking its availability retries transient connection failures. [Learner access and admin setup](banking-org-type-access-plans.md#visual-learning-for-college-students-and-corporate-candidates) · [UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/eef3780b0dc4b277b51982b256a772b4fc21d044)

Both UAT browser tests signed in, opened an assigned lesson, requested a sponsored seat, answered a walkthrough exercise, resumed the saved scene, received a cited answer and signed out. The college student submitted the semester quiz and the corporate candidate recovered from a dropped status request. Playback controls used a test player. Individual payment fulfilment was exercised with database transactions. The release passed 123 automated checks on the UAT branch. The UAT public entry was `index-D6DAZDK9.js`. All 32 checked routes and assets and all seven changed Edge files matched the build. The UAT rollback snapshot is `~/banking-sb/snapshots/20261227T161712Z`. Both temporary organisations, four accounts and their course data were removed.

## College topic activities production release on 27 December 2026

The dedicated LMS v1 VM activated V1.1.192 at 06:24 UTC. The production release branch and tag point to `9d70beca95e660792301cd2fc0d75f92099713d6`. The build includes the latest V1.1.190 student navigation fixes. The public entry is `index-BjMZQXGT.js`. The database has the six topic templates and the grant restrictions for the three new tables. [Release source](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.192) · [Student and faculty verification](banking-college-curriculum-agent.md#student-topic-activities-in-production-27-december-2026)

The restore-tested pre-release backup is `/data/backups/prod-before-v1192-20261227T061120Z/`. Its private OCI copy is `pl-prod-lms-backups/deploy/prod-before-v1192-20261227T061120Z.tgz`, SHA-256 `101c330955bc33788e978905e6ed180d4ee86531fb356fe5f0b6f3c1c4e40a39`. Restore instructions and verification of 430 LMS tables and 176 Metabase tables are inside the archive. The release took a second database backup at `/data/backups/college-topic-before-schema-20261227T062244Z`. The application rollback snapshot is `/data/backups/prod-v1192-20261227T062312Z`. The active release controls are in `/opt/banking/staged-v1192-9d70beca9`. From that directory, `python3 publish.py verify` checks the live release and `python3 publish.py rollback` restores the preceding application while V1.1.192 is active.

## College Student production release on 27 December 2026

The dedicated LMS v1 VM activated V1.1.190 from `/opt/banking/staged-v1190-e6a5342a1`. Its `./apply-schema.sh` applied seven migrations in one transaction for semester readiness, scheduled tests, course files, outcome mapping, section learning, live classes and the student study journey. The PostgreSQL checks confirmed all seven sets of functions, authenticated-only study access and row-level security. The recovery copy taken before the migrations is `/data/backups/college-study-before-schema-20261227T053922Z/banking_prod.dump`. [Database migration record](https://github.com/PluginLive-Technologies/DB-Scripts/commit/56f4176acb4aff5fe355fdc223abc15f2faddd81)

Live testing found three missing student navigation paths. Production commit `27cb372a1` restored the Robo Faculty route and links to college assessments and simulations. Commit `c2278a088` also makes the section-test link available while the assessment catalogue loads. Both follow-up deployments changed frontend files only. The production branch is `release/prod-v1.1.190`. Its final release snapshot is `/data/backups/prod-v1190-20261227T055842Z`. HTTPS checks matched 20 routes and assets to the staged contents. [Source commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/c2278a0888bd0a3d28652b6dc4148c86430975a3)

Desktop and mobile smoke checks passed for all 20 College Student destinations, all nine My Courses tabs and sign-out. The transaction checks covered saved assignments, faculty feedback, scheduled tests, offline quiz scoring, simulations and class joining. [Detailed smoke results](banking-college-operations.md#college-student-production-smoke-test-on-27-december-2026)

## College semester study and reassessment on UAT (26 December 2026)

The P0/P1 release introduced the four-week teaching plan, dated feedback and outcome-specific revision, downloadable approved units and server-scored practice after reconnect. Both response-recovery fixes reached UAT at `eff34b55c`. The subsequent V1.1.192 integration (`bc68320d1`) includes those fixes and serves `index-BVYnsN2I.js`. Mobile Chromium and WebKit keep offline quiz choices across an immediate reload. When a learner loses a response, the text simulation can recover its saved reply and score. The assignment form can verify the receipt for the exact submission through the learner's normal access.

The signed-in B.Tech Mechanical Engineering browser check covered assignment submission and faculty feedback, exact-outcome revision, a scored simulation, offline PDF access and a single practice score after reconnect. Dropping the responses after the server stored the assignment, simulation reply and simulation grade still returned the saved work. The UAT checks matched 15 public routes and assets. The integrated regression suite passed 401 tests and the separate startup suite passed all three.

The production candidate `e6a5342a1` was activated on 27 December 2026. [The production release record](#college-student-production-release-on-27-december-2026) covers the seven migrations, menu fixes and signed-in checks.

## College student quiz access and grading recovery (V1.1.189, 26 December 2026)

College students can open semester quizzes alongside their assigned modules and recover an interrupted multiple-choice assessment from their saved answers. AI Coach retains a question when a request limit is reached. [College student workflow](banking-college-operations.md#semester-quiz-practice-and-assessment-results-for-college-students-v11189-26-december-2026)

| Environment | GitHub revision | Public entry | Recovery snapshot |
|---|---|---|---|
| UAT | [6a2fb0077](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/6a2fb007775686db502d03363822af744a07a507) | `index-BJygHrOb.js` | `~/banking-sb/snapshots/20261226T082302Z` |
| Production | [v1.1.189](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.189) · [5348ce16e](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/5348ce16e55278602c449af3c64a46caefabd550) | `index-DdcmOjWM.js` | `/data/backups/prod-v1189-20261226T083543Z` |

Each environment built its own frontend and loaded the updated grading and assessment-report functions. This release requires no schema migration. The UAT revision passed 183 targeted tests. The production revision passed 177. Signed-in checks on both live sites recovered a 3/5 assessment score, displayed 60% against a 70% pass mark and verified the final report. The temporary assessment records and test accounts were removed.

## College faculty curriculum fixes (V1.1.188, 26 December 2026)

| Environment | Published revision | Public entry at deployment | Rollback snapshot |
|---|---|---|---|
| UAT | [33fc7b630](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/33fc7b630c36dae517e7ac2904730428ecb0ed69) | `index-p7I6Y9D1.js` | `~/banking-sb/snapshots/20261226T082037Z` |
| Production | [v1.1.188 · 9c779c506](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.188) | `index-DBHhc50u.js` | `/data/backups/prod-v1188-20261226T083254Z` |

Faculty can preview the learner’s approved lecture segment, correct a rejected video or textbook submission in place, and open academic dashboards independently of the corporate candidate directory. [Faculty workflow](banking-college-curriculum-agent.md#faculty-lecture-previews-and-upload-retries-26-december-2026)

Production previously lacked the reviewed institutional lecture workflow. The release includes its curriculum-agent actions, player and review controls. It updates three existing database routines, `private.academic_course_content`, `public.academic_preparation` and `public.review_academic_package`. A rolled-back rehearsal verified the new and previous definitions and checked their grants. The production snapshot includes the database dump, previous web assets, Edge function sources and `restore-faculty-routines.sql`.

The production branch passed 391 focused automated checks. Its project-wide TypeScript check reported 35 existing diagnostics, down from 36 on the production baseline. On both live sites a signed-in faculty member opened Today and an approved course, submitted an invalid YouTube URL and retained all six editable values after HTTP 422. The browser recorded zero page errors and zero corporate directory calls during these checks. UAT was on the subsequent [V1.1.189 revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/6a2fb007775686db502d03363822af744a07a507) during those checks. Its public entry was `index-BJygHrOb.js`.

Two temporary UAT colleges exercised MBA Finance and B.E. Mechanical Engineering separately. In both programmes, the faculty preview and enrolled learner player used the same institution and the same 240–720 second clip. Each faculty member uploaded a PDF, retried a duplicate and saved the corrected PDF. Both test colleges and all eight test accounts were removed.

## Subscriptions by billing organisation (V1.1.187, 26 December 2026)

Platform admins can filter all nine subscription views by College / Institute or Corporate. Effective access and candidate tier management use each learner’s assigned billing organisation. College of study remains available as a separate roster filter. [Subscriptions workspace guide](banking-org-type-access-plans.md#platform-admin-subscriptions-workspace-v11187)

| Environment | Release | Public entry | Recovery snapshot |
|---|---|---|---|
| UAT | [`4cf268899`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/4cf26889981b86362aae1200369b5406f5a1dedf) | `index-BmO7TE3E.js` | `~/banking-sb/snapshots/20261226T052719Z` |
| Production | [`v1.1.187`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.187) · `eb9b2c151` | `index-07htBDVE.js` | `/data/backups/prod-v1187-20261226T053133Z` |

Each environment built its own bundle. The release installs the reporting and administration functions in `20261226045922_subscription_billing_scope.sql`. The production snapshot includes a database dump and `restore-functions.sql`. A rolled-back rehearsal checked that restoring the previous function definitions also restored their original grants. The existing production payment configuration was used for the production release.

A signed-in platform QA admin opened every tab for every filter at 390 and 1,440 pixels, including refresh and sponsor selection. All 54 combinations passed on each environment. Production showed 4,720 TNS India Foundation candidates across 95 colleges of study. All 4,720 appeared under their corporate sponsor and zero appeared in the college billing roster for that sponsor. The effective access report showed seven confirmed college customers and nine confirmed corporate customers. Ten other college directory records and four corporate records were flagged for review.

## Faculty simulation source mapping (V1.1.186, 26 December 2026)

UAT serves `8816e9a41` with entry `index-DqjnaWh8.js`. Production serves `130f4f9c3` with entry `index-BLITwsOE.js` from the dedicated LMS v1 VM. Each bundle was built in its own environment. The public faculty routes, served application assets and six mounted Edge Function files were verified on both hosts. The UAT snapshot is `20261226T042459Z`. The production snapshot is `/data/backups/prod-v1186-20261226T042948Z`. This promotion required no database migration. [UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8816e9a41fa74ca024215c392ff184394f209296) · [Production tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/releases/tag/v1.1.186)

Signed-in faculty on both sites opened course preparation, reused an existing package and received actionable corrections for missing or unrelated RGCMS Generative AI material. The course's draft IDs were checked before and after. In UAT, the live generator produced a pending simulation with three cited facts and three four-option questions in a temporary course. A second request returned the same package. The test course and all generated records were removed. The production curriculum AI gateway also generated a simulation against an original test source. Its save, readback and independent approval were verified in an isolated database.

The production release uses the previously live V1.1.183 baseline. The separate assessment answer schema and its dependent candidates still require the operator migrations and a release reconciled with V1.1.186. UAT retains its V1.1.185 question recovery and assessment permissions. The production-branch regression run passed 289 checks. UAT passed 330 checks and reproduced two pre-existing usage-report assertions against the unmodified V1.1.185 baseline. Those two assertions inspect the trainer-report component markup and filter labels.

## Assessment answer integrity and database connection limits (26 December 2026)

UAT serves the answer changes first deployed in V1.1.184 (`9bbcfdbf3`) and verified again in V1.1.185 (`3b71ee951`, entry `index-kb66eFsH.js`). The candidate page saves one versioned answer per question. Retries acknowledge an existing save, an older edit returns the current answer, and the learner can choose which of two different edits to keep after a refresh. A completed attempt rejects further candidate writes. The UAT release retired direct candidate writes after confirming no open attempts were within their exam window. The deployed grant hook preserves the restricted columns across later releases. [UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/9bbcfdbf3a7b36178d4acb4bb495a72fcc683141)

On UAT, all 10,422 original response rows across 26 disputed questions and all 14 affected attempt records matched their pre-migration checksums. The recorded marks are intact. The 26 questions remain in `private.assessment_response_reconciliation` for evidence-based review. The permission, answer-integrity and assessment-list parity checks passed. A signed-in test candidate saved option A, reloaded, changed to B, submitted and received 1/1. A stale retry returned B and a post-submission edit returned HTTP 409. The test passed after direct candidate writes were revoked. Temporary records were removed. The pre-migration UAT recovery snapshot is `~/banking-sb/snapshots/20261226T040801Z`. [Migration registry](https://github.com/PluginLive-Technologies/DB-Scripts/tree/7f2c211/Banking%20LMS%20Corporate%20Candidate)

UAT and production both have connection limits for six PostgreSQL service roles. On each database, 170 of the 200 connections are budgeted for application roles, 27 are reserved for operations and three for superusers. The live limits, Auth, the public assessment API and Metabase health were checked in each environment. A synthetic production candidate signed in and read their private assigned assessment. The previous Compose settings are in the respective stack’s `releases/db-pools-v1184` directory.

The assessment candidate was staged against the then-live V1.1.183 (`e8d97496c`). The V1.1.184 application was built with the production environment on the dedicated Banking VM at `/opt/banking/staged-v1184-c5ac0baa6`. Its entry is `index-DlQze9U5.js`. The two production schema migrations remain pending operator execution. The staged `operator-migrations.sh` takes a fresh backup, applies both registered migrations and compares the archived answers and attempt records with their pre-change checksums. The separate preflight backup is `/data/backups/prod-assessment-db-preflight-v1184-20261226T041719Z`. Application activation requires the schema to be present. [Production release candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/release/prod-v1.1.184)

Both environments still use a single database host. The three-node PostgreSQL failover and point-in-time recovery tooling is included in the release. Cloud capacity, certificates and a successfully rehearsed cutover are needed to activate it on OCI. [Database recovery runbook](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/c5ac0baa66b3b255865200078072cb40befa270f/infra/selfhost-db/ha/README.md)

## Trainer assessment generation and recovery (V1.1.183, 26 December 2026)

In **Trainer Portal → Assessments & Mapping → Create Assessment**, the question counts are the trainer’s final target. If 27 MCQs pass review against a target of 45 MCQs, 3 descriptive and 2 video responses, **Fill 23 missing questions** requests the remaining 18 MCQs and the five open responses. It preserves the existing questions and the trainer’s edits. The trainer can also choose **Use current counts as target** to keep a shorter assessment. Generation progress appears in the form beside the save controls.

`generate-assessment-questions` gives the authoring model numbered excerpts from the trainer’s topic or job description and the selected module names. The service resolves each citation to its source text. The independent reviewer answers MCQs and checks whether a written, spoken or coding task has enough evidence for a candidate to answer it. An unsupported question is left out, and the trainer can add source detail and retry only the missing types. The release uses the existing database schema.

UAT served `fb3293c15` with entry `index-BqE2-HSw.js`. A live written prompt passed review. The reviewer rejected a video prompt that asked for three details when its source named two. After the source was clarified, a request for just the missing video prompt passed. In a separate save-and-reload check, a temporary trainer recovered a 27-question draft to 45 MCQs, 3 written and 2 video questions. Database checks confirmed all 50 questions, the edit to the first question and 70 marks. The generation batches in that transaction used controlled responses. The temporary records were removed. The UAT recovery snapshot is `~/banking-sb/snapshots/20261226T014326Z`. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/fb3293c15ecb052041e6f5ab98967d1d7228034d)

Production served `e8d97496c` on the dedicated LMS v1 VM with entry `index-D2vf9jMM.js`. The live generator and independent reviewer accepted both a written question and a video question on the first request. A signed-in trainer recovered a private 27-question draft to the requested 45 MCQs, 3 written and 2 video responses. The test used those two live questions and controlled responses for the other missing questions. Saving and reopening the draft verified the trainer’s edit, all 50 questions and 70 marks. The test removed its temporary assessment, trainer and organisation and verified cleanup. The recovery snapshot is `/data/backups/prod-v1183-20261226T015012Z`. [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.183)

Each release candidate passed 302 automated checks across 32 test files. Four browser checks against each deployed frontend covered question recovery, PDF upload and reopening, attachment retries and trainer sign-in following session revocation.

## Trainer job description uploads and sign-in (V1.1.182, 25 December 2026)

In **Trainer Portal → Assessments & Mapping → Create Assessment → Job Description**, trainers can attach a PDF, Word document or text file. The assessment stores the private object path under `assessment-uploads/jd/<signed-in-user-id>/<uuid>.<extension>`. **View uploaded file** obtains a fresh one-hour signed URL. A failed replacement preserves the previous attachment and the same file can be selected again.

The trainer's background session check validates the captured access token without holding the local session lock during the network request. A revoked trainer session returns to trainer sign-in and preserves the requested page. The college candidate and corporate trainer routes keep their respective entry points.

**V1.1.182 was deployed to UAT and production on 25 December.** On each site, a temporary corporate trainer uploaded a real PDF, saved a private draft, reloaded it and reopened the PDF. The signed response matched the original bytes. Anonymous public access was denied. The test file, draft, question, organisation and identity were removed from each environment. Recovery snapshots for this rollout are `~/banking-sb/snapshots/20261225T183556Z` and `~/banking-sb/snapshots/20261225T183901Z`. [UAT source](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/317f3fdbe26921494a558a206780031171656015)


Production served commit `00a6fd95f` from the dedicated LMS v1 VM. Its public entry was `index-BetcBHUV.js`, and its recovery snapshot is `/data/backups/prod-v1182-20261225T184431Z`. UAT served `317f3fdbe` with entry `index-B_0D1das.js`. Browser checks covered a delayed session check during upload, a revoked trainer session, trainer sign-in, file retries, and module navigation. All eight passed on production. One of the eight UAT checks timed out while navigating to the module list, then passed on retry and on a separate run. The upload uses the existing private bucket and row-level policies. [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.182)

## Assessment question counts (V1.1.181, 25 December 2026)

The fix shipped to UAT in V1.1.181 and was verified again on **UAT V1.1.182**. Production advanced directly from V1.1.180 to V1.1.182 for the trainer upload fix. The question-count changes reached production in V1.1.183. [First UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/4330db727808b95f08374f52c76f2fc770dc780f) · [Verified UAT successor](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/95d046aff070b57ba068fdce09ba0b3522d203ee) · [Production release candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/63fce856370980b6c28daa5a9f5582be87c0e7d6)

In **Trainer Portal → Assessments & Mapping → Create Assessment**, the four AI Generate counts are final targets. The shared admin and trainer builder counts ready manual, bank and generated questions before requesting the missing types. A partial generation keeps accepted questions for the next attempt. If a trainer intentionally changes a mix that includes generated questions, Review shows the difference and offers **Use current counts as target**. The trainer can also remove a question to keep the original target. A manual-only or bank-only assessment can still be saved as composed.

A signed-in Beginner corporate trainer on UAT saved and reopened a private draft with 56 MCQs, three descriptive questions and two video questions. The database recorded 61 questions and 81 points. Returning the target to 55 MCQs and removing the extra question saved 60 questions and 80 points. The browser then removed one MCQ and requested exactly one replacement. A controlled generator response returned two candidates, of which the builder saved one. The browser used the live save endpoint throughout. The temporary draft, trainer and organisation were removed and their cleanup verified.

Both V1.1.181 release branches passed 271 checks across 31 test files. The public UAT trainer and admin routes and four built assets matched the UAT build, with entry `index-BiMZpLB6.js`. The UAT recovery snapshot is `~/banking-sb/snapshots/20261225T183345Z`. The same signed-in transactions, stored counts and cleanup passed on UAT V1.1.182, with entry `index-B_0D1das.js`. The assessment-mix fix contains no database migration.

The V1.1.181 production candidate was built with the production environment in `/opt/banking/staged-v1181-63fce8563`. All six source-file checks, the production-origin check and the assessment controls passed. Its staged entry was `index-BByDrCwv.js`. The V1.1.183 production release carried these changes forward on the V1.1.182 baseline. [Production workflow](https://github.com/PluginLive-Technologies/pl-oci-v2-infra/blob/43edbef1ec1a97e6c4d11b678746edd5fb6c9e0f/.github/workflows/v2-release.yml)

## Corporate Trainer journey V1.1.177 (24 December 2026)

The trainer can clear and re-enter a live session date without losing the draft. The calendar link becomes available after a valid date is entered. If the session saves and candidate invitations fail, retrying uses the same session and preserves prior RSVPs and attendance. Completing a session early immediately updates its status.

Manage Candidates uses the mapped organisation in the roster and candidate forms. The candidate picker supports retrying in place. Module Content Builder lists a shared module ID once across both catalogues. API Labs uses the trainer's configured menu access and gives an in-place retry when its report is incomplete.

GitHub UAT commit `a05e746f2` and production commit `261a9cea4` carry this release. PROD runs `release/prod-v1.1.177`, tagged `v1.1.177`, on the V1.1.175 baseline. Its candidate picker uses the existing PROD trainer roster API. The SQL seed only inserts missing trainer and teacher API Labs menu defaults. Existing plan settings are preserved.

The integrated UAT branch passed 252 tests across 29 suites. The PROD branch passed 245 across 28 suites. The additional UAT suite exercises a module-roster SQL interface specific to that branch. UAT transaction testing verified a single session after an invitation failure, delivery of the candidate reminder, calendar download, RSVP, attendance and early completion. All 33 UAT trainer destinations opened on desktop and mobile on V1.1.176. The V1.1.177 UAT delta updates the display version and adds a regression test. Its five affected routes were rechecked with a signed-in trainer. Mobile logout also passed. The temporary UAT accounts and learning records were removed. Signed-in browser checks on both final releases opened Manage Candidates, Module Groups, Module Content Builder, API Labs and Live Sessions. On PROD, 32 of 33 destinations opened for the Enterprise corporate test trainer. Opening Coordinator Review displayed its plan restriction and kept the trainer on the current page, consistent with the configured trainer tier. The BI Dashboard loaded on the second visit. The mapped organisation displayed in Add Candidate. Clearing and restoring the session date preserved the topic and regenerated the calendar link. The public frontend entry and feature asset hashes matched the staged files on those five routes. The temporary PROD trainer, organisation, roles, profile and consent were removed and their cleanup was verified. The final PROD TypeScript check produced the same 39 diagnostics as V1.1.175.

The first PROD rollout (V1.1.176) was rolled back to V1.1.175 when a signed-in browser found Manage Candidates could render a blank page. The PROD backport lacked the organisation-context lookup used by the candidate form. A render regression now opens the form for both corporate and institute trainers. The staged production check also identified unassociated live-session labels. The final PROD build uses the same scheduling fields as UAT for the topic, date, duration and meeting link. A signed-in trainer exercised the exact staged PROD assets with the production backend before activation.

UAT recovery snapshot `~/banking-sb/snapshots/20261224T173142Z` and public entry `index-DCsk9d0X.js`. PROD recovery snapshot `/data/backups/prod-v1177-20261224T174113Z` and public entry `index-DbvsluMf.js`. The PROD release driver verifies the application files, public assets and both staff menu rows.

## Corporate candidate reports and Robo Play (V1.1.174, 24 December 2026)

V1.1.174 is live on UAT and PROD. UAT commit `a03f8f3e6` includes the candidate fixes on top of V1.1.173. Production commit `a576f062f` promotes the corporate changes from the V1.1.172 production baseline and applies the final-turn fix to its existing Robo Play screen. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/a03f8f3e6ab65ab0eb9a515ec6583371b25fbe0d) · [Production tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.174)

| Candidate menu | What changed |
|---|---|
| Practice Hub, Practice History and My Progress | Quiz marks and percentage scores use the same scale. Candidates can clear an empty search, reopen saved answers and see attempts recorded under either learner identifier. A graded zero is displayed as zero. |
| Leaderboard | Combined, Tech and Domain rankings include valid zero and full marks and exclude out-of-range historical scores. The release replaced the existing `public.leaderboard_report` function and preserved its access grants. [Migration](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/a576f062f223912cd6cba7dfa2c89dc49e57c331/supabase/migrations/20261224140700_leaderboard_valid_scores.sql) |
| Robo Play | Submitting a conversation waits for the server to save the final reply before grading. |
| Proctoring Analytics | Completed supervised assessments and historical summaries appear once per attempt. The report and exports use the saved proctoring score. |
| My SWOT Analytics, Prompts and guided quizzes | An interrupted SWOT request offers a retry. Prompt practice respects the optional storage setting. Guided quizzes show the question bank and newly generated counts returned by the service. |

The candidate journey run covered 34 menu entries and included learner submissions, reviewer follow-up, grades and exports. All 178 focused checks and 22 browser regressions passed on the candidate fix branch. All 175 focused checks passed on the production release branch. After deployment, both environments served the expected application and eight verified JavaScript assets on five learner URLs. Signed-in leaderboard requests returned correctly ordered scores between 0 and 100 on all three tracks in both environments.

An enterprise test learner on UAT opened My Progress, Practice History, Practice Hub and Proctoring Analytics. Practice History also opened at phone width. The production QA learner opened Home and My Profile and saw the expected free-plan message on restricted reports. Two additional browser tests against the deployed production application used controlled enterprise records to verify a 10/10 result after reload, saved answers, and a zero displayed in My Progress.

Recovery snapshots are `/home/ubuntu/banking-sb/snapshots/20261224T151223Z` on UAT and `/data/backups/prod-v1174-20261224T151857Z` on the dedicated Banking production host.

## Candidate reminders and assessment availability (24 December 2026)

**Reminders → Deadlines & actions** and the candidate dashboard use the same assessment feed. A candidate sees each published, assigned assessment once. An assignment without a closing date shows **Available now** when it is open. A future start shows its opening time, an unfinished attempt offers **Resume assessment**, and a completed attempt drops out. Recently closed assignments are labelled **Closed**. College course tests follow the candidate's own section and individual test window where that feature is enabled.

Module live sessions appear for eligible candidates before RSVP. Curriculum due dates follow the candidate, cohort or institute assignment. A lookup failure identifies the affected category and offers **Retry** while other categories remain available. The curriculum deadline function disables PostgreSQL JIT for that function only. Compiling the nested access policies previously took about ten seconds even for a learner with no curriculum due dates.

**New reminder** schedules daily, weekly or selected-day reminders at the learner's chosen local time. A weekly reminder has a weekday. Pausing clears its next run, and resuming calculates the next occurrence. The per-minute `personal-reminders.sh` job calls the internal `process-personal-reminders` function. In-app deliveries appear in the learner's inbox. Email deliveries use the `learning_reminder` provider settings. The per-minute job and the Monday corporate progress email have separate schedules.

The UAT and PROD stack apply the reminder table's column grants in `sql/05_sensitive_columns.sql` after the general grants. Only the worker can set a next-run time or delivery status. The authenticated learner can mark their own in-app delivery as read.

The fix is live in UAT V1.1.173, which also includes a separate college release, and PROD V1.1.172. All 77 targeted regression tests passed. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/f2d3f58b8fc66cb65d959c0d540e7dd59402c1bf) · [PROD tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.172)

The reported PROD learner had 24 published assessments assigned and had completed one. A read-only check under the learner's own access rules returned exactly 23 outstanding assessments, all available without a due date. A UAT browser test covered an undated assessment and creation, scheduled delivery, reading and deletion of a personal in-app reminder. On PROD, a dedicated test account's browser showed all seven of its assessments. Its personal reminder arrived once on the scheduled minute, was marked as read, and was removed. Live delivery tests used the in-app channel.

The PROD rollback snapshot is `/data/backups/prod-v1172-20261224T125018Z`. After a brief HTTP 403 on the first activation, the previous entry page was restored. The successful deployment preserved the live directory permissions and checked the new assets before replacing the entry page.

## Group-owned taxonomy mapping (UAT + PROD v1.1.166, 21 December 2026)

**Live on UAT and PROD.** In Admin → Curriculum Setup → Domains & Taxonomy, a module that belongs to a
module group inherits its domain and subject from that group's canonical `modules.module_group_id`.
Administrators map the group once from **Unmapped Module Groups** or the group edit flow; the
screen shows its affected children and does not offer a misleading individual mapping control for
them. Standalone modules continue to be mapped individually. Secondary
`module_group_items` memberships grant access only and do not decide taxonomy ownership.

This fixes the prior false-success path: an individual child `PATCH` returned `204`, then the
existing ownership trigger restored the parent group's empty taxonomy on reload. The new UI waits
for the returned saved group row before confirming success, reports failed/concurrent saves, and
loads taxonomy data in bounded pages. A function-only UAT migration additionally reconciles
`admin_modules` children when a group is mapped and prevents an older direct admin-catalog child
write from bypassing the group owner. It adds no table, column, index or enum.

UAT runs commit [`4a15145c9`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/4a15145c9e4a45a610dfec15283f1e98288a0298), snapshot
`~/banking-sb/snapshots/20261221T152809Z`, entry `index-BIEO8rKp.js`; the group taxonomy function
and admin-catalog inheritance trigger are present. PROD runs tagged
[`v1.1.166`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.166), commit
`d35b0d0ddb`, entry `index-BrrFv09h.js`, with snapshot
`/data/backups/prod-v1166-20261221T153511Z`. The existing PROD canonical-group cascade is present,
so source modules inherit the selected group taxonomy. The migration's additional admin-catalog
trigger remains pending a separately authorized production database change; it only covers an
admin-catalog-only child edge case. The focused mapping and version suites passed 24/24 and
TypeScript completed without diagnostics. No existing business taxonomy was changed: the
administrator must choose the appropriate domain for each unclassified group.

## Oracle playback for candidate lesson videos (21 December 2026)

LMS v1.1.165 serves an approved Oracle MP4 for the exact YouTube recording already linked to a learner's topic. The native player preserves the original lesson item for watched time and completion. A link with no published copy continues to use YouTube.

For ordinary modules, publish the reference on the assigned topic in `admin_module_topics` or `topics`. The learner already reads this record when opening the module. Its `metadata.hosted_youtube_videos` array accepts an entry with the existing `youtube_id`, `media_type` set to `upload`, an object-read `media_url`, approval and publication timestamps, and `verification_status` set to `approved`. The entry's own `metadata` holds an opaque `rights_reference` and the permitted audience `all-lms-candidates`. Use the existing signed LMS upload flow when a licence covers a narrower audience. Trainer-uploaded curricula retain their own assignment and publication rules.

The archive importer validates the original file and records the publisher permission before storing it privately under `originals/<youtube_id>.mp4`. Topic publication is a separate step. At rollout the PROD catalogue had 1,200 distinct YouTube IDs and zero matching original MP4s. This included **Depositories and depository participants** (`85ln5UhKFRw`). [Archive importer](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/v1.1.165/scripts/release/import-licensed-lesson-originals.py)

UAT serves commit `89f11df18` and entry `index-DclKm_89.js`. Its recovery snapshot is `~/banking-sb/snapshots/20261221T143357Z`. PROD serves commit `3bc4b1b22` and entry `index-DsFQmeTw.js` from the dedicated LMS v1 VM. Its recovery snapshot is `/data/backups/prod-v1165-20261221T143826Z`. The release contains no database migrations. It follows the live v1.1.163 baseline. The separately staged college release needs to include v1.1.165 when promoted. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/89f11df186e9e1b333de5dd48857833d512ced5e) · [PROD release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.165)

A temporary Advanced candidate on UAT opened a genuinely assigned module through normal learner access and played the four-second Oracle QA clip with YouTube blocked. The original item's watched time persisted in the database. The temporary accounts, mappings and file were removed. The production browser check used controlled candidate data against the public build at 1,366 px and 390 px. Both sizes streamed the Oracle MP4 with HTTP 206 and zero YouTube requests. With the approved mapping removed, the blocked external video showed Retry and earned no completion. The focused suites passed 71 tests on the UAT branch and 69 on the production branch.

## Trainer assessment lists on desktop and mobile (19 December 2026)

In the Trainer Portal, open **Assessments & Mapping → Assessments**. The published list shows the assessment title, mapped modules, publication date and publisher. Long descriptions have a short preview. **Full description** expands the text in place. On narrower screens the date, publisher and module move beneath the title with labels. Search, filters, Assessment Overview and the trainer toolbar adapt to the space left by the sidebar.

A Chromium regression with controlled trainer data on both deployed sites checked nine viewport widths from 320 to 2,208 px, including long assessment, module and publisher text, a filter with no matches, sorting and expanding a description. On UAT a temporary Beginner trainer published an unassigned test assessment, loaded it through the signed-in portal and verified the displayed count against the trainer’s API. All fields fit at five widths from 320 to 1,440 px. The temporary records were removed.

UAT runs commit `9d9c1ca6b` with entry `index-BhYZFZQV.js`. Its recovery snapshot is `~/banking-sb/snapshots/20261219T165641Z`. PROD runs tag `v1.1.163` at `23df29a63` with entry `index-Dke0Rs0a.js`. The live entry and release assets matched the production build. The pre-release snapshot is `/data/backups/prod-v1163-20261219T165919Z` on the LMS v1 VM.

## UAT first sign-in and staff screens on phones (19 December 2026)

On a first visit, **Preparing your account** stays visible while the LMS loads the signed-in user's role. New learners then see **Welcome to PluginLive**, followed by the privacy notice. Trainers and admins go straight to the notice. Once the user agrees, the LMS remembers the agreement on reload. A live UAT browser check delayed the role lookup and verified the sequence for a college learner, trainer and admin.

On phones, the assessment creation and reporting screens fit the available width for trainers and admins. Admin **Modules**, **Trainer Assignments** and **Module Certificates** also fit. Tabs, filter buttons and long module category names wrap. Wide trainer assignment tables scroll within the table area. In **Assessment Analytics**, the assessment and group charts show the full name and score when a user taps or points at a bar. Long names wrap within the chart.

On the deployed build, all 34 screens across the corporate learner, college learner, trainer and admin journeys passed in Chromium at 390 px and 1,440 px. The assessment chart also passed touch and mouse checks at 320, 390, 844 and 1,440 px. A learner completed a trainer-assigned lesson and scored 1/1 on its quiz. The result persisted after reload and appeared in both staff reports. A separate project passed through submission, return for revision and approval, with the student and admin both seeing 84/100.

The initial UAT release included two commits. Recovery snapshots are in `~/banking-sb/snapshots/20261219T074757Z` before the sign-in and layout changes and `~/banking-sb/snapshots/20261219T075911Z` before the chart fix. [Sign-in and layout changes](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/633bbd884da2432221414e5a14ad1de96df3a0bf) · [Chart fix](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/689166be363c2462f304be69b870c7a402658fdf)

UAT serves **v1.1.162** from commit `d4e3ed001` and entry `index-C_SXKKJl.js`. The recovery snapshot is `~/banking-sb/snapshots/20261219T090944Z`. The 68 browser checks, three first sign-ins, assigned curriculum and project transactions passed again on this build. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/d4e3ed001c082dce13ddd02af02f55982be5dad9)

PROD now serves **v1.1.162** from `release/prod-v1.1.162`, commit `61ce0bf65` and entry `index-C7O2bLl8.js`. It was activated on the dedicated LMS v1 VM because the shared OCI v2 workflow has no LMS v1 target. The release changed ten runtime or package files, has no database migrations, and took recovery snapshot `/data/backups/prod-v1162-20261219T104614Z`. The live public bundle matches the staged build. Learner, trainer and admin protected routes all reached their correct sign-in screens at 390 px and 1,440 px with no page errors. [Release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/61ce0bf65d6fd1daa2f34054c5e33be8f3df32c6) · [v1.1.162 tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.162)

## Full-roster trainer reports and candidate assessment history (19 December 2026)

Trainer → Module Groups → **Assign to candidates** searches the trainer’s eligible roster on the server, 50 names at a time. The selection survives search and page changes. Delegated groups use the trainer’s linked institute. Module Analytics and Assessment Overview use the same per-module aggregates across the roster, including progress stored against legacy learner and module IDs.

Candidate → **My Assessment Analytics** shows lifetime attempts, completions, average, best score and category totals. History has 25 attempts per page. The trend and per-assessment charts show the latest 100 graded attempts. All three report functions require an authenticated caller.

UAT commit `972234759` serves `index-BK9FHAWJ.js`; recovery snapshot `~/banking-sb/snapshots/20261219T063025Z`. The deployed SQL regression reached and assigned candidate 51, counted each enrolled candidate once and retrieved the oldest of 125 attempts with correct lifetime scores. Its fixtures were rolled back.

PROD release `v1.1.161` at `dae4594b9` serves `index-DSd_QWM7.js`. The recovery snapshot is `/data/backups/prod-v1161-20261219T063529Z` on the LMS v1 VM. The three report routes served the release bundle and sent signed-out sessions to the appropriate sign-in screen on both environments. Production asset hashes and report function privileges were verified after the switch.

GitHub `Development` commit `5b7fdd312` includes the P0–P3 pagination backport. The scoped suites passed 77 tests on Development and 71 on the production source. Signed-in UAT browser checks covered Admin candidate search, Trainer group selection and module analytics, Candidate assessment history and the return to sign-in after logout for all three roles.

## Candidate assessment list access + load settings (UAT `c86f959f0`, 19 December 2026; PROD pending)

**Live on UAT only.** Load tests on PROD copies (17–19 Dec, proctored "Cluster 5" assessment, made-up candidates) showed the candidate `assessments` list cost ~430 ms of DB CPU per request: the `Candidates can view mapped assessments` policy called `user_can_access_assessment(auth.uid(), id)` for every row, re-resolving the candidate's institute and module access each time. That capped the 2 OCPU PROD VM at ~300 concurrent candidates.

- **Migration `20261219100000_assessments_list_rls_set_based`:** new `private.my_accessible_assessment_ids()` (SECURITY DEFINER, EXECUTE `authenticated`/`service_role` only) computes the same rule set-wise once per statement — published, institute-open (no `assessment_institute_mapping` and no `institute_ids`, or the caller's institute matches), and a candidate override or `module_id`/`selected_modules` in `private.my_accessible_module_ids()`. Its CTEs are `materialized` (without that the module lookup re-ran per row: 145 ms instead of 11 ms). The policy now uses `(select …)` init-plans for `has_role`/trainer lookups and `id = any(my_accessible_assessment_ids())` for non-trainers; `Admins (assessments tab) can manage assessments` is wrapped the same way. `private.user_can_access_assessment()` is unchanged and still used by other tables. Test `supabase/tests/assessments-list-rls.sql` (rolled back; part B checks every candidate/student user, ~2 min on UAT); rollback `supabase/rollbacks/20261219100000_assessments_list_rls_set_based.down.sql`.
- **Verified:** PROD copy, all 447 users — identical visible assessments before/after; candidate list 429 ms → 5 ms. UAT: test passed for every user; site, auth and REST 200.
- **Stack settings (UAT `~/banking-sb/docker-compose.yml`, backup `.bak-loadfix`):** `PGRST_DB_POOL` 20 → 60; `GOTRUE_DB_MAX_POOL_SIZE: "40"` (a login rush exhausted Postgres `max_connections` 200); functions `ulimits.nofile` 65536 ("Too many open files" at ~1,000 submits). Applied with `docker compose up -d --no-deps rest auth functions` **then `docker restart banking-sb-gateway`** — without the gateway restart every request through it returns 502 (stale upstream addresses). Script: `~/banking-prod-plan/loadtest/lt3/patch_compose.py` (idempotent).

**Capacity with the fixes** (PROD copy, candidate saves an answer every 15 s, webcam snapshot every 20 s, two 3 MB videos):

| Server | Before fixes | With fixes |
|---|---|---|
| 2 OCPU / 12 GB (PROD today) | ~300 at once; 370 → 30% errors | **~400 sustained** (0% errors, pages < 0.35 s); 500 → no errors but pages 5–11 s |
| 4 OCPU / 24 GB | 1,000 in 60 s → 16–29% errors | **1,000 in 60 s passes** (0.1% errors, pages < 0.65 s; logins 6–10 s during the rush); gradual fast to ~1,000, slow from ~1,240 |
| 8 OCPU / 48 GB | — | **2,000 in 2 min fails** (6–8% errors at only 42% CPU) |

**Next limit — storage API.** The Supabase storage container (one Node process, ~1 core) receives every proctoring snapshot; above ~1,000–1,200 proctored candidates the gateway times out connecting to it, regardless of VM size. 2,000 at once needs snapshot uploads to go straight to object storage (signed upload URLs), storage replicas, or a longer snapshot interval. Turning LMS v2 off gave no extra capacity (it is idle; CPU is LMS v1's own work). Not done: single-request answer save (needs a unique `(attempt_id, question_id)` index and a duplicate clean-up first).

**PROD:** nothing changed. Release = cherry-pick `c86f959f0` onto `release/prod-v1.1` + `patch_compose.py` on `/opt/banking-sb` + gateway restart.

## LMS v1 high-volume data controls (UAT `2cf7e7061`, PROD V1.1.160, 18 December 2026)

**Live on UAT and PROD.** Large LMS lists and analytics no longer transfer an organisation's raw learner/activity history to a browser and reduce it there. The UAT checkout is `2cf7e7061` (a test-only follow-up to runtime commit `4b096f35a`), snapshot `~/banking-sb/snapshots/20261218T184559Z`, serving `index-MJ4NQ3y5.js`. The follow-up aligns regression assertions with the server-paged report implementation; it does not change runtime behaviour. PROD is scoped release [`v1.1.160`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.160), commit `7f70acb93` on `release/prod-v1.1.160`, with recovery snapshot `/data/backups/prod-v1160-20261218T190129Z` and entry `index-Y8QH0Scu.js`.

- **P0 — candidate directories:** Admin Candidate Management, Trainer Journey's assigned-candidate roster, and Institute Candidate Management call `candidate_directory_report`. It validates the signed-in role and institute/trainer scope in Postgres, applies search/filter/sort before paging, returns at most 100 rows (the UI requests 50), and caps nested module-progress and score detail at 20 items per returned candidate. Search input is debounced; selection and exports explicitly apply only to the current page.
- **P1 — dashboards and leaderboard:** Institute Dashboard/Analytics use `institute_analytics_report` for chart-ready aggregates. Overall and subject Leaderboards use `leaderboard_report` and page at 20 candidates rather than downloading quiz/assessment activity. The report preserves current-user and podium data without sending the entire ranked population.
- **P2 — operational analytics:** Duplicate identity audit uses `duplicate_identity_report` (10 groups per page); Error Logs show 50 direct, filtered rows per page; Error Trends, Practice Analytics and Simulation Dashboard use compact server reports. Simulation cards page at 50 packs and include no more than 20 recent attempts per pack.
- **P3 — learner history:** Assessment, quiz, coding, proctoring and profile history requests are ordered and bounded (normally 100, 200 only where a recent analytics view needs it), preventing a long-lived account from freezing its own dashboard.

The release adds four function-only migrations: `20261218133000_paged_candidate_directory.sql`, `20261218133500_institute_analytics_server_report.sql`, `20261218134000_paged_leaderboard_and_identity_audit.sql`, and `20261218134500_server_admin_analytics_reports.sql`. They use authenticated server-side authorization and bounded payloads; no table, column, enum or index was added. UAT completed its migration/build successfully. PROD rebuilt with its own environment, rehearsed the migrations in a rolled-back transaction, then applied them in one transaction during the release. All seven report functions grant execution to `authenticated` and not to `anon`; the live entry and eight checked assets match the staged hashes, and the root, Trainer, Admin and Leaderboard routes returned HTTP 200. Focused regression coverage passed 61/61 for the production release candidate.

## Add AI Topic source-citation resolver (UAT V1.1.157, PROD V1.1.158, 18 December 2026)

**Live on UAT and PROD.** The repeated **“The selected source passage did not support the new lesson”** `422` was not an LLM gateway or model-fallback failure. `generate-topics` had already received a normal response from the configured `pl/lms-long-form` route; the deterministic evidence guard then rejected it when the planner selected a short heading or narrow sentence and the lesson writer accurately taught the same concept from a different sentence in the supplied trainer source.

The resolver still tries the model-selected passage first. If that passage does not share enough substantive terms with the generated lesson and outcome, it now chooses the strongest literal passage from the **same supplied description / extracted curriculum** that does. It does not search other modules, invent a quote, or relax the evidence rule: an invalid passage id or a lesson with no supporting source sentence still returns the existing `422`. Provider outages remain distinct errors; the deterministic LLM fallback is deliberately not allowed to fabricate trainer curriculum.

UAT is commit `5275559c3` (`V1.1.157`), snapshot `~/banking-sb/snapshots/20261218T061159Z`, entry `index-DLPpyrHT.js`. PROD had advanced to V1.1.156 during release preparation, so the isolated repair was rebuilt on that exact baseline as commit `0c73a9485` on `release/prod-v1.1.158`, tagged [`v1.1.158`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.158). PROD recovery snapshot: `/data/backups/prod-v1158-20261218T062423Z`; entry `index-Bgn6sQa9.js`. No database migration was applied. In both environments the application and edge-runtime copies of `generate-topics/continuation.ts` match the release hash and the function’s CORS endpoint returns HTTP 200. The focused continuation, tool-recovery and topic-generation suites passed **22/22**; the production bundle also built successfully.

## YouTube daily-quota key failover (UAT `23ba61669`, PROD V1.1.156, 18 December 2026)

**Live on UAT and PROD.** YouTube calls now move to the next enabled, configured key when Google confirms that the current key is invalid or has exhausted its **daily** quota (`quotaExceeded`, `dailyLimitExceeded` or `RESOURCE_EXHAUSTED`). A temporary `429`, `rateLimitExceeded` or `userRateLimitExceeded` remains on the same key and follows the existing retry behaviour; it never rotates keys merely because of a burst limit.

- The shared resolver keeps the primary key plus enabled fallback slots in their configured order (maximum five, de-duplicated), without returning a secret to the browser. The change covers discovery search, AI video metadata, trainer-curriculum curation, search, AI Coach, section content, lesson/video quiz metadata and the Admin credential check.
- The local `youtube_search_quota_daily` guard is now configured for the active capacity rather than being left at the first key's 100-call allowance. At release time UAT has **2 enabled keys / 200 search.list calls per Pacific day** and PROD has **3 enabled keys / 300 calls**. The remaining available slots are not silently enabled; an administrator must save a valid, enabled key in Admin → LLM Config.
- Admin → LLM Config now explains the policy. Admin → YouTube discovery policy shows the enabled-key count and the maximum combined budget, and permits that bounded budget to be saved. The setting changes no secrets and no schema.
- Keys belonging to the same Google Cloud project still share that project's quota; failover does not create additional provider quota in that case.

UAT commit `23ba61669`, snapshot `~/banking-sb/snapshots/20261218T055528Z`, rebuilt entry `index-abXaUcyO.js`. PROD is scoped release `dde6d1d71` on `release/prod-v1.1.156`, tagged [`v1.1.156`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.156), snapshot `/data/backups/prod-v1156-20261218T060743Z`, entry `index-DPrcj7C_.js`. Both sites returned HTTP 200; the protected settings endpoint returned 401 without a session; deployed function sources and the staff UI marker were verified. The focused UAT branch tests passed 17/17 and the production-release tests 19/19, including a simulated `quotaExceeded` response moving from the primary to the next key. No live YouTube quota was consumed for verification. No migration was applied.

## Trainer module-group actions (UAT + PROD V1.1.155, 17 December 2026)

**Live on UAT and PROD.** Trainer Portal → Trainer Curriculum → Build & manage → **Module Groups** now gives each trainer-owned group named actions rather than relying on an unlabeled icon row:

- **Assign to candidates** opens the trainer's roster and grants the selected candidates access to that group.
- **Move module** moves a selected owned module into another trainer-owned group, or creates a named destination group and moves it in the same transaction. **Remove module** only removes the module from that group; it does not delete the module itself.
- **Edit group** and **Delete group** remain available only for groups the trainer owns. An admin-managed group that is shared with the trainer deliberately exposes only **Assign to candidates**: the trainer can choose their own candidates but cannot alter the administrator's group or modules.

The browser has no authority to decide scope. `assign_owned_module_group_to_candidates`, `change_trainer_group_module` and the updated `delete_module_group` lock the affected group rows, accept both historical trainer owner-id forms, verify the trainer's candidate roster and module scope, and reject a stale/concurrent move. The migration adds or replaces functions only; it does not add a table, column, index or type.

UAT deploy commit `f3fde7005`, snapshot `~/banking-sb/snapshots/20261217T170248Z`, serves `index-BNAVOcFD.js` and `ModuleGroupsManager-Dje8LMmp.js`. A rolled-back database journey exercised direct assignment, delegated-group refusal, cross-roster refusal, move, removal, new-destination creation, candidate access and deletion. Extension-free Chromium loaded the real trainer Module Groups page without a page error and showed the new assignment actions. The deployed code has `V1.1.155` in the staff footer and all five action labels in its Module Groups asset.

PROD is release commit `3245585c5` on `release/prod-v1.1.155`, tagged [`v1.1.155`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.155). It was rebuilt on the Banking PROD VM with its own environment, rehearsed against the live schema in a rolled-back transaction, took recovery snapshot `/data/backups/prod-v1155-20261217T171901Z`, applied the function-only migration, and atomically switched to `index-BrIbp5Wd.js`. The live app and all five required assets match the staged hashes. A second rollback-safe production database journey passed. An isolated release-owned trainer with an isolated group saw all five controls on the real screen with no page or Supabase API errors; the fixture was then removed.

## Trainer Modules — recovery during AI topic generation (V1.1.154)

**Generate Topics with AI** and **Add AI Topic** use `generate-topics`. If the AI returns an unreadable outline, the function requests the structured outline once more within the request’s time budget. For an unreadable full lesson, it requests the teaching sections and case studies separately, using the same source, outcomes and learning time. A second unreadable reply returns `502 incomplete_ai_response`. A refusal or provider outage goes straight to the caller.

The lesson writer keeps distinct, substantive worked examples, removes unsupported legal claims and requests each missing example in its own required field. The assembled lesson goes through the duration, example, case-study, practice, tips, takeaway and source checks. A lesson that still fails the content checks can return `422 incomplete_lesson`. Existing drafts remain available in the trainer’s open form.

On 17 December 2026, trainer browser checks in both environments added **Basis of valuation** and **Risk inspection and engineering** as Fire Insurance topics 5 and 6, and **Renewals** as Motor Insurance topic 10. Each returned HTTP 200 with 60 minutes, a matching source passage, two worked examples, three case studies, a practice task, tips and takeaways. QA loaded copies of the preceding drafts. UAT also generated the initial four Fire Insurance topics live. One UAT browser connection closed during the first continuation test. All three continuations passed on a fresh HTTP/1.1 connection. Both environments’ Module Groups and Modules screens opened in extension-free Chromium without the reported receiving-end message.

UAT serves `index-YqqQBOWS.js` from `274c24fbc` with snapshot `20261217T113958Z`. PROD serves `index-yjlAk-FZ.js` from `a671cd054` with snapshot `/data/backups/prod-v1154-20261217T115252Z`. [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.154)

## Trainer Modules — lesson depth and learning time (V1.1.153)

In Trainer Portal → Trainer Curriculum → Build & manage → Modules, initial topic generation, **Add AI Topic** and generation from an extracted module resource use the same lesson writer. The generator plans the topics before writing each one separately. A numbered curriculum with substantive teaching under its headings keeps its sequence. The writer uses the individual section, any shared instructions and the authorized extracts. Lesson titles in the section can become subheadings. Unnumbered descriptions use a source-based outline. Continued topics retain source-quote and duplication checks.

For a feasible initial outline the API divides the trainer's module minutes across the planned topics and applies the existing 20–60 minute range. An additional topic takes the module's usual topic duration. Each lesson includes a study/practice time split, detailed teaching, a practical use case, two or three worked examples, three distinct case studies, a practice assignment with a self-check, and three to five tips and takeaways each. The minimum substantive word count is 300 plus 20 words per topic minute (700 at 20 minutes, 1,200 at 45 and 1,500 at 60). The writer validates each required section separately. For regulated topics it checks numbered provisions and numeric legal time limits against the supplied text. A source that asks for a citation without providing it is a cue for the learner to verify it. It can repair deficient sections once within the request budget. If a rewrite still introduces an unverified provision or deadline, the writer removes the affected paragraph and validates the remaining lesson against every section and duration requirement. An incomplete lesson is withheld, with a reason when its peers succeed.

The review drawer for existing modules reads the complete body, learning outcomes and minutes returned by the generator. **Read lesson** opens the complete Markdown draft. Saving writes its full text into both the content and description columns and retains the topic minutes. Older responses containing only a summary are supported. Previously saved or published lessons require a deliberate regeneration and save to change.

The original 180-minute General Insurance batch contained four 45-minute topics of 394–552 words. None had dedicated examples, tips or key takeaways. On UAT, the same input generated four full topics in the original order with all 12 named lesson titles. **Add AI Topic** then added Policy administration basics. A separate 60-minute uploaded-workbook test saved three 20-minute lessons. The saved content and description fields matched the full generated Markdown for every topic. UAT commit `b895ea24b`, release entry `index-BqLNc-ke.js`, recovery snapshot `~/banking-sb/snapshots/20261217T101558Z`.

PROD release `fd1ecc992` is tagged `v1.1.153` and serves `index-Be018WRN.js`. In a temporary trainer session, the same 180-minute General Insurance brief generated four 45-minute topics containing 2,080–2,225 words each (whitespace count including headings). Every topic retained all three of its named lessons and had two worked examples, three case studies, a practice task, four tips and four or five takeaways. The fifth topic, **Policy administration basics**, also passed and had 2,076 words. Tests used drafts only and the temporary PROD trainer was removed. The UAT and release branches each passed 97 focused tests. Recovery snapshot: `/data/backups/prod-v1153-20261217T102010Z`.

## Trainer Modules — Add AI Topic (V1.1.152)

In Trainer Portal → Trainer Curriculum → Build & manage → Modules, **Add AI Topic** requests a single additional draft. The trainer form sends the current module description, existing draft titles and their learning outcomes. For a numbered syllabus whose headings match the drafts, the generator follows the first uncovered heading in source order and uses that section as evidence. For prose, or after the listed headings are covered, it looks for a distinct remaining concept, decision or exercise in the description. A single added topic uses its own 20–60 minute estimate.

The maker selects a numbered passage from the description or extracted curriculum. The function takes the original wording directly from that passage, verifies that the teaching or outcome shares its subject terms, and applies the existing content and outcome checks. It rejects repeated draft titles and previously taught outcomes. For additional topics, the maker writes the teaching body and three case studies into separate required fields. The renderer supplies their Markdown headings. A duplicate, unsupported, short or incomplete lesson can receive one corrective generation attempt. A grounded lesson that still needs editorial work is marked for review. If the prose supports no further topic, the trainer sees a notice to extend the description. Provider failures and rejected content have their own messages. Existing drafts stay in the form, and generated case-study headings render as headings in the review.

The General Insurance incident on 17 December 2026 started with four drafts from an 11,719-character brief. The next three generation requests all repeated the F1 title and the old API reported a generic grounding failure. In the V1.1.152 UAT trainer journey, successive clicks appended F5 **Policy administration basics** and F6 **Premium and finance**. Each lesson passed validation, included three case studies and cited an exact passage from its own section. The original four drafts stayed intact. A second check with nine existing titles added F10 **Systems and digital landscape**. An unnumbered description produced an address-change endorsement lesson. A single-outcome brief that had already been covered returned an empty result and a notice explaining how to extend the description. UAT commit `c71ea6d9f`, entry `index-CyI-gnoa.js`, recovery snapshot `~/banking-sb/snapshots/20261217T090644Z`.

PROD release `78cf06d36` is tagged `v1.1.152` with public entry `index-CJ5CB9Tg.js`. In an isolated trainer session, the two live clicks extended four drafts to five and six. F5 covered endorsement and cancellation. F6 used the supplied opening balance, premium debit and refund in its reconciliation example. Both responses passed the checks and each contained three case studies. The original module was never published or changed by QA. Recovery snapshot `/data/backups/prod-v1152-20261217T091010Z` contains the preceding frontend, changed application and function files, and a verified database dump.

## Corporate manager team skills (UAT and PROD v1.1.170, 24 December 2026)

A platform administrator with Job Role Mapping permission assigns a line manager under **Admin → Job Role Mapping → Corporate reporting lines**. The manager and employee must be active members of the same company. Each employee has one direct manager. Removing a reporting line revokes access to that employee's team report.

Managers open **My skill growth → View team skills** or use the link on their Trainer Dashboard. The report shows each direct report’s target role, required skill level, latest demonstrated score, dated evidence and assessment status. It shares the candidate’s graded-evidence calculation. An employee awaiting assessment has a distinct status from an employee with a graded zero.

Managers can assign an eligible module or assessment from a gap, write a practice exercise, and request an observation from a peer. The employee opens the assignment from **My skill growth**. Managers can read submitted responses and observations. Peer and manager feedback are shown separately from the demonstrated score.

On UAT, the release serves commit `62ea6eddb` and entry `index-D3AGR9Uj.js`. The public UAT workflow passed with a manager assigning an exercise and inviting a peer, an employee submitting a response, and the manager reading both results. The release checks also verified access revocation, employee isolation, dated evidence and a scored zero. The temporary test company and logins were removed. The UAT rollback snapshot is `~/banking-sb/snapshots/20261224T101614Z`. [UAT application commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/62ea6eddb8038f6996629597069035003b3a441d)

PROD serves **v1.1.170**, Git commit `326ce96fe`, from the dedicated LMS v1 VM. The team-skills migration committed on `banking_prod` at 10:37 UTC on 24 December. The public entry `index-D9j03xMz.js` and the five other checked assets matched the staged build. The production readiness check verified the four private tables, the authenticated API grants and the shared candidate score calculation. [GitHub release tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.170) · [Applied migration](https://github.com/PluginLive-Technologies/DB-Scripts/blob/818a1538c3a9f8b4e796fa703b1ec165a6cacedd/Banking%20LMS%20Corporate%20Candidate/20261224T081722Z__corporate_manager_team_skills.sql)

On the public PROD site a manager assigned a written exercise, an employee submitted a response, and an invited peer entered an observation. The manager saw both results. The observed skill retained its awaiting-assessment status. Anonymous report access was denied and the peer saw only their invitation. The release-owned accounts, tenant, practice, reviews and reporting lines were removed. PROD had zero reporting lines after the check. A corporate administrator can assign the first line under **Job Role Mapping → Corporate reporting lines**.

All seven phone and desktop browser regression checks passed together on the live build. An earlier College Today mobile check timed out and passed on its individual rerun. In a separate run Chromium reported a network change while loading a JavaScript asset during the peer check. A fresh request for that asset returned HTTP 200 and matched the staged file.

The pre-migration database backup and previous candidate scoring function are in `/data/backups/prod-v1170-before-migration-20261224T103720Z` on the LMS v1 VM. The pre-switch frontend, changed application source, release pointers and database snapshot are in `/data/backups/prod-v1170-20261224T103732Z`. Both database archives passed the archive readability check.

## Candidate skill growth (V1.1.149)

Released on UAT and PROD on 17 December 2026. Candidates see **My skill growth** on the Candidate Journey dashboard, Candidate Home, Dashboard and the college Today page. It shows gains and improvement over the last 90 days, the graded activities behind each score, and how many required skills meet the candidate’s target role. Comparing two different tasks requires comparable grading and difficulty. An unassessed skill stays unscored. The card suggests an accessible assessment or module when one is mapped.

The authenticated, read-only `public.my_skill_growth()` uses the signed-in learner’s own evidence and existing target-role configuration. Sources include mapped assessments, quizzes, coding challenges, approved simulation rubrics and eligible API labs. At rollout, PROD had a published proficiency benchmark, zero role-to-skill requirements, and zero active job roles with a list of competencies. Role progress becomes measurable as administrators configure the required skills for each role.

- UAT commit `1887b9660`, public entry `index-CI2GSgtP.js`, pre-release snapshot `~/banking-sb/snapshots/20261217T023812Z`. An authenticated candidate with two independent test simulations saw Credit risk rise from 54 to 82 and meet the role target of 80. The database passed 18 checks, including account isolation and inactive-account access.
- PROD commit `a66592bb8` on `release/prod-v1.1.149`, public entry `index-DDYHp0il.js`, pre-release snapshot `/data/backups/prod-v1149-20261217T024428Z`. The release was cut from the live v1.1.148 production tag. The prior frontend and a readable database dump are in the snapshot. The SQL rollback is `supabase/rollbacks/20261216180000_candidate_skill_growth.down.sql`. [GitHub tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.149)
- Both environments passed signed-in dashboard checks at 390 and 1280 pixels and returned HTTP 401 for anonymous report requests. PROD showed the new-candidate state. Four additional browser checks on each site used sample scores to exercise all four entry points, evidence expansion and small-screen fit. The release-owned test accounts and their fixtures were removed.

## Assigned trainer curricula stay discoverable for mapped candidates (UAT + PROD **V1.1.140**, 13 December 2026)

**Live on UAT and PROD.** In Candidate Journey → Learn → My learning, **Courses** is now shown as an unlocked link whenever the signed-in candidate has at least one published, non-academic trainer/admin curriculum assignment. This is an earned entitlement: an assignment cannot be hidden by the generic candidate-menu allow-list, selected Domain/Tech track, or plan-menu setting.

- `AppSidebar` calls the existing authenticated `my_assigned_curricula()` RPC and treats a non-empty result as the entitlement. The RPC is based on `student_has_curriculum`, so it covers direct student, cohort and institute assignments without duplicating authorization in the browser.
- The normal policy remains the safe fallback if the lookup fails or returns no rows. Unassigned candidates do not gain a menu item from this override.
- The course page continues to make its own server-side authorization check; this is discoverability only, not a new content-access grant.
- No database migration, edge function, Supabase configuration or curriculum data changed.

UAT deployed from `37f5e08a78f2916a8f1b9a35a328d58f35f6bae9`, snapshot `~/banking-sb/snapshots/20261213T101619Z`, entry bundle `index-BDy6wlCh.js` (with `AppSidebar-Bwd0GhtN.js`). The live bundle contains the `my_assigned_curricula` lookup, has no foreign environment host, and `/journey/student/tech?tab=trainer_curricula` returned HTTP 200.

Candidate verification used the established UAT QA candidate with a temporary published-curriculum assignment and a temporary candidate-menu rule that deliberately omitted `trainer_curricula`. Before assignment, **Courses** was absent; after assignment it appeared unlocked, opened the Courses route and produced no page or API errors. The exact assignment and original menu rule were restored after the check.

PROD is the scoped `release/prod-v1.1` commit `5c35cb8f78d3c5a64367d3434a0957ee3caed0c1`, tagged [`v1.1.140`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.140). It was built on the Banking VM with the PROD environment, took recovery snapshot `/data/backups/prod-v1140-20261213T103809Z`, and atomically swapped entry bundle `index-0zCb5Cbo.js`. The live release pointer and all three changed source hashes match the release manifest; the served bundle contains `V1.1.140` and `my_assigned_curricula`, has no foreign environment host, and the public Courses route returned HTTP 200. No database, edge function or Supabase configuration changed.

## Candidate Modules: on-demand certificate status (UAT + PROD **V1.1.139**, 13 December 2026)

**Live on UAT and PROD.** In Candidate Journey → Curriculum & Modules → Modules, the certificate-status panel is now compact by default so assigned module cards, filters and status controls remain visible without scrolling past a long list.

- **Certificates earned** and **In progress** are two keyboard-accessible View/Hide controls. Their details are not rendered until the learner selects one; selecting one closes the other.
- The in-progress view retains each module's completion percent and **Still to do** components. The earned view retains certificate search, secure email and download actions; when the learner has none, it explains how to earn one.
- This is a frontend-only progressive-disclosure change in `CertificateDashboardPanel.tsx`. It uses the existing `module-certificate` dashboard call and does not change certificate rules, tables, functions or Supabase configuration.

UAT deployed from `824abac6030d486a18e61cba60d552f34ab3f505`, snapshot `~/banking-sb/snapshots/20261213T100243Z`, entry bundle `index-HrbsUwzH.js`. The deployed bundle contains the compact certificate status labels and no foreign environment host; the public Candidate Journey modules route returned HTTP 200. Focused component and version tests passed (4 checks), as did focused ESLint.

PROD is the scoped `release/prod-v1.1` commit `8bd289018bd20179a33ed2c30ab9a2ca6881fced`, tagged [`v1.1.139`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.139). It took recovery snapshot `/data/backups/prod-v1139-20261213T101011Z`, built on the Banking VM with the PROD environment, and atomically swapped entry bundle `index-BmBEWkWw.js`. The live Candidate Journey asset contains **Certificate status**, **Certificates earned**, **Still to do** and the zero-certificate guidance; the public Candidate Modules route returned HTTP 200. No database, edge function or Supabase configuration changed.

## Separate Trainer and Academic Curriculum workspaces (UAT + PROD **V1.1.138**, 13 December 2026)

**Live on UAT and PROD.** The staff navigation now treats the two curriculum models as distinct workspaces:

- **Trainer Curriculum** is its own sidebar section for job-readiness courses, module groups, modules and trainer-authored content. Its source and manual builders state that they create candidate job-readiness courses.
- **Academic Curriculum** is its own college-only sidebar section, labelled **Programme Curriculum**. It builds programme and semester subjects from approved syllabi and prescribed textbooks.
- A trainer role alone cannot open the academic workspace. It is available only to a HOD, principal, academic admin, or platform admin; this also blocks mixed trainer/college accounts that lack an academic-leadership role.
- The data boundary remains separate: trainer views exclude `trainer_curricula.audience_type = 'college_academic'`; academic preparation uses the programme-scoped `curriculum_sources` and `curriculum_builds` flow. No migration, function or Supabase configuration changed.

UAT deployed from `fa440ac16915e85713905faca2dcb62eb8a19855`, snapshot `~/banking-sb/snapshots/20261213T045432Z`, entry bundle `index-C2DCeZtc.js`. The deployed bundle contains `V1.1.138`, the separate Trainer/Academic labels, and no foreign environment host. `/`, `/journey/trainer` and `/academic-curriculum` each returned HTTP 200. Focused version, sidebar and curriculum-separation tests passed (22 checks across five files before the release).

PROD is the scoped `release/prod-v1.1` commit `60ddf13a67b817d9c59817939f26e3fb8f4db8f3`, tagged [`v1.1.138`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.138). It took recovery snapshot `/data/backups/prod-v1138-20261213T050749Z`, built on the Banking VM with the PROD environment, and atomically swapped entry bundle `index-Qjfef_2r.js`. The live Trainer Journey bundle contains **Trainer Curriculum**, **Academic Curriculum** and **Programme Curriculum**; the staff version chunk contains `V1.1.138`; the current entry bundle has no UAT, DEV, localhost or hosted-Supabase origin. `/`, `/journey/trainer` and `/academic-curriculum` each returned HTTP 200. No database, edge function or Supabase configuration changed.

## Source-grounded trainer curricula (UAT `744456384` / `2bfcea40e`, PROD `v1.1.137` `d6d405881`; 13 December 2026)

**Live on UAT and PROD.** Trainers and admins can create a source library, review a versioned topic-map
derivative, map trainer video before any external option, and publish only a reviewed source-grounded version.
Candidates see the active version only in **Courses**, with Read / Board / Listen, trainer-source references, video
provenance and a ten-question mastery flow. The migration and edge functions are required alongside the frontend.
See [banking-source-grounded-curricula.md](banking-source-grounded-curricula.md) for the data model, RLS boundary,
quota behavior and verification.

PROD is the scoped [`v1.1.137`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.137) release
on `release/prod-v1.1`. It took recovery snapshot `/data/backups/prod-v1137-20261213T044005Z`, built on the Banking
VM with the PROD environment, applied the derivative-access migration, and installed the two new inspection/discovery
edge functions. The migration was rehearsed first inside a rolled-back PROD transaction. The deployed bundle has no
foreign environment host; all 27 application hashes and five function paths were verified. The three new endpoints
return 401 unauthenticated, and the public candidate route passed a browser smoke with no page or LMS-host errors.

There are currently zero active source-derived curricula or assignments in PROD. This release does not publish a
course or spend AI/video quota; the first real candidate source-course journey begins only after a trainer reviews and
publishes a derivative. The assigned candidate journey itself was exercised with disposable data on UAT, then cleaned.

> **UAT and PROD use separate self-hosted Supabase-compatible stacks.** UAT is on `uat.pluginlive.com`; PROD banking
> is on `Pl-Prod-Banking` (`130.210.28.66`), app `/opt/banking/app`, stack `/opt/banking-sb`, database `banking_prod`.
> Public PROD API origin: `https://lms.pluginlive.com/sb`. Do not deploy this app to the general K8s production server
> or the old hosted project `kbwjokmmzkgjwiqelrdc`. Preserve each environment's own secrets and rebuild on its VM.

## Staff build-version footer (UAT **V1.1.136** `2bfcea40e`, PROD **v1.1.136** `97a357840`, 13 December 2026)

The left footer of the **Admin** and **Trainer** journeys shows a human-readable release label, for example
`Version V1.1.136`. It is deliberately absent from candidate menus. `src/lib/releaseVersion.ts` is the single
staff-visible release value; `VITE_APP_VERSION` can override it only with a semantic value such as `V1.1.136`.
Invalid, blank, or Git-revision values are rejected and fall back to that release value, so staff never see a
commit hash. The label is static client-side text — it makes **no Supabase request**, so an API or auth outage cannot
hide or change it.

UAT was deployed from `2bfcea40e` (snapshot `~/banking-sb/snapshots/20261213T032652Z`, bundle
`index-E_oshUEM.js`). `https://banking.uat.pluginlive.com/journey/trainer` returned HTTP 200 and its deployed
`SidebarVersion-CTu6_SZS.js` chunk contained `V1.1.136`, not `598c2ec39634`.

PROD is the scoped cherry-pick `97a357840` on `release/prod-v1.1`, tagged **`v1.1.136`**. It changed only the
four runtime files for the footer, took the full recovery snapshot
`/data/backups/prod-v1136-20261213T033357Z`, and atomically swapped the frontend bundle
`index-D_5HpskQ.js`. `https://lms.pluginlive.com/journey/trainer` returned HTTP 200; its deployed
`SidebarVersion-BoYwygpv.js` contains `V1.1.136` and not the old revision. Tests:
`src/test/appVersion.test.ts`, `src/test/sidebarNavigation.test.tsx`, `src/test/trainerSidebarVersion.test.tsx`
(14 checks on the PROD release branch).

## Quiz answer-key protection and simpler learner navigation (UAT `598c2ec39`, 12 December 2026)

**UAT only; PROD is unchanged.** Snapshot: `~/banking-sb/snapshots/20261212T180209Z`.

- The shared `quiz_question_bank` contains answer keys. Candidate PostgREST read/write policies were removed; its only
  permissive authenticated policy is now **Staff manage question bank**, with the existing curriculum-staff/institute-role
  authorization. The restrictive learning-reuse guards remain. `anon` cannot call the new quiz RPCs; an authenticated learner
  gets zero Question Bank rows. Staff Question Bank consoles are unchanged.
- `ai-quiz` now always creates a `coach_quiz_sessions` record and returns only the question text, choices and `session_id`.
  The client submits all choices to `coach_submit_quiz_v1`; the server calculates the score, stores that learner's review
  material in their own `quiz_attempts.answers`, and only then returns correct answers and explanations. A lost submit response
  returns the same saved result instead of creating a second attempt. `module_quiz_bank_count_v1` exposes a count for an
  accessible module without exposing question rows.
- Candidate navigation no longer offers **Question Bank**. It was a direct answer-key route; learners use **Quiz Practice**
  and module quizzes instead. The candidate sidebar is now Today → Learn → Practise → Progress → Me → More, with 44 px
  touch targets on phones, a keyboard-visible expander, a skip-to-content link and real buttons for Knowledge Hub bookmarks.
- Verification: TypeScript and Vite build passed; 57 focused checks passed, including the RLS integration check and
  server-grading component check. Post-deploy, UAT returned HTTP 200, had only one permissive Question Bank policy, and a
  simulated authenticated learner saw zero bank rows.

## AI review everywhere: maker, hallucination guard, independent checker (UAT `1d80380fb`..`e4fb433eb`; PROD `v1.1.132` `42ebed9b5` + `v1.1.133` `0c722d12e`, 12 December 2026)

Shared code: `supabase/functions/_shared/ai-review.ts` — `guardQuotes` (code-only: a claim survives only if its quote is
word for word in the source), `checkClaims` / `reviewClaims` (second AI on the gateway, task `pl/lms-general`, strict JSON;
only explicit "keep" survives, a missing verdict is a drop), `scoresAgree` (two scores within 20% of max), `strayNumbers`
(numbers a report states must exist in its data). An outage (`ReviewUnavailable`) is never a pass.

| # | Feature (function) | Maker must | Guard + checker | Disagreement / outage |
|---|---|---|---|---|
| 1 | Written / video / coding answer grading (`grade-assessment-attempt`) | quote the learner's answer for each mark | second grader re-scores | held for trainer review (`grading_status` pending, "Awaiting trainer review: …"), not auto-scored; MCQ unchanged |
| 2 | Assessment question generation (`generate-assessment-questions`) | quote the topic / JD / module text | checker answers each question blind; different answer or "ambiguous" → dropped | short batch returned with `message`; outage 503; now requires sign-in |
| 3 | AI interview scoring (`ai-interview` grade) | quote the transcript per score / strength / weakness | re-score + claim check | maker score kept, `review_status: needs_human_review`, `score_verified: false` (response only; no DB column) |
| 4 | Reports (`assessment-report`, `ai-cohort-insights`, `ai-analytics`) | quote the data for every statement | stray numbers dropped, quote guard, checker | unsupported statements removed; outage → facts-only report / 503 (`ai-analytics`); cached report reused only when `review.status = checked`; `ai-analytics` now requires sign-in |
| 5 | Proctoring (`analyze-proctoring`) | analyst quotes the session record | only non-Good / High / "Reject" verdicts get a second check; the checker cites a numbered evidence line (`L3`), not a copied quote (copied quotes drifted and left every flagged verdict pending) | disagreement or outage → `proctoring_status = pending` with a "needs review" note (checker reads the text record, not the images) |
| 6 | Module grouping, topic matching (`ai-group-modules`, `match-topics`) | refs + quote of the module / item text; now on the gateway | unknown refs / quotes dropped, checker | unapproved stay `ungrouped` / unmatched; both require sign-in |
| 7 | Course from content, trainer curriculum (`build-curriculum-from-content`, `generate-trainer-curriculum` full) | quote the uploaded text (PDF text layer now read) / the requirement line | guard + checker per topic | dropped topics never saved; nothing left → 422; outage 503; topic `metadata.evidence` keeps the quote |
| 8 | Robo faculty class + class quiz (`robo-faculty`) | each fact sentence quotes syllabus / approved lesson text | guard + checker; quiz blind-answer checked (pool key `checked-v1`) | unsupported sentences removed; outage 503, nothing saved. Courses with little approved text get mostly questions |
| 9 | AI Coach quiz / plan, Document Tutor (`ai-coach`, `document-tutor`); chats | quiz made as structured JSON on the gateway (`coach-quiz-maker`, then rendered to Markdown by code — a free Markdown quiz sometimes parsed to nothing); plan fetched whole; chat answers cite `[Module: …]` / `[page N]` | quiz blind-answer checked; plan / tutor lines citing unknown titles / pages removed with a note | quiz outage → "could not be double-checked"; streaming chat (coach, personal coach) = prompt citations only |
| 10 | Code review, API-lab explain (`ai-code-review`, `api-lab`) | quote the real run output | code runs first on the sample input; claims without a run quote dropped | cannot run → "Not verified by running your code"; code review now requires sign-in |

Live UAT check 12-12 (kit `~/banking-checks/ai-review/live.cjs`, throwaway attempt copies, cleaned): all 10 pass —
grading agreed 5/5 and 2 vs 1.5, interview strong 8.8 verified / weak 1.4, report checker dropped 1 of 9 statements,
proctoring "Poor" confirmed by checker, off-topic video left unmatched, course-from-content 5 topics with stored quotes,
code review ran the code (output "3" vs expected "6"). Not changed: `ai-mentor` (no learner material), `api-lab-agent`
(trainer drafts, already run-checked), `ai-video-suggest` (hold).

End-to-end transaction kit (UAT): `~/banking-checks/ai-review/e2e.cjs` — trainer generates questions → assessment → candidate
starts, answers, submits, is graded → reviewer saves held answers (`save_assessment_review_v1`) → candidate report →
proctoring; `node e2e.cjs cleanup` removes it. MCQ keys are saved as `correct` (option index), as AssessmentCreator does.
PROD read-only check: `~/banking-checks/ai-review/prod-check.cjs` (no grading / report / proctoring / robo writes).

## Learning path: maker, hallucination guard and checker choose every module (UAT `76a333ee1`, PROD `v1.1.130` `8d2a89e57`, 12 December 2026)

Every learning path, whether new, repaired on load, an AI candidate path, or the admin "Map modules with AI" suggestion,
now goes through one review in `_shared/learning-path-agents.ts`:

1. **Pool.** Every published module the person can open, best word-match first, with up to 8 topic titles each (max 220).
2. **Maker** (AI). Picks at most 10 modules in study order. For each pick it copies the exact role/JD words it serves
   (`requirement`) and the exact module words that prove it (`evidence`), with a relevance score.
3. **Hallucination guard** (code, `guardPicks`). Drops a pick if its module is not in the pool, its requirement is not in the role,
   competencies or JD, or its evidence is not in the module's title, description or topics. A quote may list items
   joined by commas or "..."; every item must be found. Also drops repeated titles and relevance below 60.
4. **Checker** (a second, independent AI call, `applyVerdicts`). Keeps a module only on an explicit keep with relevance of 70
   or more. A missing verdict counts as a drop.
5. **Nothing passes → no plan.** HTTP 422 `NO_MATCHING_MODULES`, and the learner keeps their current path. If the AI is
   unavailable: HTTP 503 `PATH_REVIEW_UNAVAILABLE`, and nothing changes. There is no word-matched or unreviewed fallback anywhere.
6. **"Modules not found"** (UAT `0fd435d66`, PROD `v1.1.131` `8995699ce`, 12 December 2026). Every no-match answer starts
   with "Modules not found." — `ai-learning-path` (`NO_MATCHING_MODULES`, `NO_MODULES_ASSIGNED`), `map-role-modules` 422 and
   `generate-candidate-path` (`GOAL_CURRICULUM_REQUIRED`). The student toast title is "Modules not found" for those codes
   (an AI outage still says "No plan created … try again"); the admin job-role AI map shows "Modules not found. Add some
   manually." Tested 12-12 on UAT with 5 Domain, 5 Tech and 3 unrelated roles (Pastry Chef, Civil Site Engineer, Staff
   Nurse) on both the student path and the admin JD mapping: domain/tech roles got only on-topic modules, unrelated roles
   got "Modules not found". Kit: `~/banking-checks/lp-agents/matrix.cjs student|admin <email>`.

- **Admin role mappings are a hint, not a pass.** Mapped modules are listed first and marked `mapped_by_admin`. The review drops
  irrelevant ones and can add relevant unmapped ones. `review.mapping` = {mapped, kept, dropped, added}.
  In Admin → Job Role Mapping, "Map modules with AI" sends the current rows (`currentModuleIds`); the toast names what was
  removed and how many were added. Staff still save.
- The review result is saved in `learning_paths.metadata.review` (student) and `candidate_learning_paths.metadata.review`.
- AI calls go through `askLmsGateway` (task `pl/lms-general`, json_schema; module tag `<function>:<agent>`). About 16k
  input tokens for the maker and about 1-2k for the checker. Usually 4-9 s.
- Removed: the client `buildRoleMappedPath`, `rankedPlanModules`, `readAiPlan`, `designerPrompt` and `catalogForTrack`.
- Borderline modules (for example "Advanced Banking" for Credit Analyst) can differ between runs. Clearly unrelated ones never passed.
- UAT and PROD had no job roles yet (0 roles, 0 mappings, 12 December 2026).
- PROD v1.1.130: snapshot `/data/backups/prod-v1130-20261212T065805Z`, no database change. Checked with the full-catalogue learner (…5335): Credit Analyst 6, Software Test Engineer 4, Pastry Chef none.
- Tests: `src/test/learningPathAgents.test.ts`. Kits in `~/banking-checks/lp-agents`: `live.ts` (agents on a learner's
  catalogue), `fn.ts` (real handler, read-only) and `ui.cjs` (student page and admin mapping screen).

## Learning path: role mapping, week-by-week plan, trainer plans (UAT `263c38c0d`, PROD `v1.1.122` `76935c483`, 11 December 2026)

> **Replaced on UAT and PROD (v1.1.130) by the review above, 12 December 2026.** Points (1) to (3) and the ranking fallback below are history.

`/learning-path` picks modules in this order: (1) modules staff mapped to the job role, on the mapped weeks; (2) the AI's choice
from the modules this learner can open; (3) if AI is unavailable or unusable, the learner's own modules ranked against the role.
Nothing fitting = a clear message and nothing saved. Rules live in `supabase/functions/_shared/learning-path-plan.ts` (used by
`ai-learning-path`, `map-role-modules`, `generate-candidate-path` and the app).

- **Ranking:** configured skill tags win when any match; otherwise the role name (and description / JD) is compared with module
  title, group and description. Job-title words (officer, analyst…) are ignored. No hard-coded role lists.
- **Two module tables:** `modules` + `admin_modules`. A builder copy (`source_module_id` or same id) is listed once; `aliases` resolve either id.
- **AI answer:** modules are offered as M1, M2…; an unknown ref is skipped instead of discarding the plan. The reason for a
  fallback goes to the function log (and `X-Learning-Path-Fallback`), never to the learner.
- **Weeks:** modules are spread evenly over the weeks; the page shows every week, sharing a module's topics until the next one
  starts (`src/lib/weeklyPlan.ts`). Every study/quiz milestone opens its module.
- **Old plans:** placeholder or "A deterministic … roadmap" plans with no ticks rebuild when opened. Semester score plans and
  syllabus units are never rebuilt.
- **Admin → Curriculum Setup → Job Role Mapping** (`job-roles` tab; no admin had this permission before). "Map modules with AI"
  needs only the role name. Mapping does **not** grant access: the learner's plan says how many mapped modules are not assigned yet.
  If staff set a learner's job role, the page offers that plan.
- **Trainer / admin / institute → Learning Paths:** cohort paths save as drafts; once published, learners see them under "Plans from
  your trainer" and start their own weekly copy. Reach: a trainer's own candidates, an institute's own students, or everyone for an
  admin, narrowed by institute / department / degree. Trainers can also generate AI paths for their own candidates.
- **Migration** `20261211140000_learning_path_wiring.sql` (DB-Scripts `4f037f3`). It drops `job_role_modules_module_id_fkey`, so ship it with
  the code. PROD uses its existing global `litellm` row
  (`pl/robo-faculty`); without a gateway row plans use ranking only. PROD's `map-role-modules` calls `callLlmChatCompletion` because PROD
  has no `_shared/lms-gateway.ts` yet: take the UAT version when the gateway-only release ships there.
- **Checks:** `supabase/tests/learning-path-wiring.sql` (rolled back), vitest `learningPathPlan`, live kit
  `~/banking-checks/learning-path/lp-e2e.cjs` (28 checks, removes its own data). UAT snapshot `20261211T083838Z`; PROD backup
  `/data/backups/prod-learning-path-20261211T085915Z`, PROD check `prod-check.cjs` (no admin account, nothing visible to users).

## Corporate candidate journey: default certificates, weekly reminders, due dates (UAT `8684ccd61`; PROD `v1.1.111` `6d0fff9c0`, 9 December 2026)

From the corporate candidate journey review (PROD: 784 corporate candidates, 63 ever signed in, 16 active in 30 days, 0 certificates).
Branch `feat/corp-candidate-journey-20261209`; migration `20261209140000_corporate_learning_reminders` (DB-Scripts `Banking LMS Corporate Candidate/`).

- **Explainer video is watch-only for learners.** The home card (`VideoPreview`) only plays a ready video or says "coming soon".
  `generate-video` now uses the `staff` caller policy: learners get 403, so no learner can start a paid generation.
- **Corporate default certificate.** A learner whose `students.institute_id` is an `organization_type = 'corporate'` institute
  earns a certificate on every module unless a person saved settings for that module (`module_certificate_config.updated_by`
  set). Saved settings always win, including Off and the institute list. On first issue for an unconfigured module the server
  inserts a **system row** (`is_enabled = false`, no `updated_by`) that only holds the certificate number; it reads as Off for
  everyone else. Completion is the usual server evidence (`module_item_progress`, graded quizzes, simulations, assessments),
  never the browser-written `student_module_progress.completed`. Code: `corporateDefaultConfig` / `learnerInstitute` in
  `_shared/module-completion.ts`. The admin settings screen still shows such modules as Off, and saving there switches the
  corporate default off for that module. My Certificates tells corporate candidates "No certificates yet" with a link to their modules.
- **Weekly progress email** (`corporate-learning-reminders`). The weekly digest runs on PROD on Mondays at 09:30 IST. UAT holds real client email
  addresses and has no weekly digest job. Per corporate candidate with a login, not opted out, status not inactive/rejected and
  institute active: % done, next module (soonest due, else furthest along) and its first topic, due/overdue wording, link.
  Email goes through the platform provider, event key `learning_reminder`. WhatsApp only when an approved template is saved
  under `llm_provider_configs` `application_feature = 'learning-reminders'`, `provider_key = 'msg91_whatsapp'` (none yet).
  `claim_learning_reminder_v1` claims each send before it happens: one per candidate, week and channel; failed ones retry on
  the next run, pending ones never. A run stops after 240 s with `more: true`; `infra/cron/corporate-reminders-weekly.sh`
  loops. Admins can preview with `{"dry_run": true}` (optional `institute_id`, `user_id`); real sends need the service key.
  Candidates switch it off on **Reminders** (`learning_reminder_optout`).
- **Due dates.** `user_module_access.due_on` and `pending_module_access.due_on` (carried on first sign-in). Trainers set one in
  the Module Builder assign dialog; it updates only grants that trainer made. Smart Reminders lists modules due within 14 days.
- **Clean-ups.** Home "next up" topic comes from the list the module page shows (catalogue topics first). A `?topic=` the
  page does not list keeps the first topic open. First-sign-in welcome before the privacy notice for learners (staff and
  returning users skip it). Data: assessment `4e8eee84` title and module `64cc2b95` "Life Insurnace" typo fixed.
- **Grants.** UAT `sql/05_sensitive_columns.sql` revokes the blanket `03_grants` access on `learning_reminder_log` (server
  only) and limits `learning_reminder_optout` to select/insert/delete. Note: `03_grants` gives `authenticated` TRUNCATE on
  most public tables on UAT and PROD (not reachable through PostgREST; open item).
- **PROD:** published with `/tmp/cr-stage` (stage + publish; snapshot `/data/backups/prod-corp-candidate-20261209T095200Z` incl. DB dump).
  Cron on the PROD VM: `0 4 * * 1 … /opt/banking-sb/corporate-reminders-weekly.sh`, log `~/logs/corporate-reminders.log`.
  First run Monday 14 Dec 2026; dry run on release day: 79 candidates with modules, 59 reminders, 20 all done. Email provider
  `pluginlive_relay`. `/opt/banking-sb/sql/05_sensitive_columns.sql` has the same reminder-table revokes as UAT.
- **Backfill on learning time (PROD 9 Dec 2026, approved by Kushal).** Of 35 corporate candidates with browser-"completed"
  modules, certificates were issued where server-recorded time (`learning_time_event`, not the browser-written
  `student_usage_daily`) reached the module's `learning_minutes`: 8 Bank of America candidates on "US Banking & Mortgage
  Operations" (60 min), `PL-BANKIN101-2026-000001`–`000008`. Their `module_completion.progress_snapshot` has
  `basis: learning_time`. Held: Srushti Garala (65 min but 0/5 topics read). All other "completions" had little or no
  recorded time (TNS India, Pluginlive, Unity Bank: zero). Before issuing, the certificate chip was fixed to say
  "Assessment Passed" only when passed (UAT `e65face6c`, PROD `v1.1.112` `35447e01a`); these certificates show e.g. "Assessment 0/1".
- **Checks:** `supabase/tests/corporate-reminders.sql` (rolled back), vitest `learningReminder`, `weeklyProgressEmail`,
  `privacyWelcome`, `moduleCompletion`; UAT before/after crawls `~/banking-checks/student-journey-review/after6`.

## Trainers rename their own modules (UAT `52dc998b3`; PROD `v1.1.103` `e889dd26a`, 7 December 2026)

- **Where:** Trainer Portal → Curriculum Setup → **Modules** (`/journey/trainer?tab=modules`). Each module the trainer
  created has a pencil **Edit** button (`aria-label="Edit <title>"`) next to Delete. It opens **Edit module**
  (`EditModuleDetailsDialog`): title 3–200 characters (spaces collapsed), description up to 2,000 characters.
  Admins see Edit on every module.
- **Who owns a module:** `admin_modules.trainer_id`, else `metadata.trainer_id`, else `metadata.created_by_trainer`
  (`src/lib/moduleOwnership.ts`). Global and group-mapped modules show no Edit button for trainers.
- **Save path:** updates `admin_modules` first; if no row matched, it tries `modules` (the legacy catalogue).
  If neither updates, it shows "Trainers can rename only modules they created."
- **Database guard (needed):** the existing `admin_modules` update policy lets a trainer update every module in scope.
  Migration `20261207160000_trainer_module_rename_guard` adds `private.guard_module_details_owner()` with triggers
  `trg_admin_modules_details_owner` / `trg_modules_details_owner` (`BEFORE UPDATE OF title, description`).
  A trainer-only user who is not the owner gets **42501** "Only the trainer who created this module can rename it".
  Admins, taxonomy editors and the service role are not affected, and other trainer updates (publish state, topics)
  are unchanged. DB-Scripts: `Banking LMS Trainer Module Rename/20261207T125052Z__trainer_module_rename_guard.sql`.
- **Verified:** UAT browser E2E 11/11 (rename, persists after reload, title restored, API rename of the global module
  "Microsoft Excel" → 403). PROD read-only E2E 7/7 (trainer with 19 own modules: 19 Edit buttons, none on the global
  "Wealth Management Industry Overview", API rename → 403). The owner's rename was run in a rolled-back transaction
  (1 row). PROD snapshot `/data/backups/prod-trainer-rename-20261207T124625Z`; the stage dir
  `/opt/banking/staged-trainer-rename-e889dd26a` publish.sh drops the triggers on failure.
- **Test kit:** `~/banking-checks/trainer-rename/e2e.cjs` (`READONLY=1` on PROD). Test-only: it removes the privacy
  consent modal from the page instead of recording consent for a real trainer.

## AI / LLM routing (UAT + PROD 2026-12-11)

**PROD runs the same setup as UAT since `v1.1.126` (`abd8d271f`)**; the PROD column and "PROD order" below describe the state before it. Rows:
`litellm-central/lms-v1-gateway-rows-prod.sql`. One difference: PROD's video listening step keeps its 60 s clip and sends it to
`pl/banking-video-check` (UAT watches the whole video; that checker work is on PROD hold). Checked live on PROD: topics, interview, mentor,
transcription, assessment questions, role mapping, video suggestion. Not exercised on PROD: a curriculum build from an uploaded file.
**v1.1.127 shipped on top minutes later, so restoring this snapshot would also remove it: revert the four gateway commits instead.** Original rollback, in this order: restore `functions.tgz` from `/data/backups/prod-v1126-20261211T153718Z` and recreate the functions container, then restore the
rows from `private.bak_llm_provider_configs_20261211` (file copy: `/data/backups/prod-llm-gateway-only-20261211T153515Z`).

Functions read `llm_provider_configs` (Admin → LLM and System Config) through `_shared/llm.ts`: the feature's own rows →
`global` rows by priority → placeholder. Rows reload every 30 s; no deploy is needed.

**UAT accepts gateway (`litellm`) rows only for text AI.** Direct OpenAI/Gemini/other rows and environment keys are
ignored for text, so enabling one in the admin screen has no effect. With no gateway row, features report that AI is
not configured. PROD does the same since v1.1.126.

| Calls | UAT | PROD |
|---|---|---|
| Features without their own row (quiz, coach, grading, MCQs, proctoring review…) | `global` litellm row, priority 0, `pl/lms-general` | `global` litellm row, `pl/robo-faculty` (20 s per model), then direct providers |
| `ai-interview`, `generate-topics` | own litellm rows, `pl/lms-long-form` | through `global` |
| `build-curriculum-from-content`, uploaded-video notes in `ai-content`, `map-role-modules` | `_shared/lms-gateway.ts` → `pl/lms-document-read` / `pl/lms-media-read` / `pl/lms-general`; no direct-provider path | direct Gemini; `map-role-modules` returns "AI is not configured" (needs a Lovable key) |
| Direct chat rows (global lovable/openai/nvidia/deepseek/glm, `simulation-turn` gemini, `transcribe-audio` gemini) | disabled | enabled |
| `ai-video-suggest` (suggests), `ai-video-checker` (checks) | gateway: `pl/lms-video-search` (GPT), `pl/lms-video-check` (Gemini) | direct GPT-5 and Gemini 2.5 Pro |
| `ai-video-listen` | gateway: `pl/banking-video-check` | direct Gemini |

`_shared/lms-gateway.ts` takes the URL and key from the `global` litellm row, so keep that row. It refuses cut-off or empty
answers with a message for the user.

**Still direct on UAT (not text):** speech (Deepgram, Sarvam, ElevenLabs, Gemini voice and transcription) and video
generation (Veo, Runway). The global **gemini** row and `GEMINI_API_KEY` stay for these only.

**If the whole gateway is down, text AI is unavailable.** There is no direct backup any more; fallbacks live inside the gateway.

**Video suggestions:** the video pick audit stores the model that answered (from the `x-litellm-model-group` header).
On the same four topics GPT-6 Luna wrote search queries comparable with GPT-5's in 1–2 s instead of 16–28 s.

**Model choice:** for curriculum builds gemini-2.5-flash wrote lessons of about 110 words against about 220 on the earlier
gemini-3.6-flash, so those tasks run gemini-3.8-flash (about 225 words on the same source).

**Known gap (older than this change):** curriculum builds save no quiz questions. `checkMcqQuality` expects `correct`, the
builder returns `correct_index`, so every question is rejected. All AI-built curricula on UAT have 0.

- Code: UAT `f2910b5c2` (snapshots `20261211T054738Z`, `20261211T055725Z`, `20261211T070419Z`). Rows: `litellm-central/lms-v1-gateway-rows.sql`, then `lms-v1-gateway-video-rows.sql`.
- Rollback of rows: `~/banking-sb/snapshots/llm-gateway-only-20261211T054857Z`. Video rows: `llm-video-rows-20261211T065632Z`. Policy: `~/litellm/policy-backups/tasks-20261211T053304Z.json`.
- Checks: `~/banking-checks/lms-gateway-20261211` on DEV (`gw.py` gateway with real files, `live.cjs` the live functions, `vlive.cjs` video suggestions).
- **PROD order:** register all `pl/lms-*` tasks and `pl/banking-video-check`, grant the key, add the gateway rows, and only then ship the code (it ignores direct rows).

## PROD AI gateway: topic generation moved to the v2 gateway, 5 December 2026

**Symptom (PROD, Admin → Modules):** `ai-content` returned 422 and then 504 ("source checker unavailable").
**Cause:** `ai-gateway.prod.pluginlive.com` still resolves to the **old frozen PROD cluster (152.67.29.77)**. That
cluster's LiteLLM rejects `pl/banking-topic-content` with "Unknown centralized LLM task". `ai-content` then fell
back to a direct Gemini row with thinking enabled. The 4,000-token reviewer call spent every token on reasoning
(`reasoning_tokens: 4000`, `finish_reason: length`), causing the 422, and the retry ran past 300 s, causing the 504.
`pl/banking-curriculum` (`generate-trainer-curriculum`) was missing for the same reason.

**Fix (no code change):**
- **Tasks:** `pl/banking-topic-content` (gemini-3-flash-preview low → gemini-3.8-flash medium, 60 s) and
  `pl/banking-curriculum` (gemini-2.5-flash reasoning disable → gpt-6-luna, 120 s) were added to the v2 gateway
  policy. ConfigMap `litellm-files` in `pl-ai`; backup `~/pl-v2-setup/backups/litellm-files-20261205T110459Z-pre-banking-tasks.yaml`;
  rollout restart.
- **v2 key:** `banking-app-prod-v2`, restricted to the 12 LMS tasks (`~/pl-v2-setup/envkeys/banking_app_prod_v2_vkey.txt`).
- **Provider rows in `banking_prod.llm_provider_configs`:**
  - `ai-content` now points at `https://ai-gateway.v2.pluginlive.com/ai-gateway/v1` with the new key.
  - A new `generate-trainer-curriculum` row uses the same URL and key.

  Backup: `/data/backups/prod-llm-gateway-v2-20261205T110857Z`.

**Verified:**
- Normal and forced-fallback calls returned 200 for both tasks on v2. The key gets 403 for tasks outside its list.
- A full 5-topic `ai-content` run on the Wealth Management Sales module returned 200 in 14 s.
- The admin saved 3 topics on PROD at 11:06–11:09 UTC.

**All 8 LMS gateway rows moved to v2 the same day (release `v1.1.87`):** `ai-content`, `generate-trainer-curriculum`,
`simulation`, `simulation-turn`, `generate-image`, `image_generation`, `college-assignment-writing` and
`bulk-export-worker` now point at `https://ai-gateway.v2.pluginlive.com/ai-gateway/v1` and use key
`banking-app-prod-v2`. The key can call the 12 LMS tasks and `gemini-2.5-flash`. The LMS no longer uses the old
frozen gateway. The switch and its checks are in the repo under `infra/llm-gateway/`:
- `apply_gateway.sql`: the key is passed when the script runs and is never stored.
- `check_gateway.sh`: calls every task normally and with a forced fallback, plus one image.

Backup: `/data/backups/prod-llm-gateway-v2-all-20261205T113016Z`.

Verified on PROD:
- Every task returned 200 on both its primary and fallback model.
- `generate-image` returned an image through the function. The gateway is its only enabled image provider.
- The `elevenlabs-tts` Hindi line (persona route) returned 200.
- The college writing check was not run on PROD, because it writes onto a real student submission; its task passed
  on v2.

`simulation-turn` still has its direct Gemini backup row (priority 2).

**Also:** the CSP (report-only) `media-src` now allows `data:`, for the audio-unlock clip
(`/etc/nginx/snippets/lms-security-headers.conf`, backup `.bak-*-media-data`).

## Trainer edit of own candidates back on UAT, 5 December 2026 (UAT `28ed05019` + `56806498c`)

**Trainer → Manage Candidates has a per-row Edit again on UAT.** UAT's 15 November rewrite (`2bf2c0bc9`) dropped
it; DEV kept it (`e40d58bc1`). Trainers can edit the following fields on the `students` record:

- Name, email and mobile (required). Email and mobile are validated the same way as onboarding.
- College and location.

The **Inst / Corp** field is read-only and comes from the trainer's admin mapping. Row-level security
(`students_update_scoped`) decides who can edit. A trainer can edit candidates they onboarded or candidates in
their mapped institute. The screen now requests the updated row. An empty result therefore displays "You can't
edit this candidate" instead of a false success. Verified live on UAT:
- A trainer's own candidate returned its row.
- Another institute's candidate returned `[]`.

Both writes used the existing values.

Four outdated wording tests were also updated (`lazyWithRetry`, `adminRosterPagination`, two in
`moduleCoachContextSwitch`). The same test commit is on `Development` (`66b369305`). PROD: not done.

**PROD data note:** Prescilla James Dantas's attempt `9ffd6fa2` (2 December grading incident) was re-graded on
PROD on 5 December. MCQs scored 14 of 35 (overall 23%). Three descriptive answers and one video answer are waiting
for trainer review, so the attempt stays `pending`. Backup: `/data/backups/prod-regrade-9ffd6fa2-*`.

## Realtime live updates and the video-review retry fix: DEV, UAT and PROD (`v1.1.84`), 4 December 2026

**Realtime `postgres_changes` now works on every banking stack.** It had never worked on the self-hosted DB, so
notifications, export jobs, trainer roster, proctoring and the other 13 `.on("postgres_changes")` screens only
updated after a refresh. PostgreSQL logged a steady stream of `could not access file "wal2json"` and
`relation "realtime.subscription" does not exist` errors (PROD 1,477, UAT 3,912 in the sampled logs). Causes:
`pgvector/pgvector:pg16` lacks `wal2json`; the `realtime` schema was never created; and `supabase_admin` is not a
superuser, so Realtime's tenant migrations stopped part-way.

Each stack now runs:

- **DB image** `banking-sb-db:pg16-wal2json`, built from `db/Dockerfile` (pgvector plus `postgresql-16-wal2json`).
  Installing the package moved the server from PG 16.13 to 16.16, which uses the same on-disk format.
- **Two new `db` command flags:** `output_plugin_libraries=wal2json,pgoutput`, because PG 16.14 and later reject
  output plugins that are not allowlisted, and `max_slot_wal_keep_size=2GB` as a backstop. Both Realtime slots are temporary.
- **`sql/06_realtime_schema.sql`**, which is idempotent and runs on every `deploy.sh` after `03_grants`. It creates
  the `realtime` schema owned by `supabase_admin` and grants:
  - `SET` on `log_min_messages`
  - `supabase_realtime_admin` with ADMIN and INHERIT
  - `USAGE` on every schema
  - `SELECT` on `public` tables

  Without the last two grants, `subscription_check_filters` rejects filtered subscriptions as an "invalid column".
  Learner visibility is still decided by RLS.
- **Realtime tenant migrations:** 59 rows in `realtime.schema_migrations`. Realtime does not retry them by itself;
  run the rpc from `infra/selfhost-db/README.md`.

Source: `infra/selfhost-db/` in the repo; DB-Scripts `Banking Supabase to Postgres/*__banking_realtime_schema_and_grants.sql`.
Check: `infra/selfhost-db/realtime-rls-probe.cjs`. Two synthetic learners subscribe, and one throwaway notification
is inserted and then deleted. The expected result is `PASS {"A":1,"B":0}`. It passed on DEV, UAT and PROD.

**Video review conflicts no longer retry forever.** `review_topic_video_v1` raised "The video to replace is no longer
linked" as SQLSTATE 40001. PostgREST retries 40001 in place with the same body, so the request could loop like the
2 December grading incident. Migration `20261204180000_video_review_conflict_no_retry.sql` rewrites every `public`
function that still raises 40001 to raise PT409, matching case-insensitively. The trainer gets one HTTP 409 with
"Refresh and retry". Live checks returned a 409 in 19–34 ms with no write. **Rule: never raise 40001 from app
code; use PTxxx.**

| Env | Code | DB snapshot before the change |
|---|---|---|
| DEV | `Development` `a3d52c3e5` (migration applied directly) | none (DEV) |
| UAT | `UAT` `66e3dfb41` via `deploy.sh` | `~/banking-sb/snapshots/<ts>-pre-wal2json`, `20261204T175740Z` |
| PROD | `release/prod-v1.1` `66b04e42a`, tag [v1.1.84](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.84). DB only; the frontend is the `f396a74d2` multilingual-board build already live | `/data/backups/prod-realtime-videofix-20261204T1800*` |

## LMS v1 production release v1.1.83, 4 December 2026

PROD serves `9451a2b91469c060cef67343093120f3d830a3be` from `release/prod-v1.1`. The live frontend entry is `index-bhxIFxqv.js`. The initial v1.1.83 deployment used `index-Ceh1QtXO.js`. Its rollback snapshot is `/data/backups/prod-uat-fixes-20261204T134755Z`. It contains the previous app configuration, source files, frontend, functions, Compose configuration and a verified database dump. [Release v1.1.83](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.83)

- **Learner and trainer journeys.** PROD includes the December 1 trainer fixes, the December 3 assessment and practice fixes, and the December 4 learner fixes. These cover trainer assessment and institute scope, simulation citations, uploads and reporting, assessment recording and camera release, module completion, MCQ answer review, practice persistence, and coach history.
- **Projects.** Admins and trainers can assign a brief, students can submit a private deliverable, and the assigned reviewer can return it or approve it with a score. The signed-in PROD browser test covered creation, delegation, upload, download, revision, approval and the score shown to the learner and admin.
- **Coding and AI tools.** Coding Run requires a signed-in account. Both Run and Grade use the platform's production code-runner v1.3.0 image on a dedicated internal Compose network. Only the LMS functions service joins that network with the runner. The runner has a dedicated PROD key, no published host port, and a read-only root filesystem. The app uses the existing PROD AI gateway for image output and supports PDF text extraction in the RAG sandbox.
- **Student Google sign-in.** The classic login now matches Google's verified address to the student's registered email. The functions service uses the production OAuth client, with `https://lms.pluginlive.com/auth/google` as its callback. Google accepted the callback. The candidate form, trainer form, admin form and expired callback passed browser checks. Completion with a real Google account still needs an account holder.
- **Live verification.** A QA student ran Python and earned 100/100 on the published Sum of Digits challenge. Its stored executor was `pluginlive-code-runner`. A practice score survived a reload, AI Tools returned a PNG, and the RAG sandbox answered from a compressed PDF. The video-answer submission regression also passed against the public build using simulated media and storage. All four test accounts and their project, practice and coding records were removed.

### Prompt Lab progress and Upload Video → MCQs are live in PROD

On 4 December 2026 the release owner approved both database scripts for `banking_prod`. They were rehearsed and applied in one transaction. The production frontend activated both features at 14:52 UTC under v1.1.83. The pre-change database snapshot is `/data/backups/prod-prompt-video-db-20261204T145225Z`. The previous frontend entry and environment are in `/data/backups/prod-learning-flags-20261204T145236Z`.

- **Prompt Lab** saves completed lessons and challenge scores, including clarity, specificity and framework scores. A test student opened a lesson and scored 73/100 on a challenge. A fresh sign-in restored the completed lesson and the same best score. [Prompt mode migration](https://github.com/PluginLive-Technologies/DB-Scripts/blob/011d2d33652902e1dc730579a460a76f2e46a06c/Banking%20LMS%20AI%20Practice/20261204T122113Z__ai_practice_sessions_prompt_mode.sql)
- **Upload Video → MCQs** accepts real uploads in each student's storage folder. An authenticated test student uploaded a 14-second geometry video. The LMS transcribed it automatically and generated six questions with four options each and a lesson summary. The student reopened and started the saved quiz after a fresh sign-in. Another student could read neither the questions nor the Prompt Lab results. The `video-lessons` bucket serves media through public links. Students can delete uploads in their own folder. The ownership check and cleanup were verified with the two temporary accounts, and both accounts and their test data were removed. [Student video access migration](https://github.com/PluginLive-Technologies/DB-Scripts/blob/eb146f4db60ef29a1e963abfcdc77ff9e506b491/Banking%20LMS%20AI%20Practice/20261204T122906Z__video_lessons_student_access.sql)

## Trainer assessment filters and learner navigation (3 December 2026)

In Trainer Portal → Assessments & Mapping → Create Assessment, Combined and Domain both list a Banking assessment when its module belongs to the Banking domain. This also works for modules held only in the admin catalog with an older `both` track. The module, creator and role filters keep their selections across tabs. A production database check found four published assessments for the reported trainer in the Banking domain and TNS - Curriculum group, including **NBFC and Social Thinking**.

Academic Curriculum handles cancellation while Read or Board audio is starting, so the learner can play it again. Student progress and notification channels release on page exit, rejoin on a back-forward cache restore, and refresh after a missed connection. The release changed the frontend and required no database migration.

| Environment | GitHub revision | Served bundle | Rollback snapshot on the environment VM |
| --- | --- | --- | --- |
| UAT | [b96dff7e5](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/b96dff7e52f06b6f35e81077504efecc56f5ef5a) | `index-BMjmy_Od.js` | `~/banking-sb/snapshots/20261203T180906Z` |
| PROD | [v1.1.81](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.81) at `4e3e3966b` | `index-bg6M9deQ.js` | `/data/backups/prod-assessment-navigation-20261203T181732Z` |

Signed-in Chromium tests passed as Student, Trainer and Principal in both environments. The trainer filtered a private Banking assessment by module, author and role. It appeared in Combined and Domain and disappeared in Tech. The student interrupted a browser audio sample, played it again, paused Board narration, saved a 1/1 quiz result, and returned to Trainer Curriculum using Back. Both staff roles previewed the published lesson. The temporary accounts, institute, assessment and module were removed after testing.

Production acknowledged the student's realtime subscription again after Back reloaded the page. A separate Chromium regression restored the document from the back-forward cache, confirmed a fresh subscription and received a subsequent progress update. A WAV fixture supplied the narration for the playback timing check.

## Separate v2 app at `/v2` — lmsv2 (2026-11-16)

`https://<banking host>/v2/` (DEV, UAT, and `lms.pluginlive.com/v2` on PROD) is **not this app**: it is `lmsv2`, a separate copy with its own repo (`PluginLive-Technologies/lmsv2`), stack (`lmsv2-sb-*`), database and files. The banking nginx sites only `include snippets/lmsv2-v2.conf`. Do not deploy banking code to `/v2` or lmsv2 code to `/`. See [lmsv2.md](lmsv2.md).


## Job Readiness Journey POC at `/jr-poc/` (DEV 2026-11-30, UAT 2026-12-01; not merged)

The BRD journey (psychometric → JD gate → AI interviews → Role Fit → jobs, orchestrated by n8n) runs as an **isolated copy** at `https://banking.<env>.pluginlive.com/jr-poc/` from branch `poc/job-readiness-journey`. It is not in `Development`/`UAT`/`main`; normal deploys keep its functions via `function-fixups`. Everything about it: [banking-job-readiness-journey-poc.md](banking-job-readiness-journey-poc.md).

## Learner + trainer QA batch (DEV `b91a1ad68`, UAT `b0173e889`, 2026-12-03; PROD `v1.1.83`)

**Configuration that changed behaviour**
- `VITE_AI_PRACTICE_SESSION_PERSISTENCE_ENABLED="true"` is now in the tracked `.env` (deploy.sh adopts new `VITE_*_ENABLED` flags). Before this, AI MCQ Practice, AI Virtual Video Interview and AI Descriptive Simulation never wrote `ai_practice_sessions` (0 rows ever on UAT), so the Practice Hub always showed "No attempts" and attempt limits never applied. Saving goes through `src/lib/practiceSessions.ts`, which never throws — a failed save no longer blocks the practice.
- Migration `20261203100000_generate_image_gateway_provider.sql` adds an `llm_provider_configs` row `application_feature='generate-image'` → LiteLLM `pl/robo-faculty-image`, copying the environment's existing gateway credential. Without it the student **AI Tools → Image Generation** fell through to the global text model and returned "No image returned by the model" (500). Note: `normalizeBody` in `_shared/llm.ts` always prefers a provider row's `default_model` over the caller's `model`, so any feature needing a non-default model needs its own provider row.

**Learner**
- Module steps: completion beats an earlier skip; any video watched to 90%/end (YouTube, upload, AI) marks Videos; a quiz taken below 70% shows "Attempted · 70% to pass"; the last step offers "Complete <step> to finish" / "Finish module" instead of a dead "Module complete" (the 70% pass mark for a required quiz is unchanged). Simulation and Robo Play steps list only the open topic's scenarios (plus whole-module ones), count a finished run as done, and offer **View results** (re-submitting a submitted attempt returns its stored debrief; no regrade). Voice Robo Play returns to the module via `?return=…&step=robo_play&topic=<id>`.
- A taken topic quiz is kept in `localStorage` (`topic-quiz:v1:<user>:<module>:<topic>`) and restored when the step remounts (students cannot read `coach_quiz_sessions`); same-browser only.
- Assessment page: Next/Previous/Submit and question buttons are disabled while a video answer records; coding questions get a code editor (answer saved as `response_text`, which `grade-assessment-attempt` reads).
- AI Coach: Voice Off is remembered (`localStorage ai-coach-voice`) and a streamed reply never speaks after Voice Off; Take Quiz replies parse into an interactive quiz (`src/lib/coachQuiz.ts`, answer key hidden until Check answers, not read aloud); Video Learning YouTube search works again (it called the quota RPC with an undefined client) and searches the learner's topic / selected module, not the button text.
- Interview Coach, Resume Analyzer and Knowledge Hub call the `chat` Edge Function (`src/lib/ai.ts` `callAI`) — the browser NVIDIA key and the canned "simulated" replies are gone. Resume Analyzer: free-text target role, PDF/DOCX/TXT upload parsed in the browser, no invented "50 / Moderate" result.
- Quiz Practice shows quizzes taken, best and last score per module plus the latest 10 attempts (`quiz_attempts`, own rows).
- AI Video Interview transcribes an audio-only copy of each answer (the whole video exceeded the speech model's ~20 MB inline limit).
- Camera and microphone are released when leaving the assessment page, the AI video interview, the embedded video answer and the proctoring monitor — including a `getUserMedia` request that resolves after the learner left.

**Trainer / admin**
- `AssessmentCreator`: in the Trainer Portal (`trainerMode`) every account works as a trainer (`isTrainer = trainerMode || (hasTrainerRole && !isAdmin)`), so an account with a trainer profile but no `trainer` role no longer sees every institute / "visible to all candidates"; on UAT such an Admin manages only its own assessments there.
- Proctoring Analytics also lists completed attempts of proctored assessments from `assessment_attempts` (TakeAssessment never wrote `proctoring_summary`).
- Trainer sidebar: long menu names wrap; the tooltip is for the collapsed rail only.

## Trainer Portal fixes: simulations, track switch, usage report, candidate detail (DEV `124e48c95`, UAT `d166bdd5b` + `2161b1728`, 2026-12-01; PROD `v1.1.83`)

- **Simulation generation (`sim-generate-pack`, `_shared/content-quality.ts`)**: every fact in a draft must cite a verbatim quote (≥20 chars) from a source loaded server-side. The model sometimes copies a quote correctly but labels it with the wrong `source_id`, which failed every fact at once (422 "facts could not be verified"). `keepVerifiedSimulationFacts` now re-points such a link to the loaded source that actually contains the quote; the quote is still checked verbatim, so nothing unverified is stored. Approval (`checkSimulationEvidence`) is unchanged and strict. If generation still fails, the message tells the trainer to click Generate draft again or upload a source document; the error toast shows the first 3 checker issues + "…and N more" (`src/lib/simulationClient.ts`).
- **Upload dialog (`CurriculumUploadModal`)**: a "What to upload" box (one heading per topic, real figures in text, no scans) and **Download a sample document** → `public/samples/module-source-sample.md` (FD/RD example).
- **Simulations page**: the "Simulations (N)" list sits right under AI Simulation Discovery (above the Generate form) and reloads when a bulk AI run finishes (`BulkSimulationGenerator onComplete` → `SimulationStudio refreshKey`).
- **Track switch** (Trainer Journey header): Domain / Tech / Combined are cards with a one-line meaning (Domain = business & industry skills; Tech = technology skills; Combined = both). It only filters the view and saves `profiles.preferred_journey_track`; data is unchanged.
- **Sidebar**: every menu item and section shows its full name in a tooltip on hover (open or collapsed).
- **Candidate Platform Usage report (`PlatformUsageReport`)**: the trainer scope now matches the "My Assigned Candidates" roster (`useTrainerData`): `trainer_students` (by students.id **or** auth uid), `onboarded_by`, **or same `institute_id` as the trainer**. Before, institute-only candidates were missing (UAT banner 6 vs report 3; searching "Sailesh Ragavan acq" found nothing). Clicking a candidate chip in My Assigned Candidates pre-fills the report search (`initialSearch`).
- **Candidate Platform Usage server aggregation (UAT `f2fd09761`, PROD **V1.1.159** `adcbc01d3`, 2026-12-18):** `PlatformUsageReport` no longer downloads the full `students`, usage, progress, assessment, practice and coach tables into Chrome. It calls `public.candidate_progress_report(...)`, which authorizes the caller server-side, filters and aggregates in Postgres, returns a **maximum 50-candidate page** plus totals/options, and allows raw six-sheet Excel details only for the displayed page. Search waits 300 ms before a new RPC; pagination and filters remain server-side. A trainer-supplied row ID is no longer used as authority: trainer/faculty scope is derived from `auth.uid()`, trainer mappings, institute mapping and `my_college_student_ids()`; a supplied student-id list can only narrow that scope. The migration adds activity indexes and sets `jit=off` for this RPC because PostgreSQL JIT compilation took about five seconds for a short report query while the actual plan was sub-second. UAT verified an authenticated admin response of **50 of 2,806 candidates in 221 ms**. PROD verified **50 of 7,178 candidates in 480 ms**, page-export details, a zero-row explicitly narrowed trainer request, `anon` execution denied, and HTTP 200. The production bundle assets match the staged release. UAT snapshot: `~/banking-sb/snapshots/20261218T113403Z`; PROD recovery snapshot: `/data/backups/prod-v1159-20261218T115011Z`; tag [`v1.1.159`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.159). Database scripts: `DB-Scripts` commits `8193d1e`, `02bb781` and rollout record `f96668b` under `Banking LMS Candidate Progress Reporting/`; the additive migration was also applied and checked on `banking_dev`.
- **Usage report Excel export (UAT `a32824e15`, 2026-12-11; PROD pending)**: all six sheets carry **Candidate UID** (`students.learner_code`) and **Batch ID** (`students.metadata->>'batch_id'`), filled by `rosterIdColumns` in `src/lib/platformUsageReport.ts`. Same component for the trainer and both admin dashboards. Blank Batch ID = no batch saved on the candidate; blank UID = login with no `students` row. `Candidate ID` on Candidate Summary is the internal row id.
- **Candidate detail (`StudentDetailModal`)**: when Avg Score comes from completed `assessment_attempts` (no module score exists), those attempts are listed by assessment title with "Not linked to a module", e.g. a stand-alone practice assessment scoring 2/100 → Avg Score 2%. Titles hidden by RLS show as "Assessment".
- **Add Candidate (UAT only, `TrainerStudentManager`)**: the Institute field is read-only and shows the trainer's mapped institute ("Set by your administrator"); the candidate always joins `trainers.institute_id`. DEV already had a locked "Inst / Corp" field since `5149a35d9`; UAT's `2bf2c0bc9` (2026-11-15) rewrote that screen and dropped it, along with **trainer edit of their own candidates** — that edit flow is still missing on UAT and its tests (`trainerCandidateOrgWiring`, trainer edit) fail there. Restoring it needs a merge of the DEV screen with UAT's later Batch ID / Candidate UID fields.

## Trainer Modules tab: headings are Module Groups (UAT + PROD v1.1.61, 2026-11-27)

Trainer Journey → Curriculum Setup → **Modules** (`AIModuleCreator`, trainer audience) lists modules under **one heading per Module Group**. A module's groups are its `admin_modules.module_group_id` (or `metadata.module_group_id`) plus every `module_group_items` row for its id or its legacy `source_module_id`. A module in several groups is listed under each, so the headings can add up to more than "All Modules (N)". Modules in no group are under **No module group** (last). Same-name groups merge into one heading (case-insensitive). The **admin** catalogue (`Modules & Videos`) still groups by **Domain** (`domain_id`; none = "Uncategorised").

Before this, the trainer page also grouped by Domain. A module mapped to a group but with no domain showed as "Uncategorised" (PROD, TNS - Curriculum, 11-27).

Grouping logic: `src/lib/moduleCategories.ts` (test `src/test/moduleCategories.test.ts`). Frontend only, no migration. Trainers read `module_groups` / `module_group_items` directly (RLS lets authenticated users read both). Which modules a trainer sees is unchanged (`private.trainer_module_ids()`).

| Environment | Commit | Bundle | Rollback |
|---|---|---|---|
| Development | `0b57e8bc0` | not deployed | — |
| UAT | `94dd0a426` | `index-D8bLCJmE.js` | `/home/ubuntu/banking-sb/snapshots/20261127T120238Z` |
| PROD v1.1.61 | `63605ee4b` | `index-C-WCM0w0.js` | `/data/backups/prod-group-headings-20261127T120713Z` |

Check: `ENV=uat|prod node ~/banking-checks/module-group-headings-20261127/ui.cjs <trainer-auth-uid>` (read-only; fails on an "Uncategorised" heading). UAT "Jershini tsm 2": 5 group headings + No module group, which matches the DB. PROD TNS trainer Jershini Y: TNS - Curriculum (1) and No module group (1).

GitHub: the Banking publish credential that expired on 11-27 was replaced by the DEV `gh` account (push via `https://x-access-token:$(gh auth token)@github.com/...`). `UAT`, `release/prod-v1.1`, `fix/lms-idle-timeout-60m` and tags `v1.1.59`–`v1.1.61` are now on GitHub. `Development` does not have the idle-timeout commit `2e14d6274` yet.

## AI Module duration and incremental topic generation (UAT, 2026-12-01)

Trainer Journey → Curriculum Setup → **Modules** now keeps the trainer's selected **Overall Learning Time** as the module target rather than replacing it with the AI-returned topic-time sum. The control supports 60–240 minutes in five-minute steps; the chosen value is saved to `admin_modules.learning_minutes` and the formatted `duration`. The separate topic-draft total remains visible so a trainer can refine individual topic estimates without accidentally changing the requested module duration.

- Initial generation, generation from an existing module's curriculum resources, and **Add AI Topic** all send `overallLearningMinutes` to `generate-topics`. For an initial batch, the maker distributes time across the module target. A continuation estimates the time for the single additional topic.
- **Add AI Topic** creates one source-grounded topic through the existing maker/checker function; it does not append an empty client-side row. The current continuation behavior, including numbered outlines and learning outcomes, is described in the V1.1.152 section above.
- A failed regeneration no longer clears the existing draft. The UI prevents overlapping requests, displays an accessible progress message (generation can take up to three minutes), and presents a user-facing error rather than silently retaining a spinner.
- No schema migration or new AI provider/task is required. This continues to use the established `generate-topics` maker/checker path and its configured provider deadline.

GitHub **`UAT`** and live UAT are at `9a688bdd1` (snapshot `~/banking-sb/snapshots/20261201T123908Z`; entry bundle `index-MjNQYEnp.js`, lazy module chunk `AIModuleCreator-X45uHeL0.js`). Targeted topic-generation and quality tests passed 11/11, TypeScript passed, the deployed component/function hashes match the release, `generate-topics` CORS preflight returned 200, and the protected Trainer Modules route loaded to sign-in with no browser JavaScript errors. Before each Banking UAT deployment, explicitly run `git fetch origin UAT` in `~/bankingjobreadiness`: `~/banking-sb/deploy.sh` fast-forwards its cached `origin/UAT` ref but does not fetch it itself.

PROD **v1.1.75** is `release/prod-v1.1` `754406f1f` (tag `v1.1.75`; rollback snapshot `/data/backups/prod-ai-module-duration-20261201T125005Z`). It was rebuilt on the production VM with its own environment and deployed atomically: the frontend and `generate-topics` function hashes match the staged release, the public function CORS preflight returns 200, an unauthenticated generation call returns 401 before any provider request, and the Trainer Modules URL reaches sign-in in clean Chromium with no page errors. No AI generation was invoked as part of release verification.

## LMS idle logout on UAT and PROD (2026-11-27)

Candidates, trainers, institute users and admins see a warning after 58 minutes of inactivity. After 60 idle minutes the LMS signs the user out of that browser. User input, visible native media playback or **Continue session** restarts the timer. Tabs for the same account share the last activity time.

| Environment | Deployed commit | Served entry bundle | Rollback snapshot |
|---|---|---|---|
| UAT | `2e14d6274` | `index-vrQOm9Hr.js` | `/home/ubuntu/banking-sb/snapshots/20261127T112325Z` |
| PROD v1.1.60 | `e5feb268d` | `index-Cbfh0ris.js` | `/data/backups/prod-idle-timeout-20261127T112707Z` |

Both sites passed browser checks for candidate and trainer sessions using simulated account responses and a controlled clock. Each session stayed open at 15 minutes, restarted after keyboard input, warned at 58 idle minutes and returned to sign-in at 60. The trainer also renewed the session from the warning. The public sign-in pages and live Auth health endpoint passed on both hosts.

The production release extends v1.1.59. Both hosts built from the recorded Git commits with their own environment settings. The feature branch, the `UAT` and `release/prod-v1.1` branches, and the `v1.1.60` tag were published to GitHub later on 2026-11-27 (see the Module Groups section). The release worktrees on DEV are `/home/ubuntu/worktrees/banking-idle-timeout-60m` and `/home/ubuntu/worktrees/banking-prod-idle-timeout-60m`.

## Trainer Journey session recovery on UAT and PROD (2026-11-27)

The browser checks the signed-in user on page load, when the tab becomes visible and every minute while it is visible. An HTTP 403 from this check now clears the old browser's session and returns the trainer to sign-in with the message “Your account was signed in on another device.” HTTP 401 follows the same path. OTP throttling still uses the server's retry time.

| Environment | Live commit | Served entry bundle | Rollback snapshot |
|---|---|---|---|
| UAT | `9c435316352937a75da2b52c516d57fb44f902ed` | `index-DBBdcU-8.js` | `/home/ubuntu/banking-sb/snapshots/20261127T103144Z` |
| PROD v1.1.59 | `a801e5b775ace1e0d5456a7922c88d85eb10b0fe` | `index-BOFWljNV.js` | `/data/backups/prod-trainer-session-20261127T104138Z` |

Each host passed five browser checks. The public trainer sign-in page loaded in clean Chromium, and the live OTP form displayed the validation message for a malformed identifier. The other checks used browser-local API fixtures for trainer OTP login, rejected OTP requests and session revocation. A trainer with a revoked session returned to sign-in immediately on reload and after 59 seconds in an already-open dashboard. The browser cleared its stored credentials and a subsequent visit to the protected route stayed at sign-in. On a 429 the form displayed the retry time and disabled the send button. The reported audio and `content-all.js` warnings did not reproduce. Production published static assets while a bulk video job was open. Auth, REST and Edge worker start times stayed the same.

GitHub accepted the UAT branch before the organization credential expired. The local annotated `v1.1.59` tag remains in `/home/ubuntu/worktrees/banking-trainer-session-console-prod-20261127`. The later v1.1.60 release includes this production commit.

## Create User: a reused mobile number is reported as such (UAT `915a855d7`; PROD `v1.1.58` `55a40270a`, 2026-11-27, rollback `/data/backups/prod-dup-mobile-20261127T050647Z`)

Admin → Users & Roles → Create New User / Bulk upload (`bulk-create-users`). Candidates, trainers and other non-admin
roles sign in with their **mobile number**: the Auth login identity is `<mobile>@bankready.app`
(`_shared/onboarding-auth-identity.ts`), so **one mobile = one account**. Re-using a mobile that already signs in to
someone made Auth return "A user with this email address has already been registered" — misleading, because the email
the admin typed was new (PROD 11-27: trainer "Jershini Y", `jershini.y+tns@…`, mobile 3213213213 = existing candidate
account `jershini.y+rajeevclg1@…` created by candidate OTP login on 11-02). Now the row fails with
"mobile N already signs in to another account (name, email). Each mobile number can sign in to only one account: use a
different mobile number, or edit that existing user in All Users." Admins (email login) get "<email> already has a
sign-in account". Nothing is created on that failure (UAT check: auth users 140 → 140). Tests in
`src/test/onboardingAuthIdentity.test.ts`. Not changed: one person cannot hold two roles under one mobile through Create
User — change the existing user's role instead.

## Trainer Curriculum: track switch, real progress, Explain with Robo Faculty (UAT `cb75ea630`; PROD `v1.1.56` `9971d2511`, 2026-11-27)

Candidate Journey → **Trainer Curriculum** (`/journey/student/tech?tab=trainer_curricula`).
- **Combined / Domain / Tech** now filters this tab. A curriculum follows its own `metadata.tracks`/`track`, else the track of
  its linked module (`trainer_curricula.module_id`; built-in `src/data/modules` = Tech); a curriculum with neither shows in
  every track. "Module materials" lists only the selected track's modules. Track-aware empty state ("None of your N curricula
  are part of the Domain journey. Switch to Combined…"). Logic: `src/lib/journeyTrackProgress.ts` (+ test).
- **Overall Progress** (header) = the selected track's assigned modules (best of `module_progress` and
  `student_module_progress`, aliases via `source_module_id`) **plus** each assigned trainer-curriculum topic of that track
  (100 when `curriculum_topic_progress.completed`, else 0), averaged per item. Topics come from
  `my_trainer_curriculum_content_v1` (cached 5 min). Saving topic progress fires `lovable:progress-updated`, so the header
  updates at once. Each curriculum card/header and each module-materials group shows its own %.
- **Explain with Robo Faculty** on every readable module material (`module_resources`, module-level `topic_attachments`)
  and curriculum file (`curriculum_resources.file_path`): PDF, DOCX, PPTX, XLSX, TXT/CSV/MD. Dialog
  (`DocumentTutorDialog.tsx`): Summarise, Explain a section, Workplace example, Quiz me (5 MCQs, scored in place), free
  questions, follow-ups, **Listen** (server TTS), steps/compare **diagram**, and "From page(s) N" / slide / section citations.
- Edge function **`document-tutor`** (`supabase/functions/document-tutor`, shared logic `_shared/document-tutor.ts` + test):
  the file row is read with the **caller's token, so table RLS is the access check** (not assigned → 404, anon → 401); the
  service role only downloads. Text is extracted once per file version and shared by all learners
  (`ai_content_bank` kind `doc_tutor_text`; first-time summaries kind `doc_tutor_summary`). The model sees ≤ 9,000 chars of
  excerpts (keyword retrieval; a "page N"/"slide N" the learner names is always included) and invalid citations are dropped.
  Limit 80 calls / learner / 24 h (counted in `llm_usage_logs` feature `document-tutor`). Curriculum-file use records an
  `opened` event via `record_curriculum_resource_activity`. Scanned PDFs (no text) and video files are not supported.
- **Gateway:** task **`pl/banking-doc-tutor`** (same chain as `pl/banking-starter-lesson`: gemini-2.5-flash →
  gemini-3-flash-preview → gpt-5.4-mini, 35 s/hop, 0 retries). UAT: policy backup `policy-backups/tasks-20261127T030603Z.json`,
  `banking-app` key granted (key backup `policy-backups/banking-app-key-<TS>.json`); normal call 1.1 s, forced
  `mock_timeout` → gemini-3-flash-preview. No schema change.
- **Verified on UAT:** summary 11 s first time / 0.9 s cached (110-page PDF), page-5 question cited "page 5", quiz 5 items,
  DOCX explain/example cited by section; cross-learner file → 404; browser (demo 9820065335, Certificate Test Learner):
  Combined 3 % / Domain 3 % / Tech 1 %, materials hidden in Tech, 0 page errors, no progress refetch loop. Kit:
  `~/banking-checks/doc-tutor-20261127/ui.cjs <auth-user-id>`.
- **PROD (2026-11-27):** 7 commits cherry-picked onto `release/prod-v1.1` (`97d6385b7` → `9971d2511`), tag `v1.1.56`; all 12
  touched files and their dependencies byte-identical to UAT. Staged driver `/opt/banking/staged-doc-tutor-9971d2511`
  (frontend + new `document-tutor` function, functions restarted), rollback `/data/backups/prod-doc-tutor-20261127T032431Z`.
  PROD gateway: `pl/banking-doc-tutor` in ConfigMap `litellm-task-policy` (backup on the builder
  `policy-backups/tasks-20261127T032113Z.json`, candidate `tasks-doc-tutor-20261127.json`), granted to `banking-app-prod`;
  normal 1.1 s, forced fallback 1.2 s (gemini-3-flash-preview). Verified (QA admin `qa.banking.admin.20261015`): 110-page
  PDF summary 6.4 s / cached 0.9 s, "page 5" question cited page 5, 5-question quiz, DOCX example; unknown file 404, anon 401;
  QA candidate page 0 errors. `ENV=prod node ui.cjs <test-user-id>` (test accounts only).
- **Languages, charts, pictures (UAT `f3dbd218b`; PROD `v1.1.57` `44f1df897`, 2026-11-27; rollback `/data/backups/prod-doc-tutor-lang-20261127T044058Z`).** PROD check (QA admin): `Goal_Based_Portfolio_Simulator.xlsx` → bar chart of goal achieved by market scenario (69/87/99 %, from the sheet), Tamil summary + diagram, Hindi answer, picture 7.8 s.
  - **Answer in**: Indian English (default) + 14 Indian languages (Hindi, Bengali, Telugu, Marathi, Tamil, Gujarati, Urdu,
    Kannada, Odia, Malayalam, Punjabi, Assamese, Nepali, Sanskrit) — the same list and saved choice
    (`robo-faculty-language:<user>`) as the course Robo Faculty. The server checks the script (`usesClassScript`, quiz items via
    `questionInClassLanguage`) and retries once; Listen speaks in that language. Summaries are cached per file version + language.
  - **Chart & diagram** action (`visualise`) and charts on any answer: `chart` {bar|line|pie, labels, values, unit} drawn with
    recharts (`DocumentChart.tsx`, numbers also as a table). **A chart is kept only if every value is printed in the excerpts
    the model saw** (`cleanChart`), so no invented figures; otherwise the answer shows text/diagram only.
  - **Show a picture**: each answer may name a `picture_topic`; the learner's click calls action `picture`, which makes one
    illustration via the existing image providers (`makeTopicVisual`, Admin → LLM settings → AI image generation, monthly
    budget) and pools it for every learner of that file (`ai_content_bank` kind `robo_faculty_visual`, bucket
    `robo-faculty-visuals/doc-tutor/`). Picture calls count toward the 80/day learner cap. Generators sometimes add text
    despite the prompt; the caption says to check facts against the document.
  - Verified on UAT: Hindi/Tamil/Kannada answers + Kannada quiz, `fr` → 400; NISM workbook chart of Nifty call premiums by
    strike (values from the PDF); picture 10 s first time, pooled 0 s; browser: Hindi + diagram + picture, 0 page errors.
- Running the full vitest suite rewrites the tracked `test-assessment-report.pdf`; don't `git add -A` after it (UAT needed a restore commit).

## Candidate Dashboard — simple layout (UAT `ebf573025`..`11a442340`, PROD **v1.1.134** `12d3f2383`, 2026-12-12)

Candidate Journey → **Dashboard** (`?tab=overview`, `src/components/dashboard/StudentOverview.tsx`) is one screen
(≈1,140 px on a laptop, was ≈2,640 px with 14 blocks). Top to bottom:

1. The thin **Combined / Domain / Tech** switch (`journeyBannerFor("overview")` is now `"switch"`, not `"full"`).
2. Greeting "Hi <first name>" + institute name, and the **Ask Aira** agent button (the only AI entry on the page).
3. **Continue learning**: the unfinished assigned module opened most recently (`pickContinueModule` in
   `src/lib/studentDashboard.ts`; last-opened from `module_progress.updated_at` + `student_module_progress.last_accessed`,
   matched through source-module aliases; else the most progressed, else the first). Start/Continue opens it in Modules.
   The module list and percentages are the same ones the journey progress bar uses (`dashboardModules` in
   `TechStudentJourney.tsx`, track-filtered). "All your learning: N%" = the journey overall progress.
4. **Due next**: first 3 items of the Reminders page loader (`useLearnerDeadlines` exported from
   `src/components/reminders/SmartReminders.tsx`, soonest first, overdue in red); "See all N" → `/reminders`.
5. Three tiles: **Modules done** (x of y assigned), **Average test score** (completed `assessment_attempts`, by auth
   user id), **Certificates** (`module-certificate` list, same query key as My Certificates).
6. **Get started** checklist (`OnboardingChecklist.tsx`) only until every step is done, then it disappears by itself.
   The diagnostic step now reads `candidate_diagnostic_results` (it was hard-coded "not done", so the checklist could
   never finish); the project step only shows when `VITE_PROJECT_PERSISTENCE_ENABLED` is on.

Removed from the dashboard (files deleted): AI Coach card (`AICoachWidget`), Today's AI Practice Plan
(`PracticePlanWidget`, its links printed raw keys "Open ai_practice"), the developer **Section Performance** panel
(`PerfMetricsPanel`; `SectionPerf` still records locally), the institute strip (`StudentInstituteCard`; the institute is
in My Profile). Also gone from this page: My AI Study Plan (→ Learning Path), Diagnostic card (→ checklist / My Profile),
Feature Usage, Assessment Progress, Projects Usage, Recent Activity (→ My Progress / Analytics).
Greeting uses `greetingName()`: an account whose saved name is its email or phone is greeted "Hi there".
**`student_record_header()`** (migration `20261212100000_student_record_header_no_record_empty`, UAT + PROD): the own
lookup (no `p_student`) now returns **no row** instead of raising P0002 "No college record for this account", which made
My Profile log an HTTP error for every corporate candidate, trainer and admin. Staff lookups and the 42501 check are
unchanged; rollback `supabase/rollbacks/…down.sql`. PROD check (read-only, writes blocked):
`JR_ENV=~/.jr-prod-gm.env JR_BASE=https://lms.pluginlive.com/sb WHO=<test email> node ~/banking-checks/dashboard-review/prod-ro.cjs`.
Tests: `src/test/studentDashboard.test.ts`, `journeyTrackBanner.test.tsx`. Live check (UAT, read-only):
`node ~/banking-checks/dashboard-review/live.cjs <candidate email>` (desktop + phone, removed blocks absent, Continue opens
the module, no page errors).

## Trainer Dashboard Export to Excel (UAT `84178b378`, 2026-11-26; PROD `v1.1.55` `97d6385b7`, 2026-11-27)

Trainer Journey → Overview & Candidates → **Dashboard** (`src/components/trainer/TrainerDashboard.tsx`) has **Refresh** and
**Export** in its header, like the Admin Dashboard. Export writes `trainer_dashboard_<YYYY-MM-DD>.xlsx`:
Summary (the dashboard card numbers + average progress/score), Candidates (same columns as the Candidate Progress tab's CSV:
Name, Email, Institute, Location, Mobile, Progress %, Modules Completed, Avg Score %), Module Progress (candidate × module),
Live Sessions, Assigned Modules, Simulations. Sheets are built by `src/lib/trainerDashboardExport.ts`.
- Candidates = the roster `TrainerJourney` already loads with `useTrainerData` (trainer_students, onboarded_by, or the trainer's
  institute); Export is disabled ("Candidate progress is still loading") until that progress has loaded, so it never writes
  partial zeroes. Refresh also reloads the roster. UAT check: trainer 2344322344 → 1001 candidates = the DB count for that rule.
- Admin Dashboard export and this one share `downloadWorkbook()` in `src/lib/sheetColumns.ts` (admin output unchanged).
- Test `src/test/trainerDashboardExport.test.ts`. Headless downloads: snap Chromium has a private /tmp — set Playwright
  `downloadsPath` under the home directory.
- **PROD (2026-11-27):** cherry-pick of `84178b378` onto `release/prod-v1.1` → `97d6385b7`, tag `v1.1.55`, frontend only
  (staged driver `/opt/banking/staged-trainer-export-97d6385b7`, backup `/data/backups/prod-trainer-export-20261127T015043Z`).
- **Verified by real download** (`~/banking-checks/trainer-export/export.cjs`, `ENV=uat|prod`, minted trainer session, parses the
  .xlsx): UAT trainers with 1001 / 13 / 12 candidates and PROD trainers with 1000 / 252 candidates — all six sheets, candidate
  counts = the roster, success toast, no failed API calls or page errors.
- A trainer who has not accepted the privacy notice (version 2026-11-17) sees that consent dialog over the dashboard first;
  Export works once they agree.

## Left menu Back retention (UAT `acedbc787`, PROD `v1.1.52`, 2026-11-26)

Every journey renders its sidebar inside the page, so a page change remounted it (scroll reset to the top) and access checks then
added items over a few seconds. On Back the URL changed but the menu stayed where the user had scrolled for the next item.
- `SidebarContent` (`src/components/ui/sidebar.tsx`, shared by candidate, trainer, admin, admin journey and institute menus) runs
  `useSidebarScrollMemory` (`src/hooks/useSidebarScrollMemory.ts`): menu scroll per history entry in sessionStorage
  `lms:sidebar-scroll:v1`; Back/Forward (POP) restores that entry, a new navigation keeps the current position; the position is
  re-applied for 3 s while items load (until the user scrolls), then the selected item is nudged into view only if off-screen.
  The element is passed through state, not a ref (a child's layout effect runs before the parent's ref is attached).
- Selected item = `data-active="true"` (sub-item over its group), `aria-current="page"` only as fallback. Trainer, institute and
  admin-journey menu buttons now pass `isActive`. `src/components/NavLink.tsx`: React Router marked every `/admin?tab=…` link
  `aria-current="page"` (it ignores the query); now only the open tab (or the item's own `data-active`).
- `InstituteJourneyWorkspace`: open tab from `?tab=`, clicks push history (they replaced it, so Back left the app).
  `TechStudentJourney.selectTab` (in-page tab/module moves) pushes history.
- Verified with a browser probe (click A low in the menu, click B, Back): candidate, trainer, admin, admin journey, institute all
  FAIL before, PASS after on UAT; workspace Back returns to the previous tab. Tests `src/test/sidebarScrollMemory.test.tsx`.
- PROD: `release/prod-v1.1` `756d6eed6` (cherry-pick), frontend only, staged `/opt/banking/staged-sidebar-back-756d6eed6`, rollback
  `/data/backups/prod-sidebar-back-20261126T082152Z`. UAT build note: the first UAT build hung the box under memory pressure
  (box rebooted by another session); rebuilt with `NODE_OPTIONS=--max-old-space-size=2048`, `nice`, detached — 55 s, ≥3.4 GB free.

## Branching strategy (from 2026-11-09)

| Env | Branch | Deploy |
|---|---|---|
| DEV `banking.dev.pluginlive.com` | `Development` | `bash ~/banking-sb/deploy.sh` on the DEV box (default ref `github/Development`) |
| UAT `banking.uat.pluginlive.com` | `UAT` | `git fetch origin && bash ~/banking-sb/deploy.sh` on the UAT box (default ref `origin/UAT`) |
| PROD `lms.pluginlive.com` | `release/prod-vX.Y` + tag `vX.Y.Z` | built on `Pl-Prod-Banking` from the release branch |

Flow: feature/fix branch → PR into `Development` → DEV test → PR `Development` → `UAT` → UAT test → merge `UAT` into the
current `release/prod-vX.Y` (or cut `release/prod-vX.(Y+1)` from `UAT` for a new release) → deploy PROD → tag the deployed
commit `vX.Y.Z` (bump Z for every PROD deploy). Hotfixes branch from the release branch, then merge back into `UAT` and `Development`.
`DEPLOY_REF=<sha>` still overrides the default ref on DEV/UAT for a one-off.

Starting point: `Development` = `UAT` = `8cd5701e` (= `main` on 2026-11-09); `release/prod-v1.1` = `1be41a69` (PROD, 2026-11-09)
Tags: `v1.1.0` = `0aaf2f2e`, `v1.1.1` = `1be41a69`, `v1.1.2` = `7f6fc4b9`, `v1.1.3` = `61d23d01`, `v1.1.4` = `98ad9668`, `v1.1.5` = `180822ba`, `v1.1.6` = `21423643`, `v1.1.7` = `21a0d29c`, `v1.1.8` = `80206bda` (PROD from 2026-11-14 03:18Z); `UAT` = `Development` = `ebd05488` (2026-11-13, student LMS switch; UAT off), `29a018ac` (2026-11-13, course-index design), `b5d8f735` (2026-11-13, page speed), `7a7a816f` (2026-11-12, video watch gate), `8bbfa647` (2026-11-12, Google sign-in), `bc76bab8` (2026-11-12), `UAT` = `main` = `Development` = `a2a8fd8d` (2026-11-14), `Development` = `498b43b0` (2026-11-09 13:12Z).
as running on PROD. `main` is no longer deployed anywhere; it is kept only for history and old PRs.
DEV copy of the stack (2026-11-09): `~/banking-sb` on the DEV box, DB `banking_dev` on `127.0.0.1:5443`, app worktree
`~/banking-dev-app`, static files served from `/var/www/banking-dev`; data copied from UAT that day, own JWT secret,
third-party keys (MSG91, Gemini, ElevenLabs, mail) shared with UAT.

## Student and trainer password sign-in on DEV, UAT and production

Students and trainers enter their registered email or mobile at `/login/candidate` or `/login/trainer` and choose **Password** or **Send OTP**. They can use **Forgot Password?** to set a password through their registered mailbox. DEV also offers `/lms/login`.

**Admin sign-in on UAT and production**

The role links on `/login` lead to separate candidate, staff and admin forms. Signing in at `/login/admin` with a password sends the email, mobile or legacy ID to `admin-email-login`. The server resolves one administrator and attempts the password once. An approved trainer email can identify its linked administrator. Codes and recovery links go to that administrator's registered contact. [Admin sign-in and password recovery](banking-admin-password-recovery.md)

Admin OTP sign-in needs an email or mobile number. `admin-otp-login` consumes the challenge, and the browser verifies the session and checks the admin role before opening the dashboard.

**OTP delivery: email first (unchanged rule, confirmed 2026-11-24)**
- Whether the user types an email or a mobile number, the code goes to the account's registered email.
- SMS (MSG91) is used only when no email is on file or email delivery fails.
- On UAT, after an email code, "Send SMS instead" is the explicit SMS recovery (verified phones only).
- History: a mobile → SMS / email → email rule was live for about an hour on 2026-11-24 (UAT `7de3cadf1`/`ebb65bd20`) and was reverted at the
  user's request (UAT `7629965d6`, Development `119cd9f1b`).
- Candidate and trainer **Resend** uses the normal email-first rule. An SMS-only account can request another SMS after the countdown.

**Candidate and trainer OTP recovery on UAT and PROD**

Sign-in code emails have **no reference** in the subject since 2026-11-26 (product request): subject is `<code> is your <app> sign-in code`, `request-login-otp` no longer returns `email_reference`, and the login page shows "Email can take a little longer. Check your spam folder too." (the frontend still accepts the optional field, so no frontend change was needed). UAT `941bccd45` (functions via deploy.sh, snapshot `20261126T112011Z`); PROD `release/prod-v1.1` `866043d76` tag `v1.1.54`, function-only swap, backup `/data/backups/prod-otp-noref-20261126T112156Z`. Development never had the reference. Before that (11-24 → 11-26) the subject carried `Ref XXXX` (first 4 chars of the challenge id) so users could match the newest email after Resend. After a successful resend, the page shows the new reference and clears the code field. If verification rejects a learner's code, the form prevents another submission of those digits for that request. A connection error allows the learner to retry.

The server allows five wrong guesses per code and ten across codes for the same sign-in identifier and role in its one-hour window. The resend cooldown is 30 seconds on UAT and 60 seconds on production. Early requests return HTTP 429 with `otp_cooldown`. An account lock returns HTTP 429 with `otp_locked` on candidate and trainer requests and verification. Candidates and trainers who have set a password can use it during the wait.

This change reached UAT on 2026-11-24 in `9f5549cc9`. The published bundle is `index-mmdBdGRm.js` and the UAT rollback snapshot is `~/banking-sb/snapshots/20261124T111604Z`.

Production deployed `e8558ff71` on `release/prod-v1.1` at 11:29 UTC on 2026-11-24. Both `/login/candidate` and `/login/trainer` served `index-k7dRaAgf.js`. The rollback snapshot on the banking production VM is `/data/backups/prod-candidate-otp-20261124T112909Z`. [GitHub tag v1.1.42](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.42)

All 92 authentication regression tests passed. Browser checks on the production pages used simulated OTP responses to verify the email reference, resend, rejected-code handling, local retry time, and access to password sign-in. Separate requests to the live request and verification endpoints used unregistered test addresses for both roles. Both deployed handlers matched their GitHub checksums.

**Student Google sign-in goes through our server on DEV, UAT and PROD. Production shipped in v1.1.83.**
- **Why:** GoTrue's Google provider matched only login accounts whose Auth email is the Gmail address. Student Auth emails are
  `<mobile>@bankready.app` (or don't exist before the first sign-in), so it worked for 12 of 2,257 UAT students (10 of 2,281 on PROD) and
  failed for the rest with "Signups not allowed for this instance" (422).
- **Flow:**
  1. The button calls `candidate-otp-login` with `{google_start, state}`, which returns Google's consent URL. `redirect_uri` is
     `<SITE_URL>/auth/google`; the state is kept in localStorage.
  2. Google returns to the SPA page `/auth/google` (`pages/GoogleCallback.tsx`), which checks the state and sends
     `{google_code, redirect_uri, role: "candidate"}` back.
  3. `_shared/google-login.ts` exchanges the code (client secret is server-side only) and checks the ID token with Google `tokeninfo`:
     aud = client, Google issuer, `email_verified`, not expired.
  4. The verified email continues as the OTP identifier: registered-email lookup, account gates, link or create the login account,
     magic-link `token_hash`. Only the OTP challenge step is skipped.
  5. Errors return to the starting login page as `?google_error=…`.
- **Students only:** trainer and admin roles are refused; on UAT the "use Admin Login" guard also applies.
- **Config per env:**
  - Google OAuth client `641154247196-9b3p…` must list `https://<host>/auth/google` as an authorised redirect URI. Added 2026-11-25
    for banking.dev, banking.uat and lms.pluginlive.com.
  - `~/banking-sb/functions-secrets.env` needs `GOOGLE_OAUTH_CLIENT_ID` and `GOOGLE_OAUTH_SECRET` (copied from `.env`), then recreate the
    functions container. Configured on DEV, UAT and PROD.
  - GoTrue's own `GOTRUE_EXTERNAL_GOOGLE_*` is no longer used by the app.
- **Commits:** UAT `f0ab48747`, Development `492352e9d`.
- **Verified on DEV and UAT:**
  - Both student pages reach Google with the new redirect.
  - A bad code returns a clear error. Google answered `invalid_grant`, which proves the client ID and secret are right.
  - A forged state is refused, and the trainer page has no Google button.
  - Tester `saileshragavan6@gmail.com` resolves to their student record.
  - A real Google login needs a human.

**Google sign-in is students only (2026-11-25):** `/login/trainer` and `/login/admin` no longer show "Sign in with Google";
`/login/candidate` (and `/lms/login` on DEV) keep it. `Login.tsx`: `googleOAuthEnabled = GOOGLE_SIGN_IN_ENABLED && activeTab === "candidate"`.
Commits: UAT `4ab0ed2c0`, Development `cf74da6ab`. PROD not deployed.

**Student / trainer password**
- **Setting one:** students and trainers set a password with **Forgot Password?**.
  - `request-password-reset` no longer refuses OTP accounts. The link goes only to a real registered email (never `<mobile>@bankready.app`).
  - Mobile-only accounts are told to use OTP.
  - The reset page saves through the new **`set-own-password`** (JWT of the recovery session; same strength rule as admins). It writes the
    password **and** the service-managed marker `app_metadata.password_set = true` in one call. `auth.updateUser` cannot set that marker.
- **Signing in:** the new **`password-login`** (`{identifier, password, role: candidate|trainer}`).
  - It resolves the account exactly like the OTP login (`resolveLoginOtpAccount`), so the Auth email never reaches the browser.
  - It accepts only a chosen password: `hasChosenPassword` = `password_set`, or `admin_password_set` plus a current admin role.
  - Every other case returns `401 invalid_credentials`; an inactive account returns 403. The browser `setSession`s and runs the shared
    `finishCandidateSignIn` (approval/active gates, trainer profile lookup, landing page).
  - OTP-only accounts keep a random password (and possibly a legacy derived one), which this refuses.
- **Reset email link survives mail scanners (2026-11-24):** the email links to `/reset-password?role=…&token_hash=…&type=recovery`, and the page
  calls `verifyOtp` only when the person presses **Continue**.
  - Before, it linked to GoTrue `/verify`, which is single-use. Microsoft 365 Safe Links (QualityKiosk mailbox) opened it first (scanner
    logins from 57.155.x / 44.246.x / 54.188.x; HEAD from 104.47.x), so the real click got "One-time token not found" and saw "This reset link
    is missing, expired, or already used".
  - Commits: UAT `b574a6159`, Development `e6c890d75`.
  - **PROD 2026-11-24 11:35Z:** `release/prod-v1.1` `96346984` (tag `v1.1.43`), on top of Prakash's `e8558ff71` (`v1.1.42`).
    - Staged in `/opt/banking/staged-reset-link-963469842` (`publish.sh`). Backup `/data/backups/prod-reset-link-20261124T113513Z`.
    - Verified on lms.pluginlive.com: a scanner-style open leaves the link usable, and Continue → new password saved.
- **Admin Reset Password (User Management):** works for mobile-backed students and trainers too, since 2026-11-24.
  - Before, `admin-reset-password` and `admin-user-actions` refused every non-admin `<mobile>@bankready.app` account with "uses mobile + OTP …
    Password resets are available for admin accounts".
  - Non-admin resets write `password_set` (admins keep `admin_password_set`), so the user can sign in with Password right away.
  - Commits: UAT `2fa43a1ef`, Development `fc661b390`.
  - **PROD 2026-11-24 11:28Z**, functions only: branch `release/prod-admin-reset-20261124` (`32233e98a`), then merged into
    `release/prod-v1.1` as `692446b97` with the 11:35Z release (`v1.1.43`). Backup
    `/data/backups/prod-admin-reset-20261124T112829Z`.
- **OTP keeps a chosen password:** `candidate-otp-login` rotates the password only when `hasChosenPassword` is false.
- **Limit:** GoTrue rate-limits `/token` per caller IP. `password-login` and `admin-email-login` call it from the edge runtime, so all password
  sign-ins share one bucket. Upgrade path: a per-identifier throttle in `auth_login_otp_rate_limits`.

**DB**
- On DEV and UAT, `auth_login_otp_challenges_role_check` allows `admin` and `issue_/consume_login_otp_challenge` accept it (`20261123110000_admin_login_otp`).
- On UAT, `prepare_login_otp_challenge` also accepts it (`20261123113000_admin_login_otp_prepare`). Apply that second file wherever
  `20261120130000_login_otp_delivery` lands.
- DB-Scripts folder: `Banking LMS Admin Login OTP/`. The student/trainer password work needed no schema change.

**Verified on DEV and UAT** (headless browser, QA accounts, 0 page errors)
- Buttons side by side on all pages.
- Wrong password and wrong code are rejected.
- Admin OTP → `/admin/dashboard`; trainer password and OTP → `/journey/trainer`.
- Student password → `/candidate/home` (UAT) or `/lms/dashboard` (DEV).
- A trainer password still works after an OTP sign-in.
- API: email and mobile accepted; wrong password, unset password and wrong role → 401; `set-own-password` rejects weak passwords and anon callers.
- Reset links are sent for mobile-backed trainers.
- QA accounts left with test passwords: trainer `9302610155`, student `qa.banking.9302610156@pluginlive.com`, DEV `abhimanyu.sharma+lmscheck@pluginlive.com`.

**Commits**
- Development: `39cd6d07b`, `8e9177a67`, `51fd3b81c`.
- UAT: `8879e87a9`, `37dc1bdfa`, `09c13d194`.

Production v1.1.38 introduced student and trainer password sign-in (`d32267c61`); v1.1.40 carries that behavior forward together with the admin Password-or-OTP flow. UAT runs `270debc7c`. The student/trainer rollout verified that separate accounts could save a chosen password, that the old password was rejected, and that sign-in landed at `/candidate/home` and `/journey/trainer` respectively. All temporary accounts were removed. The original production rollback data is in `/data/backups/prod-learner-signin-20261123T153646Z`.

## 2026-11-24 UAT: natural coaching voice, accurate progress and honest attendance (`270debc7c`)

UAT now uses the server TTS route by default for AI Coach, module coach, LMS narration and Robo Faculty, with an Indian-accented female voice as the default. The chosen language and an explicit persona gender still take precedence; the browser's speech synthesizer remains only a fail-soft fallback. Cancelling speech now settles the pending playback request, so a stopped or replaced reply cannot leave the speaking control stuck. Robo Faculty accepts all 15 supported Indian-language codes and can request up to three complementary topic visuals; existing stored visuals are reused before a new image is requested.

Progress views now resolve duplicate or stale module-progress rows safely: an explicit completion always counts as 100%, and the highest valid evidence wins rather than letting an older partial row lower the overall or module percentage. This same calculation is used by learner dashboards, module navigation, learning paths and institute reporting. Opening an external live-session link no longer records attendance or an attendance timestamp; attendance appears only after the session starts and must be verified/marked by the trainer where the external provider cannot report presence.

The UAT deployment applied `20261124110000_trainer_curriculum_insert_returning_policy.sql`. It extends the existing trainer-curriculum read policy only for the direct, authenticated trainer/teacher owner shape already allowed to insert a non-academic draft, fixing the `INSERT ... RETURNING` failure without opening college academic curricula. The UAT host snapshot is `20261124T072839Z`; its frontend was rebuilt on the UAT VM, the `robo-faculty` edge-function source hash matches the checkout, and `https://banking.uat.pluginlive.com/` returned 200. TypeScript and 69 focused checks covering voice, multilingual coach flow, progress, completion, attendance and Robo Faculty passed before release.

Production `v1.1.39` (`11b8a97aa`, branch `release/prod-voice-progress-20261124`) introduced the migration-free portion of this release: Indian female natural-voice defaults on the available coach/Robo Faculty surfaces, duplicate-safe progress, no automatic external-session attendance, and multi-visual Robo Faculty support. The older production tree has no LMS-v2 reading components, so those absent files were not introduced by that scoped port.

Production `v1.1.40` (`4d28d3580`) applied the previously pending database release and dependent application code. The transaction updated `auth_login_otp_challenges` and all three login-OTP challenge RPCs to accept the `admin` role, and extended `curriculum_audience_read` only for an authenticated trainer/teacher's own non-academic trainer draft so `INSERT ... RETURNING` works without exposing college academic curricula. It also activated the admin OTP bridge and the password/curriculum handling fixes. Backup: `/data/backups/prod-auth-curriculum-20261124T082813Z`. Post-release checks confirmed the production bundle and source hashes, HTTP 200, CORS on `admin-otp-login` and `request-login-otp`, the new policy/constraint/function definitions, and an admin challenge prepared inside a rolled-back database transaction. No live OTP was sent during verification.

## 2026-11-24 PROD: admin OTP refinement and scoped LMS database support (`v1.1.41`)

Production `release/prod-v1.1` is now `58d528df8` (tag `v1.1.41`). This is a deliberately scoped promotion, not an LMS-v2 UI rollout:

- **Admin OTP:** `request-login-otp` now resolves an administrator whose Auth email is the mobile alias `<10-digits>@bankready.app`, even when `profiles.mobile` is empty. It still first restricts the lookup to `admin`/`super_admin` roles and rejects ambiguous matches. The Admin OTP screen now uses the existing accessible 30-second resend control; it disables repeat sends while waiting or while a request is in progress, and does not offer SMS recovery from that screen.
- **LMS data support:** one atomic transaction added `live_session_going_counts(uuid[])` (authenticated callers can count confirmed RSVPs only for sessions they can already see), the `topic_attachments_check_owner` cross-catalog trigger (legacy and admin module/lesson catalogs), and `lesson_video_marks` with `mark_video_watched_v1`. The server-side video mark RPC checks credited playback and grants execution only to `authenticated`; `anon` cannot execute either new RPC.
- **Scope deliberately excluded:** no `src/student-lms` pages, LMS-v2 flag, Google-sign-in flow, or additional UAT package was moved. The college-curriculum, DPDP/privacy, and journey-test packages requested for review were already represented by production-equivalent commits, database objects, and policies, so their migrations/functions were not replayed.

The exact migration scripts are recorded in DB-Scripts under `LMS v2 Student Portal/` and marked PROD-applied. The release took `/data/backups/prod-uat-support-20261124T110210Z` (database dump, prior frontend, source-file copies and function archive) before activation. Verification confirmed source/runtime hash parity for the OTP resolver, all four database objects, RLS and grants, `banking_owner` ownership of the new definer functions, PostgREST schema refresh, production HTTP 200, and `request-login-otp` CORS 200. No live OTP was sent during verification.

## Google sign-in for students — DEV + UAT 2026-11-12 (`8bbfa647`), PROD not set up

"Continue with Google" on `/lms/login` (and on the classic `/login`, same flag) signs in through our own GoTrue:
`supabase.auth.signInWithOAuth({ provider: "google" })` → `/sb/auth/v1/authorize?provider=google` → Google →
`/sb/auth/v1/callback` → back to `/lms/login?next=…`, which sends the signed-in student on. Code: `src/lib/googleSignIn.ts`.
(Before this the button called Lovable's hosted OAuth broker, which cannot sign anyone into a self-hosted GoTrue.)

- **Who can use it:** `GOTRUE_DISABLE_SIGNUP=true` stays on, so only a Google email that already belongs to an account
  signs in (GoTrue links the Google identity to that account). Anyone else comes back with
  `error_description=Signups not allowed…` and sees "No PluginLive account uses this Google email…". Mobile-only
  accounts (`<mobile>@bankready.app`) cannot use Google unless their real email is on the account.
- **Google OAuth client:** PluginLive's existing web client `641154247196-9b3p…` (the one user-management-node uses as
  `OAUTH_CLIENT_ID` / `OAUTH_SECRET`). Authorised redirect URIs added 2026-11-12:
  `https://banking.dev.pluginlive.com/sb/auth/v1/callback`, `https://banking.uat.pluginlive.com/sb/auth/v1/callback`,
  `https://lms.pluginlive.com/sb/auth/v1/callback`. The other PluginLive client (`…g44m`) does NOT have them.
- **Per-environment config** (not in git): `~/banking-sb/docker-compose.yml` auth service has
  `GOTRUE_EXTERNAL_GOOGLE_{ENABLED,CLIENT_ID,SECRET}` from `.env` `GOOGLE_OAUTH_{ENABLED,CLIENT_ID,SECRET}` (default off)
  and `GOTRUE_EXTERNAL_GOOGLE_REDIRECT_URI=${API_EXTERNAL_URL}/auth/v1/callback`; apply with
  `docker compose up -d --no-deps auth`. The app build needs `VITE_GOOGLE_OAUTH_ENABLED="true"` in the app `.env`
  (`~/banking-dev-app/.env` on DEV, `~/bankingjobreadiness/.env` on UAT); without it the button is hidden.
  Backups: `docker-compose.yml.bak-google-<ts>`, `.env.bak-google-<ts>`.
- **Check:** `GET /sb/auth/v1/settings` → `external.google: true`; `~/banking-checks/lmsv2/googlelive.cjs <base>` clicks the
  button and must land on `accounts.google.com/v3/signin/identifier` (not `signin/oauth/error`).
- **PROD:** needs the same compose/.env change on `Pl-Prod-Banking` plus the flag in the release build.

## Student LMS v2 (`/lms/*`) — DEV 2026-11-09, UAT 2026-11-12 (`bc76bab8`), PROD not deployed

**Switch (from 2026-11-13, `ebd05488`): `VITE_STUDENT_LMS_V2_ENABLED` (build-time, per environment).** `"true"` → students
sign in on `/lms/login` and land on `/lms/dashboard`; `"false"` or unset → the classic candidate login (`/login/candidate`)
keeps its own OTP sign-in and students land on the classic `/candidate/home`. The `/lms/*` pages work by direct link either
way (design review). Current values: **DEV true** (`~/banking-dev-app/.env`), **UAT false** (`~/bankingjobreadiness/.env`,
user request 2026-11-13), PROD not set (= classic). The tracked repo `.env` has `"true"` (DEV + design preview); the deploy
script copies missing `VITE_*_ENABLED` flags from it, so set an environment's value **before** its first deploy with this
commit. `~/banking-sb/deploy.sh` (DEV + UAT, not in git) matched only `VITE_[A-Z_]+_ENABLED` — the "2" in `V2` was skipped,
so DEV was first built without the flag; both boxes now use `VITE_[A-Z0-9_]+_ENABLED`. Check: `~/banking-checks/lmsv2/landing.cjs uat|dev`.

When the switch is on, every student/candidate lands on the new LMS after login (`STUDENT_HOME_PATH` = `/lms/dashboard`; the login page is
`/lms/login`, same email/mobile OTP as before — auth itself did not change). Trainers, institutes and admins are unchanged.
The UI is the design team's (`designer` branch, Abimanyu S); the user lifted the designer hold **for UAT only** on
2026-11-12 — PROD stays held until UAT is signed off.

| Screen | Route | Data |
|---|---|---|
| Dashboard | `/lms/dashboard` | assigned modules (`loadAssignedModules`), progress, streak/learning time (`student_usage_daily`), skills radar from `sim_attempts.scores`, live sessions (`module_live_sessions`, RPC `live_session_going_counts`) |
| Courses | `/lms/courses` | modules + trainer curricula (`my_assigned_curricula`) |
| Course page | `/lms/courses/:moduleId?topic=N&step=reading\|video\|workspace\|quiz` | `admin_module_topics` (weeks/days/chapters from `metadata.lms`; modules without it are one chapter of lessons), `module_item_progress` (reading + video via `record_learning_activity_v1`), `student_module_topic_progress` (quiz ≥ 70), `user_progress_state.context.lms` (passed chapter quizzes, seen overviews, videos marked as watched) |
| Workspace step | inside the course page | sim packs from `sim-attempt` `list` (best score, resume, workbook flag); role-play and voice call; every workbook (task + scratch) opens in `WorkbookDialog` |
| Mock pitch | `/lms/practice/voice/:versionId`, `/lms/practice/voice/run/:attemptId` | `sim-voice`; client portrait is a still photo |
| Trainer curriculum | `/lms/curriculum/:id` | `curriculum_*`; drawn in the course structure: Course overview → chapter (curriculum subject; phase from `metadata.phase`) → Overview of the chapter → sub-chapters with Reading/Video/Quiz → Chapter quiz (pooled topic questions, max 20, after every sub-chapter). Chapter-quiz/overview/watched marks use `cur:<curriculumId>:…` keys in `user_progress_state.context.lms` |

**Video watch gate (DEV + UAT 2026-11-12, `7a7a816f`):** "Mark as watched" opens only after 80% of the lesson video has
really been played (100% under 2 minutes; every part of a multi-part film, the best of the YouTube alternatives; nothing
counts above 2x or on a hidden tab) and the step completes on its own at 95% — UI rules in `src/student-lms/watchRules.ts`.
The **server decides the mark**: `mark_video_watched_v1(module, topic, items, mode, unplayable)` re-checks the playback
credited in `module_item_progress` with the same thresholds and writes `lesson_video_marks` (learners can read their own
rows, never write). A video that would not load (blocked player, no length after 15 s) can still be marked; it is stored
with `verified = false`. The page retries the call for ~12 s because the player reports played ranges every 15 s.
Course lessons no longer trust `user_progress_state.context.lms.watched` (learner-writable); only curriculum video marks
(`cur:…` keys, no playback tracking) still use it. Migration `20261112120000_lesson_video_marks`. Check:
`~/banking-checks/lmsv2/watchgate.cjs` (DEV, local vite) and `gateuat.cjs` (UAT API refusals).

**Lesson documents and films come from Admin → Modules uploads** (`topic_attachments`, private `attachments` bucket, signed
1-hour links): PDF opens inline, PPT/Word show a download link (no server-side PDF conversion yet), video files play as
course films. A lesson's own files go with it; module-level files go on the first lesson. Migration
`20261111120000_topic_attachments_any_catalog` replaced the legacy-only foreign keys with an owner-check trigger, so
courses that exist only in `admin_modules`/`admin_module_topics` (e.g. the imported ones) accept uploads; files are deleted
with their module/lesson in either catalog. Other migrations in this release: `20261109140930_live_session_going_counts`,
`20261109141500_coach_quiz_sessions_chapter_size` (quiz sessions 1–20 questions, for 20-question chapter quizzes), `20261112120000_lesson_video_marks` (2026-11-12).
DB-Scripts folder: `LMS v2 Student Portal/`.

**Imported courses on UAT (2026-11-12):** Private Banking (`1c0f3c3c-…`, 82 topics) and Fundamentals of Management
(`123dd436-…`, 5 topics) via `scripts/lms/import-static-courses.sql`. Not assigned to anyone — assign through Module Groups.

**Known issues (2026-11-12):**
- **Fixed 2026-11-13 (`05b8c5ef`, DEV + UAT): course lists took ~10 s.** The `module_group_assignments` read policies ran
  `private.trainer_can_view_student_data` / `private.staff_can_manage_student` on every row (4,730 rows → 9.8 s for a
  learner). Migration `20261113090000_module_group_assignments_read_speed` computes the caller's own student ids
  (`private.my_student_refs()`) and staff status (`private.is_student_data_staff()`) once per query and runs the per-row
  checks only for staff — identical rows for every role (verified per user with a row-id digest on DEV and UAT), learner read
  3 ms. Trainer/institute reads of this table are still ~14–17 s (separate, not on the student side). PROD pending.
- **Page loads (UAT, 2026-11-13):** dashboard 11.3 s → 1.4 s, courses 10.5 s → 0.3 s, course page 10.5 s → 0.3 s,
  curriculum 0.6 s. The LMS also keeps its own react-query data in `sessionStorage` (`lms-cache:v2:<uid>`,
  `src/student-lms/lmsCache.ts`; cleared on sign-out, 12 h max) and restores it as stale on refresh, so pages paint at once
  and refetch in the background. Queries whose data holds functions (the plan-access `allowed`) are never saved — the
  first version saved it and refreshed course pages went blank (fixed `b5d8f735`). LMS data stays fresh 5 min; finishing
  a run (`LmsDebrief`) or leaving a curriculum invalidates `["lms"]`. Checks: `~/banking-checks/lmsv2/perf.cjs <uid>`
  (timings), `refreshall.cjs` (every page type by full load + F5, no page errors).
- Reading step shows stored lesson text as plain paragraphs, so AI-written topics show raw Markdown (`#`, `##`, `**`);
  fix = render topic content as Markdown in `ReadingBody` (`LmsCourseDetail.tsx`). Open as of 2026-11-13.
- Course index no longer has a "Course index" heading (since `29a018ac`): checks wait for `Sub-chapter n of N` instead.
- `/lms` without a path returns 403: `public/lms/` (design assets) makes nginx treat it as a directory. `/lms/dashboard`
  and every other `/lms/*` page work; login goes straight to `/lms/dashboard`.
- `~/banking-checks/mod.cjs` is stale: its `/edit/i` button match hits "More actions for Credit Card". Not a regression.
- A voice call started while a typed role-play of the same scenario is in progress continues that attempt (existing behaviour).

Checks (DEV box, `~/banking-checks/lmsv2/`): `lmsuat.cjs <uid>` (UAT dashboard/courses/course page at 1440 and 390 px,
JWT minted like `../asuser.cjs`; UAT tester `cert-uat-test@pluginlive.com` = `b1dc35d0-…`), `lmstrace3.cjs <uid> x`
(course-list and course-page load times), `uatattach.cjs` (admin upload to an imported course, cleans up). DEV-only
scripts (DEV fixtures): `files.cjs`, `curstruct.cjs`, `curquiz.cjs`, `wbdialog*.cjs`, `wbtask.cjs`, `wbvoice.cjs`, `navicons.cjs`.

## Trainer assessment review (2026-10-30)

UAT runs commit `0690bb1a` for the trainer assessment review fix, deployed with
`CENTRAL_LLM_RELEASE=0 DEPLOY_REF=0690bb1a ~/auto_deploy.sh banking main` on the UAT box.
The release applied `20261030060000_trainer_grade_scoped_attempts`, synced the grading function and
rebuilt the frontend on UAT. Rollback snapshot: `~/banking-sb/snapshots/20261030T085339Z`.

- **Hidden standalone assessment:** Shanmuga Prabha's "Interview Prenup check" had no module and was
  excluded by the trainer's mapped-module filter even though Yami had completed it with 18 stored responses.
  The review list now also includes assessments created by the trainer's login or trainer-record ID.
  Learner reads remain bounded by RLS and the trainer roster.
- **Review entry point:** Trainer → Grading opens Assessment Reports. Each completed assessment has
  its own Review button, so reviewers can open that submission rather than only the candidate's latest
  assessment. Ungraded submissions show Pending review instead of Failed.
- **Reliable saves:** `save_assessment_review_v1(uuid,jsonb)` permits grading admins or scoped
  trainers/teachers to review completed attempts. It validates the question set, bounds marks against the
  author's `marks` (legacy `max_score` only as fallback), and atomically saves response marks, all question-type
  totals, per-question grading, completion grading status and report-cache invalidation. The old broad-policy
  draft was not deployed; direct row-update policies remain unchanged. Execute is denied to anonymous users,
  and candidates are rejected by the function's authorization check.
- **Answer display and AI regrading:** Review reads both response rows and legacy answer JSON, resolves
  MCQ option indices/text consistently, and shows coding answers and video transcripts. The
  `grade-assessment-attempt` function now accepts trainers/teachers only when the caller's RLS-scoped
  attempt read succeeds; the service client's unrestricted read is not used to establish their scope.

Verification: 72 targeted tests passed before release. The live browser opened Yami's assessment with all
18 answers, Pending review and an enabled Save button, with no page errors or failed API reads. The deployed
save function successfully wrote all 18 response grades and totals inside BEGIN…ROLLBACK; Yami's actual
marks and pending status were preserved. Candidate review saves and out-of-scope trainer AI regrading return
403; invalid trainer payloads return 400. The deployed grading source matches the repository hash, and the
UAT-built JS bundle contains no DEV, localhost Supabase or hosted Supabase API URLs. Full typechecking still
reports errors in unchanged files; no errors were reported in the changed files.

## Module certificates (UAT 2026-11-04, PROD 2026-11-05)

A learner who completes 100% of a module's mapped items gets a PDF certificate from a frozen snapshot, checkable at `/verify`. Nothing issues until a module is enabled in Admin → Module Certificates, except for corporate candidates, who get one by default (see *Corporate candidate journey*, 9 December 2026). Release guide: `docs/module-certificate-release.md` in the repo.

- **Functions:** `module-certificate` (learner), `module-certificate-admin` (staff, row security decides scope), `certificate-verify` (public, anon key).
- **Rules:** every mapped component at 100%; evidence is server-written only, from the day Stage A shipped. Rank is institute + module, frozen, hidden under 5 learners. An expired subscription downloads through the signed emailed link, because login is blocked.
- **PDF:** `cert-renderer` container, internal only, built from `infra/certificate-renderer`, image about 1 GB, 1 GB memory limit. On UAT its key is in `~/banking-sb/cert-renderer.env` and `functions-secrets.env`, with `CERT_RENDERER_URL`, `CERT_LINK_SECRET` and `PUBLIC_BASE_URL`. Never change `CERT_LINK_SECRET`: it breaks emailed links.
- **Failure:** a failed render keeps its row with `render_status = failed`, and the learner gets a retry button. Status polling never re-renders.

Gotchas found on UAT, for the PROD release:

- `deploy.sh` re-runs `03_grants`, which restores table-wide access and overrides the certificate column list. `~/banking-sb/sql/05_sensitive_columns.sql` now repairs that. Check `has_column_privilege('authenticated','module_certificate','pdf_storage_key','select')` is false after any deploy.
- Signed storage links need `SUPABASE_PUBLIC_URL`, because functions reach storage at `http://gateway:80`.
- The proxy appends the real address to `X-Forwarded-For`, so the **last** entry is the trustworthy one. The first is whatever the caller wrote.
- Each admin has an explicit tab list and many candidates an explicit menu list, so a new menu is denied by default. My Certificates is exempt through `ALWAYS_VISIBLE`.
- Only recreate one service at a time with `docker compose up -d --no-deps <service>`: `MB_APP_DB_PW` is not set in the shell.
- UAT's disk was 99% full. Pruning the build cache freed 15.5 GB; 5.9 GB is free now.

**Certification settings (UAT 2026-11-05):** each module has its own settings in `module_certificate_config` (`components`, `rules`, `display`, `min_overall_score`, `version`), edited through the `module-certificate-settings` function, never directly. A module saved before this keeps its old behaviour: every mapped component counts.

- **Where:** a Certification panel in Admin → Module Certificates, Module Content Builder and the Edit Module dialog (below Save Module, with its own Save settings), and in `TrainerModuleCatalog`. Enable certificate is also on the Add Module dialog and the AI module creator, which is how trainers create modules.
- **Who:** admins edit any module; a trainer edits a module they own (`trainer_id`, `created_by` or metadata) **or one owned by a trainer in their own institute** (UAT 2026-11-19, `f2a180d05`; before that, a co-trainer saw the Enable certificate switch greyed out), and only if their institute has no row in `module_certificate_institute_lock`. Admin-made catalogue modules with no trainer owner stay admin-only. Every save is a row in `module_certificate_config_version`.
- **AI Coach** is recorded by `ai-coach` and `ai-personal-coach` through `record_coach_activity_v1`, into `module_coach_activity`. **Practice** rows are browser-written, so Practice counts for completion only, never score.
- **Minimum score:** below it the module is complete with no certificate (`below_minimum`), and a retake re-scores on the next status check.
- **Sharing:** a secure link to self or up to 3 others, 10 a day, logged in `module_certificate_email`. Bulk ZIPs are stored under `certificates/exports/` and are not cleaned up.
- **Required labels** on the module screen follow certification settings on enabled modules.
- `~/banking-sb/sql/05_sensitive_columns.sql` also covers the four new tables.
- **Minimum score default:** 60 for a module with no settings row yet. A saved module keeps what was saved, including no minimum. A minimum needs at least one scored component.
- **Revoke and reinstate:** a revoked certificate stays revoked. `createCertificate` returns null when a revoked row exists with no active one, the learner's card shows it as revoked (`state: "revoked"`), and only an admin's **Reinstate** in `module-certificate-admin` brings it back.
- **Mark content complete** on a certificate module counts down 22 seconds per topic (server needs 20 active seconds) and shows Complete only if the server agrees. The button follows the certificate's pending list, not `module_progress`, so a topic marked before the certificate was enabled can be completed again. The heartbeat also keeps asking for such a topic, so it can complete with no click.
- **Certificate card links** (`Next: <topic>`) open that exact topic and step on both module layouts.
- **Admin → Module Certificates** has four tabs: Module settings, Issued certificates, Templates, Trainer locks. The Certification report is also in Module Content Builder, and hides itself when the caller has no learners in scope.
- **PDF** omits components that do not apply to the module.

Not done yet: link previews need a host nginx rule for crawlers. Not built: WhatsApp or SMS, the trainer daily digest, an editable email template, PDF attachments, and an institute staff screen. The module page has two layouts in `ModuleDetailView.tsx`: the Certificate card must be on both.

## Account-specific text simulation clipboard — UAT only (2026-11-20)

Copy, cut, paste and the browser context menu are enabled in text-chat simulations for **`jershini.y+00502@pluginlive.com` on UAT only**. The profile email resolves to Auth user `a577d1d0-96f8-49d7-9c0f-a1d6891ece25` (a mobile-login identity); no email-alias wildcard is used. The only account with this grant is that user. Sign out and back in, then refresh, to load the new Auth metadata and frontend.

The switch is the boolean `simulation_chat_clipboard_enabled: true` in service-managed Auth `app_metadata`, preserving the user's other metadata. Editable `user_metadata` cannot grant it. Missing, false or malformed values retain the existing guard. The exception covers the scenario brief and conversation in `SimPlayer` and the UAT LMS text layout `LmsRolePlay`; voice mode, workbooks and drag/drop retain their restrictions. Revoke by setting the flag to `false` and refreshing the session. There is no schema migration or new admin-screen control.

GitHub **`UAT` is `f3c5d762d`**; this change was not pushed to `main`, `Development` or the PROD release branch. Deployed via `~/auto_deploy.sh banking UAT`, built on UAT with its existing environment. Bundle `index-B0o6tu0q.js`; snapshot `~/banking-sb/snapshots/20261120T074901Z` includes the DB, previous dist/functions and `chat-clipboard-auth-before.json` for the account setting. The UAT checkout now uses branch `UAT`. The already-live certificate-owner-institute fix (`f2a180d05`) was preserved byte-for-byte; its local source patch matched the incoming commit. PROD is unchanged by this release.

Validation: 48 relevant tests passed during implementation; the 20 clipboard-specific tests passed again on the updated UAT base. Real browser checks used the enabled account and a separate temporary unprivileged account: native Ctrl+C/Ctrl+V/Ctrl+X worked only for the enabled account in both text layouts; context menu, conversation copy, workbook blocking, drag/drop blocking and voice-mode blocking passed. No browser page errors or API errors. The deployed frontend and Auth sessions were real UAT; simulation responses were intercepted with a sample conversation to avoid creating, expiring or changing real attempts. The target user's 17 attempts (state checksum unchanged) and existing privacy agreement were preserved. The QA account and its consent were removed; only the two browser-test sessions were revoked, and temporary session-token files were deleted. Evidence: `/home/ubuntu/banking-checks/chat-clipboard-20261120/` on DEV.

## Workbook simulation tasks (2026-11-03)

Any Excel-style scenario (lookups, balance sheets, loan schedules, financial models) can be a simulation task, in
**Feedback language:** the judge gets the language name from `languageName()`, never a code. Summary, improvements and next step follow the candidate's language; the model answer and criterion names stay in the pack's English, so a non-English run still shows both.

**Two links between `sim_packs` and `sim_pack_versions`** (`pack_id`, `draft_version_id`): any PostgREST embed between them must name its key, for example `sim_packs!sim_pack_versions_pack_id_fkey(...)`, or it fails with `PGRST201`.

**text Simulations (My Simulations, `SimPlayer` → `sim-attempt`)** and **Robo Play (`SimulationVoiceLive` → `sim-voice`)**.

- **Slot shape** (`spec.task_slots[]`): `{ id, kind: "workbook", instructions, workbook: { sheets: [{ name, cells: { A1: 12, B1: "=A1*2" } }], editable: ["Loans!C2:C20"] }, validator: { type: "workbook", answer: { sheets }, checks: [...], pass_score } }`.
- **What the candidate gets:** `sim_task_fixtures.material.template = { kind, prompt, workbook, editable }` only. The answer workbook and checks stay on the slot (`sim_pack_versions.spec`, staff-only RLS); `publicView`/`publicSlot` never include them.
- **Engine:** `_shared/workbook-core.ts`, fast-formula-parser + formulajs (MIT), injected — browser build `src/lib/workbook/engine.ts`, edge build `_shared/workbook-engine.ts` (`npm:` specifiers, same versions). Parser is not re-entrant: static refs are evaluated first, a parser pool covers OFFSET/INDIRECT. Patched: INDEX across sheets; added OFFSET, INDIRECT, XLOOKUP, XMATCH. Not supported: named ranges, FILTER/LET/dynamic arrays, pivots, charts, macros (HyperFormula would be the swap, commercial licence).
- **Grader:** `_shared/workbook-grader.ts`; checks `values`, `formula_required`, `functions` (any_of/all_of/forbidden), `rule` (Excel TRUE/FALSE formula), `no_errors`, `perturb` (override inputs, recalc learner + answer, compare — catches typed-in numbers), `structure`. Learner edits outside `editable` are dropped server-side. Findings are `{ref:"Sheet!C5", code:"WB_*"}`; `name_issue` replaces messages with number-free `WORKBOOK_FINDING_LABELS`, only `show_fix` shows the expected figure. Submissions write `sim_task_submissions` + `sim_validator_runs` like the other kinds.
- **UI:** `WorkbookWorkspace.tsx` (grid, formula bar, sheet tabs, live recalc, .xlsx download/upload — upload also limited to editable cells; copy/paste stays blocked by the simulation no-clipboard policy). Shared switch `TaskWorkspace.tsx`. Trainer authoring in `TaskSlotsEditor` → `WorkbookTaskFields.tsx`: upload starting + answer .xlsx, editable ranges, checks JSON, **Suggest checks**, **Test this task** (answer must pass, blank must not).
- **AI-written tasks (2026-11-03):** the generator writes `workbook_tasks` (inputs + `[key]` formulas) that `workbook-author.ts` compiles into a `workbook` slot; Studio "Generate Excel workbook task" adds one to an existing draft. **Scratch workbook:** free, ungraded working space in both players, saved in `sim_scratch_workbooks`. Engine lazy-loaded.
- **Excel feel (phase 2, 2026-11-03):** range select, drag-fill / Ctrl+D/R, internal Ctrl+C/V with Excel-style formula shifting, ₹/%/decimal display formats, undo/redo, function autocomplete, column resize, Excel keys (`src/lib/workbook/gridOps.ts`).
- **Trainer review, share, analytics (phase 3, 2026-11-03):** Studio > Attempts shows each workbook try + read-only workbook + scratch; "Share with <persona>" puts labelled figures into the reply; Studio > Analytics has a Workbook tasks card with CSV export.
- **Engine fixes (2026-11-05):** approximate `VLOOKUP`/`HLOOKUP` are our own (the parser returned the key column past the last row). `SUMPRODUCT` and `SUM` with an operator on a range are written out cell by cell before parsing (`expandArrayCalls`), because the parser read only the first cell; ranges of different shape give #VALUE!, and the limit is 2,000 cells. `CLASSIC_NAMES` maps RANK, STDEV, VAR, PERCENTILE, QUARTILE, MODE and COVAR to formulajs. CHOOSE and COUNTBLANK are custom. Stub detection now also catches parser functions with parameters or a TODO comment, so SWITCH and SUBTOTAL come from formulajs.
- **Task stages:** a task whose `stage` list names no real stage in the pack is open at every stage (`slotOpenAt`). AI packs wrote ids like `initial_analysis`, which kept the task shut for the whole run.
- **Not built:** AI scoring of the candidate's spoken explanation of their workbook.

## File storage — OCI Object Storage (DEV, UAT and PROD since 2026-11-11)

`banking-sb-storage` (supabase/storage-api v1.11.13) no longer keeps files on the VM disk on DEV and UAT. It runs
`STORAGE_BACKEND=s3` against **OCI Object Storage** through its S3-compatible API, inside the **existing Assessment
bucket** of each environment, under the `banking/` prefix (= `TENANT_ID`). The app, edge functions and signed/public
URLs are unchanged: everything still goes through the storage API (`/sb/storage/v1`), which now proxies to OCI.

| Env | Bucket | LMS prefix | Files (2026-11-11) |
|---|---|---|---|
| DEV | `pl_dev_poc` | `banking/` | 179 / 396 MB |
| UAT | `pl-uat-assessment` | `banking/` | 180 / 396 MB |
| PROD | `pl-prod-assessment` | `banking/` | 166 / 727 MB (207 on 2026-11-19). `/data/storage` rollback copy **removed 2026-11-19** after a 207/207 check; archive kept 90 days in `pl-prod-lms-backups/one-off/data-storage-20261119.tar` |

Settings in `~/banking-sb/docker-compose.yml` (storage service): `STORAGE_BACKEND: s3`, `GLOBAL_S3_BUCKET: <bucket>`,
`GLOBAL_S3_ENDPOINT: https://bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com`,
`GLOBAL_S3_FORCE_PATH_STYLE: "true"` (required by OCI), `REGION: ap-mumbai-1`,
`AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY: ${LMS_S3_ACCESS_KEY_ID}/${LMS_S3_SECRET_KEY}` from `.env`. The key is
currently the env's existing Assessment OCI Customer Secret Key (DEV/UAT: copied from `corporate-node-v2/.env`;
PROD: from the K8s ConfigMap `api/corp-v2-api-config` `.env`, the same key the PROD Assessment services use;
PROD file `/opt/banking-sb/.env`). An LMS-only key is an open item.

**Object key layout.** File backend on disk: `<path>/<TENANT_ID>/<GLOBAL_S3_BUCKET>/<bucket>/<name>/<version>`. S3
backend: `<TENANT_ID>/<bucket>/<name>/<version>`, e.g. `banking/videos/audio/<id>.mp3/<version-uuid>`. `version`
must equal `storage.objects.version`. Content-type and cache-control are object metadata in OCI (set from
`storage.objects.metadata.mimetype/cacheControl` when migrating) — not xattrs, so the PROD `tar --xattrs` trap
below does not apply once a stack is on S3.

**Rules / gotchas**
- **Lifecycle rules on the shared buckets must always have a prefix filter.** Today's rules only touch
  `verification/`, `proctor/`, `videos/`, `audio/` — a rule with no prefix would delete LMS files (this is how
  question audio was lost on 2026-11-04). Same for any bucket-wide cleanup script.
- **Do not upgrade the storage-api image without re-testing on OCI.** v1.11.13 bundles AWS SDK 3.654; SDK ≥ 3.729
  sends default checksums that OCI's S3 API rejects. Compatibility suite (25 ops incl. 23 MB multipart, range 206,
  304, upsert, signed/public URLs, copy, move, bulk delete) passed against OCI on 2026-11-11.
- Non-ASCII object names (e.g. `ü`) are rejected by storage-api itself (`InvalidKey`) on any backend.
- File bytes still flow through the VM (browser → nginx → storage-api → OCI); the bucket gives durability, not offload.
- PROD switched 2026-11-11 12:04:58Z (storage restart, up in 8 s). Pre-checks: VM → OCI endpoint 200 in 0.13 s and a
  put/get/delete with the PROD key from inside the storage-api image; `pl-prod-assessment` lifecycle got the `banking/*`
  exclusion before any LMS file landed. Verified 165/165 + 8 byte-identical + signed range + 7 MB upload; 0 writes to
  `/data/storage` after the switch. Since 2026-11-19 `/data/storage` is empty (folder still mounted, unused); there is no local
  rollback copy. Every file is only in OCI.
- The local volume `banking-sb_banking-storage` is still mounted but empty on DEV/UAT (contents removed after
  verification). Rollback = copy objects back to the disk layout above and set `STORAGE_BACKEND: file`.
- `rebuild.sh` drops the DB and volume but not the bucket: after a rebuild, old objects remain under `banking/`.

**Migration procedure (used for DEV/UAT, reuse for PROD)** — scripts in DEV `~/lms-storage-migrate/`
(`put.sh`, `verify.mjs`, per-env manifests):
1. Manifest from `storage.objects` (bucket, name, version, mimetype, cacheControl, size); copy files off the volume.
2. Upload each object to `banking/<bucket>/<name>/<version>` with its content-type/cache-control; diff sizes vs disk.
3. Back up compose/.env, set the S3 env, confirm the manifest is unchanged, `docker compose up -d --no-deps storage`.
4. `verify.mjs`: HEAD all objects (size + type), byte-compare 8, gateway signed URL + range, certificate PDF,
   7 MB upload/read-back/delete. Then remove the disk copy and re-HEAD all objects.

## PROD — `lms.pluginlive.com` (built 2026-10-31, NOT launched)

Separate OCI VM **`Pl-Prod-Banking`** (compartment `PluginLivePROD`, VCN `Pl-Production`, subnet `pl-prod-static-website-subnet`,
A1.Flex 2 OCPU / 12 GB, boot 100 GB + data volume 50 GB at `/data`, reserved IP `130.210.28.66`, gold volume-backup policy).
Same self-hosted stack as UAT in `/opt/banking-sb` (DB `banking_prod` on `/data/pg`; files in OCI `pl-prod-assessment/banking/`, see File storage), frontend
`/opt/banking/app/dist` built on the VM, host nginx `banking-prod.conf`, Let's Encrypt cert. New JWT secret and DB passwords
(only on the VM). Seeded 2026-10-31 from a full UAT dump (exact row counts identical on all 273 tables); 3,403 UAT links rewritten.
Nightly `pg_dump` 02:00 IST, copied off the VM to OCI (see **Database backups** below). Build notes: `/opt/banking-sb/PROD-NOTES.md`.

### Database backups (PROD, since 2026-11-19)

The live database stays on the VM (`/data/pg`); backups go off the VM to the private OCI bucket **`pl-prod-lms-backups`**
(compartment `PluginLivePROD`, `NoPublicAccess`).

| Prefix | What | Auto-delete |
|---|---|---|
| `daily/<UTC stamp>/` | `banking_prod.dump`, `metabase_app.dump` (`pg_dump -Fc`), `SHA256SUMS` | 30 days |
| `deploy/prod-<stamp>.tgz` | each pre-deploy backup dir `/data/backups/prod-*` (dump, dist, functions, .env) | 30 days |
| `one-off/` | 2026-11-19 cleanup: old app builds, UAT seed, `uat-storage-xattr`, `data-storage-20261119.tar` (+ .sha256) | 90 days |

- **Job:** cron `/etc/cron.d/banking-backup` 20:30 UTC → `/usr/local/bin/banking-backup` (old version `.bak-20261119`). Dumps,
  uploads, then uploads any `/data/backups/prod-*` without a `.uploaded` marker (so every deploy script is covered without
  changing it). Locally keeps daily dumps 3 days and the newest 2 `prod-*` dirs by date; anything not uploaded is never pruned.
  Log `/data/backups/backup.log`, errors `/data/backups/backup.err`.
- **Upload credential:** a write-only pre-authenticated request (`AnyObjectWrite`, name `banking-prod-vm-backup-write`) in
  `/opt/banking-sb/.backup-upload-url` (600). The VM can add backups but cannot list, read or delete them.
  **Expires 2027-11-19** — create a new PAR and replace the file before then, or nightly uploads fail (visible in `backup.err`).
  Uploads must be real files (`curl -T file`); piped stdin is chunked and OCI answers 501.
- **Lifecycle** needed an IAM policy: `lms-backups-lifecycle` (tenancy root) lets `objectstorage-ap-mumbai-1` manage
  object-family only where `target.bucket.name='pl-prod-lms-backups'` (same pattern as `assessment-media-lifecycle`).
- **Restore:** download a `daily/` dump with an OCI API key (DEV `~/.oci/config` can read), check `SHA256SUMS`, then
  `pg_restore --no-owner` into Postgres **`pgvector/pgvector:pg16`** with the Supabase roles created first (on plain
  `postgres:16` you get ~680 harmless `role does not exist` errors and `rag_document_chunks` is skipped).
  Tested 2026-11-19: 343/343 tables, all row counts identical to live (74,386 rows), 0 errors.
- `/opt/banking-sb/restore.sh` is the 10-31 UAT-seed loader; its input `uat-seed-20261031` now exists only in
  `one-off/` — do not run it on PROD.
- Not covered here: `lmsv2` on the same VM has its own local-only backup (`/etc/cron.d/lmsv2-backup`, `/data/backups/lmsv2`).
- DEV and UAT LMS: DB on the box (docker volume `banking-sb_banking-pgdata`), no backups; files in OCI.

**Storage copy gotcha (hit 2026-10-31):** storage-api's file backend keeps each object's content-type/cache-control in
extended attributes (`user.supabase.*`) on the file. A plain `tar` drops them → every copied file answers **500**
("The extended attribute does not exist", ENODATA) and browsers show "Site wasn't available" on download. Copy with
`tar --xattrs --xattrs-include='user.*'` on both sides (create and extract). PROD's 143 seeded files were repaired by
copying the xattrs from a fresh UAT copy (content verified identical); all 143 objects then downloaded 200.

**Releases:** PROD runs a release branch, never `main` directly (other teams push to `main` before UAT has tested it).
`release/prod-v1.0` = `ce198515`; `release/prod-v1.1` = v1.0 + `4bf921ba` cherry-picked (`d61c289c`, simulation
"Revise …"/skill-profile links went to the non-existent `/journey/candidate/tech` → 404; now `/journey/student/tech`).
The VM records the deployed branch/commit in `/opt/banking/app/.release-branch` / `.release-commit`.
Both PROD (`banking-prod.conf`) and UAT (`banking-react.conf`) nginx 301 `/journey/candidate/*` → `/journey/student/*` so stale tabs/bookmarks of the old simulation links still land (an open tab keeps the old JS and its old links until reloaded).

Before launch (owner's decision, tracked in the notes): third-party keys and `llm_provider_configs` are still **UAT keys**;
UAT/Jev test accounts are still present; email/OTP relay = container `banking-mail-relay` on the VM (copy of the platform `mail-server:uat` image, published on `172.17.0.1:5010` like UAT, env `/opt/banking-sb/mail-relay.env`: UAT SMTP login + auth key by owner decision, `MAIL_ENV=prod-banking`, no `[UAT]` subject tag); MSG91 SMS key is also UAT's;
code is branch `release/prod-v1.1` (`c04b2fad` = UAT `f8a326fe`, 2026-11-02 07:12Z); fixes are merged into the current release branch rather than cutting a new one (owner's call); shared security list on `Pl-Production` allows all ports, so the
host iptables (80/443 open, 22 from DEV/UAT/builder/VCN) is the only filter; every docker port is bound to 127.0.0.1.

## Why it's off the standard deploy path

This app (and its sibling `ailearning.uat.pluginlive.com`) came in as a Lovable-generated SPA cloned straight into the UAT box's home directory, not under `~/frontend/`. Full Banking releases use `~/banking-sb/deploy.sh`. Since 2026-10-16, `~/auto_deploy.sh banking-functions` dispatches to `~/banking-sb/sync-functions.sh` for functions-only releases (repo functions plus the UAT overlay, then an edge-runtime restart); it does not pull, migrate or rebuild the frontend. Snapshot and review overlay changes first.

## Deploying (frontend)

```bash
cd ~/bankingjobreadiness
cp -a dist ../bankingjobreadiness-dist-backup-$(date +%Y%m%d-%H%M%S)   # nginx serves dist/ live; keep a rollback
git pull origin main   # if package-lock.json is dirty from a prior install, `git checkout -- package-lock.json` first
nvm use 20 && npm install && npm run build
```

### Deploy log

| Date | Commit | Migration applied | Notes |
|---|---|---|---|
| 2026-11-13 **UAT** | `ebd05488` (`UAT` fast-forwarded) | none | Student LMS switch `VITE_STUDENT_LMS_V2_ENABLED`; UAT set `"false"` → students back on the classic `/login/candidate` + `/candidate/home` (LMS pages still reachable by direct link). Snapshot `20261113T130313Z`; bundle `index-DB7U_ihZ.js`. |
| 2026-11-13 **UAT** | `29a018ac` (`UAT` fast-forwarded; 17 designer commits by Abimanyu S) | none | LMS design only: course index as Phase › Chapter › Sub-chapter accordion with a topic stepper (DS Stepper states, Ionicons), progress rings, green chapter bar, text-size slider (`localStorage` `lms-text-size`), category tag on every course card (title-derived fallback, else "General"), role-readiness gauge always shown ("Not scored yet" when `swot_readiness_scores` is empty), DS radius tokens 12→8 / 16→12 px. No DB/API changes. Snapshot `20261113T083939Z`; bundle `index-DIpo1zO4.js`. |
| 2026-11-13 **UAT** | `b5d8f735` (`05b8c5ef` + cache fix; `UAT` fast-forwarded) | `20261113090000_module_group_assignments_read_speed` | Student LMS page loads 10–11 s → 0.3–1.4 s (policy rewrite, same rows per role) + tab cache. Snapshots `20261113T031107Z`, `20261113T031754Z`; bundle `index-BZ9q-qgS.js`. |
| 2026-11-12 **UAT** | `7a7a816f` (`UAT` fast-forwarded; includes designer `1c9ea6a2` watch-gate UI) | `20261112120000_lesson_video_marks` (rehearsed in a rolled-back transaction first) | Server-side video watch gate. Snapshot `20261112T112740Z`; bundle `index-CVt9-wf5.js`, no DEV URLs. See *Student LMS v2 → Video watch gate*. |
| 2026-11-12 **UAT** | `8bbfa647` (`UAT` fast-forwarded) | none | Google sign-in for students: GoTrue Google provider configured on DEV + UAT, `VITE_GOOGLE_OAUTH_ENABLED="true"`. Snapshot `20261112T075944Z`; bundle `index-BmWG63Bh.js`, no DEV URLs. See *Google sign-in for students*. |
| 2026-11-12 **UAT** | `bc76bab8` (`Development` fast-forwarded into `UAT`; `UAT` first merged back into `Development` to keep the Robo Stereo Mix fix `cdaf47c0`) | `20261109140930_live_session_going_counts`, `20261109141500_coach_quiz_sessions_chapter_size`, `20261111120000_topic_attachments_any_catalog` (rehearsed in a rolled-back transaction first) + data `scripts/lms/import-static-courses.sql` | Student LMS v2 + designer UI (designer hold lifted for UAT only). Snapshot `20261112T045902Z`; bundle `index-D-jIrwJz.js`, no DEV URLs. See *Student LMS v2*. |
| 2026-08-09 | `6c0429b` | `20260808045623` (as idempotent fixup) | 41 commits; date-fns repin removed the need for `--legacy-peer-deps` |
| 2026-08-10 | `8877a68` | `20260810100000_admin_subscription_rbac_menu_access` | 18 commits; adds **Subscriptions & Access** and **RBAC & Reports** to the admin nav; edge functions 81 → 82 (`request-password-reset`) |
| 2026-08-12 | `bade695` | **none** | 9 commits; multilingual AI coach; edge functions 82 → 83 (`elevenlabs-tts`). Ships **three upstream defects** — see *Upstream defects in the 2026-08-12 release*. One needed a local patch to avoid data loss. |
| 2026-08-24 | `6815d28` | `20260824183000_interview_proctoring_lifecycle` (additive, no fixup) | 6 commits; admin password reset across roles, auth-lock re-entry, assessment question dedup, interview proctoring lifecycle. `interview_sessions` 19 → 48 columns. Unit suite 291/301 → **335/335**. |
| 2026-08-25 | `423fd65` | `20260824220000_assessment_question_canonical_uniqueness` (0 rows deleted, no fixup) | 9 commits; raises `LLM_PROVIDER_TIMEOUT_MS` 15000 → 45000 and widens provider failover to 400/404/422 (fixes generation timeouts), adds a DB-level unique index rejecting duplicate prompts per assessment, fixes a detached-ArrayBuffer bug in Gemini TTS. Unit suite 340/341 (1 stale test literal, not a regression — see below). |
| 2026-08-27 | `5b4b5f2` | none (161 migrations unchanged, no new files) | 7 commits (`423fd65`→`5b4b5f2`); fixes taxonomy 400 errors, bulk-created-candidate OTP compatibility (`bulk-create-users` now writes `Otp_<mobile>_1234`, matching the login policy fix from 2026-08-21). No `supabase/migrations` or fixed-up edge function touched. Unit suite 348/349 (same stale `LLM_PROVIDER_TIMEOUT_MS = 15000` literal from 2026-08-25, still not a regression). |
| 2026-08-28 | `6f87c4c` | none | 1 commit; **module topics now auto-link real YouTube videos** — see *Module videos: search queries vs. playable URLs*. Also the day the UAT **YouTube Data API key was finally configured**. Unit suite 370/371 (same stale `LLM_PROVIDER_TIMEOUT_MS` literal). |
| 2026-08-28 | `9ab7c00` | `20260828083515_llm_settings_tts_columns_and_audit_actor_text` (applied) | Schema-only; **no rebuild** (the commit touches no `src/`). Fixes both Admin → LLM Config save failures — see *Admin → LLM Config could not save*. |
| 2026-09-21 | `b505d58` | `20260919100000_institute_city_management` (verbatim), `20260919110000` (verbatim, no-op), `20260919110001_fix_super_admin_enum` (**fixup** — verbatim would CASCADE-drop `has_role`) | 19 commits; **RBAC role filter gains Trainer**; institute/city masters on registration; hallucination-risk badge in AI coach. See *2026-09-21* section. |
| 2026-09-22 | `d0ebf23` | none | 5 commits; `.env.local` finally removed upstream; types.ts regenerated for yesterday's cities/institute_city tables |
| 2026-09-23 | `420de1d` | 3 applied (remediation via fixup), 1 skipped (PilVidya file), UAT delta file | 30 commits; RLS lockdown on 27 tables; trainers see only mapped students; refresh logs out without Remember me. See *2026-09-23*. |
| 2026-09-24 | `b8008e6` | 7 applied verbatim, repair_missing_modules still skipped | 14 commits + admin-login race fix (AuthContext); trainers RLS lockdown; role_master. See *2026-09-24*. |
| 2026-09-25 | `1205677` | 11 applied verbatim; restore_module_topic_catalog skipped | 36 commits: video studio, simulations, curriculum setup workflow. See *2026-09-25*. |
| 2026-09-25 | `0538e22` | 2 applied verbatim | 8 commits: module save fixes; **all published modules now DB-readable by any signed-in user** (entitlement gate frontend-only). See *2026-09-25 (later)*. |
| 2026-09-26 | `1322956` | 3 verbatim, 2 fixups (menu upsert → DO NOTHING; drop+recreate payment RPC) | 23 commits: AI registry/grounding/quality; 4 new VITE gates set true. See *2026-09-26*. |
| 2026-09-28 | `6bf8a7f` (new line after force-push) | 2 new, via fixup (broken role/column refs) | upstream main force-pushed (112 commits discarded, backup bundle kept); ai-content isTechTrack crash + banking persona fixed. See *2026-09-28*. |
| 2026-10-08 | `8de2037` | none | 1 commit: candidate **module view no longer reloads on click / tab switch**. `useAdminModules` + `useAssignedModuleIds` set `loading=true` on every window `focus`, so `TechStudentJourney` swapped `ModuleDetailView` for a skeleton (remount → lost topic/video position). Focus refetches are now silent; the ~5 MB catalog refetch on focus is throttled to 1/min. Same day: **gzip enabled in `banking-react.conf`** (see nginx note). Checks: `~/banking-checks/modfocus.cjs` (remount regression), `modperf.cjs` (Modules tab timing/payload). |
| 2026-10-08 | `365bd2f` | none | 1 commit: **student plan no longer reverts to Free on the next login**. The plan lives in two places: `profiles.subscription_tier` (what the student console shows) and `students.subscription_tier`. `candidate-otp-login` copies the students value onto the profile at **every** OTP sign-in for institute/trainer-onboarded candidates, so a plan set in Admin → Student Plan Mapping (profiles only) was overwritten at the next login. Both admin plan screens (Student Plan Mapping, Student Tier Manager) now write both tables. ~53 existing candidates still have mismatched values (41 = profile free / students beginner); each will take the students value at their next login unless aligned. Checks: `~/banking-checks/planmap.cjs` (admin UI writes both), `tierlogin.cjs` (plan survives login). |
| 2026-10-08 | `598dbc4` | none | 1 commit: **practice transcripts are speech-only and server-transcribed**. Practice Hub → AI Virtual Video Interview used only browser `SpeechRecognition` (missing in Firefox, `network` errors in Brave/Edge, stops after a pause in Chrome) so transcripts were empty; it now records an audio-only track alongside the video and transcribes it via `ai-interview` `action: transcribe` (Gemini native audio, ~2–4 s); browser text is only a live preview; mic-only fallback when no camera. Transcript boxes on Practice Hub and `/practice/interview` are **read-only** (re-record / Retry transcribe instead of typing). Assessment video answers (`StudentAssessmentTaker`) called `transcribe-audio` with `{audio}` but it requires `audioDataUrl` → always 400, empty transcript; now uses the same `ai-interview` path. Note: `VITE_AI_PRACTICE_SESSION_PERSISTENCE_ENABLED` is not set on UAT, so practice interview sessions/answers are scored but not stored. Check: `~/banking-checks/practicestt.cjs` (fake mic → transcript → scored). |
| 2026-10-08 | `eba2249` | none | 1 commit: **Admin → Modules "Map to Module Group" no longer fails with `duplicate key … module_group_items_group_id_module_id_key` (409)**. `syncLegacyModuleGroup` deleted all of a module's `module_group_items` rows then inserted one, while the `modules` trigger `modules_sync_parent_item` already links the new group; two overlapping calls (re-pick before the list reloads, or Save Module) raced delete/delete/insert/insert. Now: delete only links to *other* groups + upsert `ON CONFLICT DO NOTHING`; re-picking the current group is a no-op. Mapping is two-way trigger-synced (`modules.module_group_id` ⇄ `module_group_items`). Check: `~/banking-checks/groupmap.cjs`. |
| 2026-10-14 | `60a67d3c` | 4 applied: `20261014153000_instant_assessment_reports`, `20261014153000_trainer_menu_workspace` (10 new trainer/teacher menu rows; only existing change = `modules` label → "Modules"), `20261014170000_sim_candidate_attempt_isolation` (**fixed before applying**: `x.mode` with no `mode` column parsed as the ordered-set aggregate `mode()` → "WITHIN GROUP is required"; both mode fields now `a.mode`), `20261015120000_practice_assessment_catalog_rows` (45 catalog ids as unpublished drafts) | 14 commits incl. upstream f25d6873/430449dc/faf4994d/7b550207 (+`livekit-client`). Fixes: **Generate Quiz** 500 (ai-quiz redeclared `response` → worker boot SyntaxError); **AI Coach** 401 for signed-in users (`loadCoachContext` called `auth.getUser()` without the JWT; ai-coach pins supabase-js 2.39.3, ai-personal-coach/chat 2.45.0, which ignore the global Authorization header — JWT now passed explicitly); **simulation typed reply** 400 (`confidence: null` rejected by `.optional()` → `.nullish()`); **practice (catalog) assessments** now save a graded attempt with `proctoring_status='practice'` and no proctoring evidence — My Assessment Analytics shows a Practice badge, Proctoring Analytics lists them as "proctoring not recorded"; **trainer My Students search** blank screen (null email/mobile `.toLowerCase()`); trainer accounts tagged **Trainer** (user_roles) instead of "Admin created"; **copy/paste blocked** in text + voice simulations; proctoring **camera box black** (stream attached before the in-test video mounted — snapshots/face checks were black too); **MCQ option lag** (memoized options + transition, whole row clickable, per-question serialized saves). Known upstream issue: `pil-admin/AssessmentAnalytics.tsx:522` uses `Badge` without import. Checks in `~/banking-checks/`: admin5, trainersearch, trainertag, coachprobe, fnprobe, proctorcam, optlag. |
| 2026-10-23 | `3febbbe1` | 3 applied: `20261023090000_get_my_attempt_result`, `20261023100000_learning_hours_report_onboarded_trainer`, `20261023110000_delete_module_group` | 3 commits on top of f5d01e5e. **View Results blank page** (406 on `assessments`): the results page read the assessment + questions through table RLS, which hides an assessment once the candidate's mapping/window ends and always hides practice drafts (18 of 29 completed UAT attempts) — now via `get_my_attempt_result(attempt_id)` (SECURITY DEFINER, owner or admin only, NULL without a session; questions only after completion), practice note, and "This result isn't available" instead of a blank screen. **Admin dashboard Student Learning Tracker trainer filter** was empty: `learning_hours_report` read only `trainer_students` (0 rows on UAT) — now also `students.onboarded_by`, and the dropdown lists the trainer directory. **Trainers could not delete their (assigned) module groups**: direct table delete blocked by admin-only RLS, error ignored ("Group deleted" shown) — now `delete_module_group(group_id)` (SECURITY DEFINER; admin, owning trainer = trainers.id of auth.uid(), or owning institute user; removes `module_group_assignments`, items/access cascade) with real error toasts and an assigned-group warning. Open product decisions (not built): trainer module visibility inherits every module of the institute's students (Demo Trainer sees 56 with none assigned); trainers see every published assessment (no admin→trainer publish mapping). Checks: resultspage, trainerdropdown, admin5. |
| 2026-10-23 | `4e627b90` + `94012d3f` | none | Frontend only. **Live mic audio wave while recording a spoken/video answer** — shared `src/components/shared/AudioWave.tsx` (bar heights from `src/lib/voice/voiceBars.ts`, voice band ~85 Hz–4 kHz) shown only while recording in all 4 recorders: TakeAssessment video question, StudentAssessmentTaker video answer, Practice Hub interview (`PracticeInterview.tsx`) and the module Video Interview Runner. Reads the already-open stream through its own AudioContext → AnalyserNode (never routed to speakers, does not touch the recording or transcript); status flips from "Listening…" to "Can't hear you — speak up or check your mic" after 2.5 s below the `mouthLevel` noise floor. Checks: `~/banking-checks/audiowave.cjs` (practice interview with a speech fake mic: wave hidden before record, bars move, no page errors; does not submit), admin5, journeytabs, swotadmin. |
| 2026-10-25 | `e464c147` (round 13 merge of `feature/ffmpeg-long-form-render`, 16 commits) | 2 applied: `20261024180000_metabase_student_kpi_reconciliation` (rewrites `metabase_student_dashboard_summary/_evidence` views; anon/authenticated revoked, 03_grants metabase% revoke still applies — probe 401), `20261024190000_curriculum_audience_assignment` (`curriculum_assignments.institute_id`, unique trainer audience index after de-dup — 0 duplicate rows on UAT, `assign_curriculum_audiences_v1` SECURITY DEFINER admin/trainer only, `student_has_curriculum`) | **Curriculum delivery**: admins/trainers assign a curriculum to students, trainers, institutes or cohorts; student dashboard shows assigned curriculum activity and learning time. **BI dashboards**: student/trainer/admin period filters, Metabase student KPI reconciliation. **Email**: onboarding emails from bulk-create-users / trainer-bulk-import / send-onboarding-email, `test-email-notification`, password reset via Resend when `notification_gateway_settings.email_provider='resend'`. UAT has provider `generic` and **no `RESEND_API_KEY`** → onboarding emails count as failed (users still created), password reset keeps the old path; set the key + provider to turn email on. Behaviour change: `bulk-create-users` now rejects rows without a valid email. Trainer dashboard duplicate hydration reads removed; signup location list fixed. Merge conflict in `LearningHoursDashboard.tsx` resolved keeping both the trainer directory (d86eb887) and the new load-error/retry state. Rehearsed both migrations in BEGIN…ROLLBACK first; merged tree: build ok, 11 touched test files / 117 tests pass, 4 new type-only tsc errors (unknown→string in MyAILearningPath/StudentCurriculumDashboard, `Object.hasOwn` lib in metabase-embed). Checks: admin5 5/5, journeytabs, swotadmin, metabase (student+trainer embeds), trainermods, resultspage, trainerdropdown (20 options), audiowave, anon probes on new views/RPC (401/42501). |
| 2026-10-25 | `e8330a6b` (round 14 merge of `feature/ffmpeg-long-form-render`, 6 commits) | 2 applied **via new UAT fixups** (`~/banking-sb/fixups/<same name>.sql`): `20261025120000_metabase_reporting_scope_deduplicate` (journey_track from `modules.metadata` — UAT `modules` has no `track`; UNION NULLs cast to the existing view types numeric(6,2)/trend numeric(8,3), else CREATE OR REPLACE VIEW refuses — upstream bug on any DB that already has the view), `20261025130000_metabase_extended_journey_analytics` (`m.id::text = ls.module_id` for text `module_live_sessions.module_id`; `live_session_rsvps` has no `created_at` on UAT → `COALESCE(attended_at, rsvp_at)`; `student_module_topic_progress.module_title` exists in no migration → `m.title`; freshness view `project_progress` branch `student_id::uuid` — the project view emits text, UNION with uuid fails everywhere). New table `curriculum_resource_activity` (RLS on, 0 policies: anon reads `[]`, insert 42501) written via `record_curriculum_resource_activity` (authenticated). 20+ new `metabase_*` views (student/trainer/admin learning paths, curriculum delivery, extended activity, project progress, subscription, cohort benchmarks, interventions, freshness) — anon/authenticated revoked by the 03_grants metabase% tail (probe 401), `metabase_readonly` can read. | Role-based Metabase dashboard filters (track/comparison flags `METABASE_TRACK_FILTER_ENABLED`, `METABASE_COMPARISON_FILTER_ENABLED`, unset on UAT) + de-duplicated metrics; assigned curriculum shown separately from the module catalogue; **students now see a trainer curriculum only when it is assigned to them** (deff7f4a). Rehearsed in BEGIN…ROLLBACK until clean (5 failures fixed in fixups). Merged tree: build ok, 7 touched test files / 101 tests; only new tsc errors are `Object.hasOwn` lib (Deno-safe). Checks: admin5 5/5, journeytabs, metabase (student+trainer embeds), swotadmin, trainermods, resultspage, trainerdropdown, anon probes. |
| 2026-10-27 | `37572bf1` (main = `64b8c2cb` merge of `feat/otp-relay-sms-fallback` + an `-s ours` merge retiring UAT fallback `1118f2c5`) | 2 applied: `20261026180000_email_login_otp` (upstream; challenges/rate-limit tables, drops `sms_gateway_settings.temporary_otp*`), `20261027190000_student_trainer_email_unique` (case-insensitive unique `students_email_unique_ci` / `trainers_email_unique_ci`, `@bankready.app` placeholders exempt; 0 existing duplicates) | **Real login OTP, `1234` gone.** Student/trainer login = registered email or mobile → **6-digit** code, 5 min, single use (upstream HMAC challenge + per-account/network throttle). Delivery: **email first via new provider `pluginlive_relay`** (PluginLive mail relay, sends as `mandate@pluginlive.com`; secrets `MAIL_SERVICE_URL=http://172.17.0.1:5010/send-email` + `MAIL_SERVICE_AUTH_KEY` in `~/banking-sb/functions-secrets.env`, nothing in `email_provider_credentials`, no `EMAIL_CREDENTIALS_ENCRYPTION_KEY` needed); **SMS fallback** via MSG91 DLT OTP template (`MSG91_AUTHKEY`, `MSG91_SMS_OTP_TEMPLATE_ID`, same as assessment platform) when the account has no real email or email fails. Accounts need one deliverable contact. UAT `notification_gateway_settings`: provider `pluginlive_relay`, from `mandate@pluginlive.com`, domain `pluginlive.com`, `login_otp` on — so onboarding / password-reset emails now really send on UAT too. New students/trainers: email mandatory + unique (forms, admin bulk upload rejects missing/repeated emails, bulk-create-users pre-check). Fixed upstream: 4 files ended with a literal `\n` (syntax error; both OTP functions could not boot, migration could not apply). `functions-secrets.env` changes need `docker compose up -d functions`. Verified live: codes issued for QA trainer + test student, relay POST /send-email 200 ×2, wrong code and `1234` rejected, unknown account generic, resend throttled 429, login page 6 slots, admin5 5/5. **Not verified live:** SMS send (would text a real number) and a full sign-in with a received code. `~/banking-checks` candidate scripts that typed `1234` no longer log in. |
| 2026-10-27 | `30fd7be4` (fast-forward of `feat/otp-destination-welcome-email`, 3 commits) | 2 applied: `20261027200000_login_otp_accurate_retry_after` (`issue_login_otp_challenge` returns the real wait: hourly-cap reset or 30 s cooldown; limits unchanged 5/account, 20/network per hour), `20261027210000_login_auth_user_lookup` (`login_auth_users_by_email(text[])`, security definer, service_role only — anon/authenticated EXECUTE false after the ACL restore) | **First login fix:** a student/trainer row with no linked Auth user failed after a correct code with "Email link is invalid or has expired" — `candidate-otp-login` probed with admin `generate_link(magiclink)`, which for an unknown email silently creates an unconfirmed user and returns a token `/verify` rejects ("One-time token not found"). Now: email lookup via the RPC (canonical `<mobile>@bankready.app` first), else `createUser(email_confirm)`; unconfirmed addresses confirmed before a fresh link. Proven: old path verify 403, new path 200. **Throttle message:** client no longer retries a proxy 400/429 directly and reads the body from `FunctionsHttpError.context` (was "Edge Function returned a non-2xx status code"). **OTP screen** shows the masked destination (`request-login-otp` returns `channel` + `destination`). **Email `*`** on Admin create user / user management / Institute add trainer. **Welcome email:** BankReady-branded template (`buildWelcomeEmail`, default `APP_NAME` BankReady), now also sent by Admin user management, Admin add trainer, Institute add trainer (`send-onboarding-email` accepts `trainerId`: admin, or institute user for own institute). UAT `functions-secrets.env` gained `SITE_URL=https://banking.uat.pluginlive.com` (sign-in button). Verified live: destination `q********5@pluginlive.com`, repeat → 429 "Please wait 30 seconds…", login page text, admin-triggered trainer welcome `sent` via relay, anon 401, admin5 5/5. |
| 2026-10-27 | `6b65d925` (6 commits fast-forwarded onto `30fd7be4`) | none | **Module categories:** trainer journey → Modules (`AIModuleCreator`) and student journey → Modules (`StudentModulesView`) group modules by **domain** (`domain_id` → `domains.name`; same-named domains merged; Uncategorised last) into collapsible sections with module/progress counts. The student Grouped view (assigned module groups) is collapsible too; student sections start closed, but open while searching or when there is only one. **Topic list payload:** `useAdminModules({ topicListOnly: true })` selects `id,module_id,title,sort_order,learning_minutes,created_at,updated_at` instead of `*` (~8.5 MB → ~430 KB per load; was 15–18 s on a slow link). Used by AIModuleCreator, TrainerDashboard, TrainerJourney and TechStudentJourney; `ModuleDetailView` still loads full content. **Module Videos YouTube player** (`ModuleVideosPanel`): sized 100%×100% (controls were off-centre and the frame clipped). `controls=0, fs=0, disablekb=1, iv_load_policy=3` + a click shield over the iframe + our own bar (play/pause, seek, time, full screen on the player box; fixed-viewport fallback on iPhone Safari) → no in-player link reaches youtube.com. Both "Open on YouTube" links removed. **ai-content:** "More AI Generated Content" (`topic_expansion`) 422 `insufficient_source_material` fixed — the fallback source is the module description (+ topic content for `topic_content`). **Admin Create/Edit user:** Institute/Location suggestions are a field-width popover combobox (`src/components/ui/suggest-input.tsx`) instead of a native `<datalist>`. Typecheck count unchanged; full vitest: only the 7 already-failing files. Checks: modcategories (11 groups, 0 rows until expand), studentmodcats (8 sections, topic requests 172+262 KB), ytguard (shield over title/logo, full screen 1500×1000, no popups/navigation), instcombo, admin5 5/5. Candidate checks now use a magic-link session for admin@bankready.app (admin's student profile, 33 modules) because login is SMS/email OTP. **Not verified:** YouTube playback, because DEV/UAT headless gets YouTube's "confirm you're not a bot" page. |
| 2026-10-27 | `92f13017` (2 commits on `6b65d925`) | 1 applied: `20261027220000_trainer_student_insert_without_institute` (recreates `students_insert_scoped` + `students_update_scoped`: a trainer/teacher/institute user may also insert or keep a row they onboarded — `private.is_my_trainer_row(onboarded_by)` — **only with `institute_id` NULL**; defines the SECURITY DEFINER helper + grants so it no longer depends on the UAT fixup) | **Trainer "Add Student" with no institute** (`trainers.institute_id` NULL, e.g. Jershini `jershini.y+lms1@pluginlive.com`) failed with "Permission denied while saving student." — RLS insert only accepted the caller's institutes (empty). Bulk upload worked (service_role). Still refused: onboarded_by another trainer, or an institute the caller is not in. **Trainer "Generate Topics with AI" (`generate-topics`) always failed:** the prompt never stated the checker's rules (≥500 words; `### Case Study 1: Foundation` / `2: Workplace Application` / `3: Exception and Risk`) → every topic failed → 422; and complete topics exceed the 45 s provider deadline → 502 "did not return a usable topic-generation response". Prompt now states the structure; `_shared/llm.ts` per-feature deadline `generate-topics: 150000` (like `ai-content`); grounded topics that miss only structure rules return 200 `requires_review` drafts (UI shows "Review required", saved as draft); grounding failures still 422. Verified live: trainer insert as Jershini in a rolled-back txn OK; Micro Finance generation 200, 5/5 topics approved (601–724 words, 3 case studies) — **took 215 s** (one 150 s attempt likely aborted, the retry succeeded), so slow provider runs can still approach the 300 s worker limit; follow-up = generate topics per call/batch. admin5 5/5. |
| 2026-10-27 | `12f5a842` (1 commit on `92f13017`) | none | **Email login "We could not verify the login account right now" (503) fixed.** `_shared/login-otp-account.ts` (`resolveLoginOtpAccount`, used by `request-login-otp` and `candidate-otp-login`) searched *all* `profiles` by the typed email; an email shared by a trainer login and a separate student login (8 UAT test/demo emails, e.g. jershini.y@, prakash.chinnadurai@) found two owners → "Ambiguous login email mapping". Mobile login was unaffected. Now the role row (`trainers`/`students`) is authoritative: its profile is loaded by its `user_id`, or by its mobile when the row has no `user_id`; the identifier search on `profiles` is only the no-row fallback. **Bulk student template** (`TrainerStudentManager` → `students-bulk-template.csv`) no longer writes a `# schema_version: 3` first line (showed as a stray row in Excel); uploads still strip it from older files. Verified: resolver run read-only against UAT data — 8/8 shared emails resolve (all failed before), mobile results unchanged; live `request-login-otp` healthy (generic 200 for unknown email); bundle template has no schema line. Test `src/test/loginOtpSharedEmail.test.ts`. **Not verified live:** a full email sign-in with a received code (would mail real users). |
| 2026-10-27 | `4b331f5f` (1 commit on `12f5a842`) | 1 applied: `20261027230000_trainer_reads_own_new_module` (SELECT policy "Trainers read own modules" on `admin_modules`: trainer/teacher + `trainer_id` = caller uid or caller's `trainers.id`) | **Trainer "Save as Draft for Review" → "Failed to save module" fixed (every trainer).** The INSERT passed "Trainers create own non-global modules", but `AIModuleCreator` reads the row back (`insert…select().single()` → RETURNING) and every trainer SELECT policy goes through a STABLE helper (`trainer_can_access_admin_module` / `can_manage_module_content`) that looks the module up in `admin_modules` — a STABLE function sees the statement-start snapshot, so the new row is invisible and RETURNING is rejected as an RLS violation. Admins unaffected (role-only check). **Gotcha for any table:** a SELECT policy built only on a helper that re-queries the same table breaks `insert … RETURNING`; give the creator a column-based SELECT policy. Rehearsed as no-institute trainer: module + topics insert with RETURNING OK; other trainer/candidate cannot see the draft. (This deploy's ssh was interrupted, but the remote run completed.) |
| 2026-10-27 | `34a600be` (1 commit on `4b331f5f`) | 1 applied: `20261027233000_live_session_invite_students_without_account` | **Live sessions → Schedule session → Invite students listed only students with a sign-in account.** `list_live_session_invitees()` required `students.user_id`, which a trainer-added student only gets at first login (trainer with 3 students saw 1). Now returns `coalesce(user_id, students.id)`; invites for account-less students are stored under `students.id` (the `rsvps own insert` policy accepts any id the function returns); `get_session_attendees` also resolves names by `students.id`; trigger `students_rekey_live_session_invites` (AFTER UPDATE OF user_id → `private.rekey_live_session_invites`) moves those invites to the account id when the account is linked (student side reads by auth uid; duplicates collapse to the account row). `LiveSessionsManager` reloads the invitee list on every dialog open (was cached for the page → newly added students missing). Verified live: trainer `jershini.y+lms1` lists 3/3; rehearsal: invite insert passes RLS, other trainer cannot see the student, invite re-keyed on link. |
| 2026-10-27 | `a8cd11af` (1 commit on `34a600be`) | none | **Forgot password (`request-password-reset`) failed for every email/mobile** with 500 `22P02 invalid input syntax for type uuid`: `lookupTable2` queried the uuid columns `user_id`/`id` with the raw identifier. Now only for a UUID. `maybeSingle()` on email/mobile → `limit(2)`, a table with 2 matches is skipped as ambiguous (shared test emails); `students`/`trainers.id` is no longer treated as an auth user id (only `user_id`; profiles may fall back to `id`). **Also fixed (was masked by the crash):** the auth-users fallback compared `"" === ""` — an email has no 10-digit mobile — so an unknown email matched an arbitrary account and would have mailed that person a reset link. Mobile = exactly 10 digits and only for non-email input; every fallback comparison needs a non-empty key. Verified: resolver read-only vs UAT data (unknown → no target; known email/mobile → right account); live unknown email → generic 200, no function error. |
| 2026-10-27 | `9653988e` (1 commit on `a8cd11af`) | none | **Admin login with the registered email always failed** ("email or password is incorrect"). Auth users are mostly `<mobile>@bankready.app`; the admin screen asks for the registered email (`profiles.email`, e.g. gmail), but `signInWithPassword` only knows the auth email. New edge function **`admin-email-login`** (anon JWT; body `{email,password}`): profile email → users with `admin`/`super_admin` role (max 3) → auth email via service role → password checked server-side → returns `{access_token, refresh_token}`; every failure = same `401 invalid_credentials`; the auth email (contains the mobile) never reaches the browser. `Login.tsx` calls it only after a normal sign-in with a non-`@bankready.app` email fails, then `setSession` + the existing admin-role check. Verified live with a throwaway admin (deleted after): not-admin 401, right password → session for that user, wrong password 401, unknown email 401, auth email not in response. |
| 2026-10-28 | `5efc1637` (22 upstream commits `9653988e..6dd3933d` + 1 fix) | 9 applied: `20261027140000_registered_user_email_uniqueness` (**UAT fixup**), `…150000_institute_subscription_validity_and_login_enforcement`, `…160000_global_registered_email_write_guard`, `…230000_sync_institute_validity_to_new_members`, `…240000_admin_candidate_plan_validity`, `20261028120000_institute_corporate_master`, `…130000_admin_duplicate_identity_role_visibility`, `…140000_youtube_api_key_fallbacks`, `…150000_fix_email_guard_and_identity_control_triggers` (ours, on main) | Upstream: institute/candidate subscription validity + login enforcement, global unique registered email (preflight RPC + write-guard trigger on profiles/students/trainers), corporate org type in admin master, duplicate email/mobile audit, proctoring filters, YouTube API key fallbacks, candidate terminology/branding, idempotent topic progress. **Three upstream DB defects caught in rehearsal:** (1) `140000` raises by design while duplicate registered emails exist — UAT has 5 duplicate PROFILE emails (jershini.y@, jershini.y+lms1@, prakash.chinnadurai@pluginlive.com, lester.monis@qualitykiosk.com, reemagayathriprakash@gmail.com — trainer+student test logins); `~/banking-sb/fixups/20261027140000_…sql` creates each unique index only where a table has no duplicates (students + trainers created, **profiles NOT**), rest verbatim; **re-run upstream file after reconciling those accounts**. (2) `160000` guard rejected NULL/blank email on INSERT but `handle_new_user` inserts the profile with `user_id` only (`profiles.email NOT NULL DEFAULT ''`) → **every new auth user would fail** (signup, first OTP login, admin create user, bulk) — fixed in `150000`: uniqueness enforced only when email set. (3) `230000` restated `prevent_client_identity_control_mutation` with combined per-table expressions → `record "new" has no field "status"` on **every non-admin profile UPDATE** (UAT had a nested fixup since 10-15) — fixed in `150000`: per-table protected-column list compared via `to_jsonb`. `APP_NAME` unset on UAT (code default BankReady). Rehearsal (`~/banking-checks/dryrun_20261028.sh`): per-role read counts identical before/after, escalation probes blocked, own profile edit OK, own plan change refused, duplicate email refused, new auth user gets a profile. Live: site 200, no hosted/dev URLs, 0 function errors, login-otp/password-reset/admin-email-login smoke OK, `/`, `/login/{candidate,trainer,admin}` render with 0 page errors. **Hosted/PROD has the same 3 defects** if these migrations are run there. |
| 2026-10-28 | `a8d1bca8` (1 commit on `5efc1637`) | 1 applied: `20261028160000_trainer_group_assign_own_roster` | **Trainer → Module Groups → New Group → assign candidates failed** ("permission denied for function trainer_can_access_module"). Two causes: (1) **UAT-only:** 38 SECURITY DEFINER functions (incl. `save_module_group_mapping`) are owned by `banking_owner` (non-superuser replay role; hosted = postgres); nested calls are permission-checked as the owner and helpers with PUBLIC revoked failed. `~/banking-sb/sql/03_grants.sql` now ends with `grant execute on all functions in schema public to banking_owner` + default privileges for future functions (applied live too; survives the ACL snapshot/restore, which only touches PUBLIC/anon/authenticated/service_role). (2) **App (also hosted):** `save_module_group_mapping` accepted only students in the staff member's institute → a trainer with no institute could assign nobody. Now: same institute OR onboarded by the trainer OR linked in `trainer_students` (same rule as `list_live_session_invitees`); institute staff unchanged; error text 'Staff assignments must target students on the staff member roster'. Verified live (rolled back): trainer `jershini.y+lms1` maps own module to own student → group + item + assignment rows; off-roster student refused. Not changed: the separate "assign an Admin group to my candidates" flow still requires the trainer to have an institute (`assign_admin_module_group_to_trainer_students`, FE message). |
| 2026-10-28 | `fbcfed43` (on upstream `7058daf3` incl. `6ca3627f`) | 1 applied: `20261028170000_learning_paths_owner_scoped_rls` | **Candidate module page crashed** ("Something went wrong — Download is not defined"): `ModuleDetailView` rendered uploaded curriculum materials with the `Download` icon without importing it (only undefined name per tsc) — fixed upstream `6ca3627f` while ours was in flight. **Security (also hosted):** `learning_paths` still had the compat `learning_paths authenticated read/write` = `FOR ALL USING (true)` (from `20260710120000`; `20261026170000` fixed only `candidate_learning_paths`) → any signed-in user could read/rewrite/delete every candidate's personal path (rehearsed: a candidate updated another's path). Dropped; new `Learners read configured learning paths` (user_id IS NULL) + `Staff manage configured learning paths` (admin/institute, user_id IS NULL); owner + admin-read policies unchanged. **Module scoping:** `useStudentLearningPaths` read every visible path as a configured path → other candidates' personal paths showed as "Your learning paths: , , , ," and drove the module filter; now `.is('user_id', null)` + blank titles skipped. **Known gap:** `learning_paths.user_id` is NOT NULL on UAT, so configured paths cannot be created (admin Learning Paths manager insert fails) — schema decision pending. Upstream main has 1 tsc error in `AdminDuplicateMobiles.tsx:131` (type only; Vite build unaffected). Verified live: headless as Renisha (magic-link session) on `/journey/student/tech?tab=modules&module=dfe75818…` → module + 5 topics + uploaded .docx, 0 page errors, no learning-paths line. |
| 2026-10-28 | `d6eed193` (2 commits on `fbcfed43`; deployed with `DEPLOY_REF=fix/trainer-group-assign`; later rebased + pushed to GitHub as `fe2f8979` + `9939dd7d`) | none | **Placeholder email shown as the person's email:** mobile sign-ins use auth email `<mobile>@bankready.app`; My Profile header + Account diagnostics, journey identity (name fallback + email used in reports/sessions), candidate home, student profile page and video-quiz sandbox read `user.email`. New `src/lib/displayEmail.ts` `registeredEmail(profileEmail, authEmail)` (profile email, else auth email unless placeholder) used in all of them; test `src/test/displayEmail.test.ts`. **Schedule Live Session module list** read only the built-in `modules` catalog, so admin/trainer-created `admin_modules` (e.g. Micro Finance Loan Operations) could not be chosen; now also published `admin_modules` (RLS-scoped), deduped; `module_live_sessions.module_id` is text, no FK. Verified live headless: Renisha /profile shows `jershini.y+stulms3@pluginlive.com`, no `@bankready.app` anywhere; trainer jershini.y+lms1 Schedule Session → 108 options incl. Micro Finance, 0 page errors. |
| 2026-10-28 | `9013a355` (on `d6eed193`; deployed via `DEPLOY_REF=fix/trainer-group-assign`; **pushed to GitHub 2026-10-28 after rebase as `fe2f8979`/`9939dd7d`/`0e3e59e7`** on top of team commits `25715e16`/`630a372f`/`4aa108f7`; UAT checkout reset to `fbcfed43` so the next plain deploy fast-forwards) | 1 applied: `20261028180000_list_institute_coordinators` | **Coordinator Review → new "Institute Coordinators" section** above the candidate list (now titled "Candidate Review"): institute-role user accounts with name, institute, email, mobile, candidate count (students in that institute), status. RPC `list_institute_coordinators()` (security definer) returns them to admin/super_admin/trainer/teacher — **all institute accounts** (product decision 2026-10-28) — and nothing to others; anon EXECUTE revoked (kept by the deploy ACL snapshot). Verified: rehearsal trainer 1 / admin 1 / candidate 0 / anon denied; headless as trainer jershini.y+lms1 → 1 row (QA Banking Institute User 20261015, 4 candidates), 0 page errors. **Open, pre-existing:** (a) per-candidate coordinator feedback insert fails for trainers (`coordinator_feedback_participant_manage` WITH CHECK needs student_id/coordinator_id = caller; insert sets neither → 0 rows ever saved); (b) **`topics` RLS is per-row expensive**: `can_manage_module_content` / `module_content_visible_to` cost ~20–25 ms per call and run per topic row (892) → trainer `select count(*) from topics` 18.6 s at load ~9 (96 s under contention), candidate 3.7 s for 0 rows; trainer dashboard requests time out (nginx 499, browser ERR_HTTP2_PROTOCOL_ERROR) → "Some dashboard data could not be loaded". Fix idea: evaluate access once per module (set-returning helper / hashed subplan), not per topic row. |
| 2026-10-28 | `107a3e06` (main: team `25715e16` `630a372f` `4aa108f7` `497d4155` + ours `33e74f34`, `107a3e06`) | 2 applied: `20261028180000_list_institute_coordinators` (re-run, idempotent), `20261028180000_trainer_scoped_project_review` (**fixed in repo**: project_assignments.student_id is uuid but `private.current_user_owns_student_id`/`trainer_can_view_student_data` take text → migration aborted everywhere; added `student_id::text`) | **1000-candidate bulk upload (Jershini).** (1) **Rate limit bug:** trainer-bulk-import summed the CUMULATIVE `ok_count` of jobs updated in the last 60 s → one running job counted as "600 rows this minute" forever; upload stalled after 600 ("Rate limit: 600 rows/min"), then 10 rows "Failed to send a request to the Edge Function". Now counts `students` with `onboarded_by = trainer` and `created_at` in the last 60 s; pacing toast is one info toast, client keeps going. Team `4aa108f7` makes transport errors pause+resume instead of false failures. (2) **Trainer dashboard dead after 600+ candidates** (Total 0, spinner, "Some dashboard data could not be loaded"): queries put every candidate id in the URL (`.in(...)`); 676 ids ≈ 25 KB → **414 at both nginx layers**, and over HTTP/2 the whole connection is dropped so unrelated requests fail too (ERR_HTTP2_PROTOCOL_ERROR, nginx 499). New `src/lib/inChunks.ts` (batches of 100, 4 parallel, merges rows/counts/first error; test `src/test/inChunks.test.ts`) applied to useAdminModules, useTrainerScope, module-catalog assign, coordinator review, diff analytics (merge → re-sort/cap; counts summed), curriculum studio/builder, simulations, admin plan/tier/learning-path bulk updates. **Rule: never pass a roster-sized id list to `.in()` — use `inChunks`.** Hosted Supabase has a URL limit too. (3) Bulk dialog footer sticky (Import visible above 1000-row preview). Verified live: headless trainer jershini.y+lms1 → dashboard 9.9 s, Total Candidates 676, no banner, longest REST URL 4,004 chars, 0 failed requests; bulk dialog Import in viewport. Rehearsal (dryrun_20261028.sh fix branch): probes unchanged; project tables empty on UAT. **Still open:** topics RLS per-row cost (dashboard ~10 s) — see `9013a355` row. |
| 2026-10-28 | `3a477c36` (on Raj-session `c4197731`/`73d22d5f`/`8bd7e61c`, which dropped the quiz module FKs so admin-built modules can be quizzed, migration `20261028190000_quiz_module_fk_any_catalog`) | none (ours) | **Candidate practice ignored assignments (Renisha: only Micro Finance assigned).** One rule now: `src/lib/assignedModules.ts` `loadAssignedModules` (direct grants + live Module Groups assigned to learner/cohort/institute; empty = nothing) + `loadModuleCatalog` (published rows from `modules` AND `admin_modules`). `useAssignedModuleIds` and `loadEnabledModuleIdsForFeature` both use it (the latter ignored group assignments → empty → pages showed **all** modules). Quiz Practice read only `modules` ("No assigned modules" for admin-built modules); Practice Hub gated by learning paths (none → all) + static tech catalogue; Interview/MCQ/Descriptive treated empty as all and Interview appended the static catalogue — all now assigned-only from both catalogs, topics from `topics` + `admin_module_topics`, per-group `*_enabled` flags still apply. **AI Coach voice "reading something else":** `speak({preferImmediate})` spoke via the browser voice first; with no Tamil voice installed (most Windows Chrome) the browser read Tamil text with an English voice. Now immediate browser speech only if the browser has a voice for the language (else server/ElevenLabs), and the browser fallback never reads a non-English language with an English voice. **"Edge Function returned a non-2xx" on interview** at 11:33:31Z = the functions restart of a deploy (candidate-otp-login 502 in the same second) — not a code bug. Verified live as Renisha: Quiz lists Micro Finance; Practice Hub no unassigned modules; Interview dropdown only Micro Finance; `ai-interview` generate 200 with 5 questions (61 s — slow). Tests: `src/test/assignedModules.test.ts`. **Note:** a deploy restarts functions ~1 min; in-flight calls 502 — deploy outside test sessions or warn testers. |
| 2026-10-28 | `a437c495` (on team `324f7069` etc.) | 2 applied: `20261028200000_trainer_candidate_roster_visibility` (team), `20261028210000_trainer_roster_policy_set_based` (ours) | **Candidate Question Bank showed every module + staff tools.** TechStudentJourney rendered the admin `QuestionBankViewer` (audience defaulted to admin): all readable questions + bundled sample questions for unassigned modules, every module group, AI Generate / Upload tabs, Admin agent, select/delete (RLS blocked the writes). New `audience="candidate"`: read-only, only assigned modules (shared assigned-modules rule), no bundled samples, only groups containing an assigned module, candidate empty state. **Perf:** team policy `students_select_trainer_roster` called `private.trainer_can_view_student_data` twice per students row → students read 64 ms → 1,055 ms (trainer) / 1,277 ms (candidate) / 1,876 ms (other trainer). Replaced by `private.trainer_roster_student_refs()` (text[]) compared via InitPlan (`= any ((select f())::text[])` — without the cast PG reads it as `text = text[]`). Rehearsed: identical visibility 677/1/15/792; live trainer 113 ms. **Rule: never call a security-definer check per row in a policy on a hot table — collect the caller's scope once.** Verified live as Renisha: Question Bank has no Generate/Upload/Agent/Select-all, 0 questions + candidate empty state (no Micro Finance questions exist yet), groups only "Micro Finance (1)". Open: candidates can read `correct_answer` of questions of assessments mapped to them (`assessment questions mapped read`) — answer-key exposure before attempting, product decision. |
| 2026-10-28 | `7e1f085d` (1 team commit on `a437c495`) | none | Team fix "prevent fabricated interview scores" in candidate practice: `ai-practice-interview`, `ai-practice-descriptive`, `_shared`. Functions/frontend only, no new env vars. Verified: site 200, no hosted/DEV URLs in bundle, 0 function errors after restart. |
| 2026-10-28 | `7e1f085d` (no code change) | none | **Maintenance window 14:26–15:3x UTC.** Taken down on request by another session: nginx `banking-react.conf` got a `# MAINTENANCE-BEGIN … # MAINTENANCE-END` block (`error_page 503 /maintenance.html`, page in `/var/www/banking-maintenance/`, every path incl. `/sb/` and `/metabase/` → 503); backup `/etc/nginx/banking-react.conf.bak-predown-20261028T142634Z`. Containers and data untouched. **Restored** by deleting that block (`sed -i '/# MAINTENANCE-BEGIN/,/# MAINTENANCE-END/d'`), `nginx -t`, reload; config equals the pre-down backup (one blank line). Verified: site/login 200, REST 200, auth health 200, request-login-otp OK, Metabase 200, `/` + 3 login pages render with 0 page errors. **How to tell a takedown from an outage:** a 503 in ~60 ms with title "BankReady is temporarily unavailable" = maintenance block, not a crash. |
| 2026-10-28 | `50ad4522` (on team `7b412ffc` guided module learning flow) | none | **Module quiz + Quiz Practice failed** for Forex Operations (Renisha): `ai-quiz` returned 502 unless every requested question passed the source-evidence check ("Only 9 of 10 source-grounded questions"), and one generation took ~70 s on a long module so the top-up attempt pushed calls to ~144 s, near the 150 s worker kill (gateway 502 "Please try again"). Now returns the grounded questions when ≥60 % (min 5) pass; top-up only starts within 65 s. **Diagnostic Assessment asked engineering/AI questions:** `generate-diagnostic-quiz` was hard-coded to an AI curriculum (AI Basics, Prompt Engineering, LLMs, RAG…) with AI fallback questions. `DiagnosticAssessmentDialog` now sends the learner's assigned module ids (shared assigned-modules rule; Start waits for them); the function reads those modules' titles/descriptions/topic titles (service role, max 8) and generates 10 questions spread across them (topic = module title); never the AI fallback for them (503 retryable). No assignments → old generic baseline. Verified live as Renisha (Forex + Micro Finance assigned): diagnostic 10 questions, 5 Forex + 5 Micro Finance, 37 s; Forex quiz 200 with 10 questions in 44 s. |
| 2026-10-29 | `0fbf27a5` (7 team commits on `50ad4522`) | none | Team: My Live Sessions moved into a dedicated curriculum menu; Robo startup persistence errors surfaced; topic-progress duplicate/mirrored conflict recovery; **ai-quiz access check now `module_content_visible_to`** (same rule as module content RLS; resolves admin modules' source_module_id); optional video-availability / schema columns tolerated; resource-id validation. Functions: `ai-quiz`, `sim-voice`, `_shared`. No env changes. Our 10-28 fixes intact (ai-quiz partial acceptance + top-up deadline, diagnostic from assigned modules, assigned-modules rule, inChunks, candidate Question Bank). Verified: Renisha `module_content_visible_to` true for Forex + Micro Finance; site 200; no hosted/DEV URLs; 0 function errors after restart; `/` + 3 login pages render, 0 page errors. |
| 2026-10-29 | `8aee599a` | 1 applied: `20261029100000_coach_context_admin_modules_and_performance` | Renisha (Forex + Micro Finance assigned), 6 issues. (1) **Quiz generation silent failure:** Gemini 2.5 counts hidden reasoning inside `max_tokens`; with ai-quiz's long strict prompt the reply had no tool call and no text (`attempts: 0`) → "AI did not return usable quiz questions". Now `reasoning_effort: "low"`, budget 6k–16k, empty completions logged with finish_reason (`empty_response`). Forex quiz 200 / 10 questions in 25 s (was 80–144 s / failing). (2) **Dashboard "Assigned module hours 0h"**: `my_assigned_module_hours()` read only built-in `modules`; now `loadAssignedModuleHours` (shared assigned rule, both catalogs, learning_minutes, group name) → 8.5 h. (3) **Unmapped assessments shown to everyone**: `metadata.student_visible` (no admin control; seed/backfill default — all 5 unmapped published assessments had it) published them to all candidates. `assessmentMatchesStudentModuleAccess` is now assignment-only (assigned module or direct assignment); test updated. (4) **AI Coach blind**: `get_coach_context` listed only built-in modules (0 for Renisha) and sent no learner data. Now + published `admin_modules` visible via `module_content_visible_to` (mirrors of included legacy modules skipped) + `performance` {module_progress (title via modules/admin_modules join), quiz_averages, recent_assessments} from the learner's own records; ai-coach, chat, ai-personal-coach pass it. (5) **Coach quiz printed raw JSON**: quiz mode now requests Markdown (bold numbered questions, A–D, **Answers** section). (6) **Simulation module list** (Studio, bulk generator, dashboard titles) read only `modules`; now both catalogs; `sim-generate-pack` reads title/description/domain via `moduleRow` (modules → admin_modules), access check still first (test updated). Verified live: all 6 as Renisha / trainer jershini.y+lms1. **Open (security, not changed):** policy `Authenticated can view all quiz attempts for leaderboard` = `USING (true)` on `quiz_attempts` — any candidate reads every learner's attempts incl. answers (Renisha: 128 rows, 22 users, 0 own); leaderboard should use an aggregate RPC. |
| 2026-10-28 | `10c4df35` (ours, on `3a477c36`) | none | **Topic videos: GPT maker + independent Gemini checker.** Micro Finance QA: 8 of 10 topic videos came from the LLM rescue path, which also saw off-topic-flagged (score 5–14) and Hindi-tier candidates — "What is NPA" for PAR/early warning, a sales objection talk for ethical collections, a UPSC lecture, an Aadhaar API talk. Now: rescue pool = primary language, score ≥ 15, no off-topic flag; maker (`ai-video-suggest` → `gpt-5`) picks; checker (`ai-video-checker` → `gemini-2.5-pro`) validates every assigned video. **Config added on UAT:** two `llm_provider_configs` rows copied from the global OpenAI/Gemini rows (feature + model only). Helpers kept out of `_shared` so the push did not trigger `deploy-candidate-auth.yml` (hosted project). Verified live: field-ops topic → *Microfinance Delivery Models in India*, disbursement → *JLG Disbursement Process Spandana*, both `maker_model=gpt-5-2025-08-07`, `checker_model=gemini-2.5-pro`; group formation + portfolio topics → "Search YouTube" fallback (maker rejected the only Hindi near-miss). Existing modules keep old videos until regenerated. Pre-existing on main (not ours): 14 vitest files fail (coach*, simulation*, roboHandsFree, sidebarNavigation, credentialForms, welcomeEmail…). |
| 2026-10-28 | `c965a1d8` (ours: `e2f5575d`, `e85fb6e3`, `c965a1d8` on team `c6097181`) | none | **Hindi topic videos blocked.** Forex Operations topic 1 had `b43Uik8dceA` (English title, YouTube audio tag `hi`). Now: YouTube audio-tag gate + **Gemini listen step** (60 s clip from the URL, `ai-video-listen` → `gemini-2.5-flash`, row added on UAT) before the checker; `zxx`/`und` tags count as unknown. Audit `video_candidates.metadata` gets `youtube_audio_language`, `heard_language`, `heard_english_share`, `heard_summary`; verification gets `language_verified`, `heard_language`. Verified live: FEMA `eeMG4js7PfY` heard `en`, Nostro/Vostro `p5MeyD3oY_E` heard `en` (new pick for Forex topic 3 run). **Data fix:** removed the Hindi URL from Forex topic 1 `suggested_videos` (no English replacement found → "Search YouTube" fallback). Note: YouTube results vary per run (GPT writes fresh queries), so a topic that got a video once can come back empty. Latency ~30–60 s per topic. |
| 2026-10-29 | `89445eac` (ours, on `8aee599a`) | none | **Trainer candidate pickers: search + Select all.** Trainer → Module Groups → New/Edit Group → "Assign to your candidates" and the "Assign Admin-managed group" dialog listed every roster candidate (676 for jershini.y+lms1) with per-row checkboxes only. `ModuleGroupsManager.tsx` now has a search box (matches the shown label = name — college) and a `SelectAllCandidates` checkbox (`Select all (N)`, indeterminate when partial) that applies to the **visible** (search-matched) candidates; picks outside the current search are kept; in the admin-group dialog it skips already-assigned (disabled) rows. Search resets when a dialog opens. Save path unchanged (one `save_module_group_mapping` / `assign_admin_module_group_to_trainer_students` call with the id array). Also confirmed: `8aee599a`'s dashboard fix was already live (built 04:17Z) — Renisha now 8.5 h assigned / 7 % completed. Checks: `~/banking-checks/groupassign.cjs` (read-only: 676 → search 99 → Select all 99 → kept after clearing search, indeterminate → full 676 → clear), admin5 5/5, swotadmin. |
| 2026-10-29 | `5fb51252` (ours, on `89445eac`) | none | Prakash, module **Islamic Banking KYC Process** (built-in `modules` row, notes in `topics`). (1) **Video quiz 502 "Quiz generation incomplete"**: `generate-lesson-video-quiz` read lesson notes only from `admin_module_topics` → built-in modules fell back to the short YouTube description (no captions server-side) → the evidence check rejected every AI quote, and the loop stopped after the first empty round. Now `moduleLessonNotes` reads `admin_module_topics`, else `topics`; a first empty round is retried once (rejected candidates fed back). Verified live: CIP lesson `13463645` 200 / 10 questions / evidence_source `lesson` in 73 s (was failed). (2) **"Failed to fetch more videos: Checker rejected the videos: …"** was the checker correctly refusing general-KYC videos for an Islamic-banking topic, shown as a red error with the whole reason; `ModuleVideosPanel` now shows a neutral note "No new videos matched this topic closely enough…" (reason in tooltip) for checker-rejected / wrong-language outcomes; quota/network errors stay red. (3) **AI Coach header** (`ModuleAICoachPanel`) wrapped the topic subtitle one word per line: header row `flex-wrap`, title block `min-w-0 flex-1`, subtitle `line-clamp-2` + title attr. Test: `videoQuizGrounding.test.ts` (catalog + retry contract). **Open (not fixed, needs migration):** `student_module_topic_progress` FKs reference only `admin_modules`/`admin_module_topics` → topic progress on built-in modules 409s (`module_id_fkey`) → "Progress is temporarily unavailable" in the coach. |
| 2026-10-29 | `5ef599dd` (ours, on `5fb51252`) | none | Renisha, Forex Operations. (1) **"Module Not Found" flash on open:** `ModuleDetailView` decided "not found" as soon as the id was not a built-in module, but trainer/admin-built modules (`useAdminModules`, `admin_modules`) load asynchronously (~5 s for this learner), so every admin module first showed "This module may have been removed or the link is invalid". It now shows a `Loading module...` spinner while `useAdminModules().loading` is true; "Module Not Found" only after loading finishes with no match. (2) **Module Quiz "Start Quiz" card removed** from the admin-module Quiz step (the per-topic **AI Quiz** — `TopicQuizPanel`, Generate Quiz — remains and still marks the step complete at ≥70 %). Built-in (static) modules keep their Module Quiz: it is their only quiz. Verified live headless as Renisha: loader at ~5 s → module at ~10 s, "Module Not Found" never rendered, Quiz step has 0 Start Quiz buttons, AI Quiz present, no page errors (`~/banking-checks/modflash.cjs`). |
| 2026-10-29 | `dc6eb08f`, `143f75f9`, `b9a6f488` (ours, on `5ef599dd`) | 3 applied: `20261029120000_trainer_mapped_scope_curricula_messages_coordinators`, `20261029130000_trainer_module_set_policies`, `20261029140000_coordinators_roster_count_initplan` | Trainer jershini.y+lms1 (3 own modules, no institute, nothing admin-mapped), 6 issues. (1/2/4) **Trainers saw every module and assessment:** `trainer_can_access_module`'s group-item branch had a standalone `assignment.group_id = m.module_group_id` (true for any module whose group is assigned to anyone) → 77/108 built-in + 60/68 admin modules; `module_visible_to` let any trainer read every published built-in module; the assessments read policy gave trainers every published assessment. Now: branch removed; `module_visible_to` trainer clause = `trainer_can_access_module`; trainers read assessments they created or published ones whose `module_id`/`selected_modules` is in their module set. **Trainer module set = `private.trainer_module_ids(uid)`**, a set-based mirror of `trainer_can_access_module ∨ trainer_can_access_admin_module` (0 mismatches vs the per-row functions across all 22 trainer/institute users; change them together). For trainer-only users (`private.is_trainer_only()`) the read `USING` of 21 policies on topics/admin_module_topics/modules/admin_modules/topic_videos/module_questions/module_resources/chunks checks membership in that set once per statement (CASE + InitPlan); everyone else keeps the per-row functions; WITH CHECK unchanged. Without this, denied rows ran 3 per-row functions each → /topics 60 s timeout (504); now trainer queries 13–117 ms. Trainer-only users no longer get learner-style reads. Result for Jershini: 0 built-in, 3 own admin modules, 0 assessments; Simulations module list = published only (draft Micro Finance gone) → Forex Operations, Micro Finance Loan Operations; Module Content Builder (built-in `modules`/`topics` only) shows an empty state pointing to Curriculum Setup → Modules for own modules. Admin/candidate counts unchanged (admin 86 assessments, Renisha 4). (3) **Create curriculum RLS error:** insert…select() RETURNING checked by STABLE `can_access_trainer_curriculum` (cannot see the new row) → policy `Trainers read own curricula` by owner columns; full chain (subjects/topics/subtopics/videos/resources) rehearsed. (5) **Coordinators:** trainers saw every institute's coordinators → now only their own institute(s) + their own row (`role='trainer'`, badge "Trainer (you)", candidates = roster); admins unchanged; `list_institute_coordinators` gained a `role` column; roster count evaluated once (was 35 s). (6) **Message Candidates always failed:** `trainer_messages` insert lacked trainer_id and trainers cannot write `student_notifications`; the candidate bell was mounted with `studentId={null}` and read non-existent columns. Now RPC `send_trainer_message(subject, body, student_ids)` (roster-checked, 5000 cap) stores the message + one notification per candidate account (`student_id` = auth user id, title/body on the row; candidates without an account are counted, not delivered); bell reads by user id, `read_at`. Verified live headless: trainer screens + message → Renisha's bell "1 unread" (test message removed after). Not changed: `send-feedback-notification` still writes notifications by students.id. |
| 2026-10-29 | `39021d56` (ours, on `b9a6f488`) | 1 applied: `20261029150000_trainer_institute_scope` | Trainer jershini.y+lms1. (1) **Learning Path → Create: module list showed the bundled sample catalog (`src/data/modules`) + every admin module.** `LearningPathsManager` takes `audience`; TrainerJourney passes `"trainer"` → `useAdminModules({ audience: "trainer" })`, published only, no sample catalog → Forex Operations, Micro Finance Loan Operations. (2) **Other colleges visible to trainers:** institutes were readable by everyone (`institutes readable by all` was granted to PUBLIC, so it covered authenticated too). Now that policy is `to anon` (login/sign-up picker unchanged) and `Authenticated users can view institutes` = for trainer-only users `id = any(private.trainer_institute_ids())` (own trainer/profile institute + institutes of roster candidates, InitPlan), everyone else `true`. Jershini 0 (no institute), Vaishali Parmar 1 (AQM), admin/candidate/anon 10 unchanged. Applies to every trainer screen reading `institutes`. **Open (product decision):** trainers cannot save a Learning Path — `learning_paths` writes are admin/institute only (RLS) — and a configured path with no cohort assignment filters modules for every candidate on the platform, so enabling trainer paths needs a roster-scoped assignment first. |
| 2026-10-29 | `f76319a8`, `e6d203ca` (ours, on `666a7438`) | none | **Module Content Builder showed none of the trainer's own modules.** It only read built-in `modules`/`topics`; trainer-created modules live in `admin_modules` with topics in `admin_module_topics`. The builder now lists both catalogs (RLS-scoped; `admin_modules` mirrors with `source_module_id` skipped; drafts marked "(draft)") and, per selected module, reads/writes `topics` or `admin_module_topics` (save, delete, AI topic generation, YouTube bulk job `sourceTable`), and saves the learning sequence to `modules` or `admin_modules`. `admin_module_topics` has no `video_url`: the topic video is the first **link** in `suggested_videos` (entries may be search phrases; those are kept). The Quiz tab (hand-written `module_questions`, FK to `modules`) is hidden for created modules — they use the per-topic AI quiz. Admins also see created modules here now. Verified live as jershini.y+lms1: Forex Operations, Introduction to Banking, Micro Finance Loan Operations, Micro Finance (draft); Forex shows its 5 topics; trainer insert/update/delete of topics + sequence save rehearsed under RLS. |
| 2026-10-29 | `acfa9480` (ours, on `e6d203ca`) | none | **Question Bank → Bulk AI generator: "Edge Function returned a non-2xx" (Introduction to Banking) and +1/+2 new of 20 for the others.** `generate-question-bank`: (a) ~45 s per 5-question call (Gemini hidden reasoning, no cap) → edge wall-clock limit → non-2xx; now `reasoning_effort: "low"`, `max_tokens: 6000` (24–33 s). (b) `checkMcqQuality` requires a context word (≥4 letters) in each question, but the context and prompt were only the module title → most good questions rejected, and the reply said "duplicates". Now the prompt and the quality context include the module description + topic titles from `topics`/`admin_module_topics` (both catalogs); rejections are logged; zero passing questions returns an explicit `error`. (c) **Security:** it inserted into `quiz_question_bank` with the service role for any caller. Now 401 without a user, 403 unless the caller has a staff role (admin/super_admin/trainer/teacher/institute/taxonomy_editor), and for a module scope `can_manage_module_content(uid, moduleId)`. The UI shows the function's real error message. Verified live as jershini.y+lms1: 5/5 inserted for each of Introduction to Banking, Forex Operations, Micro Finance Loan Operations; unmapped module 403; anon 401. 20 questions = 4 calls ≈ 2 min per module. |
| 2026-10-29 | `b651cccd` (ours, on `acfa9480`) | 1 applied: `20261029160000_curriculum_content_storage_policies` | **Curriculum Builder → Upload content: "new row violates row-level security policy".** `CurriculumContentStudio` stores files at `assessment-uploads/curriculum-content/<curriculum_id>/…`, but the bucket only allowed trainer writes under `trainer-curricula/` or the user's own folder, and candidates (signed URLs are created as the candidate in `CurriculumLearn`/`MyTrainerCurricula`) could not read that prefix at all. New `storage.objects` policies for the `curriculum-content/` prefix follow the curriculum: insert/update/delete = `can_manage_trainer_curriculum(uid, folder[2])`, select = `can_access_trainer_curriculum(uid, folder[2])` (managers + assigned candidates of published curricula). Rehearsed: trainer uploads to own curriculum OK, another curriculum refused, unassigned candidate reads 0. Verified live: UI upload of a .docx into Jershini's "Micro Finance Curriculum" succeeds and is listed (test file removed). |
| 2026-10-29 | `39d5e04b` (ours, on `b651cccd`) | 1 applied: `20261029170000_curriculum_submission_access` | **Candidate "Submit work" on a trainer curriculum: "new row violates row-level security policy for table curriculum_submissions".** RLS keys submissions/history by `students.id`, but `MyTrainerCurricula` wrote the auth uid. It now resolves the signed-in user's own (oldest) `students` row and uses it for `curriculum_submissions`/`curriculum_submission_history` rows, and reads by both ids. The storage folder stays the auth uid (`curriculum-submissions/<curriculum>/<uid>/…`, which the bucket's write policy allows). **Attachments:** the bucket is private, but a `getPublicUrl` link was stored (would never open) → the storage path is stored and both candidate and trainer views open it via `openAssessmentUpload` (`src/lib/trainerCurriculum.ts`, 1 h signed URL; old URLs still parsed). **Trainer access:** submission/history read+update were limited to the trainer who *onboarded* the candidate; now also `can_manage_trainer_curriculum(uid, curriculum_id)`. New storage policy `curriculum_submission_files_trainer_read` lets the curriculum's managers read `curriculum-submissions/<curriculum>/…`. Verified live: Renisha submits a PDF in the browser (row by students.id); Renisha and trainer jershini.y+lms1 can sign+download it; another candidate gets not_found. Test data removed. |
| 2026-10-29 | `e88c780b` (ours, on `b6e4b782`) | none | **AI-generated questions not shown in Question Bank → Browse Bank.** `generate-question-bank` and the bank UI's design use `quiz_question_bank`, but upstream `2e0fdfbb` ("map legacy tables to current schema", 2026-08-12) repointed `QuestionBankViewer`'s bank read, single/bulk delete and CSV upload at `assessment_questions` (assessment-linked questions). Reverted those five calls to `quiz_question_bank`; `assessment_questions` remains only the fallback when the bank is empty (original behaviour). Effect: trainers see their mapped modules' bank questions (Jershini: 77 across 3 modules, was 0); admins' Browse Bank now lists the bank (1,543 on UAT) instead of the 1,410 assessment questions. **Open (security, not changed):** `quiz_question_bank` has `authenticated write USING (true)` — any signed-in user (incl. candidates) can insert/update/delete bank rows. |
| 2026-10-29 | `9b2039ee` (ours, on `e88c780b`) | none (data fix below) | Trainer round 5. (1) **Module Groups → AI Auto-Group: RLS error on `module_groups`.** It inserted rows directly (Admin-only under RLS); now each accepted suggestion goes through `save_module_group_mapping` (ownership + Trainer module-scope checks; Admin groups get the cohort assignment, Trainer groups none until edited). (2) **Live session "Copy invite link" copied the Google Calendar template URL.** Now "Copy meeting link" copies `meeting_url` (e.g. Google Meet) and is hidden until a link is set. (3) **Attendance dialog**: name/email search (count stays session-wide). (4) **Bulk AI simulations: 6 of 19 failed** with `simulation-source-checker-v2` (`weak_fact_evidence`/`ungrounded_fact`): one unverifiable reference fact rejected the whole ~30 s draft. New `keepVerifiedSimulationFacts` (`_shared/content-quality.ts`) drops facts without a valid verbatim citation and renumbers `source_map`; the draft fails only if fewer than 3 facts (or all, when fewer were generated) verify; the full strict `checkSimulationEvidence` still runs on what is stored (approval re-verifies). Previously failing Micro Finance topics now generate (1–2 facts dropped). (5) **Trainers created by admin showed up as candidates.** `bulk-create-users` created a `students` row for every non-admin (`createStudentRecord: role !== "admin"`), and `handle_new_user()` gives every new auth user the `candidate` role. Now `createStudentRecord` only for candidates, and new trainer/admin accounts have the trigger's `candidate` role removed (existing users being promoted are untouched). Data fix on UAT: removed the `students` rows + `candidate` role of 1233211233@bankready.app (Jershini Admin) and 2344322344@bankready.app (Jershini tsm 2); no references; backup `/tmp/backup_trainer_student_rows_20261029.json` in banking-sb-db. Not changed: older trainer accounts created the same way (e.g. jershini.y+lms1) still carry a student row/candidate role. |
| 2026-10-29 | `d41197a1` (ours, on `ac8c242d`) | 1 applied: `20261029180000_trainer_create_assessment_and_colleagues` | Trainer round 6 (Jershini Admin @ Thiagarajar). (1) Question Bank: trainer note "Candidates can see a module and its questions only after the module is mapped to them — assign it from Module Groups" (+ empty state). (2) Create Assessment → Module Group filter: Trainers only see groups containing modules mapped to them (was every Admin group, "(0)"). (3) Trainers get **Assign to candidates** (`TrainerCandidatePicker`: roster via students RLS, search + Select all; values = auth user ids → `assessment_candidate_overrides`) instead of Assign to Institutes; no selection = only candidates mapped to the selected modules; never-signed-in candidates can only get it via module mapping (no account to grant). Trainer assessments store `institute_ids`/`assigned_colleges` empty. (4) **"Failed to create assessment"**: no Trainer write policy on `assessments`/`assessment_questions`/`assessment_candidate_overrides`, and the client stored `created_by = 'trainer'`. Now `created_by` = Trainer auth uid (role kept in `metadata.creator_role`; list's creator filter reads it); policies: Trainer-only users insert assessments only when `selected_modules ⊆ private.trainer_module_ids()` (and module_id in it), update/delete own (`created_by = uid`), manage questions of own assessments, and assign own assessments to roster candidates (`granted_by = uid`, `user_id ∈ trainer_roster_student_refs()`). Note: `assessment_candidate_overrides` has no FK cascade from assessments — deleting an assessment leaves its overrides. (5) Coordinators: `list_institute_coordinators` adds other Trainers of the caller's institute(s) (candidates = onboarded/linked); badge "Trainer (you)" vs "Trainer". Verified live: API create + question + assign as Jershini Admin (201s; probe removed), unmapped module refused in rehearsal; UI shows mapped-only groups, candidate picker, both Thiagarajar trainers. |
| 2026-10-29 | `ae3c91c7` (ours, on `d41197a1`) | none | Trainer Curriculum Builder → Manual builder → **Add Curriculum** ("Curriculum Upload / AI Builder" dialog, `TrainerCurriculumBuilder.tsx`). (1) Module group / Module lists showed every group and only built-in modules. Now modules = built-in (RLS-scoped) + published `admin_modules` (non-mirror, RLS-scoped); a Trainer sees only groups containing one of those modules (via `module_group_items` or `module_group_id`); the module filter also follows `module_group_items`. Jershini Admin: groups Cash Management, Forex Operations; modules Bank Treasury and Cash Management, Forex Operations. (2) **Video upload impossible**: the file picker was restricted to the selected Upload type's extensions (default "PDF Curriculum") although the label says any format. Picker now accepts any file and the Upload type follows the chosen file (`uploadKindForFile`: video/pdf/doc/sheet/slides/other). Not a size issue (host nginx `/sb/` 500m, gateway 512m, storage 500 MB). Verified live in the browser: an .mp4 picked with default type → "Video Curriculum", uploaded, curriculum + video lesson saved (test data removed). |
| 2026-10-29 | `d8defaa8` (ours, on `ae3c91c7`) | 1 applied: `20261029190000_assessment_overrides_before_first_login` | **Create Assessment → Assign to candidates listed only candidates who had signed in once** (1 of 1000 at Thiagarajar). `TrainerCandidatePicker` now lists the whole roster; a candidate without an account is assigned under their `students.id` (`assessment_candidate_overrides.user_id` has no FK; the Trainer insert policy already accepts `private.trainer_roster_student_refs()`). New trigger `students_rekey_assessment_overrides` (AFTER UPDATE OF user_id on students → `private.rekey_assessment_overrides()`) moves those rows to the account id when `candidate-otp-login` links the account (dedupes if already assigned under the account), so `user_can_access_assessment` matches. Rehearsed: assign pre-login candidate → link account → override keyed by account id → access true. Verified live: picker shows Select all (1000), search works. |
| 2026-10-29 | `33c8a960` (ours, on `d8defaa8`) | none (data fix below) | (1) **Video question showed the model answer as "Prompt:" to candidates.** `useAssessments` saved `video_prompt = expected_answer` for every video question and `TakeAssessment` also fell back to `expected_answer`. Now `video_prompt` is only an explicit prompt, and the candidate view hides it if it equals `expected_answer`. Data fix on UAT: cleared `video_prompt` on 27 of 42 video questions where it equalled `expected_answer` (backup `/tmp/backup_video_prompt_answers_20261029.csv` in banking-sb-db). **Open (security):** candidates can still read `expected_answer`/`correct_answer` of mapped assessments via the API (assessment_questions read policy). (2) **Trainer Assessment Reports showed no attempts** (Prakash Bose's completed attempt on Jershini Admin's Cash Management Assessment). `useTrainerScope` built the roster from `trainer_students` only, and Assessment/Proctoring analytics + Project Review filter attempts by those names, so onboarded/institute candidates vanished. The roster is now the RLS-scoped `students` read (onboarded + linked + institute; paged by 1000, own row excluded). Verified live: report list + scores by candidate show Prakash Bose, 2%. Note: `assessment_attempts.score` is already a percentage (`total_score` = marks, `max_score` = max marks): 1/50 = 2%. |
| 2026-10-30 | `944bbcba` (team commits `5762102a`, `0837bab0`, `a47e3beb`, `944bbcba` on `33c8a960`) | none | UAT deploy of the curriculum-generation work: grounded module-topic generation reviewed up to 100 topics / 240k source characters (`ai-content`, `_shared/module-topic-quality.ts`), bounded model output with checker-provider failures reported, `extract-resource` changes, and Module Content Builder distinguishing module origins (see `docs/CURRICULUM-GENERATION-100-TOPICS.md`, `docs/QA-CURRICULUM-ROLE-LIFECYCLE-20261030.md`). Smoke-checked after deploy: trainer Module Content Builder lists the trainer's 4 modules, topics load, no page errors. |
| 2026-10-30 | `03259292` (team commits `f534a09d`, `dcfb1845`, `2d031820`, `cd9c46d4`, `03259292` on `944bbcba`) | 3 applied: `20261030120000_topic_video_staff_review`, `20261030130000_youtube_discovery_quality_policy`, `20261030150000_curriculum_identifier_type_compatibility` | UAT deploy: shared scoped staff review of topic videos + configurable YouTube discovery quality policy; candidate video recommendations explained + scoped search preferences; curriculum generation validated before saving with actionable errors; UUID-vs-text taxonomy/owner comparisons repaired; scoped curriculum regeneration with cross-role authoring checks. Migrations rehearsed together in BEGIN…ROLLBACK on UAT before deploy (clean). Smoke-checked after deploy: trainer Module Content Builder (4 modules, topics load, no page errors); candidate Renisha opens Forex Operations (loader then module, no Start Quiz button, AI Quiz present, no page errors). |
| 2026-10-30 | `1a3136ba` (ours, on `03259292`) | 1 applied: `20261030170000_module_group_name_unique_per_owner` | **Module Groups: "A module group with this name already exists for the selected taxonomy"** for Trainer Jershini tsm 2 (Thiagarajar), whose own list was empty: trigger `prevent_duplicate_module_group` compared the name (normalised) + domain/subject across **all owners**, and Jershini Admin (same institute) already owned "Cash Management". The rule is now per owner: same `owner_role`, and for non-Admin owners the same `owner_id` (Admin groups stay unique among Admin groups); the trigger also fires on owner changes; message "You already have a module group with this name…". Rehearsed: Trainer may reuse another owner's name, own duplicate refused (case/space-insensitive), Admin duplicate still refused. Verified live: tsm 2 can create "Cash Management" (rolled back). |
| 2026-10-30 | `fbedeca9` (ours, on `49e1fae8`) | none | Trainer portal → Curriculum Setup: **Job Role Mapping menu item removed** (product request). Curriculum Setup now lists Module Groups, Curriculum Builder, Modules, Module Content Builder, Coding Challenges. The `job-role-mapping` tab key still routes for old links; Admin's Job Role Mapping is unchanged. Also on main from the team: `49e1fae8` dropped the duplicate trainer Group Mapping / Group Assign items (same screen as Module Groups). Verified live: trainer sidebar has no Job Role Mapping, no page errors. |
| 2026-10-29 | `b6e4b782` (ours, on `39d5e04b`) | none | **UAT round (Kushal) — 5 fixes + agent auth.** (1) **Learning Modules (`/modules`):** candidates no longer self-enroll — `user_module_access` RLS refuses self-grants ("violates row-level security policy"), and candidate module visibility is already mapping-only (trainer/admin group/institute/direct maps). Every module listed counts as enrolled ("Enrolled in view", "My Modules"); Enroll/Unenroll buttons and the "Select multiple modules" hint removed. (2) **Reminders → live session "View session"** now opens `/journey/student/tech?tab=live_sessions` (was `/modules`); the session card has Join (meeting_url). A session with no meeting_url says "Meeting link not added yet" — the trainer must add the Meet link (2 of 3 UAT sessions had none). (3) **Assigned projects invisible to candidates:** trainer/admin write `project_assignments.student_id = students.id`, but the journey only knows the auth uid when `VITE_LEGACY_STUDENTS_TABLE_ENABLED` is off (UAT). `withLinkedStudentIds()` (`src/hooks/useProjectAssignments.ts`, test `projectAssignmentsLinkedStudentIds.test.ts`) expands uid → linked `students.id`; used by "Projects Assigned to You" and Project Analytics. **Rule: any candidate read of a students.id-keyed table must query by uid + linked students.id.** (4) **MCQ marks halved:** `assessment_questions.max_score` is `NOT NULL DEFAULT 1` and never written by authoring; `maxAwardableFor` preferred it over `marks` → every question graded out of 1 (MS Excel 22/50 instead of /125; 534 questions in 11 assessments). Now `marks` first, `max_score` only when marks ≤ 0. **24 existing attempts on those assessments still carry the old scores — not re-graded.** (5) **Aira / `agent-runtime` (security):** role + actorId came from the request body and tools ran with the service key → any signed-in candidate could call `role:"admin"` `search_students` (all names/colleges/mobiles). Now the caller is the JWT user; `admin` needs admin/super_admin, `trainer` needs trainer/teacher/admin (else 403); student tools use uid + linked students.id; `recommend_modules_for_student` reads `modules` **as the user** (RLS = mapped modules; old read of `admin_modules status='active'` always returned none). Tools return module/assessment titles, prompt forbids showing IDs, and the tool-trace panel is hidden for candidates. **Still open:** trainer tools (search_students etc.) are not roster-scoped. Verified live: admin login 5/5; candidate calling role admin → 403; Yami student chat → titles only, 2 attempts, mapped recommendations; `/modules` as Yami → 13 shown / 13 enrolled, no page errors; Aumberstone Projects → "Projects Assigned to You 2" incl. Smart Campus Navigation. |
| 2026-10-29 | `666a7438` (ours, on Raj `39021d56`) | 1 applied: `20261029160000_trainer_report_reads_email_guard_project_docs` | Trainer round 2 (Jershini / Renisha). (1) **Candidate Engagement all 0**: `PlatformUsageReport` scoped trainer candidates by `trainer_students` only (0 rows; roster = `students.onboarded_by`) → now link OR onboarded_by (trainers.id or uid); trainers could not read `student_usage_daily` / `ai_coach_audit_log` (`private.can_report_student` = trainer_students only) → new roster read policies in InitPlan form (`private.trainer_roster_student_refs`, 147 ms). `ai_coach_audit_log` is never written → card is "AI Coach sessions" = ai_coach usage days when the log is empty. **YouTube lesson videos never recorded watch time** (only AI videos) → `ModuleVideosPanel` adds seconds actually playing to `student_module_topic_progress.video_watched_seconds` (flush every 30 s / on close; history before 10-29 not recoverable). (2) **Module Analytics heatmap + Assessment Overview** rendered the bundled demo catalog (`src/data/videoContent` moduleNames: Introduction to AI, RAG…) for every trainer → trainer's mapped modules (`useAdminModules({audience:'trainer'})`) with enrolment/completion/score, "No data" instead of CRITICAL. **Question Bank** (`quiz_question_bank` has no trainer RLS: 1,458 rows/32 modules) and **Grading** (`AssessmentAnalytics`) take `scopeModuleIds` (mapped modules + source_module_id; trainer-authored questions kept). (3) **Trainer My Profile save** failed `Email … is already registered to another user` for legacy duplicates (6 emails on UAT, e.g. a never-signed-in candidate 6382101430 created with Jershini's email) → `enforce_registered_email_identity_v1` skips the check on UPDATE with unchanged email; new/changed emails still checked (rehearsed). Duplicate account not changed. (4) **Project upload "new row violates row-level security policy"**: path `<student name>/…` vs owner policy `<auth uid>/…` → `useProjectDocuments` uploads under the uid, `student_id` = uid, files open via `createSignedUrl` (private bucket; `getPublicUrl` links were dead) in ProjectsView/StepFileUpload/TrainerProjectReview; storage read for trainers via `private.trainer_can_view_student_data`. Verified live: trainerround.cjs (676 in view, 1h 44m, 2 coach sessions; heatmap = Micro Finance Loan Ops + Forex; QBank 0 / only her modules; Grading no Test Engineer; Profile updated), projupload.cjs (upload → signed URL 200 → delete, storage+row cleaned), admin5 5/5. |
| 2026-10-30 | `49e1fae8` (ours, on `1a3136ba`) | none | **Trainer sidebar: removed duplicate "Group Mapping" and "Group Assign"** under Assessments & Mapping (`TrainerJourney.tsx` nav). Both rendered `ModuleGroupsManager`, the same screen as Curriculum Setup → Module Groups. Tab keys `group-mapping` / `group-assign` stay routable (render Module Groups) so saved `?tab=` links work; menu entitlement keys `group_mapping` / `group_assign` unchanged. Admin console's own Group Mapping / Group Assign untouched. Check: `~/banking-checks/trainermenu.cjs` (PASS), admin5. |
| 2026-10-31 | `63481e23` (ours, on `0690bb1a`) | 1 applied: `20261031120000_rls_policy_performance` | **RLS performance, same access rules.** Load test of the PROD copy (500 users) failed with PostgREST pool timeouts: a candidate's `select * from students` cost ~290 ms of DB CPU and `modules` ~235 ms because `students_select_trainer_roster` called `private.trainer_roster_student_refs()` twice and that function ran trainer/teacher/institute `has_role()` checks per student row even for candidates; `students_select_scoped` re-ran `has_role()` per row; candidate module reads called `private.user_can_access_module()` / `module_visible_to()` per module in two policies. Fix: role checks hoisted into `(select …)` initplans, roster refs short-circuit for non-staff and run once, new `private.my_accessible_module_ids()` (SECURITY DEFINER, owner `banking_owner`, EXECUTE authenticated/service_role only) computes candidate module access once as an id set. Verified: every account × {students, modules} visible row sets identical before/after (276/276 on UAT and on the PROD copy, in rolled-back transactions). Candidate students 289 → ~3-5 ms, modules 234 → ~6-15 ms; trainer 274 → 47 ms; institute 472 → 21 ms. Load test on PROD VM after the fix: 300 users 0% errors (was 56% at 500), 500 users 1.07% errors, p95 6.4 s, DB still the bottleneck. **Not fixed yet:** `profiles_select_scoped` has the same per-row `has_role()` pattern (~10 ms). Rehearsal: `~/banking-prod-plan/rlsfix/` on the DEV box. Snapshot `20261031T085511Z`. |
| 2026-10-31 | `4d941f11` (ours `b6b0f5c5` + `4d941f11`, on team `63481e23`) | none | Trainer round (6 items) + favicon. (1/2) Candidate **email** shown in Create Assessment's candidate picker and as a column in the assessment Excel report. (3) Coordinators table: candidate-count column and "Trainer" badge removed. (4) **Curriculum generation "edge function returned error"** = legacy 45 s provider cutoff; `generate-trainer-curriculum` now calls the LiteLLM task **`pl/banking-curriculum`** (`_shared/curriculum-generation-gateway.ts`, 250 s deadline, uses the enabled `litellm` row for feature `generate-trainer-curriculum` → `global` → first row; errors are actionable 503/504, no substitute content). Gateway prep on UAT: task added to `~/litellm/policies/tasks.json` (backup `policy-backups/tasks-20261031T085621Z.json`), `banking-app` key granted `pl/banking-curriculum`. (5) UUID error already fixed earlier. (6) Curriculum assignment lists the full paginated roster (1,000 at Thiagarajar) by stable `students.id`, incl. never-signed-in candidates. **Favicon:** Lovable heart → PluginLive "P" (`public/favicon.ico` from pluginlive.com, 6 sizes; `index.html` `<link rel=icon href=/favicon.ico?v=pluginlive>`). `manifest.webmanifest` still says "freebuff.com" / missing `/logo.png` (not changed). Verified live: favicon bytes = pluginlive.com's; real generation as trainer Jershini tsm 2 → 200 in 23 s via `pl/banking-curriculum` (test draft deleted); admin login 5/5; trainer journey 0 page errors. `journeytabs.cjs` is stale (types retired OTP 1234). |
| 2026-10-31 | `6476bbb7` (ours `73d21e87`, `87635802`, `6476bbb7` on `4bf921ba`) | none | **Admin → Modules → Generate Topics with AI failed on UAT + PROD** ("AI provider returned an empty or unrecognized content response"). Cause: one forced tool call asked gemini-2.5-flash for up to 8 full 700–900-word lessons; ~half the calls returned `choices: []` after ~80 s, the repair retry dropped the `### Case Study N:` headings, one bad lesson rejected the batch, and the validation error was reported as "empty". **Now** (`supabase/functions/ai-content/topic-generation.ts`): outline call (title, outcome, source_quote, minutes) repaired once by the source checker → one lesson call per topic in parallel, each retried alone → semantic review that now sends each topic WITH its `index` (the checker numbered from 1, so topic 0 was always rejected as "semantic evidence not confirmed" — old code too) and rewrites only rejected lessons. Errors name the topic and missing part. **Source-quote check** (`_shared/module-topic-quality.ts`) is word-based: whole quote, or a 12+ consecutive-word run, or every `...`-joined passage (3+ words, 12+ total) must be verbatim (character matching rejected real quotes over markdown escapes/table pipes/list numbers). **Model:** LLM Settings `ai-content` litellm row `default_model` = **`pl/banking-topic-content`** (UAT gateway task: gemini-3-flash-preview reasoning low → gemini-3.8-flash medium, 60 s, 0 retries; banking-app key granted); was `gemini-2.5-flash` (old value saved in `~/banking-sb/snapshots/ai-content-row-before-20261031.txt`). Bench (US Banking module, split flow): 3-flash-preview low 18/18 lessons 12 s; 3.8-flash low 15/18 27 s; 2.5-flash empty outlines 5/7. Verified live as admin (function returns topics, Admin.tsx saves — nothing saved): US Banking & Mortgage + AUTOMOBILE INSURANCE, 6/6 concurrent runs 200 with all topics approved, 15–18 s (was 60–160 s, failing). Right after a deploy, 6 simultaneous cold requests can hit edge-runtime `InvalidWorkerCreation: worker did not respond in time` (500) — warm-up artifact, not the flow. Admin login 5/5. **PROD VM not changed** (still old code + gemini-2.5-flash row, still via the UAT gateway). Checks: `~/banking-checks/topicgen_bench.mjs`, `topicgen_live.ts`, `fncall_full.cjs`. |
| 2026-10-31 | `8f62e11d` (ours, on `6476bbb7`) | none | **Admin → Modules → Bulk Add Videos with AI → "Could not start bulk video generation / Bulk video job failed" (500).** `video-bulk-jobs` create selected `video_url` from both topic tables; only legacy `topics` has it — `admin_module_topics` keeps all videos in `suggested_videos` (UAT schema; the write path already knew this). Broken for admin modules since `a08af32f` (2026-10-22). Now selects columns per table. `src/test/bulkVideoLocaleHandler.test.ts` fake DB rejects unknown columns like PostgREST + admin-topic case (fails on old code). Verified live: create for an admin topic that already has videos → 422 "No eligible topics without videos" (expected; no job queued, no paid calls), no 42703 in logs. |
| 2026-11-02 | `a55c40ff` (ours, on team `e487695f`) | none | **Forgot Password "not getting email" (reported on PROD lms.pluginlive.com, 2026-11-01).** Not a delivery fault: PROD + UAT `request-password-reset` send through `pluginlive_relay` fine (verified: real admin `banking.admin@pluginlive.com` → relay 200 on both). The tester was signed in as PROD admin `1234567890@bankready.app` — a mobile-number login with **no mailbox**; the function (by design, no account enumeration) sends nothing for accounts whose email is `…@bankready.app` or that aren't admins, yet the UI said "Reset email sent". **11 of 14 PROD admin accounts** (and 22 of 24 trainers) are mobile-number / short-ID logins. Now: dialog + toast say the link only goes to an email saved on the account and that mobile-number / short-ID admin accounts are reset by a super admin in User Management; the function logs `[request-password-reset] outcome {role, outcome}` (`sent`, `account_has_no_email`, `no_matching_account`, `not_an_admin_account`, `reset_emails_disabled`, `email_provider_failed`; never the identifier). Reply unchanged. Verified UAT: mobile ID → `account_has_no_email`, unknown email → `no_matching_account`, dialog/toast text in browser, 0 page errors. **PROD VM not yet updated.** Real fix for those accounts = give them real email addresses (data). |
| 2026-11-05 **PROD** | `63925838` on `release/prod-v1.1` (cherry-pick of `544859a2`; video checker still out) | none | **Product rename and role login links on PROD.** See the UAT row below. Functions synced, front end swapped, no secrets or migrations. |
| 2026-11-05 | `544859a2` (ours, on `5f6940b6`; `designer` not included) | none | **Product renamed to AI-Powered Upskilling & Workforce Readiness Solution on UAT.** The name lives in `DEFAULT_APP_NAME` (`_shared/onboarding-email.ts`), `APP_NAME` still overrides it, and it has an ampersand, so escape it in HTML emails. `_shared/login-links.ts` (`loginUrlFor`, from `SITE_URL`) gives each role its sign-in page: candidate, trainer or admin. Welcome, OTP, password reset, module and assessment notices, certificate ready and the gateway test all carry it. `APP_LOGIN_URL` is no longer read. The shared-certificate email has no login link because its readers have no account. The `job_readiness` report score, AI prompts and the `bankready.app` placeholder domain are unchanged. |
| 2026-11-05 UAT `5f6940b6`, **PROD** `cbe788a0` | same fix on `main` and `release/prod-v1.1` | none | Front end only. A dropped connection during a simulation call now reads "The connection dropped. Your work is saved. Please try again." instead of the transport error; repeating Finish returns the saved debrief. Certification report uses the singular for one learner or certificate. One intermittent client-side drop (HTTP 499) on Finish was seen on UAT; the server saved the attempt; the cause was not found. |
| 2026-11-05 **PROD** | `fde114a3` on `release/prod-v1.1` (**15 cherry-picks** from `main` onto `8f1e58ba`; video checker `384d4eff`, `7994d662`, `02abb762` still out) | 3 applied in one transaction: `20261104140000_module_certificates`, `20261104170000_module_certificates_admin_tab`, `20261105090000_module_certificate_settings` | **Module certificates, Excel simulation fixes and curriculum file wiring on PROD.** New container `banking-sb-cert-renderer` (`cert-renderer:2`, built on the VM, internal only). New secrets in `functions-secrets.env` and `cert-renderer.env`; never change `CERT_LINK_SECRET`, it breaks emailed links. `sql/05_sensitive_columns.sql` now matches UAT. Migrations ran before functions because `ai-coach` calls an RPC they add. No module is enabled yet, so learners see no certificate until an admin enables one. Backup `/data/backups/prod-20261105T092809Z`. Link previews still need the host nginx rule. |
| 2026-11-05 | `5d6549cc` (ours, on `b08a2530`; `designer` not included) | none | **Admin-uploaded module files reach learners on UAT; PROD not yet.** Admin → Modules saves to `topic_attachments` and the private `attachments` bucket, but the learner panel read only `module_resources`, and stored `file_url` values are public URLs (400 on a private bucket) or bare paths. `src/lib/attachmentFiles.ts` signs links for any stored form. `src/components/module/ModuleMaterials.tsx` merges both sources on both module layouts and adds Module materials to the Curriculum tab for assigned modules only. Videos play in the page. Any signed-in user can still read every file in the bucket: storage policy checks the bucket, not the assignment. |
| 2026-11-05 | `b08a2530` (ours, on `2849de36`; `designer` not included) | none | **Excel simulation fixes on UAT; PROD not yet.** Five engine faults and tasks that could never open, found by testing balance sheet, planning, ROI, VLOOKUP, P/E and financial model scenarios on both routes. See *Workbook simulation tasks*. Pack `[QA] Excel Finance Scenarios` stays on the UAT test module. Checks: `~/banking-checks/excelqa*.cjs`. |
| 2026-11-05 | `2849de36` (ours, on `7ee65b24`; `designer` not included) | none | **Certification panel in Edit Module on UAT; PROD not yet.** Existing modules can be enabled from the edit dialog. It loads saved settings, so editing never resets them. Add Module keeps its simple checkbox. The Module dialog now scrolls. |
| 2026-11-05 | `7ee65b24` (ours `fd93e168` + `7ee65b24`, on `1afe9dde`; `designer` not included) | none | **Certificate lifecycle fixes on UAT; PROD not yet.** Revocation now survives the learner's next visit, with Reinstate. Mark complete counts down, follows the certificate's pending list and reports honestly. Card links open the exact topic. Trainer report in Module Content Builder, admin page split into tabs, PDF leaves out unmapped components, default minimum score 60 for new modules. See *Module certificates*. |
| 2026-11-05 | `1afe9dde` (ours, on `339d65de`; `designer` not included) | 1 applied: `20261105090000_module_certificate_settings` | **Certification settings per module on UAT; PROD not yet.** See *Module certificates*. Renderer rebuilt as `cert-renderer:2`. Checked with `~/banking-checks/uatcert.cjs` (14), `uatsettings.cjs` (18) and browser checks of admin, trainer and candidate pages. |
| 2026-11-04 | `339d65de` (ours, on `712b9e1f`; `designer` not included) | 2 applied: `20261104140000_module_certificates`, `20261104170000_module_certificates_admin_tab` | **Module completion certificates on UAT; PROD not yet.** See *Module certificates*. New `cert-renderer` service. Checked with `~/banking-checks/uatcert.cjs` (14 real checks) and `uatbrowser.cjs`. |
| 2026-11-04 **PROD** | `8f1e58ba` (**12 cherry-picks** from `main` onto `a83f67c7`; video checker `384d4eff`, `7994d662`, `02abb762` still out) | 4 applied in one transaction: `20261104120000_learning_hours_trainer_scope`, `20261104130000_trainer_live_session_invitees`, `20261104140000_block_attendance_on_cancelled_sessions`, `20261104150000_solved_challenges_key_on_student` | Trainer roster scoping, cancelled-session attendance, coding results keyed on `student_id`, practice interview fixes, curriculum counts, dropdown jitter, edge restart retries. Order was build, functions, migrations, swap: the live function upserted on the name index the last migration drops, and the new bundle needs the new RPCs. Rehearsed in BEGIN/ROLLBACK: `staff_can_manage_student` unchanged on 11,040 comparisons across no identity, admin and trainer. When comparing a function that depends on the session, snapshot before and after under the same identity. |
| 2026-11-04 **PROD** | `a83f67c7` (**cherry-pick** of `712b9e1f` onto `117619ff`) | none | **Robo Play feedback in Hindi for English candidates.** See the UAT row below. Checked with real silent and spoken submissions on Wealth Management Trainee Academy (`~/banking-checks/simsubmit.cjs`, admin preview; test attempts removed). |
| 2026-11-04 | `712b9e1f` (ours, on `cb18ed69`) | none | **Robo Play feedback in Hindi for English candidates.** `judgeSystemPrompt` passed the raw code, and the model read `en-IN` as Hindi (15 runs: 14 Hindi; with `English`, 0 of 20). Summary, improvements and next step came out Hindi beside the pack's English model answer and criteria. The prompt now uses `languageName()`, as the persona does. A run with no candidate lines in `sim_events` skips the model and gets `NO_RESPONSE_FEEDBACK`; it stays unscored with no total. Existing records were not rewritten. |
| 2026-11-04 **PROD** | `117619ff` (**cherry-pick** of `cb18ed69` onto `c9b471f3`) | none | **Simulations would not start: 404 "Simulation version not found".** See the UAT row below. Checked with a real `start` on both packs of Wealth Management Trainee Academy (`~/banking-checks/simstart.cjs`, admin preview; test attempts removed). |
| 2026-11-04 | `cb18ed69` (ours, on `2ea1b875`) | none | **Simulations would not start: 404 "Simulation version not found".** `20261104100000_sim_pack_draft_version` added a second foreign key between `sim_packs` and `sim_pack_versions`, so the unnamed `sim_packs(difficulty)` embed in `startAttempt` was refused with `PGRST201`. The error was ignored and read as a missing row. The embed now names `sim_pack_versions_pack_id_fkey`, and a failed query surfaces as itself. Checked with a real `start` as a candidate and as admin. |
| 2026-11-04 | `2ea1b875` (ours, on `c12e132c`) | none | **502s on trainer Modules: raw nginx HTML toast during a YouTube job, and `generate-topics` 502.** Not logic bugs: both landed within seconds of `deploy.sh` restarting `banking-sb-functions` (snapshot 08:55:06 → 502 08:55:20; runtime start 09:19:10 → 502 09:19:10; 8 deploys that day); the same calls returned 200 a minute later. `docker restart` kills in-flight requests, so every deploy can fail whoever is mid-AI-call. **Now:** `src/lib/edgeRestartRetry.ts` wraps the Supabase client fetch and resends `generate-topics`, `ai-content`, `video-bulk-jobs` for ~30 s (2/5/10/15 s) on non-JSON 502/503/504, a dropped connection, or 500 "function worker failed"; function JSON errors pass through; `video-bulk-jobs` `create` is never resent. To add a function to the list it must be safe to re-send. Error helpers return `SERVER_RESTARTING_MESSAGE` instead of gateway HTML. `useVideoBulkJob.drive` waits (15 s × up to 14) when `process` has nothing to claim but a topic is `running` under its 3-minute lease (killed step); previously it stopped at "running" (job `592f9ede`). Admin.tsx / AdminModuleContentBuilder / AdminModuleSettings keep their own loops: they get the fetch retry but not the lease wait. Verified in browser on deployed bundle as trainer: forced nginx 502 on first POST → retried after 2.1 s → "Generated and checked 5 topics!" (`~/banking-checks/restart502.cjs`). Tests: edgeRestartRetry, useVideoBulkJobLease + 9 related files; full suite NOT completed (DEV load 37, UAT 400 s timeout). Pre-existing on main: optionalDatabaseFetch "short-circuits unavailable project reads", AIModuleCreator TS2322. PROD not updated. |
| 2026-11-06 | `bfb8d5d6` (ours, on `00bb4280`) | none | **"Not able to apply the formula: dragging cells for SUM" (Prakash Bose workbook, `B20` `#VALUE!`, saved as `=sum(`).** Not a current bug: the tester's tab was running a bundle from 5 Nov (`index-CNt38PyZ.js`; console also showed a stylesheet from an old build refused as text/html and 401s from an expired session). Before `81e46f06` a mouse-down on any cell committed the half-typed formula. Current build verified with a real mouse: `=sum(` + drag + Enter → `=SUM(B8:B9)` = 9,00,000 (`~/banking-checks/sumdrag.cjs`; keep the pause after the click: typing within milliseconds of a click races `focusCell`'s `setTimeout(0)`, loses the leading `=` and looks like a product bug, which no person can trigger). **New:** `src/lib/appUpdateNotice.ts`, started in `main.tsx`: on window focus (at most once a minute) and every 5 min, compares the loaded `/assets/index-*.js` with what `/index.html` serves; shows a persistent toast with a Refresh button; never reloads itself; quiet on `/assessment/` and `/simulation/voice/`; an error page during a deploy is ignored. Verified in browser: no notice on same version, notice + Refresh on a changed bundle. **When a report doesn't reproduce, check the bundle hash in its console against `dist/index.html` and `~/banking-sb/snapshots/*/dist/index.html` first.** Minor, not changed: Enter on an unfinished `=sum(` stores `=SUM()` → `#N/A` (Excel refuses it). PROD has the grid fix (`c676764d`) but not the notice. |
| 2026-10-31 | `ce198515` (ours, on `4d941f11`) | 1 applied: `20261031150000_profiles_rls_policy_performance` | Follow-up RLS perf: `profiles_select_scoped` re-ran `has_role()`/`current_user_institute_ids()` per row (~10 ms per candidate request) → same rule with `(select …)` initplans, <1 ms. Update/delete policies unchanged. Verified 414/414 (138 users × students/modules/profiles) identical row sets on UAT (rolled-back dry run). **Release branch `release/prod-v1.0` cut at this commit** (first PROD release: includes `63481e23`, `b6b0f5c5`, favicon `4d941f11`, `ce198515`). PROD VM moved to it the same day; 500-user load test there: **0% errors**, 245 req/s, median 23 ms, p95 4.3 s (DB CPU-bound at peak on 2 OCPU). Snapshot `20261031T091031Z`. |
| 2026-10-31 | `4bf921ba` (team `79d400a1`/`addca83a`/`f366ef0a` + ours `4bf921ba`, on `ce198515`) | 1 applied: `20261031100000_bulk_video_locale_preferences` (adds `video_bulk_jobs.discovery_preferences jsonb` default `{"group":"platform"}`, updates `youtube_discovery_settings`; rolled-back dry run clean first) | Team: trainer bulk video discovery lets you choose and persist language/region (`ai-video-suggest`, `video-bulk-jobs`, `_shared`), checker approval required on bulk recovery. Ours: simulation debrief "Revise …" and skill-profile module links pointed at `/journey/candidate/tech` (no such route → 404), now `/journey/student/tech`. Admin browser check 0 page errors / 0 `/sb` errors. **Same day to PROD:** `release/prod-v1.1` updated in place by merge commit `8fcc4388` (tree identical to `main` `4bf921ba`), deployed to the lms VM. Snapshot `20261031T145723Z`. |
| 2026-11-01 | `00116128` (team `bee36510`…`0a76cb4e` + ours `00116128`, on `8f62e11d`) | 1 applied **via fixup**: `20261031200000_grounded_learning_reuse_bank` | **Team — grounded learning reuse bank:** new private `learning_reuse_bank` / `learning_reuse_exposures` (service-role only, RESTRICTIVE policies on `quiz_question_bank` guarding `reuse_bank_id` rows) plus `learning_reuse_candidates_v1` / `publish_learning_reuse_v1` / `claim_learning_reuse_v1`; Candidate quizzes and "More AI Generated Content" serve unseen validated material from the bank before calling a model. **Fixup:** upstream declares `quiz_question_bank.source_topic_id` as `text` but `ADD COLUMN IF NOT EXISTS` skips it on UAT, where the column already exists as `uuid` (0 of 1598 rows filled) → `publish_learning_reuse_v1` raised *column source_topic_id is of type uuid but expression is of type text* on **every** quiz publish. The fixup widens it to `text` (`~/banking-sb/fixups/20261031200000_grounded_learning_reuse_bank.sql`). Caught by rehearsing the write path, not just reads — the read-only rehearsal passed. **Ours — topic generation no longer loses the batch:** a lesson is assembled from required tool fields (`body`, one field per case study, `tips`, `key_takeaways`) and the `### Case Study N:` headings are rendered in code, so the model can no longer omit or re-title them (a heading it repeats in `body` is stripped); a lesson that still fails is returned in `failed_topics` with its reason while the lessons that succeeded are saved (`Promise.allSettled`, not `Promise.all`); the retry is told why the previous answer was rejected; content is normalized **before** it is validated (the example trimmer could fail a lesson that had already passed, with no retry left); the case-study matcher accepts a descriptive suffix, a bold line and a top-level heading; lesson calls get 12000 output tokens and an unusable reply logs `finish_reason` + usage. The maker/checker guarantee is now **per topic**: a topic is returned for saving only when the source checker and the semantic checker both approve it; a batch-level finding, an unavailable checker (still fail-closed) or zero survivors still rejects everything. Measured on PROD's provider before the change: 5 of 9 lesson calls came back short, empty or without the case studies, so a six-topic batch completed about 1 time in 6 (PROD: 9 attempts, 9 × 422, 0 topics saved). Verified live on UAT after deploy as admin: US Banking & Mortgage Operations 2/2 runs 200 in 17–24 s, 6 and 8 topics, **all approved, 0 failed, 3 case studies each**. Migration write path rehearsed in `BEGIN…ROLLBACK` (publish quiz for a uuid and a numeric `module_ref`, publish content, candidates, claim, duplicate claim correctly refused, 1598 legacy rows still visible to every signed-in user, anon denied). Full vitest 16 failed / 2139 passed = the same 16 pre-existing failures as `main`, +11 new tests. Checks: admin5 5/5 `/admin/dashboard`, swotadmin renders, all 6 candidate journey tabs clean (`journeytabs.cjs` still types the removed `1234` OTP — used a minted session instead). **PROD VM not changed** (still `release/prod-v1.1` `3bff415a` + the `gemini-2.5-flash` `ai-content` row). |
| 2026-11-01 | `065c7bc4` (ours `c6068aa9` + `065c7bc4`, on `00116128`) | 1 applied: `20261101050000_video_bulk_job_terminal_states` | **Admin → Modules → Bulk Add Videos: the job could never finish.** UAT job `73f14090` (10-31) processed every topic — 8 linked, 7 failed, 0 pending — and still sat at `paused` the next day; the UI refused a new batch and told the admin to *"Retry all failed"*, the one action that could not work (`finish_video_bulk_job_item` kept the job open while any failed item had `attempts < 4`, the retry action reset attempts to 0, and the 24 h `youtube_search_cache` replayed byte-identical candidates). Underneath: each topic collected 9-12 candidates from 4 searches x 3 results, then **two word-overlap gates** (relevance >= 35 in `youtube-video-validator.ts` AND evidence >= 30 in `topic-quality.ts`, both computed from a YouTube title+description) ran **before** the LLM checker - across the 7 failed topics that discarded **31 playable candidates**, leaving the checker 0-1. Word overlap ranks a keyword-stuffed interview video above a well-titled lesson, so for *Mortgage documents and operations workflow* the only survivor was an interview-prep video the checker correctly rejected while *What is Mortgage Servicing?* (score 30) never reached it. **Now:** relevance **ranks** instead of gating whenever a checker will see the shortlist - playable, in-language near-misses ride along as `rankedOnly` and are published only on checker approval (`applyCheckerVerdicts` treats them like a maker rescue, so with no checker the strict rule still applies); *no suitable video* is a terminal **`no_match`** item, not a failure to retry; a job completes once nothing is queued/running and the in-run attempt budget drops 4 -> 2 (`video_bulk_job_max_attempts()`); the migration settles jobs already stuck; the UI blocks a new batch only on queued/running work and shows unmatched topics; a retry searches again with `cacheTtlHours: 0` and fresh queries seeded with the previous rejection; the maker rescue no longer pre-filters its pool to evidence-approved candidates (which made it unreachable in exactly its own use case); the relaxed pass runs when nothing in the pool mentions the topic, not only when the pool is empty (`snippetRelevanceScore`); 8 results per search and `videoDuration=medium` on the primary pass so Shorts stop consuming the page (relaxed pass stays unfiltered); the relevance floor comes from `relevance_rules.metadata_min_score` instead of a hard-coded 35; lesson cap 30 -> 45 min. `065c7bc4` then put the module language first in the shortlist - ordering by tier alone let 4 of 6 slots go to Hindi results the listen step dropped, so the checker saw two English videos instead of six. **Verified live after deploy:** job `73f14090` is now `completed` (8/7/0, finished); near-misses offered to the checker 25-27 per topic (was 0); *Mortgage fundamentals and loan types* now **links** a video (3 alternatives) where it failed before; *Fixed-rate and ARM LTV calculation* correctly returns `no_match` instead of blocking the job. Migration rehearsed in `BEGIN...ROLLBACK` (stuck job settles, succeeded + no_match + failed -> completed, a completed job hands out no more work, invalid status still refused). Full vitest: 16 failed / 2156 passed = the same pre-existing set, no new failures, +14 tests; lint delta 0. **Quota note:** `youtube_search_quota_daily` was at 84/100 when this shipped, so only 2 of the 7 failed topics were re-run live; the rest are untested against the new funnel. `daily_search_cap` (100) / ~4 searches per topic ~ 25 topics/day against **503 topics with no video** - raising it is a pending cost decision. **PROD VM not changed.** |
| 2026-11-01 | `a7d14469` (ours, on `065c7bc4`) | 1 applied: `20261101060000_video_bulk_job_resilience` | **A YouTube burst limit stopped a whole bulk video job for the day.** PROD 05:23Z: one topic linked, 14 parked with *"YouTube daily search limit reached - try again after midnight Pacific"* while the daily counter stood at **7 of 100** and both API keys answered 200; the identical request succeeded 40 minutes later. `isYoutubeQuotaFailure` counted HTTP 429 and `rateLimitExceeded` - YouTube's **per-second** limits - as the daily quota, and a bulk job fires searches back to back. Nothing restarted the job either: the only driver is the Admin page's own loop, which stops on a paused job and dies with the tab (4 jobs, 60 queued items, oldest 2026-10-22). **Now:** the classifier is split - `isYoutubeDailyQuota` (quotaExceeded / dailyLimitExceeded / RESOURCE_EXHAUSTED / our own daily wording) is the only failure that may stop the day; `isYoutubeTransientFailure` (429, 5xx, rateLimitExceeded, userRateLimitExceeded, backendError) is retried on the same reserved unit, 3 attempts with exponential backoff **and jitter** (`searchWithTransientRetry`). A transient fault **requeues that one topic** (`requeue_video_bulk_job_item`, attempt refunded) and the job keeps running; only the daily quota pauses it, recording `pause_kind`. `ai-video-suggest` returns `rate_limited` instead of "no videos found". Jobs with no driver for 24 h become **`abandoned`** (`abandon_stale_video_bulk_jobs`) so they stop blocking the next batch - linked videos live on the topic rows, so only unrun items are cancelled. A server-side **`action: "drain"`** can process queued topics unattended but **ships OFF** (`auto_drain_enabled` default false, Admin-only, bounded by `auto_drain_max_items` default 5 / max 25 and the daily search cap; waits for the Pacific reset when `pause_kind='daily_quota'`). There is **no pg_cron or pg_net** on these boxes, so enabling it needs an external trigger (a systemd timer calling the endpoint). UI: the blocking toast names the real reason and carries **Cancel & start new**; the panel separates a burst limit from the daily reset and explains an abandoned job. Rehearsed in `BEGIN...ROLLBACK` on **both live databases** first. UAT after deploy: 3 stale jobs abandoned (46 items cancelled), 1 job still paused (fresh), drain off, admin 5/5, all 6 candidate journey tabs clean. Full vitest 16 failed / 2168 passed = the same pre-existing set, +10 tests; lint delta 0. |
| 2026-11-01 **PROD** | `d01fe0ec` (merge of UAT `065c7bc4` into `release/prod-v1.1`, in place) | 2 applied on `banking_prod`: `20261031200000_grounded_learning_reuse_bank` (**fixup** — PROD has the same `quiz_question_bank.source_topic_id uuid` drift as UAT, 0 of 1637 rows filled, widened to text) and `20261101050000_video_bulk_job_terminal_states` (upstream) | PROD VM deploy of the 7 commits UAT already ran: the team's grounded learning reuse bank, our ai-content partial-save fix and the bulk-video terminal-state fix. Procedure (no deploy.sh on the VM — `/opt/banking-sb/deploy.sh` is a UAT copy and must not be run there): back up to `/data/backups/prod-<TS>` (pg_dump + functions + dist + .env), `git archive` the release from DEV and rsync it into `/opt/banking/app` excluding `node_modules`/`dist`/`.env` (PROD `.env` kept, new `VITE_*_ENABLED` flags adopted), apply the migrations, `sync-functions.sh` + restart functions and rest, `vite build` into a temp dir and swap `dist` only on success, update `.release-branch`/`.release-commit`. Backup `prod-20261101T051254Z`; bundle `index-CYZ1l8Zu.js`; bundle audit clean (no UAT/dev hosts). **`llm_provider_configs` `ai-content` row changed on PROD: `gemini-2.5-flash` → `pl/banking-topic-content`** (the same gateway task UAT moved to on 10-31; old row saved at `/opt/banking-sb/snapshots-ai-content-row-prod-20261101.json`, rollback = one UPDATE). Before the row change the deployed code already turned the old hard 422 into a partial save (200, 1 of 5 topics saved, 3 × `source_quote_not_found` from the weaker model); after it, **200 in 16 s, 5/5 topics approved, 3 case studies each**, including *Cards, payments and security* which had failed 7 times. Rehearsed both migrations against the live `banking_prod` in `BEGIN…ROLLBACK` first (write path through `publish_learning_reuse_v1`, all 1637 legacy question-bank rows still visible to signed-in users, job state machine reaches `completed`). Post-deploy checks: admin `/admin?tab=modules` and `/admin/dashboard`, candidate `/journey/student/tech` and `/candidate/home` — 0 page errors, 0 API ≥400. The three existing paused bulk video jobs were left alone correctly: they hold 20/23/3 genuinely queued items and no failures. |
| 2026-11-01 | `87fe9412` (ours, on `a7d14469`) | none | **Group Mapping to an admin saved and never appeared.** `AdminGroupAssign` stamps `granted_by` with the acting admin, and both readers dropped every `user_module_access` row where the grantee was also the grantor (`assignedModules.ts`, `useModuleGroups.ts`: `.filter(r => !r.granted_by || r.granted_by !== userId)`). So an admin mapping a group to an admin account - including their own, which is how staff hold the content they curate - wrote a row that was stored, reported saved, then ignored at read time. PROD: one admin held **29 group grants, 23 self-granted, and saw 6 groups**; another with 24 grants and none self-granted saw 23. Environment-wide **77 of 857 rows (9%)** were hidden - 42 group grants + 35 direct module grants across 11 users; the direct path shares the same line, so the Modules page, assessments and simulations gated by `useAssignedModuleIds` were affected too. The filter was guarding against self-enrolment, which **the database already prevents and more strictly**: `user_module_access` has no INSERT policy a candidate can satisfy, and the staff policy already carries `user_id <> auth.uid()`. **Now** the rule is staff-aware, not removed: `usableAccessRows()` + `isContentStaff()` in `lib/moduleAssignments.ts` are the one definition used by both readers, and `lib/contentStaff.ts` resolves the viewer's roles once per session and **fails closed** (an unreadable role list means not-staff, so a lookup error can never widen what a learner sees). The mapping screen now warns that a draft group reaches nobody until it is published (and marks it `(draft)`), **reads the rows back after saving** instead of trusting the insert, and labels staff in a list admins read as candidates. **Deliberately NOT done:** adding `user_id <> auth.uid()` to the admin INSERT policies - it would make an admin mapping content to themselves impossible, which is a product rule, not a bug fix. Verified live on UAT: affected admin **5 -> 27** (27 = live groups among all 64 grants, exact), a candidate holding **14 self-granted groups still sees 0**, admin 5/5, all 6 journey tabs clean. Full vitest 16 failed / 2178 passed = the same pre-existing set, +9 tests; lint delta -1. |
| 2026-11-01 **PROD** | `8dfc6ca6` (merge of UAT `a7d14469` into `release/prod-v1.1`, in place) | 1 applied on `banking_prod`: `20261101060000_video_bulk_job_resilience` (upstream, no fixup needed) | Second PROD deploy of the day, via the normal main -> UAT -> release-branch path. Backup `/data/backups/prod-20261101T060506Z`; bundle `index-BTAZQNM8.js`; bundle audit clean. **Effect on the stranded jobs:** `506e2f68`, `39b756f9`, `97377eca` (2026-10-22/23) are now **`abandoned`** with their 46 unrun items cancelled, while today's `6426d0d4` correctly stayed `paused` - it is younger than 24 h. `auto_drain_enabled` is **false** on PROD, so nothing spends YouTube quota unattended. **Verified the fix on the real stuck job:** one `action: "process"` call as its owner took it from `paused, 1 linked, 14 queued` to `running, 2 linked, 13 queued` - the job now advances where it used to park itself for the day. Post-deploy checks: admin `/admin?tab=modules` + `/admin/dashboard`, candidate `/journey/student/tech` + `/candidate/home` - 0 page errors, 0 API >=400. |
| 2026-11-01 | `e487695f` (ours, on `87fe9412`) | none | **"Bulk Add Videos with AI" is now also a per-module action.** It lived only above the module list, so a batch always took the 25 newest video-less topics across every visible module and an admin could not finish one module. PROD has **65 modules with gaps totalling 497 topics, the worst holding 21** - every module fits inside a single 25-topic batch, so a per-module run is always one job, one confirmation, no remainder. **No Edge Function change was needed:** `video-bulk-jobs` `create` already takes an explicit `topics[]` list of `{topicId, moduleId, sourceTable}` and enforces trainer access per module, skips topics that already have a video, sorts newest-first, caps at 25 and runs the quota preflight - only the caller's scope differs. `bulkAddVideos(preference, moduleId?)` scopes to one module when a card asks and to every visible module otherwise; one shared `BulkVideoPreferencesDialog` serves both, and the page-level button plus dialog dismissal both clear `pendingBulkVideoModuleId` so a card's scope cannot leak into the next run. The card button shows the outstanding count (**"Add Videos with AI (7)"**), is disabled when the module is complete, and prices the run in its tooltip from `per_discovery_search_cap`. Curriculum / AI Generated Videos / AI Simulations moved behind one overflow menu - a fifth button wrapped the action row. Because **one job runs at a time**, a single-module job now renders its progress panel under its own card (`bulkVideoJobModuleId`, derived from the items' `module_id`) instead of above 118 modules, and the refusal toast names the module holding the queue. The queue toast quotes the estimate against the searches left today and turns destructive when the batch exceeds the remaining budget. **Verified live on UAT after deploy:** per-module buttons render with real counts (4 / 6 / 2, cross-checked against the DB: 13 modules have 4 missing, 2 have 6, 2 have 2), a complete module's button is **disabled**, 10 overflow menus on the page each holding Curriculum + AI Generated Videos + AI Simulations, the page-level **Bulk Add Videos with AI** still present, 0 page errors, 0 API >=400. admin 5/5, all 6 candidate journey tabs clean. Full vitest 16 failed / 2189 passed = the same pre-existing set, +10 tests; `vite build` OK; lint delta 0. **Quota reality unchanged:** `daily_search_cap` 100 / 5 searches per topic = ~20 topics/day, so an admin working through 65 modules hits the limit after two or three - the button now says so before starting. PROD not deployed. |
| 2026-11-02 | `eb2c162b` (ours, on `a55c40ff`) | none | **Trainer Profile "Institute" was free text, not the admin mapping.** The field bound to `trainers.college` - typed and saved by the trainer - while the admin's mapping lives in `trainers.institute_id` (written by Admin -> Institute / Corporate Master and Trainer <-> Institute Mapping); the profile never read `institutes` at all. Every scoping rule keys off `institute_id`, not the text: `getTrainerModuleVisibility` (which institute-mapped modules a trainer sees), `private.staff_can_manage_student` (which students they may touch) and `trainer-bulk-import` (where imported candidates land) - so a trainer could type a convincing institute name and still have an empty scope. On PROD the two disagreed for **every** trainer checked ("IIT" vs "Bank of America - Gift city"; "Model College" vs "Edubridge Learning Pvt. Ltd") and 2 of 26 had typed text with no mapping. **Now:** the field is read-only and derived (`institute_id` -> `institutes.name`), says *"Not mapped yet - ask your administrator to map you to an Inst / Corp"* when unmapped, is **labelled "Inst / Corp"**, and saving the profile no longer writes `college` so the two cannot diverge again. Also fixed `InstituteJourneyWorkspace`, which counted an institute's trainers with `.eq("college", institute.name)` - a string match on the typed value that read ~0 everywhere - now `.eq("institute_id", institute.id)`. `trainers.college` is left in place (legacy readers) and **not** backfilled into `institute_id`: the values disagree with the mapping, so backfilling would spread the error. Verified live on UAT: mapped trainer shows **"Edubridge Learning Pvt. Ltd"** (not their typed "PluginLive Demo Institute"), read-only, hint shown; two unmapped trainers show the empty read-only field with the hint; 0 page errors. Full vitest 16 failed / 2197 passed = the same pre-existing set, +6 tests; `vite build` OK; lint delta 0. |
| 2026-11-02 | `f8a326fe` (ours: `b9dec683` + `0aa4e8b8`, on `eb2c162b`) | none | Two UI fixes. **(1) Map trainers search.** Step 4 of the organization wizard listed every trainer in one scrolling box with no way to find one - 26 on PROD, several sharing the display name "Admin" and some with no email. A search box now filters on name, email and the Inst / Corp the trainer is mapped to today; selections survive filtering and the counter adds *"showing N of M"* while a query is active; "No trainers yet" and "No trainer matches <query>" are separate messages; the query resets from both wizard entry points so a stale filter cannot hide the list. **(2) Continue learning navigation.** `DailyMission` linked to `/modules/:id` and the dashboard card to `/modules` - the older standalone pages, which drop the learner out of the journey and render the module's whole description before any topic (10,315 characters for *US Banking & Mortgage Operations*, so the topic list sat far below the fold). The journey already restores its tab and open module from `?tab=modules&module=...` (`TechStudentJourney`), so `studentModulesPath(moduleId?)` in `lib/journeyLinks.ts` now builds that deep link in one place and both cards use it. The standalone `/modules` routes are left in place - `StudentPortal`'s "Study & watch" still links to them. **Verified live on UAT:** Continue learning href and landing URL are `/journey/student/tech?tab=modules&module=<id>` with journey chrome, 0 page errors; Map trainers search 24 -> 10 rows on "edubridge", counter *"1 selected - showing 10 of 24"*, no-match message shown. admin 5/5, all 6 candidate journey tabs clean. Full vitest 16 failed / 2208 passed = the same pre-existing set, +17 tests; `vite build` OK; lint delta 0. |
| 2026-11-02 | `dca37a1d` (ours: `3af06710` + `19a7eb16`, on `f8a326fe`) | 1 applied: `20261102090000_institute_default_plan_apply` | Two fixes. **(1) Inst / Corp default plan could not be applied to anyone.** Admin -> Candidate Plan Mapping -> Institute Defaults -> *"Apply to bulk-onboarded candidates"* selected candidates on `profiles.onboarding_source = 'institute'`, a column only the **institute-side** importer (`InstituteBulkCandidateImport`) ever wrote. Candidates created by `trainer-bulk-import` land in `students` first and get their profile at their **first OTP sign-in**, which left the column at its `'self'` NOT NULL default - so on UAT **and** PROD every Inst / Corp had **0** matching rows and the button only ever toasted *"No bulk-onboarded candidates for this institute"*. The mapping that actually scopes a candidate is **`institute_id`**, on either projection: `profiles` (born at sign-in) and `students` (born at import, usually with no profile - **1014 of 1054** institute-mapped PROD students have never signed in). New `admin_apply_institute_default_plan(institute, validity_value, validity_unit)` resolves the population server-side from both projections via `institute_candidate_plan_rows()` (profile row wins when one person holds both; `rejected` rows and staff profiles excluded - **9 PROD trainer profiles carry an `institute_id`**), writes **both** `profiles` and `students` plus the `candidate_subscription_validity_events` audit row in one admin-gated transaction, and refuses a `default_plan_code` that is not an active `subscription_plans` row. `admin_institute_candidate_plan_summary()` returns per-Inst / Corp *mapped* and *off-plan* counts so the screen never pulls a 1,000-candidate list (the old row count came from the capped `profiles` page and read **1** for Thiagarajar, which has **1001**). UI: label is now **"Apply to mapped candidates"**, an explicit **validity** control (default 12 months, same 1-3650 d / 1-120 mo bounds as `admin_map_candidate_plan`), and an **AlertDialog** stating how many change and that a higher plan is overwritten too. `candidate-otp-login` now stamps `onboarding_source: "institute"` on the profile it creates for a trainer-imported candidate, so the "Institute / bulk upload" filter stops reading every one of them as self-onboarded; `sourceOf()` treats `institute_id` as authoritative meanwhile. Migration rehearsed in `BEGIN...ROLLBACK` on live UAT: Edubridge 8 candidates -> 5 profiles + 8 students updated, Thiagarajar 1001 -> 2 profiles + 1000 students, 7 audit rows, **0** trainer profiles touched, non-admin caller refused. **Verified live after deploy:** the tab shows real counts (AQM 2/0, demo quality 2/2, demo test quality 13/8, Edubridge 8/6 - exact match with the DB), 10 **Apply to mapped candidates** buttons, old label gone, and the confirm dialog reads *"2 candidate(s) are mapped to AQM Technologies Pvt Ltd. All of them already hold Advanced; applying refreshes their validity to 12 months."* **(2) Trainer "Create Module with AI" fetched YouTube videos by itself.** Saving the module called `autoLinkTopicVideos()` unconditionally: one `ai-video-suggest` call per topic in an **in-tab loop**, with no language/region choice, no batch confirmation and no quota pre-flight. Live config is `daily_search_cap` **100** / `per_discovery_search_cap` **5** on both envs, so one 5-topic module could spend **25 of the platform's 100 daily searches** on a language nobody picked - and closing the tab left the module half filled with nothing recording the rest. Saving no longer touches YouTube; each module card gets **"Add Videos with AI"**, which opens the existing `BulkVideoPreferencesDialog`, confirms the batch, then runs through the **`video-bulk-jobs` queue** (new `useVideoBulkJob` hook) with the shared `VideoBulkJobStatus` panel - resume, retry, cancel, `no_match` and quota pauses all work, and the misleading *"check the YouTube API key in LLM Settings"* fallback is gone. Only topics with no stored video are queued, reading `suggested_videos` on both tables and `video_url` **only** on legacy `topics` (the table that has it). **Verified live after deploy** as a trainer (JWT-minted session, no OTP): 4 modules -> 4 **Add Videos with AI** buttons, the dialog offers 5 regions + 14 Indian languages, and **zero** `ai-video-suggest` / `video-bulk-jobs` calls fire while browsing or saving. Full vitest: 13 failed / 2250 passed = the same pre-existing set, +29 tests; lint delta 0 (one `any` removed). |
| 2026-11-02 | `f0f04f64` (ours: `60d9890e` + `5149a35d`, on `dca37a1d`) | 1 applied: `20261102100000_notification_event_outbox` | **(1) Three of the six notification events had no sender at all.** *LLM and System Config -> Events enabled for notification dispatch* lists six toggles; only `user_created` (onboarding-email), `password_reset` and `login_otp` were wired. `module_mapping_added`, `module_mapping_removed` and `assessment_notification` were **true on UAT and PROD** and emailed nobody - those keys appeared nowhere outside the settings screen. Module access is written from ~12 client call sites across 6 screens, so the capture point is the table: statement-level triggers on `user_module_access` (insert/delete) and a row trigger on `assessment_institute_mapping` record into **`notification_outbox`** via `enqueue_notification_event()`, which honours the toggle **at capture time** (a disabled event queues nothing, so flipping it back on cannot flush a backlog). `send-event-notification` (new, staff-gated) drains it: `claim_notification_outbox()` claims a batch in one statement (`FOR UPDATE SKIP LOCKED`, 3 attempts, 5-minute dead-claim retake), it **re-reads `user_module_access`** so the delete-all-then-reinsert pattern in AdminTraineeHub does not email both halves of an unchanged module, sends **one email per recipient per event** (five modules = one list), and records sent/skipped/failed per row. An institute-wide assessment is capped at 500 recipients. No `pg_net`/`pg_cron` on this stack (checked - not even available), so the assignment screens flush the queue after a change and the settings panel gained **"Send pending notifications (N)"**. `resolveOnboardingEmailConfig` now takes an event key (default stays `user_created`). Verified on live UAT in `BEGIN...ROLLBACK`: a 2-module grant queues 2 rows for one recipient, a revoke queues the removal, a disabled event queues nothing, a second claim returns 0, and mapping an assessment to Edubridge queues its 6 candidates; all three sample emails were **accepted by the UAT mail relay** (HTTP 200 + message IDs). **(2) Trainer-created candidates were invisible to admins, and carried the wrong organisation and no plan.** One root: `buildPayload` defaulted a new candidate's `college` to `trainers.college` - free text the trainer typed. On PROD trainer **Komal Lodha** is mapped to **Bank of America - Gift city** while her `college` reads **"Yes Securities"**, and all six of her candidates carried "Yes Securities" although their `institute_id` was correct; 5 of the 6 also had **no `subscription_tier`** while the Inst / Corp default is `advanced`. Now: the onboard dialog shows a **read-only "Inst / Corp"** from the admin mapping (the free-text box is relabelled *College / University* for the candidate's own college and no longer pre-fills the trainer's); `trainer-bulk-import` resolves the mapping server-side (`resolveTrainerScope` -> institute name + `default_plan_code`, else the trainer's own tier) and a candidate **inherits the plan at creation** instead of waiting for the free->default upgrade at first login; the trainer roster lists candidates under their mapped **Inst / Corp** with the typed college shown underneath only when it differs. **Admin -> User Management read `profiles` only**, so every trainer-created candidate was hidden until their first sign-in - **1691 of PROD's 1713** (UAT 1686 of 1704). The roster is now the union of `profiles` and `students`; rows with no auth user are badged **"Invited - not signed in"** and their auth-bound actions (approve/reject, status switch, bulk confirm) are disabled, because those write by `user_id`. **Verified live on UAT after deploy:** All Users shows **1824** = 138 profiles + 1686 pending (exact DB match), searching a trainer-created candidate returns him with the Invited badge and a disabled status switch and his Inst / Corp read from the mapping; a mapped trainer's dialog shows read-only *AQM Technologies Pvt Ltd*; the queue panel renders. Full vitest 13 failed / 2288 passed = the same pre-existing set, +35 tests; lint delta -3. |
| 2026-11-02 | `fcc61598` (ours `738a63f7`, on `f0f04f64`) | none | **"Add Videos with AI" answered "No eligible topics without videos were found" on a trainer module whose topics had no video at all.** The browser and the queue disagreed on what a video is: the client (and the student Videos tab) require a string that parses to a **playable YouTube id** via `youtubeVideoId()`, while `video-bulk-jobs` create counted **any truthy string** (`[video_url, ...suggested_videos].filter(Boolean)`). AI topic generation writes search **queries** into `suggested_videos` - PROD examples `{"Trade finance LC UCP 600 basics", "EDPMS IDPMS export import reporting RBI"}` - and an older fallback wrote `youtube.com/results?search_query=` links, so the queue declared exactly the topics a learner sees as empty "complete" and refused to fill them. **PROD scale: 442 topics stuck between the two readings** (424 legacy `topics`, 18 `admin_module_topics`) plus **444 `topics.video_url` values that are not playable links**; e.g. *Managerial Economics* was 5/5 query-only, so that module could never succeed. Fix: `youtubeVideoId` + new `firstPlayableVideo` move to **`_shared/youtube-video-id.ts`**, imported by the Edge Function and re-exported from `src/lib/videoSuggestion` (one definition, enforced by a test asserting the two are the *same function object*); eligibility now asks whether anything stored actually plays. Second defect found in the same block: the worker wrote `video_url: merged[0]` for legacy `topics`, and `merged` keeps the topic's existing entries first - so a search phrase could be written into `video_url` (which is how those 444 rows keep their bad values); it now takes the first entry that plays, or leaves the column alone. The 422 toast now says what is stored on those topics. The vitest harness shim for `video-bulk-jobs` needed the new module registered (it returns `{}` for unknown imports → HTTP 500). **Verified live on UAT after deploy:** the two query-only topics return `create → 200, eligibleTotal 2, ~10 of 100 searches` (**422 before the deploy**), a topic holding a real `youtu.be` link still returns **422**, and both probe jobs were cancelled immediately - 0 jobs left behind, **0 YouTube searches spent**. Full vitest 13 failed / 2296 passed = the same pre-existing set, +8 tests; lint delta 0. |
| 2026-11-02 | `8fbf08ba` (ours `e40d58bc`, on `fcc61598`) | none | **Editing a trainer-created candidate failed with "invalid input syntax for type uuid: ''".** A regression from the same day's User Management change: listing never-signed-in candidates also made them editable, and `handleSaveEdit` patches `profiles` by `user_id` - which is `""` for a synthesised row, so PostgREST rejected it (PROD candidate *Drashti Vanzara*, one of Komal Lodha's Bank of America candidates). `toggleActive`, `assignRole` and `updateApproval` had been guarded; the Edit dialog had not. **Now:** the edit writes **`students` by id** when the candidate has no profile yet and `profiles` as before when they do; Course and Year of Study are **disabled with a note** (those columns exist only on the profile created at first sign-in, so they would be silently dropped); the Institute field maps to `institute_id` only and never overwrites the candidate's own `college`. **Trainer → Manage Candidates gains Edit** (name, email, mobile, college, location) with the Inst / Corp read-only, because it is the admin's mapping. **No policy change was needed** - `students_update_scoped` already allows a trainer to update rows they onboarded or whose `institute_id` is theirs (verified against the live policy). **Found but not fixed:** `students_delete_admin` is admin-only, so the trainer roster's Delete button fails silently for a trainer. **Verified live on UAT:** the invited row carries the badge, the dialog shows the note with Course disabled, Save returns *Profile updated successfully*, and a trainer's Edit dialog shows read-only *AQM Technologies Pvt Ltd* and saves. Full vitest 13 failed / 2303 passed = the same pre-existing set, +7 tests; lint delta 0. |
| 2026-11-02 | `ba1eff32` (ours `80d8d10e`, on `8fbf08ba`) | none | **"Some trainer-created users are not in All Users" - they all were; they could not be *found*.** Measured on PROD first: the page carries **1834** rows = **143** profiles + **1691** candidates who have never signed in, an exact match with the database, and `PGRST_DB_MAX_ROWS` is unset on both environments, so nothing is truncated and no row is lost to RLS. The lookup was the defect: `AdminUserManagement`'s search matched **name, mobile and institute only - not email**, and the table had **no Email column**. A trainer imports candidates *by email*, so an admin pasting one got 0 results for a candidate listed all along. Reproduced live before the fix: *Drashti Vanzara* → name **1 row**, mobile **1 row**, email **0 rows**. **Now:** email joins the All Users search predicate and gets its own column; the Candidates tab gains an Email filter beside Name and Mobile, and its quick box matches **name OR email** (separate state, because the detail filters AND together and reusing `filters.name` would have made the two mutually exclusive); and `withCandidateIdentity()` fills a blank profile name/email from the candidate record it was created from, so no row renders as "—" when the value exists (1 such profile on PROD, plus 10 students with no name at all - those stay findable by mobile). Display and search only: no data, schema or RLS change. **Verified live on UAT after deploy:** columns now read `S.No | Name | Email | Role | …` and both the name and the email search return the candidate. Full vitest 13 failed / 2310 passed = the same pre-existing set, +7 tests; lint delta 0. |
| 2026-11-02 | `a34ec0e2` (ours `fa9ff573` + `444d7704`, on `ba1eff32`) | none (config rows only, below) | **Robo voice: from ~11.6 s to ~2 s per learner turn.** Measured on PROD first. (1) The `sim_voice_sessions.latency` samples mixed the **opening greeting** (filed as a turn with `think_ms` 0) with real turns, so the reported 6.7 s median understated real learner turns (~11.6 s: ~6.6 s model + ~5 s voice). (2) **Every Robo reply on PROD was voiced by Gemini TTS, not ElevenLabs**: Robo asks for an Indian-accent gendered voice, `ELEVENLABS_VOICE_EN_IN_*` was unset, so `elevenlabs-tts` skipped ElevenLabs on purpose and fell through to Gemini — a 240 KB WAV per sentence in ~4.7 s on every warm call — logged as *"ElevenLabs TTS key is unavailable"*. (3) The persona turn's model call averaged ~5 s for ~105 output tokens: hidden thinking (measured from the PROD VM: 3.5 s default → 1.4 s thinking off). **Now:** Indian-accent defaults from the account library (**Ranbir M** male `2iAXJEMO2o0PqUHzvZwQ`, **Kavya** female `O0HDGZKCNpSHnOXD6aq6`; env still overrides); the live conversation requests `latency: "realtime"` → `eleven_flash_v2_5` (lessons keep `eleven_multilingual_v2`); the greeting's first two sentences are pre-rendered while it is on screen; realtime/standard renders have separate cache keys; the skip log is honest; latency stages gain `tts_ms` and `greeting_ms`. The persona turn has its own LLM route **`simulation-turn`** → gateway task **`pl/sim-persona-turn`** (thinking off, Gemini 2.5 Flash fallback in the gateway; Gemini direct fallback row) — see centralized-llm-routing. **Deepgram STT** joins LLM Settings (card + Test button = free `/v1/projects` call) and `transcribe-audio` tries Deepgram first, Gemini audio as the fallback; graded assessment answers (`ai-interview` → `transcribe`) **stay on Gemini on purpose** — that prompt translates Hindi/mixed speech into English for scoring, which Deepgram does not do. Deepgram keys copied from the AI Interview fast-api `/app/.env` per environment (UAT and PROD keys differ). Config rows (both envs, table backed up first): `simulation-turn` litellm `pl/sim-persona-turn` p1 + gemini `gemini-2.5-flash` p2; `deepgram` global `nova-3` p70; `transcribe-audio` gemini p1. **Verified live on UAT:** TTS realtime **ElevenLabs MP3 in ~285 ms** (was Gemini WAV 4.7 s); `transcribe-audio` → **provider=deepgram** ~2 s; a real `sim-voice` turn **1.7 s**, usage log `pl/sim-persona-turn` ~1.65 s (was gemini-2.5-flash ~3.7 s); a fresh attempt's page pre-renders both greeting sentences with `latency: realtime` (ElevenLabs) before Start, 0 page errors. Full vitest 13 failed / 2333 passed = the same pre-existing set; lint delta 0. **Not built:** live streaming STT for the Robo conversation (it still uses browser speech recognition) — the Deepgram key is now in place for it. |
| 2026-11-03 | `4a4f139e` (ours: `fb62a3a2` workbook tasks + open_task shape fix, merges `663b107e`/`4a4f139e`, on `a34ec0e2`) | none (adds npm deps `fast-formula-parser@1.0.19`, `@formulajs/formulajs@4.6.1` → deploy runs `npm ci`) | **Excel workbook simulation tasks, in text Simulations and Robo Play.** New task kind `workbook` (see *Workbook simulation tasks*). Text route `sim-attempt` now offers tasks (`allowTasks`) and serves `tasks`/`open_task`/`submit_task` through the same sim-core functions as `sim-voice`. **Pre-existing bug fixed:** `open_task` returned `{task:{id,kind…}, material}` while both workspaces read `id`/`kind` at the top level, so the task pane never opened in Robo Play (spreadsheet tasks too); now flat (`task` kept). Verified live with `~/banking-checks/workbookcheck.cjs <admin_uid>` (`UI=1 STORE=sb-banking-auth-token` adds a real-browser grid run): 15/15 PASS, then cleans up its `[QA]` pack. |
| 2026-11-03 | `bc6994d8` (ours `fix/plan-mapping-pending-candidates`, on `4a4f139e`) | 1 applied: `20261103100000_plan_mapping_pending_signin` (rehearsed in BEGIN/ROLLBACK on UAT and PROD first) | **Admin → Candidate Plan Mapping missed every candidate who had not signed in yet** (PROD 1,689 of ~1,820; UAT 1,686). Trainer-created candidates have only a `students` row until the first OTP sign-in creates the profile; User Management unions both projections (`pendingSignInRows`), Plan Mapping read `profiles` only and `admin_map_candidate_plan` accepted profile ids only. Now: shared helpers `src/lib/adminCandidateRoster.ts` (note: `src/lib/candidateRoster.ts` is a different, trainer-side loader); Plan Mapping lists both with a "Not signed in yet" badge + status filter; the RPC takes profile **or** students ids (students-only → plan/status/expiry on `students`, audit row with new `candidate_subscription_validity_events.student_id`, `candidate_profile_id` now nullable with a one-of check; inactive plan codes rejected; `student` role counts as candidate); `candidate-otp-login` now copies `subscription_expires_at` onto the new profile (from whichever row the plan came from). Live check `~/banking-checks/planmapcheck.cjs <admin_uid>` (browser: filter, badge, assign via UI, DB verify, restores the candidate as admin — plan fields are guarded by `prevent_client_identity_control_mutation`, so raw `postgres` updates need the admin JWT claims set): PASS. |
| 2026-11-03 | `2def21bc` (ours `fix/sim-generate-trainer-notes-source`, on `bc6994d8`) | none | **Simulation Studio "Generate" failed with 422 (trainer, UAT).** Root cause: the trainer's notes described a scenario (₹5,000 crore AAA bonds at 11% for 3 years) on a Cash Management topic. Notes went to the model but were not an evidence source, so every fact taken from them cited a quote the topic does not contain → `keepVerifiedSimulationFacts` kept 0 → 422 "facts could not be verified" (body 283 B = one `quote_not_in_source`; the retry survived only by producing 1 topic fact). Fix in `sim-generate-pack`: notes ≥40 chars are source `trainer_notes:scenario` (same verbatim + overlap rule), added only after the module-content requirement, stored on the spec as `trainer_notes`; `verifyPackEvidence`/approval re-reads it from the spec; section regeneration keeps citing the stored notes (review notes are not a source). Live check `~/banking-checks/simnotescheck.cjs <uid> <module_id> [runs]` (generates, approves, deletes): UAT 6 and 11 facts citing notes + module, approval 200. Note: a draft generated before this fix has no `trainer_notes`; delete and re-generate it to cite the notes. The console's one-off `record_student_usage` 401 is an expired-token heartbeat (32×204 / 1×401 that day), unrelated. |
| 2026-11-03 | `de8445a0` (ours: `feat/workbook-phase1` 9f9d61be merged `1c5d4339` + `fix/workbook-section-regen`) | 1 applied: `20261103120000_sim_scratch_workbooks` | **Workbook phase 1.** (1) **AI-written Excel tasks**: `sim-generate-pack` may return `workbook_tasks` (inputs with source figures, outputs as Excel formulas over `[key]` tokens); `_shared/workbook-author.ts` lays out Inputs/Workings, compiles to A1, recalculates the answer, derives checks (values, formula_required, no_errors, perturb on amounts/rates only — small whole numbers like years are structural and never perturbed) and drops a task whose inputs are not figures in sources/brief (crore/lakh/% forms accepted) or whose formulas do not calculate. Studio Tasks tab: **Generate Excel workbook task** (section `workbook_tasks`, own small schema). (2) **Scratch workbook** in My Simulations ("Open workbook") and Robo Play ("Workbook"): ungraded, seeded with the pack's workbook Inputs, autosaved per attempt in `sim_scratch_workbooks` via `scratch_get`/`scratch_save` on sim-attempt and sim-voice (owner/staff read; writes only via the functions; 200 KB cap; validated). (3) Formula engine lazy-loaded (was in both players' first load, ~125 KB gz). Fix found live: section regeneration made the model echo the whole pack (now with answer workbooks) → truncated reply "$.title is required" → 502; other sections now get the pack without task_slots/audit fields. Live check `~/banking-checks/phase1check.cjs <uid> <module_id>` (`UI=1` adds Robo browser scratch): 14/14 PASS. |
| 2026-11-03 | `dcdd9dd0` (ours: `feat/workbook-phase2` 1fd62908 merged `f568b53e` + `fix/workbook-fill-handle`) | none (frontend only) | **Workbook phase 2 — Excel feel** in the graded workbook task and the scratch workbook, both players: range selection (drag, Shift+click, Shift+Arrows; Delete clears), drag-fill handle + Ctrl+D/Ctrl+R, Ctrl+C/Ctrl+V inside the workbook (formulas move like Excel: relative refs shift, `$` stays, off-grid → `#REF!`; locked cells never change; outside paste still blocked by the simulation no-clipboard policy), display formats (₹ Indian grouping / % / 2 dp / whole; grading still compares values; scratch saves `sheets[].formats`; .xlsx download sets the number format), undo/redo (Ctrl+Z/Y + buttons), function autocomplete with argument hints, column resize, Tab / Ctrl+Arrow / Ctrl+Home / Esc. Rules in `src/lib/workbook/gridOps.ts`. **Found only in real Chrome:** the fill handle hung half outside the cell (cells clip overflow) so presses hit the next cell, and the fill ran inside a state updater — handle moved inside the cell, target kept in a ref. Real-browser check `~/banking-checks/gesturecheck.cjs <admin_uid>` (Robo page scratch workbook, real mouse/keyboard, throwaway [QA] pack): 10/10 PASS; `phase1check.cjs` regression 14/14. |
| 2026-11-03 | `fbcd97e5` (ours: `feat/workbook-phase3` 255799a4 merged `f495befe` + `fix/workbook-review-submitted-at` + `fix/workbook-readonly-polish`) | none (frontend only; reads existing staff RLS) | **Workbook phase 3.** (1) **Trainer review**: Simulation Studio > Attempts > attempt dialog has a **Workbook** section — every graded workbook try (status, score, full findings incl. expected figures from `sim_validator_runs`) with **View workbook** (read-only copy rebuilt from the fixture template + `payload.edits`), plus the scratch workbook (`AttemptWorkbookReview.tsx`). (2) **Share with <persona>** in the workbook (task + scratch, both players): selection → "From my workbook (Sheet!B2:B3): label = value; …" (labels from the text left of / above each figure, max 20) into the candidate's reply box to edit and send (`gridOps.shareText`). (3) **Analytics** tab: Workbook tasks card — per task candidates, % passed, average best score, average tries, top 3 problems; % of attempts using scratch; **Export CSV** per candidate × task (formula-injection safe) (`WorkbookPackAnalytics.tsx`, `lib/workbook/workbookAnalytics.ts`). **Found only in the real browser:** both selected `sim_task_submissions.created_at` — the column is `submitted_at`; PostgREST refused and the tries silently did not show (fixed; failed loads now display; a test checks selected columns against the migration); the read-only view showed candidate editing controls (removed). Real-browser check `~/banking-checks/phase3check.cjs <admin_uid>` (opens Studio via the trainer sidebar — the trainer journey keeps its section in state, not the URL): 7/7 PASS; `gesturecheck.cjs` 10/10. |
| 2026-11-03 | `080ceff0` (ours: `fix/robo-server-stt` 65a6c493 + d759d8ae STT engines + 080ceff0 perf, all on `main`) | 1 applied: `20261103140000_topic_progress_catalogue_refs` (rehearsed in BEGIN/ROLLBACK on UAT + PROD) | **Robo Play never received a spoken turn on PROD.** Every real PROD Robo session was Microsoft Edge; listening used the browser's Web Speech recogniser, which produced nothing there — of 7 PROD Robo attempts in 14 days only our own typed API test had a candidate turn. Fix: `src/lib/voice/serverStt.ts` records the mic, detects end of speech from the audio level (650 ms quiet; recording starts at the first sound), and sends the clip to `transcribe-audio` (`mode:"turn"`, `language`). Default listener everywhere except Chrome + English/Hindi (browser STT, live captions), with automatic switch to the server if the browser recogniser fails. `transcribe-audio`: Deepgram nova-3 **with the language** for en/hi/ta/te/kn/ml/mr/bn/gu/pa/as/ur/ne (probed on UAT; nova-3 rejects `or`, `sa`), **ElevenLabs Scribe** (`scribe_v1`, ISO-639-3 codes) for Odia/Sanskrit and as fallback; the old Gemini fallback sent `audio_url` parts that Gemini's OpenAI-compatible endpoint rejects ("Invalid content part type") and its canned "providers unavailable" text was being submitted as the candidate's words — removed; both engines failing → 503 `STT_UNAVAILABLE`. Deepgram config cached 5 min per isolate (a key change in LLM Settings takes up to 5 min). **Multilingual:** the pack's English opening line is translated at voice start into the chosen language (`openingInLanguage`, fast persona route, cached per version+language, English kept on failure). New latency stage `stt_ms`; "Didn't catch that" shown instead of silent re-listening. **Watch-time 409:** `student_module_topic_progress` FKs to `admin_modules`/`admin_module_topics` replaced by trigger `normalize_topic_progress_refs` (catalogue id → mirror if one exists, unmirrored catalogue ids accepted, unknown ids still 23503) + delete triggers on the admin tables (PROD: 48/109 catalogue modules, 418/905 topics had no mirror, so their video/quiz/topic progress was rejected). Real-browser check `~/banking-checks/robosttcheck.cjs <uid> [langs]` (Chromium with **Edge UA** and a recorded sentence as its microphone — WAVs from `mkspeech.cjs` in `~/banking-checks/stt-audio/`): en/hi/ta 15/15 PASS — opening in language, turn transcribed in the right script, persona replies in language; stt ≈1.4–2.0 s, think ≈1.5–1.9 s, first audio ≈1.7–2.4 s after the transcript. |
| 2026-11-04 | `32a7baf6` (ours `feat/cert-stage-a`) | 1 applied: `20261104120000_learning_evidence` (rehearsed with rollback on UAT + PROD) | **Module certificate Stage A: learning evidence the browser cannot set.** Plan: `docs/module-certificate-plan.md`. New server-written tables, read-only to learners: `module_item_progress` (per content item/video; `watched` int4multirange), `learning_time_event`, `video_quiz_sessions` (private, per learner), `video_quiz_graded_attempts`; `coach_quiz_sessions.topic_id`. `record_learning_activity_v1` takes active time from the server clock against the learner's last ping on anything (no double credit across tabs, gaps over 5 min dropped, 60 s cap per ping) and accepts a video range only if it fits the time credited (2.5x). Mark complete counts after 20 s open. `video_quiz_submit_v1(session, answers)` grades the learner's own set; the shared `video_lesson_questions` is replaced by the next generation for a video, so it must not be graded against. `generate-lesson-video-quiz` returns no answers on real modules; legacy numeric modules keep local grading. Retakes get unseen questions from the learning bank. **Closed:** any signed-in user could read/rewrite `video_lesson_questions` and write `video_lessons` (now staff read, service-role write; direct-read screens are behind `VITE_VIDEO_LESSON_PERSISTENCE_ENABLED`, unset). Existing progress tables unchanged; certificates will read only the new ones, so evidence starts at this release. Client: `src/lib/learningActivity.ts`. Check `~/banking-checks/stageacheck.cjs` (real candidate, UAT): 8/8. Not exercised in a browser: video range pings from a real player, and the quiz submit screen. |
| 2026-11-04 | `3c895477` (ours `feat af3ed5aa`, `fix/sim-live-during-review`) | 1 applied: `20261104100000_sim_pack_draft_version` (rehearsed BEGIN/ROLLBACK on UAT + PROD) | **A published simulation stays live while its next version is reviewed.** `sim_packs.draft_version_id` = the version trainers work on; `current_version_id` stays what candidates get, and candidate code (`sim-core`) does not read the draft. Working version = `draft_version_id ?? current_version_id` (`workingVersionId`). For a published pack: generate/save write only `draft_version_id`; Approve sets `approved_version_id` and keeps status published; Request changes writes only `review_notes`; Publish (only when `approved_version_id` = working version, `canPublish`) sets `current_version_id`, clears the draft and applies title + `spec.pack_settings` (archetype, difficulty held in the version because live attempts read them from the pack). Studio: "New version in review" badge, banner, **Discard new version**. Non-published packs behave as before. `gencheck.cjs` `REDRAFT=1` on UAT 17/17: draft behind live, settings untouched, Approve keeps old version live, Publish swaps. Known: "Life Insurance Principles & Proposal Compliance…" is draft on UAT and PROD with an older approved version (went offline before this fix); needs a trainer to approve and publish. |
| 2026-11-04 | `f8127024` (ours `fix/sim-generate-existing-topic` merge `6c15376a` + test) | none | **Generate on a topic with a simulation no longer pretends.** Jershini (UAT): Generate skipped the AI, dropped the prompt, said "Draft simulation ready" and reopened the old pack; Publish then republished the old version. The one-active-pack-per-topic skip was built for bulk retries. **Now:** `sim-generate-pack` body `if_missing` (bulk only) keeps the skip; any other call on such a topic returns `existing_pack {id,title,status,can_manage}` before any model call, and the Studio shows a dialog — Open it / Create a new version from my prompt / Cancel — with the prompt kept. New version = `{pack_id, redraft:true, archetype, difficulty, notes}`: trainer's archetype/difficulty applied, prompt saved as `trainer_notes` (citable), works if the topic was deleted. **Publish shows only when `approved_version_id === current_version_id`**: after a new version it would have republished the old approval and dropped the draft. Generate now warns why an Excel task is missing (`src/lib/simulationGenerate.ts`; limits 12 inputs, 10 results). Still true: a new version moves a published pack to draft, so new candidates cannot start it until it is approved and published (fix 4, not built). Check `~/banking-checks/gencheck.cjs <uid>` (`REDRAFT=1` adds a real AI redraft on a throwaway [QA] pack): UAT all PASS, Excel task produced from the prompt. |
| 2026-11-04 | `e12027d3` (ours `fix/sim-source-topic-names`, on `384d4eff`) | none | **Simulation Studio names citation sources.** Source & quality review printed `(topic:<uuid>)` after each fact; it now shows the title from the pack's `source_manifest` via `src/lib/simulationSources.ts`, with a label per source kind when no title exists. Frontend only; existing packs need no regeneration (PROD: 21/21 packs with citations have titles). Check `~/banking-checks/studiosources.cjs <admin_uid>` (real browser, `/admin?tab=modules&view=simulation`): PASS. |
| 2026-11-04 | `05763fea` (ours `fix/robo-real-mic-listening`, `fix/robo-listen-diag-ctx`) | none | **Robo: real microphones are heard; live captions; honest status.** PROD nginx logs split by client IP: real browsers made **0** `transcribe-audio` calls on 2–3 Nov and 3 `stt-stream` sockets on 11-04 returned 20 bytes (Ready + close); every success since server STT came from the DEV test rig's simulated microphone. **All earlier "robosttcheck PASS" rows prove the pipeline, not a real mic.** Recording waited on a level gate (250 ms one-shot noise sample, ×2.5, 0.012 minimum, 150 ms unbroken) that real Edge mics never passed. The exact hardware cause is unknown: quiet (3%), noisy, talk-at-start and default-autoplay simulations all passed; silencing the analyser (`DEAF_LEVEL=1`) reproduced the screen. **Now:** live languages record from the start of listening and Deepgram (`interim_results`, `endpointing=600`, `utterance_end_ms=1000`) decides start/end; level gate (`createLevelGate`: floor follows the room, credit survives dips, min 0.006) is the backup and the only detector for Odia/Sanskrit/Safari mp4. `ctx.resume()`; cough without words keeps listening; relay down + deaf level uploads the recording; word-by-word caption; `MicMeter`; badge shows Thinking only in pose think (else "One moment…"); dead-mic message after 6 s (peak < 0.002); listening opens 350 ms after the persona (was 900). `sim_voice_sessions.latency.listen_diag` keeps the last 10 listens (path, ctx state at start, peak, words, chunks, bytes, track muted, UA) — read with `~/banking-checks/micdiag.sh [hours]`. **Bug fixed:** every latency report upserted `language: null`, wiping the session language. Streaming silence is billed by Deepgram (up to 30 s per listen). Load: `sttload.cjs` 60 concurrent sockets on UAT, 60/60, final ≤0.55 s. Known: Deepgram streaming sometimes drops a word at a segment boundary ("may I your investment goal"). `stt_ms` now excludes the ~0.6 s endpointing wait, so it is not comparable with earlier rows. |
| 2026-11-03 | `08e206fa` (ours `fix/admin-login-console-400`) | none | **Admin sign-in: no `/auth/v1/token` 400 in the console.** PROD screenshot (admin Modules tab): `POST /sb/auth/v1/token?grant_type=password 400` = GoTrue `invalid_grant` from a *successful* sign-in — the browser first tried the typed registered email as the auth email (admin auth users are `<mobile>@bankready.app`), then fell back to `admin-email-login`. Now `admin-email-login` tries the typed email as the auth email first, then the registered-email lookup; the browser signs in directly only with a `@bankready.app` id; the function's 401 shows "email or password is incorrect". Verified on UAT with throwaway admins (deleted): direct email 200+tokens, registered email 200+tokens, wrong passwords 401; real-browser sign-in through the admin form → `/admin/dashboard`, Modules tab 25 s: 0 failed requests, 0 console errors (`~/banking-checks/adminconsole.cjs` + `/tmp/adminui_users.sh` on the host). The other error in the screenshot (`Uncaught AbortError: play() request was interrupted by a call to pause()`, attributed to the page URL line 1) does not come from the app: the admin page renders no audio/video, every app `play()` is guarded, and it does not reproduce on UAT or PROD — a browser extension / Edge feature on that machine. |
| 2026-11-03 | `edaca3fe` (ours: `feat/robo-latency`) | none (config row + infra, below) | **Robo latency round 2: live transcription, streamed reply, Sarvam voice.** Measured on UAT first. (1) **Live STT** — new edge function `stt-stream`: a WebSocket relay; the browser streams MediaRecorder webm/opus in 100 ms slices while the candidate speaks, the relay forwards to Deepgram live (`nova-3`, language, `interim_results=false`) with the **server key** (our Deepgram keys on UAT and PROD return 403 for `/v1/auth/grant`, so browser tokens are impossible) and passes results back; client sends `Finalize` when our VAD ends the turn and uses the `from_finalize` text. Auth: access token as WebSocket sub-protocol `["stt", token]`, checked with GoTrue before the upstream opens; no token → refused. Fallback: no final within `LIVE_FINAL_WAIT_MS` 1.5 s, empty, or any socket failure → the old upload (`transcribe-audio`) of the **same** recording. Odia/Sanskrit (no nova-3) stay on upload. **Infra (per env, not in the repo, backups `*.bak-<ts>`):** `banking-sb/function-fixups/main/index.ts` (the copy the deploy overlays — editing only `functions/main` is reverted by the next deploy) and `functions/main/index.ts` accept the token from `Sec-WebSocket-Protocol` on upgrade requests; `gateway.conf` and the host nginx site get a `stt-stream` location with Upgrade/Connection headers (other functions unchanged). Gotcha: Deno's protocol check splits on ", " only (browsers); node `ws` sends "stt,<token>" → 502 — test from a real browser (`~/banking-checks/sttstream.cjs`). Streaming a WAV file makes Deepgram close at the declared length — test with webm. (2) **Streamed reply** — `sim-voice` `turn` with `stream:true` answers `text/event-stream` (`data: {reply_text}` at each finished sentence, then `{result}`/`{error}`), the persona model call is streamed (`stream_options.include_usage`; `_shared/partial-reply.ts` reads the `reply` string of the half-written JSON — reply is the schema's first field); `streamSim` in `src/lib/simulationClient.ts` uses the same callSim transport (supabase-js returns the raw Response for text/event-stream). The engine renders the voice of every chunk that can no longer change (split exactly like playReply, minus the last chunk), so playback starts from cached audio. (3) **Sarvam bulbul:v3** for te/kn/ml/bn/gu/pa/or in the live voice (`ttsWithSarvam`, mp3, speakers rahul 132 Hz / priya 211 Hz — "dev" is listed male but 203 Hz); ElevenLabs v3 if Sarvam fails; Assamese needs Sarvam beta access → stays eleven_v3. Key: new enabled row `llm_provider_configs` provider `sarvam`, feature `robo_voice`, copied in-DB from the disabled video row (table backed up `/tmp/llm_provider_configs-<db>-<ts>.sql`); `generate-video` no longer falls back to `rows[0]`, so a key scoped to another feature is not borrowed and Sarvam video narration stays off. **Verified on UAT:** relay 10/10 (webm), final 0.35–0.67 s after audio end; `robosttcheck.cjs` (now reports live/upload) en/hi/ta 18/18 PASS — **stt 0.32–0.57 s (was 1.4–2.9 s)**, voice starts 0.03–0.15 s after the reply (was 0.3–0.7 s); deployed TTS te/kn/ml/bn/gu/pa/or **provider=sarvam 1.3–1.9 s**, match 0.96–1.0 (eleven_v3 was 3–9 s); as-IN elevenlabs 4.2 s. Persona think time (~1.8–2.4 s, model + save) is now the largest stage. |
| 2026-11-03 | `fff52540` (ours: `feat/scratch-workbook-per-pack` bb1aad50, `fix/workbook-task-on-approved-packs` b0c5d985, `fix/workbook-task-grounding` d3d3db57, `fix/workbook-key-length` fff52540) | none | **Workbook only where the pack calculates; Excel tasks added to the published calculation packs.** Before: the free scratch workbook ("Open workbook" / "Workbook") was on every simulation and opened blank — 0 of 26 UAT / 27 PROD published packs had an Excel task (all predate it). **Now:** pack setting `spec.scratch_workbook` = `auto` (default: only when the pack has a `workbook` task) / `always` / `never` (Studio → Tasks, "Candidate's free workbook"); `sim-rules.scratchWorkbookEnabled`; `publicView.scratch_workbook`; both players hide the button and pane; `scratch_get`/`scratch_save` return 404 for a pack without it. **Generate Excel workbook task on old packs** was refused for every pack approved before checker v2 (23 of 26 published UAT packs have facts but no `source_map`): a `workbook_tasks` regeneration no longer re-verifies the facts it does not touch, and approval skips the evidence re-check only when facts + source_map are identical to the frozen approved version (`quality_review.facts_inherited_from`); new/edited facts are checked in full. A section regeneration of a pack whose topic was deleted uses the module's topics (was `TOPIC_MODULE_MISMATCH`). The model now sees the pack's approved facts (it had invented EBITDA 28 vs ₹8 Cr) and inputs may be grounded in them; signed figures ("-₹1.8 Crore") match by magnitude; prompt states the 30-char key limit. **Backfill** `~/banking-checks/wbbackfill.cjs <admin_uid>` (Generate → Approve → Publish per calculation pack by title; a pack that gets no task or fails approval is restored to its old published version; tables dumped first, `/tmp/sim_packs_uat_*.dump`): UAT 7 of 8 published with a task — Home Loan Sanction/NPA, Apex Infra, Apex Logistics, Debt Consolidation, Credit Readiness, Quantitative Risk Model, Wealth RM Advisory/HNI; Wealth RM Sales Mindset: nothing to calculate. Check `~/banking-checks/wbvisible.cjs <uid>` (API + real browser): calc pack view flag true, workbook prefilled (Debt Consolidation: debt 4,50,000, dues 29,000, salary 85,000, APR 0.145, 36 months, FOIR 0.5); process pack (Functional Test Cases) flag false, button hidden, scratch 404 — 9/9 PASS. `gesturecheck.cjs` (now sets `scratch_workbook: always`) 10/10, `phase3check.cjs` PASS. |
| 2026-11-03 | `67af5569` (ours: `feat/robo-natural-voice` merge `88be8c25` + `fix/robo-speakable-native` `b1828b9d` + `fix/robo-persona-grammatical-gender` `67af5569`) | none | **Robo natural voice in 15 languages.** Measured first: each voice setup rendered a fixed sentence, Deepgram/Scribe transcribed it back, scored by similarity; pitch per clip. Findings: `eleven_flash_v2_5` is intelligible only for en/hi/ta/mr/ur/ne/sa (te 0.51, kn ~0.8, ml ~0.7, bn ~0.8, gu 0.71, pa 0.77, as 0.88, **or 0.00**); amounts misread (en "Rs six hundred thousand", ta "6000"); Gemini fallback male voice Charon drifted to 163–204 Hz (female range); the default face regions moved the collar and blinked the nose. **Now (`elevenlabs-tts`, `latency:"realtime"`):** (A) `robotVoiceModel(language)` — flash for en/hi/ta/mr/ur/ne/sa, **`eleven_v3`** for te/kn/ml/bn/gu/pa/or/as (2.4–9 s per sentence, masked below); response header `X-TTS-Model`. (B) `conversationEngine` renders every reply sentence in parallel and waits for the first; while a reply is pending the persona says a short acknowledgement in its own voice at 0.9 s and 4 s (`src/lib/voice/acknowledgements.ts`, 3 per language, pre-rendered at start). (C) conversational delivery: stability 0.55, similarity 0.8, style 0.15, speed 0.95 (was 0.7/0.75/0/0.85). (D) amounts: English rewritten deterministically (`_shared/speakable-numbers.ts`, ₹6,00,000 → "six lakh rupees", 7.5% → "seven point five percent"); other languages rewritten by the `simulation-turn` route (4 s cap, temperature 0, cached, original text kept on failure/gateway filler/odd length; markdown stripped) — prompt must not give an English example (it made the model write English number words into Hindi/Tamil). Persona turns use everyday language and keep FD/SIP/EMI/KYC/loan in English. (E) `persona.gender` (male/female) generated by `sim-generate-pack`, editable in Studio (persona tab, "Guess from the name" default), sent in the public view; Gemini male fallback → **Algenib**; the server tells the persona-turn and opening-translation prompts the persona's grammatical gender with the same rule as the face/voice (`_shared/voice-gender.ts`, re-exported by `src/lib/voice/voiceGender.ts`) — a female persona was saying "कर रहा हूँ". (F) default portraits have measured regions (`PORTRAIT_REGIONS` male/female); jaw stretches from the lip line with a feathered mask; `MouthOpening` (`data-testid="mouth-opening"`) whose height follows loudness and width/teeth follow spread-vs-rounded sounds from the speech spectrum (`shapeFromSpectrum`, `--mouth-wide`/`--mouth-round`); small nods while speaking. **(G) photo-real streaming avatar not built** — needs a paid provider (Simli / D-ID / HeyGen) account + key and a cost approval. **Verified on UAT:** deployed function, 15 languages: te/kn 1.0, ml 0.96, bn 0.92, gu 0.89, pa 0.96, **or 0.95**, as 0.94, en/hi/mr/ur 0.97–1.0 (ta 0.72→0.88→1.0 run-to-run = STT noise); amounts heard as "six lakh rupees… seven point five percent" (en), "छह लाख रुपए … सात दशमलव पांच प्रतिशत" (hi), "6 லட்சம் ரூபாயை 7.5 சதவீத" (ta). `robosttcheck.cjs` now also checks the mouth while the opening plays (peak open, distinct shapes, face close-up `/tmp/robo_face_<lang>.png`): en/hi/ta 18/18 PASS, peak 0.77–0.88, 24–30 shapes; one transient `transcribe-audio` failure in hi, 3/3 on rerun. |
| 2026-11-04 | `c12e132c` (ours: 10 LMS fix branches merged to `main`, then `2ea1b875` from Raj K on top) | 5 applied: `20261104120000_learning_hours_trainer_scope`, `20261104130000_trainer_live_session_invitees`, `20261104140000_block_attendance_on_cancelled_sessions`, `20261104150000_solved_challenges_key_on_student`, `20261104160000_login_otp_no_send_cap` (all rehearsed in BEGIN/ROLLBACK first) | **LMS QA bug batch on UAT**, see *LMS QA bug batch* at the end of this doc. Snapshot `20261104T102302Z`. |
| 2026-11-04 **PROD** | `c9b471f3` (**cherry-pick** of `2ebc4058` onto `e5889055`; the rest of `main` still out) | 1 applied: `20261104160000_login_otp_no_send_cap` (rehearsed in BEGIN/ROLLBACK first) | `/tmp/prod_deploy30.sh`; backup `/data/backups/prod-20261104T103302Z`; frontend not rebuilt, bundle stays `index-DwrAZ5ua.js`. **Sign-in codes have no hourly request cap** (was 5/account, 20/network): function deployed before the migration because old code does not know the `locked` result. Kept: 30 s resend wait, 5 tries per code, 5-minute expiry, 10 wrong codes per account per hour (own "Too many incorrect codes" message). The network wrong-code cap is gone too. Verified: live function 200 generic for an unregistered email, over-old-caps → issued, immediate resend → throttled, 10 wrong codes → locked (rolled back); both OTP functions identical to UAT; only `request-login-otp` changed. No real code was sent. The VM's `supabase/functions/mcp/index.ts` differs from git because the build rewrites `projectRef`; served MCP comes from the fixup overlay. |
| 2026-11-04 **PROD** | `e5889055` (**cherry-pick** of Stage A onto `7a962e51`; `384d4eff` video gate still out) | 1 applied: `20261104120000_learning_evidence` | `/tmp/prod_deploy29.sh`; backup `/data/backups/prod-20261104T092836Z`; bundle `index-DwrAZ5ua.js`; audit clean. As the PROD admin: quiz has a private session, no answers in the response, graded on the server, retake 0/10 repeated; pings credit 6 s for 6 s, forged 194 s range rejected; test rows deleted. Page-level pings proven on UAT only (no real student impersonated on PROD). |
| 2026-11-04 **PROD** | `7a962e51` (**cherry-pick** of `af3ed5aa` onto `926140ee`; `384d4eff` video gate still out) | 1 applied: `20261104100000_sim_pack_draft_version` | `/tmp/prod_deploy28.sh`; backup `/data/backups/prod-20261104T081352Z`; bundle `index-5khpi5IC.js`; audit clean; 29 published packs before and after; `gencheck.cjs` (read-only) and `studiosources.cjs` PASS. The live-during-review lifecycle was exercised on UAT only, to keep a test pack away from PROD candidates. |
| 2026-11-04 **PROD** | `926140ee` (**cherry-pick** of `fix/sim-generate-existing-topic` onto `d0571031`; `384d4eff` video gate still out) | none | `/tmp/prod_deploy27.sh`; backup `/data/backups/prod-20261104T074916Z`; bundle `index-HsoizqBa.js`; audit clean; router patch intact. `gencheck.cjs` on PROD (read-only, no REDRAFT): all PASS, no [QA] rows left. |
| 2026-11-04 **PROD** | `d0571031` (**cherry-pick** of the fix onto `eb0f51b1`, deliberately not a merge of `main`) | none | `/tmp/prod_deploy26.sh`; backup `/data/backups/prod-20261104T071702Z`; bundle `index-DHQ9ViaA.js`; audit clean; 3 frontend files only. `384d4eff` (whole-video gate) stays out of PROD until its gateway, key and config row are in place, so the next merge of `main` into the release branch brings it. `studiosources.cjs` on PROD PASS (Prospect Research: 5 citations named, no ids). |
| 2026-11-04 **PROD** | `eb0f51b1` (merge of UAT `05763fea`) | none | `/tmp/prod_deploy25.sh`; backup `/data/backups/prod-20261104T054640Z`; bundle `index-j0sTxMWY.js`; audit clean. `robosttcheck.cjs` with `DEAF_LEVEL=1` en PASS (peak 0, captured live); normal en/hi/ta PASS with captions, meter, language kept, diagnostics stored. **Still to confirm with a real microphone** (`micdiag.sh`). |
| 2026-11-03 **PROD** | `da505fe3` (merge of UAT `08e206fa`) | none | `/tmp/prod_deploy24.sh`; backup `/data/backups/prod-20261103T183144Z`; bundle `index-fE4iCUMN.js`; audit clean; router patch intact. `admin-email-login` wrong password → 401; Modules tab with the PROD admin session (`~/banking-checks/adminmodules_jwt.cjs`): 0 failed requests, 0 console errors. |
| 2026-11-03 **PROD** | `f2c471f0` (merge of UAT `edaca3fe` into `release/prod-v1.1`) | none (Sarvam `robo_voice` row + WebSocket infra applied first, backups on the VM) | `/tmp/prod_deploy23.sh`; backup `/data/backups/prod-20261103T181020Z`; bundle `index-Du5ATgeP.js`; audit clean; router patch survived the deploy (fixups copy). **Verified on PROD:** `sttstream.cjs` 3/3, final 0.44–0.52 s; `robosttcheck.cjs` en/hi/ta 18/18 PASS via live STT — stt 0.41–0.49 s, think 1.85–2.07 s, voice 0.005–0.35 s after the reply; TTS te/kn/ml/bn/gu/pa/or provider=sarvam 1.4–1.8 s, match 1.0; as-IN elevenlabs 3.7 s. |
| 2026-11-03 **PROD** | `8f843031` (merges of UAT `b0c5d985`→`ef72d552`, `fff52540`→`8f843031` into `release/prod-v1.1`) | none | `/tmp/prod_deploy21.sh`, `/tmp/prod_deploy22.sh`; backups `/data/backups/prod-20261103T164238Z`, `…164709Z`; pack tables `/tmp/sim_packs_prod_20261103T164401Z.dump` on the VM; audit clean. Backfill (4 rounds): **5 of 8 published with an Excel task** — Apex Infra, Apex Logistics, Debt Consolidation, Quantitative Risk Model (e^x vs Maclaurin), Wealth RM Sales Mindset (₹5 Cr allocation 50/35/10/5). **Not added (left exactly as they were, still published):** Home Loan Sanction/NPA and Wealth RM Advisory/HNI (model: nothing to calculate on PROD's text), Evaluating Credit Readiness (PROD's pack states no interest expense — model invented one, refused). Trainers can retry them from Studio (Tasks → Generate Excel workbook task) or set the workbook to Always. `wbvisible.cjs` on PROD 9/9 PASS. Published packs 27 before and after. |
| 2026-11-03 **PROD** | `d257dde3` (merge of UAT `67af5569` into `release/prod-v1.1`, in place) | none | `/tmp/prod_deploy20.sh`. Backup `/data/backups/prod-20261103T145852Z`; bundle `index-CQSXiL_2.js`; 114 functions; npm ci ran; audit clean. Deployed-function probe: en 0.93, hi 0.97, te 1.0, **or 0.95** (v3, 9 s), bn 1.0; amounts spoken correctly in en/hi/ta. `robosttcheck.cjs` on PROD: en/hi/ta 18/18 PASS (male persona Alex Chen: male face, masculine Hindi, mouth peak 0.60–0.65, 30 shapes); stt 1.6–2.9 s, think 1.7–2.0 s, first audio 2.1–2.4 s. |
| 2026-11-03 **PROD** | `7a0ea469` (merge of UAT `080ceff0` into `release/prod-v1.1`, in place) | 1 applied: `20261103140000_topic_progress_catalogue_refs` | `/tmp/prod_deploy19.sh`. Backup `/data/backups/prod-20261103T123717Z`; bundle `index-ClO9Teof.js`; 114 functions; audit clean; 3 triggers present. `robosttcheck.cjs` on PROD (Edge UA, recorded speech): en/hi/ta 15/15 PASS; stt 1.6–1.9 s, think ~1.6 s, first audio ~1.9–2.2 s. Next latency step: streaming STT (Deepgram live) to cut the ~1.7 s transcription. |
| 2026-11-03 **PROD** | `36b0ffd7` (merge of UAT `fbcd97e5` into `release/prod-v1.1`, in place) | none - no migration new since `c61cbf8f` | `/tmp/prod_deploy18.sh`. Backup `/data/backups/prod-20261103T113500Z`; bundle `index-BBaXZVYO.js`; audit clean. Real Chrome on PROD: `phase3check.cjs` 7/7, `gesturecheck.cjs` 10/10. |
| 2026-11-03 **PROD** | `c61cbf8f` (merge of UAT `dcdd9dd0` into `release/prod-v1.1`, in place) | none - no migration new since `56ef107e` | `/tmp/prod_deploy17.sh`. Backup `/data/backups/prod-20261103T104315Z`; bundle `index-DrJPf1hS.js`; 114 functions; audit clean. `gesturecheck.cjs` on PROD in real Chrome: 10/10 PASS. |
| 2026-11-03 **PROD** | `56ef107e` (merge of UAT `de8445a0` into `release/prod-v1.1`, in place) | 1 applied: `20261103120000_sim_scratch_workbooks` (rehearsed in BEGIN/ROLLBACK first) | `/tmp/prod_deploy16.sh`. Backup `/data/backups/prod-20261103T073413Z`; bundle `index-COkFLqto.js`; 114 functions; audit clean. `phase1check.cjs` on PROD with UI: 14/14 PASS (AI task from the ₹5,000 crore / 11% / 3-year bond scenario, typed numbers fail, formulas pass, scratch saves on both routes and in the browser, Studio regenerate 200). |
| 2026-11-03 **PROD** | `85c0d5d7` (merge of UAT `2def21bc` into `release/prod-v1.1`, in place) | none - no migration new since `baddedb6` | `/tmp/prod_deploy15.sh`. Backup `/data/backups/prod-20261103T062846Z`; bundle `index-B9v-MSNH.js` (frontend unchanged); 114 functions; audit clean. `simnotescheck.cjs` on PROD: 200, 7 facts (4 citing the notes), approval 200, test pack deleted. |
| 2026-11-03 **PROD** | `baddedb6` (merge of UAT `bc6994d8` into `release/prod-v1.1`, in place) | 1 applied: `20261103100000_plan_mapping_pending_signin` | `/tmp/prod_deploy14.sh` (deploy13 + migration step). Backup `/data/backups/prod-20261103T062058Z`; bundle `index-B9v-MSNH.js`; 114 functions; audit clean. `planmapcheck.cjs` on PROD: 1,689 not-signed-in candidates listed, UI assign wrote plan+expiry+audit, candidate restored: PASS. |
| 2026-11-03 **PROD** | `89dc6cb4` (merge of UAT `4a4f139e` into `release/prod-v1.1`, in place) | none - no migration new since `b7eefe24` | `/tmp/prod_deploy13.sh` = deploy12 + **`npm ci`** step (new deps). Backup `/data/backups/prod-20261103T043037Z`; bundle `index-CdJDheRr.js`; 114 functions; bundle audit clean. `workbookcheck.cjs` on PROD (`HOST=ubuntu@130.210.28.66 KEY="-i ~/.ssh/pl_prod_banking" BASE=https://lms.pluginlive.com APP=/opt/banking/app/.env DB=banking_prod STORE=sb-lms-auth-token UI=1`): 15/15 PASS incl. browser; the persona itself set the workbook task in a text turn. |
| 2026-11-02 **PROD** | `b7eefe24` (merge of UAT `a34ec0e2` into `release/prod-v1.1`, in place) | none | Backup `/data/backups/prod-20261102T173525Z`; bundle `index-Bt1HXx6U.js`; 114 functions; bundle audit clean. **Banking PROD no longer uses the UAT gateway:** `ai-content`, `bulk-export-worker`, `simulation` and the new `simulation-turn` rows point at `ai-gateway.prod.pluginlive.com` with the new PROD key `banking-app-prod` (PROD gateway policy 44 → 47 tasks: `pl/sim-persona-turn`, `pl/banking-topic-content`, `pl/banking-curriculum`; policy backup on the builder `policy-backups/tasks-20261102T172240Z.json`; config-table backup `/tmp/llm_provider_configs-banking_prod-20261102T173509Z.sql` on the VM). **Verified live on PROD:** gateway from the VM — persona task ~1.1–1.4 s, forced fallback → gemini-2.5-flash, topic-content / curriculum / gemini-2.5-flash all 200; TTS realtime **ElevenLabs ~314 ms**; `transcribe-audio` → **deepgram** ~2.4 s; a real persona turn (admin test account) **1.8 s**, usage log `pl/sim-persona-turn` ~1.75 s (the previous PROD turn: gemini-2.5-flash via the UAT gateway, 3.0 s); Robo page loads with 0 page errors. |
| 2026-11-02 **PROD** | `e6572408` (merge of UAT `ba1eff32` into `release/prod-v1.1`, in place) | none - no migration new since `eb1f5e3b` | Backup `/data/backups/prod-20261102T115445Z`; bundle `index-amppZiAu.js`; 114 functions synced; bundle audit clean. **Verified live on the exact failing lookup:** searching *Drashti Vanzara* by **name, email and mobile now each return 1 row** (email returned 0 before), and the Email column renders. |
| 2026-11-02 **PROD** | `eb1f5e3b` (merge of UAT `8fbf08ba` into `release/prod-v1.1`, in place) | none - no migration new since `250c6295` | Backup `/data/backups/prod-20261102T105331Z`; bundle `index-1vF76HlN.js`; 114 functions synced; bundle audit clean. **Verified live on the exact failing case:** *Drashti Vanzara* now saves (*Profile updated successfully*) where the screenshot showed the uuid error; Komal Lodha's roster shows **6 Edit** buttons with read-only *Bank of America - Gift city*, and a trainer save succeeds. 0 page errors, 0 API >=400; the candidate rows were re-read afterwards and email/mobile/college/mapping/status are unchanged (the verification saved the form unaltered). |
| 2026-11-02 **PROD** | `250c6295` (merge of UAT `fcc61598` into `release/prod-v1.1`, in place) | none - no migration new since `fa45ce6c` | Backup `/data/backups/prod-20261102T102217Z`; bundle `index-C6ob4CbE.js`; 114 functions synced; bundle audit clean. **Verified live on PROD:** the same two query-only topics now return `create → 200, eligibleTotal 2` and a genuinely filled topic still returns **422**; both probe jobs cancelled, 0 jobs left behind, **0 YouTube searches spent**. **Open, and the real blocker for the backfill:** filling the 442 affected topics costs ~2,210 searches at `per_discovery_search_cap` 5 against a `daily_search_cap` of **100/day** (~22 days). Raising the cap is a cost decision for the owner; nothing is spent automatically - an admin or trainer still has to press the per-module button, which quotes the estimate first. |
| 2026-11-02 **PROD** | `fa45ce6c` (merge of UAT `f0f04f64` into `release/prod-v1.1`, in place) | 1 applied: `20261102100000_notification_event_outbox` | Backup `/data/backups/prod-20261102T094232Z`; bundle `index-Dg2ctKr2.js`; 114 functions synced (the new `send-event-notification`); bundle audit clean. Migration **rehearsed in `BEGIN...ROLLBACK` on live `banking_prod`** first (grant queues one row with the module title, claim takes it, second claim returns 0). **Verified live on PROD:** All Users shows **1834** = profiles + never-signed-in students (exact DB match); searching *Ishaan Nair* (trainer-created, no profile) returns him badged **Invited - not signed in** with the status switch disabled and Inst / Corp *Thiagarajar School of Management*; **Komal Lodha's** onboard dialog now shows a read-only **Bank of America - Gift city** and states *"This candidate joins Bank of America - Gift city on the advanced plan"*, and her roster reads **Bank of America - Gift city** with *College: Yes Securities* as secondary text instead of the organisation; the Queued-event-notifications panel renders. 0 page errors, 0 API >=400. **Note:** the plan inheritance applies to **new** candidates; existing ones are moved with *Institute Defaults -> Apply to mapped candidates*. The notification triggers start recording from this deploy - module assignment changes now email the candidate. |
| 2026-11-02 **PROD** | `53540b4f` (merge of UAT `dca37a1d` into `release/prod-v1.1`, in place) | 1 applied: `20261102090000_institute_default_plan_apply` | Same main -> UAT -> release-branch path. Backup `/data/backups/prod-20261102T082216Z`; bundle `index-DVF2b8JQ.js`; bundle audit clean. Migration **rehearsed in `BEGIN...ROLLBACK` on live `banking_prod` first**: Edubridge 8 candidates -> 5 profiles + 8 students, Thiagarajar 1001 -> 2 profiles + 1000 students, **0** staff profiles touched. **Verified live on PROD:** Admin -> Candidate Plan Mapping -> Institute Defaults shows **12** *Apply to mapped candidates* buttons with real counts (AQM 2 mapped / all on plan, Bank of America 2/1 off, demo quality 2/2, demo test quality 13/8, Edubridge 8/7), validity defaults to 12 months, the confirm dialog reads *"2 candidate(s) are mapped to AQM Technologies Pvt Ltd. All of them already hold Advanced..."*; a trainer sees **9** modules with **9** *Add Videos with AI* buttons and the 5-region dialog, and browsing created **no** `video_bulk_jobs` row and spent **0** YouTube searches (the one `video-bulk-jobs` request is the Module Content Builder's `action: "latest"` restore). 0 page errors, 0 API >=400. **Operational note:** on PROD **Thiagarajar School of Management** has 1001 mapped candidates, all off its `advanced` default - one click would move 1000 candidates onto Advanced. The confirmation dialog now states that before anything is written. |
| 2026-11-02 **PROD** | `c04b2fad` (merge of UAT `f8a326fe` into `release/prod-v1.1`, in place) | none - frontend only, no migration new since `b27e7f17` | Backup `/data/backups/prod-20261102T071245Z`; bundle `index-BgebRXsj.js`; bundle audit clean. **Verified live on PROD:** Continue learning lands on `/journey/student/tech?tab=modules&module=4332ee62-...` with journey chrome, 0 page errors; Map trainers search **26 -> 8** rows on "edubridge", counter *"1 selected - showing 8 of 26"*, no-match message shown. Post-deploy checks: admin `/admin?tab=modules` + `/admin/dashboard`, candidate `/journey/student/tech` + `/candidate/home` - 0 page errors, 0 API >=400. |
| 2026-11-02 **PROD** | `b27e7f17` (merge of UAT `eb2c162b` into `release/prod-v1.1`, in place) | none - frontend only, no migration new since `2fdf5a32` | Backup `/data/backups/prod-20261102T060009Z`; bundle `index-C9pak2d6.js`; bundle audit clean. **Verified live on PROD:** *Komal Lodha* (typed "Yes Securities", **not mapped**) now sees an empty read-only field with the not-mapped hint instead of her own typed text; *Reema Prakash* (typed "DSMC", mapped to Edubridge) sees **"Edubridge Learning Pvt. Ltd"**, read-only. Label reads **Inst / Corp** on both. Post-deploy checks: admin `/admin?tab=modules` + `/admin/dashboard`, candidate `/journey/student/tech` + `/candidate/home` - 0 page errors, 0 API >=400. **Follow-up for the owner:** the 2 unmapped PROD trainers need mapping by hand in Admin -> Institute / Corporate Master; until then their module and student scope stays empty. |
| 2026-11-01 **PROD** | `2fdf5a32` (merge of UAT `e487695f` into `release/prod-v1.1`, in place) | none - frontend only, no migration new since `545e1c9f` | Fourth PROD deploy of the day, same main -> UAT -> release-branch path. Backup `/data/backups/prod-20261101T083916Z`; bundle `index-BBTRkaCD.js`; bundle audit clean. **Verified live on the PROD Admin -> Modules tab:** per-module **"Add Videos with AI (10) / (1) / (2)"** buttons render with real outstanding counts (cross-checked against `banking_prod`: 13 modules have 10 topics missing videos, 3 have 1, 2 have 2), a complete module's button is **disabled**, 10 overflow **More actions** menus each holding Curriculum + AI Generated Videos + AI Simulations, the page-level **Bulk Add Videos with AI** still present, 0 page errors, 0 API >=400. Post-deploy checks: admin `/admin?tab=modules` + `/admin/dashboard`, candidate `/journey/student/tech` + `/candidate/home` - all clean. |
| 2026-11-01 **PROD** | `545e1c9f` (merge of UAT `87fe9412` into `release/prod-v1.1`, in place) | none - frontend only, no migration new since `8dfc6ca6` | Third PROD deploy of the day, same main -> UAT -> release-branch path. Backup `/data/backups/prod-20261101T065933Z`; bundle `index-Lt5xGDgu.js`; bundle audit clean. **Verified live:** affected admin `63cab6d6` **6 -> 28 Module Groups** (exactly the prediction from the grant rows: 29 grants, 23 self-granted, one group a draft); control admin `db051318` **unchanged at 23**; candidate `b15a9cf9` holding **14 self-granted groups still sees 0**, so self-enrolment is still refused for non-staff. Post-deploy checks: admin `/admin?tab=modules` + `/admin/dashboard`, candidate `/journey/student/tech` + `/candidate/home` - 0 page errors, 0 API >=400. |

`20260810100000` needed **no fixup** — it is `ALTER COLUMN … SET DEFAULT` plus a distinct-union
`UPDATE`, so it is naturally idempotent. Effect on UAT: per-admin `allowed_tabs` went 56 → 58 and
15 → 54 rows, and every row now carries `subscriptions`, `rbac-reports` and
`admin-journey-payment-verification`.

**On UAT, the frontend build is only step 3 of 4.** Since the self-hosted move, a pull that brings
new migrations or edge functions needs those applied too, or the new UI calls tables/functions that
do not exist yet:

```bash
# 1. preserve the self-hosted patches across the pull. As of 2026-08-12 there are FOUR files,
#    not two -- see "Local patches carried on the UAT checkout" below. `git stash push` with an
#    incomplete list silently drops the omitted patch on the next pull.
git stash push -- .env src/lib/adminErrorLogger.ts \
  src/components/pil-admin/LearningPathsManager.tsx src/hooks/useLearningPaths.ts \
  && git merge --ff-only origin/main && git stash pop
# 2. any NEW migration -> add an idempotent copy in ~/banking-sb/fixups/ and apply just that file,
#    then re-run sql/03_grants.sql and SIGUSR1 banking-sb-rest to reload PostgREST's schema cache.
#    Do NOT re-run the whole replay: it would re-execute data backfills against real data.
# 3. ~/banking-sb/sync-functions.sh          # edge functions + fixup overlay
# 4. npm install && npx vite build           # frontend
```

If that `git pull` 403s, the org GitHub token has expired — see `Infrastructure/github-access.md` (the checkout's `origin` URL carries its own token, so the credential store alone is not enough).

### Local patches carried on the UAT checkout

These live **only** on the UAT box as uncommitted working-tree changes. `git status` is the
inventory; every one is marked with a comment naming the reason.

| File | Why | Drop when |
|---|---|---|
| `.env` | self-hosted backend URL + locally-signed keys | never (UAT-specific) |
| `src/lib/adminErrorLogger.ts` | hardcoded hosted URL broke the fetch-interceptor matchers | upstream derives it from env |
| `src/components/pil-admin/LearningPathsManager.tsx` | upstream `2e0fdfb` deletes the learning path on save | upstream fixes the remap |
| `src/hooks/useLearningPaths.ts` | same remap, read side | upstream fixes the remap |

`package-lock.json` also shows modified after an install; that one is disposable
(`git checkout -- package-lock.json`).

### `ELEVENLABS_API_KEY` — SET on UAT since 2026-08-12; AI coach speaks in real voices

`~/banking-sb/functions-secrets.env` (mode `600`) now holds `ELEVENLABS_API_KEY`. It is the **first
and only** third-party secret populated on this stack; the other 13 are still absent.

**`env_file` is read at container create, so `docker restart` does NOT pick up a new secret.** Use:

```bash
cd ~/banking-sb && docker compose up -d functions   # recreates the container
docker exec banking-sb-functions sh -c 'echo $ELEVENLABS_API_KEY' | cut -c1-7   # verify, masked
```

Verified end to end with the exact payload `ttsClient.ts` sends
(`{text, language: lang.code, voiceId: lang.voiceId}`): **15/15 languages return real MP3**
(`ID3` header, ~30–50 KB for a short line, 225 KB for a paragraph), each with its own voice from
`src/lib/indianLanguages.ts`. Every voice id in that file is valid on this account. Distinct
sha256 per request — no caching artefacts.

No frontend rebuild is needed for this: the key is server-side only.

**Cost note:** ElevenLabs bills per character, so every spoken AI-coach reply now draws credits.
Before this key existed the function returned `503 {"error": "ElevenLabs is not connected to this
project"}` and `ttsClient.ts` fell back to `window.speechSynthesis` — that fallback is still the
behaviour if the key is removed or the account runs out of credits, so the feature fails soft.

- **gzip (since 2026-10-08) lives in the banking server block, not global `nginx.conf`** — the global config only gzips `text/html` and never proxied responses, so `/sb/rest` JSON and the JS bundle went out raw. Now: `gzip_proxied any` + JSON/JS/CSS/SVG types, and `gzip off` in `/sb/functions/` (SSE streams must not be buffered). Effect on the candidate Modules tab: API 4.9 MB → 1.1 MB on the wire, main bundle 4.57 MB → 1.30 MB. Backup: `/etc/nginx/sites-available/banking-react.conf.bak-20261008*`.
- **Known slow spot (open):** the Modules tab downloads every module's full topic content (`admin_module_topics` + `topics`, `select=*`, ~4.5 MB raw) because `ModuleDetailView` reads content from the same `useAdminModules` catalog; and `topics` takes ~1.2 s server-side because the RLS policy calls `module_visible_to()` per row (735 rows). Fix = list-columns-only catalog + lazy per-module content, and a set-based RLS check; needs an RLS dry run.
- nginx (`/etc/nginx/sites-enabled/banking-react.conf`) serves `dist/` as static files directly — no service/container restart needed, nginx picks up the new build immediately. Because there is no container swap, a failed build leaves a **half-updated live site** — back `dist/` up before building.
- `.env` holds the backend URL + anon key; `VITE_*` vars are baked in at build time. **On UAT these
  now point at `https://banking.uat.pluginlive.com/sb` and the keys are signed with the self-hosted
  stack's `JWT_SECRET`, not the hosted project's** — the two sets are not interchangeable.

### `--legacy-peer-deps` — NO LONGER NEEDED (as of 2026-08-09)

Upstream repinned `date-fns` from `^4.4.0` to `3.6.0`, which satisfies
`react-day-picker@8.10.1`'s `^2||^3` peer range. Plain `npm install` now succeeds; verified on the
UAT box at commit `6c0429b`. Keep the note below for context on older checkouts.

### (historical) `--legacy-peer-deps` was mandatory (2026-08-04 → 2026-08-09)

Plain `npm install` **and** `npm ci` both fail with `ERESOLVE`: `react-day-picker@8.10.1` declares `peer date-fns@"^2.28.0 || ^3.0.0"` but the repo pins `date-fns@4.4.0`. This is stale peer metadata in `react-day-picker`, not a real incompatibility. Use `npm ci --legacy-peer-deps` — `ci` keeps the install lockfile-exact, `--legacy-peer-deps` just skips the peer check.

### The repo now ships a tracked `.env.local` — check it before every build

As of the 2026-08-04 pull, `.env.local` and `.env.example` are **committed to the repo** (`.gitignore` has no env entries), left over from a Lovable/vly scaffold. `.env.local` contains dead Convex vars (`VITE_CONVEX_URL`, `CONVEX_DEPLOYMENT="dev:quaint-gecko-803"`) plus `VITE_VLY_APP_ID` / `VITE_VLY_MONITORING_URL`.

**Vite loads `.env.local` at higher priority than `.env`.** Today this is harmless because `.env.local` defines no `VITE_SUPABASE_*` keys, so the Supabase config in `.env` still wins — but it is a live landmine: if anyone ever commits a `VITE_SUPABASE_*` value into `.env.local`, it will **silently override the UAT `.env` and repoint the built bundle at another backend**, with no build error. Diff `.env.local` after every pull.

The app is still entirely Supabase — 229 source files reference Supabase, zero reference Convex, there is no `convex/` directory and no `convex` dependency. The Convex vars are dead weight, not a migration in progress.

### Verifying a build before you walk away

`dist/` is live the instant it's written, so verify in place:

```bash
# 1. Correct backend baked in, no stray envs
cd ~/bankingjobreadiness/dist
# On UAT since 2026-08-07 this must be EMPTY — any hit means a stale, pre-migration
# build that would send UAT traffic back to the hosted project.
grep -rhoE 'https://[a-z0-9]+\.supabase\.co' . | sort | uniq -c        # expect NONE on UAT
grep -rhoE 'https://banking\.uat\.pluginlive\.com/sb' . | sort -u      # expect this instead
grep -rhoE '([a-z0-9-]+\.convex\.(cloud|site)|[a-z-]+\.dev\.pluginlive\.com)' . | sort -u   # expect empty

# 2. Site actually renders (SPA — a 200 on index.html proves nothing)
curl -s https://banking.uat.pluginlive.com/ | grep -o 'assets/index-[A-Za-z0-9_-]*\.js'   # must match dist/index.html
```

Then headless-load the page (`playwright-core` lives in `~/browser-mcp/node_modules`, browser at `/usr/bin/chromium-browser`) and expect **no `pageerror`** and a non-empty `#root`.

A `localhost:9999` string in the bundle is expected — it comes from vendor code (`undici`'s mock-agent and the `supabase-js` UMD build), not app code.

**Expected-noise gotcha:** on load you will see three Supabase REST calls to `/rest/v1/{assessments,profiles,modules}` report `net::ERR_ABORTED` in devtools. They are **not** failures — each returns HTTP 200 first and is then aborted by the app's own `AbortController`/React StrictMode cleanup. Log the `response` event, not just `requestfailed`, before chasing these.

## Upstream defects in the 2026-08-12 release (`bade695`)

Three separate problems shipped in these 9 commits. All were found during the deploy; one was
patched locally, two are reported and left as upstream's call.

### 1. `2e0fdfb` "Fix database schema errors" DELETES learning paths — patched locally

The commit remapped `learning_path_assignments` → `learning_paths` in four places. Assignments are
a **different entity**, and one of those places is the edit-save path:

```js
// upstream, LearningPathsManager.tsx handleSave()
await supabase.from("learning_paths").update({...}).eq("id", pathId);   // update the path
await supabase.from("learning_path_modules").delete().eq("path_id", pathId);
await supabase.from("learning_paths").delete().eq("id", pathId);        // ...then DELETE it
```

Editing and saving any learning path deletes it. It fails **silently**: there is no FK from
`learning_path_modules`, and neither that call nor the follow-up assignment insert checks `.error`,
so the code reaches `toast.success("Learning path updated")` with the row already gone. 11 real
learning paths on UAT were exposed to this, one admin click each.

Reverted on the UAT checkout in `LearningPathsManager.tsx` (2 spots) and `useLearningPaths.ts`
(2 spots), each marked `LOCAL PATCH (2026-08-12)`. `learning_path_assignments` exists here with
exactly the columns the code inserts (`path_id, college, department, degree`). **Drop the patch
once upstream fixes it.**

### 2. The same commit points 4 admin queries at columns that do not exist

Also part of `2e0fdfb`, but read-only, so it was **left as shipped**. It remaps `rbac_*` → `admin_*`
and `quiz_question_bank` → `assessment_questions`, and **23 of the selected columns do not exist**
on the new tables. Every column the *old* code selected does exist on the *old* tables, so this is a
regression against this schema, not a fix:

| Frontend now queries | Result | What it replaced |
|---|---|---|
| `admin_tab_permissions(id, role_code, menu_key, menu_label, actions, scope)` | **400** | `rbac_role_permissions` — **142 rows** |
| `admin_tab_permissions(id, user_id, menu_key, action, effect, reason, created_at)` | **400** | `rbac_user_permission_exceptions` — 0 rows |
| `admin_audit_log(id, actor_name, action, entity_type, entity_id, reason, occurred_at)` | **400** | `rbac_audit_log` — 2 rows |
| `admin_audit_log(id, user_id, tenant_name, menu_key, …)` | **400** | `rbac_menu_access_log` — 0 rows |

`admin_tab_permissions` really has `(user_id, allowed_tabs, updated_by, updated_at, created_at, role)`;
`admin_audit_log` has `(id, actor_user_id, action, target_user_ids, details, created_at)`.

Visible effect: **Admin → RBAC & Reports → Permission Matrix renders empty** (the header counts come
from `profiles`/`user_roles`, which still work). `rowsOrEmpty()` swallows the error into `[]`, so
there is no crash and no toast — only a `console.warn` and a 400 in the nginx log. `QuestionBankViewer`
is hit the same way via the non-existent `assessment_questions.metadata`.

These four 400s are the **only** non-2xx `/sb/` responses in a full authenticated admin walkthrough.
Expect them until upstream fixes the mapping; don't chase them as a stack problem.

### 3. `bade695` "Update MCP function bundle" cannot run anywhere — pinned via fixup

Upstream replaced the 174-line inlined `supabase/functions/mcp/index.ts` with an 8-line stub whose
entry import is a **Windows absolute path** passed as an `npm:` specifier:

```ts
import mcp from "npm:C:\\Users\\Prakash\\OneDrive\\Documents\\Default Project\\bankingjobreadiness\\src\\lib\\mcp\\index.ts";
```

The Lovable Vite plugin regenerated it on a Windows dev machine and baked in that machine's local
path. Proof it cannot resolve on any other host:

```
$ docker exec banking-sb-functions edge-runtime bundle --entrypoint .../mcp/index.ts
Error: failed to create the graph
Caused by: npm package 'C:\Users\Prakash\...\index.ts' does not exist.
```

**But this file is a build artifact, not source.** `vite.config.ts` loads `mcpPlugin()` from
`@lovable.dev/mcp-js/stacks/supabase/vite`, which **regenerates
`supabase/functions/mcp/index.ts` on every `npm run build`** from `src/lib/mcp/index.ts`, baking
`projectRef` in from `VITE_SUPABASE_PROJECT_ID`. Two consequences:

* Our own build **overwrites** the Windows stub with a correct inlined bundle, so the committed
  breakage never reaches the stack — *provided you build before syncing functions*. The documented
  4-step order (functions at 3, frontend at 4) is backwards for this one file; run
  `sync-functions.sh` again after the build, or accept the fixup below as the thing that ships.
* That file showing as `modified` in `git status` after a build is **normal**, not a hand patch.
  Do not add it to the stash list.

`~/banking-sb/function-fixups/mcp/index.ts` pins a known-good bundle and wins over both versions.
Note the general hazard: `function-fixups/` entries are *whole files*, so a fixup that outlives its
reason silently reverts upstream work on the next `sync-functions.sh`. Diff each fixup against the
repo after a pull that touches it.

### `edge-runtime bundle` is the side-effect-free way to check all functions

Better than probing endpoints, which can fire real work (`seed-admin-user` resets the admin
password; MSG91/Twilio send real messages). `bundle` builds the full module graph without executing
anything, and it is what caught defect 3:

```bash
docker exec banking-sb-functions sh -c '
for d in /home/deno/functions/*/; do
  edge-runtime bundle --entrypoint "$d/index.ts" --output /tmp/b.eszip -q >/tmp/err 2>&1 \
    || { echo "FAIL: $(basename $d)"; tail -3 /tmp/err; }
done'
```
83/83 resolve as of 2026-08-12. Note `OPTIONS` is **not** a boot probe — the dispatcher
short-circuits it before spawning a worker.

## `mcp` is broken on the self-hosted stack (not fixable in the app)

Independent of the bundle regression above, the `mcp` function cannot serve on this stack.

`@lovable.dev/mcp-js` rejects a non-https `auth.issuer` at module init. The fixup derived it from
`Deno.env.get("SUPABASE_URL")`, which inside `banking-sb-functions` is the **internal** origin
`http://gateway:80` — so every call died with `500 function worker failed`
(`auth.issuer must use https://`). This had been broken since the migration; earlier "all functions
boot clean" checks did not catch it because a resolvable module graph is not a working function.

Repointed to the public origin (`SUPABASE_PUBLIC_URL`, defaulting to
`https://banking.uat.pluginlive.com/sb`). The worker crash is gone, but it now returns a clean
`500 {"error":"oauth configuration error"}`, because **self-hosted GoTrue serves no OAuth discovery
document** — both `/.well-known/oauth-authorization-server` and `/.well-known/openid-configuration`
404, and our GoTrue mints tokens with **no `iss` claim** at all (`GOTRUE_JWT_ISSUER` unset). Hosted
Supabase provides those endpoints; that is the gap.

Fixing it means serving a discovery document at that well-known path (e.g. a static JSON via nginx)
— a deliberate change, not a redeploy step. The app UI does not use `mcp`; nothing else is affected.

## Backend (Supabase) — separate deploy step, not covered by the frontend build

`supabase/functions/*` (Edge Functions, Deno) and `supabase/migrations/*` (SQL) live in the same repo but are **not** deployed by `npm run build`.

> **On UAT this is no longer a Supabase-CLI step.** Since 2026-08-07, functions deploy with
> `~/banking-sb/sync-functions.sh` (rsync + fixup overlay + restart the edge runtime), and all
> **119** migrations are applied to `banking_uat` via `~/banking-sb/replay-migrations.sh`. The
> drift described below is **resolved on UAT** and applies only to the hosted project, which still
> backs PROD. See `Infrastructure/banking-postgres-migration.md`.

**The frontend deploy and the Supabase deploy have drifted apart — treat the backend as a separate, explicit step.** As of 2026-08-04 the UAT checkout carries **81 edge functions and 118 migrations**. A fresh `npm run build` ships UI that calls tables and functions which do not exist in the Supabase project. If a newly-deployed screen 404s or errors on a `/functions/v1/...` call, this drift is the first thing to check — not the frontend build.

### Half the migrations have NEVER been applied — split by who authored them (verified 2026-08-04)

**Scope: the hosted project only (which now backs PROD). On UAT all 119 are applied.**

The 118 migrations fall into two groups, and **only one group is live on hosted**:

| Filename style | Author | Count | Applied to Supabase? |
|---|---|---|---|
| `<ts>_<uuid>.sql` (e.g. `20260727022209_774a0969-…`) | Lovable editor | 57 | **Yes** — Lovable applies these automatically when created |
| `<ts>_<description>.sql` (e.g. `20260728000000_module_prerequisites_…`) | hand-written by a developer | 61 | **No — never** |

Nobody has ever run `supabase db push` from this box, so every hand-written migration from **`20260630073000_llm_provider_configs.sql` (2026-06-30) through `20260801000000_interview_proctoring_settings.sql` (2026-08-01)** exists only in git. The date is *not* the discriminator — a Lovable migration from 2026-07-27 is live while a hand-written one from 2026-07-10 is not.

Verified by probing PostgREST with the anon key (a missing table returns `404 PGRST205`, an RLS-blocked one returns `200 []`) — 8/8 sampled hand-written tables missing, 6/6 sampled Lovable tables present:

```bash
KEY=$(grep '^VITE_SUPABASE_PUBLISHABLE_KEY=' ~/bankingjobreadiness/.env | cut -d= -f2- | tr -d '"')
curl -s "https://kbwjokmmzkgjwiqelrdc.supabase.co/rest/v1/<table>?select=*&limit=1" \
  -H "apikey: $KEY" -H "Authorization: Bearer $KEY"
```

Confirmed **missing**: `students`, `payment_requests`, `ai_practice_sessions`, `rbac_role_permissions`, `ai_coach_threads`, `module_group_assignments`, `admin_modules`, `module_prerequisites`, `module_live_sessions`, `live_session_rsvps`, `student_module_topic_progress`, `module_analytics`, `trainer_module_assignments`, and the column `interview_sessions.proctoring_settings` (`42703`).

Confirmed **present**: `agent_threads`, `domains`, `module_taxonomy_history`, `institutes`, `coding_submissions`, `module_trainers`, `assessments`, `profiles`, `modules`.

**Consequence:** any feature delivered by a hand-written migration — payments/journey access, admin RBAC entitlement reports, AI coach threads, tech AI-practice sessions, domain/module group visibility, module prerequisites, live sessions, trainer assignments, AI-interview proctoring settings — is **dead on UAT** no matter how many times the frontend is rebuilt. Applying them needs the Supabase CLI (not installed on the box) plus project credentials, and should be reviewed first: several are `resync`/`seed`/`backfill` scripts that mutate data, and `20260728150000_fix_security_vulnerabilities.sql` changes RLS.

**Resolved:** the `bulk-create-users` "Not authorized" bug (service-role client calling `rpc("has_role")`, which lives in the locked-down `private` schema and is executable only by `authenticated`) was previously carried as an uncommitted local patch on the UAT box. It has since **landed upstream** — `supabase/functions/bulk-create-users/index.ts` now authenticates the caller with an anon-key client and reads `user_roles` directly via the service-role client, matching `admin-confirm-candidates` / `bulk-export-enqueue` / `assessment-report`. No local patch to preserve across pulls anymore. It still needs to be *deployed* to Supabase per the drift note above.

## 2026-08-20 — redeployed to `4a67e19`

Advanced Banking UAT by 14 commits from `6119771` to `4a67e19`. Applied the one new migration,
`20260821000000_assessments_schema_cache_repair.sql`, which preserves the existing
`assessments.assigned_colleges` default and requests a PostgREST schema reload. PostgREST was then
fully restarted, the changed `generate-assessment-questions` edge function was synced, and the
frontend rebuilt with the self-hosted `/sb` configuration.

Verification: site and both REST/Auth API roots return 200; unauthenticated `seed-admin-user`
returns 401; all Banking stack containers are up; function logs contain no new boot/worker errors;
browser E2E passed landing, admin login, protected modules, and the authenticated admin console
with zero page errors, hosted-Supabase requests, or API errors. Snapshot:
`~/banking-predeploy-20260820T092104Z/`.

## 2026-08-20 (second run) — redeployed to `a79370c`

Advanced Banking UAT by 4 commits from `4a67e19` to `a79370c` (`6c46066` Sync remote mcp index
changes, `b5a3e13` Work in progress, `06213f7` Changes, `a79370c` Removed stale vite config file).
Clean fast-forward, **no new migrations**, so this was a function sync plus a frontend rebuild.

### The release is a near no-op, and its one real change is a type regression

The four commits look substantial per-commit (±171 lines in `supabase/functions/mcp/index.ts`, a
stray `vite.config.ts.timestamp-*.mjs` added then deleted), but they add and revert each other.
The **net** `git diff 4a67e19..a79370c` is three deleted lines in
`src/integrations/supabase/types.ts`: `assigned_colleges: string[]` removed from the `assessments`
`Row`/`Insert`/`Update` types.

That removal is wrong, and it directly contradicts the migration applied the day before:

* `banking_uat.public.assessments.assigned_colleges` **exists**, `ARRAY`, default `'{}'::text[]`
  — put there by `20260821000000_assessments_schema_cache_repair.sql`.
* PostgREST serves the column fine (`/rest/v1/assessments?select=id,title,assigned_colleges` → 200
  with `"assigned_colleges":[]`).
* The app reads and writes it in four places — `useAssessments.ts`, `AssessmentCreator.tsx`
  (`assigned_colleges: assignedColleges` on save) and `StudentAssessmentTaker.tsx`
  (`a.assigned_colleges.length === 0 || a.assigned_colleges.includes(studentCollege)`, i.e. the
  college-scoping rule for which assessments a student may see).

**It is inert for the deployed bundle** only because `npm run build` is plain `vite build` with no
`tsc` step — Vite strips types without checking them. So the shipped JS is unchanged. The cost is
that the generated types now lie about the schema: anyone running `tsc`, relying on IDE
type-checking, or regenerating from these types will be told a live column does not exist. If a
typecheck is ever added to the build, this breaks it. Fix belongs upstream (regenerate types
against the current DB), not on the box.

### Local patches on the UAT checkout survived the pull — re-verify after every deploy

The UAT checkout carries four **uncommitted** local patches. The pull was done as
`git stash push -- src/ supabase/ package-lock.json` → `git merge --ff-only origin/main` →
`git stash pop`, which kept all four:

| File | Patch |
|---|---|
| `src/components/pil-admin/LearningPathsManager.tsx` | edit-save deletes `learning_path_assignments`, **not** `learning_paths` |
| `src/hooks/useLearningPaths.ts` | assignments read points at `learning_path_assignments` |
| `src/lib/adminErrorLogger.ts` | `SUPABASE_URL` from `import.meta.env.VITE_SUPABASE_URL`, not the hosted project |
| `supabase/functions/mcp/index.ts` | `projectRef = "banking-uat-selfhosted"` |

**Upstream still has not fixed the learning-path data-loss bug** (`2e0fdfb`), so the patch is still
load-bearing: without it, editing and saving any learning path deletes it while the UI reports
success. Verified in the *built bundle*, not just the source — the only
`from("learning_paths").delete()` in `dist/` is the explicit "Learning path deleted" button; the
edit-save path emits `from("learning_path_modules").delete()...from("learning_path_assignments").delete()`.
`learning_paths` still holds its 11 rows.

### Verification

Site 200; `/sb/rest/v1`, `/sb/auth/v1/settings`, `/sb/storage/v1/bucket` all 200; unauthenticated
`seed-admin-user` → 401; 83 edge functions synced with 3 fixups (`live-session-rsvp`, `main`,
`mcp`), dispatcher intact, zero boot errors; all 7 stack containers up.

* **AI coach** — 200, first byte **51 ms**, streamed SSE chunks from real `gemini-2.5-flash`
  (not the built-in fallback). Both earlier fixes still hold: the `llm_provider_configs` gemini key
  and `proxy_buffering off` in nginx.
* **TTS** — 200, `provider: elevenlabs`, `mimeType: audio/mpeg`, 28,465 bytes of real MP3 (`ID3`).
* **Payments RPC** — `submit_payment_request` resolves in the PostgREST schema cache and its
  ownership check fires (`42501 Not allowed to submit payment for this student` for a bogus
  student). `payment_requests` still 0 rows — the probe wrote nothing.
* **Browser E2E** — 6 anonymous routes and the authenticated admin console (User Management,
  Institutes, Subscriptions): **0 page errors, 0 hosted `*.supabase.co` requests, 0 `/sb` 4xx/5xx**.
* **Unit tests** — 291 passed / 10 failed (301). Identical at the previous commit `4a67e19`
  (run in a throwaway worktree), so this release adds **no** test regressions.
* **Data** — 121 public tables, 62 profiles, 62 auth users, 13 assessments, 11 learning paths.

Backups: `~/banking-sb/banking_uat_predeploy_20260820T113939Z.dump`,
`~/banking-sb/functions-predeploy-20260820T113939Z.tar.gz`,
`~/bankingjobreadiness/dist.bak-predeploy-20260820T113939Z/`, `.env.bak-predeploy-20260820T113939Z`.

## 2026-08-21 — candidate OTP login policy fix (`2a2a477`)

Candidate `9820065335` appeared correctly in the admin candidate list but candidate login returned
"Account not found". The data was not missing: `profiles.user_id` matched the confirmed
`auth.users.id`, the profile was active/approved, and the auth email was the expected
`9820065335@bankready.app`.

The actual defect was the demo OTP password contract in `Login.tsx`. It generated
`otp_<mobile>_1234`, while self-hosted GoTrue requires at least one lowercase letter, uppercase
letter and digit. GoTrue rejected that value as `weak_password`, and existing imported identities
could not authenticate with the password the UI always submitted. Changed the internal derived
password to policy-compliant `Otp_<mobile>_1234`; the visible OTP remains `1234`.

Reset only `9820065335@bankready.app` through GoTrue's admin API using
`set-user-password.sh`, rebuilt the frontend, and pushed the source fix. Verification: the exact
password-grant request now returns HTTP 200 with the expected user UUID and an access token; the
served bundle contains the new contract; the linked profile remains active and approved. Rollback
frontend copy: `~/bankingjobreadiness-dist-backup-loginfix-20260821T*`.

Follow-up browser verification used a fresh Chromium context against `/login/candidate`: mobile
`9820065335` + visible OTP `1234` submitted the new `Otp_` credential, authenticated successfully,
redirected to `/candidate/home`, and rendered the student console. An already-open tab from before
the build continued executing the old in-memory JavaScript and produced one more 400 until reloaded;
GoTrue logs distinguished that stale-client attempt from the fresh successful flow.

## 2026-08-21 — redeployed to `251f18a`

Advanced two commits from `2a2a477` (one feature commit plus its merge). Applied the one new
migration, `20260822000000_module_group_id_columns.sql`, transactionally as `banking_owner`; no
self-hosted fixup was needed. It adds nullable `module_group_id uuid` foreign keys to both `modules`
and `admin_modules`, referencing `module_groups(id) ON DELETE SET NULL`, plus indexes on both
columns. Existing data was unchanged: `modules` has 51 rows and `admin_modules` has 65, with zero
mapped values until admins begin assigning groups.

Reapplied grants, fully restarted PostgREST, rebuilt the frontend with the UAT environment, then
resynced all 83 edge functions with the three standing fixups. Verification: site and auth settings
200; both new columns return 200 through PostgREST; both foreign keys and indexes exist; all seven
containers are up and the database is healthy; zero new function boot errors; no hosted Supabase
data-plane URL in the bundle. A fresh Chromium candidate login for `9820065335` using OTP `1234`
successfully redirected to `/candidate/home` and rendered the student console.

Rollback assets use stamp `20260821T071010Z`: database dump and functions archive under
`~/banking-sb/`, frontend copy at `~/bankingjobreadiness-dist-backup-20260821T071010Z`, and the
checkout-local `.env` backup in `~/bankingjobreadiness/`.

## 2026-08-21 (third run) — redeployed to `5add773`

Advanced two frontend-only commits from `251f18a`: improved password-recovery session/error
handling and added missing dialog descriptions to admin domains, module groups, RBAC and admin
dialogs. There were no new migrations and no edge-function source changes, so no database work was
required. Preserved all four standing UAT source patches and the self-hosted `.env`, rebuilt the
frontend, then resynced the generated MCP bundle and the three function fixups.

Verification: new `index-UREdX1mg.js` asset is served; site and auth settings 200; all seven stack
containers up with the database healthy; zero function boot errors; no hosted Supabase data-plane
URL in the bundle. Fresh Chromium loads of `/reset-password` and `/login/candidate` had zero page
errors and zero `/sb` API errors. Candidate `9820065335` with OTP `1234` still authenticates and
lands on `/candidate/home`. Frontend and `.env` rollback copies use stamp `20260821T110647Z`.

## 2026-08-21 (fourth run) — deployed `f56a5d5`, repaired to `e44a897`

The incoming commit changed `ai-assessment` to use the shared multi-provider LLM path and added a
deterministic fallback; there was no migration. It also committed the recurring invalid Windows-path
MCP artifact. The build regenerated MCP and the standing UAT fixup overlaid it, so that artifact was
not deployed.

An authenticated live generation probe found two independent upstream API-contract defects that a
static bundle check did not catch: `fallbackJsonForFeature` existed in `_shared/llm.ts` but was not
exported, causing a worker boot error; after exporting it, both call sites destructured a nonexistent
`response` property even though `callLlmChatCompletion` returns `Response` directly. Fixed and pushed
as `b502309` and `e44a897`, then resynced all 83 functions with three fixups.

Final verification: an authenticated `ai-assessment` generation request returns HTTP 200 with one
MCQ and no error; site and auth settings 200; all seven containers up with the database healthy;
clean post-fix function logs; deployed MCP has no Windows path; candidate `9820065335` still logs in
with OTP `1234` and reaches `/candidate/home`. No database migration was required. Rollback assets
use stamp `20260821T153931Z`: function archive under `~/banking-sb/`, frontend and `.env` copies in
the usual Banking paths.

### Probing the stack with a minted JWT — the `session_id` trap

To test authenticated paths without touching anyone's password, mint an HS256 token with the stack
`JWT_SECRET` (claims: `sub`, `aud`/`role` = `authenticated`, `email`, `iat`, `exp`).

**Do not add a `session_id` claim.** GoTrue validates it against `auth.sessions`, so an invented one
makes `/auth/v1/user` return **403**; supabase-js then tries to refresh, fails, and every following
request 401s. That produces a browser run full of `/sb` 4xx that look like a broken deploy but are
purely an artefact of the probe. Confirmed by running both tokens side by side: with `session_id`,
`/auth/v1/user` → 403; without it, `/auth/v1/user`, `/rest/v1/institute_subscriptions` and
`/functions/v1/admin-candidate-auth-status` all → 200.

Two more gotchas when probing:

* `ai-personal-coach` takes `{studentId, messages:[{role,content}]}` — `message` is rejected, and
  `studentId` must be the **auth user id** or a `students.id` the caller owns; `profiles.id` is a
  different key (`profiles.user_id` is the auth link) and yields `403 Student does not belong…`.
* The stack database is **`banking_uat`**, not `postgres`. `psql -U postgres` with no `-d` lands in
  an empty database and reports 0 public tables — not a wiped stack.

## 2026-08-24 — redeployed to `63d9eb3` (13 commits, 2 migrations)

Advanced Banking UAT from `c8a66c9` to `63d9eb3`. The five standing UAT source patches were stashed
across the pull and restored intact (two `LOCAL PATCH` blocks each in `LearningPathsManager.tsx` and
`useLearningPaths.ts`, the `import.meta.env` derivation in `adminErrorLogger.ts`, the
`banking-uat-selfhosted` MCP project ref, and the self-hosted `.env`). None of the 13 incoming
commits touched a patched file, so the pull was conflict-free.

### Both migrations were partially pre-applied — replay was still required

`20260823105238` creates `student_module_progress`, `student_assessment_scores` and
`proctoring_defaults`. **All three tables already existed** and held live data (123 / 18 / 1 rows),
so every `CREATE TABLE IF NOT EXISTS` was skipped. What the file did add was a **second, wider set of
RLS policies** on tables that already had narrower ones. Postgres OR-combines permissive policies, so
on `student_module_progress` the pre-existing `student_module_progress owner write` policy is now
superseded by the migration's `FOR ALL TO authenticated USING (true) WITH CHECK (true)` — **any
authenticated user can now write any student's progress row**. This is the same widening pattern
already recorded for `public.students`; it is upstream's shipped migration, applied as-is.

`20260824015329` adds `provider_key` to `llm_provider_configs` and keeps it in sync with `provider`.
The **column already existed** but the trigger, the unique index and the `provider` `DROP NOT NULL`
did not — the file was genuinely half-applied. Replaying it completed the other three steps. Checked
for duplicate `(provider_key, application_feature)` pairs first; there were none, so the unique index
built cleanly. Both files replayed under `--single-transaction -v ON_ERROR_STOP=1` with no errors.

PostgREST was **fully restarted** (not `HUP` — see the 2026-08-18 note). Logs confirm the reload:
128 Relations, 52 Relationships, 32 Functions. All four affected tables and the `provider_key`
column return 200 through `/sb/rest/v1`.

### Candidate `9820065335` was locked out again — by a deliberate password change, not a regression

The OTP login broke again between deploys. The auth row was intact (confirmed, `role=authenticated`,
not banned), but `extensions.crypt()` proved the stored bcrypt hash **did not match** the derived
`Otp_<mobile>_1234`, and `updated_at` was `2026-08-23 10:49:58` — **58 seconds after a successful
login at 10:49:00**. `recovery_sent_at` is NULL, so this was not the forgot-password flow: it was
`PasswordChangeForm.tsx` (`supabase.auth.updateUser({password})`) from inside the candidate
dashboard.

**This is a product defect, not a deploy problem.** The candidate login screen is **OTP-only** — it
derives the password from the mobile number and has no password field — yet the candidate dashboard
ships a change-password form. Any candidate who uses it permanently locks themselves out of the only
candidate login path. `ResetPassword.tsx` and the candidate "Forgot Password?" link have the same
end state. Either remove the candidate change-password affordance or give the candidate tab a real
password field.

The credential was restored with `~/banking-sb/set-user-password.sh 9820065335 'Otp_9820065335_1234'`.
Note this **overwrites whatever password the account holder set on 08-23**; that profile is
`Prakash Chinnadurai`, `role=admin`, so if that password was deliberate for the Admin tab it must be
set again.

Scope check across all 46 `@bankready.app` users: **51 auth users have no password at all**
(the imported-CSV accounts described under `set-user-password.sh`), and 10 have a password that is
not the derived OTP one. Only `9820065335` was repaired.

### Verification

Site 200 (89 ms); `/sb/rest/v1` and `/sb/auth/v1/settings` 200; `student_module_progress`,
`student_assessment_scores`, `proctoring_defaults`, `llm_provider_configs` and the new `provider_key`
column all 200; 83 functions synced with the three standing fixups; zero function boot errors; all
seven stack containers up with the database healthy. The bundle contains **no hosted
`*.supabase.co` data-plane URL** and 19 self-hosted `/sb` references. The deployed `mcp` bundle has
no Windows path. `ai-personal-coach` streams SSE from a real `gemini-2.5-flash` (200, TTFB 50 ms);
`elevenlabs-tts` returns 200 with a 39 KB base64 MP3 (`ID3`). Candidate `9820065335` with OTP `1234`
returns a 200 token and reads its profile 200. A Chromium load of `/login/candidate` rendered the
full candidate tab with no page errors.

Rollback assets use stamp `20260824T035130Z`: `~/banking-db-20260824T035130Z.sql.gz`,
`~/banking-functions-20260824T035130Z.tar.gz`, `~/banking-localpatches-20260824T035130Z.patch`,
`~/bankingjobreadiness-dist-backup-20260824T035130Z`, and the checkout-local
`.env.bak-predeploy-20260824T035130Z`.

## 2026-08-24 (second run) — redeployed to `2492621` (3 commits, 1 migration)

Advanced from `63d9eb3`: `0755fd7` fixes the domain/tech assessment lifecycle, `8effba9` adds an
end-to-end curriculum assessment journey test, `2492621` tightens that test's types. None of the
three touched a locally patched file, so the stash/pull/pop cycle was clean and all five standing
UAT patches were verified back in place afterwards.

### The migration is destructive — pre-count it before applying

`20260824143000_assessment_lifecycle_integrity.sql` starts with a **`DELETE`** of duplicate
`assessment_questions` rows (same `assessment_id`, same case-folded/trimmed prompt, higher `id`),
then adds a partial unique index on `(assessment_id, md5(lower(btrim(prompt))))`, a
`sync_assessment_question_totals()` function plus an AFTER INSERT/UPDATE/DELETE trigger, and finally
backfills totals for every assessment.

**`assessment_responses.question_id` has `ON DELETE CASCADE`**, so that opening `DELETE` can silently
take student answers with it. Always quantify first:

```sql
-- rows the DELETE will remove, and the responses that would cascade
select count(*) from public.assessment_questions d
join public.assessment_questions r
  on d.assessment_id = r.assessment_id and d.id > r.id
 and lower(btrim(coalesce(nullif(d.question,''), d.question_text,''))) =
     lower(btrim(coalesce(nullif(r.question,''), r.question_text,'')))
where btrim(coalesce(nullif(d.question,''), d.question_text,'')) <> '';
```

Here it was **5 rows across 1 assessment** ("Banking Domain Readiness Assessment", 10 → 5 questions)
with **0 attached responses**, so nothing cascaded. Applied under `--single-transaction -v
ON_ERROR_STOP=1`: `DELETE 5`, index and both functions created, trigger created, backfill ran.
`assessment_questions` 734 → 729; `assessment_responses` unchanged at 11241. PostgREST reloaded to
128 Relations / 52 Relationships / **33** Functions (was 32 — the new `sync_assessment_question_totals`).

The `assessments` table has no `coding_count` column; the migration only uses `coding_count` as a
local record field inside `question_mix`, so it does not fail. Verified before applying.

### Verification

Site 200 (53 ms), REST and auth settings 200; served bundle `index-BQ1ZYkOP.js` matches the freshly
built `dist`; no hosted `*.supabase.co` in the bundle, 19 self-hosted `/sb` refs; 83 functions synced
with the three fixups; deployed `mcp` has no Windows path; zero function boot errors; all seven
containers up with the database healthy.

Both edge functions changed by this release were probed live, since a previous release shipped
runtime defects that only a live call caught. `generate-assessment-questions` and
`grade-assessment-attempt` both return 401 unauthenticated and validate correctly when authenticated.
A real generation call (`{topic_or_skills, track, difficulty, mix:{mcq:1,…}}` — note it is `mix` and
`topic_or_skills`, not `questionMix`/`topic`) returned **HTTP 200 in 2.7 s with a valid MCQ**, and
`assessment_questions` stayed at 729, confirming the probe does not persist.

**Full browser login run, not just a token check:** filled `9820065335`, Send OTP, `1234`, Verify →
landed on `/candidate/home` with the whole student console rendered and **zero page errors**; the
`/assessments` page then listed all 64 assessments with the migration's resynced counts
(e.g. the deduped assessment now correctly reads "5 questions 5 marks 5 MCQ"). API-level: correct OTP
200, wrong OTP 400, unknown mobile 400.

One pre-existing data oddity the totals backfill made visible: **"Axis Securities Assessment" shows
0 questions / 0 marks yet still renders a Start Assessment button.** Not caused by this release —
the assessment genuinely has no questions — but it is now plainly wrong in the UI.

Rollback assets use stamp `20260824T084231Z`: `~/banking-db-20260824T084231Z.sql.gz` (taken *before*
the destructive migration), `~/banking-functions-20260824T084231Z.tar.gz`,
`~/banking-localpatches-20260824T084231Z.patch`,
`~/bankingjobreadiness-dist-backup-20260824T084231Z`, and `.env.bak-predeploy-20260824T084231Z`.

---

## 2026-08-24 (third run) — redeployed to `6815d28` (6 commits, 1 migration)

`2492621` → `6815d28`: `e4bd2c8` + `6815d28` fix admin password reset across account roles,
`2044488` fixes Supabase auth-lock re-entry, `5e36e1a` fixes duplicate assessment question
generation, `11ccdb0` adds the interview proctoring lifecycle, `ead7b42` reformats the practice
plan widget. 28 files, +1060/−218.

All five local patches (`.env`, `LearningPathsManager.tsx`, `useLearningPaths.ts`,
`adminErrorLogger.ts`, `functions/mcp/index.ts`) survived the pull untouched — none of the six
commits touches those files, so no stash dance was needed.

### Migration `20260824183000_interview_proctoring_lifecycle.sql`

Purely additive and already idempotent (`add column if not exists` ×30, `create index if not
exists` ×2, then `notify pgrst`). **No fixup needed.** `public.interview_sessions` went
**19 → 48 columns** (one of the 30 already existed), both indexes created, all 3 rows preserved.

One thing to know about the backfill: `started_at` is added `not null default now()`, so the three
pre-existing sessions now claim a `started_at` of the migration timestamp rather than their real
start. Harmless at 3 rows, but do not read `started_at` as truth for anything created before
2026-08-24.

The migration's trailing `notify pgrst, 'reload schema'` worked — the new columns
(`proctoring_score`, `object_detections`, `attention_pct`) were reachable over PostgREST
immediately, with **no restart needed**. That is the reliable path; contrast with the
`kill -HUP 1` failure documented under the payment-request incident.

### Verification

Site / REST / auth all 200 (49 ms). Served bundle `index-BWuAW6Kb.js` matches the freshly built
`dist`; **no hosted `*.supabase.co` in the bundle**, 19 self-hosted `/sb` refs. 83 functions synced
with the three fixups, **zero boot errors**. All seven containers up, database healthy.
123 tables, 62 profiles, 62 auth users, 25 assessments, 3 interview sessions.

**Unit suite: 335/335 passing across 30 files** — up from 291/301 at `2492621`, so this release
also repaired the ten tests that were failing before it.

Both behavioural fixes were probed live rather than trusted from the diff:

- **`ai-assessment` dedup (`5e36e1a`)** — note the real contract is
  `{action:"generate", topicContent, assessmentTitle, mcqCount, descriptiveCount, videoCount,
  excludedQuestions[]}`; calling it with `{feature, topic, count}` silently returns
  `{"questions":[]}` with HTTP 200, which reads like a broken deploy but is just a bad payload.
  A correct call returned 3 MCQs; re-calling with the first question in `excludedQuestions`
  returned 3 **different** questions, so the `uniqueQuestionResult` filter works end-to-end.
- **`admin-reset-password` (`e4bd2c8`/`6815d28`)** — tested against a throwaway auth user rather
  than a real account: reset returned `{"success":true, userId, email}` (the new echo fields),
  login with the new password 200, with the old password 400, and the probe user was deleted
  afterwards (0 remaining). The new 404 branch also fires correctly: an unknown UUID returns
  *"The selected account is not linked to a valid login user."* Both admin functions still return
  401 unauthenticated.

The `resolveAuthUserId` change is the actual fix — it now checks `auth.admin.getUserById` **first**
for anything UUID-shaped, so a missing optional table in PostgREST can no longer block a reset for
a Student / Trainer / Institute / Admin account.

**Browser E2E** (`~/e2e-banking.cjs` on the DEV box, now extended with a candidate-OTP leg since
that is the path `2044488` rewrote): anon routes 200 with non-empty `#root`; candidate
`9820065335` / OTP `1234` → `/candidate/home` with the full student console; admin sign-in →
`/admin` with the full admin console. **0 page errors, 0 hosted-Supabase requests, 0 `/sb` 4xx/5xx.**

Note the candidate mobile field is `#loginMobile`, not `#mobile` — the latter does not exist and
the leg times out on it.

Rollback assets use stamp `20260824T150630Z`:
`~/bankingjobreadiness/dist.bak-predeploy-20260824T150630Z`,
`.env.bak-predeploy-20260824T150630Z`, and
`~/banking-localpatches-20260824T150630Z.patch`. No pre-migration DB dump was taken this time —
the migration is additive-only and destroys nothing. Disk on the UAT box is at **90 % (13 G free)**;
the accumulated `dist.bak-*` / `.env.bak-*` directories are the obvious thing to prune.

---

## 2026-08-25 — redeployed to `423fd65` (9 commits, 1 migration)

`6815d28` → `423fd65`: `8927a13` fixes the domain/tech assessment lifecycle, six `Changes` commits,
`69a244c` enforces unique assessment question generation, `423fd65` ("Fixed generation failures &
bugs") reworks the shared LLM helper's timeout and failover behaviour. 19 files, +478/−51. All five
local patches survived — none of the nine commits touches them.

### Migration `20260824220000_assessment_question_canonical_uniqueness.sql`

Same shape as the 2026-08-24 lifecycle migration (delete duplicates by canonicalised prompt, then
add a matching unique index) but this run **deleted 0 rows** — the earlier migration had already
cleaned every duplicate, so this one only added the permanent guard:
`assessment_questions_unique_prompt_idx`, a unique index on
`(assessment_id, md5(canonicalized prompt))`. Verified live by inserting an exact duplicate of an
existing row inside a rolled-back transaction — Postgres correctly rejected it with
`duplicate key value violates unique constraint "assessment_questions_unique_prompt_idx"` before the
rollback discarded the probe.

### The actual bug fix in `_shared/llm.ts`

`LLM_PROVIDER_TIMEOUT_MS` went **15000 → 45000**, which is the real content of "Fixed generation
failures & bugs" — AI question/content generation was being aborted at 15s before providers like
Gemini could finish a longer completion. Provider failover was also widened from
`[401,402,403,...retryable]` to also cover `400/404/422` ("model not available on this provider"
should fail over, not abort the whole request), `elevenlabs`/`youtube` were excluded from the
chat-provider pool via a new `NON_CHAT_PROVIDERS` set, and Gemini TTS now copies its decoded audio
into a fresh `Uint8Array` before returning it (fixes a detached-ArrayBuffer class of bug).

**One test was not updated to match:** `llmFallbackCoverage.test.ts` still asserts the shared
source contains the literal `"LLM_PROVIDER_TIMEOUT_MS = 15000"`; it now reads `45000`, so that one
assertion fails (340/341 passing). This is a stale test, not a regression — the 45000 value is the
deliberate fix. Not corrected locally since it's upstream's file to fix and doesn't affect runtime
behaviour.

### Verification

Site / REST / auth 200/200/200. Served bundle `index-DzQ1eYgD.js` matches the freshly built `dist`;
no hosted `*.supabase.co`, 19 self-hosted `/sb` refs. 83 functions synced, 3 fixups, **0 boot
errors**. All seven containers up, database healthy. 123 tables, 62 profiles, 62 auth users,
25 assessments, 729 assessment questions (unchanged by the migration).

**`generate-assessment-questions` probed live twice** — once cold, once with the first returned
question passed back in `excludedQuestions` — both HTTP 200 in ~8s with real Gemini-generated MCQs
on "KYC norms and AML compliance", and the second call's three questions were all distinct from the
excluded one, confirming semantic dedup still works with the new timeout/failover logic layered on
top of it.

**Browser E2E** (`~/e2e-banking.cjs`, same candidate + admin legs as the prior release): anon routes
200 with non-empty `#root`; candidate `9820065335` / OTP `1234` → `/candidate/home`; admin → `/admin`
with full console. **0 page errors, 0 hosted-Supabase requests, 0 `/sb` 4xx/5xx.**

Rollback assets use stamp `20260825T015122Z`:
`~/bankingjobreadiness/dist.bak-predeploy-20260825T015122Z`,
`.env.bak-predeploy-20260825T015122Z`, `~/banking-localpatches-20260825T015122Z.patch`. No DB dump
taken — the migration deleted 0 rows and is otherwise additive. **Disk remains at 90% (13G free)** —
now three releases running without a prune of the accumulated `dist.bak-*`/`.env.bak-*` directories;
worth clearing on the next deploy.

## 2026-08-26 — repaired candidate OTP login for `9769440000`

Candidate **Himanshu Bhagat** (`9769440000`) received the candidate-login toast "Account not
found" after entering the correct demo OTP `1234`. The public profile was present, active and
approved, and its reconstructed auth identity (`9769440000@bankready.app`) was confirmed, but
`auth.users.encrypted_password` was empty. This is one of the imported identities documented in
`banking-postgres-migration.md`; the hosted password hash was unavailable during reconstruction.

Provisioned the app's policy-compliant derived credential with
`~/banking-sb/set-user-password.sh 9769440000 'Otp_9769440000_1234'`. No source change, frontend
deployment or migration was required. Exact fresh-browser verification against the live candidate
form — mobile `9769440000`, Send OTP, OTP `1234`, Verify — redirected to `/candidate/home`, rendered
Himanshu's full student console, and produced **0 page errors and 0 `/sb` API errors**.

## 2026-08-27 — redeployed to `5b4b5f2` (7 commits, no migrations)

`423fd65` → `5b4b5f2`: `1240e26` work in progress, `426ed22` fixes module creation with schema
drift, `83fab4d` fixes bulk-candidate mobile login compatibility, two `Changes` commits, `77e9d0a`
`Changes`, `5b4b5f2` fixes taxonomy 400 errors. `supabase/migrations` stayed at 161 files (`git diff
--stat` between the two commits shows no path under `supabase/migrations`), so this release is a
functions + frontend deploy only — no `replay-migrations.sh` or `sql/` fixup step needed.

`83fab4d` changes `supabase/functions/bulk-create-users/index.ts`'s derived password from
`otp_<mobile>_1234` to `Otp_<mobile>_1234`, i.e. it upstreams the same policy-compliant capitalization
fix that was hand-patched into `Login.tsx` on 2026-08-21 (see "candidate OTP login policy fix"
above) — new bulk-imported candidates now get a GoTrue-acceptable password on creation instead of
needing a follow-up `set-user-password.sh` repair.

### Local patches — verified as five, matching the standing inventory

`git status` after the pull showed exactly the five expected dirty files (`.env`,
`src/components/pil-admin/LearningPathsManager.tsx`, `src/hooks/useLearningPaths.ts`,
`src/lib/adminErrorLogger.ts`, `supabase/functions/mcp/index.ts`) plus the disposable
`package-lock.json`. None of the 7 incoming commits touched a patched file, so `git pull` fast-forwarded
cleanly with zero stash/merge dance required. Deployed edge functions are unaffected by the working-tree
`mcp/index.ts` diff either way — `sync-functions.sh` always overlays `~/banking-sb/function-fixups/mcp/`
on top of whatever the repo ships (verified: deployed `banking-sb/functions/mcp/index.ts` and
`banking-sb/functions/live-session-rsvp/index.ts` byte-match their fixup-dir source both before and
after this sync).

### Verification

Site / REST / auth-health all 200. Served bundle `index-4Krcghy0.js` matches the freshly built `dist`
(confirmed via the live page's script tag). No hosted `*.supabase.co` data-plane URL in the bundle (the
one `api.supabase.co`-shaped grep hit is the documented inert `AdminSecurityMigration.tsx` Management-API
remnant, not a data-plane leak) and no `.dev.pluginlive.com` leak. 83 edge functions synced with the
three standing fixups (`live-session-rsvp`, `main`, `mcp`); functions container restarted clean with zero
new boot errors. All seven `banking-sb-*` containers up, `banking-sb-db` healthy.

**Browser E2E**, two independent candidate accounts plus admin, via a fresh headless Chromium context
each: mobile `9820065335` (task-specified) and `9100000021` (standing demo account) both Send OTP →
`1234` → Verify → `/candidate/home` with the full student console, **0 page errors, 0 `/sb` API
errors**. Trainer `9100000022` → `/journey/trainer`. Admin `demo.admin@bankready.app` /
`Demo@Admin2026` signs in with 0 errors, landing on `/` — the guarded `/admin` console route is
separate, per the existing note above.

Unit suite: 348 passed / 349 (1 failing — the same stale `llmFallbackCoverage.test.ts` literal
documented under the 2026-08-25 release; not touched by this release's commits, not a regression).

Rollback assets use stamp `20260827T023655Z`: `~/bankingjobreadiness/dist.bak-predeploy-20260827T023655Z`.
No DB dump or functions-predeploy archive was taken — no migration and no fixed-up function changed, so
there was nothing destructive to snapshot beyond the frontend `dist/`.

## 2026-08-28 — admin login for `prakash.chinnadurai@gmail.com`: two distinct causes

Reported as `POST /sb/auth/v1/token?grant_type=password` → **400 Bad Request**, "Login failed /
Invalid credentials", on the Admin tab. Two independent problems, neither a deploy regression.

**1. The Admin tab cannot accept a personal email that has no auth user.** `handleAdminLogin` in
`src/pages/Login.tsx` passes the User ID straight through as the GoTrue email, only appending the
domain when there is no `@`:

```js
const email = adminId.toLowerCase().includes("@") ? adminId : `${adminId.toLowerCase()}@bankready.app`;
```

There is **no auth user with email `prakash.chinnadurai@gmail.com`** (`auth.users` has exactly one
non-`@bankready.app` address, `banking.admin@pluginlive.com`). So GoTrue correctly returns 400. The
gmail address only exists as a **`public.profiles.email` value**, on profile
`6f18325e-5f93-4499-87bd-74d77086054a` → user `ce86d36b-8987-4d0e-b685-3d3ebf953761`, whose auth
identity is the mobile-derived `9820065336@bankready.app`. **`profiles.email` is display data and is
never consulted at sign-in** — do not read a profile email as a usable login.

**2. That account's password hash did not match the app-derived password.** `ce86d36b` holds
`admin` + `trainer` + `candidate` roles, but was part of the **2026-08-09 04:46:48 import batch** —
the same batch as `9769440000` (repaired 2026-08-26). Both `Otp_9820065336_1234` and the legacy
lowercase `otp_` variant returned `invalid_grant`, and `last_sign_in_at` was NULL, i.e. the account
had **never once been able to log in**, by any route — admin *or* mobile OTP.

Repaired in place, matching the earlier fix:

```sql
update auth.users
   set encrypted_password = extensions.crypt('Otp_9820065336_1234', extensions.gen_salt('bf')),
       updated_at = now()
 where id = 'ce86d36b-8987-4d0e-b685-3d3ebf953761';
```

Note `pgcrypto` lives in the **`extensions` schema** on this DB — bare `gen_salt()`/`crypt()` fail
with `function gen_salt(unknown) does not exist`; schema-qualify them.

Setting this password is **not** a side-effect-free admin reset: the mobile OTP path
(`src/lib/candidateMobileAuth.ts`) signs in with exactly `Otp_<mobile>_1234`, so the admin password
and the OTP-derived password are the same secret. Setting it to anything else would silently break
that user's Candidate/Trainer OTP login. Here it was already broken, so this restored both.

Verified live: password grant returns an access token; through the real UI, Admin tab User ID
`9820065336` + password `Otp_9820065336_1234` signs in as **Prakash** and `/admin` renders the full
console (67 candidates, all sidebar groups), 0 page errors.

**Working admin logins on UAT:** `9820065336` (Prakash, above), `demo.admin@bankready.app` /
`Demo@Admin2026`, `banking.admin@pluginlive.com`. If a gmail-addressed admin login is genuinely
wanted, it needs a **new** auth user — renaming `ce86d36b`'s auth email would break mobile OTP for
`9820065336`, since that path looks up `<mobile>@bankready.app`.

## 2026-08-28 — the four source local patches are now upstream (`d6b9e0c`)

The long-standing "five local patches carried on the UAT checkout" inventory is **now one**. The four
*source* patches were committed and pushed to `origin/main` as `d6b9e0c`, so a fresh clone builds
correct code and there is nothing to reapply after a pull:

| File | What it fixes |
|---|---|
| `src/components/pil-admin/LearningPathsManager.tsx` | saving an existing path ran `delete from learning_paths where id = pathId` — **it deleted the path being saved**, silently, while the UI said "Learning path updated" |
| `src/hooks/useLearningPaths.ts` | both assignment reads selected from `learning_paths`, so every path rendered as an unscoped assignment |
| `src/lib/adminErrorLogger.ts` | `SUPABASE_URL` was the hardcoded hosted project URL, so post-migration none of the `startsWith()` prefix checks matched and admin error logging **recorded nothing** |
| `supabase/functions/mcp/index.ts` | pins `@lovable.dev/mcp-js` to `0.26.3` so the function boots |

**`.env` remains the one deliberate local patch** and must never be committed — it holds the UAT
self-hosted keys. `package-lock.json` also shows as modified on the box; that is npm-version noise
(`libc` fields dropped by the older npm on the UAT host), not a real change — leave it uncommitted.

So the post-pull check is now: **`.env` intact, and `git status` shows only `.env` +
`package-lock.json`** (plus the `*.bak-predeploy-*` / `dist.*` rollback dirs, which are untracked by
design). Anything else appearing modified means a patch regressed.

Also note the earlier inventory table in this doc that lists only four patch files is stale — it
predates the `mcp/index.ts` entry. The authoritative list is the one above.

## 2026-08-28 — admin "Reset Password" bricked every mobile/OTP account (fixed, `3a4d977`)

**Historical behavior:** mobile-backed admins can now reset passwords and use Admin Login; the UAT fix on 2026-10-16 below supersedes the blanket refusal. Mobile candidate/trainer accounts still use OTP.

**The bug.** Candidates and trainers sign in with mobile + OTP on a screen that has **no password
field** — `src/lib/candidateMobileAuth.ts` calls `signInWithPassword` with a password *derived from
the mobile number* (`Otp_<mobile>_1234`, with a legacy lowercase `otp_` fallback). That derived value
is the account's only usable credential. So the admin console's **Reset Password** action, which
stored an admin-chosen password via `admin.auth.admin.updateUserById`, left the account in a state
where the OTP screens could no longer authenticate it **and there was nowhere to type the new
password** — locked out of every route, silently, while the UI reported success.

Worse, the natural reaction to the lockout is to reset the password again, which re-breaks it. The
audit log shows exactly that loop: resets on **2026-08-18, 08-21, 08-23, 08-24** and four more on
**08-28 05:35–05:36**, across five accounts, every one of them an attempt to fix the previous one.
Five logins were dead at the time of the fix (`9820065335`, `9820098200`, `5555555555`,
`7777777777`, and `9820065336`).

**The fix** (`supabase/functions/_shared/otp-login.ts` + both reset paths): look the target up first
and **refuse** when its auth email matches a 10-digit mobile at `bankready.app`, returning 400 with a
message that names the mobile and points at OTP 1234. The lookup was moved *ahead of* password
validation so the admin sees the real reason instead of a password-strength complaint.

Two details that matter:

- **`admin-reset-password` needed the same guard.** `src/lib/adminPasswordReset.ts` calls
  `admin-user-actions` first and falls back to `admin-reset-password`; that function is also callable
  directly. Guarding only one leaves the hole open.
- **The match is anchored** (`^(\d{10})@bankready\.app$`, case-insensitive) so real email accounts —
  `demo.admin@bankready.app`, `banking.admin@pluginlive.com` — stay resettable, and a lookalike
  domain like `...@bankready.app.evil.com` is not mistaken for an OTP login.

Verified live against the deployed functions with a real admin token: resetting `9820065336` is
refused on **both** endpoints with the OTP message; a throwaway email user
(`guardprobe@example.com`) still resets successfully and logs in with the new password (probe
deleted afterwards, 0 rows left). Unit tests `src/lib/otpLoginGuard.test.ts` (6 cases) cover
detection, the lookalike domain, and the derived-password format. Full suite 360 passed / 361 — the
one failure is the long-standing stale `LLM_PROVIDER_TIMEOUT_MS` literal in
`llmFallbackCoverage.test.ts`, untouched by this change.

**Data repair.** The five already-bricked accounts were restored to the derived credential:

```sql
update auth.users
   set encrypted_password = extensions.crypt('Otp_' || substring(email,1,10) || '_1234',
                                             extensions.gen_salt('bf')),
       updated_at = now()
 where email in ('9820065335@bankready.app', ...);
```

All five now return 200 on a password grant, and `9820065335` was driven through the real UI —
Send OTP → `1234` → Verify → `/candidate/home` as "Prakash Chinnadurai", zero page errors.

Deployed by copying the three files into `~/banking-sb/functions/` and restarting
`banking-sb-functions` (zero boot errors). No frontend rebuild was needed: `adminPasswordReset.ts`
already surfaces the function's `error` string, and a 400 does not trigger its
`shouldTryDedicatedReset` fallback (that requires status >= 500).

---

## 2026-08-28 — plan upgrade returned 409 on every submit (`fd0355a`)

Selecting a plan in **Upgrade Plan — Manual Payment** and hitting *Submit for Verification* failed
for every candidate:

```
POST /sb/rest/v1/rpc/submit_payment_request  ->  409 Conflict
insert or update on table "payment_requests" violates foreign key constraint
"payment_requests_student_id_fkey"
```

### Cause — two migrations disagree about `student_id`, and the newer one silently lost

`payment_requests` is declared **twice** in the repo, by two different authors, with two different
meanings for `student_id`:

| Migration | `student_id` means | What it did |
|---|---|---|
| `20260711113000_payment_requests_and_journey_access.sql` | a row in `public.students` | `create table` + FK `student_id -> public.students(id) on delete set null not valid` |
| `20260818080751_4527d448-...sql` | the **auth user id** | `create table if not exists` — a **no-op** on any DB that already had the table |

Everything shipped by the August migration reads `student_id` as the auth uid: RLS is
`student_id = auth.uid()`, `admin_list_payment_requests` joins
`profiles.user_id = r.student_id or profiles.id = r.student_id`, and
`admin_approve_payment_request` updates `public.profiles`, not `public.students`. The frontend
agrees — `TechStudentJourney.tsx` passes `sessionStorage.studentId || user.id`.

But because its `create table if not exists` never fired, the July FK survived, still pointing at
`public.students` (52 legacy rows, no candidates in it). `not valid` only exempts *existing* rows —
**new inserts are still checked** — so every submission was rejected. The live function bodies were
the August ones while the live constraint was the July one.

**The general trap:** this repo uses `create table if not exists` to "redefine" tables across
merges. It never alters an existing table. Only the `alter table ... add column if not exists`
lines in those files actually take effect. Check `pg_constraint` / `information_schema.columns`
against the live DB before trusting the newest migration file.

### The fix

`supabase/migrations/20260828070000_payment_requests_drop_legacy_students_fkey.sql`:

```sql
alter table public.payment_requests
  drop constraint if exists payment_requests_student_id_fkey;
```

The profiles-based design is the live one, and the table had 0 rows, so nothing was orphaned.
**Do not re-point the FK at `auth.users` instead** — `ai_coach_student_allowed` also accepts a
`profiles.id` that differs from `auth.uid()`, so that would just move the breakage. No frontend
rebuild was needed; this is purely a DB constraint.

### Verification

Driven through the real UI (candidate `9100000021` / OTP `1234` → *Subscriptions Status* →
*View Upgrade Options* → Beginner ₹499 → UTR `1234567` → Submit):
`submit_payment_request` **200**, **0 `/sb` 4xx**, **0 page errors**, and the dialog's *Your
Submissions* list read the row back as `beginner · ₹499 … Pending`.

The rest of the chain was exercised with a real admin token: `admin_list_payment_requests` returned
the request with the candidate resolved via `profiles` ("Demo Candidate"), and
`admin_approve_payment_request` flipped `profiles.subscription_tier` to `beginner` with
`subscription_expires_at` +30 days.

Test data removed afterwards — `payment_requests` back to 0 rows and the demo candidate restored to
`enterprise` / `active` / `expires_at NULL`.

### PROD is still broken

PROD runs on hosted Supabase `kbwjokmmzkgjwiqelrdc`, where **both** migrations also ran, so it has
the identical stale constraint and identical 409. Applying the fix there needs dashboard/DB
credentials for that hosted project, which nobody on the team currently holds (see
`banking-postgres-migration.md`). **Pending.**

## Module videos: search queries vs. playable URLs

The student **Videos** tab renders a topic's video only if the stored string parses as a real
YouTube URL (`getYouTubeId()` in `ModuleVideosPanel`). Anything else — a search phrase, a
`youtube.com/results?search_query=…` link — is filtered out and the tab reads
*"No videos linked to \<topic\> yet."* Two independent sources kept producing exactly that.

**1. AI module generation stores queries, not links.** `AIModuleCreator` prompts the LLM for
"2-3 suggested YouTube video **search queries**" and writes those raw strings into
`admin_module_topics.suggested_videos` (`text[]`). An AI-created module therefore ships with an
empty Videos tab until someone resolves those queries into playable URLs.

From `6f87c4c` (2026-08) until **2026-11-02** that happened automatically: `autoLinkTopicVideos()`
ran the moment the topics were inserted, one `ai-video-suggest` call per topic in an in-tab loop.
That is **gone**. It gave the author no say in the video language or region, no batch confirmation
and no quota pre-flight, while spending up to `per_discovery_search_cap` (5) searches per topic out
of a `daily_search_cap` of 100 — a single 5-topic module took a quarter of the platform's day — and
a closed tab left the module half filled with nothing recording the rest.

Resolution is now an explicit action: **"Add Videos with AI"** on each module card opens
`BulkVideoPreferencesDialog` (region, or one of 14 Indian languages), confirms the batch, and runs it
through the **`video-bulk-jobs`** queue via the `useVideoBulkJob` hook, which owns retries, quota
pauses, `no_match` and the terminal states; progress and the resume/retry/cancel controls come from
the shared `VideoBulkJobStatus` panel. Only topics with no stored video are queued. The resolved URL
still goes to the front of `suggested_videos` via `withResolvedVideoFirst()`, with the original
queries behind it as reading hints.

**2. The old fallback payload was persisted.** When `ai-video-suggest` cannot verify a video it
returns `{fallback: true, video_url: "https://www.youtube.com/results?search_query=…", reason}`
rather than an error. Before `isPersistableVideoSuggestion()` gated the write, those search-results
URLs were saved as if they were videos. **510 rows in `public.topics` still hold one** — they render
as "no videos" and are only fixable by re-resolving. The 10 topics of the *Quantum Physics* module
(`0eb1c470-098d-425d-a9d7-3868a4e03ce4`) were re-resolved on 2026-08-28; the rest were not.

**Manual recovery for an empty topic.** Any viewer now gets a **"Fetch video from YouTube"** button
in the empty state. The result plays immediately for whoever clicked it, but is only written back
when the viewer is an admin or trainer — the RLS write policy on `admin_module_topics` is
`has_role(admin) OR has_role(trainer)`, so a student write would fail. `AdminModuleTopic` carries
`source_table` so the write reaches the right column: `suggested_videos` on `admin_module_topics`,
`video_url` on the legacy `topics` table (which has no `suggested_videos` column at all — that is
why `useAdminModules` folds `video_url` into a one-element `suggested_videos` array for legacy rows).

### The YouTube Data API key

`getYouTubeApiKey()` in both `ai-video-suggest` and `youtube-search` reads the key from the
`llm_provider_configs` row where `provider_key = 'youtube'` (Admin → **LLM Settings** → *YouTube Data
API*), using the service-role client; `Deno.env.get("YOUTUBE_API_KEY")` is only a fallback and is
**not** set on UAT. That row existed with `api_key IS NULL` from the start, so every suggest call
silently returned the fallback payload. A key was written into it on **2026-08-28** and video
resolution works on UAT now.

Two traps when sourcing a key:

- The ATS Google-Sheets export credential is a **service account**
  (`sheet-reader-dev@data-eng-dev-486917`). YouTube Data API v3 **does not accept service accounts** —
  it needs an API key or user OAuth. It cannot be reused here.
- A Gemini key is also an `AIza…` Google API key but is normally restricted to the Generative
  Language API. Test any candidate key before wiring it in:
  `curl -s -o /dev/null -w '%{http_code}\n' 'https://www.googleapis.com/youtube/v3/search?part=snippet&q=test&type=video&maxResults=1&key=<KEY>'`

### Calling the function directly

nginx exposes the edge functions under `/sb/`, so `https://banking.uat.pluginlive.com/functions/v1/…`
returns **405** — use `/sb/functions/v1/<name>` with the `ANON_KEY` from `~/banking-sb/.env` as the
bearer. Note also that reads on `public.topics` require the `authenticated` role (`anon` gets `[]`);
mint a candidate token with a GoTrue password grant against `<mobile>@bankready.app` /
`Otp_<mobile>_1234`.

**The deployed function lags the repo.** `~/banking-sb/functions/ai-video-suggest/index.ts` is the
304-line version (LLM query maker + LLM picker); the repo copy is 395 lines and adds a deterministic
metadata checker that rejects non-public, non-embeddable, too-short or off-topic candidates before
the LLM ever sees them. Until `~/banking-sb/sync-functions.sh` is run, match quality on UAT is the
weaker of the two. Relevance is also capped by the topic titles themselves: AI-generated titles that
fuse two domains ("Wave-Particle Duality: The Dual Nature of *Financial Systems*") send the search to
one domain or the other and never both.

## Admin → LLM Config could not save (2026-08-28)

Two unrelated failures on the same screen, both schema drift, both fixed by
`20260828083515_llm_settings_tts_columns_and_audit_actor_text.sql` (app repo
`supabase/migrations/`, mirrored in DB-Scripts under *Banking Supabase to Postgres*).
**The frontend was already correct** — nothing needed rebuilding, only the database.

**1. "Could not find the `tts_default_language` column of `llm_settings` in the schema cache."**
`LLMSettings.tsx` has written `tts_voice_id`, `tts_languages`, `tts_default_language`,
`tts_enabled` and `tts_stream_audio` since the multilingual AI coach release (2026-08-12), but no
migration ever added them — this is the same class of gap as the hand-written migrations that live
only in git. The five columns were added with defaults copied from the component's own fallbacks
(`21m00Tcm4TlvDq8ikWAM`, `{en,hi}`, `en`, `true`, `false`), so the single existing row renders
unchanged.

**2. Save Key → HTTP 500, `invalid input syntax for type uuid: "admin"`.**
`llm_provider_configs.created_by` and `updated_by` were declared `uuid`, but every writer records an
actor *string*: `manage-llm-providers` computes `body.updatedBy || body.adminEmail || "admin"`, and
the admin UI sends `sessionStorage.getItem("adminEmail") || "admin"`. There is no `auth.users` id in
that path to write. `llm_settings.updated_by` is already `text`, so these two columns were the
outliers — both were widened to `text`. Nothing references them by foreign key and every row was
NULL, so the change was lossless.

Note the failure mode is asymmetric and easy to misread: **Test** and the key *display* both worked
(the UI read `AIzaSy…Oa7k (stored)` and reported *"Key works — found video ID …"*) because those
paths only `SELECT`. Only the `UPDATE` carrying `updated_by` blew up. A working Test button does not
mean the key was saved through the UI.

**Always `NOTIFY pgrst, 'reload schema'` after adding columns here.** PostgREST caches the schema, and
the error text names the cache explicitly — without the reload the new columns stay invisible and the
save keeps failing identically after a correct migration.

## 2026-08-31 — interview auto-transcription was broken for every recording (fixed, `4d88c18`)

`/practice/interview` showed **"Transcribe failed"** and *"Auto-transcription unavailable for Qn —
Edge Function returned a non-2xx status code"* on every answer. Grading still worked because the
candidate could type the transcript by hand, which is why this survived unnoticed.

**Cause.** `ai-interview`'s `transcribe` action sent the recording to Gemini through its
**OpenAI-compatibility layer** as an `input_audio` content part. That layer accepts only two
container formats:

```
Invalid audio format "webm" for audio generation. Valid formats are: [wav, mp3]
```

The browser records `video/webm` (`new MediaRecorder(stream, { mimeType: "video/webm" })`), so the
call was rejected **400 every single time**. The fetch fallback then walked the remaining providers —
`openai` has **no api_key** in `llm_provider_configs`, and `nvidia`'s nemotron is **text-only** — and
whatever text came back contained no JSON, so `extractJson` threw and the function returned a **500
`No JSON found`**. The real reason never reached the UI.

**Fix.** Gemini's **native** `generateContent` endpoint *does* accept `audio/webm` inline data —
confirmed against the live API with a real WebM/Opus clip before writing any code. Transcription now
calls it directly via `transcribeAudioWithGemini()` in `_shared/llm.ts`.

Three details worth keeping:

- **The stored `base_url` points at the shim.** `llm_provider_configs.base_url` for gemini is
  `https://generativelanguage.googleapis.com/v1beta/**openai**`; the helper strips the trailing
  `/openai` to reach the native API. Don't "fix" that column — the chat path needs the shim.
- **The JSON wrapper was the trap.** The old prompt asked the model to reply
  `{"transcript":"..."}`, so *any* provider failure became the misleading `No JSON found`.
  Transcription now takes plain text, and when both paths fail the function returns **502 with the
  provider's own message**, so the toast says something actionable.
- **The chat-completions path is kept as a fallback** for the wav/mp3 inputs it can genuinely handle.

**Verified on UAT** through both input modes — inline `audioBase64`, and the `storagePath` mode the
interview page actually uses (server downloads from the `interview-recordings` bucket) — each
returning 200 with an accurate transcript of a real spoken clip. `generate` and `grade` still 200.
Tests 370 passed / 371 (the one failure is the standing stale `LLM_PROVIDER_TIMEOUT_MS` literal in
`llmFallbackCoverage.test.ts`).

**Note on the checkout:** it was **32 commits behind** origin/main when this was written (heavy
upstream activity that day, including a default-model bump to `gemini-3.6-flash`). The fix was
committed, rebased onto latest main, pushed, and only then redeployed — `git fetch` before assuming
the UAT box is current.

## 2026-08-31 — "we have 24k videos but they don't show": there were none

Reported against `Banking - AML Basics` (`5d7bd4c6-…`) — the module's **Videos** tab was empty
despite a belief that ~24,000 YouTube videos already existed in the app. Measured, rather than
assumed:

| Store | Rows | Real watchable videos |
|---|---|---|
| `admin_module_topics.suggested_videos` (what the Student Journey reads) | 555 | **0** |
| `topics.video_url` (legacy) | 532 | **22** — 505 are `youtube.com/results?search_query=…` placeholders |
| `curriculum_videos` / `video_lessons` / `curriculum_topics` | 0 / 0 / 0 | — |

**There is no 24k video store in this database.** The largest table of any kind is
`assessment_responses` at ~11k rows. The belief almost certainly comes from the **505 placeholder
rows**, which look populated in the DB but are YouTube *search* links, not videos —
`getYouTubeId()` returns null for them, so the panel renders "no videos". This is not a display bug:
the module genuinely had nothing linked.

**Where the placeholders come from — and the trap.** `ai-video-suggest` returns a *fallback* payload
(`{video_url: "…/results?search_query=…", fallback: true}`) instead of erroring when its checker
can't verify a video. Anything that writes that response without gating on
`isPersistableVideoSuggestion()` mints another dead placeholder. **Never store a `results?search_query`
URL.**

**Fixed / done:**

- Deployed the current `ai-video-suggest` (repo 395 lines; the running copy was a stale 304-line
  build) plus `_shared/youtube-video-validator.ts`, **which was not deployed at all** — so the
  deterministic metadata checker had never run on UAT.
- Verified the YouTube Data API key in `llm_provider_configs` (`provider_key='youtube'`) works — a
  live `search.list` returns 200.
- Backfilled `Banking - AML Basics`: **9 of 15 topics** now carry real `watch?v=` URLs, confirmed
  through the candidate's own PostgREST read (RLS-scoped), which is exactly what the Videos tab
  fetches. The other 6 returned the search-query fallback and were **deliberately not written**.

**Backfill tool:** `~/banking-sb/backfill-topic-videos.sh <module_id>` on the UAT box. It calls the
maker→YouTube→checker pipeline per topic and writes only approved `watch?v=` URLs; it stops early if
YouTube reports quota exhaustion. Two shell traps were hit writing it and are fixed in the saved
copy: both `curl` and `docker exec -i` **consume the loop's stdin**, silently ending the `while read`
after one iteration (it reported "linked=1" on a 15-row module twice before this was spotted).

**The binding constraint for a full backfill is YouTube quota, not time.** `search.list` costs 100
units against a default 10,000/day project quota, i.e. **~100 topic resolutions per day**, and
`ai-video-suggest` may issue up to 3 searches per topic. **546 topics still have no video**
(`Banking - Key Duties…` 21, `Banking - AML/KYC…` 17, `Cloud Computing Fundamentals` 15, …), so
completing them needs either a raised quota in the Google Cloud console or several days of batched
runs. The 505 legacy `topics.video_url` placeholders are a separate re-resolution job.

### 2026-08-31 (same day) — full backfill attempted, stopped by YouTube quota at 17 topics

Ran `~/banking-sb/backfill-all-topic-videos.sh` across all 555 module topics. It linked **17** before
the project's YouTube **daily search quota** ran out:

```
"Quota exceeded for quota metric 'Search Queries' and limit 'Search Queries per day'
 of service 'youtube.googleapis.com' for consumer 'project_number:167734609581'"   HTTP 429
```

| Module | Linked / topics |
|---|---|
| Banking - AML Basics | 9 / 15 |
| Advanced Banking | 5 / 9 |
| AI Agents | 2 / 4 |
| AI Agents & Workflow Automation | 1 / 10 |
| **Total** | **17 / 555** |

**The failure mode is silent and worth knowing.** `ai-video-suggest` catches the YouTube 429 and
returns its normal fallback payload with `reason: "No YouTube videos found for generated queries"` —
the words *quota*, *429* and *rateLimitExceeded* never appear in the function's response. A caller
watching for quota strings therefore sees nothing and keeps going; the run produced **154 skips** in
a row before this was spotted by querying the YouTube API directly. Note the reason string is
`rateLimitExceeded` / `RESOURCE_EXHAUSTED`, **not** the `quotaExceeded` / `dailyLimitExceeded` most
guards look for.

The script now probes `youtube/v3/search` directly whenever it sees that fallback and aborts the run
on a real quota error, so a rerun stops in seconds instead of walking the whole list.

No placeholders were written at any point (`placeholders = 0`) — skipped topics were left empty
rather than filled with `results?search_query=` URLs.

**To finish the remaining 538 topics**, one of:
1. Raise **Search Queries per day** for project `167734609581` in the Google Cloud console
   (default 10,000 units/day ÷ 100 per search ≈ 100 searches, and the function may issue up to 3 per
   topic — so ~33-100 topics/day at default). Then a single run completes it.
2. Rerun the script daily; it skips already-linked topics, so it resumes where it stopped.

Quota resets at **midnight Pacific**.

### 2026-09-01 — second API key, +32 topics, exhausted again at 49/555

A second YouTube API key (`AIzaSyBKcVhGAp…`, a different Google Cloud project) was supplied and
written into `llm_provider_configs.api_key` for `provider_key='youtube'`. The previous key
(`AIzaSyAYeE6qO1…`) is preserved in that row's `metadata.previous_api_key_2026_08_31`. The edge
function picks the key up from the DB at call time — **no redeploy or restart needed**.

Run linked **32 more topics** before that key hit the same daily wall — total now **49 / 555
linked, 506 pending, 0 placeholders**.

**The important correction to the earlier note:** the ~50% skip rate observed on 2026-08-31 was
**not** the quality checker rejecting videos — it was quota exhaustion being reported as
"No YouTube videos found". With fresh quota the real rate is **32 linked / 4 skipped (89%)**. So
throughput per quota-day is ~33 topics attempted and ~30 linked, not ~17.

The fixed quota guard worked as intended: the run stopped at topic #37 with
`QUOTA EXHAUSTED … rerun tomorrow` instead of walking the remaining 500 producing false skips.

Modules fully done: `AI Agents & Workflow Automation` (10/10), `AI Tools for Candidates` (5/5),
`AI & social responsibility` (4/4), `AI SaaS Development` (4/4), `AI Agents` (4/4).

**Each key is its own 10,000-unit/day bucket**, so rotating a key from a *separate, legitimately
owned* project is the only way to get more throughput per day short of Google approving a quota
extension. At 301 units/topic that is ~33 topics per key per day; 506 pending ≈ **17 key-days**.
Quota resets midnight Pacific.

### 2026-09-01 — 100 / 555 linked; the "raised" quota did NOT take effect

Ran the backfill to exhaustion on **both** keys. Total is now **100 linked / 455 pending /
0 placeholders**.

**The quota increase was not in effect on either project.** Both keys hit
`Search Queries per day` at the usual ~33-topic mark, which is the untouched 10,000-unit default:

| Key | Project | Topics before exhaustion |
|---|---|---|
| `AIzaSyBKcVhGAp…` | `438222755561` | ~25 |
| `AIzaSyAYeE6qO1…` | `167734609581` | 38 (26 linked) |

So a YouTube quota-extension request either had not been approved yet, or was filed against a
different project. **Verify the fix by project number**, not by the console showing a new value —
the 429 body names the project (`consumer 'project_number:…'`), which is the only reliable check.

**The two keys are separate daily buckets and can be alternated.** When one 429s, swapping
`llm_provider_configs.api_key` to the other resumes immediately — the edge function reads the key
per call, so no restart or redeploy. That doubled today's throughput (74 → 100).

**Success rate with real quota is ~70-89%**, not the ~50% first assumed (that figure was polluted by
quota-induced skips). Today: 26 linked / 38 processed, and earlier 32/36.

**Do not be alarmed by two `backfill-all-topic-videos.sh` PIDs** — the script's
`while … done < <(psql …)` process substitution forks a second copy of the script under the same
name. It is one run, not a duplicate. Distinguish real concurrency by counting
`=== backfill started` markers in the log, not by `pgrep -c`.

**The log is append-only across runs** (`tee -a`), so `grep -c '^OK'` counts *all history*. Rotate
it (`mv backfill-all.log backfill-all.log.hist-$(date +%H%M%S)`) before a run, or count only after
the last start marker, otherwise progress looks stalled when it is not.

Modules now fully covered: `Banking - AML in Practice` 12/12, `Banking - AML Attributes` 12/12,
`AI Agents & Workflow Automation` 10/10, `Advanced Banking` 9/9, plus 8 smaller AI modules.

## 2026-09-03 — redeployed to `d579c84` (17 commits, 5 migrations)

17 commits forward from `4d88c18`. Trainer curriculum delivery, a `super_admin` role, privileged
admin menu access, student platform-usage reporting, and a legacy topic video library.

| Check | Result |
|---|---|
| Migrations | 5 applied, `--single-transaction`, no errors |
| Destructive statement | one dedup `DELETE` on `curriculum_assignments` — table was **empty (0 rows)**, so nothing removed |
| Schema verified | `curriculum_assignments.student_user_id`/`student_profile_id`, `super_admin` enum value, `student_usage_daily`, `uq_curriculum_assignments_student_user` all present |
| Edge functions | 3 changed synced; **2 were missing from the deployment entirely** (`candidate-otp-login`, `generate-curriculum-video`) and were deployed — 84 → 86 dirs |
| Frontend | rebuilt, served `index-D7UQOY7I.js` matches fresh `dist`; 19 self-hosted `/sb` refs, no data-plane leak |
| Containers | 7/7 up, db healthy; PostgREST restarted for the new columns |
| Logins | candidate/trainer/admin all 200; `9820065335` driven through the real UI to the student console |
| Prior fixes | OTP-reset guard still refuses correctly; interview transcription still 200 |
| Tests | **402 passed / 403** |
| Rollback | `~/banking-predeploy-20260903T083834Z/` (public-schema dump + env) and `dist.bak-predeploy-20260903T083834Z` |

**`pg_dump` of the whole DB fails as `banking_owner`** — `permission denied for schema _realtime`
while taking the LOCK. Use `-n public`, which is what these migrations touch anyway.

**Two upstream test-suite changes worth noting:**

- The long-standing stale `LLM_PROVIDER_TIMEOUT_MS = 15000` failure in `llmFallbackCoverage.test.ts`
  is **fixed upstream** — that file now passes 10/10. It should no longer be waved off.
- A **new** failure took its place: `src/test/videoAutoLink.test.ts > persistTopicVideo > writes
  video_url on legacy topics and reports failures` (`expected "spy" to be called with { table:
  'topics', … }`). It is upstream's, from this release's own `ae872f8` / `b196f75` "curriculum
  YouTube playback" work — no local source was modified during this deploy. Not a deploy regression,
  but it is a real red test on `main`.

**The `mcp/index.ts` local patch came back.** Upstream regenerated that bundled file to
`@lovable.dev/mcp-js@0.26.2`, undoing the `0.26.3` pin that was committed earlier. The working tree
kept `0.26.3` and the deployed copy was resynced from it, because `0.26.2` is what fails to boot.
Expect this to reappear on any release that regenerates the Lovable MCP bundle — check it after
every pull.

`package-lock.json` had to be discarded (`git checkout --`) before the pull would proceed; it only
ever holds npm `libc`-field noise from the older npm on this box.

## 2026-09-03 — console errors on the module page: two real bugs, one benign

Three distinct errors were visible on `/journey/student/tech?tab=modules`. They are unrelated.

### 1. `student_module_progress` 400 ×2 — prerequisite lookup queried columns that do not exist

`PrereqCard` in `src/components/module/ModulePrerequisites.tsx` selected **`is_completed`** and
filtered on **`user_id`**. The table has neither — the columns are `completed` and `student_id` —
so PostgREST answered 400 (`column student_module_progress.is_completed does not exist`, with a hint
naming the right column). One request per prerequisite card, hence two in the console.

**The failure was invisible in the UI**: the result only toggles a tick, so a prerequisite the
candidate had already completed simply rendered as incomplete. Nobody would report it as a bug.

Fixed in `b554217`. `student_id` is read from **sessionStorage `"studentId"`** rather than derived
from `user.id`, because that is what the writer uses (`ModuleVideosPanel`, set by
`TechStudentJourney`). That value is the students-row id when a students row exists and **falls back
to the auth user id when it does not** — which is why the column holds a mix: of 263 rows, 140 match
`auth.users.id` and 123 match `students.id`. Filtering by `user.id` would have missed whichever rows
the writer stored under the other identifier.

**Follow-up bug the first fix introduced, then fixed in `727cbea`:** `(student_id, module_id)` has
**no unique constraint** and real duplicates exist — **9 pairs across 144 rows, one pair with 14
rows** — so the `maybeSingle()` answered **406 PGRST116** instead. The query now orders
completed-first and takes one row. Pinned by `src/test/modulePrerequisitesProgress.test.ts`.

### 2. `update-sms-gateway` 401 — deployed function was 10 lines behind and used a spoofable gate

The **deployed** copy gated on a client-supplied header:

```ts
const ADMIN_EMAILS = new Set(["prakash.chinnadurai@gmail.com"]);
const adminEmail = (req.headers.get("x-admin-email") || "").toLowerCase().trim();
if (!adminEmail || !ADMIN_EMAILS.has(adminEmail)) return json(401, …);
```

Any admin whose email was not that one literal got 401 — including `demo.admin@bankready.app` with a
perfectly valid JWT. **The same token worked on `admin-user-actions`, which is how the drift was
spotted:** if one admin function accepts a token and another rejects it, suspect a stale deployment
before suspecting the token.

The repo already had the fix (JWT + `user_roles` admin check). Synced it. Verified: admin **200**,
non-admin candidate **403 "Admin role required"**, spoofed `x-admin-email` with no JWT **401**. The
old gate was trivially bypassable by setting one request header, so this closes that too.

### 3. YouTube player handshake

The YouTube widget sends its handshake to the embed frame. A new iframe initially shares the LMS origin. Since v1.1.79 the module player starts the YouTube API handshake after the embed loads, sets the LMS origin on the embed URL, and enables its controls when the player reports ready. See the 1 December release entry below.

**Also still open (not touched):** `InstituteAnalytics.tsx`, `InstituteDashboard.tsx` and
`InstituteStudentManager.tsx` all filter `student_module_progress` on **`institute_id`**, which does
not exist on that table either — a guaranteed 400 on institute dashboards, same class of bug,
different screen. Left alone because the right fix (join through `students`, or add the column) is a
design decision rather than a rename.

## 2026-09-04 — redeployed to `473cd03` (5 commits pulled, then 3 fix commits) — two security regressions caught and reverted before shipping

5 commits forward from `727cbea`: CORS on OTP login, an Assessment Reports student menu, a
candidate-not-found fallback, and a "Fix SMS gateway auth" commit that was reviewed line-by-line
before deployment because its own diff looked wrong.

### Two real security regressions were caught and NOT deployed

**1. `update-sms-gateway` — the spoofable admin bypass came back.** The incoming commit replaced
the JWT + `user_roles` admin check (fixed 2026-09-03, see above) with a fallback: when no
`Authorization` token is present, it trusts a client-supplied `x-admin-email` header outright. Any
caller could set that header to any admin's address and reach SMS gateway settings with zero
authentication — the exact hole the earlier fix closed. It also doesn't compile as written:
`adminEmail` is declared `const` inside the `else` block and assigned without declaration in the
`if` branch above it, which throws at runtime for the no-token path. **Reverted** — restored the
JWT-only version.

**2. `previewAuthStorage.ts` — session token broadcast to any origin.** Changed
`window.parent.postMessage(msg, origin)` (looped over `editorOrigins`, a validated allowlist) to
`window.parent.postMessage(msg, '*')` — directly under a comment reading *"targetOrigin per trusted
editor origin, so a session token never reaches an arbitrary embedder."* The wildcard defeats
exactly the protection that comment describes; any page that embeds the app as `window.parent` could
read the brokered Lovable-preview session token. **Reverted** to the per-origin loop. This file is
marked "automatically generated. Do not edit it directly" — the generator itself produced the
regression.

Both reverts pushed as `c81721d`, with the legitimate part of that commit
(`student_module_progress.last_accessed` on save) kept.

### One real syntax bug found and fixed

`generate-candidate-path`'s new "candidate not found → beginner path" branch was missing its closing
brace **and** a return statement. Execution fell through into the found-candidate code path — which
queries `student_solved_challenges` keyed on `candidate.name` while `candidate` was still null in
that branch. `src/test/edgeFunctionSecurity.test.ts` (parses every edge function entrypoint) caught
it: `TS1005 'try' expected` / `TS1472 'catch' or 'finally' expected`. Fixed by closing the block and
adding `return new Response(JSON.stringify({ success: true, path }), ...)`, matching every other
branch's response shape. Verified live: an unknown `candidateId` now returns 200 with a real
beginner path instead of throwing. Pushed as `af0fd4d`.

### One RBAC gap found and fixed

`src/test/menuRbacReconciliation.test.ts` failed: the new `assessment-reports` menu key (added to
`AppSidebar.tsx` / `candidateAccess.ts` by the "Add Assessment Reports menu" commit) was never added
to `20260717203000_commercial_plan_menu_rbac_mapping.sql`, so it had no per-plan access row — every
other student menu item has one. Added, gated the same as `my-analytics` (excluded from free tier,
included from beginner up). **Note the test reads one specific migration file by path, not a live DB
query** — a standalone new migration file satisfies the DB but not the test; the fix has to land in
that seed file's own `values` list. Applied directly to the live DB (idempotent `ON CONFLICT`
upsert) and added to the seed migration for the next fresh environment. Pushed as `473cd03`.

### Standard checks

| Check | Result |
|---|---|
| Migration (`supabase/fix_student_usage.sql`, loose file not under `migrations/`) | fully idempotent against current state — `students`/`student_usage_daily`/`record_student_usage` already existed with matching shape from the 2026-09-02 release; effectively a no-op confirming consistency |
| Edge functions synced | `candidate-otp-login`, `generate-candidate-path` (post-fix); `update-sms-gateway` deliberately **not** synced from origin |
| Frontend | rebuilt (`index-ClWmF_mQ.js`); hash matches the 42P10-fix build since the RBAC change is DB-only |
| Tests | 406 passed / 407 — the one failure is the standing upstream `videoAutoLink` issue |
| Logins | candidate driven through the real UI to `/dashboard`; "Assessment Reports" now renders in the sidebar |
| Auth regression re-verified post-fix | admin JWT → 200; spoofed `x-admin-email` with no token → 401 |
| Rollback | `~/banking-predeploy-20260904T083302Z/` + `dist.bak-predeploy-20260904T083302Z` |

**Process note:** this release is the reason to actually read a "fix" commit's diff before deploying
it, not just its message — a commit titled "Fix SMS gateway auth" reintroduced the exact
vulnerability an earlier fix had closed, and "Fix candidate not found 404" shipped a syntax error
that would have taken the function down for every caller, not just the 404 case.

## 2026-09-05 — pulled `e0d0303`, test-only, no redeploy action needed

1 commit forward from `473cd03`: "Add Assessment Reports navigation tests and student journey
enhancements to E2E test suite" — adds `tests/e2e/student-journey.spec.ts` (a mocked-fixture
Playwright spec) and a committed `test-results.txt` binary artifact. **No migration, no app source,
no edge function.**

Pulled clean, `.env` untouched. No frontend rebuild or function restart performed — nothing shipped
to users changes when only a test file lands. Verified anyway: `npx vitest run` still 406/407 (same
standing `videoAutoLink` failure, unaffected), all 7 containers up, site/REST/auth all 200, served
bundle hash unchanged (`index-ClWmF_mQ.js`, expected since no source changed).

Worth a nudge to the team: `test-results.txt` is a binary Playwright output artifact committed
straight to `main` — that's normally `.gitignore`d, not tracked, since it's regenerated on every
run and only bloats history. Not fixed here since it's a repo-hygiene call, not a deploy blocker.

## 2026-09-07 — "Generate quiz" never worked: UUID module id into a bigint column (`9c4924b`)

"Generate quiz" on a module video always failed with the generic
**"Edge Function returned a non-2xx status code"**. Calling
`generate-lesson-video-quiz` directly exposes the real error the UI swallows:

```
invalid input syntax for type bigint: "0eb1c470-098d-425d-a9d7-3868a4e03ce4"
```

`video_lessons.module_id` is **bigint** — it holds ids from the legacy *numeric* module catalog, and
`generate-uploaded-video-mcqs` / `VideoMcqManager` both type it `number | null`. But
`InModuleVideoQuiz` on the Student Journey passes the **UUID** of an `admin_modules` row.

The function had `const moduleId: number | null = body?.moduleId ?? null` — **a compile-time claim
only.** Deno does not validate the request body, so the UUID string went straight to Postgres. The
insert is the *first* write in the flow, so every call died before any generation work:
`video_lessons` was **empty (0 rows)** — this path had never once succeeded.

Fixed by coercing rather than trusting the annotation: a genuinely numeric id still populates the
bigint column, and a non-numeric one is preserved as `metadata.source_module_id` instead of being
silently dropped, so the lesson stays traceable to its module. **The column and the other two
writers were left alone** — the numeric contract is intentional for the legacy catalog, so changing
the column type would have broken them.

Verified with the exact failing payload: **HTTP 200**, lesson row created with `module_id` null and
`source_module_id` = the UUID, `generation_status: success`, **8 MCQs** persisted. Probe row and its
questions deleted afterwards (`video_lessons` back to 0).

**Pattern worth noting:** this is the third Banking bug in a row where a TypeScript annotation on an
edge-function request body was mistaken for validation. Deno edge functions receive untrusted JSON;
`const x: number = body?.x` proves nothing at runtime.

### Same deploy — 22 upstream commits, 2 migrations

Rebased onto 22 commits that landed mid-work (none touched the quiz function). Applied
`20260904143000_assessment_reports_menu_access` and
`20260906090000_release_readiness_high_priority` — only idempotent `drop policy if exists`
recreations, no data deletion. Synced 5 changed functions; frontend rebuilt (`index-7wATd1Lx.js`).

**Both earlier fixes survived upstream this time:** `update-sms-gateway` still has the JWT +
`user_roles` gate (`x-admin-email` now appears only in the CORS allow-list, not the auth path), and
the `generate-candidate-path` syntax fix is intact. The `mcp@0.26.3` local patch also still holds.

**Test suite moved to 435/436.** The long-standing `videoAutoLink` failure is now fixed upstream; a
different one took its place: `authLockRegression.test.ts` asserts
`TIMEOUT = 600` / `RETRY_DELAY = 100` in `previewAuthStorage.ts`, but upstream commit `e832518`
("Work in progress") raised them to **2000 / 250**. Worst-case broker wait goes from 1.3s to 4.25s —
still under GoTrue's 5s lock-recovery window, so the test's *stated intent* holds while its literals
no longer match. **Not touched**: it is an upstream WIP change, the code path is inert outside
Lovable preview hosts (it returns `localStorage` unless on a preview zone *and* framed), and whether
4.25s is acceptable or the literals should be updated is their call.

## 2026-09-07 — "YouTube returned no playable video links" was an exhausted quota (`74db0f2`)

"More YouTube videos" on a module showed **"YouTube returned no playable video links"**. The
video catalogue was fine; the daily YouTube quota had been spent. **The banking key had already been
swapped to a fresh one (`AIzaSyBw9UaMng…`) by the time this was investigated**, so the symptom had
self-resolved — `ai-video-suggest` returns 5 valid `watch?v=` URLs again, and `getYouTubeId` parses
all 5 correctly. Nothing was wrong with the parser or the videos.

Two defects made an expired allowance look like a broken feature, both now fixed:

**1. Only 403 was treated as quota.** `ai-video-suggest` checked `response.status === 403`, but
YouTube reports a spent daily allowance as **429 `rateLimitExceeded` / `RESOURCE_EXHAUSTED`**
(observed directly against the live API several times this session). A real exhaustion therefore hit
`continue` and ended at the generic *"No YouTube videos found for generated queries"*. Now matches
403, 429, **and** the quota markers in the response body, reporting *"YouTube daily quota exhausted -
resets at midnight Pacific"*.

**2. The UI threw away the explanation.** In `mode: "bulk"` the fallback is
`{ best: fallback, alternatives: [fallback] }` — so `alternatives` is **non-empty** and passes the
frontend's `!data?.alternatives?.length` guard, but every entry is a `results?search_query=` URL that
`getYouTubeId` correctly refuses. That left 0 videos and the generic message, while the function had
already put the real cause in `verification.reason`. `ModuleVideosPanel` now surfaces that reason.

**This is the third occurrence of the same trap** in this codebase — a YouTube 429 surfacing as a
misleading "no videos" message (the others: the module-video backfill script, and PilVidya's
curriculum videos). Fixed in the shared paths rather than at the call site.

**Not verified against a live 429** — forcing one would mean deliberately exhausting the quota and
breaking the feature for real users. The old key's quota had already reset, so it could not be used
to reproduce. The happy path was regression-tested: 5 alternatives, 5 parseable watch URLs.

Also confirmed in the same screenshot: the 2026-09-07 quiz fix is working — the module showed
**"8 questions ready"**.

## 2026-09-07 (later) — "Checker agent rejected candidates" is non-determinism, not a broken catalogue (`b5262ee`)

After the quota-message fix above started surfacing the real reason, the message became:

> Could not fetch more videos: Checker agent rejected candidates: None of the candidate videos cover
> 'The Dual Nature of Financial Systems', which is a critical part of the requested topic...

**That is the improved error reporting working** — but it exposed the actual cause.

Topic titles in these AI-generated modules follow **"Concept: editorial framing"**. The Quantum
Physics module (`0eb1c470…`, a physics module inside a *banking* app) has:

- `Wave-Particle Duality: The Dual Nature of Financial Systems`
- `Entanglement: Interconnectedness in Global Financial Systems`
- `Heisenberg Uncertainty Principle: The Trade-off in Financial Information`
- `Superposition: Navigating Probabilistic Outcomes in Banking Decisions`

No real YouTube video covers the grafted-on finance framing, so the checker agent — **an LLM** —
judges these borderline titles **inconsistently**. Measured directly on the reported topic:

| Run | Hybrid title | Concept only |
|---|---|---|
| 1 | rejected | — |
| 2 | rejected | — |
| 3 | 2 playable | — |
| — | — | **5 playable, reliably** |

So it was a **coin flip (~2 in 3 failing)**, not a broken feature — which is exactly why it looked
intermittent to the reporter and why it had "fixed itself" between screenshots.

**Fix:** when the full title yields no approved candidates, `ModuleVideosPanel` retries **once** with
the text before the colon and uses that result if it produces videos. The retry goes through the same
verification pipeline, so it recovers from an over-strict pass **without weakening any check**, and it
never fires for titles lacking that pattern.

**Deliberately not addressed:** whether a Quantum Physics module with finance-flavoured topic titles
belongs in a banking app at all. That is an editorial/content decision, not something to paper over in
video search — flagged for the team rather than silently "corrected".

**Diagnostic note:** when an LLM-judged step reports a plausible-sounding rejection, run it 3+ times
before believing it. Both this and the earlier quota trap presented as deterministic feature failures
and were not.

## 2026-09-07 (later still) — LLM checker + relevance gating disabled for ai-video-suggest (`ca1516b`)

Requested: *"skip the video checker and stick with maker as of now."* **Two** layers were rejecting
candidates, and skipping only the first was not enough:

1. **The LLM checker agent** — non-deterministic on hybrid titles (rejected 2 of 3 identical runs).
2. **The deterministic RELEVANCE gate** — this became the new failure once the LLM checker was off.
   `overlapRatio` divides matched tokens by the number of **topic** tokens, so
   `"Wave-Particle Duality: The Dual Nature of Financial Systems"` is diluted by words no real video
   can match (*financial, systems, nature*), pushing genuine physics videos below the score-35 bar.
   A 4-run check still failed twice with *"No public, embeddable, topic-relevant videos passed
   verification"*.

**Still enforced:** public, embeddable, not-live, sane-duration. An unplayable video can never be
attached. The relevance score is still computed and still **ranks** results — it just no longer
rejects.

**One switch: `AI_VIDEO_LLM_CHECKER`.** Unset (current) = maker-only. `on` = previous behaviour (LLM
checker + full relevance gating), no code change required.

`relevanceGating` is **opt-out on the shared validator, defaulting to true**, so
`generate-trainer-curriculum` and `src/test/youtubeVideoValidation.test.ts` keep strict behaviour —
only `ai-video-suggest` opts out.

**Result:** the reported topic returned **5 playable videos on 5 consecutive runs** (previously
failing ~2 in 3), all confirmed public + embeddable against the YouTube API.

**The trade-off, accepted deliberately — worth knowing before this is called "fixed":** without
relevance gating, hybrid titles pull in videos matching the *finance* half rather than the concept.
That same verified run returned **"The Dual Nature of Bitcoin"**, **"The Green Dot and the dual
system"**, **"Efficient Market Hypothesis"** and **"The Keynesian Beauty Contest"** alongside one
genuine photoelectric-effect lesson. Reliability was chosen over precision; **the durable fix is the
topic titles**, not the search pipeline. If precision matters more later, set
`AI_VIDEO_LLM_CHECKER=on` and fix the titles instead.

## 2026-09-09 — redeployed to `1d1d81b` (student journey and challenge workflow)

Banking UAT moved 15 commits from `ca1516b` to `1d1d81b`. The release adds resumable module
navigation, completion certificates, challenge integration and an explicit **Save Challenges**
action; it also repairs the candidate-home route, candidate mobile normalization, OTP/password-reset
handling, lesson-video quiz generation, assessment difficulty handling, and text fallback when an AI
model cannot accept image input.

Migration `20260811113000_add_difficulty_to_assessment_questions.sql` applied transactionally. It
adds the non-null `assessment_questions.difficulty` column constrained to `Easy`, `Medium`, or
`Hard`, defaulting existing rows to `Medium`. Verified after application: 919 existing questions,
all 919 `Medium`; no rows were removed or rewritten beyond the defaulted new column.

Changed edge functions (`candidate-otp-login` shared helper, YouTube validator,
`generate-lesson-video-quiz`, and `request-password-reset`) were synchronized. The UAT-only MCP
patch remains in place: `@lovable.dev/mcp-js@0.26.3` and project ref `banking-uat-selfhosted`.

Verification: build succeeded; 7/7 self-hosted backend containers are up and the database is
healthy; site, candidate login, REST, and Auth health return 200. A real fresh-browser candidate OTP
login (`9820065335` / `1234`) reached `/candidate/home`, and admin login reached `/admin`, with zero
page errors, zero `/sb` API errors, and zero hosted-Supabase requests. Unit/security suite retains
the same single stale `authLockRegression` assertion (435/436 baseline); its generated preview-only
timeout literal changed upstream, while the runtime path remains below GoTrue's lock recovery
window.

Rollback snapshot: `~/banking-predeploy-20260909T140819Z/` (database dump, function archive,
previous `dist`, env, source SHA, and local patch diff).

## 2026-09-10 — lesson-video quiz generation compile failure fixed (`556b2ea`)

`generate-lesson-video-quiz` returned HTTP 500 for every video because its AI-response parsing
block had been duplicated, redeclaring `aiJson` and `args` in the same scope. The edge worker could
not compile (`SyntaxError: Identifier 'aiJson' has already been declared`). Commit `556b2ea`
removes the duplicate six-line block; there is no schema migration or frontend change.

The corrected function was synchronized to Banking UAT and verified through the public gateway:
an end-to-end request returned HTTP 200 with a lesson id and two generated questions. The probe
lesson and its questions were deleted afterward. All seven `banking-sb-*` containers remained up,
the database remained healthy, and site/Auth health returned 200.

Rollback snapshot: `~/banking-predeploy-20260910T091638Z/` (previous function archive, UAT env,
source SHA, and local patch diff).

## 2026-09-12 — redeployed to `63a49d2` (student credits and coding persistence)

Banking UAT advanced eight commits from `556b2ea` to `63a49d2`. The frontend adds the student
credits dashboard/link and awards ten credits from the module-completion path. The
`student_credits` table and `award_module_completion_credits(uuid, integer)` RPC were applied, and
the coding-challenge persistence migration was reconciled against the already richer UAT tables.

Three incoming scripts were deliberately not executed verbatim: the duplicate assessment baseline
would recreate already-established objects/policies; `20260911131000` targets nonexistent
`public.storage_buckets` instead of self-hosted `storage.buckets`; and the two RLS/function
hardening scripts contain incompatible `has_role(uuid,text)` calls plus invalid PostgreSQL policy
syntax on a function. Their transactions were preflighted and rolled back without partial changes.

The frontend was rebuilt on UAT and serves `index-B3-bR9Wx.js`. Site/Auth health return 200, all
seven backend containers are up, and the database is healthy. Rollback snapshot:
`~/banking-predeploy-20260912T090241Z/`.

## 2026-09-16 — `bulk-export-worker` re-ran a job forever (~300 Gemini calls/hour); fixed in `f3c706f`/`6295e0a`, UAT routed through the LiteLLM gateway

**Symptom (hosted project):** Google AI Studio showed a flat ~340K input tokens/hour on
`gemini-3.6-flash` for 18+ hours. Every request body started with
`Evaluate banking job readiness.\nCandidate: … Assessment: Banking - AML and KYC …` — the
per-attempt "job readiness" prompt built in `supabase/functions/bulk-export-worker/index.ts`
(Assessment Analytics → Bulk Export PDF/Excel). Model was `gemini-3.6-flash` because the hosted
project has no usable gemini row in `llm_provider_configs`, so `_shared/llm.ts` falls to the env
`GEMINI_API_KEY` with `PROVIDER_DEFAULTS.gemini.model`.

**Root cause:** the worker is cron-invoked every minute, picks a `pending` job or a `running` job
whose `heartbeat_at` is > 3 min old, processes a 20-attempt chunk (one LLM call per attempt) and
writes progress. Every `bulk_export_jobs` write ignored its `{ error }` (supabase-js does not
throw), and `max_attempts` was only enforced on a path `Promise.allSettled` can never reach. If the
chunk/finalize write failed — or the isolate was killed before persisting — the job stayed
`running`, went stale, and was re-picked indefinitely: 20 calls every ~4 min = 300/hour, ~1.1K
tokens each. UAT still holds two rows from the hosted era with `total = 1` and
`attempts = 14976 / 15058` (2026-07-02 → 08-09, when `processed_results` did not exist yet).
`Cancel` in the admin panel was also clobbered by an in-flight invocation writing `running`/`pending`.

**Fix (`main` `f3c706f` + `6295e0a`):**
- every `bulk_export_jobs` write goes through `updateJob()` — a failed write fails the job;
- stale-heartbeat recoveries count against `max_attempts` (a chunk that persisted normally comes
  back as `pending` and does not count) → `failed` with
  `abandoned after N failed recoveries at <progress>/<total>`;
- all writes carry `.neq("status","cancelled")`, and a job fetched by `job_id` that is no longer
  `pending`/`running` is skipped;
- `_shared/llm.ts`: a provider row whose `provider = 'litellm'` gets the header
  `x-litellm-tags: service:banking-app,module:<feature>` so the gateway attributes the call.

**UAT (deployed 2026-09-16, `~/banking-sb/sync-functions.sh`):** `llm_provider_configs` has a
per-feature row `application_feature = 'bulk-export-worker'`, `provider = 'litellm'`,
`base_url = https://uat.pluginlive.com/ai-gateway/v1`, `default_model = gemini-2.5-flash`,
priority 1, api_key = UAT gateway virtual key alias **`banking-app`** (`~/litellm/banking_app_vkey.txt`).
`selectFeatureConfigs` puts feature rows ahead of `global`, so only this function is routed;
everything else still uses the global gemini row. Verified: a 2-attempt export completed and both
calls appear in `LiteLLM_SpendLogs` with `request_tags = [service:banking-app, module:bulk-export-worker]`
under key alias `banking-app`; a seeded stale job with `attempts = 2` was marked `failed` with zero
LLM calls; a `cancelled` job invoked by `job_id` stayed `cancelled` with zero LLM calls.

**Hosted / PROD is NOT deployed** — nobody on the team holds credentials for `kbwjokmmzkgjwiqelrdc`.
Until it is, kill the runaway in the hosted SQL editor:
`update public.bulk_export_jobs set status='failed', last_error='killed: infinite re-pick loop', finished_at=now() where status in ('pending','running');`
(the panel's Cancel button is not enough on the old code). The authoritative call count lives only in
Google AI Studio usage-by-model for that key; the app's `llm_usage_logs` is written by the `chat`
function alone.

**Note on the UAT box:** at 04:15 UTC on 2026-09-16 the banking, pilvidya and eduspeak nginx vhosts
were unlinked and their containers removed. Banking was brought back for this deploy
(`docker compose up -d` in `~/banking-sb`, vhost re-linked); pilvidya and eduspeak were left down.
UAT has no pg_cron, so only the enqueue kick runs the worker — a job with > 20 attempts stalls after
its first chunk there (pre-existing, unchanged).

## 2026-09-19 — restored after the 09-18 teardown + redeployed to `a8c32ef` (60 commits, 8 migrations)

Banking UAT had been taken down 2026-09-18 with `docker compose stop` and the vhost unlinked. By
the next morning the stopped containers were **gone**: `/usr/local/bin/system-cleanup.sh` (root
cron `/etc/cron.d/system-cleanup`, 03:00 daily) runs `docker image prune -af` and
`docker container prune -f --filter until=24h`, so any stopped container older than a day and every
image not attached to a running container is deleted nightly. Named volumes survive (`volume prune`
without `--all` only takes anonymous ones), so `banking-sb_banking-pgdata` / `banking-sb_banking-storage`
were intact — 70 profiles, 70 auth users, 52 students, 9 trainers, all present. **"compose stop" is
not a restorable state on this box, and no rollback image survives a night.** Restore is
`docker compose up -d` in `~/banking-sb` (recreates from the compose file against the volumes).
Predeploy: `~/banking-sb/banking_uat_predeploy_20260919T143901Z.dump`,
`~/bankingjobreadiness/dist.bak-predeploy-20260919T143901Z/`, `.env.bak-predeploy-20260919T143901Z`.

**Release content:** trainer workspace & portal (`/login/trainer`, `/journey/trainer`), module
builder flow wired, trainer bulk student onboarding (`trainer_bulk_jobs` + `bulk-create-users`),
curriculum submissions with revision history, trainer diff pins, cursor-paged trainer CSV/PDF
export jobs (`trainer_export_jobs` + ten `SECURITY DEFINER` RPCs gated by
`trainer_request_allowed()`), per-module question bank (`module_questions`), curriculum
subject/topic/subtopic hierarchy, `findAndLinkMigratedStudent` fallback for students with no
email/mobile, `students.onboarded_by`, unique `students.user_id` / `trainers.user_id`.

**The `.env.local` landmine fired.** `a8c32ef` commits `VITE_SUPABASE_URL` /
`VITE_SUPABASE_ANON_KEY` for a hosted project (`pfzstzxffbentcxlrior`) in `.env.local`, which Vite
loads above `.env`. A plain `npm run build` would have shipped a UAT bundle pointing at that
hosted URL. Built instead with the three `VITE_SUPABASE_*` values from `.env` exported as **shell
env**, which outranks every `.env*` file. Bundle audit after build: the only `supabase.co`/project-ref
strings are the `AdminSecurityMigration` panel's default form value and a vendor `api.supabase.co`
constant — not endpoints; `https://banking.uat.pluginlive.com/sb` appears 10×. Do this on every
banking build from now on.

**Migrations — three needed `fixups/` (the replay mechanism where a same-basename file wins):**

| File | On UAT |
|---|---|
| `20260311153726_4dc873b4…` | **No-op fixup.** Added upstream in "Connected to Lovable Cloud" as a fresh-project baseline (`CREATE TYPE app_role`, `CREATE TABLE profiles/user_roles/modules/…`). Everything exists here from the 118-file replay and `CREATE TYPE` has no `IF NOT EXISTS`. |
| `20260919082444`, `082524` | Verbatim. Dedupes by `user_id` (0 duplicates here) then unique indexes on `students.user_id` / `trainers.user_id`. |
| `20260919083047`, `083502`, `092440` | Verbatim (`IF NOT EXISTS` throughout). |
| `20260919085510_6785f3d3…` | **Fixup.** Upstream's own `20260710120000_pil_feature_merge_compat.sql` already created stub `curriculum_submissions` / `curriculum_submission_history` / `trainer_export_jobs` with different columns (the stub `trainer_export_jobs` had `export_type` and none of `trainer_email`, `format`, the cursor columns the new RPCs insert), and this file re-creates them with bare `CREATE TABLE` — so it fails on any DB that ran the compat file, which is an upstream self-inconsistency. All three stubs were empty. The fixup is a DO-block guard that raises if any of them has rows, `DROP TABLE … CASCADE`, then the upstream file verbatim, then re-adds `trainer_export_jobs` to the `supabase_realtime` publication (`sql/04_realtime_publication.sql` had it). |
| `20260919091651_8cbeaf45…` | **Fixup**, same reason: compat stubs for `curriculum_subjects` / `curriculum_topics` / `curriculum_subtopics` (subjects/topics had no `updated_at`, yet this file attaches an `updated_at` trigger to them). Empty; guard + drop + upstream verbatim. |

`sql/03_grants.sql` + `04_realtime_publication.sql` reapplied. 87 functions synced with the 3
standing function-fixups (`main`, `mcp`, `live-session-rsvp`), 0 boot errors.

Verification: `/`, `/admin/dashboard`, `/sb/rest/v1/`, `/sb/auth/v1/health` 200; all new tables
200 through PostgREST; `candidate-otp-login` → its validation body, `bulk-create-users` → "Not
authenticated", `ai-personal-coach` / `generate-daily-practice-plan` → 400 validation (handlers
load). Headless browser on `/`, `/admin/dashboard`, `/login/trainer`, `/journey/trainer`: 0 page
errors, 0 failed requests, 0 `supabase.co` requests, 0 `/sb` ≥400.

### 2026-09-19 (later) — "migration is not done properly": full reconciliation of all 190 files

The morning pass applied only the 8 files that were *new in the diff*. That was the wrong unit of
work for this stack: `replay-migrations.sh` runs each file as one transaction and **records
nothing durable**, so `migration-run/ok.txt` / `failed.txt` were a stale 2026-08-22 snapshot
(157 of the then-files; 43 of the 44 "failures" were benign "already exists" on the first
statement — which says nothing about whether the *rest* of that file ever landed). Several
files had in fact never fully applied and nobody could tell.

**New tool — `~/banking-sb/reconcile.py`** (source of truth from now on). Walks every migration
in replay order (fixup wins over upstream), extracts what each expects to exist — tables,
columns, functions, policies, indexes, triggers, enum values, views, storage buckets — honours
later `DROP`/`RENAME`s, then diffs against the live catalog and prints MISSING grouped by file.
First run: **118 missing objects across 10 files.** After this pass: 12, all explained below.
`~/banking-sb/apply_list.sh dry|real` runs a named list of files fixup-aware (dry = each file in
a rolled-back transaction, so pre-file dependencies show as false failures there).

**What had never landed, and why:**

| File | Root cause | Resolution |
|---|---|---|
| `20260811015532` | `module_group_assignments` / `trainer_students` pre-existed as compat stubs with fewer columns → `CREATE TABLE IF NOT EXISTS` skipped, bare `CREATE POLICY` aborted the file on 08-22. `created_by`, `updated_at`, `assigned_by` never added. | fixup: explicit `ADD COLUMN IF NOT EXISTS` + `DROP … IF EXISTS` guards; rest verbatim |
| `20260811113000_assessment_tables_schema` | never applied (six `*_select_authenticated` policies missing) | verbatim |
| `20260811113000_minimal_assessment_tables` | **broken upstream everywhere**: `format('…"_%_auth_select"…')` — `%_` is not a specifier. Its table shapes (`selected_answer`, `event_type`/`payload`) also contradict hosted `types.ts` (`selected_option`, `violation_type`), so hosted never ran it either | no-op fixup |
| `20260811163000` | never applied | verbatim (admin_section_content repair) |
| `20260822041849` | failed 08-22 ("permission denied for schema extensions"), never revisited; also assumes `trainers.department/password` and `students.password` exist. So the bcrypt password trigger, `verify_trainer_password()`, `trainers_college_idx`, the four trainers policies and the reminder_deliveries fix were all missing | pre-file `20260822041848_uat_…` adds the columns; upstream verbatim |
| `20260823105238` | tables pre-existed as stubs → `student_module_progress.student_name/completed_at/score`, `student_assessment_scores.student_name/module/max_score/created_at`, `proctoring_defaults.config` never added (all present on hosted per `types.ts`) | pre-file `20260823105239_uat_…` adds them |
| `20260828133000` | never applied: **`video_generation_jobs` did not exist**, nor `curriculum_videos.media_*`/`generation_*`, the taxonomy validators/triggers, `save_module_group_mapping()` | verbatim |
| `20260829164121` | `sms_gateway_settings` pre-existed as a compat stub (`api_key_encrypted`, `settings`; none of the OTP/provider columns `candidate-otp-login` reads), file uses bare `CREATE TABLE` | fixup: guard-if-rows → drop stub → verbatim; pre-file `20260829164122_uat_…` recreates the `sms_gateway_public` view the drop cascaded away, with the four columns `update-sms-gateway/index_test.ts` specifies |
| `20260911130000` (security RLS fix) | calls `has_role(uuid, text)` which this DB never had; also bare-creates three `student_solved_challenges` policies that `20260811140000` already created → aborts on any DB incl. hosted | pre-file `20260911125900_uat_has_role_text_overload.sql`; fixup adds `DROP POLICY IF EXISTS` before each create so this file's later definitions win, except the two `practice_plans` policies the even-later `132000` redefines |
| `20260911132000` (function hardening) | **broken upstream everywhere**: `LANGUAGE plpgsql` with a bare SQL body (syntax error), `CREATE POLICY … ON <function> FOR EXECUTE` (not SQL), and a `practice_plan_tasks.student_id` predicate on a column the table has never had (ownership is via `plan_id`) | fixup: `LANGUAGE sql`, function "policy" as `REVOKE/GRANT EXECUTE`, task-read policy via `plan_id → practice_plans.student_id` (the form `20260811235500` uses) |

Remaining 12 "missing" after the pass, all intentional: the compat stub's `sms_gateway_settings.api_key_encrypted/settings` (superseded by the real hosted shape), the nine never-real columns from `assessment_tables_schema`, and a `pg_temp` function.

**Column-level boundary — `sql/05_sensitive_columns.sql`** (wired into `rebuild.sh` step 6 after
`03_grants.sql`; re-run it after any migration that adds columns to those tables). Postgres
cannot revoke one column out of a table-level grant, so upstream's `REVOKE SELECT (password)`
is a silent no-op — on hosted too. The script recomputes the allow-list from the catalog:
`students.password` / `trainers.password` hidden from **anon only** — the frontend does
`.select("*")` on both tables as the signed-in user (TrainerProfile, StudentProfilePage,
Institute*Manager, useTrainerData), so restricting `authenticated` would break those screens;
hosted behaves the same. **Residual upstream defect: signed-in users can read bcrypt hashes.**
`sms_gateway_settings`: anon sees only `provider, enabled, otp_length, otp_validity_minutes`
(the test file's spec); `authenticated` keeps the full row.

`trainer_curricula.module_id` is `text` here (today's `20260919091651` declared it so and ran
first); in upstream order `20260828133000` would have made it `uuid` FK→`modules`. Kept `text`
(superset, both rows null, hosted `types.ts` can't distinguish).

Verification: reconcile clean (12 explained); `video_generation_jobs`, `student_module_progress`,
`student_assessment_scores`, `trainers` 200 via PostgREST; anon `trainers?select=password` and
`sms_gateway_settings?select=*` → 401, `sms_gateway_public` → 200 with the four fields; triggers
`students_hash_password`, `trainers_hash_password`, `validate_trainer_curricula_taxonomy`,
`update_sms_gateway_settings_updated_at` present; functions 0 boot errors; browser E2E on `/`,
`/admin/dashboard`, `/login/trainer`, `/journey/trainer`, `/login/candidate` 0 errors / 0 hosted /
0 `/sb` ≥400. Two real trainer signups (`/auth/v1/signup` → token 200) happened mid-pass —
data counts moved 70→72 profiles, 9→11 trainers for that reason, not from the migrations.

## 2026-09-21 — redeployed to `b505d58` (19 commits, 3 migrations; RBAC Trainer filter)

Trigger: Admin → User Management → **Roles & Access** role filter listed only *All / Admin /
Taxonomy Editor / Candidate* — `trainer` was never added to the hardcoded `<Select>` in
`src/components/admin/AdminRBAC.tsx`, even though the per-row badges and the `filtered`
predicate (`u.roles.includes(filterRole)`) already handled any `user_roles.role`. Fix is one
`<SelectItem value="trainer">` (our commit `b505d58`, rebased onto upstream `abe40cb`, pushed to
`main`). Verified live headless as `demo.admin`: options now `All Roles / Admin / Taxonomy
Editor / Trainer / Candidate`; selecting Trainer → `Select all (12)`, 12 rows all badged
`trainer`, 0 page errors, 0 `/sb` ≥400.

**Deliberately NOT added:** Trainer to the per-row *Roles ▸ Assign roles* menu
(`ASSIGNABLE_ROLES` stays `admin | taxonomy_editor`). Trainer login needs a matching
`trainers` row (see *Login.tsx* trainer branch: "Trainer profile not found" + forced signOut);
granting only the `user_roles` row from RBAC would mint accounts that cannot log in. Trainer
provisioning stays on the registration → *Trainer / Teacher Journey* approval path.

**Upstream carried in (`a8c32ef`→`abe40cb`, 18 commits):** LLM hallucination-detection hook +
`RiskLevelBadge` in the AI coach widget; institute/city masters on the registration form
(`Login.tsx` now loads `institutes` + `cities` and can add new ones inline); vitest/CI scaffolding
(`.github/workflows/test.yml`, `supabase/tests/`). No edge function changed — functions not
re-synced. `package.json` change is scripts-only, no `npm install` needed.

**Migrations — 2 of 3 replayed as shipped, 1 via fixup:**

| File | UAT | Why |
|---|---|---|
| `20260919100000_institute_city_management` | applied verbatim | additive: `cities`, `institute_city` (UNIQUE institute+city), `institutes.city_id` + index, RLS admin-write via `has_role`; backfills `city_id` from the legacy `institutes.city` text |
| `20260919110000_add_admin_role_for_sms_gateway` | applied verbatim, **no-op** | inserts `admin` + `super_admin` for `prakash.chinnadurai@gmail.com` only `WHERE admin_role_count = 0`; UAT has 14 admins. Would have failed on hosted-shaped DBs lacking `super_admin` — UAT's enum already had it |
| `20260919110001_fix_super_admin_enum` | **fixup** `~/banking-sb/fixups/<same name>.sql` | upstream recreates `app_role` as `('admin','trainer','student','super_admin')` via `ALTER COLUMN … USING role::text::temp_app_role` then `DROP TYPE app_role CASCADE`. On UAT it fails on the 69 `candidate` / 8 `taxonomy_editor` rows, and the CASCADE would drop `has_role()` plus ~255 dependents (every RLS policy). Also has bare `RAISE NOTICE` outside a DO block (syntax error). Fixup keeps the intent: enum value already present, so only the guarded `super_admin` backfill for that email runs (1 row) |

Do **not** let `20260919110001` run verbatim on any environment that has candidates — which is
all of them. Its own header claims "the enum only has admin and trainer", which is false
everywhere this app has ever been deployed.

Post-apply: `NOTIFY pgrst, 'reload schema'` (anon `cities?select=id` → 200); `reconcile.py` at
the known 12 explained leftovers; `candidate` rows still 69; `super_admin` rows 0→1.

Build: `set -a; . ./.env; set +a` then `npm run build -- --outDir /tmp/banking-dist-new`,
audited (`api.supabase.co` vendor hit only, self-hosted `/sb` URL present, `value:"trainer"`
option compiled), then atomically swapped into `dist/`. Snapshot
`~/banking-predeploy-20260921T075713Z/` (dist + env) and
`~/banking-sb/banking_uat_predeploy_20260921T075713Z.dump`. Local UAT-only diffs (`.env`,
`supabase/functions/mcp/index.ts`) carried across the rebase via stash, still present.

## 2026-09-22 — redeployed to `d0ebf23` (5 commits, no migration/functions)

Trivial follow-on to the 09-21 deploy: `.env.local` finally deleted upstream (the tracked-file
landmine flagged since 08-04 is gone from `main` now — still worth diffing after every pull in
case it comes back), and `src/integrations/supabase/types.ts` regenerated to match yesterday's
`cities`/`institute_city` tables. No `supabase/migrations` or `supabase/functions` changed, so
this was a pure frontend rebuild: snapshot (`~/banking-predeploy-20260922T040437Z/`, dist+env
only, no DB dump needed since nothing DB-side changed) → `npm run build`, audited (`api.supabase.co`
vendor hit only, self-hosted `/sb` URL present) → swapped into `dist/`. 7/7 containers up, site
+ auth 200, headless check on `/`, `/login/admin`, `/login/trainer`, `/login/candidate`: 0
page errors, 0 API errors.

## 2026-09-23 — redeployed to `420de1d` (30 commits, security remediation + 3 fixups)

30 commits: role-based home/login revamp, gamification (XP/streak/daily quests), trainer
journey completion, idempotent coding-challenge saves, admin journey hardening, 11 edge
functions changed, `vite.config.ts` manual chunks. Snapshot `~/banking-predeploy-20260923T145521Z/`
(dist, env, functions tarball) + `~/banking-sb/banking_uat_predeploy_20260923T145521Z.dump`.

**Behaviour users will see**
- Candidates land on the new `/onboarding/diagnostic` after OTP login; admins land directly on
  `/admin/dashboard` (the old bounce-to-`/` described in the demo-logins note no longer happens).
- **Session no longer survives a browser refresh unless "Remember me" is ticked** (e3a5f08
  session hardening). Verified both ways headlessly. Intended, but expect "refresh logged me out".
- **Trainers now see only their own profile + profiles of students mapped to them in
  `trainer_students` — which has 0 rows on UAT.** Before this deploy every signed-in user
  (not only trainers) could read all 72 profiles via `USING (true)` policies. Trainer screens
  that list student profiles will be empty until mappings exist (Admin → Trainer Assignments).

**Migrations**

| File | UAT | Why |
|---|---|---|
| `20260922160000_student_gamification` | verbatim | new `student_gamification`, `daily_quests`, XP trigger |
| `20260923000000_repair_missing_modules` | **skipped** | invalid SQL (`DO BEGIN … END` with no `$$`) and it is a PilVidya file: FKs to `student_profiles`, touches `live_classes`/`school_events`/`curriculum_content`, none of which exist in Banking. Same cross-repo workspace leak as 09-21/09-22 |
| `20260923032440_…` | verbatim | `coding_challenges` +4 cols; its "any trainer reads every profile" policy is dropped by the next file |
| `20260923100000_security_audit_remediation` | **fixup** (2 changes) | drops *every* policy on 27 sensitive tables and rebuilds owner / admin / mapped-trainer policies; private buckets + signed-URL paths for `attachments`. Fix 1: its `has_role` service-role bypass read `request.jwt.claim.role`, which PostgREST 12 no longer sets (probed live: `null`; only `request.jwt.claims` is set) — as shipped, every service-role `has_role` check (`mcq-admin-action`, `tech-modules-bulk-import`) returns false → admin actions 403. Fixup also reads `request.jwt.claims->>'role'`. Fix 2: `practice_plan_tasks` has no `student_id` here; owner check goes through `plan_id → practice_plans.student_id` |
| `20260923100001_uat_deltas_from_edited_migrations` | UAT-only | upstream **edited five already-applied migrations** (never re-run on an existing DB). All superseded by the remediation except: student `my-learning` menu row (inserted `DO NOTHING` — re-running that seed would `DO UPDATE` over admin-customised menus) and `admin_list_ai_coach_audit` — SECURITY DEFINER and **anon-executable**, i.e. the whole AI-coach audit log was anonymously readable. Upstream's fix declares it `plpgsql` with a bare SELECT (won't compile); applied as `language sql` + in-body admin check + revoke anon |

`video-lessons` stays public: the old-file edit made it private, but the remediation (the later,
deliberate file) leaves it out; followed the remediation.

**`~/banking-sb/sql/03_grants.sql` now ends with REVOKEs** (backup `.bak-20260923`): its blanket
`GRANT EXECUTE ON ALL FUNCTIONS … TO anon` silently re-opened `admin_list_ai_coach_audit` and
`has_role` on every run. Re-run it any time; the revokes now stick.

**Verification.** Dry-run of all files in one rolled-back transaction with impersonation:
admin 72 profiles / is_admin true; pure trainer 1 profile; candidate 1 profile, cannot probe
another user's admin role; `service_role` (claims-only, as PostgREST 12 sets it) `has_role` true;
anon 0. Live: 7/7 containers, 87 functions synced (3 fixup overlays) with 0 runtime errors,
bundle has no hosted/DEV URLs, headless candidate + trainer OTP login and admin login all 0 page
errors / 0 `/sb` ≥400, admin Roles & Access lists 72 users and the Trainer filter returns 12.
`reconcile.py` now reports 143 "missing": the known 12, the skipped PilVidya file, a
parser false-positive on the gamification columns (verified present), and **the old policies
the remediation deliberately dropped**. Expected; don't "restore" them.

## 2026-09-24 — redeployed to `b8008e6` (14 upstream commits + 1 auth fix, 7 migrations)

Snapshot `~/banking-predeploy-20260924T015735Z/` + `~/banking-sb/banking_uat_predeploy_20260924T015735Z.dump`.
All 7 new migrations applied verbatim after a rolled-back dry-run with admin / pure-trainer /
candidate impersonation: `student_diagnostics` (onboarding diagnostic, owner/admin RLS),
trainers journey-track columns, `app_role` values (all already present), `role_master` catalog
(admin-read; drives the Roles & Access filter, which now lists all 9 roles), role→menu permission
backfill + trigger on `user_roles` insert (admin_tab_permissions 5→15, candidate_menu_permissions
3→71; existing rows never overwritten), **trainers RLS rebuilt** — before this, every signed-in user
had `ALL USING (true)` on `trainers` (could edit any trainer); now self/admin/onboarded-student only,
and `user_roles` self-read. `20260923000000_repair_missing_modules` was edited upstream (FKs now
point at `profiles`) but is **still invalid SQL** (`DO BEGIN … END` without `$$`) and its four
tables are used nowhere in Banking — still skipped.

**Admin login regression found and fixed (`b8008e6`, pushed to main).** After this release every
admin login bounced `/admin/dashboard → /login/candidate → /candidate/home` (8/8 fresh sessions).
Cause: `AuthContext` sets `user` on sign-in but `isLoading` was already false from the first load and
roles arrive later; `Login.tsx` read that window as "signed-in non-admin" and redirected. Upstream
`1d13084` (login forms follow the URL) made the race lose every time. Fix: expose `isLoading` until
roles are loaded **for the current user id** (not on every auth event — token refreshes would blank
admin pages). After fix: 8/8 admin logins reach the console; tsc error set identical to upstream (6).

Verification: 7/7 containers, site/auth 200, bundle has no hosted/DEV URLs, headless candidate +
trainer OTP and admin login all 0 page errors / 0 `/sb` ≥400, Roles & Access Trainer filter → 12.

## 2026-09-25 — redeployed to `1205677` (36 commits, 11 of 12 migrations, 13 functions)

Curriculum video studio, topic learning simulations (+ AI generation), guided curriculum setup
workflow, unified module/video quiz contract, module child menus. Snapshot
`~/banking-predeploy-20260925T054018Z/` + `~/banking-sb/banking_uat_predeploy_20260925T054018Z.dump`.
`package.json` gained a script only (`npm ci` run anyway). Our `AuthContext` admin-login fix
(`b8008e6`) is still in upstream.

Dry-run in one rolled-back transaction with a before/after diff of `modules`, `topics`,
`module_groups`, `menu_access_controls`: the 11 applied files change **no existing rows** —
+15 `modules` (admin-created modules not yet in the learner catalogue; published only if the admin
published them), +16 child menus (new keys only, existing access flags untouched).

**Skipped `20260925090000_restore_module_topic_catalog`.** Its header targets deployments that
*lost* the seeded catalogue; UAT's is intact (it fails on `admin_modules_source_module_unique`
because the seed rows already exist). It also `UPDATE`s every module/group whose title matches a
seed row: forces `is_published = true`, rewrites `sort_order`, and stamps `track = tech` — i.e. it
would re-publish modules an admin unpublished and relabel domain modules as tech. Not a safe replay
on a live catalogue.

Verification: 7/7 containers, 90 functions synced (3 fixup overlays) 0 runtime errors, bundle clean,
headless admin login 5/5 to `/admin/dashboard`, candidate + trainer OTP 0 errors, and Jev goal
runs (PC/Chromium) PASS for admin login.

## 2026-09-25 (later) — redeployed to `0538e22` (8 commits, 2 migrations)

Module save/pipe fixes, canonical module creation, legacy quiz writes. No function or dependency
changes. Snapshot `~/banking-predeploy-20260925T074938Z/` + `banking_uat_predeploy_20260925T074938Z.dump`.
Both migrations applied verbatim after a rolled-back dry-run.

**Behaviour change — module entitlement is no longer enforced by the database.**
`20260925073204` (Lovable edit `22d2b89` "Added modules read access") adds
`"Authenticated users can view published modules" USING (is_published OR admin modules tab)`
alongside the existing `"Users can view accessible modules"` (published AND granted via
`user_module_access` / module group). RLS OR-combines, so every signed-in user now reads **all**
published modules: the demo candidate went 9 → 75. Applied because it is an explicit, named team
change and module rows are catalogue content, not PII — but if per-user/plan module gating is meant
to hold, the gate now lives only in the frontend. `20260925073402` adds topic columns
(`learning_minutes`, `description`, `metadata`), admin update on `topic_attachments`, module-question
policies equivalent to the existing trainer/admin ones, and lets any signed-in user read the
`attachments` storage bucket (1 admin-uploaded file on UAT).

Verification: 7/7 containers, site/auth 200, bundle clean, admin login 5/5 to `/admin/dashboard`,
candidate + trainer OTP 0 page errors / 0 `/sb` ≥400.

## 2026-09-25 — "Persistence Disabled" on Admin → Coding Challenges (UAT env flags, fixed)

Symptom: Coding Challenges listed only the bundled catalogue (`bundled-tech-catalog`, 200 rows) and
saving showed "Persistence Disabled — apply the coding challenges migration". Not a migration gap:
`coding_challenges` exists on UAT with every column the page uses and 365 rows. The bundle gates DB
use on **build-time** flags (`src/lib/optionalDatabaseFeatures.ts`):
`VITE_OPTIONAL_DATABASE_SCHEMA_READY=true` (master gate, enables nothing alone) **and**
`VITE_CODING_CHALLENGE_PERSISTENCE_ENABLED=true` **and**
`VITE_CODING_CHALLENGE_SCHEMA_VERSION=20260811103000`. UAT `.env` had none. Added all three
(backup `.env.bak-*`), rebuilt, swapped. Verified: page loads 365 from DB (GET 200, 0 bundled), no
toast, admin insert+delete through PostgREST works.

**Still off on UAT — same mechanism, each needs its own flag (+ schema version) in `.env` and a rebuild:**
admin modules (`20260812021000`), admin section content, AI coach history (`20260813163337`),
AI practice settings (`20260812010000`) / sessions, LLM usage (`20260811234500`), practice plans
(`20260811235500`), proctoring analytics, projects (`20260811200000`), RAG documents, student
assessment scores (`20260811233000`), student learning (`20260812010000`), video lessons. The
required values are the literals in `optionalDatabaseFeatures.ts`; `.env.example` ships them all
`false`/empty. Enable per feature only after confirming its tables/columns exist.

Also noticed (not changed): `coding_challenges` carries a legacy `"coding_challenges authenticated
write" FOR ALL USING (true)` policy — any signed-in user can edit or delete any challenge.

## 2026-09-26 — redeployed to `1322956` (23 commits, 5 migrations, 29 functions)

AI model registry + generation audit, source grounding & review workflow, AI quality/entitlement
contract, video-MCQ cancellation, admin preview-resource reconciliation, bulk simulation studio.
Snapshot `~/banking-predeploy-20260926T050353Z/` (dist, env, functions, and the old local mcp
working-copy patch) + `banking_uat_predeploy_20260926T050353Z.dump`.

| Migration | UAT | Why |
|---|---|---|
| `20260925143000`, `…160000`, `…190000` | verbatim | additive |
| `20260925173000_ai_quality_and_entitlement_contract` | **fixup** | its `menu_access_controls` seed was `ON CONFLICT DO UPDATE` on 6 existing menus; UAT admins had them open to all plans (set 08-28 / 09-21). Verbatim, 51 free candidates lose Assessments / Video Quiz / Proctoring Analytics and 3 free trainers lose Content Studio / Create Assessment. Fixup = `DO NOTHING`; apply the tiering via Plan Menu Access if the team wants it |
| `20260925210000_reconcile_admin_preview_resources` | **fixup** | UAT's `admin_list_payment_requests()` returned extra `student_name/student_email` + integer `amount_inr`; `CREATE OR REPLACE` can't change a return type → `drop function if exists` first. Frontend (`PaymentVerification.tsx`) reads only `students{}` + `amount_inr` |

**New build-time gates** in `optionalDatabaseFeatures.ts`: `VITE_SIMULATION_PERSISTENCE_ENABLED`,
`VITE_PAYMENT_REQUESTS_PERSISTENCE_ENABLED`, `VITE_RBAC_REPORTS_PERSISTENCE_ENABLED`,
`VITE_TRAINER_CANDIDATES_RPC_ENABLED`. These screens read their tables unconditionally before this
release, so leaving them unset would have blanked working screens. All tables/RPCs verified on UAT
and the four set to `true` in UAT `.env`.

`mcp` function: upstream change is cosmetic (`var`→`const`); UAT still deploys the
`~/banking-sb/function-fixups/mcp` overlay (0.26.3 + self-hosted projectRef). The redundant local
working-copy patch was discarded before the pull (backed up in the snapshot) — no more stash conflicts.

Verification: dry-run clean (0 menu access changes); 90 functions synced, 0 runtime errors; bundle
clean; admin login 5/5, candidate + trainer 0 errors; Coding Challenges 365 from DB; as admin
`admin_list_payment_requests` 200 (0 rows — table empty) and `list_trainer_candidates` 200 (12).

## 2026-09-26 — "Module catalog migration required" on Save Module (UAT env flag, fixed)

Same class as the Coding Challenges fix: `src/pages/Admin.tsx` refuses to save/delete canonical
modules and topics unless `ADMIN_MODULES_PERSISTENCE_ENABLED`
(`VITE_OPTIONAL_DATABASE_SCHEMA_READY` + `VITE_ADMIN_MODULES_PERSISTENCE_ENABLED=true` +
`VITE_ADMIN_MODULES_SCHEMA_VERSION=20260812021000`). The migrations
(`20260812020000`/`20260812021000`) were already applied (reconcile: no missing objects; 68
`admin_modules`, 557 `admin_module_topics`); every column the insert/update payloads write exists.
Added the two flags to UAT `.env` (backup `.env.bak-*`), rebuilt, swapped. The flag also moves the
admin dashboard, domains, module analytics, assessments and institute dashboards off their fallback
data. Verified headless as admin: dashboard + Modules page 0 `/sb` ≥400; edit module → Save Module →
"Module saved" (`PATCH admin_modules 204`), no migration toast, 0 page errors.

Still-off gates on UAT: admin section content, AI coach history, AI practice settings/sessions, LLM
usage, practice plans, proctoring analytics, projects, RAG documents, student assessment scores,
student learning, video lessons.

## 2026-09-26 — "Generate Topics with AI" produced banking topics for non-banking modules (fixed, `d84b6d9`)

Report: Mechanical Engineering → Generate Topics with AI → "Digital Banking and FinTech". That topic
was created 2026-09-25 10:59, before the 09-26 deploy added the curriculum quality gate
(`_shared/curriculum-quality.ts` + an LLM checker in `ai-content`). With the gate live, the module
got the fixed fallback list every time — never real AI topics — because of two gate bugs:

1. **Substring stop-list.** `containsAnchor` used `text.includes(term)`; the banking stop-list for
   mechanical modules includes `rbi` and `aml`, which match inside tu**rbi**ne and strea**ml**ine.
   Two hits → "unrelated rbi, aml terminology" → rejected. Fix: stop-list terms match whole words
   (`containsWholeTerm`); coverage anchors keep prefix matching (thermodynamic → thermodynamics).
2. **Checker score scale.** The LLM checker tool schema declared `score: number` with no range;
   Gemini answers 0–1 (1 = perfect) while the code required `>= 80` → every approved review was
   rejected ("align directly … no domain drift", score 1). Fix: schema describes 0–100 and a 0–1
   answer is normalised ×100.

Verified via direct `ai-content` calls as admin (empty moduleId, nothing persisted): Mechanical
Engineering, Retail Banking and Data Science all return AI topics in their own discipline
(`checker: llm`, `fallbackApplied: false`). Pushed to Banking `main` as `d84b6d9`; functions synced.
The stale "Digital Banking and FinTech" topic on admin module `7dbd389b` (Mechanical Engineering)
was left in place — delete it from the module card.

## 2026-09-28 — upstream `main` FORCE-PUSHED; UAT moved to the new line (`fd03135` + fix `6bf8a7f`)

Between 09-26 07:47 and 09-28 06:16 UTC `main` was force-pushed to a line forked from `8a257b2`
(09-22) plus new commits, discarding **112 commits** (09-22→09-26: video studio, simulations,
curriculum setup workflow, AI registry/grounding/quality contract, RLS security remediation, and our
fixes `b8008e6` AuthContext race + `d84b6d9` topic quality gate). No remote branch holds them.
**Backups:** branch `backup/pre-force-push-20260928T061627Z` in `~/bankingjobreadiness` (UAT) and
`~/banking-main-pre-force-push-20260928T061627Z.bundle` on UAT + DEV (verified full history).

On explicit request, UAT was moved to the new line (checkout `reset --hard origin/main`, `.env` kept).
The DB was **not** rolled back: every migration from the discarded line stays applied (tables,
RLS lockdown, menus), the new code simply no longer references some of them. Snapshot
`~/banking-predeploy-20260928T074647Z/` + `banking_uat_predeploy_20260928T074647Z.dump`.

- New migrations `202609XX_llm_config.sql` / `202609XX_video_projects.sql` fail as written (policies
  `TO admin`/`TO trainer` name DB roles that don't exist; reference a `created_by` column never
  defined). Applied as fixup `~/banking-sb/fixups/202609XX_llm_config_and_video_projects.sql`: adds
  `created_by DEFAULT auth.uid()`, admin-all / trainer-own policies via `private.has_role`,
  "ready videos" readable by signed-in users (not anon). `llm_config.api_key` is stored in plaintext.
- Functions: `ai-audit-curriculum`, `evaluate-learning-simulation`, `generate-learning-simulation`
  gone; `compose-video`, `generate-simulation`, `generate-video` added.
- **Topic generation regression fixed (`6bf8a7f`, pushed to main):** `ai-content` declared
  `isTechTrack` only inside `topic_content`, so `module_topics` threw `isTechTrack is not defined`
  on every call → generic fallback topics; and every non-tech module got the "Indian banking
  educator" persona. Persona now per module: tech → tech, banking/finance keywords → banking, else
  discipline-neutral. Mechanical Engineering → 5 AI mechanical topics with 0 banking terms.
- VITE flags in `.env` still apply (new `optionalDatabaseFeatures.ts` reads the same names minus
  the 4 gates added on the discarded line, whose screens now read unconditionally).

Verification: build clean in an isolated worktree first; admin login 5/5, candidate
(`/onboarding/diagnostic`) + trainer 0 errors; Coding Challenges 365 from DB; Save Module "Module
saved"; 90 functions, 0 runtime errors; bundle clean.

## 2026-09-29 — redeployed to `4556bda` (28 commits, 7 migrations: 5 applied, 2 skipped)

Fast-forward from `6bf8a7f`, no force-push this time. No dependency or `.env` changes. Changed edge
functions: analyze-proctoring, chat, compose-video, generate-simulation, generate-video (the `mcp`
function-fixup overlay still applies).

| Migration | UAT action |
|---|---|
| `20260923000000_repair_missing_modules` | **Skipped**: invalid `DO BEGIN…END` syntax; references PilVidya's `student_profiles` |
| `20260928120000_daily_mission_institute_backfill` | Applied as shipped (fills null `profiles.institute_id` by institute name; matched 0 rows on UAT) |
| `20260928130000_video_projects` | **Fixup**: the table already existed on UAT, so `CREATE TABLE IF NOT EXISTS` would have skipped the new `provider_key` column. The fixup adds it, then runs the file |
| `20260928140000_candidate_diagnostic_results` | **Fixup**: upstream allowed any signed-in user to read and insert anyone's diagnostic results. On UAT: read = own row (`candidate_id = auth.uid()`) or admin/trainer; insert = own only. `candidate_id` is the auth uid (DiagnosticAssessmentDialog/StudentOverview) |
| `20260928150000_fix_profiles_rls_recursion` | **Skipped**: UAT has no recursion. The file adds `USING (true)` reads on `profiles` + `user_roles` (every candidate would see every email/mobile; `Leaderboard.tsx` does `profiles.select("*")`) and drops `profiles_owner_or_scoped_trainer_read`. Needs a team decision (e.g. a names-only leaderboard view) |
| `20260928150000_student_diagnostics` | Applied as shipped (the table already exists; the file only adds owner policies and an index) |
| `20260928160000_add_my_learning_menu_access` | Applied as shipped (`my-learning` menu, DO NOTHING insert) |

Fixups live in `~/banking-sb/fixups/`. Snapshot: `~/banking-sb/snapshots/20260929T0552*Z` (dist, functions, DB dump).
**Build gotcha:** a non-interactive ssh shell resolves `/usr/local/bin/node` = **v16**, and Vite fails with
`TransformStream is not defined`. Build with `PATH=~/.nvm/versions/node/v20.20.2/bin:$PATH`, into a temp outDir, then swap.
Verified: admin login 5/5, candidate/trainer/admin e2e, Coding Challenges (370, no persistence toast), Save Module.

## 2026-09-29 — Admin → Plan Menu Access → Student Tier Management: search blanked the page (fixed, `3d3d072`)

`StudentTierManager.tsx` filtered with `s.name/email/college.toLowerCase()`, but those `students` columns are
nullable (UAT: 10/63 no name, 39 no email, 15 no college: imported or unlinked students). The first keystroke
threw a TypeError and React unmounted the page. The match is now null-safe, and empty cells render "—". Deployed to UAT
(bundle `index-C-ORsuHc.js`) and verified headlessly: searches `s`/`prabha`/`IIT`/`zzzz` give 0 page errors.
The blank rows are real data gaps, not an RLS problem.

## 2026-09-29 (pm) — redeployed to `4aaaa32` + auth fix `d4cdc6b` (2 migrations, 4 bootstrap functions)

Upstream: separate `/login/candidate|trainer|admin` pages (`lockedTab`), AI-upskilling sections on Home,
`project_assignments` migration, trainer/student `institute_id` link, and the admin bootstrap functions now
require an `x-bootstrap-token` header (`BOOTSTRAP_ADMIN_TOKEN`) and `BOOTSTRAP_ADMIN_PASSWORD` from env.

| Migration | UAT action |
|---|---|
| `20260928160000_project_assignments` | **Fixup** (`~/banking-sb/fixups/`). The table already existed with all app columns. Upstream's four `USING (true)` policies would let any candidate read, edit or delete every assignment. UAT: **read** = the student (auth uid *or* own `students.id`), the assigning trainer (`trainers.id` = `assigner_id` or `trainer_id`), admin; **write** = the assigning trainer or admin only. Dry-run verified: trainer insert ok, trainer spoofing another assigner blocked, candidate sees 0 and cannot write or delete |
| `20260928170000_trainer_student_institute_link` | Applied as shipped. The backfill matched **0/68 students, 0/15 trainers**: free-text `college` never equals an `institutes.name` on UAT. The column stays null until mapped |

- **Bootstrap functions:** `BOOTSTRAP_ADMIN_TOKEN` is deliberately **not** set on UAT, so all four functions reject requests (fail closed). The frontend never calls them.
- **Historical identity mismatch.** This release wrote the `students.id` roster ID and the candidate view filtered on the sign-in ID. The December 2026 Projects workflow resolves the signed-in learner to their student record. See [Project creation, assignments and review](#project-creation-assignments-and-review).
- **Admin login regression, fixed in `d4cdc6b`:** the role-loading race from 09-21 (`b8008e6`, lost in the force-push) resurfaced. `AdminRoute` redirected before `user_roles` loaded, and the new candidate-locked page sent admins to `/candidate/home` (1 of 5 logins succeeded). `AuthContext` now reports `isLoading` until the roles belong to the current user. Result: 5/5.

Verified: admin 5/5, candidate/trainer/admin e2e, Coding Challenges 370, Save Module, Student Tier search (0 page errors).
Snapshot `~/banking-sb/snapshots/20260929T102719Z`.

## 2026-09-30 — redeployed to `9be7373` (14 commits, 8 migrations: 4 as shipped, 4 with UAT fixups)

Upstream sprints 1–3: admin Institutes master and trainer↔institute mapping, trainer plan mapping,
institute-UUID scoping for assessments, module groups and learning paths (text columns kept one more release),
R2 mapping-gated content, R9 candidate/student identity unification, R5 multi-institute curricula, any-format
curriculum uploads, AI quizzes (10 questions), AI 3D video per topic (Veo→Runway fallback). No new function secrets;
the vite CSP header is dev-server only.

| Migration | UAT action |
|---|---|
| `…180000_institute_data_reconciliation` | **Fixup**: step 1 syncs `institutes.institute_name`, which UAT never had. Dropped; the rest applied. Matched 0 rows (report: unmapped profiles 80, trainers 15, students 68) |
| `…180000_r9_unify_candidate_student_identity` | **Fixup**: (1a) a mobile match also requires non-conflicting emails. Upstream bound student `prabha+priya12@` to **jershini.y@**'s account via the placeholder mobile `1234567890`. (3) The `student` role is not added to admin/trainer accounts (upstream added it to 4). Result: 1 student linked (yash.manjrekar, same mobile and email) |
| `…181000_r2_mapping_gated_content_visibility` | As shipped. It **drops every SELECT policy** on modules/topics/assessments/assessment_questions, including the existing `USING (true)` ones, so this narrows access. Measured before→after: mapped candidate 82→**6** modules, 659→75 topics, 30→24 assessments; **unmapped candidate 82→0 modules**; trainer 82 modules (topics 659→644, unpublished hidden); admin unchanged (85). Candidates now see only modules granted via `user_module_access`/module groups. UAT has 18 `candidate` + 13 `student` role users with no mapping |
| `…190000_assessments_institute_ids` | As shipped |
| `…190000_r5_curriculum_institute_map` | **Fixup**: manage is **admin-only**. Upstream let any trainer rewrite any curriculum's institute map; only the admin path in `TrainerCurriculumBuilder` writes it. Read stays authenticated-wide (id pairs only) |
| `…192000_module_group_assignments_institute_id` | As shipped (the `save_module_group_mapping` body is identical to UAT's apart from the new `institute_id`) |
| `…193000_learning_path_assignments_institute_id` | As shipped |
| `…194000_trainer_students_trainer_read` | **Fixup**: upstream's predicate had no row link (`exists trainer where user_id = auth.uid()`), so every trainer could read all assignments. Added `t.id = trainer_students.trainer_id` |

**Pre-existing, not changed by this deploy:** `trainer_students` still carries `authenticated read USING (true)` and
`authenticated write FOR ALL USING (true)`. Any signed-in user can rewrite trainer↔student links. Needs a team decision.

Verified: admin 5/5 (`d4cdc6b` role-race fix still upstream), candidate/trainer/admin e2e, Coding Challenges 370,
Save Module, Student Tier search, and all 25 admin sidebar pages with 0 page errors and 0 API ≥400.
Snapshot `~/banking-sb/snapshots/20260930T054733Z`.

## 2026-10-02 — redeployed to `0b24031` (108 commits, 17 migrations: 9 as shipped, 8 with UAT fixups)

Upstream: Live Sessions (trainer-scheduled + candidate-requested, RSVPs, attendance), module prerequisites,
AI Coach usage quotas + cost log, video pipeline/topic videos, job roles → role-mapped modules (`students.target_role_id`),
curriculum resources/quizzes/topic progress mapped to students, trainer→student institute cascade, restructured
admin sidebar (Module Analytics tab), trainer module creation. New UAT build flags adopted from upstream `.env`:
`VITE_PROJECT_PERSISTENCE_ENABLED`, `VITE_SIMULATOR_ENGINE_ENABLED`, `VITE_TOPIC_GENERATION_ENABLED`, `VITE_VIDEO_PIPELINE_ENABLED`
(UAT `.env` kept; upstream's tracked `.env` points at the hosted project, so never take it wholesale).

| Migration | UAT action |
|---|---|
| `20260930120000_live_sessions_and_prerequisites` | **Fixup**: UAT's tables predate upstream with **uuid** `trainer_id`/`student_id` plus 6 legacy policies. Legacy policies dropped, both columns converted to text, then upstream applied |
| `20260930120000_trainer_institute_cascade` | As shipped (0 rows realigned) |
| `20260930130000_ai_coach_usage_controls` | **Fixup**: `check_ai_coach_rate_limit` was SECURITY DEFINER with no search_path, executable by everyone for **any** `p_student_id`, and trusted caller-supplied limits. UAT: search_path pinned; callers may meter only themselves (auth uid or own `students.id`; service role exempt); limits come from `ai_coach_user_limits` or the 50/10 defaults; the previous request time is read *before* stamping. `log_ai_coach_cost` is service-role only |
| `20260930150000_video_projects_scope` | As shipped. **Contains its own `begin;…commit;`** (see incident) |
| `20260930190845` (video_lessons columns), `20261001130000` (admin tab), `20261002031030` (topic_videos write), `20261002033047` (job roles), `20261002034643`, `20261002040325`, `20261002040352`, `20261002040603` (curriculum) | As shipped |
| `20261002021655` (modules write) | **Fixup**: upstream let any trainer/teacher UPDATE **every** module, including admin catalogue modules. UAT: trainers/teachers update only modules with `metadata.created_by_trainer` = their `trainers.id`; admin + taxonomy_editor update all. Insert/delete as upstream |
| `20261002022504` (staff read all modules) | **Fixup**: made re-runnable (`DROP POLICY IF EXISTS`) |
| `20261002023429` (solved challenges + curriculum_videos) | **Fixup**: `student_solved_challenges` already existed (no `user_id`). Upstream let anyone insert/edit `user_id IS NULL` rows under any `student_name`. UAT: `user_id DEFAULT auth.uid()`, writes own rows only (admin all), the existing unique index serves the upsert |
| `20261002030950` (topic_videos FKs) | **Fixup**: `topic_videos` is in **no** migration (hosted-only), so it never existed on UAT and the video panels 404'd. Created it from `types.ts`, plus read policy and realtime publication |
| `20261002034610` (live sessions v2) | **Fixup** prefix: the same legacy-policy drops (idempotent) |

**Incident: part of this release was applied to the live DB during the "dry run".** `video_projects_scope.sql` carries its own
`begin;`/`commit;`. Inside the rolled-back rehearsal transaction that inner `COMMIT` committed everything before it, and
later statements ran in autocommit. So `…120000` (live sessions fixup) through `…022504` and the first statement of the `…023429` fixup
landed for real ~20 min before the code deploy. All were the reviewed UAT versions and idempotent, and the old frontend kept working.
**Rule since:** the rehearsal strips transaction-control lines from each file
(`sed -E '/^[[:space:]]*(begin|commit|rollback)[[:space:]]*;[[:space:]]*$/Id'`) and confirms a not-yet-created object is still absent afterwards.

Rehearsal probes (all as expected): candidate meters only self (2nd call rate_limited, other id → 42501); solve rows owned by the
recorder, spoof blocked; trainer edits own module only, cannot create sessions as another trainer; admin edits any module.
**Open, by upstream design:** `module_live_sessions` reads are open to every signed-in user (meeting URL/password included), and
`list_session_trainers()` returns all approved trainers' names and emails to candidates when a module has no assigned trainer.
**Pre-existing, unchanged:** `curriculum_videos` and `video_lessons` carry `authenticated write FOR ALL USING (true)`.

Verified: admin 5/5, candidate/trainer/admin e2e (×4; 1 candidate miss right after the REST/edge restart), Coding Challenges 370,
Save Module (now at `/admin?tab=modules`), Student Tier search, all 12 admin sidebar sections with 0 errors.
Checks now live in `~/banking-checks/` (README inside) because `/tmp` is cleaned. Snapshot `~/banking-sb/snapshots/20261002T042723Z`.

## 2026-10-02 (pm) — redeployed to `fb23bac` (50 commits, 8 migrations: 6 as shipped, 2 UAT fixups) — incl. a 500s incident

Upstream: Simulation Studio v2 (`sim_packs`/versions/assignments/attempts/events/score reviews/skill profile, owner- and
staff-scoped RLS), module resource uploads (curriculum files → `extract-resource`), Student Groups screen, cascading module
groups, trainer approve/upload fixes. `private.user_can_access_module` gains the module-group cohort path (college/department/degree/
institute, archived groups excluded). No dependency or `.env` changes.

| Migration | UAT action |
|---|---|
| `20261002090828` / `090856` / `094821` (simulation tables + RLS) | As shipped. Rehearsal: trainer creates pack + version; candidate sees 0 packs and cannot create one |
| `20261002092705` (module_resources FKs/check + storage policies) | **Fixup**: `module_resources` / `module_resource_chunks` are hosted-only (in no migration). Created from `types.ts` (module_id text), plus a **private** `module-resources` storage bucket |
| `20261002094303` (staff write module_resources), `095038` (`get_user_display_names`, staff-only), `103626` (module access) | As shipped |
| `20261002103229` (students/institutes policies) | **Fixup after incident**: as shipped it caused infinite RLS recursion (see below). `"Trainers view their students"` now calls SECURITY DEFINER `private.is_my_trainer_row(onboarded_by)` |

**Incident (≈10 min, UAT only):** the new `students` policy `"Trainers view their students"` subqueries `trainers`, whose RLS
subqueries `students`. Result: `infinite recursion detected in policy` → **HTTP 500 for every role** on `students`, `profiles`,
`modules` (Save Module), `institute_subscriptions`, Users & Roles / Grading / Reports / Billing pages; the trainer login bounced
to `/login/trainer`. The rehearsal missed it because no probe read those tables. Fixed live by moving the check into a SECURITY DEFINER
helper. **Rehearsals now read profiles/students/trainers/modules/institutes as every role** (`~/banking-checks/dryrun_template.sh`).

**Open, needs a team decision (pre-existing, unchanged):** `students` still carries `students authenticated read USING (true)` and
`students authenticated write FOR ALL USING (true)`. Measured after this deploy, a **candidate reads all 74 student rows** (names/emails/
mobiles) and could edit any of them. Upstream's new scoped policies (admin manage / own row / trainer's own students) are all in place,
so dropping the two open policies would be the fix. Check trainer onboarding + bulk import first (they may rely on the open write).

Verified after the fix: admin 5/5, candidate/trainer/admin e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 12 admin
sections with 0 errors; bucket `module-resources` private. Deploy script is now `~/banking-sb/deploy.sh` (source in `~/banking-checks/deploy.sh`).
Snapshot `~/banking-sb/snapshots/20261002T110924Z`.

## 2026-10-02 (eve) — redeployed to `633efc5` (21 commits, no migrations) + function overlay for video quizzes

Upstream: trainer dashboard, Live Sessions page, restored and de-duplicated menu items, YouTube video quizzes raised to 10 questions.
No migrations, dependency or `.env` changes.

**New UAT function overlay `~/banking-sb/function-fixups/generate-lesson-video-quiz/index.ts`.** Upstream changed this function to
call `ai.gateway.lovable.dev` **directly** with `LOVABLE_API_KEY`, to stop the shared helper's deterministic stub from producing
generic title-only MCQs. UAT has no Lovable key (all LLM traffic goes through LiteLLM via `llm_config`), so on UAT every video quiz
would have failed with a 401. The overlay calls the shared `chatCompletionWithFallback` (configured providers) and keeps upstream's
intent: if every provider fails (`X-LLM-Fallback` header), it returns 502 instead of stub questions. It is a **whole-file** overlay of
upstream as of `633efc5`, so re-derive it if upstream edits this function. Verified live as admin: KYC transcript → 10 topic-specific
questions in ~11 s (test `video_lessons` row deleted afterwards). `sync-functions.sh` now applies 4 overlays (live-session-rsvp, main, mcp,
generate-lesson-video-quiz).

Verified: admin 5/5, candidate/trainer/admin e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 12 admin sections
with 0 errors. Snapshot `~/banking-sb/snapshots/20261002T120602Z`. Still open: `students` authenticated read/write `USING (true)` (see above).

## 2026-10-03 — redeployed to `9f8a535` (66 commits, 6 migrations: 5 as shipped, 1 UAT fixup)

Upstream: institute onboarding (location master `institute_locations`, programs `institute_programs`, onboarding status/step),
a strict **domain → module group → module** hierarchy (`modules.module_group_id` + sync triggers between modules, module groups and group items),
topic completion tracking (students insert their own `student_module_topic_progress`), trainer module builder (trainers manage topics
of modules they own via SECURITY DEFINER `trainer_owns_module`), unified assignments dashboard, reorganised student nav. No function,
dependency or `.env` changes; all 4 function overlays still apply.

| Migration | UAT action |
|---|---|
| `20261003033829` (institute locations + onboarding) | **Fixup**: UAT `institutes` lacked hosted columns `location`, `pin_code`, `address`, `contact_person`, `email`, `website`, `institute_name`. Without `location`/`pin_code` the backfill fails and the new `sync_institute_location` trigger breaks institute saves; the new institute screens select the others. All added as nullable text (from `types.ts`) before upstream runs |
| `20261003034954` (programs + assessment_institute_mapping policies), `040341` (module hierarchy), `053524`, `053828`, `053854` | As shipped |

Rehearsal (inner BEGIN/COMMIT stripped, core tables read as every role): admin creates a location, then an institute bound to it (PIN code
synced by the trigger), then a program. A trainer adds a topic to their own module, is blocked on admin modules and blocked from editing
locations. A candidate is blocked from writing programs. No RLS recursion. Rollback confirmed. UAT has **0 institutes**, so the location
backfill had nothing to move.

Verified: admin 5/5, candidate/trainer/admin e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 12 admin sections
(new "Access Control") with 0 errors. Snapshot `~/banking-sb/snapshots/20261003T054517Z`.
Still open: `students` authenticated read/write `USING (true)` (team decision pending).

## 2026-10-03 (later) — redeployed to `4d8dd6a` (4 commits, no migrations)

Frontend + one function, no schema/dependency/`.env` changes; the 4 function overlays are unaffected.
- Module AI Coach: replies in the student's selected language (native script; banking terms kept in English) when not `en-IN`.
- `ttsClient` server-TTS timeout 5 s → 30 s (slow voices no longer drop to the browser fallback mid-request).
- `ai-video-suggest`: relaxed second YouTube search (topic / topic+module / module, no duration or language filter) when the
  first pass finds nothing. UAT has an enabled YouTube key in `llm_provider_configs` (provider `youtube`), not in the function secrets.

Verified: admin 5/5, candidate/trainer/admin e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 12 admin
sections with 0 errors. Snapshot `~/banking-sb/snapshots/20261003T062528Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-04 — redeployed to `bb0ac4d` (11 commits, 1 migration with UAT fixup)

Upstream: cohorts (`cohorts` table, `profiles.cohort_id` + `last_active`), institute student manager cohort column, completion
funnel fix, "Fixed OpenAI test error" in `admin-llm-providers` / `manage-llm-providers`, blank-screen crash handling.
**Not run:** `scripts/release/demo-institute-seed-part1-identities.sql` / `part2-transactions.sql` (manual demo-data seeds outside
`supabase/migrations`; would create demo identities and transactions — run only if the team asks for demo data on UAT).

| Migration | UAT action |
|---|---|
| `20261004034123` (cohorts) | **Fixup**: upstream let any trainer/teacher/institute user insert/update/**delete every institute's** cohorts. UAT: admins manage all; other staff manage global cohorts (no institute) or cohorts of their own institute, resolved by SECURITY DEFINER `private.my_institute_ids()` (no RLS re-entry). Read stays open (names only) |

Rehearsal: admin creates a cohort in institute A; trainer creates a global cohort, deletes 0 of A's and is blocked creating one in A;
candidate blocked; core tables read cleanly as every role (no recursion); rollback confirmed.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 12 admin sections with 0 errors.
Snapshot `~/banking-sb/snapshots/20261004T064712Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-04 — fixed: "AI Generated Videos" (Bucket not found) and "AI Simulations" (AI is not configured)

Both were UAT-environment gaps, not app bugs; fixed with UAT overlays/fixups that `deploy.sh` re-applies on every deploy.

1. **AI Generated Videos → `google_veo: Bucket not found | elevenlabs: Bucket not found`.** `generate-video` uploads every render to
   storage bucket **`videos`** and signs a 1-year URL. That bucket was created by hand on hosted and is in no migration. Fixup
   `~/banking-sb/fixups/20261004T000000_uat_videos_bucket.sql` creates it **private**.
   **Second bug found while verifying:** inside the stack `SUPABASE_URL=http://gateway:80`, so every storage signed URL came back as
   `http://gateway/storage/...`, which browsers can't load. The same bug affected **`trainer-export-download`** (trainer export downloads).
   Fix: `SUPABASE_PUBLIC_URL=https://banking.uat.pluginlive.com/sb` in `functions-secrets.env` (backup `.bak-20261004T-publicurl`), plus
   whole-file overlays `function-fixups/generate-video` and `function-fixups/trainer-export-download` that rewrite only the returned
   URL's origin. 1 already-stored `video_projects.video_url` repaired. Verified: two topics of "Secured Loans & Unsecured loan – Senior
   Sales Manager – Unity Bank" rendered by Veo (~70 s each); public links return `206 video/mp4`. Those two videos are kept as content.
2. **AI Simulations → "AI is not configured" (500 from `sim-generate-pack`).** `_shared/sim-ai.ts` calls `ai.gateway.lovable.dev`
   (Responses API) with `LOVABLE_API_KEY`, which UAT lacks. Overlay `function-fixups/_shared/sim-ai.ts` replaces only `aiJson`: same
   prompt + JSON schema, routed through `_shared/llm.ts` `callLlmChatCompletion` (feature `simulation`, configured providers,
   `response_format: json_object`). It throws instead of accepting the deterministic stub. **This also fixes `sim-attempt`** (candidates playing a
   simulation), which uses the same helper. Verified: API ~22 s, full spec (3 stages, persona); real UI click on "Generate draft"
   creates a draft with 0 function errors (both test packs deleted).

Overlays now applied by `sync-functions.sh` (7): `_shared` (sim-ai.ts only), generate-lesson-video-quiz, generate-video, live-session-rsvp,
main, mcp, trainer-export-download. **Each whole-file overlay pins upstream `bb0ac4d`**, so re-derive it if upstream edits that function (check
`git diff --stat` on those paths at every deploy). Upstream-side improvement worth proposing: fall back to `_shared/llm.ts` when
`LOVABLE_API_KEY` is unset, and sign storage URLs against a public base URL. Both would retire these UAT overlays.

## 2026-10-04 — the AI-video / AI-simulation / video-quiz fixes are now in Banking `main` (`dc1e418`); 4 UAT overlays retired

Environment-safe versions pushed upstream (hosted behaviour unchanged):
- `_shared/sim-ai.ts`: with no `LOVABLE_API_KEY`, `aiJson` goes through `_shared/llm.ts` configured providers (JSON-schema prompt,
  `response_format: json_object`, AIError on stub/failure). Covers `sim-generate-pack` and `sim-attempt`.
- `generate-lesson-video-quiz`: same fallback, stub still suppressed.
- `generate-video`, `trainer-export-download`: `toPublicUrl()` rewrites the signed-URL origin to `SUPABASE_PUBLIC_URL` when set.
- Migration `20261004100000_videos_storage_bucket.sql` (idempotent private `videos` bucket). UAT already had it from the 10-04 fixup.

Overlays moved to `~/banking-sb/function-fixups-retired-20261004/` (`_shared`, generate-video, trainer-export-download,
generate-lesson-video-quiz). **Remaining overlays: live-session-rsvp, main, mcp.** UAT still needs `SUPABASE_PUBLIC_URL` in
`functions-secrets.env` (kept). Verified with the overlays removed: simulation draft (3 stages), 10-question video quiz, Veo video for
"Introduction to Home Loans and Regulatory Landscape" playable from its public link (206 video/mp4); test packs and lessons deleted;
admin 5/5 + 3-role e2e.

## 2026-10-05 — redeployed to `80fe876` (31 commits, 4 migrations as shipped)

Upstream: videos split into YouTube / AI tabs, Save/Exit on the video panel, multi-select UI, simulation publish-list and student
journey link fixes, plan-gated student module sections, simulation assignment picker, students' saved videos. No function changes;
my upstreamed fixes (`dc1e418`) and the admin-login guard are intact; overlays still 3.

| Migration | UAT action |
|---|---|
| `20261005012629` (student module-section menus) | As shipped: upserts 5 `module_*` menus on `(audience, menu_key)`; on conflict only label/sort/metadata change, never the per-plan access flags |
| `20261005013843` (path regeneration settings) | As shipped (table already existed; new policy names don't collide) |
| `20261005025935` (`list_sim_assignable_students`) | As shipped: admins get all students + self-registered candidates; trainers get only students they onboarded; others get 0 |
| `20261005030244` (`student_saved_videos`) | As shipped: own rows only |

Rehearsal: admin 81 assignable students, trainer 7, candidate 0; saved-video spoof blocked; core reads clean as every role.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 12 admin sections with 0 errors.
Snapshot `~/banking-sb/snapshots/20261005T034357Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-05 (later) — redeployed to `93994b4` (16 commits, 2 migrations as shipped)

Upstream: Live Sessions calendar and invites (trainers invite their own/institute students; students see their mapped trainers),
**simulation "unlocked mode"**: any signed-in student can practise every *published* simulation pack (open entries next to assigned
ones, 99 attempts), and the quiz-score lock is removed (access is now plan/RBAC-menu based). Sim notes allow 20k chars (trimmed).

| Migration | UAT action |
|---|---|
| `20261005053623` | As shipped: SECURITY DEFINER `list_live_session_invitees()` (admin all; trainer onboarded/junction/institute; institute role own institute) and `list_my_mapped_trainers()`. Live-session insert adds the `institute` role. RSVP insert by a trainer now requires the student to be one of their invitees (**narrower** than before) |
| `20261005053649` | As shipped (revokes anon on both functions) |

Rehearsal: admin 67 invitees, trainer 0, candidate 0; trainer RSVP for a non-invitee blocked; the policy→function call causes no recursion.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 12 admin sections 0 errors, and `sim-generate-pack`
still generates through the configured-providers fallback (test pack deleted). Snapshot `~/banking-sb/snapshots/20261005T061511Z`.

## 2026-10-05 (eve) — redeployed to `ab1e75c` (15 commits, 1 migration as shipped)

Upstream: new admin **Masters** menu section, independent role buttons, simulations mapped to modules, Vite `resolve.dedupe` for
react/react-dom/jsx-runtime/react-query (fixes duplicate React copies). `sim-attempt`: open "unlocked" packs are now shown only for modules the
student can access (`user_can_access_module`), and starting an unassigned pack's module is refused with a 403. This tightens the 10-05 unlocked mode.

| Migration | UAT action |
|---|---|
| `20261005084733` (`sync_institute_name` trigger) | As shipped. Relies on `institutes.institute_name`, which UAT has since the 10-03 fixup. Rehearsal: name-only and legacy-name-only inserts both fill both columns (trimmed); rollback confirmed |

Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 13 admin sections (new "Masters") with 0 errors.
Snapshot `~/banking-sb/snapshots/20261005T085409Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-05 (night) — redeployed to `36fb076` (upstream `6f41efd` + 1 fix pushed to main), no migrations

Upstream: trainer/student login wiring, and non-UUID `created_by` / user ids filtered out of the module "Created by" filter and the simulation
dashboard. **`candidate-otp-login` change:** trainer/institute-onboarded students (`students.onboarded_by` or `institute_id` set, row
active) may log in even if their *profile* looks inactive, and on login the profile is re-approved, re-activated and given the trainer's or
institute's plan (`subscription_tier`, else `institutes.default_plan_code`).

**Fix pushed (`36fb076`):** that override also defeated **Admin → RBAC "Revoke ALL access"**, which writes only
`profiles.is_active=false`. A revoked onboarded student could log in again and be silently re-activated. An explicit
`profiles.is_active=false` now always blocks; only a stale `approval_status` is overridden. (`admin-user-actions` set_status writes both
profiles and students, so it was never affected.) Verified live on `7738060032`: normal OTP login issues a session; with
`is_active=false` the login is refused ("inactive or rejected") and the profile stays revoked; profile restored after the test.

Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 13 admin sections 0 errors.
Snapshot `~/banking-sb/snapshots/20261005T111510Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-06 — redeployed to `b60f146` (7 commits, 4 migrations as shipped)

Upstream: persisted candidate video discoveries (`save_student_module_videos`, valid YouTube ids only, deduped, max 100/request),
module-assignment reconciliation and counts, candidate narration (Gemini TTS Indian-English read-aloud prompt; `skipElevenLabs`
option), console navigation fixes, display-name lookups, coding history queries. **Upstream adopted my 10-05 login fix**: new
`_shared/login-account-status.ts` (`loginAccountStatus`) keeps `profiles.is_active=false` as a hard block. My other upstream fixes
(sim-ai fallback, `toPublicUrl`, video-quiz fallback) and the admin-login guard are intact; overlays still 3.

| Migration | UAT action |
|---|---|
| `20261005120000` (display names) | As shipped (staff-only gate kept) |
| `20261006100000` (module hierarchy repair) | As shipped (file has its own BEGIN/COMMIT, stripped in rehearsal). New SECURITY INVOKER RPCs `replace_module_group_members` / `move_module_group_member` (all writes still go through the caller's RLS). **`private.user_can_access_module` tightened:** self-granted `user_module_access` rows (`granted_by = user_id`, 72 on UAT) no longer grant access, and only published/active groups count. Measured: candidate×module visible pairs **1,036 → 932** |
| `20261006101000` (quiz bank module identity) | As shipped (`quiz_question_bank.source_module_id`) |
| `20261006120000` (student video retention) | As shipped |

Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, **all 37 admin pages** (expanded sidebar) with 0 errors.
Note: the 2 `admin_error_logs` "Network error: Failed to fetch" rows per Save Module check are aborted requests from the test's own navigation (seen before the deploy too).
Snapshot `~/banking-sb/snapshots/20261006T151721Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-07 — redeployed to `09c83c1` (upstream `41374ac` + 1 follow-up migration pushed to main), 3 migrations

Upstream "Fixed module mapping access": SECURITY DEFINER `staff_can_manage_student` (moved to `private`), staff writes on
`module_group_assignments` and `user_module_access` (trainers/teachers/institute users for students they manage; `granted_by = self`,
never for themselves), `module_visible_to` shows explicitly assigned modules even if unpublished, and curriculum matching via the profile's
institute.

| Migration | UAT action |
|---|---|
| `20261007082238` | **Fixup** (`~/banking-sb/fixups/`): (1) **dropped UAT's open `module_group_assignments authenticated write` (FOR ALL USING/WITH CHECK `true`)**, a pre-existing UAT-only hole that let any candidate assign module groups to themselves; hosted never had it. (2) Non-admin staff cohort-wide rows (`student_id` NULL) are limited to their own institute (`private.my_institute_ids()`) or own college (new `private.my_trainer_colleges()`); scope-less rows (grant nobody) stay allowed. Upstream let any trainer target any college, department, degree or institute |
| `20261007082311` | As shipped (function moved to `private`; policies keep working by OID) |
| **`20261007090000_assessment_access_keep_published_and_student_visible`** (new, pushed to main as `09c83c1`) | Upstream's rewrite of `private.user_can_access_assessment` dropped the `is_published` gate (drafts visible to students with matching modules) and the `metadata.student_visible` path (24/32 seeded banking assessments vanished for every candidate: visible pairs **1,737 → 517**). Restored both, keeping the new `user_can_access_module`-based check and overrides. Live after deploy: **1,734** pairs (−3 from the 10-06 self-grant rule) |

Rehearsal probes: candidate cannot self-assign a module group or self-grant module access; trainer can add own-college and scope-less
cohorts, and is blocked for another college or a department across all colleges; core reads clean as every role. Pre-migration DB dump
`~/banking-sb/snapshots/20261007T083247Z-premig`; deploy snapshot `20261007T083249Z`.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 44 admin pages 0 errors.
Still open: `students` read/write `USING (true)`.

## 2026-10-07 (pm) — redeployed to `5978c42` (4 commits: release scripts + e2e tests only)

No migrations, function, dependency or `.env` changes; the frontend bundle is unchanged (`index-D3b-SqAu.js`). Added:
- `scripts/release/` paste-ready SQL for the **hosted** project. `5978c42` records that hosted still had the broken
  `private.user_can_access_assessment` from `20261007082238` (3 draft assessments candidate-visible) and was repaired with the body of my
  follow-up `20261007090000`. Running their read-only `probe-assessment-gate.sql` on UAT returns `gate_student_visible=1
  gate_is_published=1 gate_body_chars=548`, i.e. UAT already has the correct gate. These scripts are **not** run on UAT.
- `tests/e2e/qa-*` Playwright journeys (student/trainer/admin, transactions, load) on a mocked backend.

Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, all 44 admin pages 0 errors.
Snapshot `~/banking-sb/snapshots/20261007T122203Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-07 (eve) — deployed `4480728`: mapped module groups invisible to candidates (draft status)

**Symptom:** a candidate mapped to a Module Group (Group Mapping → Bulk Assign) saw none of its modules in the journey.
**Cause:** `module_groups.status` defaults to `'draft'`, and **Curriculum Setup → Module Groups** (`AdminModuleGroups.tsx`) created
groups without a status and had no publish control (the pil-admin `ModuleGroupsManager` sets `published`). Both the journey hook
(`useAssignedModuleIds`) and RLS (`private.user_can_access_module`, see the 10-06 tightening above) count only published/active
groups, so the mapping rows existed but granted nothing. On UAT, 10 draft groups held ~92 candidate mappings.

Fix (frontend only, no migration):
- New groups are created `published`; save errors are now surfaced instead of a false "Group saved".
- Draft groups show a **"Draft · hidden from candidates"** badge and a **Publish** button on the Module Groups page.
- Bulk Assign shows a **Draft** badge per group and a red "Draft group selected" warning in Preview.
- One shared rule `isModuleGroupLive()` (`src/lib/moduleAssignments.ts`, mirrors the RLS check) used by the hook and both admin screens.

Data fix on UAT: 9 draft groups set to `published` (MBA - Finance - 1st Semester, Axis Securities, AQM Technologies, Life Insurance,
Yes Securities, Industrial Engineering & Management, Orientation & Wealth Sales Foundation, Syrma SGS - Tech Skills, Equity Derivatives
Certification Examination). "Banking Testing" (0 modules) left draft. Previous statuses in `public._bak_module_groups_status_20261007`.
Verified as the candidate under RLS: the MBA module became visible (11 → 13 visible modules).

**Hosted/PROD:** the same code defect exists there, and draft groups mapped to candidates will need publishing (via the new Publish
button once hosted is deployed).

Known gap (not fixed): Bulk Assign lists every profile, including staff. Roles can't separate them because staff accounts also carry
`candidate`/`student` in `user_roles`.

Verified: admin 5/5; headless: Module Groups shows 1 Draft badge + Publish (Banking Testing); Bulk Assign Draft badge + warning; 0 page errors.
Snapshot `~/banking-sb/snapshots/20261007T123153Z`.

## 2026-10-07 (night) — redeployed to `937135a` (7 commits)

- **Migration `20261007132257`** (as shipped, no fixup): rewrites `private.user_can_access_module` so cohort/institute group
  assignments also match a candidate through `profiles` when there is no `students` row (institute_id, `profiles.institute` as
  college, `profiles.course` as degree) and picks the oldest `students` row deterministically. Rehearsed in BEGIN…ROLLBACK:
  user×module visible pairs **1,833 → 1,833** (no gains or losses on UAT data); candidate reads modules/topics/assessments clean.
- Frontend (Lovable): Group Assign surfaces delete/insert errors and fires `lovable:modules-updated` so open journeys refresh;
  Module Groups revoke surfaces errors; candidate **My Trainer Curricula** also shows curricula returned by the
  `my_assigned_curricula()` RPC (server rule `student_has_curriculum`). The 4480728 draft-group fix is intact.
- `scripts/release/paste/probe-*.sql` read-only probes for the hosted project's migration ledger and live
  `user_can_access_module` body (not run on UAT); QA load-spec tweak.

Verified: admin 5/5; Module Groups Draft badge + Publish and Bulk Assign draft warning still present; 0 page errors; live function has
the profile fallback; `my_assigned_curricula()` callable as a candidate. Snapshot `~/banking-sb/snapshots/20261007T134509Z`.

## 2026-10-07 (eve) — redeployed to `631a9a36`

Since my `5978c42` deploy another session deployed twice (`44807285` module-group publish/draft flag; then up to `937135a9`), which
applied `20261007132257` (rewrites `private.user_can_access_module`: falls back to the **profile's** institute/college/degree when a candidate
has no `students` row; picks the oldest students row). Verified live: the body contains the `me` CTE (upstream's read-only
`probe-module-access-version.sql`: `has_me_cte=1 private_chars=2172`), and my assessment gate is intact (`student_visible` + `is_published`).
The only new commit for this deploy was a release-probe tweak (`631a9a36`); the bundle is unchanged (`index-BTlhk-P0.js`).

Visibility now: candidate×module **986** (was 960; +26 from profile-based matching), candidate×assessment **1,735**.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 44 admin pages 0 errors.
Snapshot `~/banking-sb/snapshots/20261007T155823Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-07 (night) — redeployed to `d35998ab` (16 commits, no Supabase migrations)

Upstream: deadlines section / smart reminders, refined trainer assign panel, curriculum content studio with background build polling
(`build-curriculum-from-content`), LLM Config provider picks, institute→department change in a form. All my guards and upstreamed fixes intact; overlays 3.

**Not applied on UAT, deliberately:** `drizzle/migrations/0000_assessment_uploads_policies.sql` (commit `c38fb314` "Fixed upload storage
area"). It grants **every signed-in user read on the whole `assessment-uploads` bucket**, which holds candidates' recorded assessment answers
(`StudentAssessmentTaker`) and trainer curriculum files. UAT already has scoped `storage_assessment_uploads_scoped_read/_write` (admin,
own-uid folder, trainer-curricula). Raise with the team before hosted keeps it.

**Deploy script change:** `package.json` gained dev-only drizzle/postgres deps without a regenerated `package-lock.json`; `npm ci` would refuse.
`deploy.sh` now runs `npm ci` only when `package-lock.json` changes (`~/banking-checks/deploy.sh` → `~/banking-sb/deploy.sh`).

Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module (the first listed module is now a new group-less one, so no
group-items POST, which is expected and was confirmed against the pre-deploy dump), Student Tier search, 44 admin pages 0 errors.
Snapshot `~/banking-sb/snapshots/20261007T183412Z`. Still open: `students` read/write `USING (true)`.

## 2026-10-08 — fixed: trainer "Build topics, lessons & quizzes from my content" → "No working AI provider" (`dff50a13`, pushed to main)

Reported on the trainer AI Curriculum Builder (NISM Series X-B Level 2 PDF). The **Gemini key was already mapped** (Admin → LLM Config,
provider `gemini`, `gemini-3.6-flash`, global, enabled) and valid. Root cause from the function logs: `build-curriculum-from-content` sent
the PDF to every provider through the **OpenAI-compatible** path as a `file` content part, and **Gemini's OpenAI endpoint rejects that**
(`400 Invalid content part type: file`). OpenAI timed out on the document; NVIDIA (403) and DeepSeek (401) keys are dead.

Fix: when files are attached, call Gemini's **native** `generateContent` with the PDF as `inline_data` (key: `GEMINI_API_KEY` or the `gemini`
row), with the curriculum schema as `responseSchema` (JSON-Schema-only keywords stripped, so output is constrained and always parses) and
`maxOutputTokens 32768`; accept a bare topics array. The configured-provider and Lovable paths are unchanged as fallbacks. Iterations seen while
fixing: a bare array instead of `{topics}`, then malformed JSON before `responseSchema` was added.
Verified: the trainer's own curriculum built **6 topics** in ~2 min (`finishReason STOP`, 36k chars); admin 5/5 and 3-role e2e after.

**Open:** NVIDIA (403) and DeepSeek (401) provider keys in LLM Config are dead, and OpenAI times out on large documents. Replace or disable them.

## 2026-10-08 (pm) — redeployed to `d577d3a5` (6 commits since another session's `eba2249c` deploy; no migrations)

Upstream: video generation adds providers and lengths, 2D style and Indian languages (`generate-video` now reads `SARVAM_API_KEY`,
`ELEVENLABS_VOICE_ID`). On UAT neither is set (ElevenLabs uses its configured key/default voice; there is no Sarvam provider row), so the Sarvam
option will not work on UAT until a key is added. My `toPublicUrl` and Gemini PDF changes are intact; overlays 3.
Verified: admin 5/5, e2e ×2, Coding Challenges 370, Save Module, Student Tier search, 44 admin pages 0 errors.
Snapshot `~/banking-sb/snapshots/20261008T155237Z`. Still open: `students` read/write `USING (true)`; dead NVIDIA/DeepSeek keys.

## 2026-10-08 (eve) — fixed: AI Generated Videos → "runway is not configured" (409) + ElevenLabs "lang is not defined" (`32d303c1`)

Reported for two modules with Visual Provider = **Runway**. Causes:
1. **Runway row disabled.** `llm_provider_configs` had `runway` (feature `video_generation`, model `gen4.5`, key present) with
   `enabled=false` since its creation on 09-24, never tested. `generate-video` only reads enabled rows, so an explicit
   Runway choice returned 409. The key was validated read-only (`GET /v1/organization`: valid, 500 credits, `gen4.5` on tier) and **enabled**
   (DB config, UAT only).
2. **Code bug from `d577d3a5`:** `callElevenLabs` was called with `(…, voiceId, lang)` and uses both, but its signature ended at `targetMinutes`,
   so every ElevenLabs narration threw `ReferenceError: lang is not defined`, both on the forced narration path and the audio fallback.
   Fixed and pushed to main (`32d303c1`).

Verified: the UI path (provider runway, 2D explainer, en-IN) for "The Balance Sheet (The Nucleus of Accounting)" → Runway video + narration
in ~126 s, public link 206 video/mp4; forced ElevenLabs narration → audio in ~2 s. (The narration test overwrote that topic's project with
audio-only; restored to the Runway video by re-signing the stored `videos/runway/<topic>.mp4`.) Admin 5/5 + 3-role e2e after.

**Cost warning:** one Runway video used **96 credits** (500 → 404), so about 4 more fit. Use Veo or "auto" for bulk "Generate Missing", or top up Runway.
Topics already marked Failed must be regenerated from the panel.

## 2026-10-11 — redeployed to `57552460` (104 commits since `32d303c1`, 16 migrations)

Upstream: Robo Assistant / voice simulation layer (`sim-voice`, human banker avatar), in-conversation task workspaces with
server-side validators, speech metrics, assessment experience level + lowercase question difficulty, fail-closed proctoring
telemetry, learning-path intake (`students.job_description/skills/experience`), Admin LLM Config save fix, RBAC table policies.

New schema on UAT: `sim_voice_sessions`, `sim_utterances`, `sim_consent_records`, `sim_avatar_assets`, `sim_voice_profiles`,
`sim_task_fixtures`, `sim_task_submissions`, `sim_validator_runs` (staff-only, holds the answer key), `sim_speech_metrics`,
private bucket `sim-voice-audio`; `sim_events.seq`; `assessments.experience_level` (fresher/intern/experienced);
`assessment_questions.difficulty` now easy/medium/hard (was Easy/Medium/Hard); proctoring pct columns have no default (NULL = not captured).
Menus `simulations`, `live_sessions`, `robo_assistant` registered in menu access + RBAC (all tiers on).

Behaviour changes:
- **Publish = student-visible.** A trigger sets `metadata.student_visible=true` on publish unless the author set it; 8 published
  UAT assessments without the flag became visible (candidate×assessment 2,195 → 2,248).
- **Institute scope is now a server rule** (`private.assessment_institute_open_to`): an assessment mapped via
  `assessment_institute_mapping` or `institute_ids` is visible only to that institute's students (6 scoped published rows on UAT).
- Sim attempt updates limited to the pack manager (was any curriculum staff).
- `llm_settings` readable by every signed-in user (no secrets in it; keys stay in `llm_provider_configs`), writable by admins only.

UAT fixups (`~/banking-sb/fixups/`): `20261010091500_topic_videos_student_read_policy` (UAT `topic_videos.module_id` is text, upstream uuid —
guarded cast); `20261010160000_tech_assessment_catalog_backfill` (UAT `quiz_question_bank.source_module_id` is uuid — compare as text;
UAT has 0 tech questions, so it wrote no papers). Drizzle `0001_create_llm_usage_logs` not needed (table already exists with admin-read RLS).
The modified `20260911132000` is superseded by `20261010203000`, which ran.

Rehearsed in BEGIN…ROLLBACK with candidate/trainer/admin probes first. Verified after: admin 5/5, Coding Challenges 375, Save Module,
Student Tier search, 45 admin pages 0 errors, 3-role e2e ×2. Snapshot `~/banking-sb/snapshots/20261011T115700Z`.
Still open: `students` read/write `USING (true)` (candidate still reads 79 student rows); UAT keeps the older open
"signed in read topic_videos" policy; dead NVIDIA/DeepSeek keys; Runway credits ~404.

## 2026-10-11 (pm) — redeployed to `4193d9f4` (22 commits since `57552460`; no migrations)

Upstream: Robo Assistant fixes + voice/animation enabled, track filter applied to simulations (filter-tracking bug fixed),
Key Features section. `elevenlabs-tts` gains a Gemini TTS path whose default voice reads optional `GEMINI_TTS_VOICE`
(unset on UAT → "Kore"; male/female pick Charon/Kore). `vite.config.ts` adds `optimizeDeps` (dev server only).
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, 45 admin pages ✓, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261011T132713Z`.

## 2026-10-11 (eve) — redeployed to `90a654e0` (8 commits since `4193d9f4`; no migrations, no new env)

Upstream: Robo Assistant voice — hands-free listening resumes after the persona speaks; `elevenlabs-tts` / `_shared` tweaks.
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, 45 admin pages ✓, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261011T145133Z`.

## 2026-10-11 (late) — redeployed to `2da98562` (3 commits since `90a654e0`) — Simulation performance dashboard

Upstream: candidate "Performance" dashboard (`SimPerformanceDashboard.tsx`, linked from My Simulations and Robo Assistant),
backed by RPC `public.sim_candidate_dashboard()` — SECURITY DEFINER, returns the caller's own non-preview attempts (`mine`)
plus every candidate's scored attempts anonymised by `dense_rank` (`peers`: module, mode, score, time; no user ids).
**The RPC ships only as drizzle `0002_sim_candidate_dashboard.sql`** (not in `supabase/migrations`), so `deploy.sh` does not apply it:
it was rehearsed (BEGIN…ROLLBACK, as a candidate: mine=7 peers=3) and applied by hand; copy kept in `~/banking-sb/drizzle-applied/`.
`03_grants.sql` re-grants anon EXECUTE on all public functions, so it now ends with an explicit revoke for this RPC (anon=false, authenticated=true).
Gotcha for future releases: check `drizzle/migrations` for new SQL too — the deploy script only reads `supabase/migrations`.
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, 45 admin pages ✓, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261011T161123Z`.

## 2026-10-14 — redeployed to `4f808d6d` (31 commits since `2da98562`, 11 migrations + drizzle 0003)

Upstream: AI Coach sprints 1–6 (trusted grading, evidence outbox/ledger, skill graphs, learner model, server-side quiz
sessions, pilot controls + shadow runs), trainer workspace + student "module tutor" menu rows, taxonomy write repair
(`can_manage_taxonomy_v1`, admin/super_admin/taxonomy_editor only), persistent sim voice rooms + private `sim-avatar-assets`
bucket (GLB runtime), bulk "generate missing simulations", learning-hours tracking (`learning_hours_report`,
`my_assigned_module_hours` — drizzle 0003, applied by hand, copy in `~/banking-sb/drizzle-applied/`), new
`grade-coding-challenge` function (JDoodle), Vite `manualChunks` (9 `vendor-*` chunks).

**Coach capture triggers** (`coach_source_capture`) now fire on every write to quiz_attempts, assessment_attempts,
student_solved_challenges, module_progress, student_module_topic_progress, sim_attempts, curriculum_topic_progress, plus
`assessment_responses` / `assessment_questions` (invalidate receipts). Rehearsed: ≤100 ms per 20-row write.

**UAT fixup** `20261012120000_coach_sprint3_adapters`: upstream `NOT EXISTS(SELECT 1 FROM topics WHERE id=topic AND
module_id=content)` is ambiguous (42702) because `topics` has a `content` column and the PL/pgSQL variable is also `content`;
the error is not in the adapter's quarantine list, so it would roll back every submitted simulation whose pack names a topic.
Rewritten as `(SELECT tp.module_id FROM topics tp WHERE tp.id=topic) IS DISTINCT FROM content`. Upstream still has the bug.

**Deploy-script change — function ACLs are preserved.** `03_grants.sql` grants anon + authenticated EXECUTE on ALL public
functions, which silently reopened functions upstream revokes (e.g. `coach_enqueue_evidence_v1` — any signed-in user could have
forged graded evidence). `deploy.sh` now snapshots function ACLs after migrations (`~/banking-checks/fn_acl_snapshot.sql`
→ `snapshots/<TS>/fn_acl_restore.sql`), runs 03/05, then restores them. Verified live: enqueue/outbox not callable by
authenticated/anon (anon REST → 401); browser RPCs (coach_contract_v1, submit_quiz, configure_pilot, learning_hours_report) still callable.

Gotchas this release: upstream `package-lock.json` is out of sync with `package.json` (`npm ci` → "Missing: @esbuild/win32-x64");
the only new dep is dev-only `@electric-sql/pglite` (tests), so the build ran on the existing node_modules. Fix upstream with a regenerated lock.
`sim-voice` signs `sim-avatar-assets` GLB URLs with `createSignedUrl` (internal `http://gateway` origin on self-hosted) — harmless
until an approved avatar asset exists (0 on UAT), then it needs `toPublicUrl` like `generate-video`.
Coding: UAT has no `JDOODLE_CLIENT_ID/SECRET`, so Run (`execute-code`) and the new hidden-test grader both fail (pre-existing for Run);
0 of 375 challenges carry `metadata.module_id`, which the grader also requires.

Verified: admin 5/5, Coding Challenges 375, Save Module (now also calls `learning_hours_report` 200), Student Tier search,
admin crawl 42 sidebar pages ✓ 0 ✗ (menu rows changed), 3-role e2e ×2. Candidate×module 1,619 / ×assessment 2,304 unchanged.
Snapshot `~/banking-sb/snapshots/20261014T031415Z`.

## 2026-10-14 (pm) — redeployed to `a8ae5769` (2 commits since `4f808d6d`, 1 migration)

Upstream: in-app, admin-triggered content / AI quality audits (`content-quality-audit`, `coach-in-app-runner`, `_shared/content-quality.ts`;
tables `content_quality_jobs` + `content_quality_reviews`, admin-only RLS, no cron), AI quality gates in the question/coding/curriculum/
sim-pack generators, WebRTC avatar transport, `npm run test:providers` smoke script (package.json only, lock unchanged).
Rehearsed (candidate insert blocked, admin insert ok, rollback clean). The function-ACL restore ran (287 functions;
`coach_enqueue_evidence_v1` still closed) and the sprint-3 `topics.content` fixup is still the live adapter body (upstream still unfixed).
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261014T061900Z`.

## 2026-10-14 (late) — redeployed to `4a2cd7e6` (5 commits since `60a67d3c`, 2 migrations)

(Between my `a8ae5769` deploy and this one, another session deployed up to `60a67d3c` — snapshot `20261014T081541Z`.)

Upstream: trainer module visibility scoped to explicit mappings (`trainer_can_access_module`, `trainer_can_access_admin_module`;
new read policies "Scoped authenticated module reads" / "Scoped admin module reads" / "Scoped admin module topic reads" replace
the old open reads), student curriculum visibility across all identity keys (`student_has_curriculum` rewritten,
`curriculum_assignments.student_user_id/student_profile_id` backfilled — 3 rows on UAT), paginated candidate assessments,
trainer module-import blank-screen fix.

**UAT fixup** `20261014160000_trainer_explicit_module_visibility`: UAT `admin_modules.source_module_id` is **uuid** (text upstream) →
`uuid = text` error; three `::text` casts, nothing else changed.

Measured in rehearsal (per role, summed over every trainer / 30 candidates / admin):
- Candidates: `admin_modules` 2,130 → 372 and `admin_module_topics` 17,910 → 4,007 — the old `USING (true)` reads let every candidate
  read the whole admin catalogue; now only modules they can access. `modules`/`topics` and candidate×module (1,623) / ×assessment (2,304) unchanged.
- **Trainers: effectively unchanged (modules 480 → 470, admin_modules 355 → 355).** Upstream's new scoping is undone by its own older
  policies still on the tables: `admin_modules staff write` / `admin_module_topics staff write` are `FOR ALL` to admin+trainer (so they also
  grant SELECT of every row), and `modules mapped read` → `module_visible_to()` lets any trainer read every published module. Same on hosted.
  Making trainer scope real needs those split into INSERT/UPDATE/DELETE policies and `module_visible_to` narrowed — team decision.
- `curriculum_assignments` still has an open `authenticated read USING (true)` policy (pre-existing).

Verified: admin 5/5, Coding Challenges 375, Save Module ×5 (all 200), Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2.
`admin_error_logs` "Network error: Failed to fetch" rows come from headless checks closing pages (seen on earlier days too);
one "Failed to fetch dynamically imported module" right after the dist swap — the chunk exists, index.html is no-store.
Snapshot `~/banking-sb/snapshots/20261014T090904Z`.

## 2026-10-14 (eve) — redeployed to `afcb5272` (2 commits since `4a2cd7e6`, 1 migration)

Upstream: candidate Learn menu shows "My Simulations" and "My Robo Assistant" again
(`20261014160000_candidate_simulation_menu_access_repair` — note it shares a timestamp with the trainer-visibility file; fixups
are keyed by full basename so no clash), and assessment filters stay wired across Domain/Tech tracks.
The migration re-labels the two `menu_access_controls` rows (tier switches untouched, still all on) and adds both keys to
`candidate_menu_permissions` rows missing them — 7 on UAT, all created 10-12/10-14 from the app's 48-menu default that lacked
these keys (not admin removals), so the backfill is the intended fix.
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261014T101301Z`.

## 2026-10-15 — redeployed to `65bd7b0b` (11 commits since `afcb5272`, 5 migrations)

Upstream: role-scoped Metabase dashboards (`metabase-embed-token` function + 6 `metabase_*` reporting views), proctoring
snapshots linked to the attempt via atomic RPC `append_assessment_proctoring_snapshot` (own, unfinished attempts only),
simulation menus tied to module plans (`simulation_module_plan_catalog`: dedups `menu_access_controls`, tags 7 legacy
aliases `deprecated` + `canonical_key` so Plan Menu Access hides them; tier switches unchanged on UAT — 0 switched on or off),
module-group mapping across both catalogs (`save_module_group_mapping` / `replace_module_group_members` write `modules` and
`admin_modules`), AI video requested/actual duration + quality metadata on `topic_videos`, grounded 3D video controls,
Robo Assistant navigation/continuity/transport fallback, multi-domain AI context (MCP server renamed "Multi-domain Learning Platform").

**Metabase views were a PII exposure on this stack — closed.** They are plain views owned by postgres, so they bypass RLS,
and `03_grants.sql` grants anon SELECT / authenticated ALL on every relation in `public`: as shipped, anyone holding the public
anon key could have read every student's names, scores and proctoring counts over PostgREST. The app never reads them
(only Metabase, with its own DB role), so the UAT fixup revokes them from PUBLIC/anon/authenticated (service_role keeps SELECT)
and `03_grants.sql` now ends with the same REVOKE. Verified live: anon REST → 401 "permission denied for view".
Hosted Supabase's default grants expose these views the same way — upstream should revoke them (or use security_invoker).

UAT fixup `20261014170000_metabase_reporting_views` also: `quiz_question_bank.module_id` and `module_live_sessions.module_id` are text
on UAT (compare as text); `modules` has no `track` column on UAT (track lives in `metadata`), so `m.track` → NULL in the COALESCE.
Metabase itself is not configured on UAT: `metabase-embed-token` answers 503 "Metabase is not configured" until
`METABASE_URL`, `METABASE_JWT_SECRET` and the three `METABASE_*_DASHBOARD_ID` secrets exist.

`mcp` overlay rebased onto upstream (rename + UAT issuer line). The checkout carried a stale working-copy edit to
`supabase/functions/mcp/index.ts` that blocked the fast-forward (deploy aborted before any migration); saved to
`snapshots/20261015T044757Z/mcp-working-copy.patch` and restored — the overlay is the source of truth.

Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2;
candidate×module 1,669 / ×assessment 2,354 unchanged. Snapshot `~/banking-sb/snapshots/20261015T044806Z`.

## 2026-10-15 (am) — redeployed to `ea46395e` (3 commits since `65bd7b0b`; no migrations, no function changes)

Upstream: platform text parameterised for multi-domain learning (50 files, copy/branding), student assessment catalogue
browsing improved and its filters wired. New optional build var `VITE_CANONICAL_APP_URL` (Home page site URL) is unset on UAT and
falls back to `window.location.origin`, i.e. UAT. Bundle audit: hosted refs unchanged vs previous build (the `kbwjokmmzkgjwiqelrdc`
hits are the admin security-migration form default; `*.lovable.app` hits are SEO/OG strings).

Deploy-script change: the Vite build regenerates the bundled MCP server into `supabase/functions/mcp/index.ts` (e.g. mcp-js
0.26.2 → 0.26.3) — that, not a person, was the recurring dirty file that aborted the 10-15 fast-forward. `deploy.sh` now runs
`git checkout -- supabase/functions/mcp/index.ts` before merging; the deployed MCP still comes from the function-fixups overlay.
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261015T054107Z`.

## 2026-10-15 (pm) — redeployed to `8130bbf8` (2 commits since `ea46395e`, 1 migration)

Upstream: trainer console gets a "Create Assessment" menu entry and a clearer candidate bulk upload ("Bulk Upload Candidates",
required vs optional template columns); AI-video progress skips non-UUID fallback topics and topics owned by another module
(stops opaque 409s). Migration `20261015143000_reconcile_topic_progress_upsert` dedups `student_module_topic_progress` by
(student_id, topic_id) keeping the newest row, then adds a unique index — on UAT a no-op: 0 duplicates (15 rows before/after) and
the equivalent `student_module_topic_progress_student_id_topic_id_key` constraint already existed (the new index is redundant).
Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2.
Snapshot `~/banking-sb/snapshots/20261015T121602Z`.

## 2026-10-15 (eve) — redeployed to `04130d70` (6 commits since `8130bbf8`, 2 migrations) — identity/RLS/billing hardening

Upstream closes most P1s from the 10-15 E2E QA (see `~/banking-qa-20261015` report):
- **students/profiles RLS rebuilt** (`20261015170000_identity_rls_and_billing_hardening`): every legacy policy on both tables is
  dropped (incl. UAT's open `students authenticated read/write USING (true)`) and replaced by scoped policies — self, admin, or
  trainer/teacher/institute within `current_user_institute_ids()` (+ trainer's own onboarded students). Rehearsed per role:
  candidate students 93 → 1, trainer 93 → 10 (own institute/onboarded), admin unchanged; candidate cannot edit another student (0 rows).
- **Trigger `prevent_client_identity_control_mutation`** on profiles/students: only admin or `service_role` (auth.role() from JWT
  claims) may change subscription_tier/status/expiry, approval_status, is_active (profiles) or status (students) → candidate
  self-upgrade blocked. Note: a plain psql session (no JWT claims) counts as untrusted too — set
  `request.jwt.claims` role=service_role for manual data fixes on those columns.
- `admin_approve_payment_request` now writes both profiles and students (approved plan no longer reverted on next login).
- `candidate-otp-login`: random auth passwords + rotation of legacy derived passwords on successful OTP (closes the derived-password
  login bypass). The fixed OTP that used to be hard-coded "1234" is now admin-configurable in SMS Gateway settings
  (`sms_gateway_settings.temporary_otp_enabled/temporary_otp`, default on/"1234" — UAT behaviour unchanged; turn off for real SMS).
- New `notification_gateway_settings` (admin-only), password-reset delivery hardening (`RESEND_API_KEY`, `PASSWORD_RESET_ALLOWED_ORIGINS`
  optional), server-side duplicate module-group guard (UAT has 1 existing duplicate group; editing its name/taxonomy will now be refused).

**UAT fixup** for `20261015170000` (two changes, rest verbatim):
1. Students policies subqueried `trainers` directly while UAT's trainers read policy subqueries `students` — the 10-02 infinite-recursion
   pattern; both now call `private.is_my_trainer_row(onboarded_by)` (same predicate, SECURITY DEFINER).
2. Upstream trigger bug: one combined condition referenced `NEW.subscription_expires_at` for students rows; `students` has no such column
   on UAT, so **every non-admin students UPDATE failed** (candidate editing own location). Rewritten as nested IFs per table. Upstream still
   has the bug — it breaks on any DB whose students table lacks that column.

Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2 (candidate OTP login
works after password rotation); candidate×module 1,700 / ×assessment 2,459 unchanged. Snapshot `~/banking-sb/snapshots/20261015T164830Z`.
Still open from QA: trainer module scoping (older FOR ALL staff policies), JDoodle/Metabase config.

## 2026-10-16 — redeployed to `fef5fe39` then `9968cc19` (27 commits since `04130d70`; 3 migrations + drizzle 0005)

Upstream: advanced simulation task workspaces with a code/SQL execution ledger (`sim_execution_runs`, own-or-staff read;
Judge0 via optional `JUDGE0_URL`/`JUDGE0_API_KEY` — unset on UAT → runs report "unavailable"), financial-modelling solver,
trainer visibility of modules granted directly to their institute's students and to the trainer (by module or group,
`user_module_access` "Trainers can view own mapped content"), subscription entitlement/plan display fixes, trainer crash fixes,
transient module-catalog read retry. Domains list made private (drizzle `0005_keep_domains_private`, applied by hand, copy in
`~/banking-sb/drizzle-applied/`; supersedes 0004): readable by signed-in users only — no logged-out page reads it.
Notification gateway settings now persist (UAT `.env`: `VITE_NOTIFICATION_GATEWAY_PERSISTENCE_ENABLED=true`,
`VITE_NOTIFICATION_GATEWAY_SCHEMA_VERSION=20261015160000`). `mcp` overlay rebased (upstream rename).

**UAT fixup** `20261015200000_trainer_direct_group_module_visibility`:
1. `admin_modules.source_module_id` is uuid on UAT → compared/matched as text.
2. **Content-entitlement leak closed:** upstream now builds the trainer scope from the caller's profile for ANY user, and
   "Scoped admin module topic reads" calls `trainer_can_access_admin_module` for every role, so a candidate would have read the admin
   topics of every module granted to classmates in their institute (rehearsed over 30 candidates: 3,849 → 16,257 rows). Both trainer
   functions now return false unless the caller holds trainer/teacher/institute. Rehearsed after fix: candidates 3,849 (unchanged),
   trainers modules 793 → 800 (the intended widening), candidate×module 1,714 / ×assessment 2,507 unchanged.

**Known gap, not fixed on purpose:** the admin Platform Usage Report (admin dashboard + Coding Challenges page) selects
`profiles.plan_tier`, a column UAT doesn't have (no upstream migration creates it) → 400, report shows no profile names/institutes.
Do NOT just add the column: the app takes the highest of `subscription_tier` and `plan_tier` (`resolveEffectiveSubscriptionTier`) and
`prevent_client_identity_control_mutation` does not guard `plan_tier`, so a candidate could self-upgrade by PATCHing it. Upstream should
drop `plan_tier` from the select, or add the column together with the trigger guard (check hosted for the same hole).

Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗, 3-role e2e ×2 (only API error = the
plan_tier 400). Snapshots `~/banking-sb/snapshots/20261016T040345Z`, `20261016T040813Z`.

## 2026-10-16 (am) — redeployed to `f23f2035` (2 commits since `9968cc19`; functions only)

Upstream: `generate-assessment-questions` fallback hardened and bulk fallback questions de-duplicated (`_shared` + function; no
migrations, no new env/provider calls). Verified: admin 5/5, Coding Challenges 375, Save Module, Student Tier search, admin crawl 42 ✓ 0 ✗,
3-role e2e ×2 — only API error is the known `profiles.plan_tier` 400 on the admin Platform Usage Report (deliberately not "fixed" by adding
the column; see 2026-10-16 entry). Snapshot `~/banking-sb/snapshots/20261016T064946Z`.

## 2026-10-16 — mobile admin password reset fixed on UAT (`03bfb448`, functions only)

The reported failure was **Admin → User Management → All Users → Reset Password** for a mobile-backed admin (`<mobile>@bankready.app`). Both `admin-user-actions` and its directly callable fallback `admin-reset-password` still carried the 08-28 blanket OTP-account refusal, although Admin Login has a password field and candidate/trainer OTP now uses a server-issued magic link.

Both reset endpoints now read the target's **database `user_roles`** before changing its password. A target with `admin` or `super_admin` can reset a mobile-backed account, then sign in at `/login/admin` using the ten-digit mobile as User ID and the new password. Ordinary mobile candidate/trainer targets remain refused with OTP guidance; neither client-supplied roles nor `user_metadata.role` can bypass the check. Password strength and caller-admin checks remain enforced.

Successful admin resets atomically store the password and service-managed `app_metadata.admin_password_set=true`, preserving existing app metadata. `candidate-otp-login` preserves that password only while this marker is a boolean true **and the current database role is still admin/super_admin**. Other OTP accounts still rotate their internal password. The previous rotation generated a 77-byte password that UAT GoTrue rejected (72-byte bcrypt ceiling), silently continuing with the old credential; passwords now use one random UUID plus the strength suffix (40 bytes), and a rotation failure aborts the login. No existing user passwords were changed by the release; legacy credentials rotate when those accounts next complete OTP sign-in.

Deployment scope: the frontend/main checkout remains `f23f2035`; no migrations, frontend build, new config or provider calls. Original fix commits `8906ce2e` + `03bfb448` are saved on DEV branch `fix/mobile-admin-password-reset` and the **local UAT repo branch** `uat/mobile-admin-password-reset`. They are now also published on GitHub branch `fix/mobile-admin-password-reset` as `d68c767a` + `91dbd3df`, in [draft PR #1](https://github.com/PluginLive-Technologies/bankingjobreadiness/pull/1). They remain outside GitHub `main`: `.github/workflows/deploy-candidate-auth.yml` automatically deploys changes to `candidate-otp-login` or `_shared` on `main` to the separate hosted Supabase project `kbwjokmmzkgjwiqelrdc`; the current deployment authorization covers self-hosted UAT. Four persistent UAT overlays are installed under `~/banking-sb/function-fixups/`: `_shared/otp-login.ts`, `admin-user-actions/index.ts`, `admin-reset-password/index.ts`, `candidate-otp-login/index.ts`. Future releases must compare/rebase these whole-file overlays when upstream edits them.

Deployed through `~/auto_deploy.sh banking-functions`; only `banking-sb-functions` restarted. Snapshot: `~/banking-sb/snapshots/20261016T071114Z-mobile-admin-reset` (DB, prior live functions, prior overlay tree, deploy entry point and release record). Rollback restores the saved overlay tree and re-runs the function sync; no DB restore is needed for this code change.

Verification: **46/46 focused unit checks**, both live reset endpoints, rejected old password after reset, successful new password before/after OTP, preserved app metadata, rejected anonymous/non-admin callers, weak-password validation, mobile-student refusal despite forged user metadata, normal email-account resets, and OTP rotation for the non-admin account. `~/banking-checks/mobile-admin-reset.cjs` also reproduces the exact All Users dialog in Chromium and confirms a successful reset with zero page errors. All disposable auth users were removed (verified zero remaining); the reported account still has its existing admin role and its password was not changed by testing. Admin login 5/5; all 42 admin sidebar destinations load without page errors; candidate/trainer/admin reach their home pages; Coding Challenges 375, Save Module and Student Tier search pass. The previously documented `profiles.plan_tier` report 400 remains separate from this reset fix. No edge-runtime boot errors or password-rotation failures after the final deploy.

## 2026-10-16 — assessment question generation 503 fixed on UAT and GitHub (`9eae016b`)

Admin → Assessments → Create Assessment could return repeated 503 responses for a JD-based request of **35 MCQ, 3 descriptive and 2 video questions**. The function itself returned `Could not produce the requested unique question mix`; this was not an edge-runtime boot failure. Its deterministic fallback emitted only the requested number of candidates before semantic de-duplication, repeated a long source prefix in every prompt, and cycled a small set of objectives/settings. A long JD could collapse the first five-question batch to fewer than five questions. Separately, AI MCQ relevance was checked against `topic_or_skills` even in JD mode, so an absent topic became the literal context `undefined` and rejected valid JD questions.

`generate-assessment-questions` now validates MCQs against the declared source (JD or topic) plus module labels. Its fallback uses a short source anchor and distinct task/scenario descriptions, searches the bounded bank after excluding earlier prompts, then takes the exact requested counts. The common semantic de-duplication rule, five-question request limit and exact-mix guards are retained. No fake uniqueness from incrementing a variant number. **Fallbacks remain deterministic templates requiring author review**, with `generated_by=deterministic`; valid AI questions are preserved when only part of a batch needs filling. The bank has 48 scenario/objective combinations per type; exhaustion still fails rather than repeating questions.

Code: original local commit `151a3592`, published directly to [GitHub main as `9eae016b`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/9eae016b24936ad62c7a97dca287fabb3a99b526). Only the generator and its HTTP-handler regression tests changed in that push. The auth fixes were published separately in draft PR #1 to avoid triggering the hosted auth deployment described above.

UAT deploy: `~/auto_deploy.sh banking-functions`; persistent overlay `~/banking-sb/function-fixups/generate-assessment-questions/index.ts`. The source/front-end checkout remains `f23f2035`; newer upstream SWOT features and migrations were not part of this function fix. No frontend build, database changes or provider configuration changes. All four existing auth overlay hashes were checked unchanged after deployment. Eight fixup directories are now overlaid by the function sync. Rebase the generator overlay when upstream edits that function.

Rollback snapshot: `~/banking-sb/snapshots/20261016T080537Z-assessment-generation` (DB dump, prior live functions, prior overlay tree, sync/deploy scripts and base SHA). `rollback-generation.sh` in that directory checks the overlay's release marker, removes only the new generator overlay, then runs `~/auto_deploy.sh banking-functions` against the unchanged checkout. The snapshot also contains the prior function tree. No database restore is required.

Verification: **89/89 focused checks** on the current GitHub code plus both fixes (54 generation/lifecycle/de-duplication/provenance/input checks, 35 authentication checks). The handler tests reproduce the reported 35/3/2 mix over eight fallback batches, provider errors/exceptions, exclusion-aware retries, JD-backed AI preservation, mixed AI/template provenance, each non-MCQ type, and refusal after the bounded bank is exhausted. Live UAT checks: admin login 5/5, all 42 sidebar destinations load, Coding Challenges 375, Save Module, Student Tier search, candidate/trainer/admin home pages. Both live password-reset endpoints and the All Users dialog passed again after the function restart; all three disposable auth accounts were removed. The separate admin Platform Usage Report `profiles.plan_tier` 400 remains as previously documented.

Live generation API verification: eight sequential real UAT calls, passing prior question texts as exclusions, returned **HTTP 200 ×8**, exactly **35 MCQ + 3 descriptive + 2 video**, 40 distinct prompts, **all 40 labelled `ai`**. Individual MCQ calls took approximately 60–72 seconds; the final descriptive/video batch took 42 seconds. Large mixed sets therefore still take several minutes with the current provider chain.

Live browser verification: `node ~/banking-checks/assessment-generation.cjs --stable-network` completed the exact Admin → Assessments → Create Assessment → JD → Generate 40 questions flow in **464 seconds**. Eight five-question batches returned HTTP 200; the editor rendered exactly 40 questions with the requested 35/3/2 mix, **37 `ai` + 3 labelled `deterministic` templates**, zero generation errors and zero page errors. The draft was left unsaved. Earlier unproxied Chromium runs were interrupted by `net::ERR_NETWORK_CHANGED` (not server 503s), so this check forwarded identical live UAT requests/responses through Playwright's HTTP client; no response data was mocked. The independent direct API run above also passed all eight batches. Templates must still be reviewed/replaced before publication, as the existing UI warning states.


## 2026-10-16 — full UAT release `b7df31d5`: all three pending SWOT migrations applied

UAT advanced from `f23f2035` to GitHub main `b7df31d543353625e62459af6a6b8e1ffde0961b`
(PR #1 merged). This deploy includes the newer SWOT frontend/function, subscription-menu alias
consolidation, TypeScript fixes, the question-generation fix, and the now-merged mobile admin
password-reset fix. All three pending migrations applied successfully, with no new Drizzle migrations:

- `20261016123000_learning_swot_analytics`: 20 new tables, report/catalog RLS, scoring rules and role permissions.
- `20261016130000_learning_swot_menu_wiring`: existing admin/candidate allowlists include `learning-swot`.
- `20261016140000_rename_swot_menu_labels`: **My SWOT Analytics** for students; **SWOT Analytics** for staff.

All three first passed a `BEGIN…ROLLBACK` rehearsal against the actual UAT schema. The full release
ran through `~/auto_deploy.sh banking main`, which now dispatches to `~/banking-sb/deploy.sh`.
The deploy script has `pipefail` enabled so function-sync failures cannot be hidden by its log pipeline.
It preserved the UAT environment, refreshed grants while restoring 295 function ACL statements,
synced the edge stack, and rebuilt the Vite bundle **on UAT**. Bundle inspection found no DEV,
localhost Supabase or hosted-project API URLs. Current inventory: 310 application SQL migration files,
99 application edge-function entry points, 226 public tables, seven running stack containers.
All 20 SWOT tables have RLS enabled. No added migration files remain between the UAT checkout and
this GitHub release, including the Drizzle directory.

**Current SWOT behavior.** `/learning-swot` and the journey menus show readiness, competency gaps,
Strengths/Weaknesses/Opportunities/Watch-outs, and a weekly action plan. The report aggregates existing
assessment, quiz, coding-practice and completed learning-simulation attempts and saves a versioned
`swot_reports` snapshot. Content views never create mastery. This release uses deterministic templates;
AI narratives remain behind their checker gate and no new LLM configuration/provider call was needed.
The new evidence/catalog tables are foundations for later processing, not a backfilled event ledger.
Student reports target the caller; trainer requests and intervention queues are limited to assigned
learners; admins may request other learners. Assigned job-role names resolve through
`students.target_role_id -> job_roles.name`; the report target score defaults to 70 unless supplied.
Subscription plan cards now combine legacy menu aliases into one row while preserving their enabled flags.

**Necessary UAT function compatibility overlay:** `learning-swot-report/index.ts`, saved locally as
commit `b4d7dadf` on DEV branch `fix/learning-swot-uat-compat-20261016` (not pushed to GitHub).
Upstream constructed a service-key client but overwrote its Authorization header with the user JWT,
so report writes hit user RLS and were silently discarded. The overlay verifies the caller with
`auth.getUser(token)` and keeps the verified server-side client on the service key; existing explicit
learner/trainer/admin scope checks remain in place. It also uses the existing job-role foreign key
instead of selecting nonexistent `students.target_role/target_score`, queries simulation attempts by
`user_id` instead of nonexistent `student_id`, and includes completed attempts only. A failed report
save now returns an explicit error instead of an apparently successful unsaved report. Persistent copy:
`~/banking-sb/function-fixups/learning-swot-report/index.ts`. Rebase this overlay when upstream edits the function.

**Merged patches retired.** PR #1 is now on GitHub main. The `_shared/otp-login.ts`,
`admin-user-actions`, `admin-reset-password`, `candidate-otp-login` and `generate-assessment-questions`
overlays were moved to `~/banking-sb/function-fixups-retired-20261016`. All five deployed files were
verified byte-for-byte equal to `b7df31d5`; the password/reset and generation fixes therefore run from
the repository rather than old whole-file overrides. Four overlay directories remain: `main`,
`live-session-rsvp`, `mcp`, and `learning-swot-report`. Hosted deployment status was not checked.

**Verification:** 46 focused scoring/menu/error/auth/generation checks passed. Admin login 5/5;
all 43 sidebar destinations load, including SWOT; Coding Challenges 375; Save Module and Student Tier
search pass. Candidate, trainer and admin reach their home pages and separately open `/learning-swot`
with HTTP 200, saved report IDs, all four quadrants and zero page errors. The mobile-admin-reset API
and All Users dialog checks pass after retiring the auth overlays, including password preservation
across OTP. The new runnable `node ~/banking-checks/swot.cjs` checks actual report persistence,
candidate isolation, assigned-trainer access, exclusion of unassigned cohort reports, admin access,
and RLS rejection of client-forged report snapshots. All disposable users, mappings and reports were
removed; `profiles` and `auth.users` returned to 114 each, with zero remaining QA auth probes.
No edge-runtime errors were found after release. The separate existing Platform Usage Report
`profiles.plan_tier` 400 remains unchanged; adding that unguarded field is still not a safe fix.
A local full TypeScript check was limited by the stale shared DEV dependencies: four pre-existing
SQL test files import missing `@electric-sql/pglite`; no other compiler errors were reported.
The UAT production build and the focused/runtime checks above passed.

SQL archived with UAT applied / PROD pending in **DB-Scripts** commits `248eed2`, `5571330`,
`ab587a9`, under *Banking Supabase to Postgres*:
`20261016T085929Z__banking_learning_swot_analytics.sql`,
`20261016T085930Z__banking_learning_swot_menu_wiring.sql`,
`20261016T085931Z__banking_learning_swot_menu_labels.sql`.
The archive adds explicit catalog-policy drops for safe repeat execution; all three archived copies
also passed a transactionally rolled-back replay against the deployed schema. DEV is n/a for this
self-hosted Banking stack; no PROD migration was performed.

Rollback material: `~/banking-sb/snapshots/20261016T085651Z` contains the pre-release database dump,
frontend and function archive plus `release-verification.json`. The earlier preparation snapshot
`~/banking-sb/snapshots/20261016T085621Z-swot-release` contains the original deployment scripts,
all original overlay files, and base/target commit records. Restore frontend/functions independently
when possible; review post-release writes before restoring the database snapshot.

## 2026-10-16 — UAT `639fdf9a`: admin SWOT Analytics renders (was an empty tab)

**Symptom:** Admin → Insights → Assessment Reports → **SWOT Analytics** opened `/admin?tab=learning-swot`
but showed nothing. **Cause:** frontend, not database. `Admin.tsx` had no `TabsContent` for
`learning-swot`, so the menu entry selected a tab with no body. Upstream `9e82fe23` adds it, embedding
`LearningSwot` (new `embedded` prop, no second `AppLayout`); `1726ec87` removes a duplicate banner.
The release also carries `38f71683` (Platform Usage Report no longer selects `profiles.plan_tier` →
the long-standing 400 is gone), topic-progress/module-creator fixes and `ai-content` /
`generate-trainer-curriculum` function edits (no new env reads, no direct-provider calls).

**Migrations:** none pending. All three SWOT files were already applied (20 `swot_*` tables, 3
`menu_access_controls` rows, 3 `rbac_role_permissions` rows). Upstream edited
`20261016123000_learning_swot_analytics.sql` in place after it was applied: (1) unique index
`rbac_role_permissions_role_code_menu_key_key` — already present on UAT; (2) a **student `metabase`
"BI Dashboard" menu row** — deliberately NOT applied: unrelated to SWOT, it grants a new student menu
entitlement, and UAT's Metabase views are revoked. Its `ON CONFLICT DO UPDATE SET label` would also
revert the renamed SWOT labels if the file were replayed — never replay it verbatim.

**Verification:** new `node ~/banking-checks/swotadmin.cjs` (admin login → SWOT Analytics → main
content must contain the SWOT page, zero page errors / API ≥400) — passes with readiness cards,
intervention queue and quadrants. `admcrawl.cjs` cannot catch this class of bug: its blank test reads
`#root`, which includes the sidebar. Also passed: admin login 5/5, `swot.cjs` (persistence +
isolation), admin crawl with zero failing destinations, `mobile-admin-reset.cjs`.
Snapshot: `~/banking-sb/snapshots/20261016T131035Z`.

## 2026-10-16 (eve) — AI Generated Videos reach the selected length (`3fd2dc48`, no migrations)

Reported: every topic in the admin **AI Generated Videos** drawer ended as "Preview — needs assembly" with the toast *"Provider returned
a 8s preview; the requested 4 minute lesson is not complete"*. Cause: Veo, Runway and the generic providers render **one 8 s clip**, and nothing
built the 4/8/12-minute lesson from it (`compose-video` is a re-upload placeholder, there is no ffmpeg on the edge). The narration also read only
the topic description (a few seconds). Learners only see `topic_videos.status = 'ready'`, so they saw nothing. Upstream `bb7f18d8` (same day)
only re-labelled the preview as success; `3fd2dc48` supersedes it.

Current `generate-video` flow:
1. Storyboard (LLM) — each scene's `narration` is the exact voiceover, sized at ~2.4 words/s, so the whole script fits the target.
2. **Narration first** (cheap): whole script → ElevenLabs (`mp3_44100_128`, ≤4500-char chunks in parallel, `previous_text`/`next_text`) or
   Sarvam (≤2500-char chunks, WAVs stitched by `_shared/narration-audio.ts`). Non-English scripts go through Sarvam Translate first (all chunks now,
   was capped at 5×900 chars). Duration = bytes/16000 (MP3 CBR) or PCM bytes/byteRate (WAV).
3. Length gate **before paying for visuals**: 4 → 180–300 s, 8 → 300–600 s, 12 → 600–900 s (the bands in the dropdown). Outside → 422 with
   "Narration came out at Ns…"; the row is marked failed.
4. One visual clip from the chosen provider (fallback order as before). If all visual providers fail, the lesson is saved audio-only and the panel
   shows a warning with the provider errors.
5. Result is **ready**: `topic_videos.video_path` = clip, `generation_metadata.narration_url` = narration, `duration_seconds` = narration length.
   `video_projects` gets `video_url` + `audio_url`, `params_json.assembly = "visual-loops-under-narration"`.

Narration is now **required** (ElevenLabs or Sarvam key) — without one the call is 409, never a silent 8 s clip.
Learner player (`ModuleVideosPanel`): when `narration_url` exists, the audio element is the control (play/pause/seek, "watched" at 90 %) and the
clip loops muted behind it. Known limit: the same 8 s visual repeats for the whole lesson; upgrade = one clip per storyboard scene (≈30 Runway
clips per 4-min lesson — cost and the 240 s budget rule it out today). Pre-fix rows with `status = 'preview'` show "Incomplete — regenerate" and are
picked by "Select all missing". Also fixed: the 240 s time budget was stamped at worker boot, starving later requests on a warm worker.

Deployed via `deploy.sh` (snapshot `~/banking-sb/snapshots/20261016T151842Z`, bundle `index-BKZoFW55.js`). Verified: function live (input
validation responds), new chunks in `dist`, admin login 5/5, every admin page passes admcrawl. **Not yet verified with a real generation**
(costs ~$1 of Runway credits + ElevenLabs).

## 2026-10-16 — UAT `d705561f`: student module journey redesign + progress fix (frontend only)

UAT advanced `3fd2dc48` → `d705561f` (3 commits: `5303bcfb` student module learning-journey redesign —
`ModuleDetailView`, `TechStudentJourney`, `CandidateHome`; `d705561f` dashboard progress calculations
via `src/lib/supabaseResult.ts`; candidate menu `robo_assistant` label **"My Robo Assistant" → "My Robo Play"**
(frontend label maps only; `menu_access_controls` rows unchanged)). No migrations, no function changes,
no new `VITE_*` gates, lockfile unchanged.

**Verification:** admin login 5/5 (×2; one earlier pass timed out waiting for the login form right after
the rest restart, not reproducible), `swotadmin.cjs` pass, admin crawl 43/43, Coding Challenges, Save
Module, Student Tier search, and candidate/trainer/admin home pages with zero page errors / API errors.
Snapshot: `~/banking-sb/snapshots/20261016T182515Z`.

## 2026-10-17 — UAT `0ea7f583`: student journey runtime fix

UAT advanced `d705561f` → `0ea7f583` (1 commit). `TechStudentJourney.tsx` used `useMemo` without importing
it after the 10-16 journey redesign (`5303bcfb`); upstream's fix adds the import. The rest of the commit
is e2e test fixtures only (adds the existing `learning-swot` row to the student menu-access fixture). No
migrations, function changes, `VITE_*` gates or lockfile changes.

**Gap closed in our checks:** the 10-16 verification only opened `/candidate/home`, which never mounts
`TechStudentJourney`. New `node ~/banking-checks/journeytabs.cjs` logs in as demo candidate 9100000021
and opens every `/journey/student/tech?tab=…` (module_groups, modules, simulations, robo_assistant,
live_sessions, playground). It fails on any page error, error-boundary text, or an empty `main`.

**Verification:** journeytabs 6/6, admin login 5/5, `swotadmin.cjs`, admin crawl 43/43, Coding Challenges,
Save Module, Student Tier search, and candidate/trainer/admin home pages with zero page/API errors.
Snapshot: `~/banking-sb/snapshots/20261017T022817Z`.

## 2026-10-17 — UAT `0ec72eb8`: AI content maker/checker pipeline, topic persistence, simulation gating

UAT advanced `0ea7f583` → `0ec72eb8` (4 commits): `29d7918e` simulations published through module access,
`c4ad6494` edited topic content visibility, `e048e4b6` AI content quality maker/checker pipeline,
`0ec72eb8` role journey navigation + assessment loading.

**Current behavior**
- **Simulations / Robo Play (candidate):** a sim is listed only if the candidate can access the pack's
  parent module (`user_can_access_module`) AND their plan passes the student `module_simulation` menu row
  (UAT: free=false, beginner=false, advanced/enterprise=true). Legacy `sim_assignments` alone no longer
  grant access. On UAT 47/89 candidates can reach a sim module; 53 are Free. Demo candidate 9100000021
  now sees "No simulations are published for the modules you can access yet" — expected.
- **Topic edits:** Admin topic save writes `content`/`learning_outcome` (`src/lib/topicPersistence.ts`);
  migration backfilled 118 topics whose body lived only in `description`.
- **generate-topics** (new function): maker = LLM via `installLlmFetchFallback` (the hard-coded
  `ai.gateway.lovable.dev` URL is intercepted and routed through UAT's LLM Config providers — no Lovable key
  needed); checker = deterministic `topic-quality.ts`. Writes an evidence pack + `ai_generation_runs` audit
  row. Audit label says `lovable-gateway` even though the call went to the configured provider (cosmetic).
  Measured 68 s for 3 topics. `ai-video-suggest` gains regional video candidates + verification rows.
- **Admin AI Quality Review** reads/updates `video_verification_results` (admin-only UPDATE).

**Migrations (2 upstream, 2 UAT fixups in `~/banking-sb/fixups/`)**
- `20261017130000_topic_content_persistence_repair` — upstream.
- `20261017143000_admin_topic_student_content_visibility` — **fixup**: upstream regex
  `source_module_id ~* '…'` fails on UAT (`uuid ~* unknown`; column is uuid here) → `coalesce(source_module_id, id)`.
  Also keeps the pre-existing direct `private.user_can_access_module(auth.uid(), module_id)` path: upstream
  dropped it and the rehearsal showed 10 candidates losing 9 topics each (topics whose module has no
  `admin_modules` row). After fixup: identical counts for all 89 candidates.
- `20261017150000_ai_topic_video_quality_pipeline` — **fixup**: `ai_generation_runs` already existed (09-25
  shape: actor_id, approval_status, quality_status…) so `create table if not exists` skipped it; fixup adds
  the 13 columns generate-topics inserts (maker_provider, status, response_payload, evidence_pack_id…).
  Without it every audit insert fails (warn only). Note: new policy lets trainers/teachers read all runs.
- `20261017160000_ai_quality_review_controls` — upstream (`quality_score` already numeric → skipped).
- Archived in DB-Scripts *Banking Supabase to Postgres* `20261017T12290{1..4}Z__banking_*` (UAT applied, PROD pending).

**Verification:** rolled-back rehearsal `~/banking-checks/dryrun_20261017.sh` (per-candidate topic visibility
before/after, core reads per role, candidate writes blocked, service audit insert). Live: new
`node ~/banking-checks/topicgen.cjs` (anon reads of 4 new tables = 0 rows; admin generate-topics 200 with
LLM topics, audit row with evidence pack; test rows deleted), journeytabs 6/6, admin login 5/5,
swotadmin, admin crawl 43/43, Coding Challenges, Save Module, Tier search, candidate/trainer/admin homes —
zero page/API errors. Snapshot: `~/banking-sb/snapshots/20261017T121846Z`.

## 2026-10-18 — UAT `38f9f6f2`: live sessions scoped to mapped learners, evidence-grounded video quizzes

UAT advanced `0ec72eb8` → `38f9f6f2` (6 commits: bulk video discovery persistence, student YouTube discovery
fallback, Admin journey transactions/analytics, Trainer lazy-route retry (`lazyWithRetry`), student AI video
schema compatibility, live sessions scoped to mapped learners). No new `VITE_*` gates, lockfile unchanged, no
direct-provider calls added.

**Current behavior**
- **Live sessions (candidate):** visible only if admin, own trainer/requester, the candidate has a non-declined
  RSVP, or the session is `scheduled`/`live`, not a `candidate_request`, and for a module the candidate can access
  (`public.live_session_module_visible` → `private.user_can_access_module`). On UAT 76/89 candidates went from
  2 sessions to 1. **Non-admin trainers now see only their own sessions** (before: all scheduled sessions).
- **Video quizzes:** `video_lessons` / `video_lesson_questions` carry caption/evidence/checker fields; MCQs are
  grounded in an evidence quote (`_shared/video-evidence.ts`); learners get key takeaways.

**Migrations:** `20261017120000_video_quiz_evidence_grounding` (upstream, additive; dated before the 10-17
files but new to UAT). `20261018120000_live_session_module_visibility` — **UAT fixup**: upstream's policy
reads `live_session_rsvps` inline while the rsvps policies read `module_live_sessions` →
`infinite recursion detected in policy` on every read (caught in rehearsal; would have 500'd Live Sessions for
all users). Own-RSVP check moved to SECURITY DEFINER `private.has_live_session_rsvp(session_id, user_id)`.
Both functions: anon EXECUTE false, authenticated true (verified after 03_grants). Archived in DB-Scripts
`20261018T03390{1,2}Z__banking_*` (UAT applied, PROD pending). **Upstream / hosted needs the same fix.**

**Verification:** `~/banking-checks/dryrun_20261018.sh` (reads both live tables as candidate/trainer/admin,
per-candidate session counts). Live: journeytabs 6/6 (now also fails on API ≥400), admin login 5/5, swotadmin,
admin crawl 43/43, Coding Challenges, Save Module, Tier search, candidate/trainer/admin homes — zero page/API
errors. Snapshot: `~/banking-sb/snapshots/20261018T033155Z`.

## 2026-10-18 — UAT `cc737e85`: quiz module-access guard, Robo Play voice diagnostics

UAT advanced `38f9f6f2` → `cc737e85` (2 commits). No migrations, `VITE_*` gates, lockfile or provider changes.
- **AI Quiz (`/quiz`, `ai-quiz`):** candidates can only pick and generate quizzes for modules assigned to them
  (`useAssignedModuleIds`); admins see all published modules. The function now rejects a non-UUID `moduleId`
  (400), inactive accounts (`coach_actor_active_v1` → 403), and modules the caller cannot access
  (`user_can_access_module` → 403); a failed check returns 503 rather than generating. Both RPCs exist on UAT
  and are executable by `authenticated` (verified before deploy).
- **Robo Play voice (`sim-voice`):** failures log a request id + action + DB error shape; missing voice tables/
  columns return "Robo Play voice storage is not ready…" instead of a generic error.

**Verification:** `ai-quiz` with a malformed module id → 400; candidate `/quiz` loads with no page/API errors;
journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 43/43, Coding Challenges, Save Module, Tier search,
candidate/trainer/admin homes — zero errors. Snapshot: `~/banking-sb/snapshots/20261018T055952Z`.

## 2026-10-18 — UAT `02e792ec`: Simulations / Robo Play visible to candidates, video quiz 422, YouTube quota

UAT advanced `cc737e85` → `02e792ec` (4 commits: `0a1122dd` Robo Play sprints 1–6, `d9e947f3` Robo Play plan
entitlement, `1652bb95`, `02e792ec`). Migrations applied: `20261018120000_robo_sprint1_voice_usage_events`,
`20261018130000_robo_sprints5_6_pilot_feedback`, `20261018140000_private_schema_service_role_access`
(rehearsed in BEGIN…ROLLBACK first, `~/banking-checks/dryrun_20261018c.sh`). No `VITE_*` or lockfile changes.

- **Published Simulations / Robo Play were empty for every non-staff candidate.** Two causes, both in
  `sim-attempt` → `_shared/sim-core.ts`:
  1. The plan check selected `profiles.plan_tier`, which does not exist on UAT → PostgREST 42703 → profile read
     as `free` → `module_simulation` is off for free → `{items: []}`. It now selects `*` (keeps the
     highest-of-two-projections rule from `d9e947f3`) and throws if the profile read fails.
  2. Edge functions run as `service_role`, but schema `private` was granted only to `authenticated`, so
     `user_can_access_module` (a wrapper over `private.user_can_access_module`) failed with "permission denied
     for schema private" and every open pack was skipped. Migration `20261018140000` grants `service_role`
     USAGE on `private` + EXECUTE on its functions. This also unblocks any other edge function that calls a
     private-backed RPC with the service client. **PROD (hosted) likely has the same gap — pending.**
- **Video "Generate quiz" returned 422** ("No captions or usable description"): `generate-lesson-video-quiz`
  read the YouTube key from env only, but on UAT it lives in Admin → LLM Settings (`llm_provider_configs`,
  provider `youtube`), so the description was never fetched (YouTube's `timedtext` caption list returns empty,
  so description is the only evidence). New `_shared/youtube-key.ts` (`getYouTubeApiKey`, LLM Settings first,
  env fallback) is now used by `generate-lesson-video-quiz`, `generate-video-mcqs`, `ai-coach` (video mode) and
  `generate-section-content`. `InModuleVideoQuiz` shows the function's reason instead of the generic non-2xx toast.
- **"Fetch more videos" burned the YouTube quota and showed the wrong error.** The Banking Google project's
  `search.list` limit is **99 calls/day** (`defaultSearchListPerDayPerProject`). `ai-video-suggest` ran 3 queries
  × 9 region tiers (27 searches) per request, and its quota `throw` was caught by the loop's own `catch`, so users
  saw "No YouTube videos found for generated queries". It now stops at the first tier with candidates, caps a
  request at 8 search calls (`MAX_SEARCH_CALLS`, `ponytail:` note), logs `YouTube search calls used: N`, and
  returns "YouTube daily search limit reached… resets at midnight Pacific" when exhausted. More than ~12–30
  fetches/day needs a Google quota increase.

**Verification:** `sim-attempt list` for QA candidate `9302610153` (advanced) 0 → 3 items; Jev goal runs on
UAT PASS for My Simulations (`20261018T074006Z-3bc9828f`) and My Robo Play (`20261018T074006Z-8fb17fcd`), each
showing 3 packs (baseline run `20261018T065433Z-6fe374a1` showed "No simulations are published…").
`generate-lesson-video-quiz` for `aMJtqLjAJ24` → HTTP 200, 10 questions, evidence = description (~110 s).
`ai-video-suggest` with exhausted quota → 1 search call + the quota message. journeytabs 6/6, admin crawl and
candidate/trainer/admin logins — zero errors. Snapshots: `~/banking-sb/snapshots/20261018T073432Z`,
`20261018T073651Z`.

## 2026-10-18 — UAT `a25cd761`: Robo Play "malformed JSON" and "More YouTube videos" always failing

UAT advanced `02e792ec` → `a25cd761` (1 commit, functions only; no migrations, `VITE_*` or lockfile changes).

- **Robo Play / simulation turns failed with "The AI returned malformed JSON".** UAT has no `LOVABLE_API_KEY`, so
  `_shared/sim-ai.ts` uses the configured providers. Of those only **Gemini `gemini-3.6-flash`** works (openai `gpt-5`
  rejected every call, nvidia 403, deepseek 401, glm 401 — keys to fix in Admin → LLM Settings). It is a thinking
  model: hidden reasoning counts against `max_tokens`, and at 320 the persona reply stopped mid-JSON
  (`finish_reason: length`, ~12 visible tokens). Configured-path caps are now persona 2048 / default 4096 /
  debrief 6000 (the Lovable path keeps 320/1200/1800). `_shared/llm.ts` sends `max_completion_tokens` instead of
  `max_tokens` to the `openai` provider, so the gpt-5 fallback works (verified directly: ~12 s, valid JSON).
- **"More YouTube videos" → "No public, embeddable, topic-relevant videos passed verification".** Search worked,
  but `checkVideoEvidence` (`_shared/topic-quality.ts`) demanded ~50% of up to 32 concepts from the topic's whole
  content paragraph in a video's title + description; every candidate scored 7–36 vs a 45 pass mark. Without a
  transcript it now scores against the topic **title's** concepts and passes at **30** (`ponytail:` note) —
  calibrated on 516 audited linked videos: passes 86% of directly relevant ones, but also ~half of loosely related
  ones (token overlap is weak; captions or an LLM judge are the upgrade).

**Verification:** `sim-attempt` turns (2) and `sim-voice` turns (3, the screenshot's "yes", "yes" sequence) as QA
candidate `9302610153` all returned in-character replies in ~4–6 s; `llm_usage_logs` since deploy: 6 success,
0 error. Jev on the Robo Play text screen: persona replied (Jev then mis-navigated → BLOCKED, run
`20261018T090201Z-be01c4b5`, shot `005`). `ai-video-suggest` (bulk) for "Wealth Management RM sales mindset:
Regulatory and Risk Context" returned 2 videos with 3 search calls. Vitest (sim/robo/llm/video/topic/module):
696 pass. journeytabs 6/6, admin crawl 43/43. Snapshot: `~/banking-sb/snapshots/20261018T090015Z`.

## 2026-10-19 — UAT `7566a275`: traceable YouTube transcript evidence, admin-only video QA, Robo Play hardening

UAT advanced `a25cd761` → `7566a275` (7 commits: Robo Play voice turns + JSON output hardening (`_shared/sim-json.ts`),
simulation auth/logout fixes, topic-grounded AI video generation, traceable YouTube transcript evidence, media
verification hardening, admin video QA aligned to the scoped payload). No `VITE_*` gates, lockfile unchanged.

**Current behavior**
- **Video discovery audit** (`ai-video-suggest`) writes evidence pack + run + candidates + checks atomically through
  `public.persist_video_quality_audit(jsonb)` (SECURITY DEFINER; EXECUTE only `service_role` — anon/authenticated false,
  verified after 03_grants).
- **AI-quality tables are admin/super_admin only:** `topic_evidence_packs`, `video_candidates`,
  `video_verification_results` (trainers/teachers lost read; on 10-17 they could read). `ai_generation_runs`: admins
  all, other users only their own rows (09-25 actor policy still present on UAT).
- **Transcript evidence:** new `save-video-transcript` function (verify_jwt) stores staff-attested / owner-OAuth /
  caption-file transcripts in `video_transcript_evidence` (service-role only; no RLS policies → 0 rows to clients).
- **compose-video** is a stub that returns 501 until a real long-form assembly worker exists (fake assembly disabled).
- **Known gap (pre-existing, not introduced here): `generate-video` has no caller check.** It validates the body and
  then uses the service client + paid providers; the anon key passes the gateway JWT check (see the `main` overlay
  comment), so an anonymous caller with a valid `topicId` can start a paid generation. Needs a staff check
  (`is_curriculum_staff`) upstream or as an overlay.

**Migrations (both upstream verbatim):** `20261018160000_video_quality_audit_atomic_and_scoped` — its guarded
`review_status` CHECK is skipped on UAT because the same-named 10-17 constraint exists (`…deferred`, which is what the
app uses). `20261018170000_traceable_youtube_transcripts`. Archived in DB-Scripts `20261019T02310{1,2}Z__banking_*`.

**Verification:** rolled-back `~/banking-checks/dryrun_20261019.sh` (RPC as service_role, candidate RPC blocked, role
reads of quality/transcript tables, admin review update). Live: anon REST reads of the new tables = `[]`, anon
`save-video-transcript` 401; journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 43/43, Coding Challenges, Save
Module, Tier search, candidate/trainer/admin homes — zero page/API errors. Snapshot `~/banking-sb/snapshots/20261019T022330Z`.

## 2026-10-19 — UAT `2b2d6411`: "More YouTube videos" checker-agent rescue

UAT advanced `7566a275` → `2b2d6411` (3 commits, `ai-video-suggest` only; no migrations).

- **Why it failed again after `a25cd761`:** `8ae6dab8` ("Harden media verification", 2026-10-18 19:02 IST) set
  `relevanceGating: true` in `checkYouTubeVideo`, so the validator's "Topic relevance score N is below 35" gate (off since
  2026-09-07) stacked on the topic-evidence gate. Long editorial topic titles ("Wealth Management RM sales mindset: Core
  Processes and Workflows") dilute both word-overlap scores: all 49 candidates in the 4 fetches of 2026-10-19 were rejected
  (11–34). The message became "No public, embeddable, topic-relevant videos passed metadata verification".
- **Fix:** both gates stay. When they reject everything, the checker agent (`llmPickVideo`, configured providers via
  `installLlmFetchFallback` — Gemini on UAT) reviews the top 5 playable, hallucination-flag-free candidates against the
  topic title, learning outcome and a 1,200-char content excerpt using `RESCUE_CHECKER_SYSTEM_PROMPT` (useful
  *supplementary* video; partial coverage OK; promos, motivation and personal-finance tips rejected). Approved →
  `verification.checker = "llm-video-quality-checker-rescue"`; otherwise the rejection stands. Logged as
  `Video checker rescue: N candidates; approved=…`. The normal path and `AI_VIDEO_LLM_CHECKER` are unchanged; the original
  strict prompt is `CHECKER_SYSTEM_PROMPT`.
- **Replay evidence (real 10-18/19 pools, Gemini, 3 runs each):** Foundations pool → approved "Wealth Management Industry
  Overview" 3/3; Core Processes pool → approved "Selling to Wealthy Clients"/"Industry Overview" 3/3; pool of negotiation /
  CRM / money-habits / myths videos → rejected 3/3. The strict prompt rejected all three pools.
- **Live:** the rescue ran on UAT (3 candidates, correctly rejected as negotiation/CRM content) before the YouTube quota ran
  out. **YouTube quota:** key in LLM Settings now belongs to project `641154247196` (changed 2026-10-18 08:31 UTC);
  122 fetches / 185 search calls since the 10-18 reset exhausted both projects' 99/day `search.list` allowance.

Vitest (video/youtube/sim/robo/llm/topic/module, 737 tests): only the 3 failures that also fail on `7566a275`
(`curriculumTaxonomyVideoGeneration` bulk discovery, 2× `roboHandsFree`). journeytabs 6/6. Snapshot
`~/banking-sb/snapshots/20261019T030237Z`.

## 2026-10-19 — UAT `a48ed9d8`: 12–15 minute AI lesson videos failed (storyboard timeout, short script)

UAT advanced `2b2d6411` → `a48ed9d8` (functions only; no migrations). Admin → Modules → AI Generated Videos at
"12-15 minutes" failed with 422 for both Wealth Management topics:
- **"Storyboard quality gate failed"**: the whole 15-minute storyboard was one LLM call. Gemini (only live provider)
  hit the 45 s per-provider timeout, OpenAI `gpt-5` rejected `temperature: 0.2`, so the deterministic fallback
  storyboard was used and the gate rejected it.
- **"Narration came out at 626s; needs 720–900s"**: the prompt assumed 2.4 words/s (ElevenLabs actually ~2.0,
  measured on 4 lessons) and the model writes 15–40% fewer words than asked; the check ran only after narration
  had been paid for.

Now (`generate-video/index.ts`): an outline call (`sceneCount = max(4, round(targetSeconds/75))`) then parallel
part calls of ~`STORYBOARD_PART_SECONDS` = 240 s each; `NARRATION_WORDS_PER_SECOND = 2.0`; one retry when a
storyboard reply is not valid JSON; the script is word-checked against the band minimum (×0.95) **before**
narration ("Script is N words; about M are needed…"). `_shared/llm.ts` drops `temperature`/`top_p` for OpenAI
reasoning models (`gpt-5*`, `o*`). Logged: `video storyboard: <source> <scenes> scenes, <words> words for <s> s`.

**Verification:** UAT rehearsal of the storyboard steps (Gemini, real topic content, 900 s): Foundations 1,667 words
(~834 s), Core Processes 1,674 words (~837 s); outline 12–15 s, 4 parallel parts ~15–16 s. Live: function boots
(400 on invalid duration), journeytabs 6/6, admin crawl 43/43. A full paid generation (ElevenLabs + Runway) was
not run. Visuals are still one 8 s provider clip looping under the narration. Snapshot `20261019T143739Z`.

## 2026-10-20 — UAT `6f17f057`: every route lazy-loads with stale-chunk recovery (frontend only)

UAT advanced `a48ed9d8` → `6f17f057` (8 Lovable commits). No migrations, functions, `VITE_*` gates or
`package-lock.json` changes (`bun.lock` only; not used by the UAT build).
- **Routes:** `src/App.tsx` and the journey pages (Admin, Trainer, Institute, TechStudent, PilFeatureMerge) now
  wrap every lazy page in `lazyWithRetry` (generic over the component type; route key defaults to the current
  path). After a deploy, a browser still on the old manifest that hits a missing chunk reloads once per route
  (sessionStorage `lazy-chunk-retry:<route>`), and only errors if the retry fails too.
- `types.ts` gains `trainer_can_access_admin_module` / `trainer_can_access_module` RPC types; both functions
  already exist on UAT and are executable by `authenticated` (no frontend caller yet).

**Verification:** journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 43/43, Coding Challenges, Save Module,
Tier search, candidate/trainer/admin homes — zero page/API errors. Snapshot `~/banking-sb/snapshots/20261020T164405Z`.

## 2026-10-21 — UAT `12371cef`: trainer "Assign module" (Module Builder) blocked by RLS

UAT advanced `6f17f057` → `12371cef` (frontend only; no migrations, functions unchanged). Trainer Portal → Module
Builder → **Assign to students → Assign module** failed for every trainer with *"new row violates row-level security
policy for table user_module_access"*. `TrainerModuleCatalog.assignModule` inserted `{user_id, module_id}` without
`granted_by` (NOT NULL, no default); the only trainer write policy, **"Staff manage mapped student access"**, requires
`granted_by = auth.uid()` and `private.staff_can_manage_student(auth.uid(), user_id)`. Rows now carry
`granted_by: user.id` (session-expired guard added). Admin mapping screens already set it.

Notes: students without a sign-in account (`students.user_id` null, shown as "no login yet") are skipped by design.
Of the 71 `admin_modules`, 4 have no same-id row in `modules` (AUTOMOBILE INSURANCE, Banking app testing,
AQM - Full Stack Developer (Tech), AQM - Retail Banking (Domain)); `user_module_access.module_id` references
`modules(id)`, so direct per-student assignment of those 4 would fail on the FK until they are mirrored.

**Verification:** as trainer Mahalakshmi Prakash in a rolled-back transaction — insert without `granted_by` → the RLS
error; with it → accepted. Served chunk `TrainerModuleCatalog-*.js` contains `granted_by`; journeytabs 6/6, admin crawl
43/43; `tsc` 0 errors. Snapshot `~/banking-sb/snapshots/20261021T051722Z`.

## 2026-10-21 — UAT `7cd1d8ac`: `feature/ffmpeg-long-form-render` merged into main (25 commits, 9 migrations)

Merged by us on request (GitHub main `12371cef` + branch `11559c7f` → merge `7cd1d8ac`). Conflicts: `src/App.tsx`,
`src/pages/TrainerJourney.tsx` (kept main's `lazyWithRetry` on every route + branch route keys `admin`/`admin-journey`
and its new `ModulesAndVideos` import) and `supabase/functions/ai-video-suggest/index.ts` (kept main's checker/rescue
prompts + branch `moduleDescription` param). Pre-push: vite build OK, 44/44 tests in 7 key suites.
`subscription/validity-v1` was NOT merged (582 commits behind main; needs a rebase first).

**What the release adds:** long-form video render jobs (`topic_video_render_jobs`; FFmpeg worker via
`VIDEO_RENDER_WORKER_URL/TOKEN` — **not configured on UAT**, so long-form assembly stays off), YouTube discovery
operations (quota/day + cache + bulk jobs, `manage-youtube-discovery-settings`, `video-bulk-jobs`), YouTube OAuth
caption import (`youtube-oauth-start/-callback`, `youtube-caption-import` — **no OAuth client on UAT**; status call
returns 503 "not configured", the settings card shows not connected; `youtube-oauth-callback` is `verify_jwt=false`
upstream but stays blocked by the UAT gateway allowlist until OAuth is configured), curriculum-grounded topic
generation, scoped trainer curriculum assessments + attempts, spreadsheet module resources (xls/xlsx/csv),
`job_roles.competencies`, tenant-scoped `public_payment_instructions` (learners read active global/own-institute
rows; admin-only writes).

**Access model change (`20261020120000_trainer_module_content_scope`):** `admin_modules`, `topics`,
`admin_module_topics`, `module_questions`, `module_resources(_chunks)`, `topic_videos`, `admin_section_content` and the
`module-resources` storage bucket now use `can_manage_module_content` (admin/taxonomy_editor, or trainer/teacher with
`trainer_can_access_module`/`trainer_can_access_admin_module`) and `module_content_visible_to` (adds learner access via
`private.user_can_access_module` on the module id or the admin module's source module). **Non-admin trainers now see
only modules they manage** (UAT sample trainer: admin_modules 71→63, topics 851→630, admin_module_topics 597→544).
Candidate visibility unchanged in the sample (direct module_id path kept upstream). The 10-17 UAT fixup on the
`admin_module_topics` read policy is superseded. Old open `USING (true)` policies on `curriculum_assessments` removed.

**UAT fixup:** `20261020120000` — `module_resources`/`module_resource_chunks`/`topic_videos.module_id` are TEXT on UAT →
wrapped in new `private.uuid_or_null(text)`; `admin_section_content.module_id` is UUID on UAT while section helpers take
text → `module_id::text`. Upstream verbatim failed with `function can_manage_module_content(uuid, text) does not exist`.
The two in-place edits to applied migrations (10-14, 10-15) only add uuid/text casts UAT already had via fixups.

**Performance regression (open):** per-row RLS helpers are slower. Candidate Modules tab: `topics?select=*` 3.6 s,
`admin_module_topics?select=*` 2.5 s (was ~1.2 s for topic RLS on 10-08). Rehearsal sample (count of 4 content tables):
candidate 1.7 s → 4.9 s, trainer 0.24 s → 6.5 s. A full per-user rehearsal over 89 candidates + trainers did not finish
in 10 min and was cancelled (it holds DDL locks — **cap rehearsal statements with `statement_timeout`**).

**Verification:** live role probes (anon reads 0 on all new tables, no anon EXECUTE on new helpers, candidate cannot
write admin_modules/topics/curriculum_assessments/payment instructions, trainer cannot update unmanaged modules or
payment rows); journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 42/43 (only the expected OAuth-status 503),
Coding Challenges, Save Module, Tier search, candidate/trainer/admin homes. DB-Scripts `20261021T13000{1..9}Z__banking_*`.
Snapshot `~/banking-sb/snapshots/20261021T125057Z`. Scripts: `~/banking-checks/dryrun_20261021.sh`, `timing_20261021.sh`.

## 2026-10-22 — UAT `f9457aee`: ffmpeg branch round 2 (12 commits, 3 migrations) — assessments follow module assignment

Merged by us (main `7cd1d8ac` + branch `1291bf40`); conflict only in `TechStudentJourney.tsx` (kept main's
`lazyWithRetry`, dropped `AIPlayground` which the branch removed). Pre-push: build OK, 78/78 tests in 16 suites.

**Behaviour change — candidate assessment visibility (`private.user_can_access_assessment`):** published assessments
are visible when the candidate has an explicit override, OR one of the assessment's `selected_modules` / `module_id`
is accessible via `private.user_can_access_module`, OR the assessment is **unlinked** (no modules) and
`metadata.student_visible = true`. `student_visible` no longer opens a module-linked assessment to everyone.
UAT: visible candidate×assessment pairs **2,706 → 1,003**; all 89 candidates lost some (e.g. NISM VIII, Test Engineer
series, Functional Tester); none gained. Deployed as upstream intends (two branch commits + e2e
`student-mapped-assessments`); the 10-07 reverse fix is superseded. To restore old behaviour, re-add the
`student_visible` branch for linked assessments in that function.

Other: student analytics report exports, assessment report list/role-access fixes, SWOT intervention labels, single
student AI chat entry (playground removed), BankReady assistant branding removed, student report tables
(`project_assignments`, `student_project_progress`, `proctoring_*`) now owner(auth uid or students.id)/admin only via
`private.current_user_owns_student_id(text)` — trainers no longer read candidates' proctoring rows directly.

**UAT fixup:** `20261021160000_student_report_identity_access` — `project_assignments.student_id` and
`student_project_progress.student_id` are UUID on UAT → `student_id::text`. DB-Scripts `20261022T*__banking_*` (3 files).

**Verification:** rehearsal `~/banking-checks/dryrun_20261022.sh`; journeytabs 6/6, admin login 5/5, swotadmin,
swot.cjs isolation, admin crawl 42/43 (expected OAuth-status 503), Coding Challenges, Save Module, Tier search,
candidate/trainer/admin homes. Snapshot `~/banking-sb/snapshots/20261022T004338Z`.

## 2026-10-22 (later) — UAT `d048aa34`: ffmpeg branch round 3 (6 commits, frontend only)

Merged by us (main `f9457aee` + branch `fc13a267`). Conflict only in `TrainerJourney.tsx`: the branch re-formatted the
lazy imports as plain multi-line `lazy(...)`; kept main's `lazyWithRetry` block. Build OK, 39/39 tests in 7 suites.
No migrations, functions, gates, lockfile or config changes.

**What changed:** learning reminders load correctly with right category counts; trainer dashboard metrics wired to
real data; dashboard metric scope/calculation fixes (+ Playwright `tests/e2e/dashboard-metrics.spec.ts`, new
`npm run test:e2e:dashboard-metrics`); "Modules Coach" removed from student modules; student curriculum content
visibility fix.

**Verification:** journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 42/43 (expected OAuth-status 503), Coding
Challenges, Save Module, Tier search, candidate/trainer/admin homes — zero page/API errors.
Snapshot `~/banking-sb/snapshots/20261022T033500Z`. PilVidya: no new upstream commits (stays `9c3faa77`).

## 2026-10-22 — migration completeness check on UAT `d048aa34`

`~/banking-sb/reconcile.py` (expected objects from all 344 migration files vs live catalog). **Tool fix:** it read
`information_schema.columns/views` as `banking_owner`, which hides objects that role holds no privileges on (every table
the deploy creates as `postgres`) → 1,238 false "missing". Now reads `pg_attribute`/`pg_class`. Result: **159 missing,
all explained — no migration left unapplied:**
- 110 policies — upstream policies UAT deliberately replaced or skipped (e.g. `20260911130000_security_rls_fix` 18,
  `20260928150000_fix_profiles_rls_recursion` 10 — skipped pending team decision, USING(true) on profiles).
- `20260923000000_repair_missing_modules` (4 tables + columns) — **skipped by design**: PilVidya file leaked into this
  repo, invalid SQL, references PilVidya tables; nothing in Banking uses them.
- `staff_can_manage_student` — lives at `private.staff_can_manage_student(_staff, _student_user, _student_id)` (10-07 fixup);
  the 2 policies using it resolve.
- 11 columns from 07-10/08-11 files whose tables pre-existed with another shape; 3 timestamp/created_by columns on
  live_session_rsvps / module_prerequisites / curriculum_videos (fixup-shaped tables; no frontend reference);
  1 `pg_temp` helper (never persistent).
- drizzle: 0001/0002/0003/0005 applied; 0000 superseded by UAT's scoped `storage_assessment_uploads_*` policies; 0004's
  anon grant on `domains` superseded by 0005 (03_grants re-adds the anon GRANT each deploy, but the only read policy is
  `TO authenticated` → anon reads 0 rows).
- 38 tables have RLS on with zero policies — all service-role-only internals (`coach_*`, `swot_*` internals,
  `youtube_*`, `video_bulk_*`, `video_transcript_evidence`); none is read directly by `src/`.

## 2026-10-22 (later) — UAT `6e0757f5`: candidate Assessments page no longer empty (hidden track filter removed)

**Symptom (reported):** candidate Himanshu Bhagat (enterprise, tracks {domain,tech}, `profiles.preferred_journey_track =
tech`) saw "No assessments available yet" although the DB granted 18 (all Domain-track). **Cause:** `5df5e0ef` (deployed in
`f9457aee`) added a hidden filter in `src/pages/Assessments.tsx` that dropped every assessment not matching the profile's
preferred track, before the Track dropdown — so choosing "Domain" could not bring them back. 5 candidates prefer Tech
(would see nothing; only 2 published Tech assessments exist), 13 prefer Domain (lost the Tech ones).
**Fix (upstream `e564b3c6`):** `filterAssessmentsByStudentModuleAccess` only; the preferred track is no longer applied or
pre-selected — the Track dropdown defaults to **All Tracks** and is an optional filter.

**Still stricter than the DB (open, upstream decision):** the page's client-side module check
(`useAssignedModuleIds` + `expandAssignedModuleAliases`) only counts direct `user_module_access` + group mappings, while
`private.user_can_access_assessment` also grants via other module-access paths. Himanshu: DB 18, page 5.

**Verification:** new `node ~/banking-checks/assesslist.cjs` (candidate /assessments lists cards, Track = All Tracks, no
errors); journeytabs 6/6, admin login 5/5, swotadmin, admin crawl 42/43 (expected OAuth 503), Coding Challenges, Save Module,
Tier search, all home pages. Snapshot `~/banking-sb/snapshots/20261022T044328Z`.

## 2026-10-22 (eve) — UAT `5fc5b48f`: readable labels, trainer module titles, topic video batches (ffmpeg round 4)

main `62ae1d0c` (2 commits pushed by the team: readable module/student labels, module titles in trainer progress) +
merge of `feature/ffmpeg-long-form-render` `e1d1ec50` (4 commits: trainer module topic video batches, bulk video discovery
limited to confirmed batches, admin AI topic-generation diagnostics). Clean merge, build OK, 28/28 tests in 7 suites.
No migrations. `video-bulk-jobs` now allows **trainers** (was admin-only) but only for modules they can access
(`trainer can access` check per selected module → 403); anon → 401.

**Open regression (upstream `62ae1d0c`):** `ActivityTimeline`, `StudentOverview`, `StudentProfilePage`,
`LearningAnalytics` query `modules?select=id,title,source_module_id`; **`modules.source_module_id` does not exist**
(only `admin_modules` has it; no migration adds it) → 400 on UAT, so labels for `modules`-table modules fall back to ids.
Pages still render. Fix = select `id,title` from `modules` (or add the column via a migration if hosted relies on it).

**Verification:** assesslist ✓ (All Tracks), journeytabs 5/6 (playground: the 400 above, repeatable), admin login 5/5,
swotadmin, admin crawl 42/43 (expected OAuth 503), Coding Challenges, Save Module, Tier search, all home pages.
Snapshot `~/banking-sb/snapshots/20261022T115213Z`.

## 2026-10-22 (night) — UAT `37ef5db4`: modules label query fixed; admin topic generation diagnosed

**`37ef5db4` (deployed, pushed to main):** `ActivityTimeline`, `StudentOverview`, `StudentProfilePage`, `LearningAnalytics`
now select `id,title` from `modules` (the column `source_module_id` exists only on `admin_modules`) → the 400 is gone;
journeytabs 6/6 again, admin login 5/5, assessesslist ✓. Snapshot `~/banking-sb/snapshots/20261022T122751Z`.

**Admin → Modules → "Generate Topics with AI" → "The configured AI providers did not return grounded content" (503).**
`ai-content` (`type: module_topics`) tries providers in `llm_provider_configs` order with a fixed **45 s per-provider
deadline** (`LLM_PROVIDER_TIMEOUT_MS`, `_shared/llm.ts`). On UAT: `lovable` has no key; the `litellm` (central gateway) row was
scoped to `bulk-export-worker` only; `openai` gpt-5 and `gemini` gemini-3.6-flash time out; `nvidia`/`deepseek`/`glm` keys invalid.
A grounded 3-8 topic answer is ~18k completion tokens: the gateway (gemini-2.5-flash) **completed it in 85 s** (spend log
status success) after the function had already aborted at 45 s.
- **Applied (config, live):** new `llm_provider_configs` row `provider=litellm, application_feature='ai-content', priority 1`
  (copy of the bulk-export-worker row) → ai-content now goes through the gateway first.
- **Prepared, NOT deployed:** `373d1441` on UAT-checkout branch `fix/ai-content-provider-timeout` — per-feature deadline
  (`ai-content` 150 s; default 45 s; worker limit 300 s) + `src/test/llmProviderTimeout.test.ts`. Needed for long sources
  (e.g. "Test Engineer - Product-Level Knowledge - Life Insurance", 4,821-char description).
- **Not a bug:** modules with a very thin source (e.g. Credit Card, 52-char description, no uploads) make the grounded prompt
  return fewer than 3 topics → 422 "empty or unrecognized content response". Add a real description or upload curriculum.
- Probe: `node ~/banking-checks/topicsgen.cjs <moduleId> "<description>" "<title>"` (read-only).

## 2026-10-22 (night, later) — UAT `a61c7014`: Admin "Generate Topics with AI" now completes (4 fixes)

Pushed to main and deployed, verified on the Life Insurance module (`modules` b898449f…, 4,821-char source):
1. **Routing (config):** `llm_provider_configs` row `litellm` / `application_feature='ai-content'` / `gemini-2.5-flash` /
   priority 1 → ai-content goes through the central LiteLLM gateway first (gemini-3.8-flash tried: no better, 149 s — reverted).
2. **`373d1441` per-feature provider deadline:** `providerTimeoutMs("ai-content")` = 150 s (default 45 s unchanged). A
   grounded 3-8 topic set is ~18k completion tokens = 60-90 s; the old 45 s aborted successful gateway calls.
3. **`bf08e20f` case-study headings:** the validator (`ensureRichContent`) requires `### Case Study 1: Foundation`,
   `### Case Study 2: Workplace Application`, `### Case Study 3: Exception and Risk` but no prompt said so → prompts and
   tool schema now state the exact headings; label check accepts "&".
4. **`ae5bd9d8` retry once:** a rejected response (model truncates one topic's content mid-sentence — observed 579 words,
   one case study) is retried once while < 140 s elapsed, so two calls fit the 300 s worker. 502/503 still return at once.
5. **`a61c7014` title rule:** `checkGeneratedModuleTopics` rejects the whole set unless every title has >60% (and ≥2) of its
   words verbatim in the source; the prompt only said "specific" → prompt + schema now state the rule.

**Result:** 0/5 → 2/3 successful runs; successful runs take 160-200 s when the retry is needed (UI spinner the whole time).
Remaining failure mode: the model truncates a topic on both attempts → 422 "AI provider returned an empty or unrecognized
content response"; clicking Generate again usually works. Thin sources (e.g. Credit Card, 52 chars, no uploads) still
yield <3 topics → add a real description or upload curriculum. Probe: `node ~/banking-checks/topicsgen.cjs <id> "<desc>" "<title>"`.
`llmFallbackCoverage` has 1 pre-existing failure on main (expects an older prompt phrase).

## 2026-10-22 (late) — UAT `8a915934`: ffmpeg round 5 merged; topic generation now 3/3

`45377ff7` merges branch `4d50d7b9` (module generation + OAuth setup diagnostics): shared
`_shared/module-content-quality.ts` `checkRichLearningContent` replaces ai-content's local case-study check (accepts any
`##`–`######` heading, with or without the "Case Study" prefix, exactly one of each required type); we carried the "&"→"and"
tolerance into it. Provider failures now return per-provider diagnostics (`summarizeProviderFailures`); LLM Settings and
YouTube Discovery settings show OAuth setup diagnostics, and `youtube-oauth-start` no longer 503s the admin LLM page
(admin crawl 43/43 again). Kept from main: 150 s ai-content deadline, retry-once, heading + title prompt rules.

`8a915934`: after the merge 4/4 attempts failed "three to eight topics" — the Life Insurance source has 10 numbered sections and
the model returned >8. The `topics` tool schema now has `minItems: 3, maxItems: 8` and the prompt says to merge related sections
when the source lists more than 8. **Result: 3/3 Life Insurance runs succeed in ~68 s, first attempt, no retries.**

**Verification:** topicsgen 3/3; journeytabs 6/6, admin login 5/5, assesslist ✓, swotadmin ✓, admin crawl **43/43**, Coding
Challenges, Save Module, Tier search. 31/31 tests in the touched suites (incl. `llmFallbackCoverage`, fixed on the branch).
Snapshot `~/banking-sb/snapshots/20261022T152444Z`.

## 2026-10-22 (night) — UAT `0b5521b0`: YouTube bulk jobs pause on quota exhaustion (ffmpeg round 6)

Merged branch `e2548bf4` (2 commits: pause YouTube bulk jobs on quota exhaustion; harden Admin and Trainer bulk YouTube
generation). Clean merge, build OK, 30/30 tests. Migration `20261022130000_youtube_bulk_quota_pause` (applied, rehearsed in
rollback first) replaces `public.claim_video_bulk_job_item(uuid)`: failed items are **never auto-reclaimed** (only the explicit
retry action re-queues them), so a provider/quota failure ends the run instead of burning the remaining daily YouTube budget
(99 search calls/day on UAT); a job with failed-but-retryable items becomes `paused`; worker leases expire after 3 min and items
stop after 4 attempts. Still `service_role`-only (anon/authenticated EXECUTE false). Functions changed:
`video-bulk-jobs`, `generate-trainer-curriculum`, `_shared/video-discovery-policy.ts`.

**Verification:** journeytabs 6/6, admin login 5/5, assesslist ✓, swotadmin ✓, admin crawl 43/43, Coding Challenges, Save Module,
Tier search, anon `video-bulk-jobs` 401. Snapshot `~/banking-sb/snapshots/20261022T172955Z`.

## 2026-10-23 — UAT `1227b08a`: admin login diagnostics, YouTube key test without quota (ffmpeg round 7)

Merged branch `4009587a` (3 commits). Clean merge, build OK, 20/20 tests. No migrations.
- **Admin login diagnostics:** new `src/lib/adminAuth.ts` + `Login.tsx` show clearer reasons when admin sign-in fails. `AuthContext`
  untouched — the `rolesUserId` role-race gate is intact (admin5 10/10).
- **LLM Settings → YouTube provider "Test":** `manage-llm-providers` no longer spends YouTube search quota on a key test and
  de-duplicates repeated test requests. Function stays admin-only (`requireAdmin`; anon rejected — returns 500 not 401, pre-existing).

**Verification:** admin login 5/5 ×2, journeytabs 6/6, assesslist ✓, swotadmin ✓, admin crawl 43/43, Coding Challenges, Save Module,
Tier search, candidate/trainer/admin homes. Snapshot `~/banking-sb/snapshots/20261023T044442Z`.

## 2026-10-23 — UAT `2501259f`: homepage repositioned as an AI-powered LMS (ffmpeg round 8)

Merged branch `4c85a90e` (3 commits, `src/pages/Home.tsx` + `tests/e2e/home-requirements.spec.ts` only). Public homepage now
positions PluginLive as an AI-powered LMS for four audiences — Corporate Learning & Development, Institutes & Universities,
Hire · Train · Deploy, Software & Testing Teams — with Solutions / Capabilities / Learning journey / FAQ sections (capabilities
consolidated; ~1,000 lines removed). No backend, migration or config changes.

**Verification:** homepage at 1440 px and 390 px: no page errors, no failed requests, no horizontal overflow; admin login 5/5,
journeytabs 6/6, assesslist ✓, candidate/trainer/admin homes clean. Snapshot `~/banking-sb/snapshots/20261023T065605Z`.

## 2026-10-23 — UAT `f5d01e5e`: simulation generation fallback + trainer module scope (ffmpeg round 9)

Merged branch `8b520206` (3 commits; `_shared/sim-ai.ts`, `sim-generate-pack`). Clean merge, build OK, 81/81 tests. No migrations.
- **Simulation AI fallback:** credit, transient gateway (502), stream, empty-output and format failures on the Lovable Responses
  call get one fallback through the configured providers (`aiJsonViaConfiguredProviders` → `_shared/llm.ts`, i.e. LiteLLM on UAT);
  402/429 from that chain are passed through, anything else → 502 "temporarily unavailable; no simulation draft was created".
  Never a fabricated simulation. UAT has no Lovable key, so it already uses the configured-provider path.
- **Trainer module scope:** `sim-generate-pack` now only lets a trainer generate packs for modules they can access. Anon → 401.

**Verification:** admin login 5/5, journeytabs 6/6, assesslist ✓, candidate/trainer/admin homes clean, no function boot errors.
Snapshot `~/banking-sb/snapshots/20261023T082343Z`.

## 2026-10-23 — UAT `c759687c`: bulk-video failure recovery + Trainer video discovery errors (ffmpeg round 10)

On top of `94012d3f` (deployed separately: View Results 406 fix, Learning Tracker trainer filter, trainer module-group
delete, live mic wave for video answers; 3 migrations). Merged branch `f3c83dd4` (2 commits, frontend + e2e only): Admin bulk
video jobs show clearer failure/retry recovery; Trainer journey surfaces video-discovery errors instead of failing silently.
Clean merge, build OK, 15/15 tests. No migrations or function changes.

**Verification:** admin login 5/5, journeytabs 6/6, assesslist ✓, admin crawl 43/43. Snapshot `~/banking-sb/snapshots/20261023T090757Z`.

## 2026-10-23 — UAT `39a51f5d`: Admin "Generate a simulation" 502 fixed

**Symptom:** Admin → Modules → AI Simulations → Generate → `sim-generate-pack` 502 ("The AI returned no response twice" /
"invalid response twice ($.title is required)"). UAT has no Lovable key, so `_shared/sim-ai.ts` uses the configured-provider path
(`callLlmChatCompletion`, feature **`simulation`**), which had no gateway route → global `openai gpt-5` (reasoning used the whole
4096-token budget → empty content) then `gemini-3.6-flash` (truncated).
1. **Config (live):** `llm_provider_configs` row `litellm` / `application_feature='simulation'` / `gemini-2.5-flash` / priority 1
   (same gateway route as `ai-content`). Also covers candidate persona turns and debriefs.
2. **`39a51f5d`:** configured-provider output cap raised from 4096 to **12000** for pack/section generation (persona_turn 2048 and
   debrief 6000 unchanged). A pack spec is ~10 KB JSON; the gateway stopped at 4082/4320 tokens → truncated object → parser fell
   back to an inner object without `title`. A full pack used 8,465 completion tokens.

**Verification:** `node ~/banking-checks/simgen.cjs <moduleId> <topicId> "<topic title>"` (creates a DRAFT pack — delete after):
2/2 Life Insurance topics → 200 in 28-38 s (was 502 after 105 s); test drafts deleted (sim_pack_versions + sim_packs, owner =
admin@bankready.app). journeytabs simulations/robo ✓, admin login 5/5, admin crawl 43/43. Snapshot `20261023T102043Z`.

## 2026-10-24 — UAT `03cb8c37`: Metabase role dashboards, SWOT evidence pipeline, learner-data RLS hardening (ffmpeg round 11)

Merged branch `a26aa150` (11 commits) into `main 39a51f5d`; clean merge. The merge commit also updates the
`roboSprint34Contracts` assertion to the 12000 sim token cap. Build OK. vitest 1867/1872: the same 5 tests already fail on `main` and the branch
(mediaReleaseVerification, roboHandsFree ×2, simulationAuthAndLogoutRegression, plus the fixed roboSprint34 one).

**Migrations (9):** trainer_admin_group_assignment, metabase_role_dashboard_enrichment, learning_swot_evidence_pipeline,
metabase_assessment_score_accuracy, metabase_student_activity_metric_accuracy, metabase_admin_coverage_accuracy,
metabase_trainer_reporting_accuracy, trainer_student_data_rls_hardening, admin_profile_role_escalation_guard.
DB-Scripts `20261024T085749Z`…`T085757Z` (PROD pending).
- **UAT fixups** for `20261023130000_metabase_role_dashboard_enrichment` and `20261024120000_metabase_student_activity_metric_accuracy`:
  drop `m.track::text` (UAT `modules` has no `track`; `track` lives on `domains`) and `aa.updated_at` (UAT `assessment_attempts`
  has no `updated_at`). The COALESCE falls back to `metadata->>'track'` / `started_at`.
- **`~/banking-sb/sql/03_grants.sql`:** the hard-coded 6-view Metabase revoke is now a DO block revoking ALL from
  PUBLIC/anon/authenticated on **every** `public` view/matview named `metabase%` (15 views now). Verified: anon REST → 401/42501.
- **RLS rehearsal (rolled back):** candidate `profiles.role` escalation BLOCKED, candidate score insert BLOCKED, trainer
  self-approve BLOCKED, admin grading update OK, cross-user attempt updates 0 rows, candidate own profile update OK.
- **Cost:** full-table reads of `student_module_progress` went from 16–27 ms to 0.6–1.6 s (admin/candidate/trainer).
  `private.trainer_can_view_student_data` runs once per row, which matters for unfiltered admin/trainer scans. Filtered
  learner reads stay fast. If trainer/admin progress pages slow down as data grows, rewrite the policy as
  `student_id = any((select visible_student_ids()))` (one initplan).

**`learning-swot-report` overlay retired.** The 10-16 whole-file overlay (`function-fixups/learning-swot-report`) predated
upstream's rewrite and crashed (`toFixed` of undefined). Moved to `~/banking-sb/function-fixups-retired/learning-swot-report-20261024`.
Upstream no longer reads `students.target_role` / `learning_simulation_attempts.student_id`. 3 overlays remain.

**Gateway header buffer (new, both layers).** Admin SWOT then failed with `profiles: 502 Bad Gateway`. Upstream batches
100 ids into `user_id=in.(...)` (~3.7 KB URL). PostgREST echoes the query in `Content-Location`, and nginx's 4 KB
`proxy_buffer_size` gave "upstream sent too big header". 80 ids passed and 100 failed. Fix: `proxy_buffer_size 16k; proxy_buffers 8 16k;`
in `~/banking-sb/gateway.conf` (server level; reloaded with `nginx -s reload`) **and** in the host
`/etc/nginx/sites-available/banking-react.conf` banking 443 server block (backups `*.bak-20261024T-hdrbuf`). Each layer
needs it: functions call `http://gateway:80`, and browsers come through the host nginx.

**Verification:** admin login 5/5, journeytabs 6/6, assesslist ✓, swotadmin ✓ (93 learners in scope), admin crawl ✓,
e2e users ✓, cc/mod/tier ✓, trainermods/trainersearch/resultspage ✓. Snapshots `20261024T083745Z`, `20261024T084528Z`.

## 2026-10-24 — UAT `68a98e61`: BI Dashboard in every journey + SWOT gateway retries (ffmpeg round 12)

Merged branch `3cd93aea` (4 commits) into `03cb8c37`; clean merge. Build OK. vitest 1877/1879 after the fix below; the
4 failures already on `main` remain.
- **BI Dashboard:** migration `20261024170000_metabase_bi_dashboard_menu_access` (DB-Scripts `20261024T094520Z`, PROD pending).
  It adds menu_key `metabase` for student/trainer/teacher/admin on all plans, and appends `metabase` to all 27 admin tab
  lists and all 152 candidate menu lists (plus the column defaults). `metabase-embed-token` requires a JWT (anon → 401).
  **UAT has no Metabase** (no container, no `METABASE_*` in `functions-secrets.env`, no `VITE_METABASE_ENABLED`), so students
  see "Metabase is ready to connect — Configure VITE_METABASE_ENABLED…" (a graceful card, no errors).
- **SWOT:** `learning-swot-report` retries transient gateway failures (`_shared/swot-db-retry.ts`) and contains session
  verification failures. The UAT 16k header-buffer fix from round 11 still applies.
- The merge commit adds `metabase: "BI Dashboard"` to `src/test/adminTabsAccessDenied.test.tsx` TAB_LABELS (the test failed upstream).

**Verification:** admin login 5/5, journeytabs 6/6 + metabase tab ✓, assesslist ✓, swotadmin ✓ (93 learners).
Snapshot `~/banking-sb/snapshots/20261024T094102Z`.

## 2026-10-24 — UAT: Metabase BI Dashboard live for admin, trainer and student (config only, no code change)

**Symptom:** every journey's BI Dashboard showed "Metabase is ready to connect — Configure VITE_METABASE_ENABLED…".
The repo ships the views, the `metabase-embed-token` function and `docs/METABASE_DASHBOARDS.md`; the Metabase server,
its dashboards and the secrets are external configuration that UAT never had.

**What runs now (UAT box):**
- **Container `banking-sb-metabase`.** It is a new service in `~/banking-sb/docker-compose.yml` (backup `.bak-20261024T-metabase`).
  Image `metabase/metabase@sha256:7804ce4e…` (v0.64.3.4), `127.0.0.1:8210`, `mem_limit 2g`, `-Xmx1g`, `restart: unless-stopped`.
  Start/recreate it with `cd ~/banking-sb && set -a && . ./.env && . ./metabase.env && set +a && docker compose up -d metabase`.
- **App DB:** database `metabase_app`, owner role `metabase_app`, on `banking-sb-db`.
- **Reporting connection:** role `metabase_readonly`. It has `default_transaction_read_only=on` and `statement_timeout=60s`, with SELECT
  on the 15 `public.metabase%` views only (no tables). `~/banking-sb/sql/03_grants.sql` now re-grants SELECT on every
  `metabase%` view to it on each deploy, so recreated views keep working. Anon/authenticated stay revoked.
- **Public path:** host nginx `location /metabase/ → 127.0.0.1:8210/` in `/etc/nginx/sites-available/banking-react.conf`
  (backup `.bak-20261024T-metabase`); `MB_SITE_URL=https://banking.uat.pluginlive.com/metabase/`. Embeds are same-origin.
- **Secrets:** `~/banking-sb/metabase.env` (chmod 600) holds the app DB password, read-only password, Metabase admin
  (`metabase-admin@bankready.app`) password and the embedding secret. `functions-secrets.env` now has `METABASE_URL`,
  `METABASE_JWT_SECRET`, `METABASE_{STUDENT,TRAINER,ADMIN}_DASHBOARD_ID=2/3/4`. Changing `functions-secrets.env` needs
  `docker compose up -d functions` (env_file is read at create, not restart). `~/bankingjobreadiness/.env` has
  `VITE_METABASE_ENABLED=true`, baked into the bundle by `deploy.sh`.
- **Dashboards** (collection "BI Dashboards", native SQL cards, created by `~/banking-sb/metabase-setup.py`, idempotent by name):
  - Student #2 — assigned/completed modules, average progress, study hours, module progress, weekly effort,
    assessment results, competency readiness. Locked `student_id`.
  - Trainer #3 — assigned/active learners, completion rate, graded average, learner progress,
    weekly active learners, needs-attention list, readiness gaps. Locked `trainer_id`.
  - Admin #4 — overview KPIs, outcomes by institute, weekly active learners, assessments and proctoring,
    curriculum coverage, AI operations daily/by feature, YouTube quota.
  - Every Student/Trainer card uses `WHERE <id> = CAST({{param}} AS uuid)` outside optional brackets, so a token
    without the signed ID errors ("You must specify a value for :student_id in the JWT"). It never returns all rows.
    A URL attempt to override a locked value is rejected.
  - Both IDs are auth user ids. The embed function signs `user.id`, matching `metabase_student_dashboard.student_id`
    (3863/3863 rows) and `metabase_trainer_dashboard.trainer_id` (`trainers.user_id`).

**Verification:** `node ~/banking-checks/metabase.cjs` (admin via sidebar "BI Dashboard" → `/admin?tab=metabase`; candidate
`?tab=metabase`; trainer sidebar). The iframe renders cards for all 3 roles with no API ≥400 or page errors. Admin shows 122 users /
116 candidates / 20 trainers / 105 published modules. A direct signed-token test for a 190-module student returned exactly 190 rows.
admin5 5/5, journeytabs 6/6. Metabase uses ~1.25 GiB.

**For PROD:** run Metabase (or a managed instance) with its own app DB, create `metabase_readonly` with the same view-only
grants, build the dashboards with `metabase-setup.py` (adjust host/URL), then set the 5 secrets and `VITE_METABASE_ENABLED=true`.
Since 2026-11-06 the UAT Metabase login and admin screens are not reachable from the internet (see the 2026-11-06 section); only the admin account exists.

## 2026-10-26 — UAT: BI Dashboard period / comparison / Combined-Domain-Tech filters enabled (config only)

**Symptom:** after rounds 13–14 (`e8330a6b`), every BI Dashboard showed "Some dashboard filters need Metabase setup".
The embed function only offers the period, comparison and track controls when `METABASE_DATE_FILTER_ENABLED`,
`METABASE_COMPARISON_FILTER_ENABLED` and `METABASE_TRACK_FILTER_ENABLED` are `true`. Per `docs/METABASE_DASHBOARDS.md`,
those may only be set once the `date_range`, `comparison_date_range` and `journey_track` dashboard parameters exist.

**Fix:** `~/banking-sb/metabase-filters.py` (idempotent; rewrites card SQL by name). It adds the 3 parameters as **locked**
embedding params to dashboards 2/3/4 and wires each compatible card through a text variable in an optional clause.
A JWT value of `[]` (All time / Combined) means no filter.
- `date_range` (`YYYY-MM-DD~YYYY-MM-DD`): events → `occurred_at`, assessments → `completed_at`, SWOT → `snapshot_at`,
  AI ops → `report_date`, YouTube quota → `quota_date`.
- `journey_track` (`domain`/`tech`): every card on `metabase_student_dashboard`, `metabase_trainer_dashboard`,
  learning-event views and `metabase_module_catalog`.
- New card "This period vs comparison period" on each dashboard. It shows the selected-period row, plus a
  comparison row when `comparison_date_range` is set.
- Not filtered: cohort KPIs are track-only (no date: they count assigned modules/learners). Admin overview KPIs
  (`metabase_admin_overview`) stay platform totals.
- Flags set in `~/banking-sb/functions-secrets.env` (backup `.bak-20261026T-mbfilters`), applied with
  `docker compose up -d functions`.

**Verified:** signed-token tests for all 3 dashboards (all-time/combined, 30 days + tech + comparison, domain); every card
returns data. Student 95 modules = tech 27 + domain 68; curriculum 107 = 28 + 79; the comparison card has 2 rows only when
comparison is on. `node ~/banking-checks/metabase.cjs` (now also asserts no setup warning and the period/compare controls):
admin, candidate and trainer ✓.

**2026-10-26 — Metabase setup now in the repo:** Banking `main` `71a40a63` adds `deploy/metabase/`. It has the compose
service, nginx location, `readonly_role.sql`, `metabase.env.example`, `metabase_setup.py` and `metabase_filters.py`
(env-configurable via `METABASE_API`, `METABASE_ENV_FILE`, `MB_REPORT_DB_*`), plus a README with the PROD steps.
The `~/banking-sb/metabase-*.py` copies on UAT are superseded. No app code changed; the next `deploy.sh` fast-forwards
the UAT checkout to include it.

## 2026-10-26 — UAT `efc7756d`: BI goal/readiness views + learner-owned learning paths (ffmpeg round 15)

Merged branch `3d97c789` (5 commits) into `main 71a40a63`; clean. Build OK; vitest 1901/1905 (the 4 known upstream failures).
6 migrations; DB-Scripts `716d6b5…b1ac726` (PROD pending).
- **Fixup `20261026120000_metabase_student_goal_progress_display`:** upstream's `metabase_student_competency_readiness_display`
  selects `target_role/target_score/target_date` from `metabase_student_competency_readiness`, which (20261025130000) has no
  goal columns → 42703 on any database. UAT joins the `swot_student_goals` row active at each `evidence_as_of` (the view's stated
  intent); the columns are appended, so `CREATE OR REPLACE` keeps the existing view.
- **Fixup `20261026170000_candidate_learning_path_owner_rls`:** upstream + drops `candidate_learning_paths/_modules
  "authenticated read|write"` (`USING (true)`, from `20260710120000_pil_feature_merge_compat`). OR'd with the new owner
  policy, they let any user read and rewrite every learner's path. **Upstream/hosted still has them.** Now: learner reads own
  (by auth uid or `students.id`), admin manages; generation stays server-side (`generate-candidate-path`).
- Rehearsed: candidate sees 0 others' paths and cannot insert; a candidate-only owner sees 1 path / 10 modules; admin delete OK;
  core RLS probes unchanged. 66 `metabase%` views: anon/auth 0, `metabase_readonly` all.
- The new goal views (`metabase_student_goal_progress[_display]`, trainer goal progress, admin readiness aggregates) are
  not yet on the UAT dashboards (`deploy/metabase/metabase_filters.py` / `metabase_setup.py` own the card list).

**Verification:** admin5 5/5, journeytabs ✓, assesslist ✓, swotadmin ✓, metabase.cjs admin/candidate/trainer ✓. The check now waits
for the iframe swap: the page re-signs the embed once filters resolve. Snapshot `20261026T085836Z`.

## 2026-10-27 — UAT `1118f2c5` on branch `uat/banking-otp-fallback` (round 16; email-OTP login held back)

`main` = `91b5da46` (merge of branch `0145f035`, 12 commits): email OTP login for students/trainers, configurable email
providers (Resend/Outlook/Google/Zoho/SMTP, encrypted credentials), password-reset email, curriculum video analysis,
scoped trainer curriculum access, onboarding identity alignment.

**Why UAT is not on `main`:** `20261026180000_email_login_otp` drops `sms_gateway_settings.temporary_otp`, the shared code
every UAT student/trainer login uses (no SMS provider on UAT). The new login then requires `request-login-otp` to send the
code through an admin-configured provider (credentials in `email_provider_credentials`, plus `EMAIL_CREDENTIALS_ENCRYPTION_KEY`).
UAT has none of these (gateway provider `generic`), so every student/trainer login would fail with "Login email delivery is
not configured".

**`uat/banking-otp-fallback` (GitHub) = `main` + one commit.** It restores the `efc7756d` login path (Login.tsx,
candidateMobileAuth, SMS settings UI, candidate-otp-login, _shared/otp-login, update-sms-gateway, send-test-otp,
bulk-create-users, trainer-bulk-import, trainer-csv-schema and their tests), removes `request-login-otp`, and drops
`20261026180000`. Everything else in round 16 is live. vitest: the 4 known upstream failures, plus 3 source-contract tests
for the held-back email-OTP code. The old flow still blocks deactivated accounts and does not reactivate profiles.

**Deploying while this lasts:** `DEPLOY_REF=origin/<uat branch> bash ~/banking-sb/deploy.sh`. `deploy.sh` now reads
`REF=${DEPLOY_REF:-origin/main}`. Each new round: merge the branch into `main` as usual, then rebuild the UAT branch as
`main` + the same restore commit (re-check the restored files against upstream edits). A plain `deploy.sh` will refuse
(`--ff-only` from the UAT branch).
**To go back to `main`:** configure an email provider in Admin (and `EMAIL_CREDENTIALS_ENCRYPTION_KEY`) and test a code.
Note that real-looking addresses get emails (72/113 students, 16/20 trainers); `@bankready.app` test accounts have no
mailbox. Then `git reset --hard origin/main` in `~/bankingjobreadiness` and run `deploy.sh`; that applies `20261026180000`.

**Migrations applied (3):** `20261026190000_trainer_curricula_table_privileges` (no-op on UAT; policies already scoped),
`20261027120000_login_otp_notification_setting`, `20261027130000_email_provider_configuration`. DB-Scripts `a129a9f…b888ce0`
(PROD pending). `03_grants.sql` tail now revokes `email_provider_credentials` and `auth_login_otp_*` from anon/authenticated
(the blanket grants had re-opened them).

**Verification:** student journey tabs (OTP 1234) ✓, trainer pages ✓, admin5 5/5, assesslist ✓, BI admin/candidate/trainer ✓,
`temporary_otp` columns intact, anon on credentials table false. Snapshot `20261027T054319Z`.

## 2026-10-27 — UAT `2258b4d4`: "Couldn't build topics from your documents" (private attachments bucket)

**Symptom:** Admin → Modules → *NISM Equity Derivative Dealer* → Generate Topics with AI → `ai-content` 422 "Uploaded
curriculum is present but has no readable extracted text or saved extraction chunks".
**Cause:** the module's PDF is a `topic_attachments` row (no `module_resources`). `extractFileText()` fetched `file_url`
anonymously. `TopicAttachments.tsx` stores `getPublicUrl()` links, but the `attachments` bucket is **private** (09-23
security remediation; older rows were converted to bare object paths), so storage answered 404 "Bucket not found",
nothing was extracted, and the function refused to use the description instead.
**Fix (`main` 2258b4d4):** `fetchAttachment()` in `ai-content` downloads objects in the `attachments` bucket (public-style
URL or bare path) with the service-role client; other URLs are fetched as before. Test `src/test/aiContentPrivateAttachments.test.ts`.
**Verified:** `USE_ATTACHMENTS=1 node ~/banking-checks/topicsgen.cjs <moduleId> "<description>" "<title>"` (Node ≥22; read-only)
→ 200, 8 topics in 113 s. Full vitest: only the 4 known upstream failures.
**Still open:** attachment *links* shown in the UI use the same public URLs, so opening an attachment in the browser
also gets "Bucket not found". Fix = signed URLs (`createSignedUrl`) in `TopicAttachments.tsx`. The NISM module's PDF is
*NISM-Series-IV Interest Rates Derivatives*, not the Equity Derivatives (Series VIII) syllabus the module describes.

## 2026-10-28 — UAT `8bd7e61c`: module quiz 500 on admin-built modules; video quiz grounded in the lesson

**Symptoms (trainer Jershini, candidate Renisha, module *Micro Finance Loan Operations*):** module/topic AI Quiz →
"Edge Function returned a non-2xx status code"; lesson-video quiz said ~10 questions but produced 4, sometimes
"No questions passed evidence validation", and took ~3.5 min. (Trainer dashboard 0 of 676 candidates was fixed
upstream in `33e74f34` — `src/lib/inChunks.ts` batches roster `.in()` lists; nginx 1.18 resets the whole HTTP/2
connection on a ~25 KB URL, so every parallel dashboard request failed.)
**Causes:** (1) `coach_quiz_sessions.module_id` and `quiz_attempts.module_id` had FKs to `modules` only; modules made
in the admin builder live in `admin_modules`, so `ai-quiz` generated questions (~70 s) and then failed the insert.
(2) YouTube answers server-side caption requests with `LOGIN_REQUIRED` (timedtext list returns empty), so
`generate-lesson-video-quiz` had only the video description (200–1,500 chars); the evidence checker rejected most
questions and the function retried 3 × ~70 s.
**Fix:** migration `20261028190000_quiz_module_fk_any_catalog` drops both FKs (access still enforced by
`user_can_access_module`). `generate-lesson-video-quiz`: when there are no captions, evidence = description + the
module's `admin_module_topics` lesson text (topic whose title matches the video, else all topics), `evidence_source =
'lesson'`; stops retrying when an attempt adds no new valid question; sets built from `lesson` are cached even below
10. UI copy "up to 10 questions"; toast explains a smaller set.
**Verified on UAT:** module quiz 200 with session (72 s); video *Microfinance Survey* 0 → 10 questions (67 s),
*Customer Sourcing* 4 → 10 (75 s); second open served from cache in 0.2 s; Jershini dashboard shows 676 candidates.
Checks: `~/banking-checks/fncall.cjs <uid> <fn> '<json>'` (call any function as a user) and
`~/banking-checks/asuser.cjs <uid> <path>` (open a page as a user — OTP login is real now, so `1234`-based checks such
as journeytabs.cjs no longer log in).
**Still open:** quiz generation latency is the model (`gemini-3.6-flash` direct, ~70 s per 10-MCQ call); real video
captions need a transcript provider that works from servers.

## LMS QA bug batch (2026-11-04, UAT `c12e132c`)

**Role scope rule.** An account can hold admin and trainer together. Anything inside the Trainer Journey must use the
trainer rule, never `has_role(admin)` or students RLS, because both open every row to an admin.
`private.trainer_manages_student(_staff, _student_user, _student_id)` is that rule (onboarded, `trainer_students`,
mapped institute); `staff_can_manage_student` is now admin OR that rule. Consumers: `learning_hours_report(_since,
_trainer_scope)`, `list_trainer_session_invitees()` (Live Sessions invite picker and the Create Assessment candidate
picker via `loadTrainerRoster`), `LiveSessionsManager trainerScope`, `AssessmentCreator trainerMode`. Admin screens keep
the admin view. The assessment list in the Trainer Journey is still global for admin+trainer accounts.

**Completion Funnel / curriculum analytics.** Eligible = distinct candidates, using `src/lib/curriculumEligibility.ts`,
which mirrors `student_has_curriculum` (published only, institute mappings counted, revoked and Trainer rows ignored).
A candidate is Completed when every assigned curriculum has a submission; Overdue if any is overdue.

**Live sessions.** The candidate "attended X of Y" counts held sessions only. Trigger
`trg_block_attendance_on_cancelled_session` refuses a new attended mark on a cancelled session for every writer; clearing
a mark still works. Open: `rsvps update` lets a candidate set `attended` on their own row for a held session.

**AI Interview Practice (`/practice/interview`).** Fullscreen is requested first, on the click: browsers refuse it after
question generation. A retake clears the question and always replaces the transcript; late results from older takes are
dropped, and an empty transcript shows Transcribe failed.

**Dropdowns.** Shared `SelectContent` has no Radix scroll arrows (they resized the list 24 px and re-focused a row) and
uses a thin scrollbar, capped to the available height.

**Coding Challenges.** `grade-coding-challenge` reads `expectedOutput`, falls back to the sample when a challenge has no
test cases, checks module access only for mapped challenges (0 of 375 are mapped), and upserts on `student_id,challenge_id`.
Language list is `_shared/jdoodleLanguages.ts`; Zig, Crystal, V and Ada have no mapping. Screens read solves by `user_id`
and `status = solved`. The leaderboard counts solves per account from `student_name` on the row, because candidates can
read only their own profile. **Blocked on UAT: `JDOODLE_CLIENT_ID/SECRET` are unset, so the grader returns 503, nothing
is recorded, and Run uses AI-simulated output.** Open: `student_solved_challenges` read policy is `USING (true)`, which
exposes `submitted_code`, and the leaderboard shows names across institutes.

**Sign-in codes (`20261104160000`, also PROD `c9b471f3`).** No cap on code requests. Limits are 30 s between codes, 5 tries
per code, 5-minute expiry, 10 wrong codes per account per hour (result `locked`, message "Too many incorrect codes").
The limits live in `issue_login_otp_challenge` and `consume_login_otp_challenge`; expiry in `request-login-otp`.
Note: the gateway sets `X-Real-IP` to the internal proxy, so per-network counters are not per visitor.

**Checks** in `~/banking-checks`: `learning_hours_trainer_scope.sh`, `trainer_session_invitees_scope.sh`,
`trainer_roster_parity.sh`, `cancelled_session_attendance.sh`, `curriculum_eligibility_parity.mts`,
`select_scroll_probe.cjs`, `retake_transcript.cjs`, `fullscreen_start.cjs`, `coding_solved_screen.cjs`,
`coding_grading_catalog.mts`, `solved_challenges_same_name.sh`, `trainer_assessment_form.cjs`, `login_otp_limits.sh`.

## 2026-11-06 — UAT `935e77e2`: blanket write rules closed, server hardening (PROD pending)

**Database.** Migration `20261106090000_close_blanket_write_policies` removes the `USING (true)` write rules that let any signed-in
user change 20 tables (signup is open, so that reached the internet): 17 `"<table> authenticated write"` policies, student direct
inserts on `payment_requests` (`submit_payment_request` RPC is the only path), module analytics writes (edge functions only), and open
inserts on colleges, locations and the question bank. New scoped rules: `is_curriculum_staff` for practice rubrics and coding challenges,
admins for colleges and locations, `can_manage_trainer_curriculum` for curriculum versions, staff or institute for the question bank.
Learners may still insert quiz bank rows with `source IN ('ai','student_quiz')`, which is what `useQuizQuestions` mirrors from the browser.
`admin_error_logs` keeps open inserts on purpose (the client logs errors before sign-in). Rollback:
`supabase/rollbacks/20261106090000_close_blanket_write_policies.down.sql` (not rehearsed).

**Behaviour changes.** An institute user can no longer save global proctoring defaults (the save returns an error). Admins reach
Metabase through a tunnel: `ssh -L 8210:127.0.0.1:8210 ubuntu@uat.pluginlive.com`, then `http://localhost:8210`.

**Server settings (not in deploy.sh, applied by hand per `infra/hardening/README.md`).** Backups in `~/hardening-backup-20261106` on UAT.
`deploy.sh` does not touch these files, so they survive deploys.
- nginx `/etc/nginx/sites-available/banking-react.conf`: `server_tokens off`, `snippets/lms-security-headers.conf` in `/`, `= /index.html`
  and `/assets/` (HSTS, nosniff, X-Frame SAMEORIGIN, Referrer-Policy, Permissions-Policy, CSP in report-only).
- `/metabase/` now allows GET on `embed/`, `api/embed/`, `api/session/properties` and `app/` only. Everything else returns 404, including
  the login page and `POST /metabase/api/session`.
- `~/banking-sb/docker-compose.yml`: `PGRST_OPENAPI_MODE: "disabled"`, so `/sb/rest/v1/` returns 404 and the API catalog is no longer public.

**Before enforcing the CSP:** rename it from report-only only after a week of real use. It currently reports `https://accounts.google.com`
on the student and admin screens; resolve that first.

**Verification (diagnostics, not a Jev run):** role matrix on the applied migration 47/47 (`~/banking-checks/rlsmatrix-*.sql`; drop the
inlined migration from the head file now it is applied). Certificate journey as admin, trainer and student passed through issue, download,
public verify, revoke and reinstate. `excelqa.cjs` 77/77. BI Dashboard drew for student and admin with no failed `/metabase/` request.
Camera and a YouTube frame worked under the live headers. The test module's QA Excel pack makes a simulation required and `excelqa.cjs`
does not complete it for the certificate, so set the pack to draft during `journey.cjs student2`/`admin2` and restore it afterwards.

**Still open:** a learner can add a bad AI question to the shared bank and delete their own proctoring logs; any trainer can edit any
coding challenge; signup is open; about 39 edge functions have no caller check; UAT and PROD share keys.

## 2026-11-06 — UAT `cbd063ff`: Excel workbook rebuilt for hands-on use, PivotTables and charts (PROD pending)

**Why.** Until today no learner had completed a workbook task: every UAT submission came from scripts that called the checker directly.
Formulas typed quickly lost their first characters, clicking a cell mid-formula saved it half done, only answer cells took input, tasks
opened on a fully locked sheet, and "Back to conversation" wiped the work.

**Lock rule (client and server).** `lockedCells` in `_shared/workbook-grader.ts`: a cell is locked when the starting workbook fills it and the
task does not list it in `editable`. Every blank cell is open for workings, up to row 1000 and column 52. `editable` now means the answer
cells, which are highlighted and counted. `applyEdits` drops edits to locked cells, so a forged request cannot change the data. Learners
may add up to 5 sheets. Filled cells inside `editable` stay editable.

**Workbook window (`WorkbookWorkspace.tsx`).** In-cell editor; click or drag to add references, across sheets; F4; AutoSum; Insert Function by
category; `₹1,50,000`, `10%`, `15/01/2026`, `(250)` read as Excel does; lower case and missing brackets fixed on Enter; plain-English
errors; warning before submitting empty answers. The unsubmitted workbook is kept in the browser's localStorage under
`wb-draft:<attempt>:<slot>`, so it does not follow the learner to another device. Nothing may appear above the grid on a cell click: it moves
cells under the mouse and reads as a drag.

**PivotTables and charts (`lib/workbook/pivot.ts`, `WorkbookInsertPanels.tsx`, `WorkbookCharts.tsx`).** A pivot is written as ordinary cells with
live `SUMIFS`-style formulas, one-way or two-way, by sum, count, average, min or max, on a new sheet or at the selected cell, and it refuses to
overwrite cells in use. Charts (column, bar, line, pie, scatter) follow the cells and travel in the submission as `payload.charts`, or on
`sheets[].charts` in a scratch workbook. Downloaded .xlsx keeps pivot formulas but not charts, because SheetJS community cannot write them.

**New checks (trainers add them in Checks JSON).**
- `{ "type": "summary", "source": "Loans!A1:D13", "rows": "Branch", "columns": "Product", "values": "Amount", "aggregate": "sum" }`: worked out from
  the source and looked for among the learner's own cells, so the pivot tool, hand-written formulas and an uploaded Excel pivot all count.
- `{ "type": "chart", "kinds": ["column", "bar"], "plots": ["Summary!B2:B5"], "title_required": true }`: `plots` is read from the answer workbook and
  compared with the figures the chart plots, wherever they sit.
AI-drafted packs do not generate these two checks yet.

**Engine (`workbook-core.ts`).** COUNTIF, SUMIF, AVERAGEIF and the *IFS family share one Excel-style matcher: whole-cell, case-insensitive, `*`, `?`
and `~`. Fixed TRIM, SEARCH, NORMSDIST, WEEKNUM, PERCENTRANK, NUMBERVALUE, TEXTBEFORE, TEXTAFTER and exact VLOOKUP wildcards. Not supported:
dynamic arrays (FILTER, SEQUENCE, LET, spilling), TRANSPOSE, ISFORMULA.

**Library decision.** No spreadsheet library added. Handsontable is commercial, HyperFormula is GPL or paid, and FortuneSheet and Univer bring a
second calculation engine, so a learner could see one figure and be marked on another. Browser and server must stay on the same engine.

**Verification (diagnostics, not a Jev run).** `~/banking-checks`: `xlcheck`, `xlmore`, `xlall` (all 14 tasks by keyboard) and `xlpivot` on the local
harness in `xl-harness/`; `xllive-text`, `xllive-robo`, `xllive-pivot`, `xllive-review` on UAT. Text and Robo routes both marked pass by the server,
16 forged locked cells ignored, trainer review shows pivots and charts read-only. Pack `[QA] Excel Pivot and Chart` stays on the test module.

**Not built:** sort and filter, cell colours and bold, pasting from outside the workbook, editing a pivot after it is created (delete and recreate).

## 2026-11-06 — PROD `c676764d`: Excel workbook rebuild, PivotTables and charts

`release/prod-v1.1` moved from `63925838` by cherry-picking `81e46f06` and `cbd063ff` (same content as UAT `cbd063ff`, no migration, 16 files).
Everything in the UAT section above now applies to `lms.pluginlive.com`. Backup: `/data/backups/prod-20261106T065825Z` on the PROD VM, with `dist.tgz`,
`functions.tgz` and the previous `.release-commit`. The video checker stays held. Check: `~/banking-checks/xllive-prod.cjs` runs as the QA admin on a draft pack, then removes it and compares row counts.

## 2026-11-06 — PROD `e4bc6071`: blanket write rules closed, server hardening

Cherry-pick of `935e77e2` onto `release/prod-v1.1`. The UAT section of the same date describes the rules and settings; all of it now applies to
`lms.pluginlive.com`. Backup: `/data/backups/prod-20261106T080306Z` on the PROD VM, with `banking_prod.dump`, the nginx site file and `docker-compose.yml`.

**PROD paths.** nginx site `/etc/nginx/sites-available/banking-prod.conf`, snippet `/etc/nginx/snippets/lms-security-headers.conf`, compose
`/opt/banking-sb/docker-compose.yml`. Nothing in the code-only deploy touches these, so they survive deploys.

**Behaviour changes on PROD.** Metabase admin is tunnel-only: `ssh -i ~/.ssh/pl_prod_banking -L 8210:127.0.0.1:8210 ubuntu@130.210.28.66`, then
`http://localhost:8210`. An institute user can no longer save global proctoring defaults. The public API catalog is off.

**Rollback.** `supabase/rollbacks/20261106090000_close_blanket_write_policies.down.sql`, rehearsed on PROD inside a rolled-back transaction: up then down
left 0 policy differences. Restore nginx and compose from the backup folder, then `sudo nginx -t`, reload, and recreate `rest` alone.

**Verification (diagnostics, not a Jev run).** Before: a made-up signed-in user could do 8 of 10 attacks, including approving payments and unlocking menus.
After: all refused, checked in a rolled-back transaction. All 979 public policies are identical to UAT. `~/banking-checks/xlprod-sec.cjs` (QA admin): BI
Dashboard, camera, YouTube frame, admin screens. `xllive-prod.cjs`: workbook 11/11, row counts restored. Not tested on PROD with a real learner, trainer or
institute account: those roles were tested on UAT only.

**Still open on PROD:** a learner can add a bad AI question to the shared bank and delete their own proctoring logs; any trainer can edit any coding challenge;
signup is open; about 39 edge functions have no caller check; UAT and PROD share keys; CSP is report-only and reports `accounts.google.com`.

## 2026-11-06 — Module assignment for candidates with no login: UAT `00bb4280`, PROD `86d2c76a`

**Two routes, stored differently.** Trainers assign through Curriculum Setup → Module Groups → Assign to candidates, which writes
`module_group_assignments` by `students.id` and never lost anyone. Module Builder (`TrainerModuleCatalog`) writes `user_module_access`, which needs a login id.
Admins reach it at Admin Journey → Module Builder. The trainer sidebar has no entry for it: `case "module-builder"` in `TrainerJourney.tsx` is unreachable.

**Fix.** Module Builder used to drop candidates with no login and record nothing. They now go into `pending_module_access` (student_id, module_id, granted_by),
and trigger `trg_release_pending_module_access` on `students` turns those rows into normal `user_module_access` grants when `user_id` goes from null to a value,
by any route. Screens that read access are unchanged. RLS: `private.staff_can_manage_student`, and `granted_by` must be the caller. Assignments dropped before this
fix were never stored, so they must be assigned again. Rollback: `supabase/rollbacks/20261106140000_pending_module_access.down.sql`, rehearsed.

**A mapped candidate sees nothing until they sign in.** Most roster rows have no login. First sign-in by mobile code links the row in `candidate-otp-login`. Password login
for `<mobile>@bankready.app` does not link it; auto-linking on mobile is unsafe while signup is open. Three PROD rows are in that state.

**Verification (diagnostics, not a Jev run).** `~/banking-checks/assigncheck.cjs` on UAT, 17/17: trainer Module Groups assign for one candidate with a login and one
without, admin Module Builder assign, then each candidate's real Modules page. Sessions used signed tokens, and first sign-in was applied with the same update
`candidate-otp-login` makes, not a real code. PROD: migration rehearsed in a rolled-back transaction; `xlprod-assign.cjs` opened the dialog as QA admin without saving.
Modules sit under collapsed categories, so check `All (n)` and open them before calling one missing.

## 2026-11-06 — Excel workbook brought up to Excel 2024: UAT `efa7f157`, PROD `ceb0b088`

**Engine (`_shared/workbook-core.ts`, `workbook-functions.ts`; browser and marker share it).** Dynamic arrays spill into neighbouring cells, with `#SPILL!` and `A1#`. Ranges under
operators compute cell by cell (`expandArrays`), so `SUM(IF(...))` and two-condition `INDEX/MATCH` work; a range in a single-value slot such as `SUMIFS(C:C,A:A,D2#)` gives one
result per cell. `LET` and the `LAMBDA` family are resolved in the formula text and need ranges or literal sizes as input. New or corrected: bonds (`PRICE`, `YIELD`, `DURATION`, coupon
functions), database functions, `TRUNC`, `SUBSTITUTE`, `CHIDIST`, `TINV`, `T.TEST`, `F.TEST`, `VDB`, `AMOR*`. T-bill functions follow Microsoft's examples. `TABLE(result, input, value, …)` is the
What-If Data Table and recalculates the model per cell. Not supported: `ODD*` bonds.

**Workbook window.** Ribbon (`WorkbookRibbon.tsx`) with Home, Insert, Formulas, Data, View. Logic lives in `lib/workbook/sheetTools.ts`. Sort refuses to move pre-filled data; Filter only hides
rows; Replace skips locked cells. Formats, conditional rules and validations travel in `payload.look`, defined names in `payload.names`; neither changes a marked value except names, which
formulas read. Nothing may appear above the grid on a cell click, because it moves cells under the mouse and reads as a drag.

**Marking.** New check `{ "type": "validation", "cells": "Sheet1!B2:B10", "kinds": ["list"] }`, joining `summary` and `chart`. A cell filled by a spill counts as calculated for `formula_required`.

**Persona.** `caseFiguresLine` gives the persona the numbers in the pack's starting workbooks, never the answer workbook, and tells it to quote only those. Packs with no workbook are unaffected.

**Files.** `.xlsx` download writes `_xlfn.` prefixes, `ANCHORARRAY` and the dynamic-array flag; upload strips them and ignores stored spill values. Data Tables download as values, charts are not written.

**Content fix.** Year-End Adjustments at Sahyadri Traders on UAT: answer `Workings!B9` changed in version `eeb25414` from `=Inputs!$B$11 - Workings!$B$7` (-10,000) to
`=Inputs!$B$11 - Inputs!$B$11 * Inputs!$B$13` (+90,000), applied directly to a frozen version with the user's approval. The pack is not on PROD.

**Verification (diagnostics, not a Jev run).** `~/banking-checks/xl-oracle` compares 513 formulas and 47 array formulas with LibreOffice 26.8: 481 and 46 match, others explained. Real Microsoft Excel was not available.
`xlfeatures` 49/49, `xlall` 14 tasks, on the local harness. Live on UAT: `xllive-sahyadri` (text at 760px and Robo Play, server pass), `xllive-pivot` 15/15 including a task the server marks for spill, name, Data Table and
validation, `xllive-review`. Pack `[QA] Excel Pivot and Chart` now holds both test tasks.

**Not built:** merged cells, insert or delete rows and columns, borders, comments, Scenario Manager, Solver, structured table references, formulas across several sheets, macros, Power Query, slicers, sparklines, pasting from outside.

**PROD release `ceb0b088` (`release/prod-v1.1`).** Cherry-picks of `bfb8d5d6` (update notice), `16a6c804`, `efa7f157`; no migrations. Deployed by `prod_deploy40.sh` with a backup in `/data/backups/prod-20261106T134947Z` (database, `dist`, functions).
Held back from PROD: the video checker (`384d4eff`, `7994d662`, `02abb762`). `2ea1b875` (edge runtime restarts during long AI calls) has been on PROD since 2026-11-04 as `8f1e58ba`. The Sahyadri pack is not on PROD.
Checked on PROD: `xllive-prod` 15/15 as the QA admin on a draft pack, now including spill, defined name, Data Table and validation marked by the server. All 6 published PROD workbook tasks grade their answer key as pass and a blank workbook as fail on the new engine.

## 2026-11-07 — Workbook fit, resubmission, Robo waits for Excel, marker-led scoring: UAT `fa45cb08`, PROD `7cf49e4f`

**Resubmission.** Workbook slots ignore `revisions_allowed` and take up to `WORKBOOK_SUBMISSION_CEILING` (50) submissions while the attempt is open; the latest counts. The Revisions field is hidden for workbook slots in Studio. Other task kinds keep `revisions_allowed`. Trust moves by the difference from the slot's previous result (`taskTrustChange`), so repeating a result changes nothing.

**Clock and outcome.** Each task set adds its `time_limit_s` to the run (`state.task_time_s`, read through `runSecondsLeft`). The persona cannot reach an outcome while a set task has no result (`hasTaskOutstanding`). `submit_task` uses `assertWorkOpen`, so work can be handed in after the outcome but not after the clock; turns and hints still use `assertOpen`.

**Robo Play.** Opening a workbook task stops the mic once the reply finishes (`holdForWork`). On submit the page sends "I have submitted the workbook. Please review it." (`reviewWork`), so that line appears in the transcript as the candidate's. Back to conversation resumes listening. The persona prompt says it cannot see the sheet, only the latest TASK_RESULT, and must ask for a resubmit.

**Layout.** The live page drops `max-w-4xl` while a workbook is open and has a Hide conversation toggle. The grid has at least 16 columns and stretches to fill. The action row is sticky and carries the unsent-changes notice. On the module page a collapsed AI Coach gives its 320px column back on work steps. Finish warns when work is unsubmitted, on both routes.

**Scoring.** The judge sets `from_task` on rubric rows about the hands-on work; `applyTaskMarks` replaces those rows with the marker's score, without needing a quote. A task set and never handed in scores 0 (`validator_status: not_submitted`) in the task row and those rubric rows. A slot never set still adds no row. Rubric `type: "hard"` means a hard rule, not machine marked. Scores already stored are not recalculated.

**Known gap.** A judged rubric row with no verified quote stays null and `weightedTotal` returns null, so the debrief shows "No verified score". On 2026-11-07 that was 17 of 27 submitted PROD attempts. No simulation review screen was found. Decision pending.

**Verification (diagnostics, not a Jev run).** On deployed UAT: `~/banking-checks/robo-rules.cjs` 19/19 (`LIVE=1`), `robo-e2e.cjs` PART=robo 20/23 (2 are the known gap, 1 is persona wording: it asked for a resubmit but opened with "I've checked the workbook again"), robo2 3/3, text 3/3. Real microphone not tested.

**PROD release `7cf49e4f` (`release/prod-v1.1`).** Cherry-pick of `fa45cb08`; no migrations. Deployed by `prod_deploy41.sh` with a backup in `/data/backups/prod-20261107T105945Z`. Still held back from PROD: the video checker (`384d4eff`, `7994d662`, `02abb762`).
Checked on PROD: `xllive-prod` 21/21 as the QA admin on a draft pack, adding resubmits at `revisions_allowed` 0, trust unchanged on a repeated pass, Hide conversation, the persona asking for a resubmit, and a finished run scoring the latest submission. `from_task` depends on the judge labelling a row: in that run the Apex-based row "Financial Calculation & Ratio Accuracy" stayed null, so marker-led rows are proven on the Sahyadri pack only, which is not on PROD.

## 2026-11-07 — Uncovered rubric points and microphone recovery: UAT `069e82b6`, PROD `c8b23e50`

**Scoring.** A judged rubric row with no verified quote now scores 0 with `review_reason` "You did not cover this point in the conversation.", when the candidate said anything at all. A run with no candidate lines stays unscored and its total stays null. This replaces the known gap above: before it, 20 of 30 submitted PROD attempts had no total. Attempts already stored are not recalculated. The persona can still reach an outcome before every point is raised, and those points then score 0.

**Judge.** `judgeSystemPrompt` lists each task's instructions and asks whether a figure, ratio, classification or calculation they produce demonstrates a criterion in whole or part; those rows take the marker's score through `applyTaskMarks`. `~/banking-checks/pack-labels.cjs` scans every published workbook pack on UAT with a one-line conversation. Borderline rows such as Operating Cash Flow vary between runs, and Debt Consolidation Math stayed 0.

**Microphone.** Chrome in English and Hindi uses its own recogniser. Edge and everything else use the server path through `listenViaServer`. Every real Edge listen on record heard no words, most at `peak_rms` exactly 0 on a live, unmuted track, with the relay healthy; the cause on those machines is not established. A listen at exact zero for 2.5 s now stops, `findLiveMic` reopens the mic, tries capture without processing, then each input device, and keeps the first that carries sound. If none does, the message names the device and `listenAuto` uses the browser recogniser for the rest of the conversation. `listen_diag` gains `mic_label`, `mic_processed`, `mic_recovered` and `mic_probe`; read these first for any "can't hear" report. Recovery may leave the mic without echo cancellation.

**Verification (diagnostics, not a Jev run).** Deployed UAT: `mic-e2e.cjs` 8/8 (Chromium with an Edge user agent, speech file as the mic, zero stream simulated by patching getUserMedia; the speech clip needs a noise floor added), `robo-rules.cjs` 22/22. PROD: `xllive-prod` 21/21. Real Edge on Windows and the browser-recogniser fallback are not tested.

## 2026-11-08 — Persona told the real task status: UAT `330f294e`, PROD `d2a6dcf1`

UAT attempt `a4177042`: speech recognition heard "submit it" as "submitted", and the persona thanked the candidate for figures from a workbook that had never been set. At stages before a slot opens, `tasksLine` said "this simulation has no hands-on task". It now names any task that opens later and the stage it opens at. `taskStatusLine(spec, events)` adds each task's status from the event ledger to the persona prompt every turn: not set yet, set and not handed in, or handed in with the latest result. Only that line counts as handed in; ids are for `open_slot` and are never spoken.

Verification (diagnostics, not a Jev run): `~/banking-checks/claim-check.cjs` replays the case on the Sahyadri pack. Before: 1 of 6 replies claimed a submission. Deployed UAT: 0 of 12. `robo-rules.cjs` 22/22 on UAT, `xllive-prod` 21/21 on PROD. Backup `/data/backups/prod-20261108T150706Z`. Not fixed: Chrome's built-in recogniser can drop the start of a sentence.

## 2026-11-08 — Outcome waits inside the final stage; Chrome keeps listening: UAT `44c020cd`, PROD `e7ff4cbd`

**Outcome.** `applyTurn` resolves agree or decline only on a turn whose starting stage is already the final stage. Before, the turn that entered the final stage resolved at once, so the persona's concerns were never asked and "Addressing Objections" scored 0. Low trust (15 or less) still exits at once. This guarantees one exchange in the final stage, not a good answer: in one UAT run the persona raised its objection, the learner's next line did not address it, and the row still scored 0.

**Chrome recogniser.** `listenOnce` restarts Chrome's recogniser after its silence timeout (about 8 s) until `maxWaitMs`, so the microphone stays open and "Didn't catch that" is not spoken over a candidate who starts late. Results from a restarted session are keyed `session * 1000 + index`. Tested with a simulated recogniser only (`src/test/browserSttRestart.test.ts`); a real Chrome session is not tested.

**Verification (diagnostics, not a Jev run).** UAT: `robo-e2e.cjs` PART=robo 23/23 (including the persona asking for a resubmit), `robo-rules.cjs` 22/22. PROD: `xllive-prod` 21/21. Backup `/data/backups/prod-20261108T154131Z`.

## 2026-11-09 — Generated packs keep their Excel task and pass approval: UAT and GitHub `main` `3f0fab5c`, PROD `0aaf2f2e`

**Excel task dropped.** `workbook-author.ts` rejected a whole trainer-specified task because one internal result key was 33 characters (limit 31), and the pack kept a legacy `spreadsheet` task whose fixed solver sheet ignored its ten inputs (PROD draft `763f3763`). Keys may now be 64 characters and formulas 600. A rejected workbook task gets one corrected model attempt with the reason (`action: retry_workbook_tasks`). A compiled workbook task replaces `spreadsheet` tasks, and `taskWorkspacesOf` skips a spreadsheet plan naming figures its solver sheet has no row for (`sheetPlanMismatch`).

**Approval error "Fact N must cite an exact quote" / "Source changed since this draft was generated".** 487 topic ids exist in both `admin_module_topics` and `topics` (485 with different text, PROD and UAT). The generator labelled every copy `admin_topic:`, so verification re-read the admin copy and failed quotes taken from the other one; on UAT, generation from such a topic failed outright with 422. Each source row now carries the table it came from (`admin_topic:` or `topic:`).

**Deployed to UAT from a bundle** (`DEPLOY_REF`), then the same commit was pushed to `main`, so UAT and `main` match again. PROD release `0aaf2f2e` via `prod_deploy45.sh`, backup `/data/backups/prod-20261109T081813Z`. On PROD, `xllive-prod` passed 21/21 and `~/banking-checks/prod-gen-check.cjs` generated one workbook task (10 inputs, 10 results) from the trainer notes of draft `763f3763`; the QA draft was deleted. That check needs the pack's real topic title, or the context checker rejects it.

**Verification on UAT (diagnostics, not a Jev run).** `~/banking-checks/gen-repro.cjs`: three shared topics, each generated and approved (one cited the `topics` copy); the PROD trainer notes twice, each giving one workbook task with all ten inputs and results, opened by a learner, answer key pass, blank fail, approved. `robo-rules.cjs` 22/22. Existing PROD drafts are not repaired: regenerate them, or use "Generate Excel workbook task".

## 2026-11-09 — Curriculum build checked against the uploaded material: UAT and GitHub `main` `8cd5701e`, PROD `1be41a69`

**Symptom.** Trainer Curriculum Builder: "Generated curriculum failed context checker: Selected module context is too sparse to verify generated output" for a curriculum titled "Finance" with no description, after a 3.5 minute AI build of a readable 12,150-character .docx.

**Cause.** `build-curriculum-from-content` built the checker's context from the title and taxonomy metadata only. The description and goal went to the prompt but not to the check, the uploaded material was never consulted, and `validateGeneratedText` needs two words longer than four letters. So a one-word title always failed, and only after the AI call.

**Fix.** `curriculumCheckContext` (`_shared/ai-context.ts`) checks a build against title, description, goal and taxonomy when those are enough, and against the uploaded text when they are not. A build that cannot be checked at all stops before the AI call and asks for a more descriptive title or a description. `validateGeneratedText` is unchanged for its other callers (ai-content, ai-quiz, ai-video-suggest, sim-generate-pack). A PDF- or video-only curriculum with a one-word title still has no text to check against, so it now gets that message at once.

**Deployed to UAT from a bundle** (`DEPLOY_REF=refs/heads/uat-test-8cd5701e`), then the same commit was pushed to `main`, so UAT and `main` match again. PROD release `1be41a69` (cherry-pick of `8cd5701e`) via `prod_deploy46.sh`, backup `/data/backups/prod-20261109T104812Z`; 21/21 PROD live checks pass. Existing PROD curricula that showed the error (e.g. "new cuur") need Build pressed again.

**Verification (diagnostics, not a Jev run).** `~/banking-checks/curr-check.cjs` copies a curriculum as a QA draft, builds it and deletes the copy. A copy of "Finance" (one-word title, no description, the same .docx) built in 216 s with 1 subject and 8 topics; the trainer's original was not touched. `src/test/curriculumCheckContext.test.ts` covers the one-word title, unrelated output still rejected, description and goal counted, and the stop before the AI call.

## 2026-11-09 — Robo never listens on "Stereo Mix": UAT branch and `main` `cdaf47c0`, PROD `7f6fc4b9` (tag `v1.1.2`)

**Symptom.** PROD Robo Play on Edge (Windows): "We can't hear any sound from your microphone" on every turn.
**Cause.** The browser's `listen_diag` showed `mic_label` = `Default - Stereo Mix (Realtek(R) Audio)`, outcome `silence`,
`mic_recovered=false`, empty `mic_probe`. Stereo Mix is a Windows loopback input (it records what the speakers play), and it
was the laptop's default input. It delivers dither just above zero, and the dead-mic recovery only ran on a peak of exactly
`0`, so the app never looked for another microphone.
**Fix (`src/lib/voice/serverStt.ts`).** Loopback inputs (`stereo mix`, `what u hear`, `wave out mix`, `loopback`,
`cable output`, `voicemeeter out`) are never used: a loopback default is swapped for a real microphone when the stream is
opened, and the probe skips them (`mic_probe` shows `…=loop`). Dead microphone = peak below `0.0001` for 2.5 s (was
`=== 0`). If only loopback inputs exist the learner is told *Your computer is listening to "Stereo Mix…", which records
the speakers, not your voice…*. `MAX_MIC_PROBES` 6 → 8.
**Learner workaround** (any version): Windows Sound settings → Input → choose the real microphone (or disable Stereo Mix), reload.
**Deploy.** `cdaf47c0` pushed to `UAT` and `main`, UAT deployed with `deploy.sh` (default `origin/UAT`), snapshot
`20261109T114729Z`. PROD: cherry-pick `7f6fc4b9` on `release/prod-v1.1`, `prod_deploy47.sh`, backup
`/data/backups/prod-20261109T115550Z`, tagged `v1.1.2` (and the previous deploy `1be41a69` tagged `v1.1.1`). `Development`
(`214662d0`) does not have this commit yet — merge `UAT` into it.
**Verification (diagnostics, not a Jev run).** Unit tests: 3 new in `roboLatencyStreaming.test.ts` fail on the old code,
pass now. Live UAT: `~/banking-checks/mic-stereo.cjs` (Chromium with Edge UA; default input patched to a Stereo Mix-labelled
dither stream) 7/7 — Stereo Mix skipped, learner heard on the real mic, healthy mic triggers no recovery. PROD `xllive-prod.cjs`
21/21. Not yet seen on a real Edge laptop with Stereo Mix.

## 2026-11-09 — Generator asks again when the AI leaves out the Excel task: DEV `498b43b0`, UAT and `main` `125fa9ae`, PROD `61d23d01` (tag `v1.1.3`)

**Symptom.** UAT Trainer Studio, "Home Down Payment Goal Planning" (pack `f73cae57`, 12:11Z): toast *"No Excel task was
added: the AI found nothing to calculate in this scenario"*, draft saved with no task, although the notes asked for an Excel
workbook and gave a target, lumpsum, SIP, tenor and returns. Earlier generations of the same notes did get a workbook task.
**Cause.** `sim-generate-pack` asked the model a second time only when it returned a workbook task that the server rejected.
When the model returned no `workbook_tasks` at all, nothing asked again.
**Fix.** The second request also runs when no task came back and the trainer asked for Excel (`/excel|workbook|spreadsheet/i`
on the notes — the same test as the Studio toast — or a "Generate Excel workbook" section request). It shows the model the
brief and verified facts and asks for exactly one task from those figures. One extra AI call at most.
**Deploy.** Fix alone: `125fa9ae` fast-forwarded onto `UAT` (`git fetch origin && deploy.sh`, snapshot `20261109T131250Z`);
cherry-picked onto `Development` as `498b43b0` and deployed on DEV (snapshot `20261109T131140Z`). `main` fast-forwarded to `125fa9ae`. PROD: cherry-pick `61d23d01` on `release/prod-v1.1`, `prod_deploy48.sh`, backup `/data/backups/prod-20261109T133930Z`, tag `v1.1.3`; PROD generation from the notes of `752b1559` (Goal-Based Planning: Home Down Payment) got a workbook task (10 inputs, 10 results), draft deleted; `xllive-prod.cjs` 21/21 (one earlier run 20/21: persona reply wording, passed on rerun). `sim-voice` "stream controller cannot close or enqueue" errors in PROD logs line up with each `xllive-prod.cjs` run (test client closing the stream), not with this release.
**Verification (diagnostics, not a Jev run).** Generator contract tests pass. UAT `gen-repro.cjs` with that pack's own
notes, 2 runs: both drafts got a workbook task (22 inputs, 12 workings), the answer key is marked pass and a blank sheet
fail; drafts deleted. Both runs may have got the task first time, so these runs don't prove the retry path fired.
**For the existing draft:** Tasks tab → *Generate Excel workbook* (or generate again).

## 2026-11-10 — My Certificates says when no module has a certificate: DEV `dc157550`, UAT and `main` `dd2b69ab`, PROD `98ad9668` (tag `v1.1.4`)

**Before.** A learner with no certificate saw "Complete a module to earn your first certificate" on My Certificates, even when
none of their modules had a certificate enabled (finishing a module could never earn one).
**Now (`src/components/certificate/MyCertificates.tsx`).** With nothing earned, the page asks `module-certificate`
`action: "dashboard"`: certificate modules in progress are listed with their percent ("Complete these modules to earn their
certificates"); otherwise an info box says **"Module not enabled with Certificate" — "Request the Admin / Trainer to enable the
Certificate for the Module."** Earned certificates show as before. Frontend only; module pages still hide the certificate card
on modules without one.
**Deploy.** Cherry-picked alone onto `Development` (`dc157550`, DEV `deploy.sh`, snapshot `20261110T113407Z`); fast-forwarded
`UAT` and `main` to `dd2b69ab` (UAT snapshot via `deploy.sh`); PROD cherry-pick `98ad9668` on `release/prod-v1.1`,
`prod_deploy49.sh`, backup `/data/backups/prod-20261110T114100Z`, tag `v1.1.4`.
**Verification (diagnostics, not a Jev run).** `src/test/myCertificatesEmpty.test.tsx` (both empty states). UAT: test learner
`b1dc35d0` opens My Certificates → the info box, no page errors (`/tmp/p2/certshot.cjs`). PROD serves the new chunk;
`xllive-prod.cjs` 21/21.

## 2026-11-10 — OTP sign-in for a learner whose Auth user has no email: DEV `c6b61541`, UAT and `main` `cce235ae`, PROD `180822ba` (tag `v1.1.5`)

**Symptom.** PROD: an active learner entered a correct email code and got "Login failed — Invalid or expired sign-in code".
**Cause.** The learner's linked Auth user (`e2cb672e`, migrated 2026-08-09) has **no email**; their student row, active profile
and roles point at it. `candidate-otp-login` issues the session by `generateLink({ type: "magiclink", email })` and fell back to
`<mobile>@bankready.app`, which belongs to a **second** Auth user (`f0ba99ee`, 2026-09-29) whose profile is inactive. The code
verified (`auth_login_otp_challenges.consumed_at` set), the browser was signed in as the other user and signed straight out
(GoTrue logout in the same second), and the retries met an already-consumed code → "Invalid or expired". Every earlier sign-in of
this learner had silently been the duplicate; it broke when that profile became inactive. 15 PROD learner Auth users have no
email (1 with the mobile address held by another user).
**Fix.** `_shared/otp-login.ts` `freeLoginEmail()`; in `candidate-otp-login`, an Auth user without an email gets the first of
`<mobile>@bankready.app` / the address the code was sent to that no other Auth user holds (`login_auth_users_by_email`), set with
`email_confirm`, before the link. None free → "Your account's sign-in details need fixing. Please contact your administrator."
The link must resolve to the learner's own user (`generated.data.user.id === authUserId`) or no session is given.
The duplicate `f0ba99ee` was not changed. The affected learner's own user gets their `@pluginlive.com` address on next sign-in.
**Deploy.** Cherry-pick onto `Development` (`c6b61541`, DEV snapshot `20261110T173347Z`); `UAT` and `main` fast-forwarded to
`cce235ae`; PROD cherry-pick `180822ba`, `prod_deploy50.sh`, backup `/data/backups/prod-20261110T174202Z`, tag `v1.1.5`.
**Verification (diagnostics, not a Jev run).** `~/banking-checks/emailless-login.cjs` (`ENV=uat|prod`, default DEV) builds the
same shape with throw-away users (email-less learner + inactive duplicate holding the mobile address), signs in with a known code
and checks the session user: old code on UAT 2/4 ("got duplicate B"); fixed DEV, UAT and PROD 4/4; test users and rows removed
(PROD checked: 0 left). `xllive-prod.cjs` 21/21.

## 2026-11-11 — Public sign-up closed; old derived passwords rotated: DEV `6be3530b`, UAT and `main` `2af5dcef`, PROD `21423643` (`v1.1.6`)

Security audit 2026-11-02 items 1–2, re-checked open on PROD 2026-11-11.
**1. Open sign-up.** GoTrue public sign-up with auto-confirm gave any visitor an authenticated session (and every policy and
function open to `authenticated`). The only caller was the Candidate/Trainer **Register** form (`Login.tsx`, `auth.signUp`).
Now the form calls the new edge function **`self-register`** (`verify_jwt = false`): server-side validation
(`_shared/self-register.ts parseSelfRegistration`), refuses a mobile already in `profiles` or the role table and an email
already on that role table (a second row makes email sign-in ambiguous), **5 registrations per visitor per hour**
(bucket in `auth_login_otp_rate_limits`, key = HMAC of the visitor address), creates the pending account with the service
role (Auth email `<mobile>@bankready.app`, random password, `user_metadata.source = self-register`), writes profile
(`approval_status = pending`), `students`/`trainers` row and `user_roles`, returns **no session**; a failure deletes the
half-made user. Sign-in is unchanged (OTP via `candidate-otp-login`). Then **`GOTRUE_DISABLE_SIGNUP: "true"`** in each box's
`docker-compose.yml` (not in the repo; `deploy.sh` does not touch it), `docker compose up -d auth`; backup
`docker-compose.yml.bak-<ts>-signup`. Server-side `createUser` (OTP login, imports, admin) is not affected.
**Visitor address:** the gateway's `/functions/v1/` block sets its own headers, so it adds no `X-Forwarded-For` hop and no
`X-Real-IP`; the function uses the **last** `X-Forwarded-For` hop (appended by host nginx). `X-Real-IP` and earlier hops come
from the visitor. Note: `request-login-otp` / `candidate-otp-login` still read `X-Real-IP` first, so their network limit can be
sidestepped with a forged header (open).
**2. Derived passwords.** 31 DEV / 32 UAT (31 on PROD) `@bankready.app` accounts still had `Otp_<mobile>_1234`; none admin or
`admin_password_set`. Replaced with random bcrypt passwords in one transaction (`/tmp/p2/rotate.sql`); sign-in never uses them.
**Verification (diagnostics, not a Jev run).** `~/banking-checks/signup-check.cjs` (`ENV=dev|uat|prod`): public sign-up refused,
Register path creates a pending account with student row and role, no session, same mobile refused, test account removed,
0 derived passwords — DEV and UAT 7/7. `emailless-login.cjs` (OTP sign-in) 4/4 on DEV and UAT with sign-up off.
`signup-throttle.cjs` (UAT): 7 attempts with forged `X-Forwarded-For`/`X-Real-IP` all counted against the real address.
**PROD:** pending a go — cherry-pick both commits onto `release/prod-v1.1`, then the compose flip and the rotation SQL.

## 2026-11-11 — Learner data reads scoped; every service-role function checks its caller: DEV `061195cc`, UAT and `main` `50655975`, PROD `21423643` (`v1.1.6`)

Security audit 2026-11-02 items 3–4.
**3. Reads.** Migration `20261111160000_scope_learner_data_reads` (rollback `supabase/rollbacks/…down.sql`) drops the blanket
"authenticated can read" policies on `payment_requests`, `proctoring_events/logs/summary`, `quiz_attempts`, `module_progress`,
`student_solved_challenges`, `trainer_students`, `module_group_assignments`, and adds one read rule per learner table using
`private.trainer_can_view_student_data(<student ref>)` (the learner, admins, trainers / institute users for their own learners).
`module_group_assignments`: rows with no `student_id` (institute/college/cohort scope) stay readable; rows naming a learner follow
the same rule. Leaderboards read through `leaderboard_quiz_scores()`, `leaderboard_module_progress()`, `leaderboard_coding_solves()`
(SECURITY DEFINER, authenticated only, shown columns only); `Leaderboard.tsx` and `CodingLeaderboard.tsx` call them.
`topic_attachments` stays readable (lesson files, no learner data). Metabase views are owner-run and unaffected.
Known, unchanged: the Leaderboard lists names from `profiles`, which a learner can read only for themself, so it shows just the
learner (before and after this change).
**4. Callers.** `_shared/caller.ts requireCaller(req, policy, cors)` (+ import-free `_shared/caller-roles.ts`): service-role bearer =
internal call; anon key = nobody (401); otherwise `auth.getUser` + `user_roles`. Added first thing in 25 functions —
signed_in: ai-coach, ai-personal-coach, ai-practice-descriptive/-generate-mcq/-interview, chat, rag-chat, rag-embed-document,
generate-diagnostic-quiz, generate-lesson-video-quiz, generate-practice-plan, generate-uploaded-video-mcqs, recommend-next-topics,
generate-video; staff (admin, super_admin, trainer, teacher, institute, taxonomy_editor): generate-coding-challenges,
generate-section-content, send-feedback-notification, youtube-search; admin: bulk-generate-candidate-paths, bulk-export-worker,
github-status, regenerate-all-paths, send-test-otp; internal only: daily-practice-plan-cron, generate-daily-practice-plan (nothing
schedules them; they now call generate-practice-plan with the service key, not the anon key). `generate-video`: a non-staff caller
may only create a topic's first video with the default provider (409 if one exists). Already guarded and untouched: trainer-bulk-*,
trainer-export-* (`requireTrainerOrAdmin`); public by design: candidate-otp-login, request-login-otp, request-password-reset,
certificate-verify, youtube-oauth-callback, download-assessment-report (one-time token), self-register, admin-email-login;
bootstrap/seed admin functions are inert while `BOOTSTRAP_ADMIN_TOKEN` is unset.
**Verification (diagnostics, not a Jev run).** Read matrix (learner / trainer / admin / institute, in a rolled-back transaction) 25/26
on UAT before apply and on DEV + UAT after (the 26th: coding leaderboard empty because `student_solved_challenges` has no rows on
UAT or PROD). `~/banking-checks/fn-caller-probe.cjs` (`ENV=dev|uat|prod`): 25 stranger + 11 learner probes refused on DEV and UAT;
`ALLOWED=1` learner/admin calls get past the check. UAT Leaderboard as a learner: loads, no failed API calls, no page errors.
Tests: `functionCallerChecks.test.ts`; `codingLeaderboard` and `videoLearningReuseHandler` tests updated; full suite baseline unchanged.

### PROD release `21423643` (`v1.1.6`), 2026-11-11 15:22Z — items 1–4
Cherry-picks of `25a5f0e9`, `2af5dcef`, `50655975` on `release/prod-v1.1`; `/tmp/p2/prod_deploy51.sh` (backup
`/data/backups/prod-20261111T152203Z`: DB dump, dist, functions, `docker-compose.yml`): file guard 39 files → build → 120 functions
(incl. `self-register`) → migration `20261111160000` in one transaction (0 blanket reads left, 3 leaderboard functions) → dist swap →
`GOTRUE_DISABLE_SIGNUP: "true"` + `docker compose up -d auth` → `rotate.sql` (31 rotated, 0 left).
**Checks on PROD (diagnostics, not a Jev run):** `signup-check.cjs` 7/7; `emailless-login.cjs` 4/4; `fn-caller-probe.cjs` 36/36 with a
throw-away learner made through `self-register` (`prod-throwaway.cjs`, deleted after; 0 QA rows/users left); read matrix (learner +
QA admin, rolled back) 18/19 — the 19th is the empty coding leaderboard (`student_solved_challenges` has no rows); `xllive-prod.cjs`
21/21 (one earlier run 20/21 on the AI persona's wording, passed on rerun). Rollback: restore `docker-compose.yml` from the backup and
`docker compose up -d auth`; `supabase/rollbacks/20261111160000_scope_learner_data_reads.down.sql`; dist/functions tarballs.
Still open from the audit: shared third-party keys UAT/PROD, CSP report-only, answer keys / payment secrets in the browser (not
re-checked), trainer edits any coding challenge, learner deletes own proctoring logs, `_bak_module_groups_status_20261007` without
RLS, old secret in git history, setup test data on PROD, login OTP functions trust a forgeable `X-Real-IP`.

## 2026-11-14 — Rate limits use the visitor's real address; open backup table dropped: DEV + UAT + `main` `4a1c0582`, PROD `21a0d29c` (`v1.1.7`)

**Forgeable address.** `request-login-otp` and `candidate-otp-login` keyed their per-network limits on `X-Real-IP` (then
CF-Connecting-IP / first `X-Forwarded-For` hop) and `download-assessment-report` on the first `X-Forwarded-For` hop. Host nginx
set neither, and the gateway's `/functions/v1/` block adds none, so a visitor's own values arrived untouched and a made-up value
per request opened a fresh bucket. Fix, two layers: (A) host nginx sets `proxy_set_header X-Real-IP $remote_addr;` wherever it
forwards `X-Forwarded-For` (DEV `banking-dev.conf`, UAT `banking-react.conf`; backups `*.bak-20261114T…-realip`; script
`/tmp/p2/realip.sh`); (B) all four rate-limited functions use `_shared/client-network.ts clientNetwork` = the **last**
`X-Forwarded-For` hop (the one host nginx appends), as `certificate-verify` already did. Check: UAT `download-assessment-report`
with forged `X-Real-IP` / `X-Forwarded-For` / `CF-Connecting-IP` → `report_download_attempts.ip` = the real address for all 3.
**Backup table.** `public._bak_module_groups_status_20261007` — 10 rows (id, name, status) copied before the 2026-10-07 bulk
publish of module groups (AQM Technologies, Axis Securities, Equity Derivatives Certification Examination, Industrial Engineering &
Management, Life Insurance, MBA - Finance - 1st Semester, Orientation & Wealth Sales Foundation, Syrma SGS - Tech Skills, Yes
Securities → published; Banking Testing stays draft). No RLS: anon read, authenticated write/truncate; read by nothing. Exported to
`~/banking-sb/snapshots/manual/_bak_module_groups_status_20261007-<env>.csv`, then migration `20261114100000_drop_module_groups_status_backup`
(rollback recreates it locked down). DB-Scripts: `Banking LMS Security Hardening/20261114T022731Z__drop_module_groups_status_backup.sql`.
**Regression (UAT, diagnostics):** `emailless-login.cjs` 4/4, `fn-caller-probe.cjs` 36/36, `signup-check.cjs` 7/7.
**PROD test data (read-only review 2026-11-14, nothing changed):** 168 sign-in accounts / 1,822 learner records / 28 trainers /
14 institutes. Clearly test: 13 "QA Banking … 20261015" accounts (keep **QA Banking Admin 20261015** — PROD checks use it), E2E
Journey, E2E Test User ×2, Test Candidate E2E, institutes "QA Banking E2E Institute 20261015" and "QA Banking Isolation Institute
20261015". Needs a product decision: Demo Admin/Trainer/Candidate, "sailesh -tester", "Test Candidate 0502", institutes "demo
quality" / "demo test quality" / "Pluginlive Tech", module "Banking app testing", curricula "new cuur" and "Unit Test - 115".
Prepared: `/tmp/p2/prod-deactivate-test.sql` deactivates (profiles.is_active = false) the 15 clear test accounts; dry run on PROD
matched exactly those 15 and was rolled back.

### PROD release `21a0d29c` (`v1.1.7`), 2026-11-14 02:36Z
Cherry-pick of `4a1c0582`; `/tmp/p2/prod_deploy52.sh`, backup `/data/backups/prod-20261114T023614Z` (DB dump, functions, nginx
conf, and `_bak_module_groups_status_20261007-prod.csv`). Functions only (no frontend rebuild); migration dropped the backup table;
host nginx `banking-prod.conf` now sets `X-Real-IP $remote_addr` (5 places); `/tmp/p2/prod-deactivate-test.sql` set
`profiles.is_active = false` for 15 test accounts (13 "QA Banking … 20261015" except **QA Banking Admin**, E2E Journey,
E2E Test User ×2, Test Candidate E2E) — undo: `is_active = true` for the same names. The QA institutes and the "needs a decision"
items (Demo accounts, sailesh -tester, Test Candidate 0502, demo institutes, Pluginlive Tech, Banking app testing, new cuur,
Unit Test - 115) were left as they are. DB-Scripts entry marked PROD applied.
**Checks on PROD (diagnostics, not a Jev run):** forged `X-Real-IP`/`X-Forwarded-For`/`CF-Connecting-IP` on
`download-assessment-report` → all 3 attempts recorded the real address (rows removed); `emailless-login.cjs` 4/4;
`signup-check.cjs` 7/7; `fn-caller-probe.cjs` 36/36 (throw-away learner, deleted); `xllive-prod.cjs` 21/21 (uses QA Banking Admin,
still active).

## 2026-11-14 — Institute / corporate plans per learner; every learner in an institute: DEV + UAT + `main` `a2a8fd8d`, PROD `80206bda` (`v1.1.8`)

**Rule (user, 2026-11-14):** a learner's plan runs **from their own onboarding date for the institute's plan validity, capped at the
institute's contract end**. Migration `20261114120000_institute_plan_validity_per_learner`:
- `institutes.plan_validity_value` / `plan_validity_unit` (days/months, 1–3650).
- `public.institute_member_plan(institute, onboarded_at)` (service_role only) = the one rule: plan = latest `institute_subscriptions`
  plan with an end date, else `institutes.default_plan_code`; end = onboarding + validity, `least()` with the contract end; only the
  contract end when no validity; **nothing** for `free` or when there is no end date.
- Join trigger `sync_institute_member_subscription_validity` (students / trainers / profiles, on insert or institute change): start =
  the learner row's `created_at` (profiles take the learner row's, since a profile is created at first sign-in); joining later = the
  day they join.
- **Activate / Extend** (`admin_activate_institute_subscription`) failed on every call on UAT **and PROD** with
  `column reference "institute_id" is ambiguous` (it returns an `institute_id` column) — fixed with `#variable_conflict use_column`;
  members now get their own end (onboarding + validity) capped at the contract end.
- **Apply default plan** (`admin_apply_institute_default_plan`, Admin → Student Plan Mapping → Inst / Corp default plans): current
  members get the plan for the chosen validity from today (capped at the contract end) and the validity is **remembered on the
  institute** for later joiners. Help text on that card updated.
Code: `candidate-otp-login` first sign-in uses `institute_member_plan` (no more institute plan without an end date);
`trainer-bulk-import` (bulk + single add) returns 409 when the trainer has no institute; `self-register` requires an existing, active
`institute_id` ("Select your institute or company from the list."). DB-Scripts: `Banking LMS Institute Plans/20261114T030546Z__…`.
**Checks (diagnostics, not a Jev run):** 11 scenarios in rolled-back transactions on UAT before and after apply (own date + 3 months;
cap at a 30-day contract; no validity/contract untouched; free = nothing; joining later; Apply stores validity; Apply capped;
activation now works and caps); `signup-check.cjs` 8/8 incl. registration without an institute refused; bulk add as a trainer with
no institute → 409, nothing written. Test suites: `institutePlanPerLearner.test.ts`, updated `selfRegister.test.ts`.
**PROD data (prepared, dry run only, `/tmp/p2/prod-plan-data.sql`):** 676 bulk-upload learners (trainer Jershini Yesudhas, no
institute) + that trainer → **Pluginlive Tech** (corporate); new corporates **TNS India, Unity Bank, Swadha Foundation, Akshayapatra
NGO** and learners mapped by what they typed (also QualityKiosk, AQM, Pluginlive Tech, exact institute names) = 709 mapped; profiles
follow their learner row's institute and learner rows follow the profile's plan (4 + 2 mismatches → 0); **Thiagarajar School of
Management**: plan validity 3 months, all 1,000 → advanced until 3 months from the run. 33 learners stay unmapped (16 blank, test
names, single colleges/companies not set up as institutes).

### PROD release `80206bda` (`v1.1.8`) + data clean-up, 2026-11-14 03:18Z
Cherry-pick of `a2a8fd8d`; PROD's three replaced functions were checked identical (md5 of body) to the UAT base first.
`/tmp/p2/prod_deploy53.sh`, backup `/data/backups/prod-20261114T031832Z` (DB dump, dist, functions, and `students-plan-before.csv` /
`profiles-plan-before.csv` taken just before the data step). Data (`/tmp/p2/prod-plan-data.sql`, one transaction, user decisions):
676 bulk-upload learners + trainer Jershini Yesudhas → **Pluginlive Tech** (corporate); new corporates **TNS India Foundation**
(user: TNS India = TNS India Foundation), **Unity Bank, Swadha Foundation, Akshayapatra NGO**; learners mapped by what they typed →
680 Pluginlive Tech, 10 TNS India Foundation, 7 Swadha, 6 Unity Bank, 3 Akshayapatra, 2 QualityKiosk, 1 AQM, 1 QA institute;
**Thiagarajar School of Management**: validity 3 months, all 1,000 → **advanced** until 2027-02-14; one learner row aligned to its
profile's institute (Bank of America - Gift city). Result: learners without an institute 741 → **30** (16 blank, test names, single
colleges/companies not onboarded: VIT, IIT Mumbai, Keraleeya Samajam Model College, Model College, Swami Vivekanand, Pillai HOC,
Dhalakshmi, Wipro ×2, Yes Securities, DEMO COLLEGE); profile/learner mismatches 0. **Pluginlive Tech's plan is free**, so its 676
keep their earlier **beginner until 2026-12-04** — set a plan/validity there if they need more.
**Checks on PROD (diagnostics, not a Jev run):** the 11 plan scenarios (rolled back) all ok, Activate/Extend works; `signup-check.cjs`
8/8; `emailless-login.cjs` 4/4; `xllive-prod.cjs` 21/21; `fn-caller-probe.cjs` not run (the 5-per-hour registration limit stopped
the throw-away learner; none of those functions changed in this release). DB-Scripts entry marked PROD applied.


### PROD data round 2, 2026-11-14 03:30Z — every learner in an institute / corporate
User decisions. `/tmp/p2/prod-plan-data2.sql` (one transaction, service rights for the trainer-row guard; guard: rolls back unless
0 learners are left without an institute). Snapshot `/data/backups/prod-20261114T033048Z-plans2/` (students, profiles, trainers,
institutes, institute_subscriptions CSVs).
- **Pluginlive Tech**: default plan `beginner`; contract = `institute_subscriptions` row `beginner`, active, ends **2027-01-31 23:59 IST**,
  so later joiners get Beginner to 31 Jan 2027 by the plan rule; all 701 members (and its trainer) set to that.
- 16 learners with no company + 5 test entries (Test Institute, Test University, DEMO COLLEGE OF ENGINEERING) → Pluginlive Tech.
- Onboarded (active, onboarded_at set, names as learners gave them): institutes **VIT, IIT Mumbai, Keraleeya Samajam Model College,
  Model College, Swami Vivekanand Education Society of Arts, Science and Commerce, Pillai HOC College of Arts, Science and Commerce,
  Dhalakshmi**; corporates **Wipro Technologies Ltd** (2 learners incl. "Wipro tech"), **Yes Securities** (no learner — its one
  learner was already under Bank of America - Gift city via their profile). The four corporates from round 1 moved from `draft` to
  `active`. City/address/contact are empty on these — complete them in the institute screen.
- Result: **learners without an institute 0 of 1,822**; profile/learner mismatches 0; `xllive-prod.cjs` 21/21 (one 20/21 run on
  the AI persona wording, passed on rerun).
Still to decide: 13 learners on a paid plan with **no end date** (individual overrides, mostly enterprise: demo quality 2,
demo test quality 2, QualityKiosk 2, Bank of America 2, IIT Chennai 2, IIT Mumbai 1, Rajeev Gandhi 1, Dhalakshmi 1).

### PROD data round 3, 2026-11-14 03:42Z — all plans to 31 Dec 2026, institute tidy-up
User decisions. `/tmp/p2/prod-plan-data3.sql` (one transaction, guarded; snapshot `/data/backups/prod-20261114T034206Z-plans3/`).
- **Every learner plan ends 2026-12-31 23:59 IST**: all 1,778 paid learner rows (`students`) and 101 paid learner profiles (status
  active), including the 13 that had no end date. Staff profiles (admin / trainer / institute / taxonomy editor roles, 24 paid) and
  trainer rows were **not** changed, so trainers are not signed out on 1 Jan.
- **Every institute contract ends 2026-12-31 23:59 IST**: Pluginlive Tech's contract moved from 31 Jan 2027; an active contract on
  each of the other institutes with a paid default plan (10 active in total), so later joiners are capped too (Thiagarajar's
  3-month validity now ends at 31 Dec 2026 at the latest).
- **Yes Securities** removed (no members). **Model College** merged into **Keraleeya Samajam Model College** (location Dombivli; 2
  learners). **Dhalakshmi** → **Dhanalakshmi Medical College**, location "Perambalur, Trichy" (user wrote "Preambular"). **IIT Mumbai**
  location Powai, Mumbai. Learners' college / profile institute text updated to the new names.
- `xllive-prod.cjs` 21/21 after the change.

## 2026-11-14 — Menu history, Back to the previous screen, logout always signs out: UAT and `main` `bb1e0e92`, PROD `d947a77d` (`v1.1.9`)

Frontend only (no functions, no migration). DEV/`Development` not updated (still `a2a8fd8d`).

**Browser Back follows the menus the user opened.** Rule: a menu or tab click adds a history entry, and the open menu is read from the URL.
- **Trainer** (`/journey/trainer`) and **institute** (`/journey/institute`) journeys now keep the open menu in `?tab=`. Before, they kept it in component state, so the URL never changed and Back left the journey.
- If `?tab=` names an unknown tab, a plan-locked tab, or (institute only) a tab from the other track, the page shows the dashboard. A deep link cannot open a locked menu.
- These now push history instead of replacing it:
  - **admin panel** tabs (`/admin?tab=`);
  - **admin journey** (`/journey/admin`);
  - **institute workspace** (`/journey/institute/workspace`).
- Back to the bare journey URL returns to the first menu.
- Track switches (`?track=`), automatic corrections (the taxonomy-editor redirect, an invalid-tab fallback) and login/logout redirects still replace history on purpose.

**In-app Back buttons go to the screen the user came from.** `src/hooks/useGoBack.ts`:
- If react-router's `history.state.idx > 0`, it calls `navigate(-1)`.
- Otherwise (the page was opened from a link, a new tab or a reload) it goes to a fallback route.
- Used on:
  - assessment results (fallback `/assessments`; the label is now "Back");
  - the module detail arrow (fallback `/modules?…`);
  - skill profile (fallback: the simulations tab);
  - coding history (fallback `/practice/coding`).
- Buttons labelled "Dashboard" (Resume Analyzer, Knowledge Hub) still go to `/dashboard`.

**Logout always clears the browser session.**
- The problem: supabase-js keeps the stored session when `/auth/v1/logout` answers anything other than 401/403/404 (a 500, a timeout, offline). The user saw "Signed out", yet browser Back reopened `/dashboard` or `/admin`.
- The fix: `src/lib/signOutLocally.ts`. On such an error it removes `sb-*-auth-token` from localStorage, and `/logout` and `AuthContext.signOut` hard-reload `/` so the in-memory session goes too.
- The storage key is `sb-banking-auth-token` on DEV/UAT and `sb-lms-auth-token` on PROD (taken from the first label of the host).

**Checks:** `~/banking-checks/nav-audit.cjs` (`BASE`, `ROLES`, `STEPS`; sessions from `/tmp/p2/jev/<role>.json`). It clicks sidebar menus, presses Back through the trail, then checks that the session is kept, that a reload stays on the same view, and Home, Logout, and Back after logout.
- UAT: student, trainer, admin and institute all report 0 issues.
- PROD: QA Banking Admin only, 0 issues.
- Test sessions made by `mksess` have no `session_id`, so the server logout returns 500 for them. That means they exercise the failure path.

PROD release `d947a77d` (`v1.1.9`), 2026-11-14 05:02Z, `/tmp/p2/prod_deploy54.sh`:
- Backup: `/data/backups/prod-20261114T050225Z` (dist + src).
- The guard checked 15 files; the bundle has no foreign hosts.
- Cherry-pick conflict in `AuthContext.tsx`: PROD has no `clearLmsCache` (LMS v2 is still held for PROD), so the PROD version omits it.

## 2026-11-14 — Robo 3D avatar with audio-driven lip-sync (male + female): DEV + UAT + `main` `0558db95`; PROD `ef09a5d5`

Frontend only (no functions, no migration). `Development`, `UAT` and `main` all fast-forwarded to `0558db95` (DEV also picked up `bb1e0e92`). New dependency `three@0.187.0` (`npm ci` ran on both boxes). PROD uses the production-specific branch `release/prod-v1.2`: `64486037` was the avatar cherry-pick onto the existing PROD release, and `ef09a5d5` adds the compatibility fix described below. The PROD bundle was built on the PROD VM with its PROD `.env`.

**What candidates see.** On the Robo voice screens (`SimulationVoiceBrief`, `SimulationVoiceLive`, `LmsVoiceBrief`, `LmsVoiceCall`, `AvatarPip`) the default banker face is now a lit 3D bust instead of the still photo with a stretched jaw:
- **Male:** Microsoft Rocketbox `Business_Male_05`. **Female:** `Business_Female_01`. Both are MIT-licensed; the licence is shipped in `public/avatars/robo-3d/LICENSE-rocketbox.txt`. The persona gender comes from `_shared/voice-gender.ts`, the same rule as the voice.
- **Face:** 14 Oculus visemes (`AA_VI_*` morphs), blinks, brows, a slight smile, small head drift, a nod into loud syllables, and pose cues (listen = attentive brows + tilt, think = eyes up and aside). A dark mouth cavity is added at runtime because the source heads have no mouth interior.
- **Fallback:** the 2D portrait shows while the 3D loads, and stays when WebGL is missing, the load fails, the screen is `still`, a pack has its own approved portrait, or a pack has an approved GLB (the existing `GlbAvatarStage`).
- **Switch:** `VITE_ROBO_AVATAR_3D=off` at build time, or `?avatar=2d` per page.

**How the lips are driven** (`src/lib/avatar/visemes.ts`):
- The playback meter (`src/lib/voice/mouthMeter.ts`) now uses an analyser with fftSize 1024. `shape()` returns `visemes` alongside `wide`/`round`. The engine is language- and provider-agnostic: ElevenLabs, Sarvam and Gemini audio all work, there is no phoneme timing, and it adds no latency.
- Per frame, mean analyser bytes in 10 bands feed a 6-class logistic model (closed / open / round / spread / fricative / consonant). The model was trained on 40 Azure Neural TTS clips in en/hi/ta/te/gu/mr, labelled with Azure's own viseme events.
- Lips close only on quiet frames, because a shut mouth under loud sound looks wrong.
- Smoothing: attack 20 ms, release 45 ms, frame-rate independent.

**Tooling and assets:**
- Tools in `scripts/avatar/`: `rocketbox-to-bust.mjs` (FBX → bust GLB; arms posed down, chest-up crop, 28 morphs, mouth anchor in `Head.extras`), `azure-viseme-clips.py`, `train-visemes.py`, `score-visemes.py`.
- Model parity fixture: `src/test/fixtures/viseme-frames.json`; tests in `src/test/robo3dAvatar.test.tsx`.
- Assets (`public/avatars/robo-3d/{male,female}`): GLB 0.68 / 0.77 MB, head and body JPG 1024 px, hair WebP 512 px. The lazy chunk `Avatar3DStage-*.js` is about 166 KB gzipped.
- nginx does not gzip `.glb` (served as `application/octet-stream`). Gzip would make the GLB about 4× smaller; this is an open optional infra tweak.

**Measured (before deploy):**

| Measure | Result |
|---|---|
| Open/closed agreement with Azure visemes | 88% (offline, 60 fps) |
| Mean lag | ~14 ms offline, ~5 ms in-browser |
| Vowel-shape agreement | ~50% (chance 33%) |
| p/b/m closures caught | 58–80% |
| Mouth start after `play()` | median 3 ms |
| Languages driving the mouth from audio | all 12 Indian languages, male and female |

ElevenLabs Robo clips: the mouth is closed ~37% of frames, mostly real pauses.

**Promotion and live checks (2026-11-14):**
- UAT 3D matrix: male/female × en-IN/hi-IN, 16/16 PASS; all sessions used real Robo audio, the correct gender, at least 3 viseme shapes, advancing frames and zero page errors.
- UAT conversation path: en-IN, hi-IN and ta-IN, 24/24 PASS for opening language, captions/mic meter, live server transcription, same-language reply, latency and page errors. Three temporary attempts were deleted.
- The first PROD smoke test found `ReferenceError: still is not defined`. This was a PROD-base compatibility gap: UAT already had the `still` portrait prop, but the older PROD base did not. No user session was saved; the temporary attempt was deleted.
- `ef09a5d5` adds the missing `still` compatibility to `PortraitStage` and `useAvatarFrame`. It is frontend-only and was deployed after `64486037` with backups `/data/backups/prod-20261114T075407Z` and `/data/backups/prod-20261114T080700Z`.
- Final PROD 3D matrix: 16/16 PASS (male/female × en-IN/hi-IN); all had the right gender, 4–5 audio-driven shapes, advancing frames and zero page errors. Final PROD conversation path: 24/24 PASS for en-IN, hi-IN and ta-IN; all temporary attempts were deleted. PROD is at `ef09a5d5` on `release/prod-v1.2`.

**Checks:**
- `~/banking-checks/robo3dcheck.cjs` (`ENV=dev|uat`, uid `db051318…`). It starts real attempts for a male (Vikram Sharma) and a female (Meera Iyer) persona in en-IN and hi-IN, taps Start, and reads `window.__roboAvatar3d` (needs `localStorage.roboAvatarDebug=1`). It checks the 3D stage is ready with the right gender, the visemes come from the audio, there are ≥3 distinct shapes, frames advance, and there are no page errors. Screenshots: `/tmp/robo3d_<env>_<gender>_<lang>.png`. It deletes its attempts.
- Results: DEV 16/16 PASS and UAT 16/16 PASS (ready 1.2–5.9 s on the shared box with software GL), and admin5 5/5 on UAT.
- `robosttcheck.cjs`'s mouth step looks for the 2D `mouth-opening`, so run it with `?avatar=2d` or rely on `robo3dcheck.cjs` for the face.

## 2026-11-14 — College mode phase 2: accreditation and academic depth: GitHub `c718aac5`

The Phase 2 college-mode release is in the Banking Job Readiness application repository. The integration commit includes the existing UAT 3D-avatar tree (`0558db95`) plus the Phase 1 and Phase 2 college work (`6052cdbe`, `dee14056`). GitHub `UAT` and `main` now point to `c718aac5`; environment rollout is tracked separately below.

**Institute-only capabilities.** Corporate organisations do not enter these tables or menus. Institute academic administrators can configure program outcomes, map course outcomes to program outcomes, calculate CO/PO attainment from the weighted gradebook, and export NBA/NAAC evidence reports. Faculty can create assignments with rubrics, late rules and group submissions, review submissions, request the LiteLLM-backed AI-writing signal, and manage course announcements/discussion threads. Faculty can upload lecture media for queued processing, captions and playback; the lecture player uses the processed asset when ready. The institute workspace also includes timetable slots and published academic-calendar events.

The AI-writing result is explicitly formative: it reports observable writing signals and an estimated likelihood, never a plagiarism verdict or academic-misconduct decision. A true plagiarism check still requires a separately approved paid vendor integration (Turnitin or Copyleaks).

**Schema and release inputs.** `supabase/migrations/20261114160000_college_mode_phase1.sql` and `supabase/migrations/20261114183000_college_mode_phase2.sql` are additive and idempotent. Phase 2 was applied to `banking_dev` and UAT in one transaction. The canonical DB-Scripts copy is `Banking LMS College Mode/20261114T113745Z__college_mode_phase2_accreditation_assignments_lectures_communication_calendar.sql` (`bbad999`; migration added in `f7b8207`); PROD remains pending until its environment rollout. The UAT LiteLLM policy must register `pl/college-assignment-writing` before the AI-writing action is used.

**UAT rollout.** UAT was deployed with `auto_deploy.sh banking UAT` at snapshot `20261114T114400Z`, commit `c718aac5` (Phase 1 + Phase 2 + the existing 3D-avatar tree). Both college migrations applied successfully; PostgREST exposed the new relations/functions, the `college-lectures` bucket exists, and the site returned HTTP 200 with the new bundle. The UAT LiteLLM policy now contains `pl/college-assignment-writing`, the `banking-app` virtual key is permitted to use it, and normal / forced-fallback gateway calls returned 200 (`gemini-3.8-flash` / `gpt-6-luna`).

**PROD promotion state.** The production release branch `release/prod-v1.2` is pushed at `4458f2b1`, based on the live 3D-avatar-compatible PROD commit `ef09a5d5`; the same Phase 1 and Phase 2 application tests passed (20/20 focused tests, build and web-release verification). The PROD LiteLLM policy and `banking-app-prod` key are also ready and verified with normal / forced-fallback calls (`gemini-3.8-flash` / `gpt-6-luna`). The Phase 2 PROD database migration remains **pending** under the production-migration gate; no Phase 2 tables/functions or production application bundle have been activated yet.

## 2026-11-14 — Rocketbox is the default animated Robo; portraits are the fallback: UAT `0a3befe8`, PROD `77817494`

The avatar preference was changed after the 3D Rocketbox rollout. In an animated Robo session, the Microsoft Rocketbox bust is now selected even when the voice metadata includes an approved 2D portrait. The approved portrait remains mounted as the loading/error fallback, and remains the intended rendering for still previews. An approved custom GLB still takes precedence, `VITE_ROBO_AVATAR_3D=off` disables Rocketbox at build time, and `?avatar=2d` is still available as a per-page debug switch.

**GitHub and rollout.** `UAT` and `main` were fast-forwarded to `0a3befe8`; UAT was rebuilt from that checkout with `auto_deploy.sh banking UAT`, snapshot `20261114T173234Z`, and the site returned HTTP 200. The PROD-safe hotfix branch `hotfix/prod-robo-avatar-20261114` is `77817494`, based directly on the live PROD commit `ef09a5d5`. PROD was built on the PROD VM with the PROD `.env`, served bundle `index-BAy2AZiS.js`, and backup `/data/backups/prod-20261114T173644Z-robo-avatar`. The prepared Phase 2 staging lane also contains the avatar fix at `d649f68c` on `release/prod-v1.2`, but it is **not** activated on PROD because its Phase 2 database migration remains pending.

**Verification.** UAT deployment completed its service/function sync and frontend build. The PROD build guard rejected foreign DEV/UAT hosts before the bundle swap; the new production index and JS asset returned successfully after the swap. The focused avatar tests remain in `src/test/robo3dAvatar.test.tsx` and cover Rocketbox preference, still-mode portrait behavior, and the 2D-disabled path.

## 2026-11-15 — College mode phase 3: principal, exam cell, electives, mentoring, parent alerts, stream packs, lesson plans, NAAC: UAT `ad7887b5`

College mode now covers the principal, exam-cell and student-support journeys for Arts & Science, Commerce, Engineering and MBA colleges. Everything is limited to organisations with `institutes.organization_type = 'institute'`; corporate organisations cannot create any of these rows.

**What is live on UAT.**

| Area | Behaviour | Where |
|---|---|---|
| Principal | `college_principals` (Principal / Vice Principal / Dean / Director, must be college staff). Principals read every course (`private.can_view_course` includes them). When `institutes.principal_signoff` is on, `course_results_transition` adds `sign_off` (principal only) and `publish` is refused until `results_signed_off_at` is set; `return` clears approval and sign-off. | Academics → Mentoring & parents → Principal; Faculty menu → College overview |
| Dashboards | `college_overview(institute, term, department)` per department: students, courses, attendance, short, at-risk, results pipeline, awaiting sign-off, pass %, syllabus coverage. `college_at_risk_students` (short attendance, published arrear, or scored-so-far below the pass mark) and `college_faculty_overview`. Leaders see all; a HOD only their own department. Term defaults to the latest started. | Academics → Overview; Faculty → College overview |
| Exam cell | `grade_components.exam_part` internal/external; `institutes.external_min_pct` — below it the course is an arrear even if the total passes. `private.course_results` returns regular and final results; `course_totals` (gradebook) shows the regular one, `my_courses` the final. `supplementary_results` (only for a regular arrear in a published course; draft → published, published rows frozen) replaces the external part, or the whole total when there are no external components. `course_result_sheet`, `student_transcript`, `student_record_header` (self, mentor, leaders). Transcript UI computes SGPA/CGPA (credit-weighted, failed = 0 points) and prints provisional PDFs. `institute_programs.required_credits`. | Academics → Exam cell; My Courses → Transcript & CGPA |
| Electives | `elective_groups` (term, optional program, pick min/max, open/close). Each option is a `class_sections` row with `elective_group_id` + `capacity`, so all phase 1/2 logic works unchanged. `choose_elective(section, join)` checks window, class eligibility, pick max and seats (row lock); dropping is refused once results leave draft. | Academics → Electives; My Courses → Electives |
| IDs and parent | `student_academic_profiles`: ABC and APAAR IDs (12 digits), guardian name/relation/phone/email, `guardian_alerts` opt-in (needs a phone; consent time recorded). | My Profile → IDs & parent |
| Mentoring and leave | `mentor_assignments` (one mentor per learner), `mentoring_notes` (staff only, never the learner), `leave_requests` leave/medical/on_duty: learner creates/cancels pending; `decide_leave_request` by mentor or academic admin. Approved medical/OD turns `absent` into `excused` on covered days for courses still in draft/submitted, and a trigger excuses later absent marks. `my_mentees`. | Academics → Mentoring & parents; Faculty → My Mentees; My Courses → Leave & on-duty |
| Parent alerts | `guardian_alerts` queue (dedupe key) filled on publish (result / arrear), leave decisions, and `queue_attendance_alerts` (one per learner per course per ISO week). Edge function `college-guardian-alerts` (academic admin or principal) sends WhatsApp then SMS via MSG91. **Not sending yet:** needs `COLLEGE_GUARDIAN_WA_TEMPLATE` (+ `MSG91_INTEGRATED_NUMBER`) or `COLLEGE_GUARDIAN_SMS_TEMPLATE_ID` and approved templates; until then it returns 503 and alerts stay pending. | Academics → Mentoring & parents → Parent alerts |
| Stream packs | `practical_experiments`/`practical_records` (record + viva; labs and commerce practicals), `course_projects` + members + `course_project_reviews` (proposal, review 1, review 2, final), `student_internships` + `internship_logs` (learner logs weekly; scores only via `evaluate_internship`, guide only set by the academic office), `class_participation` (0–10 per class). New gradebook kinds `practical`, `project`, `internship`, `participation`. Project access goes through `private.project_access` (direct policies recursed). | Course → Practicals / Projects / Participation / Internships |
| Lesson plans and NAAC | `lesson_plan_items` (unit, topic, method, course outcomes of the same course, delivered via a held class). `naac_report(institute, year)`: pass % by program, student–teacher ratio, teaching methods, plan delivery, mentoring, projects/internships, electives, attendance. Rows carry a topic, not a NAAC metric number. | Course → Lesson plan; Academics → Accreditation → NAAC evidence |

**Rollout.** GitHub `UAT` and `main` fast-forwarded `0a3befe8` → `ad7887b5`. Migration `20261115090000_college_mode_phase3.sql` was rehearsed with the contract test on live `banking_uat` in `BEGIN…ROLLBACK`, then deployed with `auto_deploy.sh banking UAT` (snapshot `20261115T032840Z`, bundle `index-DIy7jIDR.js`, 124 functions). DB-Scripts `Banking LMS College Mode/…college_mode_phase3_…sql` (UAT applied, PROD pending). PROD is not updated; phase 2 and phase 3 migrations are both still pending there.

**Verification.** `supabase/tests/college-mode-phase3.sql` passes on DEV and UAT (rolled back); phase 1/2 tests still pass. On UAT: 17 new tables, the RPCs executable by `authenticated` and not `anon`, the function deployed (401 without a user), bundle audit clean. Browser check `~/banking-checks/college-phase3-ui.cjs` (fixtures `/tmp/p2/college/fixtures.sql` + `/tmp/p3/seed.sql`, removed afterwards): 43/46 — every phase 3 step passes (admin overview, electives, supplementary draft→publish, transcript, exam rules, mentoring, NAAC; principal sign-off then admin publish; student elective, leave, internship, profile; mentor approval and note; faculty lesson plan; corporate sees nothing). The 3 failures are pre-existing: `InstituteJourney` queries `institutes.user_id/status/subscription_tier`, which don't exist (400 on every load).

**Gotchas.** A local `vite` dev server rewrites `supabase/functions/mcp/index.ts` with the env's project ref — revert before committing. Not built: revaluation, hall tickets/seating, paid plagiarism check.

## 2026-11-15 — Journey-test fixes: corporate wording, module view, student assignment lookup, trainer assessment actions, question analytics: UAT `9f6001e7` + proctoring storage ON

Found by full menu crawls and end-to-end loops of the Corporate L&D learner/trainer, institute faculty, and the trainer → candidate assessment loop (checks: `~/banking-checks/corpcrawl.cjs`, `corpflows.cjs`, `college-faculty-ui.cjs`, `corp-loop.cjs`; fixtures under `/tmp/p2/college/` and `/tmp/p4/`, all test data removed).

| Commit | Fix |
|---|---|
| `4cfd0e61` | **Modules opened in Flat view** even when the learner has module groups — the default was chosen before groups loaded; now switches to Grouped once they arrive unless the learner picked a view. **Corporate wording:** Projects says "Project Guide" (was "College Academic Project Guide"), the dashboard subtitle is role-based (was "become bank job ready"), and Profile hides Course / Year of Study for corporate learners. Colleges unchanged. |
| `fdc30cf4` | **StudentAssignmentPanel looked up the learner with an empty user id** (auth round-trip raced → `students?user_id=eq.` HTTP 400 → group pick broken). Now uses the session user + `student_record_header`. |
| `9f6001e7` | **Trainer assessment actions:** trainers saw Edit/Unpublish/Archive/Delete on every assessment for their modules incl. other organisations'; RLS refuses the write (0 rows, no error) so Delete claimed success and Edit carried on. Actions now only on own assessments ("View only · created by …" otherwise); delete/update check a row actually changed (`.select("id")`). **Manual/question-bank assessments couldn't be saved** — the AI tab's planned mix (5 MCQ + 2 desc) was enforced on hand-written questions; the mix is now checked only when AI-generated questions are present. **Question-Level Analytics showed 0% (0/0) for every question** (and in the PDF export): it read `assessment_attempts.answers`, empty for all 45 completed UAT attempts; it now reads `assessment_responses` batched via `inChunks`, falling back to `answers` for legacy attempts (`answersFor` in QuestionLevelAnalytics, test `questionLevelAnalyticsAnswers.test.ts`). |

**Proctoring storage is now ON for UAT.** `VITE_PROCTORING_ANALYTICS_PERSISTENCE_ENABLED=true` added to the UAT `.env` (backup `.env.bak-proctoring-20261115`); it had never been enabled, so all `proctoring_*` tables held 0 rows and proctored attempts recorded nothing. Tables + RLS already existed. New proctored attempts now write logs/violations/summaries; PROD still has the flag off.

**Rollout.** GitHub `UAT` and `main` fast-forwarded `ad7887b5` → `9f6001e7`; deployed with `auto_deploy.sh banking UAT`, snapshot `20261115T081429Z`, bundle `index-Dt95Kt98.js`, 124 functions, no new migrations. Verified live: site 200, bundle audit clean, proctoring page no longer shows "storage is not enabled", corporate learner sees grouped modules + Project Guide wording, QualityKiosk trainer sees "View only · created by Admin …" with no Unpublish on others' assessments.

**Known behaviours left as-is:** an assessment assigned to selected candidates is still also visible to candidates mapped to its modules (stated on the form; product decision), Module Group placeholder says "Semester 1 — AI Foundations" on corporate screens, Enterprise trainers still see an Upgrade link, and `InstituteJourney` still queries non-existent `institutes.user_id/status/subscription_tier` (400 on every load, pre-existing).

## 2026-11-15 **PROD** — Journey-test fixes + proctoring storage ON: `7320d8f3`, tag `v1.1.10`

PROD-safe port of the UAT `9f6001e7` release, built on the live PROD base `77817494` (avatar hotfix lane; `release/prod-v1.1` fast-forwarded `d947a77d` → `7320d8f3`, which now includes the three avatar commits). Frontend only — no functions, no migration. Deploy script `/tmp/p2/prod_deploy55.sh` on the DEV box (guard compares `.release-commit` by prefix: the marker stores the full 40-char sha); backup `/data/backups/prod-20261115T083715Z` (dist + src + .env + release marker); bundle `index-BnuySp98.js`; audit clean; exactly the 9 expected files changed.

| Commit | Content |
|---|---|
| `3958fd59` | Clean cherry-pick of `9f6001e7`: trainer assessment actions only on own assessments ("View only · created by …" otherwise; refused RLS writes no longer report success), manual/question-bank assessments save without the AI planned-mix check, Question-Level Analytics reads `assessment_responses` (PROD's `proctoring_violations` already had 9 rows but attempts' `answers` are empty here too). |
| `7320d8f3` | Port of `4cfd0e61`: Modules switches to Grouped once groups load; corporate learners get Project Guide wording, role-based dashboard subtitle, and Profile without Course/Year of Study. **Uses new `src/hooks/useOrganizationType.ts`** (reads `institutes.organization_type` for the signed-in user) because `useCollegeContext`/`collegeApi` are college-mode files not on this lane — swap to `useCollegeContext` when college mode ships to PROD (expect a small merge conflict in these four files). `fdc30cf4` (college StudentAssignmentPanel) is college-only and intentionally NOT on PROD. |

**Proctoring storage is now ON for PROD**: `VITE_PROCTORING_ANALYTICS_PERSISTENCE_ENABLED=true` appended to `/opt/banking/app/.env` (backed up in the snapshot). All six `proctoring_*` tables exist on `banking_prod` with RLS + policies; logs/events/summaries had 0 rows (violations 9). Proctored attempts now record violations, photos and summaries for real candidates.

**Verified live on lms.pluginlive.com** with minted read-only sessions (PROD auth storage key is `sb-lms-auth-token`, not UAT's `sb-banking-auth-token` — supabase-js derives it from the URL host): AQM trainer Vaishali Parmar sees only "View only · created by Admin …" on all five admin assessments (owns none; the lone "Archive" text is the toolbar's View Archive filter); Bank of America learner Komal Lodha sees "Project Guide … fits your work", dashboard "Continue building the skills your role needs", and Proctoring Analytics without the "storage is not enabled" notice. 0 page errors, 0 API ≥ 400 on the checked pages.

## 2026-11-15 **PROD** — College mode phases 1–3 + Google sign-in: `82c9cee5`, tag `v1.1.11`

**PERMANENT PROD HOLD (user, 2026-11-15):** the new student LMS ("LMS v2" / designer work, ~120 commits 27 Oct–13 Nov, `VITE_STUDENT_LMS_V2_ENABLED`) and the lesson-video watch gate + AI video checker (1c9ea6a2, 7a7a816f, 384d4eff, 7994d662, 02abb762) must **never** go to PROD without the user's explicit go. Held migrations: `20261109140930_live_session_going_counts`, `20261109141500_coach_quiz_sessions_chapter_size`, `20261111120000_topic_attachments_any_catalog`, `20261112120000_lesson_video_marks`, `20261113090000_module_group_assignments_read_speed`. PROD releases are built by cherry-picking onto `release/prod-v1.1`, never by merging UAT/main; the deploy script refuses a tarball containing `src/student-lms` or the watch-gate symbols.

**Release** (`release/prod-v1.1` `7320d8f3` → `82c9cee5`): clean cherry-picks of 6052cdbe, dee14056, 3a29ae20, 637e8a6d, ad7887b5, fdc30cf4 (college phases 1–3 + assignment-panel fix); `.impeccable.md` (design-tool config) removed from the lane; **new `20261114155900_college_mode_prerequisites.sql`** defining `private.my_student_refs()` — on UAT it came from the held LMS v2 migration `20261113090000`, PROD lacked it and phase 1 failed in rehearsal; **Google sign-in ported** from 8bbfa647 without its `src/student-lms/LmsLogin.tsx` part: classic candidate login calls `supabase.auth.signInWithOAuth` and returns to `/login/candidate` (the session in the URL signs in; `googleSignInError` shows "No PluginLive account uses this Google email…").

**Deploy** (`/tmp/p2/prod_deploy56.sh` on DEV, run on the VM): backup `/data/backups/prod-20261115T095927Z` (pg_dump, dist, src, functions, both .env files, compose, release marker); 57 expected files; migrations prerequisites → phase 1 → 2 → 3 each in one transaction (rehearsed first together with all three contract tests on live `banking_prod` in BEGIN…ROLLBACK — all PASSED); `college-lectures` bucket created; `llm_provider_configs` row `college-assignment-writing` → PROD gateway (copied from the `simulation` row's key; direct call to `pl/college-assignment-writing` returned 200 in 3.6 s); 124 functions synced (4 new college functions); GoTrue: the UAT `GOTRUE_EXTERNAL_GOOGLE_*` block added to `/opt/banking-sb/docker-compose.yml`, `GOOGLE_OAUTH_ENABLED/CLIENT_ID/SECRET` (same client `…9b3p` as UAT) in `/opt/banking-sb/.env`, `docker compose up -d auth`; app `.env` `VITE_GOOGLE_OAUTH_ENABLED=true`; bundle `index-mG7VduBN.js`, audit clean.

**Verified live:** `/sb/auth/v1/authorize?provider=google` → 302 to Google with `redirect_uri=https://lms.pluginlive.com/sb/auth/v1/callback`, and Google shows its sign-in page (no `redirect_uri_mismatch`); candidate login shows the Google button, 0 page errors; Thiagarajar faculty (Jershini tsm 2) sees My Courses ("No courses assigned to you yet"); an institute admin sees Academics (Overview, "No courses in this semester yet"); corporate learner unchanged. Not verified: a real Google account login end to end (needs a human Google account; consent screen must be published for non-test users).

**PROD gaps left as on UAT:** lecture processing returns 503 (no lecture worker / `COLLEGE_LECTURE_WORKER_URL` on PROD), parent alerts stay queued (no approved WhatsApp/SMS templates), no college has academic data yet. Pre-existing failures seen in checks: `InstituteJourney` institutes query 400; one dashboard Veo video (`videos/veo/5838035b…mp4`) signed-URL 400.

## 2026-11-15 — College gaps: lectures without a worker, public playback links, daily parent alerts, section CSV import: UAT `dc734bae`, PROD `90793b0a` tag `v1.1.12`

| Change | Detail |
|---|---|
| **Lectures play without a processing worker** (`639ee390`) | `college-lecture-process`: when `COLLEGE_LECTURE_WORKER_URL/TOKEN` are not set, an uploaded MP4/WebM (mime `video/mp4`, `video/webm`, `video/x-m4v`, or `.mp4/.m4v/.webm`) is set `ready` with `playback_path = source_path`, `caption_status = not_requested` ("Lecture ready to watch (original file, no captions)"). Other formats get 503 "upload as MP4 or WebM". With the worker configured the old queue path is unchanged. |
| **Lecture playback links were internal** (`dc734bae`) | `college-lecture-playback` signed URLs carried the functions' internal origin (`http://gateway/...`), so **no browser could ever play a college lecture or caption**, worker or not. Now rewritten with `toPublicUrl` (`_shared/certificate-access.ts`, `SUPABASE_PUBLIC_URL`). |
| **Daily parent-alert run** (`639ee390`, migration `20261115120000_college_guardian_alerts_daily`) | `private.queue_attendance_alerts_for(inst, term)` (shared loop), `public.queue_attendance_alerts` uses it, `public.queue_attendance_alerts_all()` (service role only). `college-guardian-alerts` `{ "all": true }` — **service key only** (403 otherwise) — queues every college's current-semester shortages then sends everything pending; without templates it returns `{queued, note: "templates not configured"}`. Cron on both boxes: `30 3 * * *` (09:00 IST) `flock … <sb>/college-alerts-daily.sh <sb>` → `/home/ubuntu/logs/college-alerts-daily.log` (UAT `~/banking-sb`, PROD `/opt/banking-sb`; keys read from the stack `.env` at run time, calls `127.0.0.1:8200`). |
| **Section list / CSV import** (`639ee390`) | Academics → Sections → Students → "Add from a list or CSV": one learner per line or a CSV (first column) of register number / learner code, email or 10-digit mobile → ticks matches, lists the ones not found; Save section keeps them. `matchLearnersFromList` in `collegeRules.ts` (tested). |

**Verified on UAT** (throwaway college, removed after, incl. 2 storage objects): faculty upload → process → `ready` (direct) → playback URL → video bytes 200 `video/mp4`; `.mkv` refused with the MP4 advice; daily run 200 with service key, 403 for a user; section import "1 matched; 2 not found". **PROD** (`/tmp/p2/prod_deploy57.sh`, backup `/data/backups/prod-20261115T102452Z`, bundle `index-Czf6JDE3.js`): hold guard clean, 10 files, migration applied (service-role only), function fixes present, daily job ran once (200, templates not configured) and is in crontab. DB-Scripts `Banking LMS College Mode/…college_guardian_alerts_daily_run.sql` (DEV/UAT/PROD applied).

**WhatsApp template:** `college_parent_alert_v1` (UTILITY, en, one `{{1}}` = the one-line alert; payload `/home/ubuntu/jobs-mail-mcp/whatsapp-templates/college_parent_alert_v1.json`, MSG91 template id 5001339820143415) submitted 2026-11-15 ~10:30Z, **pending Meta approval**. To switch sending on once approved: add `COLLEGE_GUARDIAN_WA_TEMPLATE=college_parent_alert_v1` (plus `MSG91_AUTHKEY` and `MSG91_INTEGRATED_NUMBER=916380485173` if absent) to `functions-secrets.env` on UAT and PROD and restart the functions container. If UTILITY review stalls (seen 17 h before), resubmit as `college_parent_alert_v1_mkt` (MARKETING). SMS still needs a DLT template under PILTEC (`COLLEGE_GUARDIAN_SMS_TEMPLATE_ID`).

## 2026-11-15 — Admin journey schema hardening: UAT `2e64a3e7`, PROD release `66f826c4` (PROD deploy pending)

The full Admin journey and creation paths were tested end to end on UAT with throwaway records, then cleaned up. The crawl covered 45 legacy admin menus plus the consolidated Admin Journey and exercised module/topic creation, module groups, manual assessments with MCQ questions, coding challenges, admin creation, institute onboarding, and locations.

**Fixes in `cd9c7618` (UAT cherry-pick `2e64a3e7`):**
- Admin Management no longer selects the deployed schema's missing `user_roles.created_at` column; admin rows show an em dash for that timestamp.
- Curriculum Uploads uses the Radix Select sentinel `__module_level__` instead of an empty SelectItem, preventing the runtime crash and blank page.
- AI Coach Audit calls the deployed `coach-contract-v1` list signature and applies optional filters client-side. The SQL alias collision in `coach_contract_v1` is repaired by migration `20261115130000_fix_coach_contract_list_alias`.
- GitHub Sync uses the signed-in session JWT and reads the compact deployed `github_sync_events` schema, including realtime rows.

**UAT rollout:** GitHub `UAT` and `main` are at `2e64a3e76`; the stale first build was replaced after an explicit fetch with snapshot `20261115T132503Z`, 124 functions, and bundle `index-tVEl3nso.js`. The live site returned HTTP 200. Post-deploy browser checks for Management, Curriculum Uploads, AI Coach Audit and GitHub Sync were clean: no page errors, blank pages or API responses ≥400. The UAT database migration and function ACL repair completed successfully.

The PROD-safe cherry-pick is pushed to `release/prod-v1.1` as `66f826c41` and tag `v1.1.13`; it contains only these six admin files and the coach-contract migration and excludes the held student LMS/video-watch work. PROD deployment is the next step.

## 2026-11-15 — Admin journey schema hardening live on PROD: `66f826c4`, tag `v1.1.13`

The PROD-safe admin fix was pushed to `release/prod-v1.1` as `66f826c41` and tagged `v1.1.13`. The release contains only the four admin panels, the existing coach-contract migration correction, and the new `20261115130000_fix_coach_contract_list_alias.sql`; the permanent student LMS and lesson-video watch-gate holds remain absent.

**PROD rollout:** backup `/data/backups/prod-20261115T133106Z` contains the `banking_prod` dump, functions, dist, environment and release marker. The exact six-file guard passed, the migration rehearsal rolled back cleanly (`coach alias ok`), 124 functions and 3 fixups synced, the migration applied, PostgREST restarted, and the frontend was rebuilt with the PROD environment. The first automated HTTP check found nginx returning 403 because the temporary build directory had mode 700 and replaced `/opt/banking/app`'s directory mode; restoring `/opt/banking/app` to mode 755 fixed it before any user-facing verification. The final site returns HTTP 200 with bundle `index-B8QoppHj.js`, and the bundle has no DEV/UAT/hosted Supabase addresses.

**Live browser verification:** Management, Curriculum Uploads, AI Coach Audit and GitHub Sync all render on `https://lms.pluginlive.com` with no blank pages, page errors or API responses ≥400. `coach_contract_v1` contains the corrected `graph` alias, the release marker is `66f826c4`, the production backup is present, and every `banking-sb` service is healthy.

## 2026-11-15 — Trainer journey and institute trainer management: UAT `2bf2c0bc`

The trainer journey fixes found in the end-to-end menu and creation tests are live on UAT. GitHub `UAT` and `main` now point at `2bf2c0bc9`.

| Area | Current behavior |
|---|---|
| Trainer → Manage Candidates | Single-candidate onboarding uses the server-side `trainer-bulk-import` start/process/finish flow, so a trainer never attempts a direct browser insert into the RLS-protected `students` table. The Trainer CSV import uses the v3 contract (`name,email,mobile,college,location,degree,department,age_group`; name/email/mobile required), and every resulting `trainer_bulk_jobs` audit record sets `metadata.schema_version` to `"3"`. |
| Institute → Trainers | Create, edit, approve/reject and delete use the tenant-checked `institute-trainer-actions` Edge Function. It accepts an institute manager or admin JWT, resolves the institute from profile membership, validates email/mobile uniqueness, writes canonical `institute_id`/`college` fields, and sends the existing welcome-email flow when configured. The browser no longer performs privileged trainer writes. |
| Institute workspace | Tenant lookup uses `profiles.institute_id`/name and deployed institute columns. Overview counts avoid the removed `cohorts.status`, use `module_progress.is_completed`, and clear the loading state on success or failure. Trainer lists read both canonical institute mappings and legacy college names, with duplicate rows removed. |
| Admin → Trainer Assignments | The list projection includes `mobile` and `location`, so editing a trainer name no longer clears those fields. |

No database migration was needed. `institute-trainer-actions` is configured with JWT verification and is the 125th synced UAT function.

**UAT rollout:** snapshot `20261115T153208Z`; bundle `index-D3pxb7jY.js`; site HTTP 200; bundle audit found no DEV, localhost Supabase, or hosted Supabase URLs; unauthenticated calls to the new function return 401. The institute workspace rendered without page errors or API responses ≥400, and a throwaway trainer was created through the Invite Trainer UI and removed afterwards. Focused security tests passed 12/12 and the UAT tree built successfully.

## 2026-11-15 — Trainer journey and institute trainer management: PROD `ce1281c9b`, tag `v1.1.14`

The trainer journey fixes from UAT are now live on the PROD-safe `release/prod-v1.1` lane. The permanent LMS v2 and lesson-video watch-gate/checker holds remain absent; this release has no database migration.

**PROD rollout:** GitHub `release/prod-v1.1` moved from `66f826c4` to `ce1281c9b` and tag `v1.1.14` was created. The PROD VM built the frontend from that checkout with the PROD `.env`, after taking backup `/data/backups/prod-20261115T154327Z` (database dump, previous dist, functions and app source). The new `institute-trainer-actions` function and the other 124 functions were synced with the existing three fixups; the functions runtime restarted. Release markers are `release/prod-v1.1` and the full `ce1281c9b5b0f5411242049071c3a9f4d02c5eb1` commit.

**Verification:** `https://lms.pluginlive.com` returns HTTP 200 with bundle `index-CL6doAnJ.js`; the PROD bundle contains no DEV, UAT, localhost Supabase or hosted Supabase addresses. All `banking-sb` services are healthy, the new function is present, and an unauthenticated call to it returns 401. The existing PROD QA profile for the institute workspace has no matching `auth.users` row, so an authenticated browser smoke could not be run without creating or repairing PROD test identity data; no PROD data was changed for this release.

## 2026-11-16 — College curriculum agent: UAT `20686f31c`, PROD `e6f88e08`, tag `v1.1.15`

New **Academics → Curriculum agent**: syllabus / textbook PDFs → checked, versioned semester-wise curriculum → published into the
sections, plus lessons per unit from the textbook. Full description: [banking-college-curriculum-agent.md](banking-college-curriculum-agent.md).

**UAT:** GitHub `UAT` = `main` fast-forwarded `2bf2c0bc9` → `6071c0e5` → `ffe3e8fd` → `20686f31c`; `deploy.sh` snapshots `20261116T151447Z`,
`20261116T152244Z`, `20261116T152756Z` (migrations `20261116150000_college_curriculum_agent`, `20261116160000_curriculum_agent_offering_link_no_fk`,
126 functions, bundle `index-BzSa_dfv.js`, no DEV/hosted hosts). End-to-end with a QA college: 131 courses, all semester totals matched,
published 56 section courses in 8 sections, one textbook unit built and linked; QA data and files removed afterwards.
The second migration fixes a delete failure found during that clean-up.

**PROD:** cherry-picks on `release/prod-v1.1` (`ce1281c9b` → `e6f88e08`), tag `v1.1.15`. Deploy `/tmp/prod_cag_deploy.sh` on the VM
(= `prod_trainer_deploy.sh` + the two migrations, each `-1`, then `notify pgrst`): backup `/data/backups/prod-20261116T153304Z`, entry
bundle `index-CyH6jp85.js`, 126 functions + 3 fixups, bundle audit clean, site 200, function 401 without a session, REST exposes
`curriculum_builds`, rolled-back SQL test passed. Held LMS v2 / video-watch work stays absent. Gateway task `pl/college-curriculum`
registered on UAT and PROD (see the agent page). Note: the PROD key lists `pl/banking-curriculum`, but the PROD policy has no such task.

## 2026-11-16 — Curriculum agent reconcile + Re-check (UAT `e6096148a`); SRM Easwari on Anna University curricula (UAT data)

UAT `deploy.sh` snapshot `20261116T172758Z` (no migration, 126 functions, bundle `index-DDjU49gG.js`, no DEV/hosted hosts).
New deterministic reconcile and **Re-check against syllabus** in the curriculum agent; SRM Easwari's 22 programmes rebuilt from
37 official Anna University R2021/R2025 PDFs and published on UAT. Details and the review rule:
[banking-college-curriculum-agent.md](banking-college-curriculum-agent.md#srm-easwari-engineering-college-on-uat--anna-university-curricula-2026-11-16).
PROD not changed.

## 2026-11-16 — PROD `de9bbd5c7`, tag `v1.1.16`: curriculum agent reconcile + Re-check; SRM Easwari Anna University curriculum on PROD

Cherry-pick of UAT `e6096148a` onto `release/prod-v1.1` (`e6f88e08` → `de9bbd5c7`). Deploy `/tmp/prod_cag_deploy16.sh` on the VM (no migration):
backup `/data/backups/prod-20261116T175918Z`, entry bundle `index-DRT37_PY.js`, 126 functions + 3 fixups, bundle audit clean, site 200,
function 401 without a session. Then SRM Easwari's confirmed UAT curriculum (899 section courses, 37 published versions) was copied to PROD;
see [banking-college-curriculum-agent.md](banking-college-curriculum-agent.md). Held LMS v2 / video-watch work still absent.

## 2026-11-17 — Five-journey test on UAT + fixes: UAT `4e92d5dd5`, PROD `d7b27b46d` tag `v1.1.17`

**Test (real UAT backend, read-only menu crawl):** candidate (9100000021), trainer (9100000022), admin (demo.admin, both consoles),
and — on SRM Easwari with temporary QA logins — college principal, HOD (CSE), faculty (12 courses) and college student. Sessions come
from a magic link through the auth admin API (the OTP 1234 shortcut is gone). Kit `~/banking-checks/journeys/` (`sess.cjs`, `crawl.cjs`,
`college.cjs`, `verify.cjs`, `fixture.sql` / `approve.sql` / `cleanup.sql`; trainer approval needs admin JWT claims because of
`prevent_trainer_self_approval`; `generate_link` creates an auth user if the email does not exist — cleanup deletes by email too).
After the fixes: 281 screens across 7 roles, 0 page errors, 0 failed API calls, 0 error screens. QA logins removed.

**Fixed:**
- My Courses → This semester listed every semester a learner is placed in (upcoming Sem 2 above the running Sem 1). `my_courses()` now
  returns `term_starts_on` / `term_ends_on` (migration `20261116190000_my_courses_term_dates.sql`, drop + recreate, same body and grants);
  the page shows the running term (else the last started, else the first upcoming) with a caption naming the next semester.
- Admins saw My Courses and `student_record_header` raised P0002 → HTTP 500. The menu now needs college courses for admins too; a missing
  college record is an empty state (the RPC still answers 500 on a direct URL visit, but nothing is shown as an error).
- Module certificates: the locks query no longer returns `undefined` when the service omits `institute_ids`.

**PROD:** cherry-pick on `release/prod-v1.1` (`de9bbd5c7` → `d7b27b46d`), `/tmp/prod_deploy17.sh` (= v1.1.15 script with this migration),
backup `/data/backups/prod-20261117T015647Z`, entry `index-Coy06dYS.js`, bundle clean, site 200, agent function 401 without a session.

**Repo e2e specs (mocked backend):** 30/47 pass; the same 5 `qa-*` failures happen on unchanged UAT code — the specs expect college-only
trainer menus for an ordinary trainer and use the old hosted Supabase URL. Updating them is for the GPT tester ("Ask Jev to test it").

## 2026-11-17 — Robo Faculty + shared AI content bank: UAT `fdaa0e8b8` (PROD not deployed)

Deployed with `~/banking-sb/deploy.sh` (snapshot `20261117T045538Z`, entry `index-B5ayb8XQ.js`). Migrations
`20261117090000_robo_faculty` and `20261117120000_ai_content_bank` (rehearsed in BEGIN…ROLLBACK first; DB-Scripts
`Banking LMS College Mode/20261117T034933Z__…` and `…043841Z__…`, UAT applied, PROD pending).

**Robo Faculty** (college courses): a "Robo Faculty" tab in My Courses → course for students (unit/topic from the course's own
syllabus, modes Teach me / Solve an example / Industry case / Viva / Revision sprint, English + 8 Indian languages, voice, 5-question
quiz → mastery + debrief) and in the staff course workspace (per-unit instructor playbook with ideal trainer capabilities, cached;
usage insights). Edge function `robo-faculty` (+ `_shared/robo-faculty.ts`); tables `robo_faculty_sessions/_events/_playbooks`.
Gateway tasks `pl/robo-faculty` (turns) and `pl/robo-faculty-plan` (quiz/wrap-up/playbook) on the UAT gateway, key `banking-app`.
**PROD gateway does not have them yet — register on `banking-app-prod` before any PROD deploy.**

**Shared AI content bank** — every AI-generated learner item is stored once and reused for other learners; a learner never receives
the same item twice. Tables `ai_content_bank` (kind, scope_key, fingerprint = SHA-256 of normalised text, payload) and
`ai_content_exposures` (learner × item delivered); RPCs `ai_content_take` / `ai_content_put` / `ai_content_seen` (service role only;
anon/authenticated have no table or execute rights). Helper `supabase/functions/_shared/ai-content-bank.ts`: `bankedItems()` serves
unseen banked items first and calls the LLM only for the shortfall (telling it what the learner already had); `cachedItem()` = one
shared item per key. A bank outage falls back to plain generation. Wired: `ai-practice-generate-mcq`, `generate-diagnostic-quiz`,
`ai-practice-descriptive`, `generate-video-quiz`, `ai-practice-interview` (generate), Robo Faculty quiz; shared caches for
`youtube-search`, `generate-image` and `elevenlabs-tts` (non-realtime narration, audio in private bucket `tts-cache`).
`generate-image` and `generate-video-quiz` now require a signed-in caller. Already reusing before this (own learning bank, unchanged):
`ai-quiz`, `ai-content` "More AI Generated Content". Per-learner by nature (not banked): chat, coaches, mentor, Robo Faculty
conversation turns, grading, reports. **Known limit:** banked items are not invalidated when module content changes (ai-quiz /
ai-content are revision-keyed; the new bank is not).

**Verified on UAT** (QA users on SRM Easwari "Applied Physics – I", removed afterwards; banked items kept):
`~/banking-checks/robo-faculty/flow.cjs` (`RF_OFF=<offering>`, fixtures `fixtures-uat.sql` + `approve-uat.sql`) 19/19 PASS;
`~/banking-checks/content-bank/reuse.cjs` — second learner served from the bank in 32–72 ms vs 27–57 s fresh for practice MCQs,
diagnostic, descriptive, YouTube search, TTS; same learner never repeated. admin5 5/5, anon probes blocked, site 200.
**Pre-existing, not fixed:** `generate-image` returns "No image returned by the model" on DEV and UAT (gateway answers the
`google/gemini-2.5-flash-image` call with text) — only the AI Tools sandbox uses it.

## 2026-11-17 — Journey transaction tests + fixes, Robo Faculty Indian voice: UAT `3381430fa` (PROD not deployed)

Deploys `5a8837d38` (snapshot `20261117T073506Z`) and `3381430fa` (snapshot `20261117T075541Z`). Migrations
`20261117130000_trainer_reads_own_new_builder_module`, `20261117131000_trainer_reads_linked_learner_profiles`,
`20261117132000_module_progress_accepts_admin_modules` (rehearsed BEGIN…ROLLBACK; DB-Scripts `Banking LMS College Mode/20261117T07295[7-9]Z__*`,
DEV + UAT applied, PROD pending).

**How it was tested:** besides the menu crawl (all 7 roles, 0 errors), real transactions per role on UAT with throwaway QA users
(fixtures `~/banking-checks/journeys/fixture.sql` + `fixture-flow.sql`, cleanup `cleanup.sql` + `cleanup-flow.sql`; note
`coach_source_ledger` blocks auth-user deletes). Scripts in `~/banking-checks/flows/`: `learner.cjs`, `trainer.cjs` (one step per run —
a new magic link for the same user signs out the previous session), `admin.cjs`, `college.cjs` (+ `college-api.cjs`, `college-rls.cjs`),
`verify-learner.cjs`, `verify-robo-voice.cjs`. Headless Chromium "Page crashed" on module pages with YouTube embeds happens on the
loaded DEV box — not an app error.

**Fixed (all verified on UAT unless noted):**
- Learner: module "Mark as Complete" never saved — `module_progress.module_id` FK pointed at legacy `modules`; replaced by a trigger
  accepting `admin_modules` or `modules` (legacy deletes still cascade). ModuleDetail upserts and shows a save error. Topic completions
  ("Mark content complete", `student_module_topic_progress`, keyed by auth id) now count toward the module list's progress
  (`StudentModulesView` reads both id kinds). Candidate home shows assigned modules/assessments only (`loadAssignedModules` +
  `filterAssessmentsByStudentModuleAccess`); Reminders lists only assigned assessments. Quiz errors no longer masked by
  "context.clone is not a function".
- Trainer: Module Content Builder "Create module" was 42501 for every trainer-only account (STABLE `private.trainer_module_ids()` can't
  see the row in INSERT…RETURNING) → policy "Trainers read own builder modules" on `metadata->>'created_by_trainer'`. Reports/grading
  dropped attempts of onboarded/linked learners outside the trainer's institute (profiles unreadable → name filter) → policy
  "Trainers read linked learner profiles" via `private.my_linked_student_user_ids()` (one array per statement). Add Candidate shows the
  server's reason (e.g. trainer not mapped to an institute/corporate — that 409 is a deliberate guard). Roster published before the
  progress queries so New Group / Schedule pickers aren't empty for 20–30 s.
- Admin: Create Assessment institute picker listed the empty legacy `colleges` table → institutes master. Bulk upload links
  `institute_id` by institute name (server side, case-insensitive). User edit syncs name/email/mobile/location/institute to
  `students`/`trainers`. AI topic generation shows the server message. Module card "1 topic · …" text; edit/delete icon buttons labelled.
- College: principal can reopen signed-off (unpublished) results from the overview; leave-request toast wording; corporate track
  banner/candidate stats hidden on My Courses / College overview / My Mentees; Upgrade hidden for Enterprise.
- Robo Faculty: quiz options shuffled per student (model kept the answer in one slot). **Voice:** replies were read by the American
  ElevenLabs default (no gender sent → `21m00Tcm…`). Now Indian voice by default — Kavya (female, `O0HDGZKC…`) or Ranbir (male,
  `2iAXJEMO…`), student's choice remembered (`robo-faculty-voice` in localStorage), low-latency `realtime` path, opening line spoken;
  prompt `SPOKEN_STYLE` = conversational Indian classroom style, Indian context, everyday spoken Hindi/Tamil/… with English technical
  words. Verified in the UI on UAT: request `en-IN / indian / female / realtime` → Kavya, audio played.
- Data (UAT only): demo candidate 9100000021 had no `students` row and no assignments (every learning screen empty) → student row
  (Enterprise, copied from profile) + "Micro Finance" group assignment.

**Not fixed / open:** deactivating a trainer leaves `trainers.status = approved`; 14 profiles without a name show "—" in the module-group
grant list; Robo quiz/home progress for legacy `module_progress` rows unchanged; DEV is behind (Development branch has no college mode).

## 2026-11-17 — PROD `6c20c7253` (v1.1.18) + `951b758a8` (v1.1.19): Robo Faculty, AI content bank, journey fixes; TTS sign-in; UAT `f8f79c42a`

**UAT** `60b32a019`: deactivating a user also sets an approved trainer record to `inactive` (reactivate → `approved`; pending/rejected
untouched). `f8f79c42a`: `elevenlabs-tts` now requires a signed-in caller (before, anyone with the public anon key could generate paid
ElevenLabs speech and, since the TTS cache, store it; every app caller already sends the session token). UAT data: 11 profiles with no
name, email, phone, sign-in or activity (Aug migration shells + `9560781888@bankready.app`) deleted with their auth users (backup of
profiles/user_roles/students: UAT `~/banking-sb/snapshots/pre_nameless_delete_20261117.dump`); 3 nameless but real logins named instead
(raj@gmail.com → Raj, demo.candidate@bankready.app → "Demo Candidate (QA login)", cert-uat-test@pluginlive.com → "Certificate Test
Learner" — the last two are used by ~10 `~/banking-checks` scripts).

**PROD v1.1.18** — `release/prod-v1.1` `d7b27b46d` → `6c20c7253`: cherry-picks of dc0904cdf (Robo Faculty), 293be07f4 (AI content bank),
fdaa0e8b8 (interview bank), 4b627579e (Robo Indian voice), 5a8837d38 (journey fixes — `src/student-lms/QuizPlayer.tsx` hunk dropped: held
LMS v2 is not on PROD), 3381430fa, 60b32a019. Gateway: `pl/robo-faculty` + `pl/robo-faculty-plan` added to the PROD task policy (backup
`policy-backups/tasks-20261117T082937Z.json`, script on DEV `/tmp/robo_prod_gw.sh` run on 140.245.25.134) and to key `banking-app-prod`;
normal + forced-fallback calls from the VM: 200 / fallback gemini-3-flash-preview and gpt-6-luna. Migrations rehearsed BEGIN…ROLLBACK on
`banking_prod`, then `/tmp/prod_deploy18.sh` (= v1.1.17 script + 5 migrations; source staged with `git archive HEAD | ssh … tar x -C
/opt/banking/app.release-ready`): backup `/data/backups/prod-20261117T083106Z`, all 5 migrations applied, bundle audit clean, 127
functions + 3 fixups. **v1.1.19** `951b758a8` = the TTS sign-in fix, `/tmp/prod_deploy19.sh` (no migrations), backup
`/data/backups/prod-20261117T083447Z`. Verified: site 200 (`index-DLuUmvtB.js`), robo-faculty / elevenlabs-tts / ai-practice-interview /
generate-image 401 without a session, `ai_content_bank` + exposures 42501 for anon, `ai_content_take` 401, `tts-cache` bucket, both new
policies, old `module_progress_module_id_fkey` gone. No signed-in PROD browser test (no PROD QA identity; PROD data untouched).
Held LMS v2 / video-watch work stays absent.

## 2026-11-17 — Robo Faculty in the left menu; admins enrolled as students can take classes: UAT `2321f5a04`, PROD `243cc35a4` (v1.1.22)
Student sidebar has **Robo Faculty** (under My Courses, same visibility: only accounts with college courses) → `/my-courses?robo=1`
(banner "pick a course"; the course opens on the Robo Faculty tab). `robo_faculty_role` now returns `student` for anyone enrolled in
the course's section before `staff` (migration `20261117170000`), so an admin enrolled as a learner can start classes; faculty/HOD/
principal unchanged. **Demo login:** Prakash (9820065335, user db051318…, admin) is enrolled on UAT and PROD in SRM Easwari section
`2e8bef2e…` (Semester 1, 11 courses) via `~/banking-checks/robo-faculty/enrol-9820065335.sql` (students row `7d000000-…-a1`, no
email/mobile — the registered-email guard refuses a second row with his email); undo `unenrol-9820065335.sql`. Check
`verify-9820065335.cjs` 6/6 on UAT and PROD (menu → course → class, Kavya voice); the test's consent and class were removed after.
- 2026-11-17 later: the Robo Faculty item was inside the "My Courses" group (Progress, collapsed) and easy to miss → moved to
  **Learn → Curriculum & Modules** after My Robo Play. UAT `0064e1447`, PROD `11ff8b190` (v1.1.23, backup prod-20261117T154519Z).
  `verify-9820065335.cjs` now starts on /journey/student/tech?tab=modules; 6/6 UAT + PROD. Note: its clean-up
  (/tmp/undo-test.sql) deletes the account's consents from the last 30 min — only run it when the test printed CONSENTED_BY_TEST.
- 2026-11-17 evening: Robo Faculty menu icon (Presentation) + one-line hints "Job role-play practice" (My Robo Play) / "AI teacher for courses" (Robo Faculty) — UAT 5c082133d, PROD 2d84cc4ef (v1.1.24, backup prod-20261117T165611Z). verify-9820065335.cjs has MENU_ONLY=1 (no class started); remove a consent only if the run printed CONSENTED_BY_TEST.
- 2026-11-17 17:30Z: console CSP warnings on My Courses/Robo Faculty fixed on UAT: TTS audio now blob: URLs (3db15a321, media-src allows blob: not data:); CSP style-src/font-src allow api/cdn.fontshare.com (Satoshi) — UAT nginx /etc/nginx/snippets/lms-security-headers.conf (backup .bak-20261117-fontshare), repo infra/hardening. PROD pending go (release + PROD nginx snippet). 'Failed to fetch' in content-all.js = browser extension, not the app.

## 2026-11-17 — Robo Faculty visuals (diagrams + topic illustrations): UAT `03e0c3551` (PROD not deployed)
- **Diagrams (A):** the faculty turn schema has an optional `diagram` (`steps` 3–6 / `compare` 2–3 columns); `cleanDiagram`
  validates it, it is stored on `robo_faculty_events.visual` and drawn as text boxes (`RoboFacultyVisuals.tsx`) — labels exact, no
  image model. Note: `publicView` must pass `visual` (first deploy dropped it; fixed in 03e0c3551).
- **Illustrations (B):** action `visual {session_id}` → `_shared/topic-visual.ts`: one image per course topic, providers from
  `llm_provider_configs` where `application_feature='image_generation'` and enabled, by priority: **Higgsfield** (`higgsfield`,
  `https://api.higgsfield.ai`, model `z-image/turbo`, key `KEY_ID:KEY_SECRET`, submit + poll `status_url`, 16:9 1k) then the
  **LiteLLM gateway** (`litellm`, `/images/generations`, task `pl/robo-faculty-image` = gemini-2.5-flash-image, no gateway
  fallback model works on UAT: Imagen 404, OpenAI keys invalid). Image copied to public bucket `robo-faculty-visuals`
  (topic text only, no personal data), cached via ai_content_bank kind `robo_faculty_visual`; failures are not cached.
- **Admin → LLM and System Config:** new card "AI image generation (Robo Faculty visuals)" (same component as video
  providers); action `test-image-config` checks credentials without a billable image (Higgsfield status lookup → 401 on a bad
  key; gateway `/models` lists the route).
- **UAT state:** Higgsfield row present, **off, no key** (awaiting the user's Higgsfield key + budget); gateway row on (banking-app
  key). Gateway task added on UAT (backup policy-backups/tasks-20261117T174114Z.json) and on banking-app key. Migration
  `20261117180000_robo_faculty_visuals` (DB-Scripts e115e4f, DEV+UAT, PROD pending).
- **Checks** `~/banking-checks/robo-visuals/flow.cjs` (STEP=admin|student|reuse, fixture journeys/fixture.sql): admin section + gateway
  test OK; illustration 10 s first time, 2 s reused; 2 diagrams drawn; fallback proven with Higgsfield on + invalid key → 401 →
  gateway image (12 s). PROD needs: gateway task on PROD + banking-app-prod key, migration, provider rows, release.
- 2026-11-17 18:00Z: Robo Faculty illustrations now **unique per student, reused across students** (UAT b6f89082e): ai_content_bank kind robo_faculty_visual with learner exposures; new image (rotating angle in visualPrompt) only when the student has seen the whole pool; class keeps its picture in robo_faculty_sessions.illustration (migration 20261117190000, DB-Scripts DEV+UAT). Check ~/banking-checks/robo-faculty/visual-pool.cjs 5/5 (new 9.7 s, reuse 0.03 s).
- **2026-11-17 18:15Z PROD v1.1.25** (`4318007a5`, backup `/data/backups/prod-20261117T181045Z`): cherry-picks 3db15a321 (TTS blob URLs),
  235fece16 (CSP fonts, repo), afe0a20ab + 03e0c3551 + b6f89082e (Robo Faculty diagrams + topic illustrations unique per student).
  PROD gateway task `pl/robo-faculty-image` + banking-app-prod key (policy backup tasks-20261117T180849Z.json; image call 200 in 7 s).
  Migrations 180000/190000 rehearsed + applied. Provider rows: image_generation higgsfield **off, no key**; litellm on (PROD gateway
  key). PROD nginx `/etc/nginx/snippets/lms-security-headers.conf` now allows api/cdn.fontshare.com (backup .bak-20261117-fontshare).
  Verified on PROD with a throwaway learner (prod-throwaway.cjs, moved into SRM + section 2e8bef2e, erased after): outline as
  student, class start, illustration 10 s via gateway and publicly served, reopen keeps picture, reply carries a steps diagram.
  Note: throwaway learners are in the QA institute — `check_section_student` refuses enrolment until students/profiles institute_id
  is SRM.
- 2026-11-17 18:25Z: **Monthly illustration budget ₹1,000** (UAT 52dd8a25e, PROD v1.1.26 b57fddadd, backup prod-20261117T182141Z): metadata.monthly_budget_inr on image_generation rows + cost_per_image_inr (higgsfield 0.6, litellm 3.3); topic-visual skips a provider whose next image would cross the month's spend (illustrations created this UTC month × cost); admin card shows/saves it (manage-llm-providers image-budget / save-image-budget). Check ~/banking-checks/robo-visuals/budget.cjs 8/8 on UAT. PROD this month: 1 illustration ≈ ₹3.3.


## 2026-11-18 — Journey QA corrections released to UAT (PROD unchanged)

GitHub `UAT` and `main` are at `627126932` (QA commits `d8aa7b28d`, `51b05dd06`, `5de970b47`, followed by the budget-response fix).
UAT was deployed through `~/auto_deploy.sh banking UAT`; snapshot `20261118T074405Z`, bundle `index-CId6Isie.js`, 129 functions and 3 self-hosted fixups.
The frontend was built on UAT, and the deployed bundle audit found no DEV/local Supabase/hosted Supabase addresses. The site returns HTTP 200.
PROD remains `v1.1.27`; these corrections have not been deployed to PROD.

**Current behaviour:**
- Plan Menu Access falls back to the menu key when a row has no label; searching no longer crashes.
- RBAC permission-simulator menu values include the audience; user/access-audit choices include an email/mobile to distinguish repeated names.
- Candidate module lists include completed content recorded in the learning-evidence log and older progress tables.
- Institute dashboards, analytics and candidate lists resolve progress through institute students, rather than filtering a nonexistent `student_module_progress.institute_id` column; rows keyed by student ID and auth ID are joined and deduplicated for the candidate list. Pending counts use `approval_status`.
- Candidate Progress drops blank institute options and shows an email/mobile alongside repeated names.
- AI path regeneration is explicitly manual; the old schedule form wrote nonexistent columns. Run now uses the signed-in admin session. It requires confirmation because it makes a call for every candidate; the QA crawl does not run this bulk action.
- Report CSV cells escape embedded quotes, leave missing values empty, neutralise spreadsheet formulas, and include a UTF-8 BOM for Excel. Import templates are unchanged.
- XLSX report sheets receive readable column widths. Leaderboard and student-analytics sheet names are sanitised, truncated and made unique to avoid export exceptions.
- Practice analytics exports retain full module titles; their PDF uses a wrapping table. Assessment PDF histogram bars are drawn as shapes rather than unsupported block glyphs.
- New RBAC audit entries are stamped with the authenticated actor by a database trigger; clients cannot spoof the actor. Historical blank-actor rows remain intact.
- The provider list and curriculum-video provider checks do not call `Deno.env.get` with an empty name for LiteLLM/Higgsfield/Sarvam.
- Profile and reminder fields have associated labels. The duplicated AI Diagnostic Scan heading is removed.
- The Admin image-budget panel validates its response and shows a retryable error instead of crashing the settings page. Failed saves do not show success; clearing the budget input does not remove the cap (an explicit zero is required).

**Database:** `20261118130000_rbac_audit_actor.sql`, also tracked in DB-Scripts as
`Banking Supabase to Postgres/20261118T073654Z__rbac_audit_stamp_actor.sql` (DEV/UAT/PROD applied 2026-11-18).
The UAT migration was rehearsed inside BEGIN/ROLLBACK before deployment. The release preserves the existing function ACLs around the self-hosted grants scripts.

**Verification and limits:** live retest evidence is being collected in
`/home/ubuntu/banking-checks/journeys/release-20261118/` on DEV. The college transaction test uses an isolated QA programme/section/offering and two QA learner rows;
QA principal/HOD/faculty permissions temporarily cover SRM Easwari for the role crawl. No real course's results are reset.
The old duplicate audit collapsed NULL institute/topic IDs into a single group; the corrected audit keeps the data values in each grouping key. Same-name records alone are not proof of duplicate content.
Full-project TypeScript/lint diagnostics already exist on the unchanged UAT baseline; release checks compare diagnostics against that baseline rather than reporting the project as type-clean.


### Same-day live-retest corrections — UAT `55d988bdf`

The final UAT deployment (snapshot `20261118T080829Z`, bundle `index-Zv7I5GMY.js`) includes `cb7d0711b` and `55d988bdf`, pushed to both GitHub `UAT` and `main`:
- Institute progress loads every student/progress page in 500-row pages, batches ID filters through the existing `inChunks` helper, and merges each learner/module across auth/student IDs. This prevents first-page truncation and double-counting in institute analytics.
- Candidate home passes its assigned catalogue to Continue your learning; the widget no longer queries the global module list. Completed-module counts exclude unassigned historical courses, and module resume links must remain assigned.
- Assessment/group/module and question-bank dropdowns disambiguate different records with identical titles. Coordinator Review shows a learner reference; same-named coordinator accounts without contact details have an account reference. Review text exports include that reference and distinct filenames.
- Leaderboard export uses the filtered result set (including search) for every worksheet, and always emits the Overall Ranking headers when there are no matching rows.

The long browser sweep was stopped by the test host before all roles finished. Completed-role reports and downloads were retained, and the unfinished roles are rerun with per-screen checkpoints, plus focused verification of the above fixes on the final build. Repeated shared search widgets are tested once per mounted DOM element rather than redundantly on every tab. No PROD deployment is included.


### Final verification build — UAT `b36a887ea`

Snapshot `20261118T083547Z`, bundle `index-Cl2W2v9V.js`; GitHub `UAT` and `main` point to `b36a887ea`. No further schema migration.
- Today’s Mission now shares the parent home page’s assigned modules, completion records and assessment count. It supports trainer-created module topics and no longer recommends the global legacy catalogue. My Progress likewise lists assigned modules from both catalogues; a recorded zero remains in its score average, while missing grades are excluded.
- Institute Analytics reads valid profile/cohort fields, paged institute learner/progress/score records, and actual trainer ownership; it no longer requests the nonexistent `profiles.progress_percent`/`avg_score` columns. Unattempted learners are not counted as zero-scoring attempts, and unrelated same-name people are never joined by name.
- The shared Select control disambiguates equal labels with a short distinguishing record reference (minimum 8 characters), preserving every value and selection handler. The native taxonomy selects use the same rule. Existing distinct labels are unchanged.
- Mapping/RBAC review tables add account references so same-name records can be reviewed independently. Taxonomy cards already show their distinct slugs alongside repeated headings; legacy content/identity records are retained rather than merged on name alone.

77 focused regression tests passed. Full-project type diagnostics are compared to the unchanged baseline, which already has 19 distinct diagnostics. Live focused checks and the QA cleanup are recorded in the release QA report after verification; earlier generic crawl warnings include historic error-log text, same-name taxonomy headings with distinct slugs, and buttons that open previews/import dialogs rather than downloads.


### Completed UAT QA release — `70dd72d06`

Final UAT snapshot `20261118T085018Z`, bundle `index-DAV_H3nn.js`; GitHub `UAT`/`main` both at `70dd72d06`. `f67366c34` extends the shared duplicate-label rule to the native module-group filter; `dccbb43ba` restores student names/locations/degrees in admin dashboard reads and adds learner identifiers to dashboard/usage exports, with explicit headers on every usage worksheet. `70dd72d06` updates the stale sheet-name test contract to the established Candidate Summary terminology.

83 targeted tests passed, 218 sidebar destinations were checked across eight roles, and 95 files were validated. The 10 regenerated admin workbooks have distinct learner rows and valid headers; the full descriptive browser flow and the corrected principal sign-off checks pass. All owned QA identities/students/programme/section/offering are removed. Existing full-project TypeScript diagnostics are unchanged; historical blank actor/contact fields are retained. PROD was not changed. See [the completed QA report](banking-qa-20261118.md) for scope, evidence and test-harness corrections.


## 2026-11-18 — Journey QA fixes promoted to PROD v1.1.28

The completed UAT QA corrections are live on PROD. `release/prod-v1.1` and tag `v1.1.28` are `c4da74ce2`, based on `v1.1.27` with only the ten QA commits and the case-label/CSV follow-ups cherry-picked. The initial 67 expected changed files passed the source guard; all source bytes in the final 68-file release match the committed archive on the live VM (environment/generated MCP excluded). Permanent LMS v2 and lesson-video watch-gate/checker holds remain excluded.

PROD was built on Pl-Prod-Banking with its PROD environment through `auto_deploy.sh banking release/prod-v1.1`; final bundle `index-BN3iuF76.js`, 129 functions and 3 fixups, HTTP 200, no foreign environment hosts. Full pre-promotion backup: `/data/backups/prod-20261118T125813Z`; final follow-up backup: `/data/backups/prod-20261118T131501Z`. The RBAC audit-actor migration was rehearsed/rolled back, applied, then verified again in a rolled-back transaction; DB-Scripts marks all three environments applied.

PROD data exposed a further dropdown case: separate values differing only in capitalisation/whitespace produced visually equal short references. `895362dda` (UAT/main; snapshot `20261118T130716Z`, bundle `index-DQksB0iM.js`) and PROD port `5180ed8ca` add stable numbered references for these cases and case-insensitive prefix checking. Original option values and records are preserved. The final 18-file targeted test run passes **87/87**. See [the QA report](banking-qa-20261118.md) for the live verification, source/release evidence and isolated test scope.

`ebb982619` / PROD `c4da74ce2` also correct the institute candidate CSV's row assembly with the existing matrix writer; the pre-existing expression spread joined text into characters. Real Export-button tests cover quoted names, filtering, empty values and header-only results. Latest UAT snapshot `20261118T131422Z`, bundle `index-NeiMhnMf.js`; `UAT`/`main` now point to `ebb982619`.

Post-deploy PROD verification: eight roles, 21 distinct screens, eight validated downloads (six XLSX, one CSV, one PDF); no outstanding live-smoke issues. The practice PDF's two pages are aligned, dashboard/usage exports retain distinct learner IDs and empty-sheet headers, case-only dropdowns are distinct, and the provider/budget page loads. TypeScript has its unchanged 19 baseline diagnostics. All eight synthetic identities and their consents, two students, four trainers and the owned college structure are removed; no real user's consent or data was used/reset. See the QA report and `/home/ubuntu/banking-checks/journeys/prod-release-20261118/summary.json`.

Test-only follow-up after the PROD tag: `UAT`/`main` at `34c89b0f4`, PROD source branch at `c0bb65173`. The export test now uses an anchored name matcher instead of Testing Library's unsupported `exact` option; both export tests pass again. The deployed application remains UAT `ebb982619`, PROD/tag `c4da74ce2`, with no runtime files different from the source follow-up.


## 2026-11-20 — OTP delivery reliability live on UAT and PROD v1.1.29

UAT is `a5529a8c1` (bundle `index-fx0K6rD_.js`, final snapshot `20261120T125609Z`);
GitHub main is `41e406bda`. PROD/tag `v1.1.29` is `7e561218b` on `release/prod-v1.1`, bundle `index-D1ogzLJm.js`,
backup `/data/backups/prod-20261120T130008Z`. The held student LMS and video gate work remain excluded.

- The request handler prepares a **pending** challenge, submits the message, records
  the provider receipt, and activates the code atomically. A failed replacement
  leaves the previous code valid until expiry. A late completion cannot supersede
  a newer code or reactivate a pending code after a successful login.
- Existing five-minute expiry, 30-second resend wait, five guesses per code and
  the account wrong-guess limit remain. New challenge issuance retains expired
  delivery metadata for 14 days; no OTP or full contact is logged.
- `auth_login_otp_challenges` adds `delivery_status`, `delivery_channel`,
  `delivery_accepted_at`, and `delivery_attempts` (provider ID, recipient domain,
  submission timestamp, duration and safe failure category). Existing OCI logs
  can be joined by message ID. Accepted means provider submission, not inbox delivery.
- After 30 seconds, **Send SMS instead** is available only when the auth identity
  has a confirmed phone matching the account's registered mobile. The server checks
  the prior challenge, role, identifier, expiry and cooldown. It never accepts a
  destination supplied by the browser. Existing email-failure/no-email SMS fallback
  is retained. Resending an SMS recovery code stays on SMS.
- The browser no longer silently retries a code request through another route
  after an error or timeout. Failed resends preserve the entered code and challenge.
- `MAIL_OTP_SERVICE_URL=http://172.17.0.1:15010/send-email` directs banking login
  mail to a separate `banking-otp-mail` container (Mail-Server `5930408`). Two workers
  with two threads each, OTP-only validation and a 10-second SMTP submission deadline
  isolate it from the shared relay's bulk traffic. Ordinary mail stays on port 5010.
  This does not change the shared platform's bulk senders or recipient mailbox limits.

Migration: `20261120130000_login_otp_delivery.sql`; DB-Scripts mirror:
`Banking Supabase to Postgres/20261120T124731Z__banking_login_otp_delivery.sql`.
The original issuer remains compatible for rollback; the new prepare/finalize RPCs
are service-role-only. Deploy through each VM's `auto_deploy.sh banking-otp-mail`,
then the regular banking deployment. Secrets remain in each environment's existing
files; the OTP relay copies the established credentials in memory and writes no secrets
into source or images. Previous function environment files have `.before-otp-20261120`
backups.

Validation: 42 focused application tests, 7 offline relay tests, 11 actual edge-handler
checks using local provider/database HTTP doubles, and 22 real-database checks per
environment inside rolled-back transactions. UAT student/trainer browser checks cover
cooldown, SMS switch/resend, failure preservation, mobile overflow and live unknown-account
handling. Email/SMS responses in the browser tests are mocked; no external messages
were sent and no existing user's account, consent or OTP was altered. Full TypeScript
checks add no diagnostics over the existing baseline. Evidence:
`/home/ubuntu/banking-checks/otp-release-20261120/`.

Final PROD verification passed: deployed function hashes match GitHub, the OTP-only
relay authenticates to SMTP, unauthenticated sends return 401, bulk requests return
400, and the original shared relay remains healthy. Student/trainer browser recovery
checks pass on both environments (provider responses mocked), with zero page errors
and no mobile horizontal overflow. Live unknown-account calls return the generic
response without issuing codes. All 22 SQL checks passed again on each live database
and were rolled back. No external email/SMS was sent by these checks.

**SMS enrollment limitation:** the read-only audit found zero auth identities with a
confirmed phone on UAT (136 auth users) and PROD (169 auth users) at release time.
Consequently the new user-selected SMS recovery control is hidden for existing
accounts until mobile verification is established. No phone was marked verified by
this release. The existing automatic SMS behavior for accounts without email or a
failed email submission is unchanged. A phone-verification/enrollment flow remains
needed to make user-selected SMS recovery available to these accounts.


## PROD v1.1.30 — Academic Curriculum and Fetch More YouTube (2026-11-22)

User-authorised GitHub push and PROD deploy completed from `release/prod-v1.1`, commit
`5bc68b2c0dada9a810392d59229b39e95a84304e`, tagged `v1.1.30`. This is a scoped promotion of the academic curriculum
source finder, dedicated reader, independent preparation/approval workflow, downloads, simulations and personal YouTube
fetching from UAT. It preserves the existing PROD holds on student LMS v2/designer and video watch-gate/AI-checker work.

Built on `130.210.28.66` with the existing PROD `.env` through `~/auto_deploy.sh banking release/prod-v1.1`.
Public bundle: `index-DumayiN-.js`; no DEV/UAT/hosted API URL in the bundle. Previous release `7e561218b` / `v1.1.29`.
Rollback snapshot: `/data/backups/prod-20261122T035809Z` (database dump, old app/source, dist, environment and functions).
Previous deploy script: `/opt/banking-sb/deploy-release-before-academic-20261122.sh`. No OTP relay or `/v2` service changes.

Six academic migrations (`20261121120000`, `20261121130000`, `20261121190000`, `20261121193000`, `20261121203000`,
`20261122023507`) passed both academic SQL suites and idempotent replay on a disposable production database copy before
application. DB-Scripts records PROD application. The official source-access RPC mirror records DEV pending because that
RPC was absent when checked; this release did not mutate DEV.

The 37 existing SRM syllabus PDFs were verified byte-for-byte against official Anna University sources before provenance
repair and historical validation backfill (74 SRM mappings plus one verified TCET mapping). This preserves existing
published-syllabus access under the new admission-batch gate. It imports no textbooks or topic material.

**Content scope:** v1.1.30 deployed the feature; the subsequent explicitly authorised v1.1.31 promotion below published
the approved SRM Python material and files. See [banking-college-curriculum-agent.md](banking-college-curriculum-agent.md)
for the current content counts, source rights and review provenance.

Validation: 127 feature/navigation tests and 54 additional simulation tests passed; one unchanged unrelated source-string
assertion expects pre-refactor ContentManager code. Live isolated Python QA verified fetch/save/reload, private retention,
real YouTube player, region/language controls, mobile width, access denial and simulation entry point. Final browser checks
had no JS errors or failed app calls. Four temporary accounts and all isolated fixture data were removed, and the rehearsal
database was dropped. Evidence: `/home/ubuntu/banking-checks/academic-prod-20261122/`.

## PROD v1.1.31 — SRM Python content, Semester 1 repairs and certificate editing (2026-11-22)

Release `703fa3de7bd94fdf453697d4d5bbb09bdd0ff0d5`, tag `v1.1.31`, was deployed before the journey fixes below.
The user explicitly authorised these three promotions. Student LMS redesign, the video-watch completion gate and
AI video checker remain excluded. No UAT merge, new schema, DEV deployment or `/v2` change was made.

- **SRM CS25C02 Python:** 49 approved topic packages and lesson PDFs, 147 questions, 49 frozen approved simulations,
  37 approved videos across 25 topics, and eight permitted supplementary learning sources. Original review actors,
  timestamps, rights evidence and citations were preserved; both actors already existed in PROD. All 57 copied PDFs
  match UAT bytes. The existing syllabus brings learner downloads to 58 PDFs. Rejected video candidates (74) remain
  unpublished audit records. The other 24 topics have approved no-video reasons and expose Fetch More YouTube.
- **Semester 1 outlines:** restored the 25 selected empty outlines and consolidated MBA MB25C01's 12 duplicated unit
  rows into six units. Exact course baseline guards, same syllabus/programme hashes and insert-only content IDs prevent
  an import from overwriting concurrent changes. All data changes committed together after a production-copy rehearsal.
- **Certificate editing:** `module-certificate-settings` now lets another trainer from the module owner's institute edit
  settings. Ownership by trainer ID or user ID is resolved server-side. Institute locks, cross-institute denial and
  ownerless admin-catalogue restrictions remain enforced. This is the only application code delta from v1.1.30.

Validation: 59 certificate tests passed. Live checks confirmed peer saves with the correct audit actor, other-institute
and student denial, admin-catalogue restrictions and lock enforcement. Enrolled student checks passed for all 49 topic
pages, 147 questions, 37 video embeds, 49 simulation links, every one of the 58 signed PDF downloads, quiz grading and
saved progress. The simulation player loads; no paid conversation was started. Final desktop/mobile browser checks
had no application JS errors, failed backend calls or horizontal overflow. All five temporary accounts, two QA
institutes, two QA modules, temporary memberships, consent and progress were removed; the rehearsal database was dropped.

Deployed via `~/auto_deploy.sh banking release/prod-v1.1` on `130.210.28.66`; built there using PROD `.env`. Runtime
function hashes match GitHub; public bundle remains `index-DumayiN-.js` and contains no DEV/UAT API hosts. Existing Edge
overlays and OTP relay were preserved. Runtime backup `/data/backups/prod-20261122T052441Z`; pre-import DB snapshot and
promotion/check logs `/data/backups/srm-content-20261122T051448Z`; previous deploy script
`/opt/banking-sb/deploy-release-before-srm-20261122.sh`. Evidence: `/home/ubuntu/banking-checks/srm-production-promotion-20261122/`.

## PROD v1.1.32 — candidate/faculty journey fixes (2026-11-22)

GitHub `release/prod-v1.1`, tag `v1.1.32`, and live PROD are at `9ffb360b59353c56ea8e4087253a1db007c8a48e`.
The user explicitly requested end-to-end PROD journey testing and fixes after authorising production deployment.

- Certificate form/API validation now covers persisted fields while disabled, rejects invalid planned minutes and keeps
  invalid fields editable. Reproduced invalid code/zero-duration HTTP 500s now return clear HTTP 400s. Same-institute
  peer editing and preview passed in the browser, with audit actor, ownerless catalogue and institute lock checks intact.
- Faculty topic-video discovery retains the subject in every query and requires subject evidence in returned metadata,
  matching the existing learner search. The Python Error messages test returned four Python videos after the fix.
- Restored the absent `pl/sim-persona-turn` gateway task and registered `pl/banking-simulation` for non-turn simulation
  calls. Gemini credit exhaustion was confirmed; these two tasks now use existing OpenAI routes through the PROD
  gateway. Normal and forced-fallback calls passed. Updated only the simulation row's `default_model` from physical
  Gemini to the registered task. The actual candidate reply, submission and scored debrief passed.

Validation: 127 targeted automated tests. Live candidate checks covered 49 topic pages, 147 questions, 37 approved
embeds, saved quiz/read progress, mobile layout, Fetch More, a complete simulation and all 58 signed PDFs (57 copied
objects hash-verified). Faculty checks covered upload, return/rebuild, preparation, independent HOD approval and
candidate delivery. All 25 repaired subject outlines and MBA's six distinct units still match the promotion. Seven test
identities, two institutes, two modules, the isolated course/packages/scenarios, attempts/progress and QA PDF were removed.

Built on `130.210.28.66` with the existing PROD environment using `~/auto_deploy.sh banking release/prod-v1.1`.
Bundle `index-D6lmR_sT.js`; live changed-function hashes match GitHub. Backup `/data/backups/prod-20261122T115733Z`;
previous deploy script `/data/backups/deploy-release-before-journeys-20261122.sh`. Gateway policy backups on
`140.245.25.134`: `~/pl-oks-cluster/api-ns/litellm/policy-backups/tasks-20261122T115305Z.json` (original 57-task
policy), `tasks-20261122T115453Z.json`, `tasks-20261122T115710Z.json`; final policy has 59 tasks. Simulation config
baseline: `/data/backups/simulation-route-before-journeys-20261122.txt`. Evidence:
`/home/ubuntu/banking-checks/prod-journeys-20261122/`. No schema change, UAT merge, `/v2` change or billing change.
Student LMS redesign, video-watch completion gate and AI video checker remain held.

## UAT — backport PROD journey fixes (2026-11-22)

GitHub `UAT` and the live UAT checkout are at `7be6da98d6d5b85537af149fb55a09629bf5c08d`, a scoped cherry-pick of
PROD `9ffb360b5`. Certificate persisted-field validation and editable error fields, plus subject-anchored faculty topic
video discovery, are now present in both environments. No new schema or unrelated branch changes were shipped.
The existing PROD student LMS/video-watch/AI-checker hold remains unchanged.

UAT's `pl/sim-persona-turn` task now uses gpt-5.4-mini → gpt-6-luna; registered and granted `pl/banking-simulation`
(gpt-6-luna → gpt-5.4-mini) and pointed the non-turn simulation row at it. Both tasks passed normal and forced fallback
checks with UAT's own service key. No provider credential or billing changes. See
[centralized LLM routing](centralized-llm-routing.md) for policies and rollback files.

127 targeted tests passed. Live browser checks covered candidate navigation, retained Fetch More results, full simulation
reply/submission/debrief, certificate error recovery/save/preview, institute-peer permissions, audit actor and access/lock
restrictions. Faculty discovery retained Python subject context; the independent HOD could review and return the draft.
All six temporary identities, two institutes/modules, the test course/package/scenario, attempts and progress were
removed after verification. Build ran on UAT with its own environment via
`~/auto_deploy.sh banking UAT`, preserving function overlays and function ACLs. Bundle `index-DlK7wPHB.js` contains the
UAT API origin and no DEV/hosted API origins. Snapshot `~/banking-sb/snapshots/20261122T121252Z`; evidence
`/home/ubuntu/banking-checks/uat-journeys-20261122/`. PROD remains `9ffb360b5` / `v1.1.32`.


## UAT + PROD v1.1.35 — institute roles and verified admin journeys (2026-11-22)

The [managed institute role rollout](banking-managed-roles.md) is live on both environments. GitHub/live UAT is
`dea9e01fd7d3ae299c11c69b6849c2ef48666542`; PROD `release/prod-v1.1` and tag `v1.1.35` are
`a392b569db2612e79be0301200262e5f3a4798cd`. The linked record lists every updated dropdown and its authorization mapping.

Registered colleges gain Faculty / Teacher, Institute Admin, HOD, Principal, Vice Principal, Dean and Director across
account creation, role reassignment and relevant filters. Corporate restrictions and college/department scope are enforced
server-side by a service-only atomic RPC. Live QA also fixed a large-roster UI stall, null-contact search crash, incorrect
admin OTP guidance, ambiguous admin-role RPC lookup, and the Agent activity reader/writer's nonexistent thread column.

137 targeted tests and 26 live checks per environment passed. Twenty temporary QA identities and six isolated
organizations across both environments were removed with their scoped records. Real SRM Python content remains checksum
identical. All 32 changed source files and five runtime files match the committed release; role-function ACLs and bundle
origins passed verification. Existing unrelated TypeScript/broader-test baseline failures are documented in the role record.

UAT bundle `index-COe2Ai_t.js`, snapshot `~/banking-sb/snapshots/20261122T150131Z`; PROD bundle `index-Bmd99pUW.js`,
backup `/data/backups/prod-20261122T150405Z`. Built on each VM with its own environment via `auto_deploy.sh`.
Student LMS redesign, video-watch completion gate and AI video checker remain held; `/v2`, DEV and the gateway policies
were not changed. Evidence: `/home/ubuntu/banking-checks/managed-roles-release-20261122/`.

## 2026-11-23 — Admin registered-email recovery fixed on UAT and PROD v1.1.36

UAT `801a212d5` and PROD/tag `v1.1.36` `77000f2ff` repair the reported admin recovery flow. A mobile-backed admin's registered email now remains a valid recovery destination, and a legacy trainer sharing that email no longer hides the admin. Wrong-password sign-in still returns generic 401; rate limits and service failures have separate handling.

Live testing found two further wiring defects: GoTrue generated `/verify` links that opened certificate verification, and platform privacy consent could cover the password form. Reset emails now use the environment's `/sb/auth/v1/verify` endpoint; recovery is accessible before consent, which remains required for dashboard access. Saving through the existing protected reset API preserves the admin password across later OTP login, ends the recovery session and returns to Admin Login. The dedicated fallback now accepts Super Admin callers.

Both deployments used `auto_deploy.sh` and built on the target VM. UAT snapshot `20261123T044514Z`; PROD backup `/data/backups/prod-20261123T044733Z`. No migrations or real-account password changes were required; existing production holds remain excluded. See [current recovery behavior, test evidence and limits](banking-admin-password-recovery.md).

## 2026-11-23 — Create User address validation fixed on UAT and PROD v1.1.37

UAT `dbd87d775` and PROD `922eb199f` / tag `v1.1.37` remove the obsolete 100-character profile-location check that silently disabled Create User for Swaminarayan University's 110-character saved address. Full addresses remain intact through creation and editing. Disabled Create User now has an explicit explanation, and invalid entered fields show live messages. The shared correction also applies to Edit User and My Profile.

76 targeted tests pass in both release trees; eight UAT and seven PROD live checks cover actual Dean creation, institute appointment/teacher-trainer roles, profile editing, validation recovery and fixture cleanup. Three changed source files and four unchanged login/recovery runtime files match the GitHub release; public bundles use their own environment API. Both builds ran on their VM through `auto_deploy.sh`; PROD had no database migration or function restart. See [managed roles and current verification](banking-managed-roles.md). Evidence: `/home/ubuntu/banking-checks/create-user-validation-20261123/`.

## 2026-11-26 — Coordinator Review: candidate search by email (DEV + UAT + PROD v1.1.53)

Trainer/admin **Coordinator Review → Candidate Review** (`src/components/shared/CoordinatorReview.tsx`, trainer URL `/journey/trainer?tab=coordinator-review`).
- **Search now runs on the server.** Typing (350 ms debounce) re-queries `students` (`status = active`) with a PostgREST `or(... ilike *term*)` over `name`, `email`, `learner_code` (UAT; DEV branch has no `learner_code` column use yet), `college`, `department`, ordered by name, max 500 rows. Before, the page loaded only the first 500 active students and filtered them in the browser — with 1,800–2,300 active students, anyone past row 500 could never be found, and email was not searchable on DEV/PROD at all.
- PostgREST filter characters (`, ( ) * % \ : "`) are stripped from the term so it can't break the `or()` filter; a sequence guard drops results of an older search that come back after a newer one.
- The Candidate cell shows the learner reference and email under the name (deduplicated). The table still shows at most 100 rows.
- Commits: DEV `Development` `80afa9948`; UAT `UAT` `7d9445bff` (cherry-pick, merged with UAT-only `cb7d0711b` learner reference + export lines). UAT snapshot `20261126T103249Z`, bundle `index-CwcmwRTz.js`. **PROD 2026-11-26 11:07Z:** `release/prod-v1.1` `5f56865a3` (tag `v1.1.53`, cherry-pick of UAT `7d9445bff` on `756d6eed6`; file byte-identical to UAT), frontend only, no migration. Staged `/opt/banking/staged-coord-search-5f56865a3` (`publish.sh`: preflight live commit/.env/no foreign hosts/shared assets identical → backup → add assets, swap `index.html` → verify → auto-restore on failure); bundle `index-DGuRJsz1.js`; rollback `/data/backups/prod-coord-search-20261126T110729Z`. PROD has 2,313 active students (old search reached only the first 500). Verified on lms.pluginlive.com as trainer Jershini: email of a student past row 1,500 and learner code `PL-STU-001366` → exactly 1 matching row each, 0 API errors, 0 page errors.
- Check: `ENV=dev|uat|prod [PH='<placeholder>'] node ~/banking-checks/coordsearch.cjs <trainer-uid> <term>` — read-only (writes blocked), sets the value through the UAT privacy-consent modal, PASS only if every row contains the term. UAT/PROD placeholder is `Search name, email, learner code…`, DEV `Search name, email, institute…`. Passed 11-26 on UAT (email past row 500, `PL-STU-001599`, `RGCMSFIN2026021`) and DEV.

## Candidate UIDs and batch IDs in Admin and Trainer onboarding

On 27 November 2026, the LMS added two optional roster identifiers to manual candidate creation and bulk upload.

| Journey | Add one candidate | Upload candidates |
| --- | --- | --- |
| Admin Journey → Users | **Add User** | **Bulk upload candidates**, with an Excel template and support for XLSX, XLS and CSV |
| Trainer Journey → User Management → Manage Candidates | **Add Candidate** | **Bulk Upload Students (Candidates)**, with a downloadable CSV template |
| Admin Dashboard → User Management | **All Users** → **Create User** with role **Candidate** | **Create / Bulk** |

**Candidate UID** is the existing `students.learner_code` used by the learner and certificates. A roster may supply its own UID, including one with leading zeros. Leaving it blank assigns the next LMS learner code. The database enforces uniqueness across Admin and Trainer submissions. The `PL-STU-` numeric sequence is reserved for LMS-generated codes.

**Batch ID** is stored in `students.metadata.batch_id`. Use the same ID on new rows to add them to an existing intake. Within an upload, all rows with an empty Batch ID share one generated ID, including rows processed in later chunks. A manual addition with an empty Batch ID starts a new batch. The LMS trims supplied IDs and stores them in uppercase. Display and search use these same IDs in both journeys. Earlier learners retain their existing UIDs and batch history.

Trainer CSV schema v4 adds optional `batch_id` and `candidate_uid` columns. Earlier files can still be imported. Admin Excel uses **Batch ID** and **Candidate UID**. Trainer-created candidates keep their trainer and institute mapping. Sharing a batch label grants no roster access.

UAT commit `ceb6eea2c`. PROD release [v1.1.62](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.62) at `b52c4593d`. The release updates the website and the existing `bulk-create-users`, `trainer-bulk-import` and `trainer-csv-schema` functions. It uses the existing student table and unique learner-code index.

Signed-in browser checks on UAT and PROD created students through all four journey actions and verified the saved identifiers, trainer and institute ownership, and roster search. Both template downloads worked. The checks covered leading zeros, automatic IDs, a shared batch within each file and duplicate UID rejection. Temporary users, students and import jobs were removed. A final count found 2,290 distinct learner codes for 2,290 UAT students and 2,324 for 2,324 PROD students. UAT snapshot `20261127T124258Z`. PROD rollback snapshot `/data/backups/prod-student-batch-20261127T124749Z`.

## Student academic IDs and parent contact in My Profile

College students can edit their ABC ID, APAAR ID, guardian contact details and WhatsApp/SMS alert preference under **My Profile → IDs & parent**. The sidebar profile and the profile inside the student journey use the same form and the same saved record. Robo Faculty opens the semester course list. Bookmarks to the former tab at `/my-courses?area=profile`, including links with `robo=1`, open `/profile#ids-parent`.

The form resolves the signed-in student's college record through `student_record_header` and saves to `student_academic_profiles`. Accounts without a college student record do not see the form. IDs must have 12 digits when entered. Parent alerts require a valid mobile number and the student's opt-in.

UAT received this change on 28 November 2026 at revision `96627c952`, with rollback snapshot `20261128T153709Z`. A browser test using fixture data covered the sidebar profile, the student journey profile and the old bookmark on a mobile viewport. A synthetic college student also saved and reopened IDs and guardian details on the UAT database, then opted out of alerts. The test transaction rolled back. [GitHub change](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/96627c952d3884b178d81c2cf7b45f65de67d697)

Production v1.1.67 went live at 15:50 UTC on 28 November 2026 at commit `8a3705ab1`. The same browser test passed against the deployed frontend. Signed-out profile links opened sign-in, and a read-only database check confirmed the academic profile columns, row-level security policies and authenticated access. The release changed the frontend only. The production rollback snapshot is `/data/backups/prod-ids-parent-20261128T155011Z`. [GitHub release v1.1.67](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.67)

## Generate Topics with AI: valid partial batches stay reviewable (UAT + PROD, 2026-12-01)

Trainer Journey → Curriculum Setup → Modules and Admin → Modules both call
`generate-topics`. A 120-minute module now requests four full lessons (the bounded range is
three to four, based on module duration), rather than always requesting five. Each lesson remains
source-grounded, contains the existing case-study structure, and is saved only through the normal
human review/publish flow.

Previously, the provider could return four complete, grounded lessons after reaching its output
limit, but the function required exactly five and returned HTTP 422. The function now permits one
or more grounded results (`minItems: 1`) and returns HTTP 200 with `requires_review: true`,
`partial: true`, `requested_count`, `generated_count`, and a review notice. It still returns 422
for empty, duplicate, off-topic, or otherwise ungrounded results; it never fills a batch with
placeholder topics. The module description is labelled as required and explains that it must carry
the concepts, outcomes, and domain boundaries used as evidence.

The server-audio path uses a CSP-safe `blob:` URL rather than a `data:audio` URL, and cancelling a
playback settles its promise so a normal pause does not surface an unhandled `AbortError`. The
browser-extension `content-all.js` slow-message warning is outside the LMS bundle.

UAT is live at GitHub commit `4f0556782b0695ed08ed58b80451e58e8fa2e513`, snapshot
`~/banking-sb/snapshots/20261201T112412Z`, bundle `index-DKJQF_6A.js`. The deployed edge runtime
contains the partial-batch guard and the public bundle contains the required-description guidance.
Focused regression coverage: 25 tests for batch sizing, grounding rejection, partial-return
handling, CSP-safe audio URLs, and interrupted playback.

PROD is release [`v1.1.74`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.74),
commit `24dc9f46a1002faf8332fdb076eb951c8f1fcebe`, bundle `index-Dw98_rUW.js`; rollback snapshot
`/data/backups/prod-topic-generation-422-20261201T113332Z`. The release contains only the seven
topic-generation and regression-test files, no migration and none of the held student-LMS or
video-watch code. The live function source, entry bundle, environment-origin audit and anonymous
authentication gate were checked after activation.

## Trainer topic generation for a broad module description (1 December 2026)

A 120-minute finance module produced three drafts, including lessons on GDP and RBI policy. The checker compared each lesson with the first 24 keywords from the broad brief and rejected the batch with HTTP 422. When a lesson has little overlap with those keywords, the checker now looks for its concepts in the full module description and any readable curriculum supplied with the request. A focused lesson with supporting evidence can reach the trainer as an editable draft. The review notice identifies lessons needing a closer look before publication. Duplicate titles, missing learning outcomes and lessons with no supporting evidence still block generation.

| Environment | GitHub revision | Live entry bundle | Rollback snapshot |
| --- | --- | --- | --- |
| UAT | [`89fc113bc`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/89fc113bcce0e8f2974cdb3005b6d22369a025a5) | `index-mldkBSTi.js` | `~/banking-sb/snapshots/20261201T124637Z` |
| PROD | [`v1.1.76`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.76) at `b0b3b7e8b` | `index-4V_6lYV2.js` | `/data/backups/prod-focused-topic-review-20261201T125349Z` |

The 29 focused tests passed. An isolated replay used the original three drafts as the provider response against the installed function on each VM. Both handlers returned HTTP 200 with all three marked for review and returned HTTP 422 for unrelated and duplicate examples. A separate authenticated UAT request to the live AI provider generated a lesson on real and nominal GDP. Both environments served the expected trainer Modules and Module Groups pages and required sign-in at the generation endpoint.

A signed-in Chromium test entered the original 120-minute brief on the UAT Trainer Journey and clicked **Generate Topics with AI**. The live request returned HTTP 200 and displayed four editable topics. The test stopped before saving. Chromium reported zero page errors and zero audio CSP or interrupted-playback warnings on the signed-in UAT routes and the production trainer sign-in pages.

## Trainer module review and edit dialogs (V1.1.148)

In **Trainer Portal → Modules**, **Generate Topics** opens a review panel when the topics arrive. Keyboard focus moves to the review heading, even if the trainer has tabbed to **Unpublish** while waiting. Tab stays in the panel. Closing it returns focus to the control the trainer was using. Each response shows its own topics and selection count. A save from an earlier response leaves a newer review open.

**Edit module** focuses the title field. Saving or cancelling returns focus to the edit button for that module, including after a rename.

On UAT, Chromium passed three checks against the deployed frontend using simulated trainer records and topic responses. These covered the delayed response, overlapping generation and save requests, and editing a module. The UAT snapshot is `~/banking-sb/snapshots/20261216T192227Z`. [UAT release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/61b2206f1f7e3667ecab192b90a2b50181fc6e7b)

PROD serves V1.1.148 from `release/prod-v1.1.148` at `3fcf5c928`. The fix was built on the dedicated LMS v1 host from its active V1.1.146 release. The public entry `index-6Y0tf7ok.js` and the feature assets matched the staged hashes. The same three Chromium checks passed against the public PROD frontend. The rollback snapshot is `/data/backups/prod-v1148-20261216T192644Z`. [PROD release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.148)

## Trainer Module & Assessment Mapping (V1.1.147)

On UAT, open **Trainer Portal → Assignments → Module & Assessment Mapping**. **Manage Candidates → Assign modules & assessments** opens the same workspace. On the **Modules** tab, find a published module, choose **Assign to candidates**, select learners and, optionally, set a due date. On the **Assessments** tab, choose a trainer-owned assessment and use **Manage candidates**. **Assign a module group** opens the group assignment screen. The existing assessment mapping link opens the Assessments tab.

Modules and assessments use their existing independent menu permissions. The server checks the trainer’s approved status, module access and candidate roster for each module assignment. Trainers can select learners they onboarded, manage directly or manage through their institute. Invited learners receive their pending module when their student record links to their login. Assigning again preserves another trainer’s due date. Both supported module catalogues keep their native foreign keys for direct assignments.

UAT commit `3435fffa7` was built on the UAT host. With disposable accounts, a trainer used both tabs to assign a module and an assessment. The candidate saw both titles on the corresponding screens. The invitation retained the module and its due date when linked to a login. All fixtures were removed. The release passed 62 focused tests and the migration completed twice on a local schema-only copy of the production database. [UAT mapping screen](https://banking.uat.pluginlive.com/journey/trainer?tab=module-mapping)

The mapping release was staged at `345de4993` against V1.1.146. Its database migration is still pending on PROD. After V1.1.148 went live, the V1.1.147 activation script detected that its base had changed. The next mapping release must include the deployed focus fix and be restaged against the current PROD release. [Staged mapping release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.147) · [Database migration](https://github.com/PluginLive-Technologies/DB-Scripts/blob/39717a4e87f51727a8bcf7b8dfb70711f4283ebf/Banking%20LMS%20Corporate%20Candidate/20261216T153827Z__trainer_candidate_module_mapping.sql)

## Trainer Module Groups save and student visibility (1 December 2026)

The trainer editor used to count saved links to deleted modules without showing them. In the reported TNS group, four visible modules and two deleted links produced a six-ID save request and HTTP 400. Version 1.1.78 exposed these entries so a trainer could deselect them and displayed validation errors inside the dialog. Version 1.1.79 checks the catalog and omits confirmed deletions on save. Editing a group moves keyboard focus to its name and returns focus to the Edit button when the dialog closes. The release also corrects AI Auto-Group's module-ID format and suppresses stale profile reads during logout.

The catalog repair removes a group link when neither module catalog contains its ID. When a module exists in both catalogs, the link lasts until its final catalog entry is removed. Unlinking a module also updates its current group in both catalogs. Learner assignments are stored separately. [Reviewed repair SQL](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/ef25680dd236160028ec6a72cc52ced56060917b/supabase/migrations/20261201141800_module_group_catalog_membership.sql)

UAT first received the editor and database repair at `6f8205184`, with rollback snapshot `~/banking-sb/snapshots/20261201T145711Z`. Both cleanup triggers are installed. An authenticated browser test created a private group for three test learners, retired its two modules, selected four replacements, saved and reopened the group. Create and Update both returned HTTP 200. All three learners saw all four modules in their own accounts. Dialog focus and logout passed, with zero page errors or failed API requests. The temporary accounts and catalog records were removed.


The first production check also found that the learner page requested every group assignment before matching the student. With roughly 4,700 assignments, the initial learner test exceeded 22 seconds. The learner now requests direct assignments by both the student record ID and the sign-in ID, plus shared cohort and institute rows. Shared and direct reads are paginated. Existing audience matching and database access controls still apply.

| Environment | Final GitHub release | Live entry bundle | Rollback snapshot for the learner query |
| --- | --- | --- | --- |
| UAT | [339f55ed4](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/339f55ed43f10dd81268a28f9610959379b0bfc8) | `index-BTkDPmKg.js` | `~/banking-sb/snapshots/20261201T151632Z` |
| PROD | [v1.1.78](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.78) at `f356d945c` | `index-Cw98KBNc.js` | `/data/backups/prod-learner-group-reads-20261201T151919Z` |

Production first received the editor and Auto-Group edge function in [v1.1.77](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.77). Its rollback snapshot is `/data/backups/prod-trainer-group-save-20261201T150803Z`. The final build passed 142 focused tests across 23 suites. UAT type-checking reports the same 26 diagnostics as the prior revision.

**Production database status on 1 December.** At 15:20 UTC, four links referenced deleted modules across the database. Two belonged to the trainer-owned **TNS - Curriculum** group. By the v1.1.79 release, that group contained four current modules and three learner assignments. The editor now checks saved membership in both catalogs before an update, including when database cleanup triggers are absent.

The operator can run `/opt/banking/staged-trainer-group-save-ef25680dd/apply-catalog-repair.sh` on the Banking PROD VM. The script checks the release branch and SQL checksum, takes a fresh database backup, applies just this migration in one transaction and verifies two triggers and zero dangling links. Running it with `--check` reports the current state. A pre-release database backup is also available at `/data/backups/prod-group-db-before-20261201T1501Z/banking_prod.dump`.

The final authenticated browser run passed on UAT and PROD. Each QA trainer created a group, removed two test modules from the catalog, saved four replacements for three learners and reopened the group. Each learner signed in separately and saw all four titles. The learner page took 1.4–1.5 seconds on UAT and 1.4–1.9 seconds on PROD in this run. The slowest assignment request took 98 ms on UAT and 172 ms on PROD. All saves returned HTTP 200. Keyboard focus, logout and both browser runs passed with zero page errors or failed API responses. All temporary accounts, groups and catalog records were removed.


### Trainer module groups and embedded video, v1.1.79 (1 December 2026)

Editing an existing group checks its saved module IDs in both the legacy and admin catalogs. The signed-in editor can retain a valid draft or legacy entry outside the published picker. A status message counts deleted entries, and **Update** omits them. If every item has been removed, the trainer selects a current module before saving. If a catalog read fails, the dialog reports the error and keeps the selections. Adding new modules checks the caller's current access. The existing save RPC validates the write and learner assignments. The editor uses the authenticated, read-only `module-group-catalog` function, which checks the caller's permission for the group before looking up saved IDs. This release requires no database migration.

The module video player loads its YouTube embed with the current LMS origin, waits for the frame to load before connecting the API and waits for player readiness before enabling playback. The nginx report-only policy allows the YouTube iframe API and widget script paths. Media sources remain same-origin, blob and HTTPS. Recording playback and Robo Board narration handle cancellation during navigation and report genuine playback failures.

Opening an assigned module from a learner's group also scopes full topic reads to the selected module UUID and its linked legacy IDs. The module list retains its existing summary and access filtering. Static numeric modules use their bundled content.

The first build for this release reached UAT at `af796b55f` and PROD at `f1aa0e6e3`. The pre-release rollback snapshots, including the prior nginx header snippet, are `~/banking-sb/snapshots/20261201T160140Z` on UAT and `/data/backups/prod-module-catalog-youtube-20261201T160611Z` on PROD.


| Environment | Final revision | Live entry bundle | Rollback snapshot for the module detail change |
| --- | --- | --- | --- |
| UAT | [e2c59b5b9](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/e2c59b5b99e20c296bee086746adc36513b85360) | `index-DE3aYeDU.js` | `~/banking-sb/snapshots/20261201T161637Z` |
| PROD | [v1.1.79](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.79) at `7427cbf81` | `index-CIEfwMFY.js` | `/data/backups/prod-learner-module-detail-20261201T161900Z` |

The release passed 315 focused tests across 45 suites. The UAT type check reported the same 26 diagnostics as the previous release. A read-only production check confirmed four current module links and three learner assignments on **TNS - Curriculum**.

Authenticated browser verification covered group creation, editing, reopening, learner visibility, Create Assessment and logout on both environments. Each trainer saved four current modules for three private learners with HTTP 200. Both environments were also tested with two saved links to deleted modules. Neither required manual deselection. All three learners saw the four assigned titles. In the final PROD run, opening the module and selecting Videos took 23.2 seconds versus 39.7 seconds before scoping the detail reads. Both full-topic requests in the final browser trace included the selected module ID. In a repeat run, those two requests took 15 and 33 ms and the learner could see the module detail after 4.4 seconds.

Both YouTube API scripts returned HTTP 200 and the real embed reached ready with the correct LMS origin on both hosts. YouTube returned `LOGIN_REQUIRED` with a bot-verification prompt in the automated browsers, so full YouTube streaming was unverified. The tested routes logged zero broken LMS API requests, YouTube origin warnings, top-page media CSP violations or unhandled playback errors. The reported silent data-URI WAV was absent from the deployed LMS code and the clean browser trace. The submitting script in the original Edge session is unconfirmed. The test accounts, groups, topics and modules were removed from both environments after verification.

### Project creation, assignments and review

In Trainer Journey or Admin Journey, open **Projects → Create & assign project**. Start with a project guide or a custom brief. Enter the theme, scope, deliverables and milestones, add an optional due date, then select candidates individually or by institute. Trainers select from their roster. Admins can designate a reviewing trainer. Each learner appears in the staff tracker immediately at 0%.

In Student Journey, open **Projects** or the assignment notification. Each project keeps its own checklist, uploads, submission and review history. A student can return to a saved milestone, upload a deliverable and submit it for review. Staff can download the original file, return the work with feedback or approve it with a score. The milestone percentage and the assessment score are displayed separately.

The authenticated `project-workspace` Edge Function uses the existing project, feedback, notification and private file storage tables. Each workflow write checks the caller's role and assignment. Retrying the same publish request creates one assignment per recipient. Imported learners can receive the assignment notification when they link their sign-in. Self-directed project guides remain available. This release requires no database migration.

On 3 December 2026, authenticated Chromium tests on UAT covered both staff roles publishing, the learner opening the notification, 50% progress surviving reload, submitting a private file, reviewer download, a revision and approval at 84/100. A second project and a second learner each retained their own 0% progress. The tests logged zero browser errors or failed project requests. All four temporary accounts, their assignments and files were removed. The 35 focused automated tests passed on both release trees.

UAT serves `f8dc78e40` and bundle `index-DHUDaOPC.js`. The application changes were introduced in `5a7a5675f`. The final commit isolates a fallback test from the environment settings. The snapshot before the feature went live is `~/banking-sb/snapshots/20261203T135939Z`. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/f8dc78e40e70f10d5eee70c6e7910851819fb0fc)

The production candidate is `d06a888f6`, based on live release `v1.1.80` (`1e9547122`). The production VM built the candidate using its own environment. The isolated stage at `/opt/banking/staged-project-workflow-d06a888f6` passed `deploy-release.py --ready` with bundle `index-OP5lvKN5.js`. The OCI v2 workflow at `bc70375` has no Banking LMS v1 service. Production activated Projects in v1.1.83 after integrating the candidate with v1.1.82. [Production candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/release/project-workflow-20261203) · [OCI release workflow](https://github.com/PluginLive-Technologies/pl-oci-v2-infra/blob/bc70375d1957e6bd698e4de823b02569fc65f226/.github/workflows/v2-release.yml)

## Learner QA batch, 4 December 2026 (UAT `24d337a74`; PROD `v1.1.83`)

Current behaviour on UAT after this batch:

- **Interview Coach** (`/interview-coach`): the start screen lists the student's last 10 sessions ("Your past sessions") with **Continue**. Sessions are `coach_sessions` rows whose topic is `<role> - <type> interview`; messages are `chat_history` rows with `module_context = interview-coach-<session id>`. The opening question isn't stored, so it is rebuilt from the topic; score badges are re-read from the coach replies (`Clarity: X/10 …`).
- **Knowledge Hub** (`/knowledge`): every question + answer is saved to `chat_history` with `module_context = knowledge-hub-<conversation uuid>` (no `coach_sessions` row, so AI Coach lists stay clean). The start screen shows "Your past conversations" (last 10, grouped from the latest 300 messages) with **Continue**. Conversations before 4 Dec were never saved.
- **AI Coach**: voice is **off** by default (`localStorage ai-coach-voice = on` only after the student turns it on); the speaker icon on a reply always plays that reply. Quiz cards mark the picked option with a filled dot and keep answers/checked state per quiz in `localStorage ai-coach-quiz:<user>:<hash of reply>`. The chat name (`coach_sessions.topic`) is the first question and is no longer overwritten by later messages (21 older UAT chats still carry a later message as name). Video Learning (`_shared/coach-video-query.ts`): a message that is only a language name ("TAMIL", "தமிழ்", "hindi videos") sets the video language instead of the topic; topic = typed request → the chat's first question → selected module → first assigned module; non-English searches run 2 queries in that language (`relevanceLanguage`) + 1 English beginner query.
- **Quiz Practice** (`/quiz`): `quiz_attempts.answers` items now carry `question`, `options`, `correct`, `explanation` alongside `question_index`/`answer_index`; "Your quizzes in …" rows have **View answers** to review a past quiz. Older attempts only show the score.
- **AI Virtual Video Interview** (`/practice/interview`): Previous / Next / Submit / question list are disabled while recording ("Press Stop to save this answer…"); during the interview the page renders in a focused frame (logo + "Leave interview" with confirm, no sidebar or AI assistant) and warns on refresh/close; answered questions show **Re-record answer**; fullscreen is requested before the recording-consent save (browsers refused it after the await). Grading: `ai-interview` has its own provider deadline of **120 s** in `_shared/llm.ts` (a 5-question report takes 60–80 s; at the 45 s default it was aborted and students saw "Edge Function returned a non-2xx"). If the AI still returns no report, the function returns **503** "AI grading is taking longer than usual … press Submit for AI grading again", and the page shows that message.
- **Module stepper** (`ModuleDetailView`): Simulation / Robo Play status is preloaded from one `sim-attempt list` call (`useModuleStepPreload.ts`, same topic rule as the panels), and the topic quiz status from its saved result, so boxes no longer change only after being clicked. On the last topic the final button is **Complete "<first open topic>" to finish** while any other topic's content is incomplete; **Finish module** appears only when all topics are complete.

Known gaps: the Quiz step's pass flag is module-wide (passing on one topic shows Complete on others); topic-quiz and AI Coach quiz answers are same-browser only.

## Coding Challenges run and grade on PluginLive's code runner (UAT `541b8f07e`, 4 December 2026)

Replaces the "Blocked on UAT: JDOODLE unset" note above. `execute-code` (Run) and `grade-coding-challenge` (submit) now call
the platform `code-runner` service first (`_shared/codeRunner.ts`, `POST {CODE_RUNNER_URL}/execute` with header
`x-code-runner-key`), and only fall back to JDoodle where `JDOODLE_CLIENT_ID/SECRET` exist. Runner languages: Python
(`python3`), JavaScript, TypeScript, Java, C, C++, R; other catalogue languages return "can't be graded yet". A program counts
as passing a test only with exit code 0 and stdout equal to the expected output (trailing whitespace ignored). Saved rows carry
`result.executor = "pluginlive-code-runner"`. Run no longer shows AI-guessed output for runner languages (the AI fallback stays
only when no executor is configured).

Config (UAT): `CODE_RUNNER_URL=http://172.17.0.1:9090` and `CODE_RUNNER_KEY` (same key as student-node) in
`~/banking-sb/functions-secrets.env`; the functions container must be **recreated** (`docker compose up -d --no-deps functions`)
— `deploy.sh` only restarts it, which does not reload `env_file`. LMS v1 PROD uses its own runner at `http://lms-code-runner:9090` as of v1.1.83. DEV configuration remains pending.

Behaviour to know: a later wrong submission overwrites an earlier solve (upsert on `student_id,challenge_id`).

## Assessment grading and late video answers (4 December 2026)

On 2 December, the final video response for PROD attempt `9ffd6fa2…` arrived 1.5 seconds after submission. The grader had read 38 responses and the database now held 39. PostgREST repeatedly retried the same stale request because the finalizer raised SQLSTATE `40001`. The request retried about 108 times per second until the connection was closed on 4 December. The reported attempt still had 39 responses and a pending grade after deployment that day. Historical attempts require a separate regrade.

- The LMS v1 assessment page registers a video answer when the recorder starts. Submitting stops the recorder and waits for the upload, signed media link and response row to save. It also waits for other answer writes. After 30 seconds with a save outstanding, the attempt stays open and the student can submit again. A retry can reuse the recording if the upload failed. When the assessment timer has expired, answers are locked and submission can be retried from any question.
- The migration `20261204120000_grading_conflict_no_retry.sql` changes application conflicts in `coach_finalize_assessment_v1`, `coach_finalize_source_v1` and `claim_learning_reuse_v1` to SQLSTATE `PT409`. PostgREST returns HTTP 409. The grading edge function reads the latest attempt, questions and responses and makes at most one more grading pass. A second conflict returns 409 and leaves the attempt pending. The learning-reuse caller also handles `PT409`.
- The first database and edge fix shipped to DEV in `882d8384e` and UAT in `a2f4faa3d`. The release below adds the video-save ordering and retry handling on UAT and promotes the combined fixes to PROD.

| Environment | GitHub revision | Served assessment bundle | Rollback snapshot |
| --- | --- | --- | --- |
| UAT | [9ba58baed](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/9ba58baedb8b5526b5efda091086512aa2042565) | `TakeAssessment-BJbA2-qh.js` | `~/banking-sb/snapshots/20261204T124215Z` |
| PROD | [v1.1.82](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.82) at `d1d3df4ed` | `TakeAssessment-BrfVz7CJ.js` | `/data/backups/prod-grading-save-20261204T124505Z` |

Both live grading APIs returned HTTP 409 with `PT409` for stale questions and stale responses. Each database awarded 1/1 for a matching test response in a transaction that was rolled back. The finalizer retained its service-only execution grants. Chromium ran the deployed UAT and PROD student pages with a synthetic recording and simulated storage and grading requests. Holding the upload past 30 seconds kept the attempt open. After retry, the response save preceded completion and grading in each environment. The earlier DEV and UAT integration check in `~/banking-checks/grading-loop/e2e.sh` also exercised the grader reading a late answer on its second pass.

## Learner fixes batch 3 (UAT `ac9a4e91d`, 4 December 2026; see v1.1.83 above for PROD activation)

- **AI Tools → Image Generation**: the Output box renders the returned data URL / https image with a **Download image** link; the "model does not support image output" text appears only when no image comes back. (`generate-image` itself already returned PNGs via the gateway task `pl/robo-faculty-image`.)
- **Prompt Engineering Lab** (Tech → Prompts, UAT and PROD): opening a lesson saves `ai_practice_sessions` (mode `prompt`, subject `lesson:<id>`); "Score My Prompt" on a challenge saves subject `challenge:<id>` with the overall score and the three sub-scores. The lab shows "Your progress" (lessons opened, challenges scored) and best score per challenge. Migration `20261204122034_ai_practice_prompt_mode` adds `prompt` to `ai_practice_sessions_mode_check`; Practice History excludes mode `prompt`. Not counted in the Tech Journey "Overall Progress" (modules/topics only).
- **RAG Study Sandbox**: PDFs are read with pdf.js (`extractPdfText`, first 50 pages) instead of raw-byte scraping that fed PDF metadata/binary into chunks. Image-only PDFs get "A scanned (image-only) PDF has no text…". RAG documents are still not persisted on UAT (`VITE_RAG_DOCUMENT_PERSISTENCE_ENABLED` off).
- **Upload Video → MCQs** (Tech → Upload Video, UAT and PROD): `VITE_VIDEO_LESSON_PERSISTENCE_ENABLED="true"` (was a browser-only demo that cloned a sample "Existing Tech Lesson" with one loop question). Uploads go to the existing public `video-lessons` bucket under `<auth uid>/…` (code used to name a non-existent `lesson-videos` bucket). `generate-uploaded-video-mcqs` takes the lesson owner from the signed-in caller and returns 403 "You can only regenerate your own lessons" for anyone else's `lessonId` (admins/internal excepted). Migration `20261204122732_video_lessons_student_access` adds: students read `video_lesson_questions` of their own lessons; insert/delete own folder in `video-lessons`.
- Ops note: `deploy.sh` snapshots include `banking_uat.dump` (`~/banking-sb/snapshots/<ts>/`); single-table restores work with `pg_restore -a -t <table>` into a temp table.

## Modules → Content: Read and Board reader (UAT `287e3f60a`; PROD `v1.1.85` `a6e47627f`, 4 December 2026)

Candidate Journey → Curriculum & Modules → Modules → Content can show Aividya-style **Read** and **Board** views with one
language selector (14 Indian languages + English (India), default English) shared with AI Coach.

- **Off by default.** `app_settings.module_topic_board_mode` unset/`off` = Classic reader for everyone (state on UAT and PROD
  after release). Admin → Modules → Modules & Topics → **Candidate topic reader**: `topic:<uuid>` = one-topic pilot, `all` =
  every topic. The edge function checks the setting on every request; open screens re-check every 30 s. Roll back by
  choosing **Classic reader** (or `update app_settings set value='off' where key='module_topic_board_mode'`); boards,
  translations, audio and learner progress are kept.
- **Reuse / cost.** Edge function `module-topic-board` (actions `status|part|audio`). The board is built from the published
  topic text with no LLM call; translation (LiteLLM) and narration (`elevenlabs-tts`, `voice_profile: academic`,
  `storage_reference: true`) run once per topic source revision + part + language and are stored in `ai_content_bank`
  (`kind='module_topic_board'`, service-role only) and the private `tts-cache` bucket. Leases in
  `module_reader_claim_v1/finish_v1` make concurrent learners share one generation. Editing a topic creates a new revision.
- **Access.** `module_reader_source_v1` (authenticated) checks mode, publication, topic→module link and the learner's
  `user_module_access` grant; unassigned users get `enabled:false` / 403.
- **Narration timeout.** Live Robo speech keeps the 12 s provider limit (`TTS_PROVIDER_TIMEOUT_MS`); cached narration passes
  `timeoutMs = 30 s` (`NARRATION_TTS_TIMEOUT_MS` in `elevenlabs-tts`). Urdu and Sanskrit go to Gemini TTS first and take
  10–17 s per part — with 12 s they failed intermittently on PROD ("Teacher voice could not be saved", HTTP 503).
- **Migration** `20261204161000_module_topic_board.sql` (rollback `supabase/rollbacks/…down.sql`); applied UAT + PROD.
  SQL regression: `psql -v ON_ERROR_STOP=1 -f supabase/tests/module-topic-board.sql` (rolls back).
- **Live check** (both envs, all 15 languages, two learners racing, replay = 0 new assets, stranger denied, Classic
  switch-off): `~/banking-checks/module-board-release-20261204/live.mts` (env vars WT/SSH/SSHKEY/DB/DBC/HOST/ENVF; `LANGS=`
  to subset). It creates and deletes its own QA users/module and restores the mode.
- PROD release dirs: `/opt/banking/staged-module-board-f396a74d2` (web + functions + migration), backups
  `/data/backups/prod-module-board-20261204T175310Z`, `/data/backups/prod-board-tts-timeout-20261204T180410Z`.
- Gotcha: after a PROD/UAT DB container recreate, GoTrue keeps dead pooled connections for a few minutes and
  `/auth/v1/admin/users` returns 500 "Database error checking email" (57P01) while sign-in still works; it clears on its own.

## Admin → Modules → Generate topics: reviewer token cap and worker-time guard (UAT `4c72da2da`; PROD `v1.1.86` `7737f8a8a`, 5 December 2026)

PROD symptom: generating topics for a long module description saved 1 of 3 topics ("2 topic(s) were not saved…"),
`ai-content` returned 422, and a retry returned 504.

- **422** — the independent semantic reviewer (`reviewTopics` in `supabase/functions/ai-content/topic-generation.ts`) sends the
  whole source plus every lesson (~11.5k prompt tokens). `pl/banking-topic-content` (gemini-3-flash-preview, reasoning low)
  spent the whole former 4000-token cap on reasoning (`finish_reason: length`, no verdicts). `REVIEW_MAX_TOKENS` is now
  12000, the same headroom as `LESSON_MAX_TOKENS`.
- **504** — the rewrite-and-re-review round started whenever elapsed time was under the 150 s retry budget, then needed
  another lesson pass + review and crossed the 300 s edge-worker limit. It now starts only if
  `elapsed + measured lesson time + measured review time < 270 s`; otherwise the rejected topics are returned with
  `semantic_issue` (not saved) and the admin can generate them again.
- Live check (saves nothing; creates and deletes a temporary unpublished module):
  `~/banking-checks/topic-review-20261205/gen.mjs <host> <adminEmail> <password> <anonKey>` — UAT and PROD both returned 3/3
  approved topics in 17 s for the PROD "Wealth Management Sales : Outreach toolkit…" description.
- Not app errors on that screen: the `AbortError` from a `data:audio/wav;base64,UklGRigA…` play() and the matching
  report-only CSP `media-src` warning come from a browser extension (no such audio exists in the app or the bundle); the
  `lock:sb-lms-auth-token was not released within 5000ms` line is a supabase-js multi-tab warning.

## Trainer → Manage Candidates: Edit restored on PROD (`v1.1.88` `4f0357e6d`, 5 December 2026)

UAT `28ed05019` (trainers edit their own candidates' name, email, mobile, college and location; Inst / Corp read-only from
the trainer's mapping; an RLS-filtered write reports failure) promoted to PROD as `73605f9f1`, web-only build on the PROD
VM (`/opt/banking/staged-trainer-edit-a8f34086b`, backup `/data/backups/prod-trainer-edit-20261205T112957Z`). PROD's
screen had the same gap as UAT. `students_update_scoped` is identical on UAT and PROD. UAT live check:
`~/banking-checks/college-e2e5/trainer-edit.cjs` (E2E5 TN faculty edits a student's location, DB confirms, reverts).
`src/test/lazyWithRetry.test.ts` keeps PROD's assertion on the release branch (UAT's wording change does not match PROD's
recovery screen). `trainerCandidateOrgWiring.test.ts` has 3 failures on both branches that predate this change.

- 2026-12-05 UAT: college go-live checklist, bulk import, faculty Today, reminders, recovery plans, exam prep, transcript/employer reviews, leaderboard, impact index — see `Infrastructure/banking-college-operations.md`.

### LiteLLM `global` row — Robo Faculty 503 (fixed 2026-12-07, UAT + PROD)
`robo-faculty` (via `_shared/robo-faculty-gateway.ts`), `document-tutor`, `academic-lesson-diagrams` and
`curriculum-starter-lesson` read their own `llm_provider_configs` LiteLLM row, then `application_feature='global'`,
then **the first enabled LiteLLM row by priority**. PROD and UAT had no `global` row, so once v1.1.96 added
`college-curriculum-agent` (key limited to `pl/college-curriculum` + `pl/college-curriculum-scan`) they could pick
that key → gateway 403 → "Robo Faculty is unavailable right now" (503). No class started on PROD 12-03 → 12-07.
Fix: a `global` LiteLLM row with the LMS key (same key/url as `ai-content`, default model `pl/robo-faculty`) on PROD
(backup `/data/backups/prod-llm-global-row-20261207T090816Z`) and UAT. Verified: PROD key → `pl/robo-faculty` /
`-plan` 200; UAT `~/banking-checks/robo-faculty/flow.cjs` all pass. **Rule:** keep the `global` row; never give a
task-restricted key to a row that could sort first without also having a `global` row. Note
`infra/llm-gateway/apply_gateway.sql` updates **every** LiteLLM row's key — re-running it would overwrite the curriculum
agent's own key.

### Assessment video answers without proctoring (fixed 2026-12-07, UAT `8ea53c617` + PROD v1.1.101)
`TakeAssessment.tsx` starts the camera only when `assessments.proctoring_enabled` is true. A video question in an
unproctored assessment left **Start Recording** doing nothing (handler returned on a null stream; UAT "automation
tester", 2026-12-07). Start Recording now opens camera + microphone on demand when no live stream exists
(`ensureRecordingStream`), picks a supported format via `src/lib/mediaRecording.ts` (`video/webm;codecs=vp8,opus`, else
`video/webm`, else `video/mp4` for Safari — stored as `<question>.webm|.mp4` in `assessment-media`), and shows why
recording cannot start (permission denied / camera in use / no device / unsupported browser). Verified on UAT: unproctored
attempt → recording → 230 KB WebM uploaded → response row with `video_url`. PROD backup
`/data/backups/prod-video-recording-20261207T105821Z`. Test `src/test/assessmentVideoRecording.test.ts`.

## ai-quiz grounding shortfall 422 — UAT `2d9efa240`, PROD `v1.1.106` `43006dd7` (8 December 2026)

Report: corporate learner (TNS India Foundation) generating a module quiz on PROD "Wealth Management Sales: Outreach
toolkit…" got 422; the same request succeeded a minute later. Cause: ai-quiz's source-evidence checker
(`checkQuestionEvidence`, score ≥ 65) rejected some generated MCQs and the two rounds (+25% over-ask) ended short of
`count`, so the quiz was refused (by design: no short or ungrounded quiz). Fix: each round over-asks by
max(2, 50%) and a third round may start inside the existing 65 s top-up window; the checker is unchanged.
UAT live run (learner 1235567895, richest module): 6/6 mixed module/topic quizzes OK in 7–9 s; a deliberately
exhausted single topic (~90 questions already served to that learner) still returns 422 "not enough unseen,
source-grounded material" after 3 rounds — legitimate. The 401 on `privacy_consents` in the same report was a single
expired-token read at page load (53 × 200, 1 × 401 in 24 h), unrelated.

### Video discovery stays in the module's field (2026-12-08, UAT `878ae7bbd` + PROD v1.1.107)
Hold exception approved by the user for this fix only (rest of the ai-video-suggest hold stands). `ai-video-suggest`
now anchors every YouTube query to the module's domain phrase (`supabase/functions/ai-video-suggest/domain-anchor.ts`:
text before ":" after a "Week N:" prefix, else after " in ", else first 5 words) and the retry hint after a rejection
asks to stay in that field (was "creator-style phrasing"). PROD backup `/data/backups/prod-video-search-20261208T061506Z`.
Verified on PROD (Wealth Management Sales : Outreach toolkit… / "Appointment setting and qualification"): queries became
"Wealth management prospect qualification explained", "HNI RM appointment setting call structure Wealth Management
Sales", "Wealth RM appointment booking role play examples", and candidates now include domain videos — but the topic
still returns no match: the keyword pre-filter (`snippetRelevanceScore`/`checkYouTubeVideo`, floor 30) scores domain
videos low when they don't repeat the topic words (HNI-clients video 20, JPMorgan private-client advisor 13), and the
checker rejects generic sales videos. Open: give domain/outcome words weight in the shared scorer, or curate the topic.

### 2026-12-08 PM — v1.1.108 (UAT `66f7d1f43`): video shortlist, learning hours, auth lock
- **Video checker shortlist** (`ai-video-suggest`, hold exception): `domainFirst()` orders the 6-video checker shortlist by
  how many module-domain words a video mentions. Verified on PROD: the shortlist for "Appointment setting and
  qualification" is now wealth-management content; the checker rejects it with specific reasons (family-office
  structuring, PMS registration ≠ appointment setting). No suitable English video exists for that topic → curate.
- **Learning hours = 0 for multi-role accounts**: `PlatformUsageTracker` skipped anyone with trainer/teacher/institute/admin
  roles. Now `tracksLearningTime(roles, isAdmin, path)` (`src/lib/platformUsage.ts`): any student/candidate role on a
  learner page; never on /admin, /journey/(trainer|institute|admin|coordinator), sign-in or public pages. Verified UAT:
  70 s on /dashboard → 60 s recorded.
- **Auth lock**: client uses `lock: processLock` (in-tab) instead of the cross-tab Web Lock; fixes "Lock broken by another
  request with the 'steal' option" / "lock:sb-lms-auth-token was not released within 5000ms" aborting dashboard, org
  type, sidebar and learning-hours loads. GoTrue default refresh-token reuse interval (10 s) covers two-tab refreshes.
- PROD backup `/data/backups/prod-v1-1-108-20261208T154023Z`.

## Trainer assessment assignment, Mapping screen, cross-trainer proctoring, Robo Play return (UAT `ce7244fc2`, DEV `c5758fc36`, PROD v1.1.118 `1a8e9882f`, 10 December 2026)

PROD's voice brief and live pages are the older ones (no student LMS hooks), so v1.1.118 adds the `?return=` path to them directly (`safeNextPath` in `src/lib/journeyLinks.ts`; UAT has it in `studentHome.ts`). Rollback: `/data/backups/prod-v1118-20261210T123159Z`.

UI only, no migration.

- **Assign candidates at any time**: Trainer → Create/Edit Assessment loads who is already assigned (ticked) and saves only the difference to `assessment_candidate_overrides` (`src/lib/assessmentAssignments.ts`). Before, assignments were written only when the assessment was first created. If the current list can't be read, the picker is replaced by a warning and saving leaves assignments alone.
- **Assessment Mapping** (`tab=assessment-mapping`, `TrainerAssessmentMapping.tsx`) is its own screen: the trainer's own assessments, each with **Manage candidates**. **Grading** (`tab=grading`) keeps the reports view; both tabs used to render the same screen. Prefer Mapping to add candidates to a published assessment, because saving in Edit re-creates its questions.
- **Proctoring Analytics**: a trainer can read their candidate's attempt but not another trainer's assessment (RLS), so those attempts used to be dropped. They now show as "Assessment set by another trainer" when the attempt has a proctoring verdict (Good / Average / Poor).
- **Robo Play**: a run started from My Robo Play returns to the scenario's course step (`step=robo_play`); the voice end screen also offers My Robo Play.
- Read-only live check: `~/banking-checks/lms-todo-20261210/ui-readonly.cjs`.

### Candidate Assessments: Combined papers on every tab (2026-12-10, UAT `c5d586f5c`, PROD v1.1.120 `40c9585d8`)
- A **Combined** assessment (track `both`, tracks domain + tech, or mapped to modules of both) shows on the candidate's Combined, Domain and Tech tabs. Before, only on Combined.
- Rule: `candidateSeesAssessmentInTrack` in `src/lib/assessmentTracks.ts`, used by `StudentAssessmentTaker`. It changes only the tab, not who may take the assessment.
- Trainer and admin lists still use `assessmentMatchesTrack` (Combined papers only under Combined), because saving from the Tech or Domain workspace re-labels the assessment.

### Location Master rules (2026-12-10, UAT `92d5137c9`, PROD v1.1.117 `249b5c3b0`)

`institute_locations` is normalised in the database (trigger `normalise_institute_location`), so every screen follows the same rules:
- **State** must be one of the 36 official names (`private.india_state`; the screens use the list in `src/lib/indianStates.ts`). Short forms and old names are converted.
- **PIN code** must belong to the state, otherwise the save is refused with a plain message. The check covers the state only, not the city.
- **Wording** is tidied: "(E)" becomes East, stray commas are removed, and old city names are updated (Bangalore to Bengaluru).
- **Same place** = same area, city, state and PIN, ignoring case, spaces and punctuation (unique index on `private.place_key`). `save_institute_location_v1` returns the saved row instead of adding a repeat.
- A correction in the master updates the copied text on the organizations that use it (trigger `push_institute_location`). Location text already saved on students, trainers and profiles is not changed.

Tests: `supabase/tests/location-master.sql`. UAT browser check: `~/banking-checks/location-master/live.cjs`. The Location Master menu is a per-admin permission; the same list is the Locations tab of Institute / Corporate Master.

### Simulation reports (2026-12-11, UAT `8281857c8`, PROD v1.1.121 `4252d1ae4`)

- **Trainer:** Simulations → **My candidates**. Only candidates mapped to the trainer: onboarded by them, linked in `trainer_students`, or taught, mentored or led by them in a college (`my_college_student_ids`). Who created the simulation does not matter. A **corporate** trainer with nobody mapped sees their whole organization, and the screen says so (`whole_organization`). A college trainer with nobody mapped sees an empty report that explains why. "By simulation" is the earlier dashboard (simulations the trainer owns).
- **Admin:** Insights → **Simulation Reports** (`/admin?tab=simulation-report`, permission key `simulation-report`; given to admins who had Modules). Starts by organization; opening one lists its candidates.
- **Shows:** status, started / available, completed, average, weakest skills (below 60%), last attempt, each attempt. Filters: batch, text or voice, dates, status. Excel: Organizations (admin), Candidates, Attempts, Skill gaps. Candidates without a login are only counted.
- **Data:** `simulation_report_v1(p_mine, p_institute)`; calculations in `src/lib/simulationReport.ts`. "Available" is worked out for a trainer or one organization, not for all organizations. College academic simulations are excluded.
- **Scores:** submitted attempts with 3 or more candidate replies and no score (fault fixed 2026-11-07) were filled with the current rule, where a point not covered scores 0. With fewer replies the attempt shows "Not enough conversation to score".
- **Access:** `sim_*` tables were readable by every trainer of every organization. Staff now read attempts of candidates they may view (`trainer_can_view_student_data`, which includes their own organization) and of simulations they own. Score reviews need the simulation's owner or an admin.

Tests: `supabase/tests/simulation-reports.sql`, `src/test/simulationReport.test.tsx`. UAT browser check: `~/banking-checks/simulation-report/live.cjs`.

### Module view: five steps under each topic (2026-12-11, UAT `5327c46f5`, PROD v1.1.127 `9da6b2de7`)

Every module with topics opens as an outline: topics on the left and **Content, Videos, Quiz, Simulation, Robo Play** under each. Modules without topics keep the previous view. To bring the previous view back for one module: `update modules set metadata = coalesce(metadata,'{}') || '{"journey_view":"classic"}' where id = '…'` (also on `admin_modules` for a trainer's copy); progress is kept.
- **Screen:** `src/components/module/guided/GuidedModuleView.tsx` (opened from `ModuleDetailView`), rules in `src/lib/guidedModule.ts`, data in `src/hooks/useGuidedModule.ts`. On a phone the outline folds into a bar at the top.
- **Previous / Next** walk every open step, topic after topic, and leave out steps that are not assigned or not in the plan. On Content they go through every part of the lesson first (`onParts` on the reader, which then hides its own part buttons). Leaving the last part marks Content as done once the lesson was open for 20 seconds; otherwise it moves on and says why.
- **A topic is done** when its content is read or one of its videos is watched to 95%, and its quiz is passed. Steps outside the learner's plan are not asked for (Free has content only). Topics completed in the previous view count, and quizzes taken before 2026-12-12 count whatever their score.
- **Quiz:** 10 or 15 questions from `ai-quiz`, one at a time, and Generate more questions for a new set. `coach_check_answer_v1` grades and locks each answer, so the first answer is the score. Passing needs 70%; missed questions can be tried again, which counts for passing but never raises that score. `module_step_status_v1` gives read, watched and passed topics on any device, and treats a trainer's copy of a topic as the same topic.
- **Simulation and Robo Play** open only where a role-play is assigned (the topic's own, or one for the whole module, which then shows under every topic and is done once). The learner's plan must include simulations.
- **Certificate (`_shared/module-completion.ts`):** reading or watching completes the content part, the topic quiz must be passed, and videos and video quizzes are not asked for separately. Simulations still count where the module's certificate settings ask for them.

Tests: `supabase/tests/guided-module-quick-check.sql`, `src/test/guidedModule.test.tsx`, `src/test/moduleCompletion.test.ts`. UAT browser check: `~/banking-checks/guided-module/live.cjs`.

### LMS Sprint 2 To Do bugs: engagement, usage time, Module Analytics, my-data Excel, profile step, AI Diagnostic (2026-12-14, UAT `d245b71ef`; DEV and PROD not deployed)

UI only, no migration. Commit pushed straight onto `UAT` (on `649bea39d`); `Development` does not have it yet.

- **Trainer → Candidate Engagement, Progress column** now shows the same figure as Candidate Progress: the average over all the candidate's assigned modules, with unstarted ones counted as 0 (`useTrainerData` → `PlatformUsageReport` prop `progressByStudent`; when a module is selected, that module's %). Before, it averaged only the `student_module_progress` rows touched inside the date range, so a candidate who finished 2 of 3 modules showed 100%. The admin dashboards still use the old date-range average.
- **Candidate Engagement → All Features** filter (`LEARNING_SEGMENTS` / `segmentOf`): filters the daily-usage rows and keeps only candidates who used that feature.
- **Usage time (`PlatformUsageTracker`)**: when a tab becomes visible again, its time is not counted until the learner clicks, types, scrolls or touches the page, or a `<video>`/`<audio>` is playing. Focus moving into an embedded player iframe (YouTube) also counts. Before, a tab left open overnight logged usage each time it was briefly on screen (UAT 12-10: 10 heartbeats over 2.5 h with no sign-in). A route change still starts counting straight away. Rows logged before this change are unchanged.
- **Trainer → Module Analytics, "Module Enrollment vs Completion"** uses the trainer's mapped modules (`trainerModuleRows`, the same as the heatmap). Before, it used `useTrainerData.moduleStats` = every module any group assigned to the roster; most of those are hidden from the trainer by RLS and showed as "Assigned module".
- **My Profile → Download my data** downloads an Excel file (`my-data-<date>.xlsx`, one sheet per table, nested values as JSON text, cells capped at 32,000 chars; `myDataWorkbook` in `MyDataCard.tsx`) instead of a raw `.json` file.
- **Candidate home → "Complete your profile"**: Course is not required for corporate learners (`useCollegeContext().organization.organizationType === "corporate"`), because My Profile hides Course for them and the step could never complete.
- **AI Diagnostic Scan (My Profile)**:
  - Uses theme colours; in dark mode the role buttons were white text on white.
  - Roles come from active `job_roles`. When there are none (UAT has 0), it uses a built-in list of 10.
  - 12 questions, 4 each for Quant, Reasoning and Domain. The old Domain question's answers did not fit it.
  - The latest `student_diagnostics` row is shown when the learner comes back, instead of restarting the scan.
  - Results list up to 6 modules mapped to the role (`loadSavedRoleModules`) and a **Build my learning path** button to `/learning-path?role=<role>`, which prefills the role. A result is saved as a new row (`insert`).
- Tests: `src/test/lmsSprint2Todo20261214.test.ts`, `src/test/platformUsageIntegration.test.ts`. Read-only UAT view kit: `~/banking-checks/lms-todo-20261214/asview.cjs <uid> <path> [menu label …]` (`DARK=1` for dark mode; writes and usage heartbeats are blocked).

### Candidate module navigation and phone layouts on UAT and PROD, 15 December 2026

**Evolution of Fintech, Session 10 (UAT preview)** is the four-topic pilot for automatic menu collapse. The first topic presents two reading pages. The fourth topic has an assigned QA practice scenario. The preview has a direct grant to a QA candidate and its own catalog entry. [Open the UAT module with an assigned account](https://banking.uat.pluginlive.com/journey/student/tech?tab=modules&module=f09c2026-1214-40f1-8000-000000000001)

On PROD, the same layout is enabled on the existing published **Evolution of Fintech, Session 10** course. Its four topics and existing course-group assignments supply the learner journey. The pilot setting is enabled on this course alone. Other guided modules have the manual menu controls. [Open the production module with an assigned account](https://lms.pluginlive.com/journey/student/tech?tab=modules&module=28e657f2-8e9e-434c-9014-4d8b793cc1dd)

- **Main menu** opens the Candidate Console, including Dashboard, Modules and assigned Trainer Curriculum. In the student journey the phone control reads **Open main menu**. The drawer has a visible **Close** button and closes when the learner selects a destination.
- **Lesson topics** lists the topics and steps for the current guided module. In the pilot, opening a lesson gives the activity the full phone width. **Open lesson topics** brings up the outline. Closing it with **Close** or Escape returns focus to its button. Choosing a step opens that activity and moves focus to its heading.
- On desktop, **Show main menu** / **Hide main menu** and **Show lesson topics** / **Hide lesson topics** work independently. In the pilot, entering an activity collapses the Candidate Console to a 48 px rail and closes the topic outline. The learner’s choices persist across parts, steps and topics. Leaving the lesson restores their browsing preference. Outside the pilot the desktop outline starts expanded and can be hidden. On small screens those modules have an inline **Show lesson topics** / **Hide lesson topics** control.

Module metadata `lesson_focus: true` enables the pilot behaviour. Activity URLs carry the current topic and step for reloads and returns from a voice briefing. At a 1,440 px viewport the pilot measured 1,344 px of activity space with both menus minimised, compared with 816 px before the pilot.

On narrow screens, AI Coach opens chat history on demand. Simulation filters, Robo Play actions and practice controls can wrap. Dashboard cards fit the available width, long lesson attachment names wrap, and narration controls have larger touch targets. In Trainer Curriculum and college lessons with a mode selector, **Listen** selects the view and **Play narration** starts audio from Read.

UAT serves bundle `index-Bztwgh28.js`. The pre-deployment snapshot is `~/banking-sb/snapshots/20261215T055441Z`. The release contains frontend and test changes. [UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/2834f381bb695839dd65c39a74c91fa393bc6c4b)

PROD **v1.1.144** is `75228c1b9` on `release/prod-v1.1`. The LMS v1 VM built the release with its production environment. The served entry `index-CSyBXofi.js` and the public assets for the menu controls matched the staged hashes. The rollback snapshot `/data/backups/prod-v1144-20261215T061451Z` contains the previous frontend, source files, release pointers, function archive and database backup. It includes `restore-pilot.sql` to remove this course’s focus setting while preserving other metadata. All 131 focused production-branch tests passed before activation. [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.144)

Signed-in production checks used a temporary candidate assigned to the Fintech course group. All 72 layout checks passed across Chromium and WebKit with zero page errors or sideways page scrolling. The learner opened and closed both menus, switched between Read and Board, opened Videos and Quiz, rotated the phone and reached Topic 4 through the outline. A second module opened with its standard expanded desktop outline. Simulation and Robo Play were locked for this account. These checks used browser emulation and did not start a graded attempt or microphone session. The temporary candidate and grant were removed after verification.

On the published site, the student layout passed all 375 checks across 48 destinations and three learner accounts at widths of 320, 360, 390, 430 and 844 CSS px. The earlier UAT build overflowed on 10 destinations. Menu interactions passed in Chromium and WebKit, including rotation, focus on dismissal and navigation between lesson steps. Further checks opened an enrolled college lesson and a module with a long video attachment name. The assigned trainer lesson and active quiz checks used browser fixtures with the published frontend. The 133 automated tests passed before deployment. Device coverage used browser emulation.

The 14 December pilot used bundle `index-DUj6YycJ.js` and snapshot `20261214T171246Z`. Its learner check included narration and video playback, a server-graded quiz answer and reload, an unsent Simulation reply, the Robo Play briefing and Finish. All 59 focused tests passed for that revision. [Previous UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/cd06891e3198bec254fd8956b0035f7cd67599f5)

### LMS Sprint 2 To Do bugs, batch 2: submitted assessments, /modules scope, stub lessons, corporate Add Candidate, quiz-gated topics, video progress (2026-12-18, UAT `7197cb73e`; DEV and PROD not deployed)

UI only, no migration. Commit pushed straight onto `UAT` (on `5275559c3`); `Development` does not have it yet.

- **Candidate → Assessments**: a submitted attempt shows **Submitted <date>** (attempt `completed_at`) instead of **Expired** once the assessment window closes (`src/pages/Assessments.tsx`).
- **/modules (older Learning Modules page)**: learners (no admin/trainer/teacher/institute role) see only their assigned modules from `loadAssignedModules`, matched by id or `metadata.source_module_id`. That is the same list as the journey Modules tab. Before, it listed every RLS-readable module, including global (`is_global`) fixtures such as **Certificate UAT Test Module** (`c0ffee00-…0001`, still on UAT). The **Domain** and **Subject** filters list only the domains and subjects of those modules, not the whole master list. If the assigned list can't be loaded, the page falls back to the old list and logs a warning.
- **More AI Generated Content**: hidden when the saved lesson text is under 80 characters (`MIN_EXPANDABLE_TOPIC_CHARS`, the same minimum `savedLearningTopic` in `_shared/learning-reuse.ts` enforces). A note says more content comes once the topic has its full lesson. Before, it returned 422 "Add substantive saved topic content…", which learners saw as an API error. Data note: the UAT "AI Agents" module (`009fc66a…`) has 63-character placeholder lessons in all 4 topics.
- **Trainer → Manage Candidates → Add Candidate**: Degree and Department are hidden for corporate organisations (`useCollegeContext().organization.organizationType === "corporate"`). The bulk CSV template still accepts them as optional columns.
- **Guided module view (five steps)**:
  - **Topic lock**: when quizzes are in the learner's plan, topic N+1 opens only after topic N's quiz is passed (`module_step_status_v1.passed`). Locked steps say "Pass the Topic N quiz first", and opening one from the certificate card shows a toast.
  - **Next held**: the sticky Next on the last open step is disabled as "Pass the quiz to open Topic N+1". Before, it skipped past an unfinished quiz, so its result, "Try those again" and "Generate more questions" were never seen.
  - Plans without quizzes are unchanged.
- **Videos step**: shows "Counted so far: m:ss of m:ss" for the topic's best video (`module_item_progress` rows with `item_type='video'`, learner's own rows under RLS). Only played seconds count, and a video completes at 95% (`module_step_status_v1`), so skipping ahead does not finish it. On 15 Dec the tester had played 3 s of a 12:29 video.
- Tests: `src/test/guidedModule.test.tsx` (lock, held Next, video progress), `src/test/moreTopicContentReuse.test.tsx`. Read-only UAT kits: `~/banking-checks/lms-todo-20261218/{asview,opts,morecontent}.cjs`.

## Candidate and Trainer BI learning dashboards, 19 December 2026

On Banking UAT and LMS v1 PROD, **Reports & Insights → BI Dashboard** now has 17 Trainer cards and 15 Candidate cards. Trainer totals include the authorised roster, including learners awaiting an account link. The **Learner name or code** field searches that roster before calculating totals. The Candidate dashboard is tied to the signed-in learner. Detail tables show up to 100 rows. Selected and previous periods apply to activity in India time. Assignments and completion status are current.

The assignment chart compares distinct assigned and completed learner–module, learner–assessment and learner–scenario pairs. The module summary shows both percentage of modules completed and percentage of planned hours credited. Duration coverage identifies assignments with a positive duration estimate. The module table separates estimated hours, credited hours for completed modules, and active time. A signed-in UAT learner with one of two modules completed saw 50% module completion and six of eight planned hours credited (75%). Quiz accuracy is total correct divided by recorded questions. Assessment and simulation averages use graded submissions and preserve valid zero scores. The dashboards also cover practice scores, AI Coach usage, personal and assigned learning paths, and competency readiness. Trainer follow-up lists unfinished assigned modules that have never started or have been inactive for at least 14 days.

The release uses 18 restricted `metabase_bi_*` reporting views and the existing signed Metabase dashboard IDs 2 and 3. Apply the two dated SQL files and provision the native questions as described in `deploy/metabase/README.md` in Banking. Production catalogue records and reporting views were verified against UAT. UAT used ordinary password sign-in for training and candidate test accounts, including an exact-name match, an empty search, a second learner with a weighted quiz score, period comparison, journey track and logout. The temporary test identities and quiz records were removed. On production, resolving simulation audiences before joining module access gave the same 158 scenario assignments and brought the large-roster assignment chart from a 25-second timeout to approximately 1.2 seconds in the read-only SQL check.

The UAT GitHub branch is `UAT` at `bfe828b45`. The production reporting release is `release/bi-learning-evidence-20261219` at `370ea1b51`, based on Banking v1.1.163. The dashboard release directories are `~/banking-sb/bi-releases/learning-evidence-20261219` on UAT and `/opt/banking/bi-releases/learning-evidence-20261219` on PROD. Both hosts store the checked definitions in `release-questions-hours.json`. For layout rollback use the original `before-dashboard-api.json` with `publish_learning.py --restore` on UAT or `before-dashboard-content.json` with `content_release.py --restore` on PROD. Both directories include a pre-release Metabase metadata backup.

## UAT Metabase dashboard rendering, 20 December 2026

Banking UAT serves the Trainer and Candidate dashboard presentation fix from the `UAT` branch at `ba7a604cb`. It was activated at 07:25 UTC. UAT built the assets from its installed Metabase 0.64.3.4 image through `~/bin/uat-build-slot`. The dashboard HTML uses a same-origin script to report download errors, the footer logo uses SVG fill colors, and table sizing accepts pixel values. The signed dashboards keep their existing Content Security Policy. [UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/ba7a604cb925100d436bb3fdd6e0f8b15693b58e)

Signed-in Trainer and Candidate checks passed at desktop and mobile widths. Both roles opened six charts and tables, changed the reporting period, compared it with the previous period and logged out. The Trainer roster showed both test learners and returned zero for a search with no match. Chromium reported zero CSP violations, table font warnings or uncaught errors. A separate test interrupted one entry-script download in a single browser and confirmed that Metabase reported the missing asset once. The temporary accounts and roster were removed.

The UAT release directory is `~/banking-sb/bi-releases/20261220-embed-render`. It contains the Git revision in `BI_RELEASE`, the asset checksums in `SHA256SUMS`, and the original Banking site configuration in `before-site.conf`. To roll back the presentation change, replace `/etc/nginx/snippets/banking-bi-embed/render.conf` with the release's `rollback-static-only.conf`, validate with `nginx -t`, and gracefully reload Nginx. This keeps the versioned files available to already-open dashboards.

## Topic-bound Candidate AI Coach, 21 December 2026

UAT V1.1.168 (`ab33bc43f`) and PROD V1.1.169 (`14859d202`, tag `v1.1.169`) restrict the Candidate Journey coach in an assigned module to the **currently selected published topic**. It prevents a learner from using the lesson coach as an open-ended general chat while keeping normal questions about that topic available in the learner's chosen language.

- **Scope at the client boundary:** `ModuleAICoachPanel` and `TopicTutorPanel` send the module id, selected topic id, catalogue and current step. A conversation is reset whenever that context changes, so a reply from a previous topic cannot appear under a new one.
- **Scope at the server boundary:** `module_lesson_source_v1` resolves source text only after checking the signed-in learner can view the module and that the selected topic is published and belongs to it. It covers both built-in and trainer/admin module catalogues. The migration adds this function and its authenticated execution permission only; it changes no learner data or tables.
- **Answer gate:** both `chat` (`featureTag: module_coach`) and `ai-coach` (`surface: module_tutor`) call `runModuleTopicCoach`. The Maker must identify the supplied topic passages it used. Code verifies the passage ids and quoted text against the source, then an independent Checker must approve the response. A rejected, unsupported or unavailable result is held rather than shown.
- **Learner experience:** unrelated questions receive a short, translated explanation that the coach can help with the current topic only. If the question needs material not present in the topic, the coach asks the learner to use the lesson material or ask the trainer. It does not generate an unchecked general answer.
- **Release verification:** all 100 focused module-coach, guided-module, source-access, language, safety and gateway tests passed on the exact UAT integration branch. The production release branch passed 98 focused checks and its production-environment build. UAT deployed the source gate and all 149 edge functions from the UAT checkout, with snapshot `~/banking-sb/snapshots/20261221T154439Z`; the served release asset is `index-Bd59REXj.js`. PROD rehearsed the migration in a rolled-back transaction, then activated it with snapshot `/data/backups/prod-v1169-20261221T160047Z`. The live release marker is `14859d202`, both source functions have authenticated execution permission, all Banking services are running, and the browser-loaded coach bundle matches the staged hash.

### Module Progress history timeline (2026-12-23, UAT `53ec714c8`, DEV `9009509eb`; PROD not deployed)

UI only, no migration.

- **Candidate → Modules → module card → History** (`ModuleProgressHistoryDialog`) now shows the learner's own timeline for that module, newest first.
- Before, it read `student_module_progress_history`, a table that was never created in any environment. The read returned 404, so the dialog always said "No progress events recorded yet" (LMS Sprint 3 bug, UAT 2026-12-18).
- **Sources**, matched by the module's topics (`admin_module_topics` + `topics`), so copied modules work too:
  - `module_item_progress` (learner's own rows): **Lesson read** (content `completed_at`), and **Watched m:ss of m:ss** / **Video finished** (95% played, same rule as `module_step_status_v1`).
  - `student_module_topic_progress`: **Quiz passed / not passed yet · best N% (k attempts)** (pass at 70%), plus "Lesson read" for topics finished in the classic view.
- Logic: `src/lib/moduleProgressTimeline.ts`; test `src/test/moduleProgressTimeline.test.ts`. Read-only UAT check: `~/banking-checks/lms-todo-20261218/history.cjs <uid> "<card title>"` (`GROUP` env = section name).
- The DEV deploy that carried this also applied 8 migrations already on `Development` (paged reports, trainer module group actions, roster analytics). 6 of them were already present on DEV; all were trial-run first.

### Candidate module/topic completion consistency (UAT `30a300967`, 28 December 2026)

**UAT only; no database migration.** In the classic Candidate Journey module page, the checklist row in `module_progress` and the topic-card row in `student_module_topic_progress` are now kept in step when a learner marks or clears a topic. The page writes both records for the same action and updates the displayed module state only after both writes succeed; a failed write keeps the visible state unchanged and shows the existing retry message.

Existing checklist completion is also passed into the topic-progress card, so a topic completed before the canonical topic-progress row existed renders as **100% complete** rather than looking unfinished or inviting a duplicate mark. The card's **Mark complete** action delegates to the same page-level completion route, and direct card writes use the shared topic-progress upsert helper, so a missing row is created safely. The completed control has a real check icon and an accessible state label.

The UAT deployment took rollback snapshot `~/banking-sb/snapshots/20261228T103117Z`, serves `index-C1PW1em6.js`, and ran on checkout `30a300967255f8ed6a8ab7a4c6094c341c2a320f`. All 53 focused progress and guided-module checks plus TypeScript validation passed before activation; public HTML and the entry bundle returned HTTP 200 afterwards. Production promotion requires a supported Banking LMS v1 release target; the current OCI v2 workflow does not list that service.

## 28 December 2026 · Select all trainer candidates across module group pages

In the Trainer Portal, open **Module Groups → Assign to candidates**. A roster with more than 50 results offers **Select all across all pages**. A search spanning multiple pages offers **Select all matches across all pages**. The selection stays within the trainer’s eligible roster and skips existing assignments, including older records keyed by the learner’s login ID. **Clear selection** resets the count, and **Assign candidates** saves it. [Implementation](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/9a14dc10e18f563bcacc3a67639500e64e03d265)

UAT runs **V1.1.202** at `3edc9aa4b`. The deployment applied `20261228120231_trainer_group_bulk_candidate_selection.sql` and took snapshot `~/banking-sb/snapshots/20261228T122639Z`. The new static files briefly returned HTTP 403 during cutover. After correcting their permissions, the public entry `index-DeC1G9ej.js`, module-group chunk and sidebar version chunk matched their build hashes. An authenticated trainer selected 55 synthetic candidates across two pages, cleared the selection, selected 52 search matches, cancelled and reopened the dialog with zero selected. No assignments were written. All temporary records were removed. The 35 focused automated checks passed on both release branches. [UAT trainer portal](https://banking.uat.pluginlive.com/journey/trainer?tab=module-groups)

Production runs **V1.1.202** at `ff94ad79a`. The dedicated LMS v1 release driver applied the trainer-selection database update and activated `index-BdreZLS_.js`. The live module-group asset is `ModuleGroupsManager-ChA3dtfH.js`. The driver verified the function definitions and privileges against UAT and checked seven public routes and assets. The recovery snapshot at `/data/backups/prod-v1202-20261228T125328Z` contains the prior frontend, database backup and SQL to restore the prior functions. [Production release tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.202)

A trainer signed in to production, selected 55 synthetic learners across two pages, checked the selection on page two, cleared it and selected 52 search matches. Cancelling and reopening the dialog showed zero selected. The group had zero saved assignments throughout the check. The temporary trainer, group and learner records were removed. [Production trainer portal](https://lms.pluginlive.com/journey/trainer?tab=module-groups)
