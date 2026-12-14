# Institute Assessment (TPO View)

> Documents the institute-side assessment management — how TPOs view assessments, student lists, and scores. Covers `institute-node/StudentListInfo.js` (assessment schedules) and `student-node/TpoDashBoard.js` (student list API).

---

## Architecture

Institute assessments use a **two-API architecture**:

| Assessment Types | Backend API | Frontend Action |
|-----------------|-------------|------------------|
| Communication, Aptitude | student-node `specific-assessment-student-list` | `fetchSpecificAssessmentStudentListAction` |
| Role_Based, Custom, Behavior, AI_Interview, etc. | admin-node `getAssessmentDetails` | `fetchAssessmentDetailsAction` |

This split exists because Communication and Aptitude are "standard" types with schedules, progression tracking, and CEFR/aptitude levels. Other types are standalone assignments without scheduling infrastructure.

## V2 student-wise score presentation (2026-09-15)

The institute v2 assessment screens (`institute-react-v2`, `/v2/assessments`) use
the following presentation rules for schedule and one-time student lists:

- The schedule student-wise table no longer exposes a Role-based score column,
  legend entry, or sort key.
- Communication and Aptitude score change is shown inline only for gains of at
  least `+10 pts`. Smaller gains, flat results, declines, and missing deltas do
  not render a delta marker; the underlying values remain available for data
  processing. Since 2026-09-17 (DEV + UAT) the Assessment Details → Student-wise
  performance → **Progress trend** `+N` chip and the report drawer's
  "+N best gain" line obey the same `>= 10` rule via the shared
  `shouldShowScoreDelta` helper (the sparkline line itself is still drawn for
  smaller gains; sort still uses the raw delta).
- Communication and Aptitude level changes appear below the score bar as
  `PreviousLevel » CurrentLevel`, colored by direction.
- The attempts doughnut exposes its sent-versus-taken counts on hover.
- **Proctoring status is one Good / Bad / Disabled verdict everywhere (2026-10-13, DEV `ac09fd9` + UAT `aab5ca6`; PROD pending).**
  `proctoringVerdict(band, proctored)` in `src/lib/assessments/nomenclature.ts` is the single
  mapping, used by the one-time performance table (`proctoringStatus` in
  `src/app/(app)/assessments/[id]/_constants.ts` delegates to it), the student report drawer, the
  occurrence drawer, the recurring student PDF and the report pages' Proctoring panel:
  `proctored: false` → **Disabled**; band `review` / `high_concern` (or any bad/high/severe/concern/flag)
  → **Bad**; `clean` / good / low → **Good**; `no_data`, no report, or an unrecognised band → a dash
  (`—`), never a state. **Pending** (2026-09-17 → 10-13), the occurrence drawer's **"No report" /
  "Not proctored"** and the report panel's **"No concerns"** are gone (the panel now says **Good**,
  keeps **Review needed**, and hides the chip when the attempt has no verdict). The recurring PDF prints
  `Proctoring: Good / Bad / Disabled` or `—` instead of the raw band. Frontend-only: institute-node
  already returns `proctoring.band` (from `proctoring_reports.integrity_band`) and `proctored`
  (from `allow_proctoring`) on `/students`; the same Good/Bad rule as the backend's
  `helpers/proctoringVerdict.js` export column.
- One-time assessments label their timestamp **Submitted on**. Their student
  report drawer omits the schedule-wise performance card because one-time
  assessments have no schedules.
- The schedule completion bar tooltip is bound to its real `data-tip` value.
- **One-time student report drawer (2026-09-29, UAT):** tabs are Overview /
  **Detailed analysis** / Proctoring. Both Overview and Detailed analysis render
  the type's own report-v2 panels (Aptitude, Communication, Role-based,
  Behaviour, AI Interview, Custom) — the same pattern as corporate-react-v2's
  candidate drawer; the old AI Interview parameter tiles are gone. The report
  document is fetched once per student and shared by both tabs
  (`_components/ReportPanels.tsx`, which replaced `DetailedAnalysis.tsx`);
  nested report-v2 cards/callouts are flattened inside the drawer. A student
  with nothing scored sees the API's reason. The schedule-wise detail dialog is
  a fixed 60vw × 60vh (irv2 `f6c8dc8`, UAT merge `1d61984`; PROD pending).
  The head's **download icon downloads the student-node PDF** (BFF
  `POST /api/assessments/report/download`, latest submitted attempt) for every
  type — it no longer opens `/reports/*` in a new tab. **Exception: Custom
  Assessment** still opens `/reports/custom-report` in a new tab, because
  student-node cannot render a Custom PDF; that page's Download PDF prints it.
  Recurring drawers are unchanged. irv2 commits `71938f7` + `26eaf9b`, UAT merge
  `3875c8c`; PROD pending.
- **Recurring vs one-time in the student drawer (2026-09-29, DEV + UAT):**
  institute-node `getStudentReport` marks the group recurring when ANY of its
  rows has a `schedule_id` **or is a diagnosis map**. A series whose own runs
  have not fired yet has only folded diagnosis maps (`schedule_id` NULL), which
  used to report `one_time` — the drawer then showed Detailed analysis instead
  of Schedule-wise performance and listed the two diagnosis papers as runs
  #1/#2. Now: Overview / Schedule-wise performance (one Diagnosis row) /
  Proctoring, and the head download is the series PDF. institute-node `7c1bfe8`
  (UAT `515b406`); PROD pending.
- **Sidebar college name (2026-09-29, DEV + UAT):** the account card shows the
  college under the user's role (as corporate-react-v2 shows the company).
  BFF `/api/me` returns `instituteName`, resolved from the token's
  `institute_id` via institute-node `GET /institutes/:id` (`data.name`), in
  parallel with the profile fetch; null → line hidden. For an admin check-in it
  is the college being viewed. irv2 `b8edb9a` (UAT `59ad53e`); PROD pending.

UAT frontend commits: `8666336` (student-wise score presentation) and
`39d0fb3` (`+10 pts` delta visibility threshold).

**Top-level Student-wise NPS sorting (2026-09-18, DEV + UAT):** Communication
and Aptitude columns sort only students whose metric is a real progression
score (`isProgressScore: true`). A student with just the first Communication
diagnosis paper has no NPS yet; their raw-percentage fallback is therefore
treated as NULL for ordering and remains after all NPS-bearing students in
both ascending and descending sorts. The table can still display legacy raw
fallback values where applicable, but they never rank against NPS. The active
sort header highlights only the arrow for the selected direction; the other
arrow stays neutral. Implemented by institute-node UAT commit `ded7b65` and
institute-react-v2 UAT commit `354d473`.

**V2 Diagnosis drawer score fix (2026-09-15, DEV + UAT; PROD pending):** the
Schedule tab's folded Diagnosis row opens `OccurrenceDrawer`, not either legacy
`DiagnosisList`. Its scoped API request supplies only the diagnosis map IDs;
because those maps deliberately have `schedule_id = NULL`, `getStudents`
mistook the scope for a one-time assessment and disabled NPS even though
`allOccRows` still contained the owning recurring schedule. The drawer therefore
rendered the raw pair average under `AVG SCORE (%)`. Recurrence is now derived
from the complete group, so Communication/Aptitude Diagnosis rows return their
latest curved progress score and no percent suffix. The header is the same
`SCORE` label as every other occurrence. Verified on UAT against a real scoped
Communication Diagnosis response (`supportsNps: true`, curved score present).

**V2 Diagnosis roster columns (2026-09-16, DEV + UAT; PROD pending):** the
folded Diagnosis row no longer renders the `Difficulty / Score` column in
`OccurrenceDrawer`. Diagnosis keeps its paired `SCORE`, Diagnosis Status,
Proctoring, Sent / Taken, and Actions columns. Regular schedule occurrences
still show `Difficulty / Score`; the shared visibility rule is covered by
`src/lib/occurrenceReport.test.ts`.

**Diagnosis Score column (2026-10-15, DEV `b6a98a7` + UAT `78266b5`; PROD pending):**
hiding the difficulty also hid the score, since both shared the one
`Difficulty / Score` column. The Diagnosis drawer now has its own **Score**
column — the raw % (`rawScore` from institute-node), sortable, no difficulty
level. Regular schedule runs (Schedule 1, 2, …) are unchanged and still show
`Difficulty / Score`.

### Top-level Student-wise membership (2026-09-15)

The top-level Student-wise table is an assessment-activity roster, not the
institute's complete campus roster. A student appears only when the institute
has at least one non-practice row for their email in
`assessment.assessment_assigned_students`, joined through
`assessment_institute_map.institute_id`. Student profile and course data are
left-joined only to supply the name, degree, department, and passing year; a
campus-linked profile without an assessment assignment does not create a row.

Implemented by institute-node Development commits `61188a1` / `49bf581` and
UAT commits `d5e2eed` / `afd225a`. The follow-up preserves the `email` alias on
the assignment-only scope CTE; without it, the query fails when `profile`
references `sc.email`, and the frontend's empty fallback misleadingly shows
zero students.

### V2 Sent/Taken counting contract (2026-09-15)

Every v2 institute assessment surface uses the same eligibility and counting
grain:

- **Sent** counts non-practice `assessment_assigned_students` rows only after
  their `assessment_institute_map.start_time` has arrived. A NULL start time is
  treated as already open. Upcoming assignments are excluded. "Arrived" is
  judged in the IST wall-clock frame the column is stored in:
  `start_time <= ${IST_NOW}` where `IST_NOW = (NOW() + INTERVAL '5 hours 30
  minutes')` (`helpers/assessmentGrouping.js`); the Student-wise JS twin uses
  `Date.now() + IST_OFFSET_MS`. **Never compare map windows to a bare
  `NOW()`.** Until 2026-10-05 they were, so a one-time assessment sent for a
  future time counted 0 students for 5h30m after it opened. The
  `HAVING assigned > 0` guard then dropped the whole row from the TPO
  Dashboard and Manage Assessments, even though students had already received
  it (reported by Jershini on UAT). Fixed in institute-node Development
  `b9857c3` / UAT `f331479` (DEV + UAT, PROD pending). The live/scheduled
  status badge (`deriveAssessmentStatus`, `occurrencePhase`) still compares
  against raw `Date.now()`. That is open: its `end` can be a true UTC instant
  from `assessmentPlan`, so it needs a per-source fix, not a blanket offset.
- **Assigned** ("Assigned to: N students") counts the whole audience, opened
  or not. A one-time send dated in the future therefore stays on Manage
  Assessments as **Upcoming** (API status `scheduled`) with N assigned and
  0 sent. Before 2026-10-08 the list counted only opened rows, so assigned was
  0 and `HAVING assigned > 0` hid the send until its start date (UAT
  `93825ruie`, start 15 Oct). The status passes the raw IST-digit start to
  `deriveAssessmentStatus`, which compares on an IST clock, so Upcoming flips
  to Live exactly when Sent opens. (Until 2026-10-08 the list also subtracted
  05:30 from the start before calling the IST-clock helper, a double shift
  that showed Live up to 11h early while the detail page said Upcoming. Fixed
  in Development `5b02516` / UAT `522ee62`.)
  institute-node Development `81f4c77` / UAT `d85866b` (DEV + UAT, PROD
  pending). The TPO Dashboard cockpit also lists not-yet-open sends since
  2026-12-14 (see "TPO Dashboard: new floats appear without a refresh");
  their Sent/Taken stay 0 until the window opens.
- **Taken** is the subset of those Sent rows whose `attempted` flag is true or
  whose status is `INPROGRESS`, `DROPOUT`, or `COMPLETED`.
- Rates are always `Taken / Sent`; numerator and denominator therefore use the
  same opened-assignment scope and assignment-row grain. Resend rows remain
  visible as separate assignments.
- A diagnosis initializes a candidate's progression and may be shown as
  baseline context inside every relevant schedule. Institute-wide dashboard
  totals count its `assessment_assigned_id` only once, rather than once per
  schedule that reuses it.

This contract covers the dashboard KPIs and active rows, Manage Assessments,
assessment Overview/Schedule data, the assessment-detail student table, and the
top-level Student-wise table. Implemented by institute-node Development commit
`76746e3` and UAT commit `0628346`.

---

## Institute-Node: `StudentListInfo.js`

**File:** `institute-node/app/models/StudentListInfo.js`

### `getSchedulesInfo(instituteId, passingYear, ...)`

Fetches all assessment schedules and standalone assessments for the institute dashboard.

**Pagination:** Applied at **application level** after combining all three assessment source types. The SQL query for scheduled assessments does NOT use LIMIT/OFFSET — all results are fetched, combined with one-time and standalone assessments, sorted by `created_at DESC`, then sliced for the requested page. This is necessary because one-time and standalone assessments come from separate query branches and cannot be paginated at SQL level together with scheduled assessments.

```javascript
// After combining all results:
const finalTotalCount = result.length;
const totalPagesFinal = Math.ceil(finalTotalCount / pageSize);
const paginatedResult = result.slice(offset, offset + pageSize);
```

**Key logic in Step 4 SQL query:**
```sql
WHERE aim.schedule_id = ANY($1::uuid[])           -- scheduled assessments
   OR (aim.institute_id = $2 AND aim.is_one_time = true)  -- one-time assessments
   OR (aim.institute_id = $2 AND aim.schedule_id IS NULL
       AND (aim.is_one_time IS NULL OR aim.is_one_time = false)
       AND LOWER(at.type_name) NOT IN ('communication', 'aptitude'))  -- standalone other types
```

**Assessment type classification:**
- **Scheduled**: Communication/Aptitude with `schedule_id` set — belong to assessment schedules
- **One-time**: Any type with `is_one_time = true` — shown individually
- **Diagnosis**: Communication/Aptitude with `schedule_id = NULL` and `is_one_time = false` — these are auto-created diagnosis assessments that belong to schedules
- **Standalone other types**: Role_Based, Custom, Behavior, AI_Interview, etc. with `schedule_id = NULL` and `is_one_time = false` — these are NOT diagnosis; they never have schedules. Shown as individual rows.

> **This derivation is v1-institute-only, and it is the last one left.** The
> **v2** institute screens read the stored
> `assessment_assigned_students.is_diagnosis` flag (written by admin-node at
> assign time) rather than inferring it — since 2026-08-26 — and since
> **2026-08-31** so does the whole candidate path: student-node
> `getActiveAssessments`, the start guard and the reload guard, admin-node's
> TPO diagnosis-score queries and its duplicate-map scan, and both candidate
> frontends. See
> [candidate-frontend-v2.md](candidate-frontend-v2.md) → *What counts as a
> diagnosis* and `ATS/Institute/v2-strangler-fig.md` → "Diagnosis ownership is
> stored, not inferred".
>
> The two agree exactly **for Communication and Aptitude** (0 mismatches on DEV
> and UAT). They do **not** agree for anything else: the predicate above also
> matches every unscheduled Behavior / Role_Based / Custom / AI_Interview
> assignment and every standalone unscheduled Communication/Aptitude float —
> 2,532 rows on DEV, 740 on UAT — which the flag correctly leaves `false`. Do
> not reuse this derivation in new code.

**CANDIDATES = active roster count (`is_active`), 2026-07-03:** For scheduled rows, `totalCandidates` is the count of **active** students in the schedule's list — roster students whose `students_data` object is **not** flagged `is_active === false` (absent/`true` = active), scoped by `passingYear`. Soft-removed students stay in the list and in all history/stats but are excluded from this count because they receive no further assessments (see `schedule.md` → "Soft-removed students"). The row also returns `activeCandidates` (= `totalCandidates`), `inactiveCandidates` (soft-removed count), and `totalListCandidates` (full roster size for the passing-year scope). Diagnosis (`diagnosisCompleted`/`totalDiagnosisTaken`/`diagnosisStatus`) is scoped to the **full roster** (`studentEmails`), NOT the active subset — diagnosis was sent to everyone historically and the drill-in shows all of them, so the row must match (fixed 2026-07-09; a prior build wrongly narrowed it to active, making the Diagnosis row show `taken/active×2` e.g. `34/36` while the drill-in showed 57). The diagnosis state itself is read from `assessment_assigned_students` by `primary_email` via the pre-computed `diagnosisCountMap`. The **frontend** Diagnosis sub-row (`ExpandableContent.js`) computes `assessmentsSent = (totalListCandidates ?? totalCandidates) * 2` — full roster × 2. **Sent / taken / expired and the per-run "Schedule N" sub-rows remain assigned-table based** (`assignedByMapId[map_id]`) — so historically-assigned-but-now-inactive students still appear in run counts and the drill-in. (One-time/standalone rows keep their own `totalCandidates = studentEmailsSet.size` from assigned students and do not carry the active/inactive breakdown.)

**Anomalous-run guard (2026-07-09):** `regularMaps` now excludes any run whose `end_time − start_time > ~2 years`. Stray single-student maps created with a ~10-year validity (start 2025 → end 2035) otherwise rendered as bogus `Schedule N` rows (`0/1`, ending 2035). Diagnosis maps (`schedule_id NULL`) legitimately have far-future ends but are never in `regularMaps`, so they're unaffected. Seen on Naralkar Institute: 4 duplicate 10-year Aptitude maps for one soft-removed student under schedule `0fef81af`.

> **Gotcha — standalone/one-time rows carry `scheduleId = the map id`:** for one-time and standalone rows, `getschedulesInfo` sets the result `scheduleId` field to `assessment_institute_map_id` (there is no real schedule). Any consumer that forwards `assessment.scheduleId` to a schedule-keyed API will look up a non-existent schedule. See the filter-option dropdown fix below.

### Filter-option dropdowns (degree / department / specialization)

The detail-page filter dropdowns are populated by student-node `getDomain` / `getDegree` / `getDepartment` / `getSpecialization` → `TpoDashBoard._getFilteredStudentCourseData`. These accept **`assessmentId`** (the assessment_institute_map id) OR `scheduleId`; for non-scheduled / one-time assessments the frontend passes `assessmentId`, so no `scheduleId` is required.

This dropdown had **three independent "No data" bugs**, all fixed 2026-06-12. The recurring one (reported repeatedly as "still not coming") was the **redundant-instituteId** bug — the others were real but masked it.

**Primary "No data" fix — bogus scheduleId:** `getschedulesInfo` returns one-time and standalone (Role_Based/Custom/etc.) rows with **`scheduleId = the assessment_institute_map id`** (there is no real schedule). The detail page's option-fetch effects passed `assessment.scheduleId` to `getDomain`/`getDegree`/…, and `_getFilteredStudentCourseData` **prefers its `scheduleId` branch** (`if (scheduleId) { ...AssessmentSchedule.findUnique(id=scheduleId)... }`). With a map id there, the schedule lookup returns nothing → 0 emails → empty `["No data"]` dropdown — even though the table (which uses the `assessmentId`/`assessmentInstituteMapId` path) shows degrees fine. Fix is in the **frontends**: `InstituteAssessmentDetails.js` (admin-react) and `AssessmentDetails/index.js` (institute-react) now suppress `scheduleId` for non-standard / one-time / standalone assessments (`(isOtherType || assessment?.isOneTime || assessment?.isStandalone) ? '' : assessment?.scheduleId`), so the **`assessmentId` branch** is used — the same method scheduled (real-schedule) assessments rely on. Verified: `getDegree?scheduleId=<mapId>&assessmentId=<mapId>` → `degrees:[]`; `getDegree?assessmentId=<mapId>` → the real degree.

**Secondary source fix:** once on the `assessmentId` branch, the options query also reads **`COALESCE(current_course, education_profile)`** — the same source the student-list table uses. Previously it read **only `current_course`** and `return students.map(s => s.currentCourse).filter(Boolean)`, which **dropped every student lacking a `current_course` row**. It now fetches both relations and coalesces field-by-field (current_course preferred). Returned option values are UPPER-cased — `getAssessmentDetails` matches them case-insensitively (see `Assessment/admin.md`).

**Passing-year scoping fix — the broadcast "No data" case:** `_getFilteredStudentCourseData` now applies the **passing-year window ONLY on the schedule-roster path (`scheduleId`)** and the institute-wide path (no `assessmentId`). For a **specific assessment** (`assessmentId`, no `scheduleId`) the assigned students ARE the scope, so it does **not** year-filter — matching `getAssessmentDetails`, which never filters the table by year. Without this, a (broadcast) Role_Based assessment whose candidates graduated e.g. 2024 showed degrees in the table but an empty dropdown because the dashboard passed `passingYear=2026`. Pattern is the reverse relation: **assigned students → join current_course/education_profile → distinct degrees/departments** (scales with student count, not a year guess). Verified on UAT: `getDegree?assessmentId=<roleBasedMapId>&passingYear=2026` returns the real degree.

**Redundant-instituteId fix — THE one that kept reproducing:** in the `assessmentId` (non-schedule) branch, `_getFilteredStudentCourseData` scoped the assignment lookup by **both** `assessmentInstituteMapId` **and** `assessmentInstituteMap.instituteId`. The frontend passes `instituteId` from the currently-selected institute, and after **navigating between institutes** that prop goes **stale** — so it sent e.g. `instituteId=4eb177ed` for an assessment that belongs to `8b4d7b0a`. The `AND` then matched **zero rows** → empty dropdown, even though the assessment had ~1000 students with degrees. Because the `assessment_institute_map_id` **already uniquely identifies** the map (and its students), the institute filter is redundant; it's now dropped whenever `assessmentId` is present: `assignmentsWhere = assessmentId ? { assessmentInstituteMapId } : (instituteId ? { assessmentInstituteMap: { instituteId } } : {})`. Verified DEV+UAT: `getDegree?assessmentId=<mapId>&instituteId=<WRONG-id>` now returns the real degree.

### Performance: assessment indexes (`tpo_dashboard_indexes.sql`)

`getschedulesInfo`, `getAssessmentDetails`, and `getStudentListForTpoAssessment` all filter `assessment.assessment_assigned_students` by `assessment_institute_map_id` (20k+ rows on DEV, more on PROD). The canonical migration `DB-Scripts/tpodashboard optimizations/tpo_dashboard_indexes.sql` adds the supporting indexes — notably `idx_aas_aim_practice (assessment_institute_map_id, is_practice)` (its leading column serves the map-id-only lookups) and `idx_aim_institute_id`. **Applied to DEV + UAT (2026-06-12); PROD pending.** All are `CREATE INDEX CONCURRENTLY IF NOT EXISTS` (safe/idempotent, no table lock). The admin-react list page also caches the `getschedulesInfo` response for ~12s and persists its filters across in-app navigation, so returning from an assessment doesn't refire the query.

### Status computation (Ongoing / Expired / Upcoming)

#### V2 counts exclude soft-removed roster students (2026-09-28; DEV + UAT, PROD pending)

Every v2 screen (assessments list `assigned`/`done`/units/audience, the dashboard, and the detail page's overview, student roster and Diagnosis row) now uses the same rule as admin's CANDIDATES column: **a student whose entry in the schedule's `students_data` has `is_active === false` (with no other active entry for the same email) is not a member of that schedule.** All of that student's attempts on the schedule are left out, including their diagnosis, which no longer folds onto the schedule.

- **Where the rule lives:**
  - A `removed` CTE inside `MEMBER_CTE` (`institute-node/app/helpers/assessmentGrouping.js`).
  - `ACTIVE_ROSTER_COUNT` for schedules that have not run yet.
  - `loadRemovedEmails` + `notRemoved()` in `AssessmentDetailV2.js`.
- **Performance:** only lists whose text contains `"is_active":false` (or `": false"`) are parsed as jsonb. Casting every roster cost about 160 ms per query on a 57-schedule institute.
- **Before the fix:** v2 counted everyone ever assigned, so PROD Swadha read 72 vs admin 65 (Aptitude 2027) and 90 vs 81 (Communication 2027). After the fix, UAT (Swadha replica) reads 65 and 81, and the list and detail page agree.
- **Side effect:** removed students' past attempts no longer count toward v2 completion or average-progress figures for that schedule. Admin still counts them in its sent/taken totals.
- **Admin still reads lower in one case:** students whose `institute_campus_id` is blank or NULL, or who have no `current_course`, never match admin's passing-year filter, but v2 counts them. That is a data fix: link them to the right campus.
- **Commits:** institute-node `931ccf4` (Development), `f6825d6` (UAT).

#### V2 status labels: Upcoming / Live / Finished / Cancelled (2026-10-08; DEV + UAT, PROD pending)

`institute-react-v2` uses the same status names as corporate-react-v2. This is
a frontend label map only (`src/lib/assessments/format.tsx`). The API still
returns `scheduled` / `live` / `aboutToExpire` / `expired` / `cancelled`.

| Where | Shows now (was) |
|---|---|
| Status chip on list rows and the shared chip | Live (Ongoing / About to expire), Upcoming, Finished (Expired), Cancelled |
| Assessments list status tabs | All, Active, Finished (Expired), Cancelled |
| Detail page, Schedule tab: run chips and Diagnosis chip | Live (Ongoing), Upcoming, Finished (Completed), Cancelled |
| Schedule details drawer: run chips | Live / Finished |
| Schedule page: chips and Status filter | Finished (Expired) |

- `aboutToExpire` now renders as a green **Live** chip. The row's "N days
  left" hint is the only expiring signal.
- The Filters popover gained a **Status** filter and a **Valid till** filter
  (`src/lib/assessments/filters.ts`).
- Commits: irv2 `a5e57c1` (Development, Abimanyu S), cherry-picked alone to
  UAT as `3a8de9e`.
- Not moved with it: the Development-only "Create assessment" (`60b4f5c`) and
  three table-width tweaks.

#### V2 assessment list expiry (fixed 2026-09-15; UAT, DEV 2026-10-08)

The v2 list (`GET /institutes/assessments/v2/list`, consumed by
`institute-react-v2` at `/v2/assessments`) derives `scheduled`, `live`,
`aboutToExpire`, and `expired` at request time. Assessment-map
`start_time`/`end_time` values contain IST wall-clock digits in timezone-less
columns, so `institute-node/app/helpers/assessmentStatus.js` compares them
against `Date.now() + 05:30`; a raw UTC clock leaves a closed assessment marked
**About to expire** for another 5 hours 30 minutes. The exact end instant is
expired (`now >= end`), not still active.

The v2 frontend uses the same IST-wall-clock comparison in
`src/lib/assessments/time.ts`. Consequently, a closed row cannot retain the
amber **0 days left** warning while waiting for UTC to catch up. Missing or
invalid end dates do not render a countdown. UAT commits: institute-node
`a1483ac`, institute-react-v2 `f877740`. The helper fix reached Development
only on 2026-10-08 (`2a4cea2`). Callers must pass raw IST-digit start/end and
must not pre-shift them. Known gap: `plannedSeriesEnd` (recurring series, runs
not yet minted) returns a true UTC instant, so in this helper such a series
reads Finished 05:30 early.

Status is **computed at request time** against `now = new Date()` — it is NOT stored in any DB column. There are **two distinct levels**, computed independently:

1. **Parent schedule row** (the top-level "Communication"/"Aptitude" row) — uses `assessment_schedules.schedule_start_date` / `schedule_end_date`:
   - `now < start_date` → `Upcoming`
   - no `end_date`, or `now <= end_date` → `Ongoing`
   - `now > end_date` → `Expired - Lapsed` (if `taken < sent`) or `Expired - Completed`

2. **Per-run sub-rows** (`assessmentDetails[]` — the expandable "Schedule 1", "Schedule 2", … weekly runs) — uses each run's own `assessment_institute_map.start_time` / `end_time` (NOT the parent schedule dates):
   - `now < start_time` → `Upcoming`
   - `now > end_time` → `Expired - Lapsed` / `Expired - Completed`; `expiredCount` = assigned students who never submitted/attempted
   - otherwise → `Ongoing`

   Each sub-row is **one weekly run = one `assessment_institute_map`** (the `regularMaps` in `start_time ASC` order). `takenCount` / `assignedCount` / `expiredCount` are counted over **that map's assigned students** (`assignedByMapId[nthMap.assessment_institute_map_id]`, with the same passing-year filter), so the row matches the drill-in detail view, which counts by `assessment_institute_map_id`. `attemptNumber` is just the run ordinal (1-based position in `regularMaps`), used for the "Schedule N" label.

A `WEEKLY` schedule normally has a parent that runs for months (e.g. `30 May 2026 → 30 Apr 2027`, correctly `Ongoing`) while individual weekly runs (e.g. `30 May → 7 Jun`, `6 Jun → 8 Jun`) have already lapsed. The two levels are expected to differ.

**Bug fixed (2026-06-09):** Per-run sub-rows in `assessmentDetails` hardcoded `status: "Ongoing"` and `expiredCount: 0` — they never compared the run's own `end_time` to `now`. Lapsed weekly runs (seen on Christ University, Lavasa Communication: Schedule 1 ending 7 Jun, Schedule 2 ending 8 Jun) showed "Ongoing" next to the run name even though the row's right-side badge (frontend-derived from `endTime`) correctly read "Expired". `StudentListInfo.js` now computes each run's status/`expiredCount` from `start_time`/`end_time`, matching the one-time and standalone code paths. DB data was correct; this was purely an API display bug.

**Bug fixed (2026-06-16):** Per-run sub-rows bucketed students by `attempt_number === n` instead of by the weekly run's map. `assessment_assigned_students.attempt_number` is a **per-student completion ordinal** (a student's 1st/2nd/3rd completion within the schedule), NOT "which weekly run" — so a student whose first completion happened on the 3rd run carried `attempt_number = 1` and was counted under "Schedule 1". The list row "Schedule N" therefore diverged from its drill-in (which counts by `assessment_institute_map_id`). Seen on Christ University, Lavasa Communication: **Schedule 3 showed `9 taken / 82 sent` while the run's detail view listed 23** (PROD `attempt_number` of the 23 who took run 3: 7×`1`, 7×`2`, 9×`3` — only the nine `3`s landed in the row). Fix: the `assessmentDetails` loop now iterates `regularMaps` and counts each row over that map's assigned students (`assignedByMapId[nthMap...]`), so list and drill-in agree (~27 / 24 / 23). Passing-year filter preserved; the unused `attempt_number` column was dropped from the assigned-students query. Pure API count bug; DB data was correct.

**Bug fixed (2026-07, `hotfix/assessment-tz-sync`):** `StudentListInfo.getCorporateAssessmentsInfo`
computed corporate assessment status/expiry against a **raw** `NOW()` (SQL `total_expired`) and
`new Date()` (JS status), with no `+5.5h` compensation — so corporate assessments read as
`Ongoing`/`Upcoming` ~5.5h **past** their true IST expiry (the opposite direction from the
early-expiry write bug, but the same root convention). `getschedulesInfo` was already correct
(`IST_OFFSET_MS = 330*60*1000; now = Date.now()+IST_OFFSET_MS`). Fix mirrors it: SQL uses
`NOW() + INTERVAL '5 hours 30 minutes'`, JS uses `new Date(Date.now() + IST_OFFSET_MS)`. See
`Assessment/admin.md` → *Timezone convention*. **institute-react** display was fixed in the same
hotfix (schedule dates render UTC in `UnifiedAssessmentTable`/`ExpandableContent`/`StudentsTable`/
`AssessmentNavBar`/`FullStudentReport`; `CustomDateCalendarDrawer` deferred).

### Gotcha: `students_data` column type differs by environment (json vs jsonb)

`assessment.student_lists.students_data` is **`jsonb` on DEV** but **`json` on UAT and PROD**. The `passingYear` filter in `getschedulesInfo` runs an `EXISTS (SELECT 1 FROM jsonb_array_elements(sl_filter.students_data::jsonb) ...)` subquery. Without the `::jsonb` cast, `jsonb_array_elements(json)` raises Postgres `42883` (`function ... does not exist`) and the **entire endpoint 500s** — but only when a `passingYear` filter is applied (no filter → subquery skipped → no error). This passed on DEV (jsonb) and broke on UAT/PROD (json).

**Bug fixed (2026-06-09):** added the `::jsonb` cast so the query works regardless of the column's declared type. Any new SQL touching `students_data` with `jsonb_*` functions MUST cast `::jsonb`. Long-term cleanup: align the column type across environments (UAT/PROD → `jsonb`).

### Per-student assessment status label (TpoDashBoard.js)

The per-student status column maps the DB `AssessmentStatus` enum (`PENDING`, `INPROGRESS`,
`COMPLETED`, `DROPOUT`) to display labels: **Completed / In Progress / Dropout / Pending**.
`submitted && scoresCalculated` is treated as the source of truth for **Completed** (in case the
enum lags). The `statusFilter` input still uses the raw enum values, so it's unaffected.

**Bug fixed (2026-06-11):** the mapper previously derived `"Attempted"` from the `attempted` flag —
which mislabeled `DROPOUT` rows (and could even hide a real Completed row when a student had both a
completed and a dropped assignment for the same assessment). There is **no "Attempted" status**.
Both mappers (`getStudentListForAssessment` ~L2588 and `getStudentListForCorporateAssessment` ~L3138)
now map the enum directly. Note: after diagnosis the schedule legitimately assigns **2 assessments**
(2 institute-maps under one schedule), so a student can have one `COMPLETED` + one `DROPOUT` row.

### Diagnosis Count Query (Step 5 — `diagnosisCompleted` / `totalDiagnosisTaken`)

Counts how many students completed diagnosis (submitted >= 2 assessments of the same type for the institute).

**Critical:** The query MUST use `INNER JOIN` on `assessment_institute_map` and filter by `aim.institute_id` to prevent corporate assessments from leaking into the count. Corporate assessments have `assessment_institute_map_id = NULL`, so a `LEFT JOIN` with `aim.is_one_time IS NULL` would match them (NULL evaluates to true).

```sql
SELECT aas.primary_email, COUNT(*) as submitted_count
FROM assessment.assessment_assigned_students aas
JOIN assessment.assessment_sets aset ON aas.assessment_set_id = aset.assessment_set_id
JOIN assessment.assessment_institute_map aim ON aas.assessment_institute_map_id = aim.assessment_institute_map_id
WHERE aas.primary_email = ANY($1::text[])
  AND aset.assessment_type_id = $2::uuid
  AND aas.submitted = true
  AND aim.institute_id = $3::text
  AND (aim.is_one_time IS NULL OR aim.is_one_time = false)
GROUP BY aas.primary_email
```

**Bug fixed (2026-03-12):** Previously used `LEFT JOIN` without `institute_id` filter — corporate assessment submissions were counted toward institute diagnosis totals.

### TPO Student List: Communication/Aptitude Taken/Sent

**File:** `student-node/app/models/TpoDashBoard.js` — `getStudentListForTpoDashboard()`

The Admin assessment candidate-list export for Communication and Aptitude uses
`POST /assessment/exportTpoStudentList/:instituteId` (the same endpoint as the
TPO Total Candidates export), so both entry points download the same XLSX
schema. The frontend forwards the active search, passing-year,
degree/department/specialization, and sort filters. Role-based, custom, and
other assessment types continue to use their assessment-specific export.

The per-student communication/aptitude taken/sent counts shown in the "Total Candidates" list are correctly isolated. All four queries (commSent, commTaken, aptSent, aptTaken) filter by:
```javascript
assessmentInstituteMap: { instituteId: instituteId, isOneTime: false }
```
This ensures corporate assessments are excluded.

### `getCorporateAssessmentStudents(instituteId, assessmentMapId, ...)`

Fetches student list for a specific assessment (used by corporate view). Includes scores for all types.

---

## Student-Node: `TpoDashBoard.js`

**File:** `student-node/app/models/TpoDashBoard.js`

### `getStudentListForAssessment()` (TPO method, lines ~1014-2235)

Returns student list with scores for Communication and Aptitude assessments. Also includes scores for other types when accessed via institute view.

**Prisma includes for score fetching:**
```javascript
behaviorScores: true,
roleBasedScores: { include: { section: { select: { sectionName: true } } } },
customAssessmentScores: true
```

**Score calculation by type:**

| Type | Score Source | Total Score | Section Scores |
|------|------------|-------------|----------------|
| Communication | `communicationScores` | Percentage from sections | reading, listening, speaking, writing |
| Aptitude | `aptitudeScores` | Percentage from sections | critical, quantitative, logical |
| Behavior | `behaviorProficiencyScores` | **null — Behavior has no score** | none; awarded levels come back as `proficiencyLevels` |
| Role_Based | `roleBasedScores[]` | Average of section scores | Dynamic from `section.sectionName` (e.g., mcq, subjective, video) |
| Custom | `customAssessmentScores[0]` | `percentage` field | `gainedMarks`, `totalMarks`, `percentage`, `sectionWiseStats` |

> **Behavior carries no total score (2026-08-20, DEV + UAT, PROD pending).** This row
> previously averaged `behaviorScores[0].totalScores`, which is not a score table — it is
> the raw answer tally (`{"Empathy":{count,total}, …, "grandTotal":350}`). Reducing its
> values with `+` concatenates objects, so every Behavior row here and in the Excel export
> printed **`NaN`**. There is no percentage to substitute: `behavior_competency_scores.score`
> is a weighted T-score (mean 50, SD 10), and the assessment never rolls the nine
> competencies into one figure — the candidate's own PDF prints no number at all. So
> `totalScore` is `null` and `helpers/behaviorDashboardScore.js` returns the awarded levels
> as `proficiencyLevels` (`{competencyName: "Practitioner"}`) for callers that can render a
> profile. The v1 screen currently leaves the score column blank for Behavior and needs a
> level column to be useful; the v2 TPO drawer shows the full competency profile — see
> `ATS/Institute/v2-strangler-fig.md`.

**Response includes:** `assessmentType` field (`mapData.assessmentType.typeName`) for frontend type detection, and `timeTakenSeconds` — the attempt's `total_time_taken` (seconds) selected as `totalTakenTime` alongside the assignment. Null when the candidate never submitted.

### `exportExcelOfStudentListForAssessment()` (Excel export of the above)

Re-runs `getStudentListForAssessment` with `pageSize: 'NA'` (all rows, no pagination) and builds the sheet with ExcelJS. Base columns are Roll Number, Candidate Name, Email, Degree, Department, Progression Level, Assmt. Taken On, Taken / Sent, and Total Score, followed by type-specific columns and Proctoring. **Proctoring is the v2 integrity verdict since 2026-09-21 (student-node `63d06ccb` Development, UAT `b1e2a2d2`; PROD pending):** `helpers/proctoringVerdict.js` reads `proctoring_reports.integrity_band` per attempt — `clean` → `Good`, `review` / `high_concern` → `Bad`, `no_data` or no report → `-` — the same rule admin-node's `exportStudentData` prints, so a student reads the same in the TPO workbooks and the admin/corporate/one-time exports. Before this the column came from legacy `proctoring_logs.is_valid` and printed **`Bad` for any completed attempt with no log rows** (on UAT 39 clean-band attempts exported Bad and 75 review-band attempts exported Good). The Diagnosis sheet uses the same helper, collapsed per student across the pair (any Bad wins, then Good, still `-` under 2 attempts); the schedule Overview sheet and the Student-wise export carry no proctoring column (aggregates). The on-screen v1 candidate list shares `getStudentListForAssessment`, so it shows the same verdict. Roll Number comes from `student.students.uni_roll_no` and falls back to `-`. The combined schedule workbook also includes it in the Overview student list and Diagnosis sheet, so every student-level sheet uses the same college identifier as the one-time Assessment Results export.

The schedule workbook endpoint, `POST /assessment/exportSchedule/:scheduleId`,
also accepts an optional `studentEmails` array. When present, it filters the
Overview, Diagnosis, and each per-assessment sheet to that selection; when
omitted, it preserves the full-schedule export used by the Schedule Details
button. The Institute v2 Assessment Details page uses this option only for a
recurring schedule's bulk Export selection action. One-time selections continue
through admin-node `POST /assessment/exportStudentData` so they keep the legacy
Assessment Results workbook layout.

For **Aptitude** the type-specific block opens with **Time Taken** (`mm:ss`) before Critical / Quantitative / Logical. It is filled from `timeTakenSeconds` via the `_fmtMmSs()` helper on `TpoDashBoard`, and is set **independently of `sectionScores`** — the clock lives on the assignment, not the score row, so gating it on scores would blank it. Unattempted candidates render `-`, matching the rest of that sheet. Only Aptitude gets the column; Communication and AI Interview keep their existing section/parameter columns.

> The equivalent column in the admin results export renders a **blank** cell rather than `-` for a non-attempt — each export follows its own sheet's convention. See `Assessment/admin.md`.

**Scores in the workbooks are whole numbers, matching the PDF.** The dashboard APIs return scores at 2dp because the on-screen tables render them that way (`Math.round(score * 100) / 100` in `CandidateList`, `toFixed(2)` for NPS in `TpoStudentListTable`), but the PDF reports print integers (`Math.round` on every percentage in `Assessment.js`, `formatNumber … 0` in `aptitudeReport.html`) — so one attempt read 50.83 in Excel and 51 in the PDF (2026-09-01). `TpoDashBoard._roundScore()` now rounds every score cell in all four exports: `exportExcelOfStudentListForAssessment` (Total Score + Critical/Quantitative/Logical + Reading/Listening/Speaking/Writing), `exportExcelOfDiagnosisDataForASchedule` (section averages remain `%`-suffixed raw percentages; its `AVG SCORE` column is the raw pair average, not rounded — see below), `exportExcelOfTpoStudentList` (Comm./Aptitude NPS) and the `exportScheduleToExcel` Overview sheet (NPS). Non-numeric and missing values keep rendering `-`; a genuine `0` still prints `0`.

**Diagnosis roster score consistency (2026-09-15, DEV + UAT; PROD pending):** the legacy institute and admin Diagnosis tables now label the column `SCORE`, matching the other assessment result tables, and render the paired Diagnosis result's logarithmically curved NPS at 2dp without a percent sign. The backend reads the confirmed pair result from `progression_history` (`isSecondInPair = true`) and applies `curveNPS` at read time. It returns `npsScore` only after both Diagnosis papers are calculated; incomplete/absent pairs render `-`. The raw `totalAvgScore` remains available for section breakdown compatibility but is no longer the on-screen headline score. Sorting uses `npsScore` too.

**Diagnosis PDF needs both papers (2026-09-16, DEV + UAT; PROD pending):** in the Diagnosis roster's student drawer (`Partials/StudentReport/index.js`, opened with `isDiagnosis`), **Download Report** is disabled while the student has attempted only one of the two Diagnosis papers (`takenSent = 1/2`, i.e. only `assessmentAssignedId1` is set) and the hover tooltip reads "Only 1 diagnosis attempted". Gate lives in `Partials/StudentReport/reportDownloadGate.js` with a node test; identical in admin-react. See `Assessment/admin-frontend.md` → Diagnosis Report.

**Diagnosis workbook shows the raw average, not NPS (2026-09-16, DEV + UAT; PROD pending):** the Diagnosis sheet from `exportExcelOfDiagnosisDataForASchedule` (schedule workbook / Diagnosis export) was briefly switched to the curved `npsScore` under `SCORE` on 2026-09-15; product asked for the **average score** in the sheet instead. The column is now `AVG SCORE` and holds `totalAvgScore` — the plain mean of the two Diagnosis papers — written as-is (e.g. `73.6`, not `_roundScore`d), `-` when the pair is incomplete. The on-screen Diagnosis tables keep curved NPS under `SCORE`, so the grid and the workbook intentionally disagree for Diagnosis: screen = NPS, Excel = raw average. Regression: `test/diagnosisExcelExport.spec.js`.

**V2 diagnosis Excel/API parity (2026-10-16; DEV + UAT; PROD pending):**
The student-wise roster treats a group containing `is_diagnosis` maps as recurring
even before its first regular run exists. Export selection therefore calls
`exportSchedule/:scheduleId` with selected emails, and its Diagnosis sheet exports
the pair's `AVG SCORE`; it no longer routes to admin's single-paper Assessment
Results workbook via `notifyMapId`. The Diagnosis drawer's `rawScore` keeps the
same canonical per-attempt percentages as the report timeline.

Student-node selects the pair with `AssessmentAssignedStudent.isDiagnosis = true`,
scoped to the institute and assessment type. Communication uses
`calculateCommunicationDashboardScore`: stored scores, enabled-section weighting,
the assigned writing variant, and the preferred retake set. Duplicate section
rows within that set use `MAX(score)`, matching institute-node's report SQL and
making query order irrelevant. Answer metadata is not used to reconstruct marks.
Aptitude's overall percentage reads `aptitude_scores.gained_score / total_score`,
clamped to 0–100; `statistics.categories` still supplies its section breakdown.
Both diagnosis papers must be submitted, not flagged as uncalculated, and have
score rows before the workbook publishes their average. Missing/incomplete pairs remain `-`.
Raw diagnosis percentages and NPS are separate metrics. For completed pairs, compare drawer
`rawScore`, report `timeline[kind=diagnosis].score`, and workbook `AVG SCORE`;
the Overview sheet's NPS retains whole-number rounding.

Regression coverage: institute-node `test/assessmentDetailScheduleType.spec.js`,
student-node `test/diagnosisExcelExport.spec.js` and
`test/communicationDashboardScore.spec.js`, and institute-react-v2
`tests/assessment-export.test.ts`.

> Two columns are deliberately **not** rounded: AI Interview parameter columns are on a **0–5** scale, where rounding destroys the resolution, and the NPS improvement delta (`+3.4 pts`) is a difference, which would collapse small gains to `+0 pts`. The on-screen tables still show 2dp — the workbooks match the PDF, not the grid.

### `getStudentListForCorporateAssessment()` (Corporate method, lines ~2237-2658)

Same as TPO method but for corporate assessments. Already had all score types from the beginning.

---

## Frontend: Institute-React

### Assessment Details (`AssessmentDetails/index.js`)

- Uses `isStandardType = ['communication', 'aptitude'].includes(assessmentTypeLower)` to guard:
  - Charts/graphs: only shown for standard types
  - Assigned difficulty column: only shown for standard types
  - Progression level column: only shown for standard types
  - Page heading: standard types show `{scheduleName}-schedule-{scheduleNumber}`, non-standard types show assessment name directly

### CandidateList (`CandidateList/index.js`)

- Dynamic column extraction for Role_Based/Behavior: scans all student rows for keys in `sectionScores` OR `roleBasedScores`
- Total Score column: `r.totalScore ?? r.totalAvgScore ?? r.roleBasedScores?.overallScore ?? r.customAssessmentScores?.percentage`
- Assigned Difficulty and Progression Level hidden for non-standard types
- **Status column** renders `student.status` directly (label, not the DB enum): green for `Completed`/`Attempted`, orange for `In Progress`, blue for `Sent`, red otherwise.
- **"Assmts. taken / sent" column** renders the `skipCount` string (`"taken/sent"`) verbatim; it also accepts explicit `assessmentsTaken`/`assessmentsSent`. Despite the legacy field name `skipCount`, this column shows **taken/total**, not skips. Same contract in admin-react's CandidateList.
- **Status filter / tabs (non-standard types):** institute-react keeps a **status-tab** UX (All / Pending / In Progress / Dropped Off / Completed) driven by `currentActiveStatus` + `onStatusChange`, bucketing the full `getAssessmentDetails` result **client-side** — so it does NOT pass `paginate`. (admin-react instead uses a server-side status-filter popover with `paginate=true`; see `Assessment/admin-frontend.md`.) The status-filter popover checkbox double-toggle (row `onClick` + `Checkbox onChange` both firing) was fixed here too. Export reflects the active status tab + degree/dept/spec/search filters.

### admin-node `getAssessmentDetails` per-candidate fields (Role_Based / Custom / Behavior list)

The non-standard-type candidate list is served by **admin-node `Assessment.getAssessmentDetails`** (`/assessment/getAssessmentDetails`, `formatStudent`). Two fields the frontend depends on:

- `status` — **display label** mapped from the DB `assessment_assigned_students.status` enum: `COMPLETED→Completed`, `INPROGRESS→In Progress`, `DROPOUT→Dropout`, `PENDING→Pending`, with a `submitted`/`attempted` fallback for legacy rows where the enum is NULL.
- `skipCount` / `assessmentsTaken` / `assessmentsSent` — `taken = COUNT(submitted OR attempted)`, `sent = COUNT(*)` per email for the map. `skipCount` is the `"taken/sent"` string the column renders.

**Bug fixed (2026-06-11):** `formatStudent` previously never set a `status` field (so the frontend Status column rendered blank/red even for COMPLETED submissions), and `skipCount` was computed as **skipped/total** (`attempted=false AND end_time<NOW()`) — so a completed attempt showed `0/1` under the "taken/sent" column. Seen on UAT for `testing-br-3` (Role_Based): a submitted/COMPLETED candidate displayed blank status + `0/1`. Now status is mapped and the count is taken/total. Backend-only fix; no consumer reads `skipCount` as skips.

### StudentReport (`StudentReport/index.js`)

- Renders type-specific score cards:
  - `renderRoleBasedScoreCards()`: shows MCQ, Subjective, Video scores from `roleBasedScores` or `sectionScores`
  - `renderCustomAssessmentScoreCards()`: shows gained/total marks and percentage
  - `renderBehaviorScoreCards()`: existing behavior score display
- Report download routes to type-specific PDF generator
- Download/Export triggers across institute-react (CandidateList, DiagnosisList, StudentsTable, Reports `ExportPopup`) are rage-click guarded since August 2026 — see `download-button-guard.md`. `StudentReport`'s own download keeps its pre-existing `downloadingReport` state.

---

## Data Format Differences Between APIs

The two APIs return scores in different formats:

| Field | student-node (Communication/Aptitude) | admin-node (Other types) |
|-------|---------------------------------------|-------------------------|
| Section scores | `sectionScores: { reading: 75, ... }` | `roleBasedScores: { mcqScore: 80, ... }` |
| Total score | `totalScore: 75` | `roleBasedScores.overallScore: 80` |
| Custom scores | N/A | `customAssessmentScores: { percentage, gainedMarks, totalMarks }` |

Frontend CandidateList handles both formats by checking multiple score sources.

---

## PDF Report Performance

**Optimization:** All PDF report methods use a shared Puppeteer browser pool (`getSharedBrowser()` in `student-node/app/models/Assessment.js`) instead of launching a new Chromium instance per report. This significantly reduces PDF generation time for concurrent requests.

```javascript
// Singleton browser pool — reuses one Chromium instance
const browser = await getSharedBrowser();
const page = await browser.newPage();
try {
  // ... generate PDF
} finally {
  await page.close(); // close page, NOT browser
}
```
## TPO dashboard v2: real difficulty and raw-score fields (2026-08-31)

The assessment-detail UI must never derive difficulty or raw scores locally. `AssessmentDetailV2`
now joins each assignment to `assessment.assessment_sets` and returns the real
`assessment_sets.cefr_level` as the assigned difficulty, alongside the raw percentage behind a
level-anchored progress score. The Overview KPI returns `kpis.avgDifficulty`; roster rows return
`assignedLevel` and `rawScore`; student-report timeline rows return `difficulty` and the existing
raw `score`. The former frontend `_difficulty.ts` stable-hash placeholders were deleted.

Shipped to DEV (`institute-node` `0589a6e`, `institute-react-v2` `201798e`) and UAT
(`institute-node` merge `e194913`, `institute-react-v2` merge `8528236`).

## TPO v2 assessments refinements + per-type completion (2026-10-07, DEV + UAT; PROD pending)

institute-react-v2 Development `c9aa155` / UAT `5ae5279`; institute-node Development `5fd244d` / UAT `75fbc5c`.
Both were cherry-picked onto UAT on their own, because UAT and Development have diverged. Three
Development-only Schedules column layout fixes (`2519f92`, `b6bb95d`, `3d6aa48`) are **not** on UAT.

- **Assessment Schedules list state lives in the URL.** Filters, search, status tab, schedule-wise or
  student-wise view, sort, scroll position and loaded rows survive a detail round-trip, browser Back and a
  reload, and can be bookmarked or shared. The bare `/assessments` back links restore the last state from
  sessionStorage. Implemented in `assessments/_hooks/useListPersistence.ts`, which has a test.
- **Student-wise table:**
  - The "Assessments taken / sent" column is renamed **Assessment Completion**.
  - Hovering the Communication or Aptitude cell shows a list card titled with the type, one row per section with its %.
  - Score bars have a fixed width and a visible track. Score and delta share one row, with the level below.
  - The Communication and Aptitude columns are 20% wide, and the Consistency trend is right-aligned.
- **Assessment Completion hover** lists each assessment type as **Taken**/Sent and is headed "Taken / Sent".
  It reads the new `attemptsBreakdown: [{ type, sent, taken }]` on each institute-node student-wise row
  (`app/models/StudentWiseV2.js`). The breakdown is counted under the same Sent/Taken contract as the
  overall totals (see above), so a type's Taken can never exceed its Sent. The change is additive:
  `attemptsByType` and the other existing fields are unchanged.
- **Schedule details drawer (`OccurrenceDrawer`):**
  - Sort controls match corporate-v2.
  - Difficulty / Score and Sent / Taken sort independently.
  - The separate Score column is removed.
- **Student detail drawer, schedule-wise table:** the Score / Progress column is removed.
- **Schedule-wise performance modal (`ScheduleDetailDialog`):**
  - The Progress score KPI is removed.
  - The "Overall Performance" card is now **Performance** and shows the difficulty-based score, not the progress score.
- **Analytics drawer:** student names link to the student's report page.
- **Dashboard Active schedules:** in "Recently sent" mode, recurring rows show "Next Scheduled on: <date>".

## TPO Dashboard: new floats appear without a refresh (2026-12-14, DEV + UAT; PROD pending)

**Symptom (before):** after a TPO floated an assessment, it was missing from the
Dashboard's *Active Assessment Schedules* panel (and the *Active assessments*
KPI) until the page was reloaded. A float dated for a later day never appeared
until its start date, even after a reload.

**Cause:** floating is asynchronous. admin-node `assignMixMatchAssessment` saves
the maps and replies "assignment **queued**"; the assignment worker writes
`assessment_assigned_students` afterwards (DEV: median 1 s, p90 45 s). Both
cockpit queries in institute-node `models/DashboardV2.js` (`getAssessmentBlocks`
active rows and `getSummary` groups) ended with `HAVING assigned > 0` (the
orphan-diagnosis guard), and `studs` only counts maps whose window has opened.
The page fetches once on mount and never polled, so an empty first read stuck.

**Now:**
- `pendingGroupCtes(cohort)` adds `roster` (groups with any non-ERRORED student,
  whatever the start time) and `sending` (map ids from
  `assessment.assessment_assignment_jobs` for this institute, `entity_type =
  'college'`, state not in `completed|completed_with_errors|failed`, created in
  the last 24 h; ignored while a cohort filter is on). The HAVING keeps a group
  that has counted students **or** a roster **or** an unfinished job, so empty
  orphan-diagnosis placeholders are still dropped.
- Each active row carries `sending: boolean` = its assignment job is still
  running (counts may still be climbing).
- institute-react-v2 Dashboard: a row with 0 sent shows **"Sending invites…"**
  while `sending`, otherwise **"Not started yet"** (future window). While any
  row is `sending`, `DashboardView` re-fetches the assessment and summary blocks
  every 5 s (`refreshKey`), stopping when no row is sending.
- Existing rows, counts and KPIs are unchanged (old vs new compared on 6 DEV
  and 6 UAT institutes; only additions and tie-order differ). A future-start
  float now counts in *Active assessments*, matching Manage Assessments.

**Commits:** institute-node Development `cae525a` + `d975dfd`, UAT `220c34a` +
`02450e4`; institute-react-v2 Development `b980446` + `f997793`, UAT `41357a6` +
`ec3298c` (cherry-picked: both repos have held `[attempt-integrity]` commits on
Development). Test kit: `~/wt/dash-refresh` (`api-sending.mjs`, `sending.mjs`,
`TYPE=aptitude` for entities without Behaviour; spec
`test/dashboardPendingGroups.spec.js`).

**Gotcha (DEV, found 2026-12-14):** a `zz-release.conf` drop-in left from a
one-off 2026-11-12 release pinned DEV `institute-react-v2.service` to
`~/releases/institute-react-v2/DEV-a9cbd5609a3e-20261112T120818`, so every DEV
`auto_deploy.sh institute-react-v2` since then built code that was never served.
It was moved to `~/releases/institute-react-v2/zz-release.conf.disabled-20261214`;
DEV now serves `~/frontend/institute-react-v2` (Development) again. After a v2
deploy, check `readlink /proc/$(systemctl show -p MainPID --value
institute-react-v2)/cwd`.

## Create assessment in the TPO portal (2026-10-08, DEV + UAT; PROD pending)

institute-react-v2 has **Create assessment** (`/v2/assessments/new`, the shared wizard, segment `college`). Visible only when the admin turns on Feature Access → **Allow assessment creation** for the institute (off by default) or when a PluginLive user is checked in. Details: `Assessment/shared-assessment-creation.md` → "Institute portal creation".

## TPO portal UI release 720fb4d (DEV 2026-11-12, UAT 2026-11-12; PROD pending)

Full notes: changelog `pl-uat-public-docs/changelogs/institute-react-v2-dev-720fb4d-changelog-2026-11-12.html`. What TPOs see now:
- **Assessments list**: Search and Filters sit in the top band beside Schedule-wise / Student-wise; the type legend is in the table card header; the filter panel scrolls inside the viewport. Student-wise drawer opens the student's report page; a sortable **Consistency trend** column (also in CSV).
- **Assessment detail (one-time)**: the Student Consistency Rate donut and the department pie open the Student-wise Details drawer pre-filtered; **Attempt Status** column + filter (Completed, In progress, Not started, Not attempted, Dropped off, Preparing Report, Report Delayed) replaces Attempt Rate; "Average time taken" → **Time taken**.
- **Student report drawer** is the shared `src/components/report-drawer/` (corporate parity; `REPORT_DRAWER_FEATURES[entity]` switches parts; General Details off for institute): header shows Degree · Department, tabs Overview · Detailed analysis · Recommendations (AI Interview, Role Based) · Proctoring (integrity score, snapshot proof, event timeline).
- **AI Interview report**: full-interview recording with waveform scrubber and question markers, per-type Candidate's Response, Points to Note panel, Hiring Recommendation callout.
- **Wizard**: step 3 cohort reminder is a 4-second snackbar on Continue; the Usage pill styling fix (`.sub-wrap > .btn.sub-cta`).
- Design-demo shim (`src/lib/designDemo/`) only runs on `*.design.*` hosts.

UAT `aedf986` = Development `6a08b87..720fb4d` applied on the UAT line (keeps UAT's own on-call/Pending-chip differences and wizard lineage). Release `UAT-aedf98612a14-20261112T084649`.

