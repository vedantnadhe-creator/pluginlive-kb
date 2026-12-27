# Banking LMS — menus and plans per organisation type (College / Corporate)

Organisation-specific menus and plans launched on **DEV, UAT and PROD**. Original UAT release: commit `7ff6ee12e` on GitHub `UAT`, deployed 2026-11-25 (snapshot `20261125T125056Z`).
PROD (`lms.pluginlive.com`): **v1.1.50** = `da3109644` on `release/prod-v1.1` (cherry-pick of `7ff6ee12e` onto v1.1.49 only;
the aividya lesson flow and other UAT-only commits are not in it), live 2026-11-25 14:25 UTC, rollback backup
`/data/backups/prod-org-access-20261125T142518Z` (dist, functions, full `banking_prod` dump).
Migration: `supabase/migrations/20261125130000_org_type_menu_access_and_plans.sql`
(DB-Scripts: `Banking LMS Institute Plans/20261125T124134Z__org_type_menu_access_and_plans.sql`, applied DEV/UAT/PROD).

## Visual Learning for college students and corporate candidates

V1.1.198 on UAT and PROD adds **Video Guide** and **Visual Walkthrough** to published, assigned lessons. A college student opens Academic Curriculum, their subject and a topic. A corporate candidate opens Modules, their assigned module and its topic content. Each reader shows the modes available for its own lesson. A learner can preview a guide, request a sponsored seat, or use a personal pass when their organisation enables purchases. A guide remembers the last scene opened. Video questions use the reviewed source and display a citation. Staff review and publish the guide before learners can open it.

Platform administrators manage contracts and seats under **Billing & Plans → Subscriptions → Visual Learning seats**. The server uses the **Visual Learning** entry in **Admin LLM Config** for authoring, checking and answering. The migration seeds that entry from the environment's existing configured LMS gateway. UAT and PROD each have an enabled entry. The college and corporate learner checks returned cited answers in both environments.

The [LMS v1 production release log](banking-job-readiness.md#visual-learning-on-prod-27-december-2026) records the applied migrations, checks and recovery backups.

## Platform admin subscriptions workspace (V1.1.187)

The platform admin opens **Billing & Plans → Subscriptions**. One **Organisation type** filter applies across the nine tabs. The options are **All organisations**, **College / Institute** and **Corporate**. A copied URL, a reload and browser history preserve the selection through `billingScope` and `billingTab`. On phones, **Subscription section** selects the same nine views.

| Tab | What an administrator can check or change |
|---|---|
| Plan catalogue | Edit plans offered to the selected audience. Shared plans appear for both audiences. |
| Effective access by organisation | See the plan, effective tier, learner counts and enabled menus for each confirmed customer. |
| Dashboard | See candidate totals, tier distribution and assignments that need review. |
| Plan access summary by audience | Compare candidate, trainer, faculty and organisation-admin menu access by tier. |
| Subscription plans | Review plans and prices available to the selected audience. |
| Institute and corporate plan approvals | Review the relevant organisation’s application and activate its subscription. Pending applications remain visible. |
| College renewals and academic coverage | Review college contract renewals and coverage requests. The Corporate view links to corporate plan approvals. |
| Menu access controls | Manage the rules for the selected organisation type. |
| Candidate tier management | Filter by billing organisation and college of study, page through candidates, and update a selection or all matching candidates. |

For billing, the student’s assigned organisation takes precedence. The profile organisation provides a fallback when the student has no assignment. **College of study** is a separate academic affiliation. A directory entry qualifies as a billing customer when onboarding is active and records both completion and a designated contact, or when a subscription shows a current or historical contract. The All organisations view identifies unassigned candidates and organisations needing review. Onboarding a college requires independent customer evidence. Importing students’ college names does not onboard their colleges.

For example, an administrator can choose **Corporate → Candidate tier management → Billing organisation → TNS India Foundation**, then select a college of study to narrow the roster. College billing totals include students whose billing organisation is a confirmed college customer.

## College plans and Robo Faculty coverage (v1.1.179, 25 December 2026)

College administrators open **Plan & seats** in the Institute Admin journey to see their contract dates, student and faculty seat usage, and eligible plans. They can request a renewal after expiry. A platform administrator reviews the request and records the verified payment reference. Approval extends the existing contract and retains its coverage links.

**Academic coverage** lets a college request Robo Faculty for a degree, department, semester or section, with start and end dates, a named student seat limit and a class allowance. Platform approval of the first scope activates coverage enforcement for that college. Until then, existing course access continues. The LMS checks enrolment for students and teaching assignments for faculty. The databases store renewal, scope and seat records in the private schema.

| Environment | Deployed revision | Public entry asset | Recovery snapshot |
|---|---|---|---|
| UAT | [1eb1ea92e](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/1eb1ea92e0b062f16265397a4eec90be33f73a38) | `index-BwQ7cX9Y.js` | `~/banking-sb/snapshots/20261225T065403Z` |
| PROD | [d66bacfde](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/d66bacfde9c63a31ecb00764707eab27c8af5614) | `index-CZQqJAyC.js` | `/data/backups/prod-v1179-20261225T065909Z` |

The UAT browser test submitted a renewal and a semester-scoped coverage request and verified both after reload. The PROD browser test opened the contracted plan and selected the degree, department, semester and cohort. Transactional database checks exercised platform approval, expiry, access across colleges and semesters, seat and class limits, replay and corporate checkout. All synthetic accounts and organisations were removed. The tagged release is [v1.1.179](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.179).

The two ordered migrations are in the [Banking LMS Institute Plans registry](https://github.com/PluginLive-Technologies/DB-Scripts/tree/main/Banking%20LMS%20Institute%20Plans). They were applied to DEV, UAT and PROD.

## Locked menu feedback

Selecting a locked Trainer, Institute or Candidate menu keeps the current page open. The LMS shows one notification, “Please upgrade your plan or contact your Trainer / Admin.” A page outside the user's **role** (not their plan) says “This page is not available for your role. Contact your admin if you need access.” instead (UAT `d809463df`). Plan prices shown anywhere come from `subscription_plans`. Repeated clicks reuse the notification. On the Trainer Journey, the **Upgrade** button opens the plan comparison.

Opening a restricted Trainer or Institute tab from a saved link shows the message in the page. A revoked Admin tab and candidate practice denied by menu permissions use the same wording. When the candidate’s permission lookup fails, the practice page asks them to refresh and try again.

| Environment | Deployed commit | Entry bundle | Rollback snapshot |
|---|---|---|---|
| UAT | `2adbbb834` | `index-CDPqtP98.js` | `~/banking-sb/snapshots/20261128T004026Z` |
| PROD v1.1.64 | `8008435ae` | `index-BnuLSayB.js` | `/data/backups/prod-locked-menu-20261128T004419Z` |

Production went live on 28 November 2026 at 00:44 UTC. Five Chromium checks passed against each deployed frontend using browser-local role and plan fixtures. They covered Coordinator Review on desktop and mobile, Institute and Candidate menu locks, a revoked Admin tab and a failed permission lookup. Separate live checks confirmed that the sign-in pages loaded and that signed-out access to Coordinator Review returned to trainer sign-in. [GitHub release v1.1.64](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.64)

## Canonical menu controls

Admin Journey → Subscriptions → Menu Access Controls shows one switch for each audience, menu and plan tier. The plan comparison, Plan Menu Access table and matrix use the same controls. Editing a switch updates that menu and tier. In the RBAC permission matrix, each role has one row per destination. Existing permissions that only apply to a role remain editable. Similar names that refer to separate audiences are labelled by audience.

| Active controls | Before cleanup | After cleanup |
|---|---:|---:|
| Candidate plan menus | 69 | 59 |
| Trainer plan menus | 57 | 52 |
| Teacher plan menus | 40 | 40 |
| Institute Admin plan menus | 20 | 20 |
| Platform Admin plan menus | 23 | 22 |
| All plan menu controls | 209 | 193 |
| RBAC role permissions | 198 | 179 |

The migration retires old keys and retains their original settings for audit. When a destination already has a rule, that rule supplies the tier flags or role actions. Candidate Module Quiz and Module Videos are locked on Free. Trainer Project Reviews has one control. Trainer RBAC Reports grants View and Export. The prior duplicate also listed Configure. Organisation and institute overrides retain their precedence, and candidates’ and admins’ individual permission lists are preserved.

Migration file `supabase/migrations/20261127164000_canonical_menu_controls.sql`. The application uses `src/lib/menuCatalog.ts` for audience-specific aliases and `src/lib/roleMenuCatalog.ts` for role permissions.

The cleanup went live on 27 November 2026. GitHub `UAT` and `fix/menu-access-duplicates` point to `591b5fc42`. The production release is `d253146c6` on `release/prod-v1.1`, live at 17:11 UTC. [GitHub release v1.1.63](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.63)

| Environment | Served bundle | Backup before release |
|---|---|---|
| UAT | `index-C6LSpNC_.js` | `~/banking-sb/snapshots/20261127T170345Z` |
| PROD | `index-9_cOeiQy.js` | `/data/backups/prod-menu-access-20261127T171127Z` |

On both environments, a temporary QA admin signed in through the password form and opened Menu Access Controls, the Plan Menu Access table and matrix, and the Trainer permission matrix. The browser confirmed the counts and settings above. Database checks matched the migration rehearsal, including the saved plan flags, role actions, individual permission lists and service-function privileges. The QA accounts and their permissions were removed after the checks.

## What it does

Organisations are typed by `institutes.organization_type` (`institute` = college/institute, `corporate`).
Menus and plans can now differ by that type, and the decision is made on the server.

| Area | How it works |
|---|---|
| Menu rules | `menu_access_controls` stays the all-organisation rule (one row per audience + menu, flags per plan tier). New table `menu_access_overrides` adds optional per-tier flags scoped to **one organisation type** or **one institute** (exactly one scope per row). Most specific wins: institute → organisation type → all. A flag left null falls back to the base rule. |
| Plan catalogue | `subscription_plans.organization_type` (null = offered to both) and `access_tier` (`free`/`beginner`/`advanced`/`enterprise`, the RBAC tier the plan unlocks). |
| Plan guards (triggers) | An institute or institute subscription cannot use a plan offered only to the other type. A plan's type cannot be narrowed while an organisation of the other type uses it. Any plan code written to `students/trainers/profiles.subscription_tier` is stored as its tier. `admin_activate_institute_subscription` copies the plan's tier to members. |
| Effective plan | Organisation plan = its active, unexpired `institute_subscriptions` row; if it has subscriptions but none active → `subscription_expired` (no plan); if it never subscribed → `institutes.default_plan_code`. Learner's access tier = **higher** of their own tier and the organisation's tier, so nobody loses access. |
| Sidebar | `public.my_effective_access(p_audience)` returns the plan breakdown and resolved menu rows; the sidebar uses it, with the old browser-side lookup kept as fallback. Callable by `authenticated` only. |
| Pages, cards, chat | The same two rules (plan, then the learner's menu list) also guard the candidate pages (`ProtectedRoute menuKey`), the self-service journey tabs, Dashboard / Candidate Home cards (`MenuLink`, shown as Locked), the home chat and the floating assistant. One hook: `useCandidateMenuAccess`. Interview Coach follows `ai_practice`; Resume Analyzer and Knowledge Q&A follow `tools`. Work a trainer assigns (modules, curriculum, projects, simulations, live sessions, API labs, taking an assessment) is not page-locked: its assignment rules decide. |
| Server check | `public.has_menu_access(user, menu_key)` (service_role only). Never restricted: admin, super admin, taxonomy editor, and trainer / teacher / institute users **who are not also learners**. A trainer who is also a student/candidate follows their plan. Then the learner's menu list (`candidate_menu_permissions`), then the tier rule. Sections of a module (`module_tutor`, `module_quiz`, …) are plan rules only. Used by `ai-coach`, `ai-personal-coach` (menu `ai-coach`), `ai-practice-interview` (menu `practice-interview`) and API labs. The tutor inside a module sends `surface: "module_tutor"` with its assigned module, selected topic, catalogue and step, and is checked as `module_tutor`. The server resolves only that learner-visible, published topic before allowing an answer. Read-aloud through `ai-coach` is not checked. |
| New learners' menu list | `seed_role_menu_permission_defaults` writes it. It now includes `simulations`, `robo_assistant`, `live_sessions`, `learning-swot`, `metabase` (it lacked them until 2026-12-11; existing lists were completed). Students enrolled in a college class have their own shorter menu (`COLLEGE_MENU_KEYS`), which does not show SWOT or BI Dashboard. **When adding a learner menu, add its key to this function too**, or every new learner will miss it. |
| Enforcement | **On for UAT and PROD since 2026-12-11** (`PLAN_ACCESS_ENFORCE=true` in `functions-secrets.env`): a denial returns 403 and is logged as `plan_access_denied`. Not set on DEV (log only). To switch off: remove the line and recreate the functions container. A failing check never blocks (logged as `plan_access_check_failed`). |
| Admin UI | Subscriptions uses one organisation filter for the nine views above. Effective access calls `billing_effective_access(scope)`. The legacy `effective_access_report()` returns the all-organisations report. Institute plan pickers offer plans for their organisation type. |

## UAT release check (2026-11-25)

- Migration rehearsed in `BEGIN…ROLLBACK` on `banking_uat` before release: no errors, 0 student tiers changed, 0 institutes
  on a mismatched plan, candidate and trainer core reads unchanged. All four existing plans default to `organization_type` null (both).
- After deploy: table, columns and functions present; `anon` cannot call `my_effective_access`, `authenticated` cannot call
  `has_menu_access`. A signed-in candidate RPC returned its plan breakdown and 65/69 menus allowed.
  `ai-coach` / `ai-practice-interview` boot and return 401 unauthenticated. `/`, `/login`, `/dashboard`, `/pil-admin`,
  `/academic-curriculum` load headlessly with no page errors and no DEV calls.
- Not yet done on UAT: an admin creating a College/Corporate override in the UI and a learner of each type seeing the
  sidebar change. The DEV smoke test for that is `~/banking-checks/org-access/db-smoke.sql` (DEV fixture IDs).

## PROD release check (2026-11-25, v1.1.50)

- Rehearsed on `banking_prod` in `BEGIN…ROLLBACK`: no errors, 0 stored tiers changed, 0 mismatched institutes. Of 2,323
  learners, 1 gains access (college learner beginner → advanced via the institute's plan); nobody loses access.
- Released with the staged-driver method (`/opt/banking/staged-org-access-da3109644/deploy-release.py`): file checksums,
  no DEV/UAT URLs, idle bulk jobs, backup + dump, migration in one transaction, functions + rest restarted.
- After: functions present and grants as on UAT; signed-in candidate RPC returns its plan; `ai-coach` /
  `ai-practice-interview` 401 unauthenticated; `/`, candidate/admin login, `/dashboard`, `/pil-admin`,
  `/academic-curriculum`, `/ai-coach` load headlessly with no page errors and no DEV/UAT calls.

## Access fix and enforcement (2026-12-11, UAT 6231fcf7a, PROD v1.1.123 + v1.1.124)

- Reported on PROD: AI Coach was locked in the menu but opened from Dashboard cards. Only the sidebar applied the rules; pages
  checked sign-in only. The account was a Beginner learner who was also a trainer.
- The module AI Tutor sent the public key instead of the learner's sign-in, so it always failed (401). Fixed, and on for Advanced.
- PROD menu lists before the change: `private.bak_menu_permissions_20261211` (506 of them gained menus, none lost any).
- SWOT and BI Dashboard added to the lists the same day (UAT babb792ef, PROD v1.1.125, database only; lists before: `private.bak_menu_permissions_20261211b`).
- Known: the Free plan does not include Subscription & Plans (kept on purpose, 2026-12-11).
- Checks: `~/banking-checks/college-e2e5/` `preview-menu-rbac.cjs` (`BASE=`), `live-menu-rbac.cjs`, `live-module-tutor.cjs`;
  SQL: `supabase/tests/menu-access-defaults.sql` (DEV database only).
