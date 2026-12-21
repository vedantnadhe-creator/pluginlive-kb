# Corporate Assessment Dashboard (LIVE on DEV + UAT since 2026-08-27)

The corporate portal's assessment surface: a cockpit dashboard, an assessments
list, a per-assessment detail page and a full schedule, all in
`corporate-react-v2` under `/v2`, backed by ten new read endpoints on
**`corporate-node`** (the v1 API), not `corporate-node-v2`.

**Creating** an assessment is a separate story: the Create-Assessment wizard
(`/v2/assessments/new`) does NOT go to corporate-node at all — it reuses
**admin-node's existing `/assessment/*` endpoints**. See
[Creating an assessment](#creating-an-assessment-the-float-wizard) below.

| Screen | Route | Feeds from |
|---|---|---|
| Dashboard | `/v2/dashboard` | `dashboard/v2/summary`, `dashboard/v2/assessment`, `dashboard/v2/filters` |
| Assessments | `/v2/assessments` | `assessments/v2/list`, `assessments/v2/candidates` |
| Assessment detail | `/v2/assessments/:id` | `assessments/v2/:id/{overview,candidates,candidates/report}` |
| Schedule | `/v2/schedule` | `dashboard/v2/schedule?from=&to=` |
| Usage widget (top bar) | both primary screens | `assessments/v2/usage` |

The Assessments sent / taken KPIs (and their all-time figure and per-type breakdown) count **role-evaluation assessments too** (`CorporateDashboardV2.getSummary`, `getPartCandidateGrain({ roleEvaluations: true })`, since 2026-11-11). Active assessments and the lists stay standalone-only. The Usage widget counts the current pack, so the two numbers differ.

All are `GET`, namespaced `/corporates/:corporateId/...`, `isPrivate: true`.

## Why corporate-node and not corporate-node-v2

Corporate assessment data lives in the `assessment` schema, not `corporate`.
`corporate-node-v2` pins `search_path=corporate` and hand-authors its Kysely
types, so cross-schema analytics fight it. `corporate-node` already owns
corporate identity, the corporate JWT and `FeatureAccessService`, and already
reads across schemas (`FeatureAccessService` → `admin.feature_config`,
`JobRoles.js` → `student.education_profile`). The analytical SQL was ported in
from institute-node's TPO Dashboard v2 rather than reused in place.

## The feature gate is accessLevel, not feature_config

`corporate.corporates."accessLevel"` is the switch admin already sets on
**Feature Access → Corporates → ASSMT.** (`admin.<env>/assessmentAccess`):

| accessLevel | ATS | Assessment |
|---|---|---|
| 1 | yes | no |
| 2 | no | yes |
| 3 | yes | yes |

`FeatureAccessService.isAssessmentEnabledForCorporate` reads it and surfaces it
as `ASSESSMENT` on the existing `GET /corporates/:id/feature-access`. **No
`admin.feature_config` row and no schema change** — a second parallel switch
would let an admin turn the menu on for an account with no subscription. Fails
closed on any error.

### v2 Dashboard for ATS-only companies (accessLevel 1)

The v2 `/dashboard` (corporate-react-v2) opens when the user has **"View
dashboard & assessments"** OR the company has the **ATS** module
(`modules.ats` from `GET /api/me/access`). `useDashboardAccess` decides which
views show: **All** needs both, **Assessment** needs the permission, and
**Application Tracking** needs ATS. If only one view is left, the tab switch is
hidden. So an ATS-only company sees the Dashboard nav item and lands on
Application Tracking. Without assessment access the page loads only
`/api/dashboard/filters` (the FY picker), plus the ATS payload
(`/corporates/:id/dashboard/v2/application-tracking`, which has no assessment
gate). It skips the summary/assessment calls, the usage pill and the
"Updated" stamp. Before this (fixed 2026-12-04, corp-react-v2 `a1e4286c` DEV /
`59b1841c` UAT) the gate required the permission and bounced ATS-only users to
`/roles`. A user with neither module goes to Manage Users, or sees the
no-access state if they can't manage users either. Nav: `orCompanyModule: "ats"`
on the Dashboard leaf in `src/config/nav.tsx`.

### The v1 menu item needs BOTH gates, and RBAC had to be bypassed

`src/modules/Nav/navItems.js`'s Assessments entry carries
`requiresFeature: 'ASSESSMENT'` and points at `/v2/dashboard` when
`CORPORATE_V2_ASSESSMENTS_ENABLED === 'true'`.

**`PermittedNavItems` hid it for every corporate, forever.** That check passes
only when the user holds a permission whose `screenName` matches the item's
`navTitle`, and there is **no ASSESSMENTS screen in the CORPORATE journey** —
`admin.screens` has DASHBOARD, ROLES, USERS, REPORTS, SETTINGS, ACTIVITY LOG,
INTERVIEWER DASHBOARD and JOBROLES. Items declaring `requiresFeature` are now
exempt from the screen check (`src/utils/permissionsValidation.js`); their gate
is the subscription. To reintroduce per-user RBAC, add an ASSESSMENTS screen row
and drop `requiresFeature`.

`CORPORATE_V2_ASSESSMENTS_ENABLED` is **deliberately separate from
`CORPORATE_V2_ENABLED`** — one flag governing both is what previously dragged
Roles into v2 by accident. It lives in `.env` / `.env.uat`, which are gitignored,
so it must be set per box or the item falls back to the legacy `/assessments`
screen (the safe direction).

Roles now points back at v1 `/rolePage` on **both** ends — v2's sidebar bridges
to v1 too. Flip one without the other and the two sidebars point at each other.

## Data model traps

- **Corporate windows are IST wall-clock stored as UTC.** Compare against
  `NOW() + INTERVAL '5 hours 30 minutes'`, and emit dates re-tagged `+05:30`
  (`istIsoOf`). `.toISOString()` shifts every date by 5h30m in the UI.
- **Candidate validity is group-level configuration with a candidate-level
  result — and it is optional (DEV + UAT since 2026-09-18).**
  `mix_match_groups.assessment_validity_days` stores the positive number
  entered in Create/Manage, or NULL when the field is left blank. With a value,
  a candidate closes at
  `min(group end, max(group start, assignment created_at) + validity days)`;
  adding someone later starts their validity from that later assignment time,
  while the overall assessment end remains a hard cap. NULL (blank, cleared, or
  an older group) means every candidate keeps access until the assessment end
  date — the same rule the legacy overall window used. Invite links and both
  standard and AI Interview launch gates use the same deadline
  (`student-node/app/helpers/assessmentWindow.js` falls back to the map end
  when `validityDays` is not a positive integer). Per-candidate rule DEV + UAT
  2026-09-09; optional validity DEV + UAT 2026-09-18; PROD pending both.
- **Validity may not outlive the assessment end (DEV + UAT 2026-09-30, PROD
  pending).** Rule: with a validity set, an invite sent at time T needs
  `T + validity <= end`. Enforced in the UI AND in the corporate-react-v2 BFF
  (both call `src/lib/assessments/validityGuard.ts`, so they can't drift):
  - *Add candidates* (Live/Upcoming only): the drawer holds the add behind a
    warning dialog listing the affected names (max 5, "+N more") and the
    earliest end date that works. The dialog shows start (read-only) → end
    (editable); "Extend assessment end date" is enabled only once the end
    moves and saves via `PATCH /api/assessments/[id]` → admin-node
    `PUT /assessment/details` (end only). Users without Manage permission see
    it read-only with Dismiss. Server side: `POST /api/assessments/[id]/candidates`
    answers **409** using `validityDays/endsAt/status` from the ownership
    overview read it already makes.
  - *Create* (wizard 0.1.2-bugfix.5): validity counted from
    `max(start, now)`; the Schedule step shows "Use N days or fewer, or extend
    the end date" and blocks Save. Server side: `POST /api/assessments/mix-match`
    answers **400**.
  - No admin-node change: admin-node still clamps the per-candidate deadline to
    the end, so older callers are unaffected.
  - Releases: corporate-react-v2 DEV `df6f74f`, UAT `14b944c` (cherry-picks of
    `0d682d7 742c1c3 d0e4eef eba04ce f0156db df6f74f`).
- **A float is one row per type**, tied by `mix_match_group_id`. Identity is
  `COALESCE(mix_match_group_id, assessment_corporate_map_id)`; a one-part group
  keeps its own map id and type. `:id` resolves either form.
- **No `draft` or `cancelled` status exists** — a corporate assessment does not
  exist until floated and cannot be cancelled. Those tabs are removed from the
  list.
- **No schedules, departments, passing years or campuses.** Every float is
  `one_time`; the week rail and schedule key on the **open window**, not the
  start date, or an assessment open all week appears on no day.
- **"Taken" means COMPLETED — `submitted = true`. A dropout is not a take.**
  Two predicates in `helpers/corporateAssessmentSql.js` govern every v2 number,
  and which one you reach for is the single easiest thing to get wrong here:

  | predicate | SQL | use it for |
  |---|---|---|
  | `ATTEMPTED_PREDICATE` | `submitted OR attempted` | scores, times, reports |
  | `COMPLETED_PREDICATE` | `submitted` | **every completion count** |

  A DROPOUT row carries `attempted = true, submitted = false`, so anything
  counted off the attempt predicate credits people who opened the paper and
  walked away. These were **one** predicate (`TAKEN_PREDICATE = submitted OR
  attempted`) from 2026-09-01 to 2026-09-08, deliberately aligned to admin v1
  so the two screens would stop disagreeing — meesho/UAT read 40 against
  admin's 48, the gap being exactly its DROPOUT rows. That alignment made v2
  **wrong**: the dashboard's "Assessments taken" card read 72/165 (44%) for
  Sailesh Testing Sprint 25, whose candidates had actually finished 47 (28%),
  and every per-type ratio beneath it was inflated the same way (Aptitude 22 vs
  14, Communication 19 vs 13, AI Interview 19 vs 12, Role Based 12 vs 8). The
  same conflation inflated the assessments list's **Completed** column and the
  detail page's **completion funnel**. Split on 2026-09-08.

  **This now diverges from admin v1 on purpose.** Admin's corporate drill-down
  (student-node `TpoDashBoard.getAssessmentStatesForCorporate`) still counts
  `attempted = true` and therefore still over-reports; **admin v1 needs the
  same fix**. Until it gets one, v2 reads lower than admin for any corporate
  with dropouts — v2 is the correct number.

  Two things deliberately stay attempt-based, and neither is a bug:
  - **Scores and times.** A dropout is scored on what they did answer, so
    excluding them from an average discards real marks.
  - **The attempt-rate bands** ("80% or more attempted", "Yet to attempt") and
    the detail page's `started` count — opening a part *is* an attempt.
  - **Reminder recipients** (`getPendingRecipients`). Switching that to the
    completion predicate would start mailing every dropout on the roster; who
    gets contacted is a product decision, not a counting fix.
- **KPI counts are per (float, PART, candidate).** Folding to the float first
  and fanning its types back out credits every candidate with every type on the
  float the moment they submit any one part — that read AI Interview 26 taken
  on DEV where 12 interviews existed, under a headline that disagreed with its
  own tooltip.
- **`students.full_name` is empty on a large share of rows** — the real name is
  in `first_name` / `last_name` (every candidate on UAT's machine_learning
  fresher assessment is a "John Doe" or "Jane Smith" stored that way). Reading
  full_name alone falls through to the email fallback and the roster prints the
  address twice: bold as the name, muted as the email beneath it. Resolve names
  through `CANDIDATE_NAME_SQL` (helpers/corporateAssessmentSql.js), which tries
  full_name, then `CONCAT_WS(' ', first_name, last_name)`, then the email, and
  takes an optional aggregate for callers that GROUP BY the email. **Search must
  use the same expression** or typing a name the row is visibly displaying finds
  nothing.
- **Duplicate `student_personal_profile` rows fan every profile join out.** The
  same email can hold 2-4 profiles (a duplicate-creation race; four meesho
  candidates do). A plain `LEFT JOIN spp … LEFT JOIN students` therefore
  over-counts: the candidate list reported **75 candidates on a roster of 67**
  and printed those four twice, and the detail roster inflated
  `parts_held`/`parts_submitted` the same way. Join through
  `STUDENT_PROFILE_LATERAL` (helpers/corporateAssessmentSql.js) — newest
  profile, `LIMIT 1`, `LEFT JOIN LATERAL … ON TRUE` so an email with no profile
  is still listed.
- **Score breakdowns are NOT all in the `sections` table.** Communication and
  Role Based write one row per section there; **Custom Assessment** keeps its
  sections in `custom_assessment_scores.section_wise_stats` (jsonb OBJECT keyed
  by section name) and **Aptitude** keeps its categories in
  `aptitude_scores.statistics.categories`. Both were missed by the section
  union, so the report drawer showed "Breakdown unlocks once the attempt is
  scored" on fully scored attempts until 2026-09-01. Three traps when reading
  them: `statistics` is `json` on UAT but `jsonb` on DEV (cast `::jsonb`);
  `jsonb_each`/`jsonb_array_elements` error on the wrong type and a `WHERE`
  guard runs AFTER the lateral, so the type check must sit inside the call; and
  Aptitude uses negative marking, so clamp with a `CASE` — a bare
  `GREATEST(0, LEAST(100, …))` ignores NULL and scores a zero-mark category 100.
- **Communication totals use the report formula, never a flat section average.**
  `helpers/assessmentScoreSql.js` weights Speaking 0.4, Reading 0.2,
  Listening 0.1 and Writing 0.3; Writing is the mean of its four applicable
  subsections (Email Writing or Dictation according to `is_email_writing`). A
  restricted `enabled_sections` set renormalises the enabled group weights.
  Retakes replace the original attempt and duplicate section rows collapse with
  `MAX`. This is the same calculation used by the candidate PDF; the previous
  `AVG(communication_scores.score)` made one UAT attempt read 53% in the portal
  but 33.76/100 in the PDF.
- **A Communication CEFR rung is relative to the question set, not a percentage
  band.** The candidate endpoint returns `byType[].level`, preferring a stored
  `progression_history.assessment_cefr` and otherwise mapping the unrounded
  weighted score against `assessment_sets.cefr_level` with the report's ladder
  and cap. The detail doughnut, its level filter, and the candidate drawer use
  that server value. Other assessment types, and Communication sets without a
  CEFR value, continue to use their client-side score bands.
- **Custom Assessment and Aptitude carry real per-section weights**
  (`total_marks` per section/category), so their breakdown bars are weighted by
  marks. Every other type gets an equal split, because its scorer's weighting is
  not stored and an invented one would be a guess dressed as fact.
- **AI Interview scores are one row per SESSION** (up to 2 per assignment) —
  pre-aggregate or every count inflates. Its competency breakdown lives in
  `parameter_scores` (jsonb, 1-5 ratings, rescaled ×20) on ~2/3 of rows; the
  four `*_score` columns cover only the rest. This is the same five-point scale
  shown in the PDF: 2/5 → 40%, 3/5 → 60%, 4/5 → 80%, 5/5 → 100%.
- **Behaviour has no score**, only levels — never in an average.
- **Never resolve a set with `MIN(created_at)`.** Stray assignments spawn sets;
  read the set actually served via `aas.assessment_set_id`.
- `role_name` / `seniority` come from `assessment_sets` at creation and exist
  only for Role Based and AI Interview. They are **not** the ATS `mapped_to`
  link, which is populated on ~2% of production floats. Aptitude and
  Communication carry a **level** instead of a role — Aptitude's `difficulty`
  tier, Communication's `cefr_level` — surfaced as `typeDifficulty`. The detail
  page's "Assigned level" and the Total Candidates card's "Assigned for …" read
  `assignedLevel` first and fall back to that map, so those two types show a
  level rather than a blank; the Role row is dropped entirely when there is no
  role.

## The type legend is subscription-scoped

The list's type legend and the Filters panel's **Assessment type** options show
only the types the corporate is SUBSCRIBED to, not all six the platform
supports. Before 2026-09-08 they enumerated the fixed six, so a corporate on
Communication + Aptitude was shown Role-Based, AI Interview, Behavior and
Custom sitting permanently at 0 and could filter by types it cannot float.

Subscriptions live in `assessment.subscribed_corporates` and already reach the
browser on the usage payload (`getUsageQuota` returns one `breakdown` entry per
subscribed type), so `visibleAssessmentTypes` in `lib/assessmentTypes.ts`
narrows the supported six to that set — no extra endpoint.

Two deliberate widenings, so the UI never claims LESS than the truth:

- An unanswered or failed usage call falls back to the full supported list. An
  empty legend reads as broken, and hiding types on a fetch failure is a worse
  lie than showing one too many.
- The set is unioned with the types the corporate's own assessments actually
  carry, so a lapsed subscription cannot hide a type whose rows are still
  listed under the legend.

Order always follows `CORPORATE_ASSESSMENT_TYPES` so the row never reshuffles.
Backend types the product has no UI for (`Cognitive`, `Tech_MCQ`,
`Tech_Coding` — real subscriptions on UAT) are still dropped by that list.

### Attempt rate and assignment ordering (DEV + UAT, 2026-09-11)

The assessments list displays **Attempt Rate** using `started / assigned`.
`GET /corporates/:corporateId/assessments/v2/list` returns `started` alongside
`assigned` and `completed` in the existing list response. Counts are per
normalized candidate email within each float: `started` requires at least one
part with `submitted OR attempted`, while `completed` requires every assigned
part to be submitted. The tooltip retains the UI's three-way breakdown:
completed, started-but-not-completed (labelled Dropped off), and not started.
The middle category therefore includes partial/in-progress attempts; it is not
an exact count of the `DROPOUT` status enum.

The frontend consumes the current list response directly. It no longer makes
one overview request per assessment or keeps a module-level attempt-count
cache that can outlive a refresh.

`GET /corporates/:corporateId/assessments/v2/:id/candidates` now returns
`addedAt`: the earliest assignment `created_at` across that candidate's float
parts, serialized as a genuine UTC ISO instant. Legacy candidates with no
assignment timestamp receive `null`. It also returns `takenAt` — the newest of
the candidate's start/submit instants across the float's parts, `null` until they
open it. **Since 2026-09-16 (DEV+UAT) the roster is ordered by last attempt:**
`ORDER BY last_taken_at DESC NULLS LAST, added_at DESC NULLS LAST, name, email` —
whoever just sat it is on top, candidates who never opened it trail newest-assignment
first, and the client's default sort (`lib/assessments/rosterOrder.byLastAttempt`)
mirrors the same rule so page boundaries and on-screen order agree. Before that both
layers ordered by `addedAt`. **Gotcha (2026-09-17/18):** a file-level re-land of
`CandidatesTable.tsx` (`a003a7f`) silently put the added-time sort back while
corporate-node kept paging by last attempt, so the roster showed never-opened
candidates above the latest finisher again; re-landed 2026-09-18 with
`tests/roster-default-order.test.ts` guarding the wiring. The detail hook uses these dates directly from each roster page;
it no longer calls the admin-backed `candidates/added-at` report endpoint.
Existing corporate ownership checks and pagination remain in place. No schema
migration is required.

The corporate UI commit also makes filter values individually removable and
renames the schedule surface to Assessment Calendar and the dashboard panel
to Active Assessments. These labels reuse the existing APIs.

### Candidate drawer download icon is back, for every attempted candidate (DEV + UAT, 2026-09-18)

`0c4538b` (2026-09-17) removed the drawer-header `ReportDownloadMenu` "as not needed for
now"; product wants it. Restored by `9d8f92a` (DEV; UAT merge `d27864f`) with one change:
the icon used to render only when the legacy per-type breakdown fetch (`report`) came back
non-empty, and that endpoint is flaky, so some attempted candidates had no download at
all. The menu's parts now come from the roster's `candidate.byType`, so any attempted
candidate gets the icon. PDF parts go through `/api/assessments/[id]/candidates/report/download`
(student-node's PDF path); a Custom part resolves to the candidate-scoped Excel sheet
(`…/candidates/export?selectedEmails=[…]`) inside the same menu. Regression:
`tests/candidate-report-download.test.cjs`. PROD unchanged.

**PDF filename = candidate name** (corporate-node `594c32eb` DEV, UAT `58e8b1f4`,
2026-09-28; PROD pending). The download is saved as `<Candidate Name>-<Type>-report.pdf`
(was `assessment-report-<Type>.pdf`, which QA flagged). corporate-node's
`downloadCandidateReport` sets it in `Content-Disposition`; `getReportTargets` returns
`candidate_name` via `CANDIDATE_NAME_SQL` (full name → first+last → email, same as the
roster). The header carries an ASCII-slug `filename="…"` plus RFC 5987 `filename*` so
non-latin names can't `ERR_INVALID_CHAR` 500. Gotcha: the drawer's `ReportDownloadMenu`
reads only `filename="…"` and prefers it over its own fallback, so the server header
is the single source of the saved name (accented letters become `-`) — **except the
Custom Excel sheet**: admin-node names that export after the whole assessment
(`<Assessment>_<Type>_<date>.xlsx`), so since 2026-10-06 (corporate-react-v2 `534000a`
DEV, `6891a1d` UAT; PROD pending) the drawer ignores the header for Excel parts and saves
`<assessment>-<candidate>-report.xlsx` from its own `fallbackName`.

**Custom duration** (corporate-node `72cfd742` DEV, `33987f4f` UAT, 2026-10-06; PROD
pending). `CorporateAssessmentV2.getPartMetadata` — the one query behind the list, the
detail/Manage drawer and the dashboard week rail/schedule — now reads a Custom part's
clock as `SUM(custom_assessment_config.time_in_minutes)` over the served set's
`custom_config_set_map` rows (the same sum student-node's `MixMatchJourney` gives the
candidate). Before this, Custom had no stored or derivable duration and every Duration
cell for a Custom float was blank.

### Assessments list reads in ms (corporate-node DEV+UAT 2026-09-28, PROD pending)

`GET /corporates/:corporateId/assessments/v2/list` took ~800ms on PROD (2.4s for
the largest UAT corporate, 292 floats). Its `per_candidate` CTE joined
assignments with `aas.assessment_corporate_map_id::text = ANY(f.map_ids)`: the
text cast defeats `idx_aas_corporate_map_status`, so **every float seq-scanned
the whole `assessment_assigned_students` table** (292 × 61k rows on UAT; cost
grows with the table, not with the corporate's size).

- `float_rows` now also aggregates `map_uuids` (native `uuid[]`) and the join is
  `aas.assessment_corporate_map_id = ANY(f.map_uuids)`. `map_ids` (text) is still
  what the response/`getPartMetadata` key on — output shape unchanged.
- `getPartMetadata` params cast `= ANY($1::uuid[])` (same rule as the detail page).
- `ORDER BY COALESCE(created_at, starts_at) DESC, float_id` — the tiebreaker makes
  same-minute floats order deterministically (previously plan-dependent).

UAT, three largest corporates: 2428→130ms, 928→49ms, 769→34ms; every row
identical to the old query. corporate-node DEV `7e0ae4e9`, UAT `d237b832`.
institute-node's `/v2/list` copy still has the `::text = ANY` join.

### Detail page reads in ms, not seconds (backend DEV+UAT+PROD; frontend DEV+UAT 2026-09-23)

The L2 assessment detail page (`/v2/assessments/:id`) sat on its skeleton for
~7s on UAT (148 candidates) — three upstream causes, all in `corporate-node`:

- `SCORE_JOINS` (`app/helpers/assessmentScoreSql.js`), shared by every
  `CorporateAssessmentDetailV2` read, aggregated the **whole**
  `communication_scores` table into a derived `GROUP BY` on every call — the
  planner can't push the caller's map-id filter through a `GROUP BY`, so a
  148-candidate roster paid for all 35k UAT rows (86k on PROD), ~470ms per
  query × three queries a page. Rewritten as `LEFT JOIN LATERAL` correlated on
  the outer `aas` row, so each lookup probes the `assessment_assigned_id`
  index per candidate instead.
- `aas.assessment_corporate_map_id::text = ANY($1)` cast defeated
  `idx_aas_corporate_map_status` and seq-scanned assignments; now
  `= ANY($1::uuid[])`.
- Postgres JIT was compiling these expression-heavy reads before running them
  — 3.3s of a 3.4s roster query on DEV. `getPrismaInstance()`
  (`app/helpers/utils.js`) now appends `options=-c jit=off` to the datasource
  URL for every session this service opens (code-level, not an env var — no
  `.env.*` change needed).
- The roster row's `addedAt` gained admin-node's own fallback
  (`invite_sent_at` → `created_at` → the map's `start_time`) — the value the
  frontend used to fetch separately.

Roster query 720ms → 9ms, overview 649ms → 5ms (UAT, `EXPLAIN ANALYZE`).
corporate-node deployed DEV `82463576`, UAT `2edf4de4`, **PROD**
`release-v1.39-hotfix-13` (2026-09-21).

**The frontend half shipped five days later, and until it did the page was
still ~7s.** `corporate-react-v2`'s detail hook kept fetching the BFF route
`/api/assessments/[id]/candidates/added-at`, which pulls admin-node's *entire*
`/assessment/details` payload for the whole roster and reduces it to one date
per email — 7.0s of a 7.1s page load on PROD, measured 2026-09-23 on a
141-candidate float. It also **gated first paint**: the hook awaited
`Promise.all([overview, settings, added-at])` and only then fetched
`candidates?page=1`, so the 101ms roster call queued behind the 7s one. Its
only consumer was the roster's sort tie-break (`lib/assessments/rosterOrder.ts`)
— `addedAt` is not a column — and it *overwrote* the `addedAt` corporate-node
already puts on every row.

`useAssessmentDetail.ts` now fetches overview + settings + roster page 1 in
**one** round and the `added-at` BFF route is deleted; first paint is bounded by
the slowest of the three (settings, ~1s) instead of two serial rounds. Guarded
by `tests/assessment-detail-first-paint.test.ts`, which fails if the read creeps
back. Deployed DEV `771457e`, UAT `72b8c99` (2026-09-23); **PROD pending — the
frontend fix is NOT on PROD**, so `corporate.pluginlive.com` still pays the 7s.

Not a UI/bundle problem: the page already renders a skeleton, so `next/dynamic`
lazy-loading moves none of this — the wait was a blocking network round-trip
before any data existed.

Still client-side on this page, and still requiring the WHOLE roster to be
loaded (`ROSTER_MAX_PAGES` = 50 pages × 100): search, sort, the filter panel's
faceted counts, the levels doughnut and the KPI cards (avg/max/min time,
dropped-off, per-type bar) are all derived from the fully-loaded rows. Moving
the table to server-side paging therefore cannot be done alone — every one of
those derivations has to move server-side in the same change, or they silently
become statistics of the first page. The Roles screen
(`roles/_hooks/useRoles.ts` + a server-side `useInfiniteScroll`, backend
`facets` surfaced as-is) is the in-repo pattern for that shape.

### Active Assessments are listed newest-created first (DEV + UAT, 2026-09-18)

`CorporateDashboardV2.getAssessmentBlocks` (`dashboard/v2/assessment`) used to
order the Active Assessments panel by `candidatesAssigned` descending, and its
"no active float" fallback picked the five most recently *ending* floats — so a
freshly created assessment sank below older, bigger ones. The float CTE now
carries `MIN(acm.created_at) AS created_at` and the fold sorts every float by
`createdAt DESC` (falling back to `starts_at` for legacy maps without a
creation timestamp, then id for a stable tie-break). The active filter and the
five-item recent fallback both take that order, so the last assessment created
is the first shown, matching the assessments list. Coverage:
`test/corporateDashboardV2.spec.js` "assessment ordering". Deployed DEV
`a776a3bb`, UAT `bef4aa2e`; PROD pending.

### Roster checkbox: one box, and page CSS class names must not clash (DEV + UAT, 2026-11-27)

The roster's select checkbox drew **a box inside a box** once the user had opened any
Roles page first. Cause: Next.js route stylesheets are global and **stay in the
document after a client-side navigation**. The roster's wrapper `label.tcbx` and
`roles/[id]/role-page.css`'s `input.tcbx` (18px bordered box) shared the name, so
after visiting Roles both rules applied to the roster's wrapper. Bug since 2026-07-25
(`1ef2928`, the Roles style).

Fix (corporate-react-v2 `32bda55` on Development, cherry-picked to UAT as `b0f6de8`):
the roster class is renamed `.acbx` (`assessments/[id]/assessment-detail.css`,
`CandidatesTable.tsx`). `prebuild` now runs `scripts/check-css-class-collisions.mjs`,
which **fails the build when a class is newly styled as the leading selector in more
than one stylesheet under `src/app`**. Existing shared classes are frozen in
`scripts/css-class-collisions.baseline.json`. To fix a failure, rename the page-local
class or move a shared atom into `src/styles/ds/` (not scanned). After a deliberate
change, regenerate with `node scripts/check-css-class-collisions.mjs --write`.

Gotcha: **the baseline is per branch.** UAT still has 7 shared classes that
Development has since removed (`.applied*`, `.fchip`, `.filterbar`, `.ma-card`), so the
Development baseline failed the UAT build. The UAT commit carries a baseline regenerated
from UAT. When you cherry-pick to UAT or PROD, run the check there and `--write` if
only pre-existing clashes are reported.

### Sorting the roster is a three-state cycle (DEV + UAT, 2026-09-08)

A score column cycles **ascending → descending → newest assignment first**. It used to toggle between the two directions only, so the first click on
any column discarded the default order for the rest of the visit — there was no
third click to get back to it and a reload was the only way out.

The first click sorts **ascending**, where it previously jumped straight to
descending. Descending-first guesses at intent, and the chevron drawn on the
header points up, so the control now does what its own glyph says.

The third state is announced rather than hidden: the button's accessible name
describes the NEXT click ("Sort by Aptitude, descending" → "Stop sorting by
Aptitude") and the `<th>` carries `aria-sort`. A cleared-sort state nobody can
see is a state nobody uses, and without the label it is unreachable for a
screen reader.

`SortHeader` is used **only** by the assessment detail page's candidates table
(`_components/SortHeader.tsx`); other tables have their own sort and were not
touched. Guarded by `scripts/check-sort-cycle.mjs`, which lifts the real
handler out of `CandidatesTable.tsx` and runs it against fake setState calls —
it asserts the cycle BEHAVES, so a rewrite that keeps the words and breaks the
transitions still fails.

### A candidate's time is a SUM; the assessment's KPI is an AVG (DEV + UAT, 2026-09-08)

Two different metrics that both used to be called an average, one of them
wrongly:

| Where | What it is | SQL |
|---|---|---|
| A candidate's own time (roster row, drawer's Performance band) | their **TOTAL** across the float's parts | `SUM(TIME_TAKEN_EXPR)` → `timeTakenMinutes` |
| The assessment's "Avg Time Taken" KPI card | a genuine average **across candidates** | unchanged — it now averages each candidate's total |

`getCandidates` (corporate-node `CorporateAssessmentDetailV2`) computed
`AVG(TIME_TAKEN_EXPR)` per candidate, so a mix-n-match candidate's time
*shrank the more types the float bundled* — five parts totalling 143 minutes
were reported as 29. Identical to the old value on a single-type float, where
there is only ever one part to sum, which is why it went unnoticed.

The field was **renamed `avgTimeMinutes` → `timeTakenMinutes`** so the name
cannot keep asserting something the value is not. Verified against real UAT
rows: 5-part floats read 143/140/68/56 minutes as totals against 29/28/14/11
as per-part averages.

**The frontend and backend halves must ship together.** The candidate app reads
`c.timeTakenMinutes`; a corporate-react-v2 build carrying that on top of a
corporate-node that still emits `avgTimeMinutes` gets `undefined` — the roster
time and the assessment's Avg Time Taken KPI both fall back to "—" with no
error anywhere. That mismatch was live on UAT between the two deploys on
2026-09-08.

### The dashboard's level tabs use the same rule (DEV + UAT, 2026-09-08)

**Candidate Distribution by Levels** (`dashboard/_components/Competency.tsx`)
had the same bug one screen over: it enumerated all four *laddered* types, so
the UAT corporate "demo replica knack rcm" — subscribed to Aptitude (112/1000)
and Communication (113/1000) and nothing else — was given Role-Based and AI
Interview tabs that open onto a ladder which can never fill, directly beneath
a usage widget listing the two types it actually has.

Same helper, same two widenings. Two filters now stack:

1. the type must HAVE a ladder (`COMPETENCY_TYPES` — Custom and Behavior have
   no levels defined, so a tab could only ever be empty), and
2. the corporate must be subscribed to it (or have candidates on it).

**The active tab is derived, never stored.** The tab list only exists once the
usage call answers, so the default selection (`COMPETENCY_TYPES[0]`, Aptitude)
can name a type this corporate turns out not to have. It falls back at render
time — `tabs.includes(picked) ? picked : tabs[0]` — rather than being corrected
by an effect, which would render the wrong ladder for a frame first. When a
corporate has none of the laddered types the tab bar is not rendered at all.

Guarded by `scripts/check-competency-subscribed-tabs.mjs` (8 checks).

## Usage pack — live upstream, re-read on tab focus (DEV + UAT, 2026-09-08)

`assessments/v2/usage` reads `assessment.subscribed_corporates` on every call
and nothing on the path caches: `corporateNodeGet` and the widget's own fetch
both send `cache: "no-store"`, and corporate-node holds no cache. Verified end
to end on DEV — an admin `POST /assessment/assignSubscription` changing a
type's limit was visible on the very next read of both corporate-node and the
BFF.

The staleness was in the browser. `useUsageQuota` fetched once on mount, so an
admin editing the subscription in ANOTHER tab left the widget showing the cap
it had read when the page loaded — indistinguishable, to the recruiter, from
the platform ignoring the edit. It now also re-reads on `visibilitychange`,
i.e. when the tab comes back to the front.

Two ways an admin edit still legitimately shows nothing, both by design:

- **Types outside the corporate six.** `app/api/assessments/usage/route.ts`
  filters the backend catalogue through `isCorporateAssessmentType` and
  recomputes `used`/`total` from what survives, so editing `Cognitive`,
  `Tech_MCQ` or `Tech_Coding` counts can never move this card.
- **Unlimited types.** `is_unlimited` rows report `total: null` and render
  `∞`; their stored `token_limit` (1000 on every DEV row) is inert, so editing
  the number changes nothing on screen.

Two admin-side traps found while tracing this:

- `POST /assessment/assignSubscription` has `isPrivate: true` **commented out**
  in admin-node `app/routes/assessment.js` — it is unauthenticated, so anyone
  who can reach the admin API can rewrite any corporate's or college's
  subscription. Same for the neighbouring `featureAccess` and
  `getCorporateCompaniesByCity` routes.
- Editing a limit without also setting the contract window renews THAT row's
  `start_date`/`end_date` to now + `durationDays` (365). Only the changed row
  moves, so a corporate's types drift onto different expiry dates and the
  card's "ending on" (the latest `end_date`) jumps with them.

## Export Sheet

The roster's bulk-bar Export Sheet streams the SAME Excel the admin side
produces: `POST /corporates/:id/assessments/v2/:id/candidates/export` proxies
admin-node's `/assessment/exportStudentData` with `entityType=corporate`.
Columns: Name, Email, Phone, Sent/Start/End dates, Status,
Delivery Status, Delivery Issue, Overall Score, Verdict (plus a % column per
type and its subsection breakdown on a Mix & Match float). It replaced a CSV
the browser built from whatever the table happened to be showing.

**Custom exports v1's Custom sheet (DEV + UAT, 2026-09-30).** Every corporate v2
float is a Mix & Match group, and exporting by group id gave the float summary
(Final Score % / "Custom Assessment %"), not v1's Custom columns. admin-node
(`app/helpers/customExportTarget.js`) now exports the Custom part's own map id when
the group's only part is Custom, or when `assessmentType=Custom_Assessment` is sent
(the drawer's Custom download sends it; corporate-node and the BFF whitelist only
that value). Columns = v1: Name, Email, Phone, Sent/Start/End Date, Status, Delivery
Status, Delivery Issue, Overall %, Total Marks, Gained Marks, Total Questions,
Attempted Questions, Correct Answers, Wrong Answers, `<section> %` per section,
Proctoring Status.

**Behavior exports competency levels (DEV + UAT, 2026-10-01; PROD pending).** A
corporate Behavior float exported Communication's columns (Assigned CEFR Level, CEFR
Level, Speaking/Reading/Listening/Written Ability — all blank). `getAssessmentDetails`'
**corporate** branch never set `isBehavioralAssessment` nor loaded
`behavior_proficiency_scores` (only the college branch did), so `exportStudentData`
fell through its per-type chain to Communication. admin-node `7ba2273` (Development) /
`d97eded` (UAT) mirrors the college branch: the flag is in `assessmentInfo`, and each
scored candidate carries `behaviorProficiencies` {competency → level name}. Columns
now: base columns, one column per competency (e.g. Sales Acumen … Customer
Orientation) holding the level name (Beginner/Apprentice/Practitioner/Master/Expert),
Proctoring Status. Unfinished candidates' competency cells stay blank.

## Delivery column (DEV + UAT, 2026-09-30)

The roster shows each candidate's invite delivery with admin's exact rules
(Opened > **Sent = provider-confirmed delivery** > Processing = handed over,
unconfirmed > Failed = every channel failed; `-` = nothing recorded). corporate-node
`app/helpers/deliveryStatus.js` mirrors admin-node `DeliveryFunnelService` (one
query per page across all float parts; a lookup failure leaves the fields null and
the roster still loads). Hover shows per-channel detail. See
[email-delivery-tracking](../../Assessment/email-delivery-tracking.md).

**Proxied, never called from the browser** — that admin route's `isPrivate` is
commented out, so it is unauthenticated and would export any assessment it was
asked for. `resolveParts` proves the float belongs to the caller first; another
corporate's id 404s (verified on UAT).

**Pass `status=sent`, not the upstream default of `completed`.** The default
silently drops everyone who has not finished — on a 3-candidate float on UAT it
returned 2, omitting the candidate sitting at 0% that the roster plainly lists.
`sent` is the bucket the v2 roster shows, so the sheet matches the table.

**The export is narrowed to the selected rows.** The browser sends the checked
candidate emails as `selectedEmails`; the BFF and corporate-node pass that JSON
list to admin-node, which intersects it (case-insensitively) with the already
tenant-guarded `sent` roster before it builds the workbook. The toast reports
the exported selection count. Omitting/emptying `selectedEmails` is an explicit
empty-sheet request — the UI only shows Export once at least one row is ticked,
it never asks for the full roster implicitly.

**POST body, not a GET query string (DEV + UAT, 2026-09-18).** The Export
button and the candidate-drawer Excel download both used to fire
`GET …/export?selectedEmails=[…]`. A float with a few hundred candidates ticked
put several KB of JSON in the URL; on UAT the proxy closed the connection
outright (`ERR_CONNECTION_CLOSED`) before the request was even answered — a
148-candidate selection on a real corporate float reproduced it. Both browser
callers, the BFF, corporate-node and admin-node now agree on
`POST { search?, selectedEmails }` end to end; the BFF's GET handler is gone
(405). Verified on UAT against the exact failing case: the same
148-candidate selection that 500'd/closed over GET returns 200 with all 148
rows over POST.

**Export filename must be Content-Disposition-safe (DEV + UAT, 2026-09-18).**
`exportStudentData` built the `Content-Disposition` filename straight from the
assessment title. A title with an em dash, middle dot, or other non-Latin-1
character (`BDE — Communication · 56adf4a3`) made Node throw
`ERR_INVALID_CHAR` on the header and the whole export came back 500 — visible
even with a `selectedEmails` list as small as one or three candidates, so it
was easy to mistake for a second selection-size bug. `Assessment.exportStudentData`
now strips the name/type down to `[\w.()&+-]` before building the filename;
`&` and parens survive (`F&E(SelfPickUp)`), an em dash does not.

**Communication exports include both the assigned target and the result.**
`Assigned CEFR Level` is the level used to create the candidate's paper;
`CEFR Level` is the achieved level calculated from the candidate's enabled
communication sections. The Excel writer must trust the section-aware CEFR
already produced by `getAssessmentDetails`; re-checking a fixed Speaking +
Reading + Listening trio incorrectly blanks the result for assessments where
one of those sections is disabled.

**Mix & Match subsection scores (DEV + UAT, 2026-10-30; PROD pending).** Each
part's percentage is now followed by its own breakdown, prefixed with the type:
`Aptitude - Critical Reasoning %`, `Communication - Speaking Ability`,
`Role Based - Coding Score`, etc. Aptitude contributes its three categories;
Communication/Hinglish its four abilities; Role Based its selected sections;
Custom its section percentages; Behavior its competency proficiency levels.
AI Interview retains its summary percentage without parameter columns.
Dynamic Custom/Behavior columns are collected across the selected candidates.
Missing/unscored values are blank and genuine zeroes are preserved.

The fix is in admin-node's Excel writer and
`app/helpers/mixMatchReport.js:mixMatchSubsectionColumns`; the corporate proxy
is unchanged. It reads the `parts[].report` objects the consolidated report
already loaded, with no extra score queries or recalculation. The float used
to skip the per-type column chain and emit only summary percentages and CEFR,
so subsection data was lost only when writing Excel. The existing final/part
scores and Communication CEFR pair remain. Deployed commits: `ba36a49` DEV /
`92b278b` UAT. See `Assessment/admin.md` for the column contract and checks.

**A Mix & Match float carries the CEFR pair too (DEV + UAT, 2026-09-08).** A
float has no single assessment type, so the export's per-type column chain is
skipped entirely and its Communication part came out as a bare
`Communication %` — the level the result is actually read as was missing. The
workbook now appends `Assigned CEFR Level` / `CEFR Level` for every
communication-type part of a float, after the per-part score columns. Detection
mirrors the per-type chain's own fallback (anything that is not Behaviour /
Aptitude / Role_Based / Custom / AI_Interview), so a Hinglish part keeps its
CEFR as well; when a float somehow holds more than one such part the headers are
prefixed with the part name.

The assigned level is read from the candidate's `assessment_sets.cefr_level`,
now joined into `getStudentAssessmentScores`'s per-assignment query and stamped
on the report ABOVE its early return for unscored rows — so it exports for
candidates who have not attempted the part yet, matching the standalone
Communication export. That join also replaced a redundant per-candidate
`findUnique` for the same column. The achieved level is the part report's own
section-aware `cefrLevel`, so a float and the part's standalone export always
agree (verified on real UAT floats: assigned `A2` → achieved `A1`, and pending
rows showing the assigned level with `-`).

**A zero section no longer erases a real level (DEV + UAT, 2026-09-08).**
`getAssessmentDetails` and `getStudentAssessmentScores` blank the achieved CEFR
whenever ANY enabled section scored 0. The candidate's own PDF report, the
corporate dashboard and `corporate-node/helpers/communicationCefr` do not — they
band the attempt's score against the CEFR of the SET it sat. So a UAT candidate
who scored 83% Listening and 85% Writing but 0 on Reading and Speaking (33.76%
overall on a B1 set) read as **A1** on every screen and exported as `-`.

The Excel writer now bands a scored attempt itself, through admin-node's own
`mapCEFRBasedOnQuestionSetAndScore` — the same table those surfaces use — for
both a float's communication parts and a standalone Communication sheet, so the
two can never disagree. It only falls back to that when the upstream level is
blank, so an ungated level still wins. `-` now means exactly one of two things:
the set has no `cefr_level`, or the attempt has no score. The level is never
guessed.

Consequence worth knowing: an attempt scored **0** now bands as A1 rather than
`-`, because that is what the dashboard and the PDF already show for it.

The admin-side assessment-details table still applies the zero-section gate and
will keep showing `-` for these candidates; only the export was changed.

**The Status column speaks the roster's words (DEV + UAT, 2026-09-08).** The
sheet labelled the not-yet-started bucket `Pending`, while every v2 dashboard
chips that same candidate as `Not started` — the row read as two different
states depending on where you looked at it. The export's four labels now match
the chips exactly: `Completed` / `In progress` / `Dropped off` / `Not started`.
Bucket membership is untouched (only the wording), and the export's
completed-only test keys off the same constant so score cells do not shift with
it. The legacy v1 institute and admin candidate lists still say "Pending";
every current app says "Not started". Nothing parses these strings back — the
ATS drive-stage labels in `corporate-node/helpers/evaluationAssessmentOverlay`
are an unrelated vocabulary.

**Deployment correction (2026-09-08):** this feature spans all three services.
The first promotion moved only admin-node, which added the workbook column and
server-side intersection but left the live browser unable to send
`selectedEmails`. The complete DEV/UAT deployment includes corporate-react-v2
(selection query), corporate-node (forwarding), and admin-node (filtering +
workbook). After deploying all three, a real DEV Communication export from a
three-candidate roster with one selected produced one data row and included
both CEFR headers.

## Candidate drawer — General Details and Proctoring

Both tabs render REAL columns only, via
`GET /corporates/:id/assessments/v2/:id/candidates/profile`. Until 2026-09-07
they rendered stand-ins: the mobile was a hash of the email formatted as a
plausible `+91 9…`, and Current location / Highest qualification / Graduation
year were one hardcoded `"Bengaluru, Karnataka / B.Tech, Computer Science /
2025"` shown for EVERY candidate. The whole Proctoring tab was synthesized,
down to a summary claiming *"the candidate switched tabs twice and lost webcam
focus once"* — something a recruiter could reject a candidate over.

Sources, all nullable so the UI shows a dash rather than an invention:

| field | source |
|---|---|
| mobile | `student_personal_profile.contact_number` |
| location | `corr_city` + `corr_state` |
| qualification | `current_course.degree` + `department` |
| graduationYear | `current_course.ended_on` |
| proctoring | `assessment.proctoring_reports` (summary, timeline, per-part bands) + verdict band/score from `assessment.proctoring_assessment_reports` on multi-part floats — one verdict for the whole assessment, same as the roster column; when only one part is requested (a role round) the same grade comes back with `wholeAssessment.partOnly` + `issueParts` so the role view shows it once above the parts (see [Proctoring → Whole-assessment verdict](../../Assessment/proctoring.md)) |
| proctoring.snapshots / snapshotStats / snapshotsPending | every `proctoring_snapshots` row of every attempted part, via student-node `POST /students/assessments/proctoring/snapshots` (see below) |

**Coverage is genuinely sparse and that is the honest picture** — UAT: mobile
11%, city 5%, degree 9%, and 475 of 782 submitted corporate attempts (61%) have
a proctoring report at all. The stand-ins were filling ~80% of it with fiction.

Three data traps, all live in this data:

- `ended_on` is epoch MILLIS of an **IST wall-clock** date and every Postgres
  here runs `TimeZone=UTC`, so reading the year without
  `AT TIME ZONE 'Asia/Kolkata'` buckets a 2027 batch as 2026 — it differs on
  ~half of UAT's rows. See [[passing-year IST off-by-one]].
- `ended_on = 0` means "not set" (1,819 rows) and renders as **1970**; junk
  years exist too (UAT holds a **3989**), so the year is range-guarded.
- **20%** of non-empty `contact_number` values are a bare `"+91"` with no
  number, so a mobile needs ≥10 digits to count as one.

A failed fetch is rendered as "could not be loaded", NOT as "no details on
file" — a network error is not a claim about the candidate's record.

## Candidate drawer — Performance tabs read the real report (DEV + UAT, 2026-09-17)

The Overview / Detailed Analysis / Recommendations tabs render the same
report-v2 Views the `/reports/*` pages use (Aptitude, Communication incl.
Hinglish, Role Based, Behaviour, AI Interview, **Custom** since 2026-09-18,
Mix & Match), and since 2026-09-17 they read **real data**. Until then every `use<Type>Report` hook
merged the candidate's name and section scores over a static `MOCK_REPORT`
and silently fell back to the whole mock when the API failed — a recruiter
could see fabricated question responses and proctoring flags for a real
candidate.

Pipeline (one call per candidate, all parts at once):

| hop | route | what it does |
|---|---|---|
| student-node | `POST /students/assessments/reportV2` `{assessment_assigned_id, student_id}` → `{type, report}` | `Assessment.generateReportV2` builds the **same template model the PDF renders** (`_build<Type>ReportData`; Role Based / AI Interview / Behaviour were split out of their PDF generators for this) and `helpers/reportV2Mapper.js` maps it to the report-v2 contract. PDF and screen can never disagree on a number. |
| corporate-node | `GET /corporates/:id/assessments/v2/:id/candidates/report/full?email&type` → `{title, overall:{score, level, parts:[{type, score}]}, reports:[{type, status:"ready"\|"unavailable", report\|reason}]}` | Tenant guard = `getReportTargets` (same readiness reasons as the PDF download: still scoring / never finished / no student profile). Every type incl. Custom is served. `overall` (2026-09-18) is the candidate's float-wide score — **the same mean the roster row, its level band and the score filter use** (`getCandidateOverallScore`: AVG of `SCORE_EXPR` over attempted parts, Behaviour absent because it has no percentage). Hinglish arrives as type **Communication**. |
| corporate-react-v2 | BFF `/api/assessments/[id]/candidates/report/full`; `lib/reports/useCandidateFullReport` + `pickPart` | Hooks return `loading \| ready \| unavailable \| error`; the Views render `ReportStateNotice` with the server's reason. The design mocks survive **only** for a `/reports/*` page opened with no `assessmentId`/`email`. |

What the mapper carries per type: Aptitude categories/topics/difficulty split;
Communication sections with per-question rows (Speaking video and Reading
audio are presigned from `student_answers.object_key`, purged objects skipped),
CEFR from the PDF's `computedCefrLevel`, and the PDF's band-based improvement
suggestions as Recommendations (templated text driven by the real section
scores — Communication has no stored per-candidate AI recommendations);
Role Based MCQ (option ids resolved to text) / Subjective / **Video** / Coding
with test cases plus the stored comprehensive feedback; Behaviour competencies,
behaviours, strengths/weaknesses, matching roles; AI Interview verdict,
parameters, transcript, speech, strengths/concerns, partial-interview and
language-switch notes (unscored sessions print the reason, never a 0).

Gotchas:

- Hinglish's Video Response metadata is a **flat** shape (`transcript`,
  `fluency`, `vocabulary`, `clarity`, `ai_feedback`), unlike English's nested
  `detailed_analysis` — the mapper special-cases it.
- Listening / Reading store only aggregates (no per-question rows exist), so
  those sections show metrics, not a question table.
- An error is rendered as "could not be loaded", never as "no report".
- **One `/report/full` request per drawer open (2026-09-18).** Every tab is
  its own keyed subtree, so each switch used to mount a fresh wrapper whose
  hook refetched and repainted from "loading" (plus two requests on open).
  `useCandidateFullReport` now keeps a module-level in-flight/settled cache
  per `assessmentId|email` that every consumer (Overview, per-type tabs,
  Recommendations, Mix & Match) shares, seeded on mount so a tab switch
  paints at once; a failed request is never cached; the drawer calls
  `dropCandidateFullReport` on close so a reopen fetches fresh. Deliberately
  **in memory, not localStorage**: the body carries presigned media URLs that
  expire in minutes and scores that may still be landing.

### Change Fitness Verdict, Preparing / Delayed report, live roster (DEV + UAT, 2026-10-14)

corporate-node f9bea361 + 58c25442 + 994be38a (UAT 15bc2b3a, 98f4d018,
0d9e71ef); corporate-react-v2 09991fa + b15c15c + fc000a0 + 5e9d31e (UAT
202bc6c, 37359d5, 3ecb05d, d69f1c8). DB script DB-Scripts
`Corporate Candidate Fitness Verdict/20261014T083349Z__candidate_verdict_overrides.sql`
(DEV + UAT applied, **PROD pending** — apply it before deploying corporate-node
to PROD, or every roster read fails on the missing table).

- **Change Fitness Verdict** (bulk bar, single-type AI Interview /
  AI_Interview_v2 / Role Based floats, permission `changeFitnessVerdict`):
  per selected candidate a new verdict (Strong Fit / Fit / Borderline / Not
  Fit) with a **compulsory reason**. Only candidates with a scored attempt
  are offered or accepted: every part COMPLETED **or DROPOUT** (dropped off),
  and at least one score. A drop-off with no score has nothing to override and
  is skipped (toast: "Only candidates with a scored attempt (completed or
  dropped off) have a verdict to change."). Drop-offs allowed since
  2026-10-16 — corporate-node 448c2e12 (UAT ef81dba2), corporate-react-v2
  9f87681 (UAT 416b63d); DEV + UAT, PROD pending.
  - `POST /corporates/:cid/assessments/v2/:id/candidates/verdict`
    `{ changes: [{ email, verdict: strong|fit|medium|weak, reason (1–1000) }] }`,
    BFF `/api/assessments/[id]/candidates/verdict`. corporate-node re-checks the
    permission (`CorporateUserAccessService.assertCan`), the float type and the
    candidates; 400 with a user-facing message otherwise, 404 cross-tenant.
  - Storage: append-only `corporate.candidate_verdict_overrides` (one row per
    change, keyed by `assessment_corporate_map_id` + lower-cased email, with
    `changed_by_user_id` / `changed_by_name`). The JWT only carries `_id` +
    `corporate_id`, so the name comes from the auth service.
  - Roster rows carry `verdictOverride { verdict, reason, changedAt,
    changedBy } | null` (newest row); `fit` stays the scored verdict. The row
    shows the override with a "changed" marker. Its tooltip shows **Original
    verdict** above **Reason**, followed by the changer's name and timestamp.
    History stays in the table (no UI reads it yet).
  - **Where the change shows (2026-10-16, DEV + UAT, PROD pending):**
    - **Fitness filter** matches and counts on the changed verdict
      (`effectiveFit()` in `lib/assessments/verdictOverrides.ts` = override,
      else scored `fit`). The **"Strong Fit" KPI card** counts the changed
      verdict too (2026-10-19, DEV + UAT; before, it counted the scored `fit`, so a
      candidate changed to Strong Fit left the tile at 0). The pipeline chart still
      counts the scored `fit`.
    - **Candidate drawer**: amber "Verdict changed to <verdict>" note above
      General Details with the comment and "Changed by <name>, <date time>".
      The AI Interview / Complete AI Interview Overview also shows the saved
      verdict on its score card, with "Changed from <original verdict>"
      underneath (corporate-react-v2 DEV `d3fef44`, UAT `6002f76`).
    - **PDF** (AI Interview, AI_Interview_v2, Role Based): corporate-node's
      `/candidates/report/download` passes `verdict_override { label, reason,
      changedBy, changedAt }` to student-node `generatePDFReport`, which prints
      a "Verdict changed to …" banner with the comment under the score strip
      (`_renderVerdictOverrideHtml`, `{{{verdictOverrideHtml}}}` in both
      templates). The scored verdict stays in the strip. Admin-side PDFs send no
      override and are unchanged.
    - **Excel** (`/candidates/export`): corporate-node appends `Changed
      Verdict`, `Verdict Change Comment`, `Verdict Changed By`, `Verdict
      Changed At` (IST) to the admin-node sheet, matched on the row-1 `Email`
      column (`helpers/verdictOverrideSheet.js`); the scored `Verdict` column
      is untouched. If that step fails, the original sheet is sent.
    - Commits: student-node 01c2ad14 (UAT 212c3cf4); corporate-node 93a21bfa
      + ed5ae3ec (UAT be54698b + 6ea7d1dd); corporate-react-v2 cd1e258 (UAT
      cbb2e6a). **PROD: deploy student-node before corporate-node** — older
      student-node schemas ignore the field, but the banner only appears once
      it has the template change.
  - Modal layout (DEV + UAT, 2026-10-16): the modal CSS reads
    `--border-width-focus`, `--border-width-hairline`, `--control-padding-block`,
    `--focus-ring-color`, `--focus-ring-error-color`, which only existed in the
    designer branch — an undefined `var()` with no fallback drops the whole
    declaration, so "Reason for change" collapsed and the select lost padding.
    Now defined in `src/styles/ds/tokens.css`. Guard: `scripts/check-css-tokens.mjs`
    runs as `prebuild` and fails every build on a `var(--x)` with no fallback
    that nothing defines (prints file:line).
- **Manage drawer → Assessment overview for Complete AI Interview
  (AI_Interview_v2)** (DEV + UAT, 2026-10-16, `AssessmentConfigurationOverview.tsx`):
  mirrors the create form's five steps — Role Details · Interview Flow
  (each question type, count or "AI decides", Total, Total minutes / Question
  count; custom instructions behind a Show/Hide toggle) · Evaluation
  Parameters (name, weight, description, Total weight) · Interview Voice &
  Language · Additional Inclusions. Old AI Interview overview unchanged.
  **Gap:** admin-node `AssessmentConfigService.getAssessmentConfiguration`
  only maps `AI_Interview`, not `AI_Interview_v2`, so real Complete AI
  Interviews show no type configuration until it maps
  `stage_config.aiInterviewV2` (flow, parameters, languages).
- **Preparing Report / Report Delayed** (`attemptStatus`, from corporate-node
  `helpers/reportState.withReportState`): every part COMPLETED but no part has
  a score or a Behaviour level → `reportPreparing` (chip tooltip: usually 1–2
  minutes); still unscored **15 minutes** after the last submit →
  `reportDelayed` (amber chip, own filter option, drawer says it is taking
  longer than usual). Inferred from scores — no service records an evaluation
  state, so "slow" and "failed" both read as delayed.
  - Overview: `completed` = finished **with** a report; new `preparing` =
    finished without one. Status and `completionPct` still count every
    finisher; the Completion Rate card adds "N preparing report".
  - **Complete AI Interview (`AI_Interview_v2`, DEV + UAT, 2026-10-16):**
    voice-only and Role Based marks remain hidden until student-node has
    saved the combined score and set `scores_calculated = true`. The shared
    score joins, roster fitness verdict and report availability all wait for
    that flag, so a finished candidate stays **Preparing Report** instead of
    showing a partial score followed by a different final score. Pending
    marks do not enter averages. Only legacy `AI_Interview` can render a
    report from an existing score row before the flag is set. Corporate-node
    DEV `f9576df2` / UAT `9cbd84cb`; student-node DEV `e8455c13` / UAT
    `2464366f`. PROD pending.
- **Live roster** (no backend): while the tab is visible the detail page
  re-reads roster page 1 + overview every 30 s; new submitters are highlighted
  at the top, or counted on a "N new candidate responses received." pill when
  the recruiter has scrolled away. The open drawer does not reload on a refresh.
- **Recommendations (Strengths / Weaknesses) only for AI Interview and Role
  Based** — drawer, standalone reports and Mix-n-Match (whose tab only appears
  when the float bundles one of them). Communication, Aptitude and Behaviour
  have no Recommendations tab.

### Reopen is forward-only (DEV + UAT, 2026-10-15)

The Reopen dialog's date pickers start at today (`min`), and a start date still
seeded from the closed window must be moved before Reopen enables ("Choose a
start date from today onwards."). corporate-react-v2 ee5441a (UAT d1c28e6).
The end-in-future check (2eff07a) is unchanged.

**The start is not capped by the end** (since 2026-12-14, corporate-react-v2 DEV `d7a3d413` / UAT `784f2bd8`; PROD
pending). The shared `AssessmentWindowFields` start picker had `max = end`; Reopen seeds the old, already-past end, so
every new start date was greyed out until the end was cleared by hand. The start now has only `min`; a start after the
end clears the end (`assessmentWindowStart.withStart`) so the end picker (min = start) asks again. Same field in the
Manage drawer, Validity overrun dialog and the role wizard.

### Mix & Match score and fitness, compact transcript (DEV + UAT, 2026-10-16)

- Each Role-Based and AI Interview part (including Complete AI Interview) shows
  its own **score · fitness** in one roster column. The separate Fitness column
  remains on single-type interview assessments. Sorting stays in column headers;
  score/fitness gaps and separator margins use `--space-1` (4px).
- The shared Fitness column and cross-interview average were reverted. The
  candidates API no longer returns `fitnessScore`; each part's own score and
  verdict are retained. The top-level `fit` again uses the stored AI Interview
  recommendation when present, with the existing score fallback otherwise.
- `GET /corporates/:cid/assessments/v2/:id/candidates` adds `byType[].fit`.
  AI Interview uses the latest scored session's stored recommendation first,
  falling back to its rounded-score bands at 80 / 50 / 40. Role-Based (no stored
  verdict) uses the same 80 / 50 / 40 four bands — Strong Fit / Fit / Borderline /
  Not Fit — via `aiInterviewFitness(score, null)`, and also sets the row's
  top-level `fit` (was 75 / 60 three-band `fitOf` until 2026-10-21, which put a
  57% Role-Based at Not Fit while the distribution bar used the AI bands). The
  "Score bands" key shows the four AI Interview bands for both types. The
  assessments LIST `industryFit` / fit filter still use 75 / 60 for every type.
  Other scored types return `fit: null`; unscored parts have no verdict. The BFF
  forwards the field, and the browser renders it without deriving a new verdict
  from the part's score or the candidate's overall fitness.
- The AI Interview transcript uses the shared native accordion, closed by
  default, without the explanatory subtitle. Recording actions remain available
  outside the accordion. Printing opens the full transcript and restores the
  previous open/closed state afterward.
- Changed-verdict tooltips show **Original verdict** above **Reason**, retaining
  the changer's name and timestamp. The original API `fit` remains separate
  from `verdictOverride`.

No new endpoint, table or migration. Revert commits: corporate-node DEV
`82783c28`, UAT `b20688ba`; corporate-react-v2 DEV `a565671`, UAT `a5a1264`.
PROD pending.

### Suspected reading and integrity prominence (DEV + UAT, 2026-10-16)

The corporate Proctoring drawer puts **Integrity score first**, with a highlighted
background. Mix & Match retains each part's own score. The **Suspected reading**
metric, timeline labels and AI Interview question tags use one vocabulary:
verified audio reading and device-reference detections merge per question,
without counting the same question twice. Unverified pace signals stay hidden.
Question tags appear for recorded and written/task answers, including the PDF.
Older drawer reports refresh reading presentation through the authenticated
student-node report endpoint; saved integrity scores and bands are preserved.
See [Report-Only Proctoring](../../Assessment/proctoring.md) for counters,
verification, legacy fallbacks and release commits. PROD pending.

### Candidate report drawer audio and verdict presentation (DEV + UAT, 2026-10-16)

corporate-react-v2 DEV `d3fef44`, UAT `6002f76`. PROD pending.

- **Full interview audio** plays inline above the candidate's responses and
  stays visible while scrolling. It replaces the Full Interview modal action.
  Q labels seek to each spoken question; their tooltips render outside the
  player container so they are not clipped. The player appears only when the
  report carries `recording`; phone interviews retain Full call recording.
- **Candidate's Response** is a collapsed accordion styled like General
  Details. A separator and extra spacing precede Parameter scoring.
- **Overview fitness** uses the candidate table's verdict design and colour
  swatches, with white text on the dark score card. A saved override becomes
  the displayed verdict, with the original scored verdict in a single-line
  amber "Changed from …" tag beneath it. Points to Note precedes Executive
  summary and uses the report's existing partial-interview / language-switch
  observations.

No new backend deployment, endpoint or schema change: student-node already
provides `recording { src, duration_s, peaks }` and `transcript[].start_s` through
report-v2; corporate-node returns both `fit` and `verdictOverride` on roster
rows. Pending, failed or purged recordings remain unavailable under the existing
recording pipeline.

### Sprint 42 parity: Institute v2 + Admin v1 (DEV + UAT, 2026-10-14)

Corporate behaviour ported to the other two dashboards — institute-react-v2
c984805 (UAT 3780340), admin-react 1150b8ff (UAT cde07ad1); backends
institute-node 913f9f9 (UAT 707447c), admin-node 442d181 (UAT c1f4dba).

- **Proctoring rows:** no "Split screen" / "Window covered"; "Reading
  detected" (read-aloud pace + external reference), "Focus lost to another
  app" (institute-node now sends `windowFocusLostCount` in
  `report.proctoring.signals[]`, only when > 0); integrity score in the card
  head; "Proctoring was disabled for this assessment." when proctoring is off
  (institute `proctored` is now set from `allow_proctoring` before the first
  run opens — it used to read "Disabled" until then).
- **Attempt status vocabulary:** Not started / In progress / Preparing Report
  / Report Delayed / Dropped off / Completed. Institute and Admin infer
  Preparing / Delayed on the client (Corporate gets it from corporate-node);
  admin-node `/assessment/getAssessmentDetails` now sends `submittedAt` so
  Report Delayed (15 min) can appear.
- **Admin AI Interview verdict bands** match corporate / admin-node: Not Fit
  is now below **40** (was 35).
- **Communication email-writing answers** render as an email (subject row +
  body) in Corporate (085f487 / UAT 19b4105) and Institute; other written
  answers keep their line breaks. The admin PDF (student-node) is unchanged.
- Corporate also: transcript accordion closed by default + Fitness column
  right after Candidate (c16d6dc / UAT 952f998); "Full call recording" for
  phone interviews (54c6091 / UAT 7a3bfc0).

### Mix-n-Match radar breakdown, rank tag, Strengths / Weaknesses (DEV + UAT, 2026-10-13)

corporate-react-v2 53c9762 (UAT ea3e1e1) + backend wiring: corporate-node
f84d7ee7 (UAT bcd9cc8a), corporate-react-v2 ea818a2 (UAT 5801cca). PROD pending
— deploy corporate-node **before** the frontend, or the radar shows only the
candidate with "(not enough attempts yet)".

- **Mix-n-Match Overview:** one card per bundled type with a radar of its
  sub-sections, this candidate vs **the average of every attempted candidate**,
  each sub-score listed with ▲/▼ and its gap from the average. Clicking a
  legend entry ("This candidate" / "Average of all candidates") isolates that
  series; the legend says "(calculating…)" while the pool loads and "(not
  enough attempts yet)" when it is empty or failed.
  - Candidate sub-scores: the existing `/candidates/report` (`dimensions`).
  - Pool series: `GET /corporates/:corporateId/assessments/v2/:id/candidates/dimension-averages`
    → `{ "<type>": { "<lower-cased sub-section>": meanScore } }`, BFF
    `/api/assessments/[id]/candidates/dimension-averages` (gate
    `viewCandidateReport`). One pass over every attempted, non-practice
    assignment through `CorporateAssessmentDetailV2.buildTypeReports` — the
    **same** breakdown queries `getCandidateReport` uses, so names always match
    the candidate's own; `helpers/reportDimensions.averageDimensions` does the
    mean (names lower-cased; rounded). 403 cross-tenant, 404 unknown float.
    Replaced a client fan-out of one `/candidates/report` call per candidate
    (UAT float 457f6e33, 35 candidates: one call, ~90 ms). Cached in memory per
    assessment until page reload.
- **Rank tag** beside every report's Overview score (drawer and the Mix-n-Match
  report page): competition rank among scored candidates in the live roster
  (`lib/reports/rankIn.ts`, ties share a rank), tooltip "Rank 2 of 14
  candidates"; #1 green, #2 blue, rest neutral. A Mix-n-Match per-type tab ranks
  by that part's `byType` score. Client-side off the paged roster — no backend.
- **Recommendations headings** read **Strengths / Weaknesses** for AI
  Interview and Role Based (third "Recommendations" group dropped). Since
  2026-10-14 only those two types show Recommendations at all (see above).
- **Behaviour floats hide the "Distribution by levels" donut** on the
  assessment detail page; the roster takes the full width.

### Custom Assessment report (DEV + UAT, 2026-09-18)

Custom has no PDF (see below) but it does have an on-screen report now —
the designer's `src/app/reports/custom-assessment-report/` (Overview with
per-section cards, Detailed Analysis with a question-by-question review,
Proctoring), rendered in the drawer via `CustomPerf` and as the Custom tab
of a Mix & Match float.

- student-node `_buildCustomReportData` + `reportV2Mapper.mapCustom` read
  the rows the scorer scored from: the set's questions/options, the section
  configs, the candidate's `student_answers` and the stored
  `custom_assessment_scores` row (latest, retake first). Section marks are the
  stored `section_wise_stats` (keyed by section NAME, mapped back to the
  section id), never a second computation. Marks per question = section marks
  / questions in the section.
- Grading mirrors `calculateCustomAssessmentScore`: only MCQ is graded, the
  correct option is `optionValue > 0`, the candidate's pick is
  `answerText === option.id`. A question **with no option marked correct** is
  skipped by the scorer, so the report emits `correctIndex: null` and the UI
  says "Not scored" rather than implying a verdict; an option-less question is
  `kind: "short"` with the typed answer and `isCorrect: null` (no answer key
  exists). In practice every served question on DEV/UAT is MCQ.
- **Image questions and image-only options** (sheet uploads store an
  `object_key` with empty `option_text`) are presigned like the candidate app
  does (`images/` prefix stripped, `generatePreSignedURLImage`) into
  `image` / `optionImages`; a key the bucket no longer holds (never uploaded
  or purged — DEV's sheet has `images/question_r6.png` → 404) hides itself on
  error instead of leaving a broken-image icon.
- corporate-node's `getReportTargets` no longer excludes Custom from
  `renderable`; the PDF download path keeps its own Custom guard.
- The drawer's old Custom fallback (legacy `/candidates/report` dimension
  cards and its fetch) is gone.

### Assessment detail header: "More options" kebab, Duplicate Assessment (DEV + UAT, 2026-09-22)

The standalone Manage (gear icon) and Share buttons in the assessment
detail header are gone, replaced by one "More options" kebab (always the
row's last element) holding, in order: **Share Link**, **Duplicate
Assessment**, **Manage Assessment**. Manage stays gated by `canManage`,
same as the old gear icon was; Share Link drops out of the menu once the
assessment is closed (a closed float can't be shared), same as before.

### Duplicate Assessment opens the wizard pre-filled (DEV code + UAT live, 2026-09-30)

Confirm in the Duplicate dialog navigates to
`/assessments/<float id>/duplicate` (the Create wizard with `duplicateFrom`
passed as a prop). Nothing is written on Confirm:
the wizard opens with the source's settings filled in, the recruiter adds
candidates and dates (Step 3) and floats, and the normal float
(`POST /api/assessments/mix-match` → admin-node `assignMixMatchAssessment`)
creates the new assessment with its own freshly generated papers. Candidates
and the window are never copied. The name is kept as-is (spec), editable.

**Read path**

1. Corp BFF `GET /api/assessments/[id]/duplicate` — ownership via
   corporate-node's `/corporates/{id}/assessments/v2/{id}/overview` (same gate
   as Share/Reopen/Cancel), then
2. admin-node `GET /assessment/duplicate-source?id=&entityId=` (private route;
   `entityId` is always the JWT's own corporate id). It 404s unless
   `mix_match_groups.entity_id` (or, for a legacy single map,
   `assessment_corporate_map.corporate_id`) matches. Read-only. Returns each
   part in **assignMixMatchAssessment's own payload shape** plus title,
   instructions, proctoring, validity days, the registration form, and
   `skippedTypes` for types the corporate wizard cannot float.
   **The detail page can address a float by one of its part map ids** — a
   part id resolves to its whole float, so the name is the float's own title
   exactly as the recruiter typed it (never the generated
   `"<title> - <Type>"` part name) and every part is copied. The name is not
   altered in any way; the recruiter edits it in Step 1 if they want.
3. The BFF maps that to the wizard's `InitialDraft` in
   `src/lib/assessmentWizard/duplicateDraft.ts` — the inverse of `partFor()`
   in the mix-match route. Keep the two in step.

**Read from the float's assignment jobs first.** Role Based and Communication
papers are AI-generated after the float is created, and a candidate is only
linked to a set once that finishes — so a read keyed on assignments returned
defaults for a float duplicated too early (UAT, 2026-10-01). Each part now
reads its `assessment_assignment_jobs.config_snapshot` (one query per float,
`config_snapshot->>'mixMatchGroupId'`, unindexed): `prepare.specs` holds what
the recruiter entered — Role Based `payload` (role, skills, seniority, JD,
industry, region, `durationMinutes`, `questionConfig`), Communication `topic`
/ `cefrLevel` / `accent` / `enabledSections`, Aptitude `aptitudeTypes` /
`aptitudeSubtopics` / `difficultyValue` / `difficultySettings` (+
`isMinusSystem`) — and `setId` / `sets` give the set when no candidate is
linked yet (Behaviour, AI Interview, Custom). **Communication's topic exists
only on the job**: a generated set's domain reads "Universal". Floats whose
jobs predate those specs fall back to the set (table below).

**Where each setting is read back from** (fallback) (`DuplicateSourceService`, reusing
`AssessmentConfigService`'s readers on the most-assigned set):

| Type | Source |
|---|---|
| Behaviour stream | set's `assessment_domain` |
| Aptitude | `selected_sub_section_ids` → section + sub-topic names (paper breakdown for older sets); **duration from paper length** 25/30/40 Qs → 30/45/60 min; difficulty from the set; negative marking from `assessment_assigned_students.is_minus_system` (a candidate added later to an existing assessment copies the flag from the paper's existing rows — before 2026-12-04 it defaulted to false and they were scored without deductions; admin-node DEV `38b0966` / UAT `5548d9d`, PROD pending; PROD rows already written are not back-filled) |
| Communication / Hinglish | set CEFR + accent code (en-US → "US", en-IN → "Indian"), map `response_language`, map `enabled_sections` (`[]` = all four skills), domain → topics |
| Role Based | set role/seniority + `assessment_config` (JD, skills, industry, region, duration, question counts) |
| AI Interview | `ai_interview_config` (brief, parameters, resume policy, duration, max questions, voice, `stage_config` languages/probing/curve) |
| Custom | `custom_config_set_map` → bank sections with their questions/options |

**Custom sections are reused, not copied.** Each pre-filled section carries
`sourceSectionId` + `sourceFingerprint`. At float time an unedited section
(fingerprint still matches) is referenced by its original bank id — so sheet
images survive — provided `getCustomSections?entityId=<own corporate>` lists
it (client input is never trusted). Edited sections are validated and saved
as new, as before. Image questions show their text only in the wizard.

**Wizard package** `@pluginlive-technologies/assessment-creation`
**0.1.2-bugfix.3** (design-system `feat/duplicate-prefill-0.1.2`, local only —
no write access to that repo; the vendored tgz in corporate-react-v2 is the
artifact): optional `AssessmentHost.loadInitialDraft`; loading state until it
settles; on failure a warning and a blank wizard; seeded types the
subscription no longer covers are unticked and named; unedited bank sections
pass Step 2 validation. admin-react-v2 is on its own lineage and unaffected.

**Who sees it.** Duplicate Assessment is offered only when the corporate has
`ASSESSMENT_CREATION` feature access (`useAssessmentFeatureAccess().canCreate`,
the same flag behind the Create button and the wizard page); hidden while
access is loading or unknown. The kebab is dropped entirely when it would be
empty (closed float, no create and no manage access). This is UI visibility
only, like the rest of that flag — the float route does not enforce it
server-side (see `lib/api/assessmentCreationAccess.ts`). Opening
`/assessments/<id>/duplicate` directly still lands on the wizard page's
"Assessment creation is disabled" state.

**Internal admins bypass the flags (2026-10-05, DEV + UAT, corporate-react-v2
`46c010d` / UAT `7a21708`).** `GET /v2/api/me/feature-access` first loads the
signed-in user's profile from the auth service (`GET user/<jwt user._id>`); if
it has a non-empty `pluginlive_id`, the BFF returns
`canCreateAssessment: true, canManageAssessment: true` without consulting
admin-node. user-management only sets `pluginlive_id` for the `internal`
journey, so this is PluginLive staff only — an `@pluginlive.com` email alone
does not qualify. Every other user still follows the corporate's
`ASSESSMENT_CREATION` / `ASSESSMENT_MANAGEMENT` flags. PROD pending.

**Gotchas**
- **The host must pass a stable `loadInitialDraft`.** The wizard re-runs it
  (and re-applies the seed — title, types, settings) whenever the function's
  identity changes. It used to be built inside the host `useMemo` keyed on
  `quota`, so every usage refresh (first load, and every tab refocus) reset
  the recruiter's edited name to the source title. Since 2026-10-05
  (`AssessmentWizard.tsx`, DEV + UAT) the loader is memoised on
  `duplicateFrom` alone.
- **Never put the duplicate source in a query on `/assessments/new`.** It used
  to be `?duplicateFrom=<id>`; Next 16's client router cache then answered a
  later plain `router.push("/assessments/new")` (the list's Create button)
  with the cached `?duplicateFrom=` URL, so Duplicate → Discard → Create
  reopened the clone. Moved to its own path 2026-10-05 (DEV + UAT).
- Duplicate lives in the kebab, which is hidden on closed floats unless
  `showManageWhenClosed` — so a Finished assessment can't be duplicated yet.
- Floats from before the canonical Communication & Language parameter open
  with AI weights totalling 120%; the wizard blocks Continue until 100.
- Commits: admin-node `2f90eb3` + `62b320e` + `a9179f3` (Development) / `d9d9b36` + `6c1cb4b` + `56be6fa` (UAT);
  corporate-react-v2 `2284fc7` + `a722fe0` (Development) / `9847bd4` + `dd8311b` (UAT). DEV has the
  code but was **not deployed** (per request); UAT is deployed. PROD pending.

### Mix & Match final score is the server figure (DEV + UAT, 2026-09-18)

The Overview tab of a Mix & Match report (`CumulativeOverview`) used to
compute a plain client-side average of whichever part reports rendered,
folding Behaviour in as `average_level / 5`, so it could disagree with the
score in the roster row. It now shows `overall` from `/report/full` (see the
table above): the score, its level band and the per-part breakdown; Behaviour
is listed with its level and marked "not in the score". This data-source fix
is still in place.

**2026-09-22 — Overview tab hidden again for Mix & Match (DEV + UAT), same day
reversed back.** The 2026-09-18 change above also un-hid the drawer's Overview
tab for mix floats and made it the landing tab. That part was reverted earlier
today, then reverted again the same day — Overview is **shown** for
mix-n-match again (unconditional tab button, lands there on open), matching
2026-09-18's behavior. Single-type candidates were never affected either way.

Also same day: `CumulativeOverview`'s spotlight card (the float-wide score
card the Overview tab shows) was simplified — it now shows only the label and
score number. The level band + "Across N assessment types" line
(`overall.level`, `.sl-schedule`) is removed entirely, not just the level.
Label renamed **"Overall Performance" → "Average Score"**. The per-type
breakdown on the card's right side, including Behaviour's own level marked
"not in the score", is unchanged. The `/report/full` data-source fix for
`CumulativeOverview` itself was untouched throughout both reversals.

### Recorded answers play in place (DEV + UAT, 2026-09-17)

Every recorded answer in the drawer is played inside the app; nothing links
to the raw signed file any more (a plain `<a href>` navigated the whole tab
to a bare browser player).

| answer | control |
|---|---|
| Communication Reading (audio) | inline `AudioPlayer` — play/pause toggle, **seekable** 4px track (a native range input: drag, click, arrow keys), time shows clip length until playback starts and remaining time after |
| Communication Speaking (video) | "Watch recording" button → `RecordingModal`, a `<video controls>` portaled to `document.body` and centred on the viewport (the drawer's transform would otherwise trap a fixed modal) |
| AI Interview answers (audio) | one inline `AudioPlayer` per answered turn, from the new `transcript[i].media_href` |
| Role Based Video Response (video) | "Watch recording" → `RecordingModal`, same as Communication Speaking — the answers are `student_answers.object_key` under `videos/` too, so `generateReportV2` reuses the same signer (`sections.video.questions[].media_href`) |

- student-node signs the AI Interview clips per turn in `generateReportV2`
  (`_signInterviewRecordings`): each `ai_interview_interactions.
  response_object_key` (the raw microphone clip under `audio/`, kept since
  the 2026-09-11 "retain raw candidate audio" fix) is presigned; purged or
  keyless turns get no control. **Interviews taken before 2026-09-11 have no
  clips** — the key was not persisted then even where the object exists.
- Browser-recorded webm carries no duration header, so `<audio>` reports
  `Infinity` until the browser scans to the end; the player seeks past the
  end once to force the scan (`durationchange` then rewinds to 0). Without
  this the AI Interview player sat at 0:00 with a dead bar.
- Bucket lifecycle can have removed an old clip while its row still has
  `purged_at = null` (seen on a Feb 2026 Role Based answer): the signed URL
  404s and the control goes inert — not a signing bug.
- Only one clip plays at a time (starting one pauses every other `<audio>`;
  the video modal pauses them too). A source that fails to load goes inert
  with "—" instead of crashing.
- The drawer header's report **download menu was removed** (not needed for
  now); the bulk report bundle on the assessment page is unaffected.

### Proctoring snapshot gallery — same as admin (DEV + UAT, 2026-09-17)

The Proctoring tab's "Snapshot proof" card replicates admin's
`getProctoringDetails` gallery: **every** frame of **every** proctoring
session of every attempted part, oldest capture first (so the stray
one-frame post-submit session no longer hides the real 60–250), with admin's
counts — Total / Single face / No face / Multiple faces — and per-frame IST
time + face count. `flagged` is admin's rule: anything but exactly one face.

- student-node `POST /students/assessments/proctoring/snapshots` signs every
  frame **in-process** (admin does one `get_image_url` HTTP round trip per
  frame); returns `pending: true` and no frames while any session's
  `is_valid` is still null (face analysis running), and keeps purged frames
  (asset retention) as `expired` rows without a URL.
- corporate-node merges the parts into `/candidates/profile` →
  `proctoring.snapshots`, `snapshotStats`, `snapshotsPending`. Proctoring is
  returned when frames exist even before an integrity report is finalized
  (`band` null → the drawer shows "No integrity report yet" instead of a
  verdict).

## Bulk performance reports (DEV + UAT, 2026-09-09)

The assessment-detail bulk action is backed by the asynchronous admin-node
report-bundle pipeline; it is not a browser-side PDF loop. The v2 BFF starts an
export with `POST /api/assessments/:id/candidates/report/bulk`, follows progress
over the export's SSE endpoint, and downloads the finished ZIP through the
authenticated file endpoint. Admin-node renders each available candidate/type
report through BullMQ, archives the successful PDFs, writes the bundle to the
private OCI bucket, and returns a short-lived signed download URL. Missing
reports are recorded in the bundle manifest instead of failing the whole job.

The UI keeps progress in a responsive bottom container so closing the setup
dialog does not hide a running export. Export Sheet, Performance Reports, Send
Reminder, Resend Assessment, and Remove Candidate disable themselves and show a
busy state while their request is active. Graph and filter multi-select values
appear as individually removable chips, with a shared Clear all action; the
filter menu also accepts the server-provided proctoring status.

Deployment requirement: admin-node needs `OCI_NAMESPACE`, `OCI_REGION`,
`OCI_BUCKET_NAME`, `OCI_ACCESS_KEY_ID`, and `OCI_SECRET_KEY` in the environment
used by the report worker. DEV originally omitted the region/access credentials,
so jobs reached `PROGRESS` and then failed with `Missing credentials in config`.
The DEV worker configuration was corrected and verified with an OCI
put/read/delete round trip. Never commit those values.

The drawer displays the candidate's canonical assessment status beneath their
name. Finished and expired assessments keep Manage Assessment available in
read-only mode and present Reopen as the primary action; active and cancelled
assessment actions retain their existing behavior.

## Candidate reminders ("Nudge")

The roster's bulk bar sends the SAME reminder the admin side sends:
`POST /corporates/:id/assessments/v2/:id/candidates/reminders` proxies
admin-node's `POST /assessment/sendReminders` with `entityType: "corporate"`.

**Proxied, never called from the browser.** That admin route has `isPrivate`
commented out, so it is unauthenticated and will mail any address in the
`selectedStudents` array it is handed. Two guards run in corporate-node first:

- `assertCorporateScope` proves the float is the caller's (another corporate's
  id resolves to nothing and 404s).
- `getPendingRecipients` intersects the requested emails with THIS float's
  pending roster, so a corporate cannot use its assessment as a mail relay and
  cannot chase someone who already finished. An empty intersection returns 200
  with `sent: 0` rather than an error.

Mix & Match needs nothing extra: given the GROUP id the upstream resolves the
parts itself (`mixMatchPartMapIds`) and sends ONE email naming only the parts
the candidate has not finished, instead of one mail per part.

`resendInvites` is the sibling endpoint (same payload shape). **Wired 2026-09-07**
(was a stub toast). The BFF (`POST /api/assessments/:id/candidates/resend`)
proxies it the same way Nudge is proxied, behind `assertOwnsAssessment`.

**Resend reaches a candidate in ANY status (DEV + UAT 2026-09-30, PROD pending).**
`resendInvitesToStudents` matches an explicit `selectedStudents` list against the
**whole roster** — `sent`, `pending`, `inProgress`, `droppedOff`, `completed`,
de-duped by `assessmentAssignedId` — and resets + re-invites every match.
Before 2026-09-30 it matched only the `droppedOff` bucket, so selecting a
completed or not-started candidate answered `successCount: 0` and mailed nobody.

- **Resending a COMPLETED candidate wipes their scores from the live report** —
  but since 2026-10-01 (DEV + UAT, PROD pending) the ENTIRE previous attempt is
  first copied to `assessment.assessment_attempt_archive` (see
  `Assessment/admin.md` → "Attempt archive"). The reset itself is unchanged:
  answers, `*_scores`, proctoring logs and AI Interview sessions are deleted,
  status → `PENDING`, and question-bank types get a fresh set. The v2 confirm dialog turns destructive (`.btn-danger`) and states how
  many of the selection have completed and that their scores will be cleared.
- **No selection = drop-offs only (unchanged).** A call with an empty/absent
  `selectedStudents` still resends to the `droppedOff` bucket only, so a blanket
  "resend to everyone" can never reset every completed candidate.
- An explicit selection that matches nobody on the assessment returns
  `count: 0` ("None of the selected candidates are on this assessment").
- The BFF still passes admin-node's real `successCount` through; a 0 now means
  nobody could be mailed (e.g. the window closed), not that the selection was
  the wrong status.
- Mix & Match: every part resets the selected candidates to `PENDING`, and
  `sendFloatInvites(statuses: ["PENDING"])` then mails them once for the float.

## Year-on-year panel: an empty series blanked the whole dashboard

**Fixed DEV + UAT 2026-09-07.** Landing on `/v2/dashboard` as a corporate with
no scored attempts threw `TypeError: Cannot read properties of undefined
(reading 'value')` and the error boundary replaced the ENTIRE dashboard with
"Something went wrong".

`yoy` is always a one-element array, but its `series` is built by skipping every
year without a scored attempt — so a corporate that has never had one gets a
series carrying **zero points**. `YearOnYear`'s `if (!series.length) return null`
guard only covers the OUTER array, so that payload reached the map, where
`pts[pts.length - 1]` is undefined.

**It was not an edge case: 15 of 25 UAT corporates** — every one yet to have a
submitted attempt, which includes every brand-new customer on their first login.

Guarded on BOTH sides on purpose: corporate-node no longer emits a series with
no points, and the component filters them before rendering, so a stale bundle
cannot reproduce the blank page. A chart with no data must degrade to a hidden
panel, never a dead screen.

## Attempt status on the roster (DEV + UAT, 2026-09-07)

The detail roster carries `attemptStatus` — `pending` | `inProgress` |
`dropped` | `completed` — rendered as a **Status** column and used to gate both
bulk actions. Send Reminder targets `pending` only and disables at zero; Resend
Assessment reaches **every** selected candidate whatever their status (since
2026-09-30 — it used to be `dropped` only). Both carry their count in the label
and disable once the assessment's window has closed.

It is counted off `assessment_assigned_students.status`, **the same enum
admin-node switches on** (`Assessment.js` categorises DROPOUT/INPROGRESS/
COMPLETED/PENDING off that column, falling back to a 20-minute rule only when
it is null). Deriving it in the UI instead is what the old code did — it keyed
on `fit`, a PERFORMANCE band whose `notAttempted` value also covers a drop-off,
so reminders were offered for candidates who had already started.

Two traps, both found against real UAT rows:

- **Derive it from the status enum, not from attempt flags.** The roster query
  counts `dropped_parts` / `inprogress_parts` / `completed_parts` off
  `aas.status` for exactly this reason. Historically this was derived from a
  `parts_submitted` column built on `submitted OR attempted`; since a DROPOUT
  row carries `attempted = true`, `parts_submitted = parts_held` held for a
  candidate who dropped *every* part, which labelled all 219 UAT dropouts
  "Completed". The overview query now exposes `parts_attempted` and
  `parts_completed` separately — `completed` uses the latter, `started` the
  former.
- **`dropped` outranks everything**, and partial progress is `inProgress`, not
  `pending`. One UAT candidate holds 5 parts as COMPLETED+DROPOUT, and 76 hold
  COMPLETED+PENDING — calling the latter "not started" invites a reminder they
  have already acted on.

UAT corporate rows: PENDING 5398 / COMPLETED 594 / DROPOUT 219 / INPROGRESS 4.

## The closing countdown counts in the unit that is left (DEV + UAT, 2026-09-08)

The amber caution line under **Valid till** — on the assessments list and on the
dashboard's Active Assessments schedule — was
`Math.ceil(ms / 86_400_000)` days. Every window still open therefore rounded up
to at least a day: an assessment closing in **five minutes** said `1 days left`,
the same words as one closing tomorrow evening, and a recruiter deciding whether
to chase anybody read a day of slack that did not exist.

`timeLeftLabel(iso, now)` in `lib/assessments/format.ts` now renders it: days
while there are whole days, hours inside the last day, minutes inside the last
hour, `"Less than a minute left"` below that, and **null once the window has
closed** (which also removed the `0 days left` a just-lapsed row used to show,
since `Math.ceil` of a small negative is `-0`). Rounded DOWN at every step —
understating what is left is the safe direction for a deadline. `1 day left` is
also no longer written `1 days left`.

**`daysUntil` is unchanged and still decides WHETHER to warn** (`<= CAUTION_DAYS`,
5). Rounding up is right for that bucket and wrong only for the words a
recruiter reads — the two questions are now answered by two functions.

Both rows re-read the clock **once a minute**; they used to read it once on
mount, which a minutes-granularity label makes visibly wrong on a tab left open.
The clock is still read only after mount (never during SSR) or the prerender
would bake in the build's date and mismatch on hydration.

Verified against the deployed UAT bundle with the browser's clock frozen, on a
real float closing at 21:36 IST: 5 min before → `5 minutes left`, 59 min →
`59 minutes left`, 30 s → `Less than a minute left`, 1 min after the end → no
countdown at all. On the real clock, DEV showed `4 hours left` and UAT
`2 hours left` for floats that both used to say `1 days left`.

## The detail roster is loaded IN FULL, not one page (DEV + UAT, 2026-09-08)

Everything that narrows the detail page's roster — the search box, the Filter
panel, the levels doughnut's multi-select, the sortable columns and the row
counts — is **client-side**, over the rows `useAssessmentDetail` holds. It held
`page=1&limit=100`. corporate-node clamps `limit` to 100
(`Math.min(100, ...)` in the handler, correctly), so on a **999-candidate float
on UAT** (and a 1,000-candidate one on DEV) all of those controls were quietly
answering about the top 100 by average score: searching for a candidate ranked
650th returned "No candidates match this search", and a level wedge counted a
tenth of the roster.

The hook now walks the remaining pages behind the first and merges them:

- The first page still paints immediately; the rest arrive behind it (10 pages
  ≈ 20s on UAT for 999 candidates) — verified headlessly against
  `corporate.uat.pluginlive.com`: 10 requests, all 200, 999 rows in the table,
  no page errors, and a page-7 candidate now found by search.
- **Sequential**, not parallel: each page is a grouped scan plus its per-type
  and proctoring lookups upstream.
- Capped at **50 pages (5,000 candidates)** so a future huge roster cannot turn
  one page visit into a thousand requests.
- Keyed on a run counter, so a fill still in flight cannot append its rows onto
  a different assessment's roster after a navigation or a retry.
- While it fills, an empty result reads "Still loading the roster…" rather than
  "No candidates match this search" — the second is a claim about the roster
  that cannot be made until all of it is held.

The KPI cards and the doughnut's own totals were never affected: they come from
`/overview`, which aggregates server-side over every candidate.

## The roster carries the candidate's mobile (DEV + UAT, 2026-09-08)

The Add-candidates drawer lists the standing roster beside the queue with the
same three columns, but the feed had no mobile for the third — the roster query
selected name and `student_id` off the student-profile lateral and nothing else,
so every row read an em dash.

`getCandidates` now returns one, through `CANDIDATE_MOBILE_SQL`:

- **The number given on THIS invite wins** over the student profile's. It is
  the more specific fact and often the only one there is — a candidate a
  corporate invited by email may never have built a profile. Same precedence
  admin-node's report query uses.
- **A bare country code is not a phone number.** 20% of UAT's non-empty
  `contact_number` values are junk like `"+91"`, so the same `>= 10 digits after
  stripping non-digits` rule the candidate drawer applies decides what counts.
- The candidate drawer's own Mobile now reads the invite's number too (scoped
  to this float's parts), so the row and the drawer it opens cannot disagree.

Coverage is genuinely sparse: 861 of 4,218 corporate roster emails on UAT (20%),
33 of 3,514 on DEV.

## Roster order — most recently taken first (DEV + UAT, 2026-09-08)

The detail page's candidate table opened on `avg_score DESC` — "who did best",
not the question a recruiter opens that screen with, which is **who has just come
in**. `getCandidates` now orders on

```sql
MAX(GREATEST(aas.submitted_at, aas.assessment_started_at)) AS last_taken_at
ORDER BY last_taken_at DESC NULLS LAST, name ASC
```

`GREATEST` ignores NULLs in Postgres, so a candidate who started and never
finished still sorts by when they sat it, and only someone who has not opened it
at all falls to the bottom (alphabetically). The value rides out on the row as
`takenAt`.

**The ORDER BY *is* the table's default order, beyond page 1.** The detail
screen pages the whole roster in and appends each page, and the table renders
the incoming array order until a column header is clicked (`sort` starts null),
so a different key per page would visibly reshuffle rows as they arrive.

**`takenAt` and `completedAt` are true instants, NOT `istIsoOf`.** That helper
exists for the map's `start_time`/`end_time`, which store an IST WALL CLOCK in a
UTC column. `submitted_at` and `assessment_started_at` are written by `now()`,
so stamping +05:30 on them shifts them 5h30m and reports the wrong day either
side of midnight — the same rule `buildRegistration()` already spells out.
`completedAt` had it and was corrected here; nothing renders it yet, so no
screen changed.

Verified on UAT float `457f6e33…` (62 candidates, 35 takers): the rendered table
now leads with the 4 Sept 11:10 attempt instead of the top scorer, all 62 rows
in the DOM, timestamps strictly non-increasing, non-starters last.

## Last Activity, Average and "results found" (DEV + UAT, 2026-09-21)

corporate-react-v2 `cd7fb31` (Development) / merge `9d4abad` (UAT). No
backend change — every figure below reads a value corporate-node already
returned.

**Last Activity** column on the detail roster: `fmtLastActivity(takenAt)`
renders the time since the candidate's `takenAt` as ONE unit, rounded down
("45 Min", "2 Hr", "3 Days"); `null` (never opened) is "—". Sortable on the raw
instant (`sortKey: "lastActivity"`). Because `takenAt` is
`MAX(GREATEST(submitted_at, assessment_started_at))`, an in-progress candidate
shows time since they *started*, not since their last answer — those are the
only activity stamps `assessment_assigned_students` holds.

**Average** column (header was "Avg." until 2026-09-24), Mix & Match floats
only: `Math.ceil(sum(byType[].score) / types.length)`, and **only when the
candidate attempted every type the float bundles** (`byType.length ===
types.length`; `byType` only carries scored parts). Anyone who skipped even one
part shows "—" rather than an average over the parts they did sit, because
that would read as a full score for an incomplete float. There is no
partial-average tooltip any more. Sorting on the column uses the same
all-or-nothing value: incomplete candidates sort as −1, below everyone
with an average. (corporate-react-v2 `667b606` Development / merge `07192f1`
UAT, 2026-09-24.) Note this is NOT the same number as the row's `score`
(corporate-node's `AVG(...) FILTER (WHERE attempted)`, `Math.round`ed): the
Score filter and Fit banding still use the server figure, which averages
attempted parts only. A partial candidate can therefore have a Score but a "—"
Average, and a complete one can differ by 1 because of the rounding.

**"NN results found"** now leads the applied-filters bar on all three screens
(assessments list, detail roster, roles), before the "Applied" chips. Where the
number comes from differs per screen and matters:

| Screen | Count | Why it is honest |
|---|---|---|
| Assessment-wise list | `filters.assessments.length` (client) | `/v2/list` is one unpaged fetch, filtered in the browser |
| Candidate-wise list | `pagination.totalCount` from corporate-node | rows are paged upstream; the browser only holds one page |
| Detail roster | `filtered.length` (client) | the whole roster is paged in (`ROSTER_MAX_PAGES`), so the client array IS the roster |
| Roles | `pagination.total` from corporate-node-v2 | paged upstream, filters applied in SQL |

`matchesCandidateSearch` (CandidateFilters.tsx) is the one search predicate the
roster table and its count share, so the two cannot disagree.

### Fix: the Candidate-wise Fit filter never reached the backend (`2e9ffd2`)

The count exposed a dead filter. `useCandidates` sends `fit=strong,weak`,
corporate-node's `getCandidates` applies it (`FIT_SQL`), but the BFF
`src/app/api/assessments/candidates/route.ts` forwarded only `type` and `band`
and dropped `fit` — so picking a Fit left rows and total unfiltered while the
popover counted "Strong (2)". Probe before the fix (DEV corporate 7fd6620f):
`type=Aptitude → 10`, `band=high → 7`, `fit=strong → 3287` (the unfiltered
total). After: UAT corporate a3244a46 `fit=strong → 2`, `fit=weak → 90`,
matching `filterOptions.fits`. `tests/assessment-read-wiring.test.ts` now
asserts all three popover params reach upstream (run with
`node --conditions=react-server --import tsx --test`; the `server-only` guard
throws without that condition). PROD pending.

## List order

The assessments list is ordered **newest-created first**, on
`COALESCE(created_at, start_time) DESC`. `created_at` was added part-way
through `assessment_corporate_map`'s life: 521 of 902 UAT rows are NULL and
every one predates the earliest real value (latest such `start_time`
2026-08-13, earliest real `created_at` 2026-08-14), so the fallback orders the
backfill era among itself and keeps it below everything with a true creation
date rather than collapsing most of the list into one NULLS-LAST blob. DEV has
no NULL rows. The client re-sorts on the returned `createdAt`; it previously
sorted by end date, which buried a newly created assessment with a distant
window.

## Promote corporate-node WITH corporate-react-v2 (UAT, 2026-09-08)

The detail roster crashed to the bare full-page **"Something went wrong"** on
UAT while DEV was fine, for one reason: `corporate-node` was one commit behind.
That commit adds `proctoring` to each roster row; without it the key is absent
entirely, and the table's guard read

```tsx
{c.proctoring === null ? <dash/> : <chip cls={PROCTORING_CHIP[c.proctoring].cls}/>}
```

`undefined` is not `null`, so the guard misses, `PROCTORING_CHIP[undefined]` is
`undefined`, and `.cls` throws **during render**. Nothing in the assessments
segment has an `error.tsx`, so a render throw goes all the way to
`app/global-error.tsx` — which replaces `<html>` and paints the shell-less
"Something went wrong / Try again" page. That blank-looking error is the
signature of a render-phase throw, NOT of a failed fetch; a failed fetch shows
an in-shell "We could not load…" state instead.

Two rules follow:

- **These two deploy together.** The v2 frontend is a BFF over corporate-node;
  shipping the frontend to an env whose corporate-node is older ships a
  contract mismatch. Check `git log origin/UAT..origin/Development` in
  `corporate-node` before deploying `corporate-react-v2`.
- **Index the chip maps, do not assert them.** Render only when the value is
  present AND known to the map (`c.proctoring && PROCTORING_CHIP[c.proctoring]`),
  falling back to the em dash. `ATTEMPT_STATUS_CHIP[c.attemptStatus]` in the
  same row is still an unguarded lookup — one unknown enum value from the
  backend takes the page down the same way.

## List state survives a detail-page round trip (DEV + UAT, 2026-09-08)

Opening an assessment and coming back used to drop the recruiter on a
freshly-mounted list: tab back to **All**, filters and search cleared, the
infinite-scroll reveal snapped to the first batch, scrolled to the top. On a
filtered, scrolled list that reads as the work being thrown away.

`assessments/_hooks/assessmentsListPersistence.tsx` holds a snapshot of
view (assessment-wise / candidate-wise), status tab, search, filter state, the
infinite-scroll reveal count **per view**, and the scroll position. Three
things about it are load-bearing:

- **It is not React state.** The snapshot is a plain mutable object behind a
  stable ref; `useAssessmentFilters` and `AssessmentsView` read it once via lazy
  `useState` initializers and write back in effects. A scroll-position write
  must not re-render the list it is scrolling.
- **It is scoped to `assessments/layout.tsx`, not the app shell.** That scope
  IS the reset behaviour: navigating to Dashboard or Roles unmounts the
  assessments segment and the snapshot goes with it, so coming back later
  starts clean. `/v2/assessments` ⇄ `/v2/assessments/[id]` stays inside the
  layout and keeps it. There is no reset code.
- **`useInfiniteScroll` skips its reset-to-page-size effect on the mount run.**
  That effect fires on mount like every effect; without the guard it stamps the
  restored reveal count straight back down to `PAGE_SIZE` before the browser
  paints. The hook takes an optional `persist` handle
  (`{ initialLimit, onLimitChange }`) — absent everywhere else it is used.

Earlier shapes of this hook crashed the list into the error boundary's
**"Something went wrong"**. The provider hands consumers a *stable* value whose
`snapshot` getter only reads `.current` later, from an effect or a lazy
initializer — never during a render. Touching the ref during render, or handing
down a fresh object each render, is what breaks it.

## Candidate PDF report

The detail drawer's download serves the **same PDF the admin side does**:
`corporate-node` proxies student-node's `POST /students/assessments/generatePDFReport`.
Proxied, not called from the browser, because that endpoint is unauthenticated
and the tenant guard must run first. It is rendered on demand (~10s), one PDF
per submitted part.

### Custom has no PDF — its report is the Excel sheet

`generatePDFReport` branches per assessment type (behavior, communication /
hinglish, aptitude, role-based, ai_interview) and **throws
`Unsupported assessment type: custom_assessment`** for Custom. The platform has
never rendered a Custom PDF; student-node's own `checkReportAvailability`
returns `available: false` for `Custom_Assessment` outright, which is why the
admin dashboard greys the button out for it.

Corporate v2 did not apply that rule, so the drawer's menu listed Custom
alongside the other parts and picking it surfaced as a **502 "Failed to fetch
the report"** — an infrastructure-shaped error for something that simply does
not exist. Because "Download all reports" stops at the first failure and the
parts are ordered by `at.type_name` (**Aptitude → Custom_Assessment →
Role_Based**), the parts queued behind Custom never downloaded either: a
"3 PDFs" click delivered one.

Fixed 2026-09-08 (DEV + UAT; PROD pending):

- `corporate-node` `downloadCandidateReport` rejects `type=Custom_Assessment`
  with a **404** naming the sheet, and drops Custom from the untyped path too,
  so a Custom-only candidate 404s instead of being silently handed a different
  part's PDF via `targets[0]`.
- `corporate-react-v2` `ReportDownloadMenu` routes the Custom row to
  **`POST /candidates/export { selectedEmails: ["<email>"] }`** — a GET
  `?selectedEmails=` query string until 2026-09-18, see Export Sheet above —
  the existing admin-node `exportStudentData` proxy, whose float export
  carries a `Custom Assessment %` column — and saves it as `.xlsx`. Rows name
  their format (`PDF` / `Excel`) only on a mixed float, and the footer reads
  "N files" rather than "N PDFs" when the two are mixed.

Verified on UAT against a live Aptitude + Role_Based + Custom float: Custom
→ 404, Aptitude → 240 KB PDF, Role_Based → 169 KB PDF (the part that used to be
lost), Excel → 7 KB xlsx, untyped → the Aptitude PDF.

### A drop-off with nothing scored says so, and does not block the other parts

The same shape of bug as Custom above, from the other direction. A candidate who
walked out of a part before anything was scored still had that part offered in
the menu; asking for it made student-node render a PDF it had no scores for, it
threw, and corporate-node's catch answered **502 "Failed to fetch the report"** —
an outage-shaped error for an ordinary state. And because "Download all" stopped
at the first failure, the part that DID have a report never downloaded: on the
UAT float `Reg details (Apt & Comm)`, candidate `jershini.y+ohufwrgg@…` (both
parts DROPOUT — Aptitude unscored, Communication scored) got nothing at all.

**Submission is not the test — being SCORED is.** A drop-off is scored (the
dropout cron writes scores and leaves `submitted = false`), so a scored drop-off
has a real report and always did.

Fixed 2026-09-08 (DEV + UAT; PROD pending):

- `corporate-node` `getReportTargets` carries a `renderable` flag per part,
  mirroring student-node's own `checkReportAvailability`: not Custom, attempted
  or submitted, and `scores_calculated` — with AI Interview's fallback of "a
  finalized `ai_interview_scores` row exists", because that PDF renders straight
  off the score row and the flag can lag. Mirrored as SQL rather than asked over
  HTTP because that endpoint is JWT-private and corporate-node holds no student
  token; SOURCE OF TRUTH is `student-node app/handlers/common.js`.
- `downloadCandidateReport` 404s an unrenderable part with the REASON — "did not
  finish X, and the attempt was never scored" or "X is still being scored" — and
  the untyped path now picks the first part that HAS a report rather than the
  first part.
- The BFF (`/api/assessments/[id]/candidates/report/download`) passes a 4xx
  message through instead of flattening every 404 to "No report available for
  this candidate".
- `ReportDownloadMenu`'s "Download all reports" treats a 404 as a skip, keeps
  going, and reports what it skipped ("Downloaded 1 of 2. No report for
  Aptitude."). A real failure still stops the run.

Verified on UAT with that candidate: Aptitude → 404 + reason, Communication →
353 KB PDF, untyped → the Communication PDF. Same on DEV against float
`c7da1478…`. The "still being scored" wording has no data to exercise it on
either env (no `submitted = true, scores_calculated = false` rows).

## Bulk report bundle — every selected candidate's PDF, zipped

The bulk-bar's "Download Performance Report" used to write a **CSV of the
drawer's numbers**. A recruiter forwarding a candidate's performance sends the
report, so they went back and fetched the PDFs one at a time afterwards. Since
2026-09-08 (DEV + UAT; PROD pending) it queues the **real PDF reports** for the
whole selection and returns one zip — a folder per candidate, one PDF per
assessment type they attempted, so a Mix & Match float yields both their
Communication and their Aptitude report.

**It lives in `admin-node`, not `corporate-node`.** admin-node owns the
`assessment` schema, the BullMQ workers, the archiver bundle pattern
(`exportInstitutesBundle`), the OCI storage helper and the mail relay.
corporate-node reading `assessment.*` for this would have been cross-service
database access, and it had to re-derive "which parts does this float have" to
do it.

| Piece | Where |
|---|---|
| Start | `POST /assessment/reportBundle` `{corporateId, assessmentId, emails[]}` -> `{exportId, topic, reportCount, candidateCount, deliverTo, skipped[]}` (202) |
| Status | `GET /assessment/reportBundle/:exportId?corporateId=` |
| File | `GET /assessment/reportBundle/:exportId/file?corporateId=` -> a **signed 5-minute URL**, not the bytes |
| Progress | the EXISTING `GET /events/subscribe?topic=report-bundle:<exportId>` |
| Queue / worker | `report-bundle` (`app/queues/setup.js`), `app/queues/reportBundleWorker.js` |
| Record | Redis hash `report-export:<exportId>`, 24h TTL |

### Several floats in one export — the ATS (since 2026-12-17)

The same job also serves the **ATS Report Download** (Roles → Applicants → tick
candidates → Report Download). An ATS role's rounds are separate floats, so the
start call also takes
`{corporateId, sources: [{assessmentId, emails[], label}], title}` (1–50
sources; `label` = round name, `title` = role title → zip `<role> - performance reports.zip`).
Each source is planned like a single float, then merged (`mergePlans`: one PDF
per `assessment_assigned_id`, skips de-duplicated). With a label, PDFs are named
`<candidate> (<email>)/<round> - <type>.pdf` and skip reasons start `<round>: `;
without one (the Assessments page) names are unchanged. Any source not owned by
the corporate → 404 for the whole export.

corporate-react-v2: `POST /api/roles/:id/applicants/report/bulk {applicantIds, stageIds}`
→ corporate-node `POST /corporates/:cid/roles/v2/:roleId/applicants/report-sources`
(permission `downloadApplicantReports`; batch version of the single round report's
lookup: v2 stage = dispatch parts, else the stage's map; legacy round = drive cell
assessments; emails from the applicant rows) → admin-node `POST /assessment/reportBundle`
with `sources`. Status/events/file: `/api/roles/:id/applicants/report/exports/:exportId[/events|/file]`.
Both screens share `src/hooks/useReportBundle.ts` and `src/lib/api/reportBundle.ts`,
and show the same `ReportBundleProgress` panel (download if you wait, email otherwise).
Custom-assessment rounds are skipped in the zip (listed in `skipped-candidates.csv`) —
the ATS used to add a per-candidate .xlsx for them. Verdict overrides are not stamped on
bundled PDFs (same as the Assessments bundle; the single drawer download still stamps them).
Shipped: admin-node DEV bd39878 / UAT 0530cdc6, corporate-node DEV b26f1c09 / UAT 116a454b,
corporate-react-v2 DEV f9075c4f / UAT 737d6536. PROD pending.

### One export is one BullMQ flow

A `render` child per PDF under a single `bundle` parent. BullMQ will not run the
parent until every child has finished and hands it their return values via
`getChildrenValues()`, so **"are all the PDFs done" is not bookkeeping this code
does** — a counter of our own would be the same idea with our own races.

Children return object-storage **keys, never PDF bytes**: a job's return value
lives in Redis, and a large export as base64 would be hundreds of MB of it. Each
child uploads its part under `report-bundles/<exportId>/parts/`; the parent
streams them into the archive (`zlib level 0` — the entries are already
compressed PDFs) straight into a multipart upload, then deletes the parts.

A child that exhausts its retries **returns** `{failed}` rather than throwing:
a thrown final attempt fails the flow parent, which would discard every other
candidate's report over one that would not render.

### Delivery: mail unless downloaded

There is no "watch or email?" choice for the caller. Fetching the file marks it
collected; a **delayed job** (60s) emails a signed, 7-day link if nothing ever
did. An earlier cut tracked live viewers to decide, and a pod dying with a
stream open would have suppressed the mail **forever** — a failure that loses
the user's work and logs nothing.

The recipient is the **address on the JWT**, never the request body: otherwise a
valid session is a way to have a bundle of candidate reports mailed anywhere.

`ReportBundleDialog` (corporate-react-v2) counts the reports as they land and
names which way the zip is coming — keep it open and the browser downloads it,
press **"Email it to me instead"**, close the tab, or pass the 3-minute ceiling
and the mail takes over. It flips to the mail wording the moment that becomes
true, and names the address rather than implying one. The export keeps running
server-side whatever the dialog does.

### The selection is uncapped

A whole roster is a legitimate ask; the queue is what makes it safe. Every
render is a **Puppeteer page inside student-node** — the same process serving
candidates who are mid-assessment — so `REPORT_BUNDLE_CONCURRENCY` (default 3)
is a **safety limit, not a throughput dial**. A large export is slow, not
dangerous, and arrives by email, which is the right shape for work that takes an
hour. Set `RUN_REPORT_BUNDLE_WORKER`-style gating per pod if PROD ever needs to
keep total render concurrency below what student-node can absorb.

### Gotchas

- **Progress events carry counts only.** `/events/subscribe` is topic-based and
  **unauthenticated**, so no email, name or score is ever published on it. The
  BFF builds the topic itself and never accepts one from the client — passing a
  caller-supplied topic through would let a recruiter subscribe to an admin's
  assignment-job stream.
- **The login JWT carries no email — the delivery address comes from the BFF.**
  `createLoginToken` (user-management-node) signs exactly
  `{ role, _id, corporate_id | institute_id | student_id }`. The first cut read
  `res.locals.user.userEmail` and so refused **every real session** with "this
  session has no email address on it" (fixed 2026-09-08, DEV + UAT). The
  corporate BFF now resolves it with `lib/api/creatorEmail` — token first, then
  the auth service's profile for that `_id`, the same resolver behind
  create-assessment and add-candidates — and passes `requestedBy`. It travels in
  the body because admin-node has no other way to learn it, but it is
  server-derived, so the browser still cannot choose where a bundle of candidate
  reports is mailed. An address that cannot be resolved is refused up front:
  the fallback delivery IS the email.
- **Ownership is enforced in the BFF**, via `assertOwnsAssessment` — the same
  boundary the assessment-creation routes use, because admin-node's
  `/assessment/*` endpoints are admin-scoped by design.
- **Redis pub/sub has no replay.** A small export can reach READY before the
  browser's stream is open, so the client also probes
  `GET .../report/exports/:exportId` once on attach.
- **Custom and never-attempted candidates** are named with a reason in
  `skipped-candidates.csv` inside the zip, so a short bundle explains itself
  rather than leaving a recruiter to count 7 PDFs against 10 ticked rows.
  The Name column is filled for never-attempted candidates too:
  `ReportBundle.getBulkReportTargets` returns every assigned row with an
  `attempted` flag (it used to filter to attempted rows, so their Name was
  blank), and `planTargets` keeps the name but never renders those rows. The
  name follows the roster: profile full name → first + last name → email.
  DEV+UAT 2026-09-24 (admin-node `6d85776` / UAT `6eeecdb`); PROD pending.
- **admin-node UAT has its own Redis** (`172.17.0.1:6379`) while DEV points at
  `129.154.231.72:6377`, so the unnamespaced `report-bundle` queue name cannot
  collide across environments. (corporate-node UAT also moved to its own Redis
  on 2026-12-04; it used to share DEV's.)

## Tenant scoping

`verifyToken` proves the JWT is signed; it does **not** check that
`:corporateId` is the caller's. `app/helpers/assertCorporateScope.js` does, and
every one of these handlers calls it first (403 on mismatch). Every other
`/corporates/:corporateId/*` route in the service still has that gap — worth a
separate audit.

## Loading states

Every screen (dashboard, assessment-wise, candidate-wise, and the per-assessment
L2 detail page) shows **skeleton loaders**, not text. Two rules make them worth
the code:

- The skeleton reuses the **real structural classes** — `.kpi-grid`/`.kpi`,
  `.panel`, `.aa-split`, `.rail` on the dashboard; the real `<table class="ma-tbl
  ma-tbl--assessments">` shell on the lists. Only the content atoms become
  `.skeleton` spans. So the card chrome, the grid and the fixed column widths are
  already final and nothing reflows when data lands.
- `CockpitSkeleton` must carry `data-block="attempt"|"competency"|"yoy"`. That
  attribute is what the rule `.content-col > [data-block=…] { grid-column: span 1 }`
  keys off. Without it those blocks inherit `grid-column: 1 / -1`, render
  full-width, then re-flow into pairs — the exact shift the skeleton exists to
  prevent.

Counts that are not known yet shimmer rather than render `0` (status tabs, type
legend, candidate total, the `Updated` stamp). A `0` and "we have not loaded it"
look identical, and the first claims the corporate has nothing.

Two gotchas found building this:

- `.cal` (the rail's mini calendar) sits on `--bg-surface`, which is **also the
  `.skeleton` base colour** — placeholders inside it vanish into one solid grey
  block. `dashboard.css` steps the ramp up inside `.cal` only.
- The DS `.skeleton-overlay` is `position: absolute` and collapses to a strip
  with no real layout behind it. These skeletons are deliberately **in-flow**
  instead.

The L2 detail page (`assessments/[id]/_components/DetailSkeleton.tsx`, wired in
`AssessmentDetailView` where a one-line "Loading assessment…" panel used to be)
follows the same rule: it renders the real `PageHeading` band, the four-card
`.kpis` row and the `.panel.ad-merge` card with its `.aa-split` donut/roster
halves, with only the content atoms as `.skeleton` spans. Its sizes live in
`assessment-detail.css` under `.ad-sk-*`.

One difference from the list screens' `TableSkeleton`: the roster's **column
headers are skeleton blocks, not real labels**. The detail table's columns
depend on the assessment's own types (one "Overall Performance" column for a
single-type assessment, one per type for a mix-n-match float), and the types are
exactly what is still being fetched — naming them would be a guess that reflows
half the time.

## Deploy

- `corporate-node` → `./auto_deploy.sh corporate-node UAT` (docker, container `corporate`).
- `corporate-react-v2` → systemd `:3014`; build **on the box** (`npm run build`),
  then `sudo systemctl restart corporate-react-v2`. **`rm -rf .next` first if a
  route was deleted since the last build.** `next build` does not prune a
  removed route's artifacts, so an incremental build over a deletion leaves a
  route entry whose client reference manifest is gone and that path answers
  **500, not 404** (`InvariantError: The client reference manifest for route
  "…" does not exist`). Hit exactly this on DEV after the report-v2 revert. Needs `CORPORATE_API_URL`
  in `.env.local` pointing at that env's corporate-node.
- `corporate-react` → `./auto_deploy.sh corporate-react UAT`. **Must be built on
  the UAT box**: env values are inlined at build time, so a DEV-built bundle
  sends UAT users to DEV. Verify with the DEV-URL grep in
  [v2-strangler-fig.md](./v2-strangler-fig.md).
- DB: one expression index, `student.student_personal_profile
  (LOWER(TRIM(primary_email)))` — the join every candidate view makes. 82ms →
  32ms on DEV. Applied DEV + UAT; **PROD pending**. See DB-Scripts
  `Corporate Assessment Dashboard/20260825T173221Z__spp_email_lower_trim_index.sql`.

## Status

DEV and UAT: live. PROD: not deployed, and the index is not applied there.

**2026-09-07** — the corporate-v2 assessment work was promoted to UAT (27
commits: the create-assessment wizard, the Manage/Cancel/Share detail actions,
Add-candidates from the detail page, and a batch of validation fixes). Rules
worth knowing from that batch:

- **`cancelled` is now a REAL corporate status.** The detail page has a Cancel
  action and the list has its own Cancelled tab, so it must appear in the status
  filter. `draft` is still unreachable — a corporate assessment does not exist
  until it is floated — and remains filtered out.
- **`min`/`max` on a number or date input is advisory in this wizard.** It
  advances on a button click, not a form submit, so the browser never runs
  constraint validation: a negative question count, a 0-minute exam and a
  back-dated start all had to be enforced in code. `isTypeConfigValid` is, per
  its own docstring, the ONLY gate between the config panels and a floated
  assessment — anything a panel exposes has to be range-checked there.
- **Optimistic roster rows must reconcile on the lowered email.** The roster is
  grouped by it upstream (`getCandidates`), so concatenating an optimistic row
  onto the fetched list showed the same candidate twice, and Total Candidates
  counted both, until a refresh corrected it.
- **The report-v2 pages stay reverted.** `reportRouteFor` /
  `REPORT_ROUTE_BY_TYPE` were dropped with them; `hashSeed` lived in that block
  and is still needed by the dummy candidate fields, so it survives on its own.
  Both promotions conflicted here — resolve by keeping the routing OUT.

**2026-09-01 (latest)** — the candidate drawer's download button now lets the
recruiter **pick which report**. The PDF is rendered per ASSIGNMENT, so a Mix N
Match float has one per submitted part, and the endpoint falls back to
`targets[0]` from a query ordered by `at.type_name` when no `?type=` is given.
On a Communication + Aptitude float that is always Aptitude, and the
Communication PDF was unreachable from the UI. One part still downloads on a
single click; several open a menu of the parts plus "Download all reports",
fetched SEQUENTIALLY because each PDF is rendered on demand (~10s) and firing
them together turns one click into several concurrent render jobs. `?type=`
matches the RAW column value, so the display name's spaces go back to
underscores ("AI Interview" -> "AI_Interview").

**Stacking trap:** the menu is portaled to `<body>` and must out-stack the
drawer it opens from. `.acct-menu` (the container it reuses) sits at
`--z-overlay` (50) because the sidebar's account menu has nothing above it, but
`.drawer-sheet` uses a **raw** `z-index: 69` and its panel is opaque, so the
menu first shipped rendering at the correct coordinates *underneath* the drawer
and clicking Download looked like nothing happened. `--z-tooltip` (70) is the
only token above that raw 69 — **but not enough on the role page**: the Roles v2
candidate drawer is a level-2 drawer (`role-page.css`: `.drawer-sheet[data-level="2"]`
= `--z-tooltip + 1` = 71), so on a Multiple Assessments round (e.g. Communication +
Aptitude, shown as one Mix N Match report) the menu again opened *under* the
drawer and "Download report" looked dead (PROD 2026-12-21, role 761a44d8 — no
download request ever reached corporate-node). Since 2026-12-21 `.rdl-menu` is on
`--z-popover` (90): DEV b9813e23, UAT 35c312bd; PROD pending. Anything else portaled out of a drawer has the
same trap — `.batch-pop` (ValuePopover) is still at 50 and would be invisible
if it were ever used inside one.

**2026-09-01** — "Mix N Match" is now a real option in the Filters
panel's **Assessment type** list, not just a legend entry. The legend had been
counting multi-type floats with their own colour swatch while the filter offered
only the four real types, so there was no way to narrow to them. It is a
sentinel value (`MIX_MATCH_FILTER_VALUE`, deliberately not a real type name so
it cannot collide with `a.types`) that the predicate reads as
`types.length > 1`; Assessment-wise view only, because `mixMatchCount` is
undefined in the Candidate-wise view.

**2026-09-01 (later)** — the candidate report drawer build-out and the whole
`/v2/reports/*` report-v2 section were **reverted from DEV and UAT** on request
(6 revert commits, tip `43cd239`). Those routes now 404 by design. The work is
preserved in full on branch **`feat/candidate-report-drawer-report-v2`**, which
also carries two later Mix N Match fixes that never reached Development/UAT.
Re-landing it is not a plain merge: git will not reapply a commit the target has
reverted, so merge that branch **and then revert the reverts**.

**2026-09-01** — counts aligned to admin v1 and both missing score breakdowns
shipped (DEV + UAT). Verified against meesho on UAT, which now matches the
admin screen exactly: **11 active / 160 sent / 48 taken / 67 candidates**.
Same release adds the Aptitude + Communication "Assigned level", and promotes
the trimmed sidebar (Dashboard · Assessments · **Back to ATS**) that brings
corporate v2 to parity with the institute TPO shell. Corporate's back link
targets `v1("/dashboard")`, not `v1("/")` like institute: corporate-react's
`AuthRouter.js` redirects `/` to `/signin` unconditionally, so bridging to the
root bounces a signed-in recruiter to the login screen.

UAT now carries open assessments (288 floats, 9 active as of 2026-08-31), so
the schedule's week view populates. The earlier "Nothing open" state was the
data being stale, not a bug.


## Creating an assessment — the float wizard

*(LIVE on DEV + UAT since 2026-09-05.)*

`/v2/assessments/new` is a 4-step wizard (Setup → Configuration → Send →
Review and Float), a port of admin-react-v2's float flow. The **UI shipped
before the backend did**: for a while every one of its BFF routes was a dummy
stub returning fixed data. They are now wired to the real service.

**No new backend was written.** The wizard reuses admin-node's `/assessment/*`
endpoints verbatim — the same ones admin-react-v2's wizard calls — rather than
duplicating several hundred lines of assign/provision/invite logic into
corporate-node-v2:

| BFF route (`corporate-react-v2`) | admin-node endpoint |
|---|---|
| `GET /api/entities/assessment-types` | `getSubscribedAssessmentByCorporate` + `getInstituteSubscriptionQuota` |
| `GET /api/assessments/aptitude-topics` | `getAptitudeTopics` |
| `POST /api/assessments/ai-interview/suggest-parameters` | `/ai-interview/suggest-parameters` |
| `POST /api/candidates/parse-sheet` | `parseCandidateSheet` |
| `GET/POST /api/entities/recipient-lists` | `getStudentLists` / `saveStudentList` |
| `POST /api/assessments/mix-match` (the float) | `createSectionquestions` (Custom only), then `assignMixMatchAssessment` |

### Corporate microphone/audio verification default (2026-09-11)

In DEV and UAT, admin-node's `assignMixMatchAssessment` enables
`allowVerification: true` on every new corporate part after merging the group
and part payloads. The corporate wizard removed its biometric toggle but still
sends `biometric: false`, which its BFF forwards as `allowVerification: false`.
The backend now overrides that stale hidden value, so newly floated corporate
assessments include the camera/audio verification step across assessment types.
College floats retain their explicit verification setting and default to On
when it is missing. Existing assignment maps are not backfilled, and proctoring
remains a separate setting. No database migration is required.

### Why a corporate JWT is allowed to call admin-node

`assignMixMatchAssessment` is `isPrivate: true` — it needs *a* valid PluginLive
JWT, but has **no per-entity role check**; it reads `entityType`/`entityId`
from the request BODY. A corporate recruiter's token is a valid token, and on
both DEV and UAT **`corporate-node`'s `LOGIN_SECRET_KEY` and `admin-node`'s
`JWT_SECRET_KEY` are the same secret**, so it verifies.

Because admin-node trusts the body, **the BFF is the security boundary**: every
route above derives the corporate from the forwarded JWT
(`corporateIdFromRequest`) and pins `entityType: "corporate"`. The browser
sends a stand-in `entityId` of `"me"`, which is ignored for scope — a recruiter
cannot float for another corporate.

**Auth asymmetry worth knowing:** corporate-node verifies `issuer`/`audience`
(`pluginlive.com`); admin-node does not pass those options at all. A token
minted without `iss`/`aud` works against admin-node but 401s on corporate-node
with `jwt audience invalid`.

### Corporate floats only

`broadcast` and `recurring` schedules are college-only
(`unschedulableSelectionReason` refuses any non-college segment), so the wizard
never offers them here. `mix-match` implements only the one-time corporate path
and rejects the other two explicitly, since the draft is client input. There is
no degree/department cohort — a corporate candidate needs none.

### Config gotcha — `ADMIN_API_URL`

The wizard needs **`ADMIN_API_URL`** in `corporate-react-v2`'s environment
(DEV `https://api-admin.dev.pluginlive.com/`, UAT
`https://api-admin.uat.pluginlive.com/`). It lives in `.env.local`, which is
**gitignored** — so it does NOT arrive with a branch merge and must be set on
each box by hand. Without it every wizard route 502s and the log says
`ADMIN_API_URL is not configured`. This is exactly what happened on the first
UAT rollout.

### Known parity quirk

admin-node answers the float with **`mixMatchGroupId`**, but
`StepReviewAndFloat` reads `result.groupId` for its redirect, so the `groupId`
query param is never set. Harmless (the confirmation dialog keys off
`floated`/`name`/`count`) and **admin-react-v2 behaves identically** — parity,
not a regression.

### The float confirmation is one-shot (DEV + UAT, 2026-09-08)

After a float the wizard hard-navigates to
`/v2/assessments?floated=1&name=&count=…` and the list opens the "<name>
created" dialog off those params. They used to be stripped only when the
recruiter dismissed the dialog, which left `floated=1` sitting in that history
entry — so opening a row and pressing Back, refreshing, or reopening the tab
all replayed a confirmation over a list already read. It hit new corporates
hardest: floating is the first thing they do, so that URL is the entry they
keep returning to, while anyone arriving from the sidebar gets a clean URL and
never sees it.

`AssessmentsView` now consumes the notice ONCE on arrival — reads the params
into state and `history.replaceState`s them off the entry immediately — so the
dialog renders from state and there is nothing left in the URL to replay.
`history.replaceState`, not `router.replace`: the page arrives via a full
document load and replacing to the same pathname never propagated to
`useSearchParams`. admin-react-v2's `ManageAssessmentsView` still has the
original URL-driven version and the same replay exposure.

### Ports differ per environment

`corporate-react-v2` listens on **:3012 on DEV** but **:3014 on UAT** (where
:3012 is `institute-react-v2`). nginx `corp-react.conf`'s `location /v2`
proxies to the right one; check the unit's `Environment=PORT` before curling a
box directly.


## Managing a floated assessment (LIVE on DEV + UAT, 2026-09-07)

The detail page's write actions all go to admin-node's `PUT /assessment/details`
(the one exception is Add candidates, which uses `addStudentsToAssessment`).
Every one of them takes the **mix-match group id** — what this page calls the
assessment id — and applies across every part of the float.

| Action | Endpoint |
|---|---|
| Add candidates | `POST /assessment/addStudentsToAssessment` |
| Manage — name, end date/time, proctoring | `PUT /assessment/details` |
| Remove Candidate | `PUT /assessment/details` `{removeAssignedIds}` |
| Cancel assessment | `PUT /assessment/details` `{endTime: now, closeNow: true}` |

**The BFF is the tenant boundary.** admin-node reads the float id straight off
the request body and does NOT check who owns it — it was built for admins, who
legitimately act on every entity. So every corporate write first passes
`assertOwnsAssessment()`, which re-reads the assessment through corporate-node's
corporate-scoped overview. A foreign id 404s.

### Cancelled is its own status (DEV + UAT, 2026-09-07)

Cancelling closes the window — but so does a natural expiry, so the dates alone
cannot tell the two apart and a cancelled float used to read as **Expired**.
A nullable **`cancelled_at`** on both assessment map tables now records the
intent alongside the effect (DB-Scripts
`Corporate Assessment Cancellation/20260907T111359Z__assessment_map_cancelled_at.sql`;
DEV+UAT applied, **PROD pending — apply it BEFORE deploying corporate-node there,
or `statusOf` selects a column that does not exist**).

admin-node stamps it when `closeNow` is used; corporate-node's `statusOf` checks
it first and returns `"cancelled"`. Wired through all four readers (list, detail,
dashboard) so the status cannot disagree between screens, and the list has a
**Cancelled** tab that self-disables at zero.

**No backfill.** Rows cancelled before the column read NULL and keep saying
Expired.

### Cancelled assessments stay off the calendar (DEV + UAT, 2026-10-06; PROD pending)

The dashboard's **This week** rail (`dashboard/v2/summary` → `week`) and the
full schedule (`dashboard/v2/schedule`) now drop any float with `cancelled_at`
set (for a mix & match float, any cancelled part — `MAX(cancelled_at)`, same as
the list). Before this, a float cancelled mid-window kept showing on every day of
its window.

Gotcha behind it: `getPartCandidateGrain` aggregated `cancelled_at` in
`float_rows` but the **final SELECT never returned it**, so `foldFloats` always
saw `cancelledAt: undefined` — the schedule's `statusOf` could never say
"cancelled" either. Fixed by selecting `f.cancelled_at` (corporate-node
`4a74c2b8` + `2b34e04e` on Development; UAT `8c5774b0` + `6e838baa`).

### List "Ends in 7 / 30 days" filter excludes ended assessments (DEV + UAT, 2026-10-06; PROD pending)

The assessments list's Validity filter (`Ends in 7 days`, `Ends in 30 days`,
`Already ended`) is client-side (`useAssessmentFilters.ts → matchesValidity`).
It used `daysUntil`, which rounds **up** — so an assessment that ended under 24h
ago read `-0` days, and `-0 >= 0` kept it in "Ends in 7/30 days" (and out of
"Already ended"). Ended-ness is now decided off the raw end time; the day count
only bounds the upper limit. corporate-react-v2 `15e7c6e` (Development) /
`4a0e922` (UAT).

### Reopen has to CLEAR the cancellation (DEV + UAT, 2026-09-08; PROD pending)

Reopening a cancelled assessment did nothing you could see. The call returned
`{ok: true}`, the end date moved — and the assessment stayed **Cancelled** on
the list, in the header and on the dashboard, while a candidate opening the
invite was still told *"This assessment has been cancelled and is no longer
available."*

Two separate holes, both in `PUT /assessment/details`:

1. **`cancelled_at` was never cleared.** `closeNow` stamps it (above) and
   nothing unstamped it. `statusOf` answers `"cancelled"` off that column
   **before it compares any dates**, and student-node's `assignmentWindowState`
   reports `cancelled: cancelled_at != null` — so no amount of moving the window
   could undo it. There is now a `reopen: true` flag, the mirror of `closeNow`,
   which sets it back to NULL. Explicit rather than implied by a new window, so
   an ordinary Manage save on a cancelled assessment cannot silently un-cancel
   it (verified: a plain PATCH leaves it Cancelled).
2. **`startTime` was accepted by every caller and applied by none.** The Reopen
   dialog and the Manage drawer both send it; it was neither declared in
   `updateAssessmentDetailsSchema` nor destructured in
   `updateEditableAssessmentDetails`, so a reopened assessment kept the start it
   was cancelled with. It is now applied on the same wall-clock convention as
   `endTime` (a date with no time means the START of that day, mirroring its
   end-of-day default), and the end-after-start check compares against the start
   being set in the same call rather than the stored one.

Verified on a real cancelled float on both environments: `cancelled` →
`scheduled`, the start actually moves, `cancelled_at` is NULL on every part, and
student-node then tells the candidate *"This assessment opens on 12 Sept 2026,
9:00 am IST"* instead of the cancellation notice. The corporate BFF's
`/reopen` route sends `reopen: true`; nothing else does.

| Action | Endpoint |
|---|---|
| Reopen assessment | `PUT /assessment/details` `{startTime, endTime, reopen: true}` |

### Cancel means the window closes

There is no `cancelled` column anywhere on the assessment maps, so cancelling
moves the float's end time to now. That is also exactly what stops candidates:
student-node re-checks the window in `getAssessmentQuestions` and answers
**410 `ASSESSMENT_WINDOW_CLOSED`**, so starting, resuming and stale open tabs
are all refused, and the float drops out of the candidate's active list.

Two backend fixes were needed to make it honest:

- **admin-node `closeNow`** — the existing guard rejects `endTime <= startTime`,
  so an assessment cancelled BEFORE it started could only get a one-second
  window. `closeNow:true` opts out of that guard; ordinary edits keep it.
- **corporate-node `statusOf` precedence** (`helpers/corporateAssessmentSql.js`)
  — it asked "starts later?" before "already ended?", so a float cancelled
  before its start still read `scheduled`. Ended is checked first now.

**Known gap:** `submitAssessment` is NOT window-gated, so a candidate who
already had the questions loaded can still submit that in-flight attempt. This
is pre-existing — the same is true of any assessment whose window simply
expires mid-attempt.

### Closed assessments use the dedicated Reopen action (DEV + UAT, 2026-09-09)

Completed, cancelled and expired assessments hide Manage, Share, Add candidates
and Cancel. Their only header action is **Reopen**, which opens the shared
start/end window editor and calls the dedicated corporate BFF `/reopen` route.
This supersedes the short-lived 2026-09-08 implementation where Manage survived
only for expired assessments.

The Reopen confirmation is disabled for the seeded, already-closed window. It
becomes available only after the recruiter changes the window, the end is not
before the start, and the **end date and time are in the future**. A changed but
still-expired end shows “Choose an end date and time in the future.” The BFF
enforces the future-end rule again against the current IST wall clock before it
calls admin-node, so a crafted request cannot reopen onto an expired window.

### Reopen after a cancel in the same visit updates the page (DEV + UAT, 2026-09-23; PROD pending)

Cancelling and then reopening on the same visit used to leave the detail page
showing **Cancelled**: the chip, the "This assessment is cancelled" banner, and
the Reopen-only header, with Manage and Share hidden. This happened even though
the server had reopened it. Only a page refresh showed the real state.

`useCancelFlow` keeps a local `cancelled` flag so the header flips the moment the
cancel succeeds, before the refetch lands. `AssessmentDetailView` ORs that flag
into `finished`, `showCancelled` and the status chip. Nothing ever cleared it, so
it outvoted the refetched status. The hook now exposes `clearCancelled()`, and
the Reopen dialog's success path calls it before `retry()`. The server's answer
(Upcoming or Live) then decides the header.

corporate-react-v2 `fc92767` (Development), `7fe97c7` (UAT merge). This is
front-end only: no API or data change.

### No mail leaves a closed window (DEV + UAT, 2026-09-08)

`helpers/assessmentInviteEmail.js` refuses **every** candidate-facing send once
the assessment's deadline has passed:

```js
if (deadlineResult?.expired) return false;   // sendAssessmentInviteEmail
```

`sendFloatInvites` treats that `false` as "skip this candidate", so a reminder
or resend on an expired float walks the whole roster, mails nobody and returns
`successCount: 0` — a plain zero with no reason attached.

The detail page used to report that zero as **"No reminders sent — everyone
selected has already attempted it"**, with a *Not started* candidate visible in
the same table. Nobody had attempted anything; the window was shut. Two fixes:

- **Both mail actions disable once the window shuts** (expired OR cancelled —
  cancelling moves the end time to now), and their tooltips name the closed
  window and point at the end date in Manage, which is what reopens the float.
  A doomed send no longer leaves the browser.
- **Where a zero can still arrive**, the toast reports what is known instead of
  asserting a cause: "already attempted" is claimed only when the client can
  see it is true (`nudgeCount === 0` / `resendTargets.length === 0`).

**Resend was the worse half of the same bug.** `resendInvitesToStudents` runs
with `deferEmail: true` and resets each part's attempt state BEFORE
`sendFloatInvites` is called — so on an expired float it wiped a drop-off's
attempt, then the mailer refused, then the toast said nothing had happened. The
UI gate closes that path, but **the endpoint itself is still unguarded**: a
direct call to `/assessment/resendInvites` on an expired assessment will still
reset attempts and mail nobody. A backend guard is the remaining work.

Guarded by `scripts/check-closed-window-mail-actions.mjs` (16 checks).

### Status vocabulary: Upcoming and Finished (DEV + UAT, 2026-09-08)

`scheduled` IS "Upcoming" — the state already existed under a scheduling name,
so it is relabelled rather than joined by a second status. `displayStatus()`
derives Live from it once the start instant passes, because nothing server-side
flips the stored value at that moment; `now` is passed in as a parameter so the
server's clock never renders into HTML the browser then disagrees with.

**"Completed" is now "Finished"** in the chip, the status label and the list's
tab strip. Chip hues moved with it: Live is info blue plus the red "right now"
dot, Finished takes the green Live used to wear, Upcoming is brand/accent,
Expired grey, Cancelled red. Every hue is a chip class, so it stays a token
lookup.

Expired assessments are folded into **Finished** everywhere on the list: the
Finished tab, the Status filter predicate, and the Status filter's option count
all use the same canonical status mapping. A count must therefore match the
rows the filter will show, rather than reporting only rows stored as
`completed`.

The **Overall Performance and time-taken columns are gone** from the candidates
table, the CSV export, the list's band filter and the candidate drawer's KPI —
header and cell commented out together, with the `score` / `time` sort keys left
wired in `sortValue` so restoring a column is an uncomment rather than a
re-derivation. Communication's breakdown now reads by competency area
(Reading / Writing / Listening / Speaking) instead of by question type.

### AI Interview "Additional instructions" in the Manage drawer

admin-node's configuration payload has **two fields keyed `instructions`**: the
interviewer's instructions (group `guidance`, from `ai_interview_config`
`interview_instructions` → `question_guidance` → `scoring_guidance`) and the
candidate-instructions screen text (group `delivery`). The drawer's
`aiInterviewGroups()` (`AssessmentConfigurationOverview.tsx`) looks fields up by
key and **skips the `delivery` group**, so "Additional instructions" always shows
the interviewer's text. Before this fix the delivery field, coming last,
replaced it: empty candidate text made the section vanish (seen on a PROD map);
set candidate text was shown as the interviewer's. The drawer is read-only for
this, and admin-node's write whitelist maps AI Interview `instructions` to
`interview_instructions`, so no backend change was needed. Coverage:
`tests/ai-interview-instructions.test.tsx`. DEV `390ef30`, UAT `17e87dd`
(2026-10-13); PROD pending.

### Editable delivery settings

**Per-candidate assessment validity** is editable for corporate Mix & Match
groups and is stored on `mix_match_groups.assessment_validity_days`. Manage
loads `GET /api/assessments/[id]` before opening and passes its `validityDays`
and proctoring flag into the drawer. A stored value
of 5 therefore appears as **5 days**; a legacy group without a stored value
stays unset. Saving updates validity through the existing PATCH route, and
the page retains the new value when the drawer reopens. DEV's newer screen
also retains the published configurations returned with these settings.
The former page mapping forwarded only proctoring, silently dropping the
validity returned by the API. Regression coverage:
`tests/manage-assessment-settings.test.cjs` in corporate-react-v2.
Deployed 2026-09-17: DEV `8486e63`, UAT `e402d7c`; PROD pending.

**Validity is optional since 2026-09-18 (DEV `3e834ea`, UAT `82fcc78`; PROD
pending).** The Manage field reads "Per-Candidate Assessment Validity
(optional)"; clearing it sends `validityDays: null` through `PATCH
/api/assessments/[id]` → admin-node `updateAssessmentDetails`
(`assessmentValidityDays: { type: ["integer", "null"] }`), which writes NULL to
`mix_match_groups.assessment_validity_days` and re-materialises every issued
invite short-link's `expires_at` from the stored group value (`LEAST(end_time,
… + grp.assessment_validity_days * '1 day')` — NULL collapses to the end
time). The detail view keeps `null` (not the previous value) on reopen.
Creation does the same: the wizard (corp `0.1.2-bugfix.2`, admin `0.1.12`) no
longer seeds 7 days or blocks the Send step on a blank value, the review step
reads "Until assessment end date", and both BFFs forward a blank as `null`
(`corporate-react-v2 /api/assessments/mix-match`) or omit the key
(`admin-react-v2 lib/assessments/candidateValidity.ts`, which used to
substitute 3 days). `POST /assessment/assignMixMatchAssessment` accepts null
for corporates. Entered values must still be positive whole days — `0`, `-1`,
`1.5`, `abc` are 400s at the BFF. Coverage: corporate-react-v2
`tests/shared-assessment.test.ts` + `tests/manage-assessment-settings.test.cjs`,
admin-node `test/editAssessmentDetails.spec.js` ("clears group validity…") and
`test/mixMatchVerification.test.js`.

**A blank validity no longer blocks Manage on non-Mix & Match assessments
(DEV `f192ea7`, UAT `98eac6c`, 2026-10-01; PROD pending).** The Manage drawer
shows the optional validity field and sends `assessmentValidityDays` for
**every** assessment type — `null` when it is left blank. The guard in admin-node
`updateEditableAssessmentDetails` (`app/models/Assessment.js`) checked
`assessmentValidityDays !== undefined`, so any save on a single-type assessment
(e.g. just renaming an AI Interview) was rejected with *"Candidate validity is
available only for corporate Mix & Match assessments"*. It now checks
`!= null`: a blank value is a no-op on single-type assessments, and only an
actual number is rejected there. Mix & Match behaviour (set or clear the group
value) is unchanged. Reported for Jershini's "Customer Support Level 4".

The editable-details backend resolves validity through the group for **both ID
forms** used by the assessment dashboard. Multi-type rows open with a Mix &
Match group ID, while a single-type micro-frontend float opens with its part's
`assessment_corporate_map_id`. The part row's `mix_match_group_id` is now
followed before reading or updating validity, so the value entered at creation
(for example 9 days) is not mistaken for an unset legacy value. The same
resolution scopes name/window updates, candidates, short-link expiry and every
part of the float consistently. Regression coverage lives in admin-node's
`test/editAssessmentDetails.spec.js`. Deployed 2026-09-17: DEV `c08eba9`, UAT
`38b4b37`; PROD pending.

Proctoring IS editable: `allow_proctoring`/`allow_verification` are plain columns
on the map row, so they ride the same `updateMany` as the end time and therefore
work for a mix-match float — unlike admin-node's `configuration` patch, which
only runs for a single-part assessment.

## Proctoring status contract (DEV + UAT, 2026-09-10)

The candidate roster and its Excel export use the finalized integrity band as
the single verdict: `clean` is **Good**; `review` and `high_concern` are **Bad**;
`no_data`, a missing report, and a report still being calculated have no verdict
and remain blank (`—` in the UI). When proctoring is off, both surfaces say
**Disabled**. Legacy snapshot flags are evidence already weighed by the report
and do not independently override a finalized `clean` band.

For Mix & Match assessments, both surfaces use the most recently generated
proctoring report across the candidate's parts. The Excel implementation lives
in `admin-node` `exportStudentData`; the roster implementation lives in
`corporate-node` `CorporateAssessmentDetailV2`.

## Public assessment link — Share (LIVE on DEV + UAT + PROD, 2026-09-09)

Share hands out a **candidate** link, not the recruiter's dashboard URL:

```
https://assessment.<env>.pluginlive.com/candidate-assessment-journey/v2?publicToken=<jwt>
```

The candidate opens it, types their own email, gets a one-time code and lands on
the assessment — no account. Everything after the email box is the existing
emailed-invite flow, untouched.

| Endpoint (admin-node) | Auth |
|---|---|
| `POST /assessment/public-link` | private — recruiter mints the link |
| `POST /assessment/public/resolve` | **public** — names the assessment |
| `POST /assessment/public/join` | **public** — email in, invite token out |

- The link is a **signed token naming the float**, not a raw id, so it cannot be
  forged from an assessment id, and it is minted with the time left on the
  assessment window so it can never outlive the door it opens. No schema change.
- **Join is find-or-create**: reopening the link or retyping the same address
  does not assign the same person twice, which keeps the roster honest and stops
  refreshes from burning quota. Joining also re-checks the window, so a
  cancelled or finished assessment refuses new joiners.
- Join happens on **submit, not on open** — a link that enrolled everyone who
  merely opened it would fill the roster with people who never took the test.

**Residual risk to accept:** anyone holding the link can enrol themselves and
consume assessment quota. There is no join cap or domain restriction yet.

**Fixed 2026-09-07 — 404'd for most single-part assessments.** All three
endpoints resolve the float by querying `assessment_corporate_map` on
`mix_match_group_id`. That column is only populated for a **multi-part float**;
a single-part corporate assessment is identified by its bare
`assessment_corporate_map_id` instead (`corporate-node`'s
`corporateAssessmentSql.js` picks between the two on purpose — its own `:id`
resolver already accepts either). Matching the group id alone made the window
query return an all-NULL row for every single-part assessment, which the
handler read as "not found" — **635 of 895 corporate assessments on UAT**, i.e.
Share worked only for the multi-part floats it happened to be built and tested
against. All three lookups (`publicLinkWindow`'s mint/resolve path and
`joinPublicAssessment`'s `findAssigned`) now match on EITHER id. DEV + UAT.

### Config + deploy traps

- **`ADMIN_API_URL` is gitignored** and does NOT ride a branch merge. It is
  needed by BOTH `corporate-react-v2` (`.env.local`) and `assessment-react-v2`
  (runtime environment) and must be set explicitly in every environment.
  Without it the wizard routes 502 with `ADMIN_API_URL is not configured`.
- **Fixed in PROD, 2026-09-09 — public Share links returned 502.** The short
  link `GAS817A5SCuBp-lcVLjxgw.j8NFSULgTg` redirected to a valid signed public
  token and `POST https://api-admin.pluginlive.com/assessment/public/resolve`
  resolved that token with HTTP 200; the identical request through
  `assessment.pluginlive.com/candidate-assessment-journey/v2/api/invite/public-resolve`
  returned HTTP 502. The PROD Kubernetes Deployment
  `frontend/assessment-react-v2` had `STD_API_URL`, `AUTH_API_URL`, and
  `FASTAPI_URL`, but no `ADMIN_API_URL`. Added
  `ADMIN_API_URL=https://api-admin.pluginlive.com/` to the Deployment and let
  its RollingUpdate recreate both replicas. Verified 2/2 ready, the supplied
  candidate page HTTP 200, and five consecutive `public-resolve` HTTP 200
  responses with the assessment payload. Do not treat an invalid/expired
  token's 401 as an outage: it is the expected application-level response from
  `admin-node`.
- **Ports differ per env:** `corporate-react-v2` is **:3012 on DEV** but
  **:3014 on UAT** (where :3012 is institute-react-v2). Check the unit's
  `Environment=PORT` before curling a box.
- `assessment-react-v2` on both boxes is a **docker container**
  (`candidate-assessment-journey-v2`, :3015), not systemd.
- A Fastify request's `headers` is a prototype getter, so `{...req}` silently
  drops it. Build synthetic requests field by field — this broke public join's
  student provisioning with `headers.authorization` undefined.


## Candidate drawer — what is real and what is not

Only the **email** and the score KPIs (overall performance, level, time taken)
come from real data. Everything else in that drawer is synthesized:

- The whole **Proctoring** tab (`dummyProctoring`) — the tick, "No concerns" and
  every count is derived from a hash of the candidate id. Real proctoring signals
  exist (`assessment.proctoring_events`, `proctoring_reports`) but this tab does
  not read them. A recruiter is currently told an attempt was clean when nothing
  checked it.
- General Details' location, qualification and graduation year. Agreed sources
  when it is wired: `student_personal_profile.corr_city`, and
  **`student.current_course`** (`degree`/`department`, `ended_on` for the year).

**Notice period and current/expected CTC were removed outright** — neither has any
source for an assessment candidate. Notice period exists only on
`drive_role_candidate_map` (an ATS drive context) and CTC has no column anywhere
in the `student` schema, so the drawer was showing invented numbers.

### UAT reverted this drawer — mind the merge

UAT carries a deliberate revert of the candidate report drawer
(`43cd239 Revert "feat(candidate report drawer): … Performance/Proctoring tabs,
report-v2"`), and `src/app/reports/**` does not exist there. A Development→UAT
merge that resolves `CandidateReportDrawer.tsx` to the branch puts the tabs back
over that revert — and if `assessment-detail.css` or `src/lib/assessments/report.ts`
resolve to the reverted side, the markup ships with no rules or missing helpers.
That is exactly how the Proctoring tab shipped with an unconstrained tick filling
the card.

**A clean `tsc` does not catch this — CSS has no type checking.** When resolving a
component to one side of a merge, take its stylesheet and its helpers from the
same side, and check whether the target branch reverted the feature first.

### Deploy trap: a locked `.next` fails the build silently

`next build` on the UAT box compiled and typechecked, then died with
`ENOENT … .next/required-server-files.json`, leaving `.next` without a `BUILD_ID`.
`auto_deploy.sh` restarted the service onto that partial output and reported
success, so every BFF route answered **500** while the unit read `active`.
Fix: `systemctl stop corporate-react-v2 && rm -rf .next && npm run build && systemctl start`.
Always check `.next/BUILD_ID` exists after deploying this app.


## Schedule page — window and Mix & Match (DEV + UAT, 2026-09-07)

`/v2/schedule` reads `dashboard/v2/schedule?from=&to=`.

**Rows show the open date only (2026-09-08).** Briefly showed both ends
(`<starts> → closes <ends>`, 2026-09-07) so the open date wasn't only inferable
from the day-group a row sat under — but the close date is already carried
twice over, by the row's own status chip (Live/Completed/Expired) and by the
day groups the float spans, so spelling out both ends made the one date a
recruiter scans for compete with one they can already infer. Rows now read
`Starts <date>` — labelled, not bare, because a multi-day float repeats under
every day heading it covers (`coversDay`, `lib/schedule/dates.ts`), so an
unlabelled date next to a day heading it doesn't start on would be ambiguous
about which end of the window it is.

**A multi-part float is named Mix & Match.** It previously borrowed its first
type's name and hid the rest behind `+N more`, so a Mix & Match read as an
Aptitude test that happened to have extras, and the legend — built from
`items.flatMap(i => i.types)` — had no way to surface one at all. A float of
several assessments is ONE sitting for the candidate, so it is now labelled as
one, carries a neutral dot (picking one constituent type's colour is what caused
the confusion) and has its own legend entry and filter.

`MIX_TYPE` (`schedule/_constants.tsx`) is a **shape, not a type name** — there is
no "Mix & Match" row in `assessment_type`, so it cannot collide with a real one;
its filter selects `types.length > 1`.

Deliberate: the per-type legend rows still count a mix float under EACH
assessment it contains, so "how many floats include Aptitude" stays true. Mix &
Match adds a way to find them rather than moving them — no existing count shifts.

## Shared creation package

The creation wizard now comes from `design-system` as `@pluginlive-technologies/assessment-creation` 0.1.1, shared by Admin and Corporate v2. See [shared assessment architecture and release](../../Assessment/shared-assessment-creation.md). Institute is excluded.


## Dashboard Communication distribution uses achieved CEFR (DEV + UAT, 2026-09-11)

`CorporateDashboardV2.getAssessmentBlocks` previously banded each candidate's average Communication percentage against fixed cutoffs (0/30/45/58/72/86). This could label 72% as C1 even when the candidate's assessment did not establish C1 proficiency. The assessment-detail/report CEFR calculation already used the paper's CEFR level.

The dashboard now counts each candidate once using their latest scored Communication attempt within the selected financial year (or all years). It prefers the stored `progression_history.assessment_cefr`; otherwise `cefrForScore` maps the score against the question set's CEFR level and applies the report's cap. Missing CEFR metadata is not replaced with a percentage-derived guess. Other assessment-type distributions and stored candidate scores are unchanged.

The part/candidate query carries the latest scored attempt's timestamp, assignment ID, score, set CEFR and stored CEFR. A lateral progression-history aggregate preserves the existing row grain; timestamp ties are broken deterministically by assignment ID. `communicationLevelCounts` deduplicates candidates across assessments.

Validation: `node scripts/check-dashboard-communication-levels.js` covers false C1 classifications, the paper-level cap, stored CEFR, latest attempts, duplicate candidates, missing metadata and dashboard headcounts. The running DEV and UAT containers pass this check and their health endpoints return success. UAT's `demo replica knack rcm` returns A1=57, A2=38, B1=5, C1=0 (100 assessed). DEV has no Knack-named corporate.

Release: corporate-node Development `3cf77140`, UAT `b5534e75`, deployed using auto_deploy.sh. **PROD remains pending by user instruction.** A prior read-only check against PROD reproduced Knack RCM's old counts exactly (117 assessed, including C1=17); the corrected query produced A1=59, A2=52, B1=6, C1=0 without modifying any production data.

## Legacy Hinglish is reported as Communication (DEV + UAT, 2026-09-17)

`Hinglish` is a legacy database assessment type, but it represents the response
language of a Communication assessment. Corporate v2 therefore normalizes
`assessment_type.type_name = 'Hinglish'` to `Communication` before aggregating
dashboard, assessment-list, candidate, score, CEFR and filter data. The UI does
not expose Hinglish as a separate assessment category.

The usage widget applies the same normalization and combines legacy Hinglish and
Communication subscription rows. Used tokens and finite limits are added; if
either underlying row is unlimited, the combined Communication pack is
unlimited. Existing map rows, assignments and scores remain unchanged.

For Meesho, this makes the four legacy Hinglish assignments appear under
Communication (one completed). The separate `Communication Test` map still has
zero assignments and correctly remains empty on its detail page.

Validation: `scripts/check-corporate-hinglish-reporting.js` covers labels,
combined counts, candidate filters, CEFR input and usage grouping. The deployed
DEV and UAT containers pass it and the existing dashboard CEFR check; both
health endpoints return success. Release: corporate-node Development
`a798a34b`, UAT `9b68bb2f`. **PROD remains pending.**

## Detail page refetches after every action (LIVE UAT 2026-10-01 — corp-v2 49f21de; DEV branch ed309cd not deployed; PROD pending)

Resend and Send Reminder now call `onRosterChanged` (→ `useAssessmentDetail`
`retry`) on success, like Remove already did, so reset/delivery statuses show
without a reload. Header actions (Reopen, Cancel, Manage, Add, Extend end date)
already refetched. Manage's applied draft is now pinned to the overview it was
saved over (`draft.on === overview`), so it stops overriding the record as soon
as the refetch lands — previously a stale draft (old end date) kept masking
every later refetch, e.g. a Reopen.

## Design refresh items 14–26 + backend wiring (DEV + UAT, 2026-10-09; PROD pending)

Abimanyu's design refresh (corporate-react-v2 `cab5ef1` + follow-ups `ffba377`
list scoped search/status tabs, `7d12074`, `b3c2ef5` delivery-status filter and
Sent/Taken columns, `a4ea0b4` taken time and Sent/Taken date filters) was on DEV
since 2026-10-08 and was cherry-picked to UAT (UAT `7dd9fdb..8faf182`).
**Item 20 was subsequently reverted on UAT; see the current list behavior below.**
The AI Interview wizard bump `7a18c94` (wizard 0.1.2-bugfix.12) was **not**
part of this UAT push.

**Current UAT assessments list (2026-10-09):** corporate-react-v2 `585ebc2`
reverts `531ab49`, the UAT cherry-pick of DEV `ffba377`. The list restores:

- An **Assessment-wise** view band with the subscribed assessment-type legend
  and counts. **Candidate-wise** is again an inactive **Coming soon** control.
- Plain **Search assessments** input, status tabs and Filters inside the table
  card. The Assessment / Candidate search-scope picker is removed.
- Assessment-type colour dots beside assessment names, with type text below
  and additional types in the **+N More** popover, replacing the inline type tags.

This is a UAT-only revert of those eight list files. DEV retains item 20. The
assessment-detail/report refresh, delivery filters and Sent/Taken columns remain
in UAT. The candidate API and filtering hooks remain available; this revert
restores the previous list UI and does not change backend endpoints or data.

**Filter alignment follow-up (UAT, 2026-10-09, `cf05ad7`):** the revert also
restored an obsolete copy of the shared filter styles in `assessments.css`.
Its `.fp-values-body { display: flex }` overrode the `.fp-panes` grid in
`styles/ds/app.css`. Hidden category panes then took up vertical space, pushing
the active field (notably Minimum score) down and stretching the panel. The
duplicate filter-style block is removed; both list and candidate filters use
the shared styles. Category panes overlap in one grid cell, so their headings
stay aligned at the top and the panel keeps a stable height when switching
between status, delivery, score and date filters. The restored list layout is
unchanged.

Backend wiring that came out of reviewing the items:

- **Item 14 — fitness-first view:** the four-band verdict now comes from
  corporate-node, stored verdict first. See
  [Assessment/ai-interview.md](../../Assessment/ai-interview.md#corporate-v2-roster-four-fitness-bands-dev--uat-2026-10-09-prod-pending).
- **Item 17 — configuration overview in Manage:** `GET /api/assessments/[id]`
  already returned `configurations` (admin-node `/assessment/details` →
  `AssessmentConfigService`). admin-node now also returns for AI Interview:
  `secondaryLanguage` (from `stage_config`), `interviewerVoice` (select field:
  value = ElevenLabs voice id, options Payal/Anika — v2 shows the name, admin-react
  v1 shows the raw id like it does for resume policy), and evaluation parameters
  labelled with weight (`"Communication · 20%"`; 0-weight = not scored, omitted;
  kept as strings because admin-react renders list items as text). admin-node
  DEV `0ced9f4` / UAT `61c58d7`.
- **Still empty:** "Question types" (Interview Flow) and "Key focus areas" —
  no AI Interview on DEV has `stage_config.flow` / `focusAreas` stored, so the
  overview falls back to Skills.
- **Items 19/21 — per-type transcript (choice / subjective / coding / reading /
  listening):** UI only. The AI Interview runtime asks voice questions only; no
  service runs or stores other question types, so real transcripts render as
  voice turns. Needs the Interview Flow feature end to end (wizard → storage →
  interviewer → report) before it carries data.
- **Item 10 — candidate reports:** not sample data for real candidates. The
  drawer reads student-node `/reportV2` via corporate-node `/report/full`; the
  `_data/mockReport.ts` files only render when a `/reports/*` page is opened
  without `assessmentId`/`email` (design review). Real fields used by the
  refresh: transcript turns (voice only), `parameters[].metrics` (`"96/100"` →
  stars), `overall.recommendation` / `feedback.overall` (Hiring Recommendation).
  A metric student-node cannot measure arrives as `"Not available"` — it now
  shows "Not available" instead of 0 stars (corporate-react-v2 DEV `be8d9a6`,
  UAT `75faf8e`).
- Known: admin-node `assessmentConfigService.spec.js` "AI_Interview: the brief
  and format are editable" fails on Development and UAT independently of this
  change (stale editable-keys expectation).

## Financial year picker (2026-11-11)

`GET /corporates/:id/dashboard/v2/filters` lists every financial year with standalone assessments (role-stage assessments excluded) or with roles floated (`COALESCE(posted_date, created_at)`, `RolesDashboardV2.roleYears`), newest first, each with `assessments` and `roles` counts (`mergeFinancialYears`). The count beside a year follows the view: assessments, roles, or both on All. A Roles-only company used to see "No options". Only the first picked year is applied.
