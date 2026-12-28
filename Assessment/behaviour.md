# Behaviour Assessment

Behaviour measures a candidate against a set of **competencies** and reports a
**proficiency level** per competency, plus a list of **suitable job roles** the
candidate is capable of.

Backend lives entirely in `student-node`:

| Concern | Location |
|---|---|
| Scoring / proficiency storage | `app/models/BehaviorCalculations.js` -> `storeBehaviorScores` |
| Suitable job role matching | `app/models/BehaviorCalculations.js` -> `getSuitableJobRoles` |
| JSON report | `app/models/Assessment.js` -> `getAssessmentReport`, `type === "behavior"` branch |
| PDF report | `app/models/Assessment.js` -> `generateBehaviorReport` + `public/behaviorReport.html` |

## Data model

| Table | Holds |
|---|---|
| `assessment.behavior_competencies` | competency per **assessment domain** (`competency_name`, `assessment_domain_id`) |
| `assessment.behavior_proficiency_scores` | the candidate's level per competency for one attempt |
| `assessment.job_roles` | role catalogue: `role_name`, `role_description`, `skills`, `assessment_domain_id`, `degree` (varchar) |
| `assessment.job_role_requirements` | role -> competency -> required `proficiency_level` |

Proficiency ladder (rank 1..5):
`Beginner, Apprentice, Practitioner, Master, Expert`.
The matcher, report chart and v2 report use this order; Expert meets a Master
minimum, while Master does not meet an Expert minimum.

**Catalogue shape (DEV, 2026-09-01).** 123 `job_roles` rows but only **70 distinct
role names** -- the same role is catalogued once per degree, so any consumer must
dedupe by name. 8 assessment domains exist, but only **two are populated**:
Engineering (6 competencies, 40 role rows) and Management (9 competencies, 83 role
rows). `job_roles.degree` is a display string combining degree and specialisation,
e.g. `B.E. - Computer Science and Engineering`, `MBA - Finance`.

**Historical requirement snapshot (DEV, 2026-09-01):** of 251 requirement rows,
136 were Expert, 112 Master and 3 Practitioner. Proportional attainment remains
available for partial matches in the JSON response.

## Score -> proficiency level (band matching)

`calculateProficiancyScores` turns each competency score into a level using
`assessment.behavior_competency_levels`. Bands are stored to 2 decimals (e.g.
Beginner 0-41.00, Apprentice 41.01-47.00; edges differ per competency) while scores
carry 4. **The score is rounded to 2 decimals before matching** (DEV + UAT
2026-12-28, student-node `e91ad493` / `3b93c2e1`; PROD pending). Before that, a score
between two bands, such as 41.0072, matched none, was saved as `Unknown` and was drawn
as a 0 bar; it is now Apprentice. Test: `test/behaviorProficiencyBands.spec.js`.

- Critical Approach and Sales Acumen (Management) have overlapping bands
  (Apprentice to 46.50, Practitioner from 46.01). The lower band wins.
- Levels are saved at scoring time, so rows saved as `Unknown` before the fix stay so
  until they are corrected in the data.
- **Known open issue:** a partly answered attempt is normed against full-paper means,
  so its score can be negative and is still `Unknown`. Some dropouts are scored too.

## Suitable job role matching (current behaviour)

`getSuitableJobRoles(assessment_assigned_id)` -- one argument.

1. Load the candidate's proficiency scores and index their level by competency
   name. Each score's competency carries its `assessment_domain_id`.
2. Load only the roles whose `job_roles.assessment_domain_id` is one of the
   domains the candidate was scored in (Engineering report -> Engineering roles,
   Management report -> Management roles). Degree/stream are still not filtered.
3. For each role, require that the candidate was measured on **every** competency
   the role requires and that all candidate/requirement levels are known.
   Missing competencies and invalid levels cause the role to be omitted.
4. Score **attainment proportionally**: `min(studentLevel / requiredLevel, 1)`
   averaged across the role's requirements, as a percentage.
5. Dedupe by role name, keeping the candidate's best score.
6. Emit `match_type: 'full'` only when **every** candidate level meets its
   required minimum, sorted by name. Other evidenced roles are `partial`, sorted
   by attainment descending and capped at 99%. A rounded percentage cannot
   promote a partial role to a full match.

The PDF's potential-role table renders only full matches. The JSON response
retains both full and partial matches with their `match_type`.

### Minimum levels and Advertising Coordinator (2026-10-09)

The old matcher used eight levels and ranked Master above Expert, unlike the
five-level report. It also treated unknown requirement levels as satisfied.
The matcher now uses the report's five levels, validates levels, and determines
full eligibility through explicit minimum comparisons.

DEV and UAT had two Advertising Coordinator catalogue entries, MBA - Marketing
and PGDM - Marketing. Each contained Creative Approach twice (Master and
Expert), with four required competencies missing. Both entries now contain:

| Competency | Minimum level |
|---|---|
| Creative Approach | Master (4) |
| Project Management | Master (4) |
| Customer Orientation | Practitioner (3) |
| Financial / Business Acumen | Apprentice (2) |
| Crisis Management | Apprentice (2) |

Both degree entries need the correction because the matcher deduplicates by role
name and keeps the best matching entry. The correction is
`student-node/script/20261009T104113Z__correct_advertising_coordinator_requirements.sql`;
it is transactional, accepts the observed broken mapping or the already-correct
mapping, and aborts on unexpected catalogue changes. No schema migration or
candidate score recalculation is required.

Regression profile: Creative Approach Master, Project Management Practitioner,
Customer Orientation Expert, Financial / Business Acumen Expert and Crisis
Management Apprentice. Advertising Coordinator is partial at 95% and absent from
the PDF potential-role table. Changing Project Management to Master makes it a
full 100% match. Six regression tests cover these cases, the level order,
rounding, invalid levels, domain filtering, deduplication and PDF rendering.

Live on DEV and UAT as of 2026-10-09: student-node Development `a0dc5a74`, UAT
`25a2fcf7`. Both deployed containers pass all six regression tests and serve the
API successfully. Read-only database verification confirms five correct
requirements for each degree entry in both environments. PROD pending.

### Role requirements come from the mapping sheets (rebuilt 2026-10-12)

**Source of truth:** the Google Sheets "Job Role Mappings - Mgmt" (35 MBA roles) and
"Job Role Mappings - Engg" (40 roles across CSE, ECE and AI&DS). Each role lists 4-5
behavioural competencies. **The minimum level is the cell's fill colour, not its
column:** pink `EA9999` = Apprentice, yellow `FFD966` = Practitioner, green `B6D7A8` =
Master, teal `A2C4C9` = Expert. Read the sheet as `.xlsx` (CSV loses colours).

**What was wrong:** the original import stored, for almost every role, ONE competency
repeated 2-4 times at mixed levels (e.g. Accounting Analyst = Financial / Business
Acumen x4) instead of 4-5 distinct ones. The matcher therefore judged roles on a single
competency and over-reported full matches (a QA MBA profile got 19). Advertising
Coordinator (fixed 2026-10-09) was the first instance found.

**Fix:** data only, no code. student-node
`script/20261012T125045Z__rebuild_behavior_job_role_requirements_from_sheets.sql`
deletes and re-inserts the requirements of every role in a covered degree. Matching is
(domain, degree, role) with whitespace removed, case-folded and the role name cut at the
first `:`; `PGDM - <dept>` rows take the `MBA - <dept>` sheet rows. It aborts on any
unmatched role on either side, unknown competency or level; re-running is a no-op.
`CA - Finance` (13 Management roles) is in neither sheet, has no requirements and is
left untouched, so those rows never match. UAT also holds every CSE role twice; both
copies are rewritten (the matcher dedupes by name).

Verified: DEV 110 role rows / 480 requirements, UAT 126 / 548, both 0 differences from
the sheets; the 6 `test/behaviorJobRoles.spec.js` tests pass. QA profile (UAT attempt
`bba23d98`) now gets 13 full / 22 partial (Account Manager drops to partial: it needs
Crisis Management Practitioner). Roles are computed per request, so reports correct
themselves with no backfill. **PROD applied 2026-10-12**: 75 role rows / 323 requirements,
0 differences from the sheets (PROD has no PGDM rows and no duplicate CSE rows). The
matcher code was already on PROD (image `release-v1.41-hotfix-4`). This script supersedes
the 2026-10-09 Advertising Coordinator script, which was never run on PROD. Backup of the
previous rows: `~/backups/job_role_requirements_prod_before_20261012T125045Z.csv` on the
PROD box. PROD's DB is on a private address: run psql from the PROD box.

Note: the report's competency table/chart still lists every competency of the domain
(9 for Management) regardless of specialisation; the PG specialisation pick
(`selected_specialisation_id`, legacy app only) is not used by the report.

### Roles are scoped to the tested domain (since 2026-10-08)

From 2026-09-01 (`1aa7cf25`) to 2026-10-08 the function searched the **whole**
catalogue and bridged domains by competency name. Because `Customer Orientation`
and `Project Management` are spelled identically in Engineering and Management,
an Engineering candidate strong in Customer Orientation was shown MBA roles
(Account Manager, Financial Consultant/Advisor, HR/Budget roles) and Management
candidates were shown DBA/Network/Field Application Engineer roles. Reported on
PROD by QA (jershini.y+behprod1, Engineering Behavioral, 2026-10-08).

Fix `6ab77a9e` (student-node) adds `where: { assessmentDomainId: { in: domainIds } }`
to the role query. Within one domain, name and id matching are equivalent, so the
proportional scoring and dedupe are unchanged. Verified on UAT: 29/29 attempts lost
only cross-domain roles (Engineering 42->35, Management 44->35), none added.

Roles are computed on every report/PDF request (`Assessment.js` report + PDF
paths), not stored, so existing reports correct themselves once deployed -- no
backfill. Status: DEV live 2026-10-09 (`a0dc5a74`, including the minimum-level
fix); UAT originally live 2026-10-08 (`85d4dd35`) and updated 2026-10-09
(`25a2fcf7`). PROD pending.

**Open product question:** some roles require a single competency, so Master in
that one competency is a 100% "full potential" match.

## What was removed (2026-09-01)

- The `assessmentDomainId` restriction on the role query.
- The `studentDegreeId` / `studentStreamId` parameters, unused since commit
  `a0f2a7e3` (2026-05-14) but still threaded through both callers.
- The dead specialisation-to-stream narrowing block in `generateBehaviorReport`
  (~90 lines, including a per-report raw SQL join against
  `institute.specialisation_master_stream_map`) whose computed degree/stream were
  already ignored by the matcher.
- The no-match fallback that returned 5 arbitrary roles from the candidate's
  domain via `take: 5`. This fallback was what most candidates actually saw, and
  it is why the report looked like a short degree-scoped list.

### Bug fixed at the same time

The old query selected `job_roles.degree_id` and `job_roles.stream_id`. Those
columns are declared in `prisma/schema-assessment.prisma` but **do not exist in the
DEV database**, so the query threw Prisma `P2022`; the caller caught it and the
behaviour report silently rendered **zero** suitable roles on DEV. The current
code does not reference either column.

## Historical verification (2026-09-01, before domain restriction)

| Env | Attempt | Result |
|---|---|---|
| DEV | Management, 9 competencies | 44 roles (0 full, 44 partial), incl. 9 Engineering roles cross-domain |
| UAT | Management, 9 competencies | 44 roles, 21 full / 23 partial |
| UAT | Management, 9 competencies | 20 roles, 0 full / 20 partial |

Strong candidates do populate the full-potential section; weaker ones fall
entirely into partial, ranked.

## Candidate paper (assessment-react-v2)

The API (`getBehaviorAssessmentQuestions`) returns questions **grouped by the
behaviour they probe** (`behaviors[].behavior_name`). v2 must not render that
grouping: it told the candidate what each question measured via the
breadcrumb, the left rail and the mobile track.

- `src/lib/examShapes.ts` `behaviourPaper()` flattens every group into one
  anonymous "Behaviour" section and shuffles it with a **seeded** PRNG
  (mulberry32) keyed on the attempt id, so a reload does not re-deal the
  paper and questions from one behaviour do not sit together.
  `liveExam.ts` applies it only for `type === "Behaviour"`.
- **Every question is mandatory.** `requiresEveryAnswer(type)` in
  `_mock/exam.ts` (Communication + Behaviour) drives the reducer `NEXT` guard
  and the disabled Next in `QuestionPanel`. Behaviour has free navigation, so
  the rail can step past that gate; `finishCurrentModule` in `take/page.tsx`
  therefore refuses to close the module while `firstUnanswered()` finds a
  gap, jumps to it and toasts.
- **Deliberately client-side only.** The submit endpoint also carries the
  clock's and the violation cap's forced submissions, which must land
  incomplete, and it has no field to tell those from a voluntary finish.
  Scoring already excludes a missing answer rather than corrupting the
  attempt. Timer expiry and `expireCurrentAssessment` bypass the gate.
- Legacy `Assessment-React` already shuffled, hid names and gated answers.

## Duration: 45 minutes (DEV + UAT 2026-11-09)

No Behavior set stores a duration (`assessment_config` has no Behavior rows), so
the length is a code constant that lives in **four places that must agree**:

| Where | What it drives |
|---|---|
| student-node `app/helpers/attemptDuration.js` `estimatedDuration('Behavior')` | v2 candidate clock + dropout deadline (`expiresAt`) |
| corporate-node `app/helpers/assessmentDuration.js` | corporate v2 list / detail / dashboard "Duration" |
| Assessment-React `Behaviourassmt/assessment.js` (`useState(45 * 60)`) + `instruction.js` ("Duration - 45 mins") | v1 candidate timer and instructions |
| shared wizard `assessment-creation` `src/lib/typeSummary.ts` (`minutes: 45`) | creation wizard summary/review only; a Behaviour float sends no duration |

History: 20 (v2) / 30 (v1) → 30 everywhere on 2026-11-02 → **45 on 2026-11-09**.
Only sittings started after a deploy get the new length; an already-stamped
`expiresAt` keeps its value.

2026-11-09 revisions: student-node DEV `5696f5c2` / UAT `26b019e2`; corporate-node
DEV `32c84bb9` / UAT `ab681619`; Assessment-React DEV `6df5f42` / UAT `f93740a`.
Wizard: admin-react-v2 + institute-react-v2 DEV **0.1.16-custom.17** (admin `f9f0922`,
institute `2691a07`), UAT **0.1.12-custom.14** (admin `37f0e36`, institute `587abf6`);
corporate-react-v2 **0.1.2-bugfix.30** on both (DEV `acbdf74`, UAT `af75c6d`).
**PROD runs 45 since 2026-11-12** (Hotfix 42.5), except the corporate-react-v2 wizard label (still 30 on PROD).

## Admin wizard question count

The shared `@pluginlive-technologies/assessment-creation` package (design-system
repo, vendored into admin-react-v2 as a tarball) used to say **15 questions**
for Behaviour -- a hardcoded guess. The real bank is one active set per
domain: **Engineering 115, Management 129** (DEV and UAT, 2026-09-15).

- admin-node `GET /assessment/getBehaviorQuestionCounts` -> per domain
  `{ min, max }` across active Behavior sets. A range, because the set is
  drawn `ORDER BY RANDOM()` at create time; today `min === max`.
- admin-react-v2 BFF `/api/entities/assessment-types` rides the call the
  wizard already makes on mount and adds `behaviourQuestionCounts`
  (best-effort, like the quota lookup).
- Package **0.1.6**: `useEntityAssessmentTypes` exposes the counts;
  `assessmentMetrics("behaviour", cfg, counts)` reads `cfg.stream`. Shows 0
  until loaded rather than an invented number. Threaded to the card digest,
  the totals header and the review row.
- To change the package: edit design-system, bump the version, `npm pack`,
  copy the tarball into `admin-react-v2/vendor/`, update `vendor/manifest.json`
  sha and `package.json`, `npm install`. Never edit a tarball.

## Sample report

`samples/behaviour-report-all-roles-John-S-2026-09-15.pdf` in the
`pl-uat-public-docs` bucket: UAT attempt `3726bdad`, 21 full-match roles
including 3 Engineering roles reached cross-domain.

## Corporate v2 candidate drawer report (UAT 2026-10-01)

corporate-react-v2 `9cb7451` (Development) / `957f12c` (UAT): the drawer's
Behaviour report shows each competency's level **by name** (Beginner, Apprentice,
Practitioner, Master, Expert; 0 = "Unknown") instead of an average or /5, plus
strengths and areas of improvement on Overview. Detailed Analysis follows the PDF
report: proficiency column chart, competency table with each behaviour's
Low/Medium/High range, behaviour chart and insights. Recommendations are hidden
for Behavior. Data source unchanged: student-node `/reportV2` `mapBehaviour`
(`app/helpers/reportV2Mapper.js`), which sends `level`, `level_label`,
`behaviors[].range/report`, `strengths`, `weaknesses`. Then corporate-node
`…/candidates/report/full`, then the BFF. No backend change was needed.

**Drawer said "not attempted" for completed Behavior candidates (fixed DEV + UAT
2026-10-01; PROD pending).** corporate-node's roster (`CorporateAssessmentDetailV2`)
builds `byType` only from rows with a numeric score (`if (b.score === null) continue`).
Behavior has levels, never a score, so a completed Behavior candidate always gets
`byType: []`, and the drawer gated the report on `byType.length > 0`.
corporate-react-v2 `18d5680` (Development) / `2921963` (UAT): `attempted` is now
`byType.length > 0 || attemptStatus === "completed"`, and the download menu falls back
to `assessment.types` when `byType` is empty. corporate-node is deliberately unchanged,
because screens sum `byType[].score`. On a Behavior-only float the detail page also
drops the Average Score KPI and lays the row out in 3 columns (`.kpis--no-score`).
Before this it read "No attempts yet" after every candidate had completed. That change is
corporate-react-v2 `9a71155` (Development) / `62c6fdd` (UAT), 2026-10-01. Mixed floats keep the
card, averaged over their scored types. Behavior also hides the levels donut. The roster then
takes the full width with no left divider or padding (`.aa-split.no-dist .aa-floated`):
`01ce8f2` (Development) / `eae4cde` (UAT), 2026-10-01.

Corporate Excel export of Behavior: see `ATS/Corporate/assessment-dashboard.md`
→ Export Sheet (fixed 2026-10-01).

## Roster level, KPI cards and proctoring (DEV + UAT 2026-10-12)

**A Behavior attempt still has no score.** Where a dashboard needs ONE value per
candidate or per cohort, it now shows a **level** on the report's own ladder
(Beginner -> Apprentice -> Practitioner -> Master -> Expert) instead of a dash.

- **Rule:** the candidate's level is the **median** of the latest submitted
  attempt's competency levels, read from `assessment.behavior_proficiency_scores`
  (the value the PDF prints). Even count -> the lower middle level. `Unknown`
  rows are ignored. T-scores (`behavior_competency_scores.score`) are never used.
  A cohort level is the median of the candidates' levels.
- **Code:** corporate-node `app/helpers/behaviorLevel.js`; institute-node
  `app/helpers/behaviorProficiency.js` (`medianBehaviorLevel`,
  `loadBehaviorMedianLevels`). Keep the two ladders in step.
- **Corporate v2 (assessment detail):** corporate-node `getCandidates` now returns
  `byType: [{ type: "Behavior", score: null, level }]` for a completed Behavior
  part (it used to drop it, so Behavior read as "not attempted").
  - Mix & Match **Average** column averages only the *scored* parts and leaves
    Behavior out (`src/lib/assessments/mixAverage.ts`); it used to be blank for
    every candidate of any mix containing Behavior.
  - The **Behavior** column shows the candidate's level.
  - **Distribution by levels** plots Behavior on the 5-level ladder (`LADDERS.Behavior`
    in `src/lib/dashboard/competency.ts`). It used to be hidden for a
    Behavior-only float and empty ("No Behavior attempts yet") on a mix.
- **TPO v2 (institute):** the student-wise **Performance** cell shows the level
  badge; the **Average score** card becomes **"Median level"** (overview + student
  tabs) with the caption "Reported as levels, not a score", instead of "No attempts
  yet" / "No scored attempts yet". API: per-student `level` / `levelIndex`,
  `kpis.medianLevel`, `meta.levelCount = 5`.
- **Proctoring:** admin-node `assignBehaviorAssessment` (sync and async-queue paths)
  ignored the wizard's proctoring switch, so every Behavior map row was saved with
  `allow_proctoring = false` and candidates sat it unproctored ("Proctoring was
  disabled for this assessment" in the report). It now writes `allow_proctoring`
  and `allow_verification` like every other type. **Existing rows were not
  backfilled** -- turn proctoring on again via edit details if needed.

## TPO v2 (institute) Behavioural report = corporate drawer parity (DEV + UAT 2026-11-12)

institute-react-v2 now renders the Behavioural student report exactly like the
corporate v2 candidate drawer (components ported 1:1 from corporate-react-v2).
Frontend only -- same data (student-node `/reportV2` `mapBehaviour` via
institute-node); no API, DB or env change.

- **Report drawer / standalone `/v2/reports/behavioural-report`:** two tabs,
  **Overview** (dark "Behavioural profile" spotlight with the domain, the six
  competencies named by level -- Beginner, Apprentice, Practitioner, Master,
  Expert or Unknown -- and the attempt date; strengths / areas-of-improvement
  chips; "About this report") and **Detailed analysis** (proficiency column
  chart, competencies table with sub-component behaviours, Low/Medium/High
  behaviour chart, behaviour insights, strengths and improvement tables), plus the
  shared proctoring view. No Recommendations tab (removed with the old ladder).
  Insights prefix the student's name only when the narrative doesn't already.
- **Assessment detail:** the drawer headline tile reads **Proficiency** (the
  median competency level, "Median across the competencies") instead of an empty
  score; the student-wise column is titled **Proficiency** for Behaviour and its
  dot uses the level colour ramp (`proficiencyColor()` in `_constants.ts`,
  Beginner amber -> Expert cobalt); the Overview **Competency** card is hidden for
  Behaviour, and Student Consistency Rate keeps its half-width column.
- Design-only Behavioural demo (`src/lib/designDemo/behaviouralDemo.ts`) runs only
  on `*.design.*` hosts; inert on DEV/UAT/PROD.

Revisions: DEV `75b0c99` `483ec05` `a9cbd56` (Development; served from the
isolated release `~/releases/institute-react-v2/DEV-a9cbd5609a3e-20261112T120818`).
UAT cherry-picks `799e89f` `84a137d` `e484133` (release
`UAT-e48413323309-20261112T121652`); no package change, wizard unchanged.
**PROD live 2026-11-12 13:16Z** on `release-v1.42-hotfix-4` (`9e43a92`, image
`pl-institute-react-v2:2026-11-12-13-16-03-…`), together with the report-drawer design
release it builds on (UAT `aedf986`) and the degree/department filter tree. PROD
carries one extra commit that drops the held attempt-integrity fields from the
design-only demos (otherwise the PROD type check fails). No backend change.

## Status

Role requirements rebuilt from the mapping sheets: **DEV + UAT + PROD 2026-10-12**.

Suitable-role matching originally shipped on **DEV + UAT** on 2026-09-01.
The minimum-level fix and Advertising Coordinator data correction are live and
verified on **DEV + UAT** as of 2026-10-09, as described above.
Candidate paper (hidden behaviours, shuffle, mandatory answers) and admin
question count: live on **DEV + UAT** as of 2026-09-15. **PROD pending** for
all of it.

Roster level / KPI median level / Mix & Match average / levels donut / proctoring
flag fix: live on **DEV + UAT** as of 2026-10-12 (admin-node, corporate-node,
institute-node, corporate-react-v2, institute-react-v2). **PROD pending.**

TPO v2 Behavioural report (corporate drawer parity, Proficiency tile/column):
live on **DEV + UAT + PROD** 2026-11-12.

Duration 45 min: **PROD live 2026-11-12** (Hotfix 42.5, `release-v1.42-hotfix-4`
/ assessment-react + admin-react-v2 `release-v1.42-hotfix-3`); corporate-react-v2
wizard label still says 30 on PROD (needs wizard bugfix.30).

## Related

- `admin.md`, `institute.md` -- where behaviour reports are surfaced
- `nps-scale-and-curve.md` -- NPS covers Communication + Aptitude only; behaviour
  has **no score**, only levels (dashboards summarise them as the median level)
