# Admin Assessment Workflow

> All admin-facing assessment management is handled by the `Assessment` class in `admin-node/app/models/Assessment.js` (13,739 lines, 105 methods). This covers the full lifecycle: dashboard stats, listing, assignment, communication, reporting, proctoring review, student list management, subscriptions, and analytics.

---

## File Reference

**Primary File:** `admin-node/app/models/Assessment.js`

---

## Dashboard & Counts

These are the top-level stats shown on admin dashboards.

| Function | Purpose | Supports |
|----------|---------|--------|
| `getTotalCollegeCount(entityType)` | Count of all active institutes in `institutes_campuses` | college, corporate |
| `getTotalCompanyCount(entityType)` | Count of all active corporates | corporate |
| `getActiveAssessmentCount(entityType)` | Count of institute/corporate assessment maps where `end_time >= now` | college, corporate |
| `getAssessmentSentCount(entityType)` | Total number of student assignments created (across all assessments) | college, corporate |
| `getAssessmentCompletedCount(entityType)` | Count of assessment maps where `end_time < now` | college, corporate |

---

## Assessment Listing

### `getActiveAssessments({ pageNo, pageLimit, searchBy, order, sort, type_name, isSubscribed, isTrial, states, cities, entityType, instituteId })`

Lists all **currently active assessments** (end_time >= now) for the admin dashboard.

**Returns per row:**
- `id` — assessmentInstituteMapId
- `assessmentType`, `assessmentName`
- `assessmentSent`, `assessmentCompleted` — student counts
- `collegeName`, `collegeLogoUrl`, `collegeCity`, `collegeState`
- `assessmentSubDate`, `endDate`
- `subscription_type` — subscribed / trial
- `allowProctoring`, `allowVerification`
- **College branch only (added July 2026 for the Active Assessments "Add Candidate" action):** `scheduleId` (`aim.schedule_id` — non-null ⇒ the row is one run of a schedule), `instituteId` (`aim.institute_id`), `instituteCampusId` (`MIN(ic.id)` — aggregated so the `GROUP BY` cardinality is unchanged). These are SELECT-only additions (no DB migration). The frontend uses `scheduleId` to gate a schedule-info confirmation dialog and `instituteId`/`instituteCampusId` to feed the Add-Candidate drawer's degree picker. Unquoted aliases fold to lowercase in the raw result and are re-mapped to camelCase in the `formattedData` loop. The **corporate branch was not changed** — its row `id` is already `assessment_corporate_map_id`, which is all the corporate Add-Candidate path needs.

**Filters:**
- `searchBy` — searches assessment name + college name
- `type_name` — filter by assessment type
- `states`, `cities` — comma-separated geographic filters
- `isSubscribed`, `isTrial` — subscription type filters
- `instituteId` — filter for a specific institute
- `sort` (`asc`/`desc`) + `order` — sort field. Recognised `order` values: `endDate`, `startDate`, `assessmentName`; **any other value (the frontend sends `createdAt`) falls through to the creation-time branch** `COALESCE(<map>.created_at, aaudit.createdat, <map>.start_time)`. **Default is `order=createdAt`, `sort=desc` → newest-created first** (set July 2026; was `endDate`/`asc`). The admin-react default lives in the `SubscribedInstitutes.filters` reducer (`order: 'createdAt', sort: 'desc'`), which always wins over the `?? 'createdAt'` fallback in `fetchActiveAssessments`.
  - `assessment_institute_map.created_at` and `assessment_corporate_map.created_at` are nullable `timestamptz` columns with DB default `now()`. Existing rows are deliberately left `NULL`; every newly inserted map receives its true creation time without requiring individual creation paths to pass a value.
  - Legacy rows fall back first to `assessment_audit.createdat` through `<map>.audit_id → assessment_audit.audit_id`, then to the assessment `start_time` when no audit link exists. This preserves old behavior without assigning a false migration-time creation timestamp to historical assessments.
  - **UAT deployed 2026-08-13:** `admin-node` UAT commit `44793de`; migration `20260813T110000Z__assessment_map_created_at_nullable.sql` applied explicitly. Verified both columns nullable with `now()` defaults and every pre-existing row still `NULL` (1,608 institute maps, 521 corporate maps). API `/health` returned 200 after the container swap. PROD pending.

**Also returns:** `totalCount`, `subscribedCount`, `trialCount` for tab-level badge counts

**Supports:** College and Corporate (separate query branches)

---

### `getCompletedAssessments({ pageNo, pageLimit, searchBy, order, sort, type_name, isSubscribed, isTrial, states, cities, entityType, instituteId })`

Lists **past assessments** (end_time < now) in the Completed tab.

Same parameters and return structure as `getActiveAssessments`. Separate internal handlers per entity type:
- `handleCollegeAssessments()` — queries `assessment_institute_map`
- `handleCorporateAssessments()` — queries `assessment_corporate_map`

**Sorting differs from Active:** this endpoint **ignores `order`** — both branches hardcode `ORDER BY <map>.end_time ${sort}` (only `sort` asc/desc is honoured). So the shared `createdAt` default (from the `SubscribedInstitutes.filters` reducer) has **no effect on the Completed tab** — it stays end-date-ordered. Only the Active tab respects the `createdAt` created-time default.

---

### `getAssessmentDetails({ assessmentInstituteMapID, entityType, filters, pageNo, pageLimit, searchQuery, paginate })`

The most complex admin function — fetches the **student-level details** for a specific assessment.

**Purpose:** Powers the assessment detail/drill-down page, showing each assigned student with full status, scores, and profile info. Used for **all non-scheduled types** (Role_Based, Custom, Behavior, AI_Interview, technical, and one-time communication/aptitude) on both admin-react and institute-react.

**Filters available:**
- `degree`, `department`, `specialization` — education filters. **Matched case-insensitively** (`UPPER(COALESCE(cc.degree, ep.degree)) IN (...)`): the option lists from `getDomain`/`getDegree`/`getDepartment`/`getSpecialization` come back UPPER-cased, while stored course data is mixed-case, so a plain `IN` matched nothing.
- `status` — array of `COMPLETED` / `INPROGRESS` / `PENDING` / `DROPOUT`. Applied in SQL (mirrors the displayed-status derivation: raw `aas.status` enum first, then `submitted`/`attempted` fallback for legacy rows) so paginated counts stay correct.
- `CEFR` — filter by assigned CEFR level (communication)
- `aptitude_level` — filter by student aptitude level
- `assessment_intitude_map_id` — sub-map filter
- `consistency.assessment_type` + `consistency.level` — filter by attendance pattern (`highConsistency >= 80%`, `moderateConsistency 60–80%`, `inconsistent < 60%`)
- `searchQuery` — searches name, email, phone

**Pagination is opt-in (`paginate=true`).** Without it the endpoint returns **every** matching row (all status buckets fully populated) — required by callers that bucket the result client-side (institute-react's status tabs) and by the Excel export. With `paginate=true` (admin-react's `CandidateList` via `fetchStudentsByStatus`) the `sent` bucket is `OFFSET/LIMIT`-paginated and `pagination.totalCount` reflects the filtered total. NOTE: pagination gates on `pageLimit` presence, not truthiness — the old `(pageNo && pageLimit)` check wrongly skipped pagination on page 1 (`pageNo=0`) and returned all rows, which surfaced as "Showing 10 of 10" with no pager on a 15-student assessment.

The per-student `status` field ("Completed" / "In Progress" / "Pending" / "Dropout") is always returned, so the admin-react Status **column** populates for every type (previously empty for one-time/role-based).

**Per-student data returned:**
- Basic: name, email, phone, degree, department, specialization, photo
- Dates: sentDate, startDate, endDate, startedDateTime, droppedOffDateTime
  (see [Drop-off timestamp](#drop-off-timestamp-dropped_at-august-2026) — `droppedOffDateTime`
  is an **ISO instant** from `aas.dropped_at`, or absent. `sentDate` is now per-candidate —
  see [Sent date](#sent-date-created_at--invite_sent_at-august-2026) — and, like the other
  dates here, ships as a pre-formatted IST string)
- Status: `scoresCalculated`, `assignedCefr`, `resultingCefr`
- **Type-specific scores:**

| Assessment Type | Score Fields |
|----------------|-------------|
| Communication | Per-section scores (reading/listening/speaking/writing), overall CEFR level, dictation score, sentence completion score |
| Aptitude | `overallPercentage`, `criticalReasoningPercentage`, `quantitativePercentage`, `logicalReasoningPercentage` |
| Behavior | `behaviorProficiencies` (by competency), `behaviorScores`, `overallScore`, `keyStrengths` |
| Role-Based | `mcqScore`, `subjectiveScore`, `videoScore`, `overallScore` |
| Custom | Custom assessment report data |

**Also returns:** `totalCount`, `cefrLevel`, `allowProctoring`, `instituteCampusId`, `sections`, assessment start/end times

**Level rules (since 2026-09-16, DEV+UAT):**
- **Achieved CEFR** (`cefrLevel`, also `getStudentAssessmentScores`) is the level `mapCEFRBasedOnQuestionSetAndScore(setLevel, avgScore)` yields for any scored Communication attempt. It used to be blanked to `"-"` whenever any enabled skill scored 0, which disagreed with the Excel export, the candidate PDF and the TPO dashboard (a candidate with 83% Listening / 15% Writing and 0 Reading/Speaking read `"-"` here and A1 everywhere else). A zero skill lowers the level; it no longer erases it.
- **Aptitude level** (`aptitudeLevel`, level lookups, progression summary) is printed in the product vocabulary — `Beginner / Intermediate / Upper Intermediate / Advanced` — via `helpers/npsScale.friendlyAptitudeLevel`. `Learner` and `Competent` are the **stored** names (`aptitude_topic_progress.level_of_student`); chart buckets and the `aptitude_level` filter keep the stored keys (admin-react maps them on render).

---

### `exportStudentData({ assessmentInstituteMapID, entityType, status, searchQuery, filters, selectedEmails })`

Generates an **Excel (.xlsx) export** of all student data for a given assessment using ExcelJS.
Returns a buffer for download.

**Reflects the on-screen CandidateList filters.** It calls `getAssessmentDetails` **without** `paginate` (so all matching rows are exported, not just the visible page) and forwards `filters` (degree/department/specialization/status, JSON string) + `searchQuery`. `status` selects which bucket to export — the frontends pass `'sent'` (the full list) for non-scheduled types so the export matches the table; status/degree/dept/spec filtering is applied in SQL by `getAssessmentDetails`. (Previously it ignored all filters and exported only the `completed` bucket.)

**Supports:** College and Corporate

**Columns are per assessment type.** A fixed base block (**Roll Number** — college only, Name, Email, Phone, **Degree, Department**, Sent Date, Start Date, End Date, Status, Delivery Status, Delivery Issue) is followed by type-specific score columns, then Proctoring Status when proctoring is enabled. Degree and Department use the same current-course-first values returned by `getAssessmentDetails`, falling back to the education profile and then `"-"`. **Degree and Department are college-only columns.** They were briefly added to corporate workbooks on 2026-09-16, but product asked for them to go (a floated candidate has no course data, so the columns were all `"-"`); **since 2026-09-18 (DEV+UAT, PROD pending) the corporate branch (`entityType === "corporate"`) omits both columns** while college exports are unchanged. The corporate v2 export (`corporate-node /corporates/:id/assessments/v2/:id/candidates/export` → admin-node `POST /assessment/exportStudentData`) shares this code path, which is why the gate lives here and not in corporate-node.

**Mix & Match includes each part's subsection breakdown (DEV + UAT, 2026-10-30; PROD pending).** The workbook keeps `Final Score %` and each `<Part Type> %`, then places that part's subsection columns immediately after its percentage, with headers such as `Aptitude - Critical Reasoning %` and `Communication - Speaking Ability`.

| Part type | Subsection columns |
|---|---|
| Aptitude | Critical Reasoning %, Quantitative %, Logical Reasoning % |
| Communication / Hinglish | Speaking Ability, Reading Ability, Listening Ability, Written Ability |
| Role Based | Selected sections, including Coding when selected; the same `resolveRoleBasedColumns` helper as the standalone export |
| Custom Assessment | One `<section> %` per section found across the exported candidates' reports |
| Behavior | One proficiency-level column per competency found across the exported candidates' reports |
| AI Interview | No subsection columns; retains its summary percentage |

`mixMatchSubsectionColumns(typeName, reports)` in `app/helpers/mixMatchReport.js` reads the already-loaded `student.parts[].report` values. It adds no score queries or recalculation. Missing values and `"-"` become blank cells; a genuine numeric zero remains zero. An unscored part has blank subsection cells. The Communication CEFR pair remains after the part columns. Previously the float skipped the standalone type-column chain and wrote only final/per-part percentages and CEFR, even though the part reports already contained the missing breakdowns. Only `admin-node` changed (`ba36a49` DEV / `92b278b` UAT); no schema change. Regression coverage: `test/mixMatchSubsectionColumns.spec.js`, alongside `test/roleBasedSections.spec.js` and the export POST/filename checks. Live verification matched 11 subsection cells on a four-type DEV float and 34 cells across scored/unscored candidates on a six-type UAT float.

**Proctoring Status is one verdict for the whole assessment** (since 2026-10-19 DEV + UAT, PROD pending): `assessmentIntegrityBand` reads `proctoring_assessment_reports` for a multi-part float, else the worst part's band — it used to take the part finalized last. Reports are still looked up per assignment: `helpers/proctoringVerdict.js` looks the finalised integrity report up by the row's `assessmentAssignedId` (mix-match rows list several under `assessmentAssignedIds`). A single-assessment row's `id` is its **email**, not an assignment id — reading `id` there sent the email to the UUID filter and the column exported blank for every completed student (regressed 2026-09-09, fixed 2026-09-16). The Institute v2 one-time **Export selection** flow passes `selectedEmails`, so its legacy Assessment Results workbook includes these course fields while containing only the checked students.

**Roll Number** (added September 2026, requested by Swadha) **leads the sheet** — it is column A, the identifier a college looks a candidate up by — and carries the student's university roll number from `student.students.uni_roll_no`. The college candidate query selects it as `roll_number` and `getAssessmentDetails` maps it onto each row as `rollNumber`, falling back to `"-"` when the student has none (it is an optional field, so a dash is common). **The column is emitted only when `entityType === "college"`** — corporate candidates have no university roll number, so their export is unchanged and does not carry an always-empty column.

**Session Name and ID were removed (September 2026).** Session Name repeated the assessment's own name on every row and the name is already in the filename; ID was the internal student UUID, which nobody reading the sheet uses. Dropping both left the sheet starting at the identifier that matters. Both the college and corporate exports lost these two columns; only the college export gains a leading Roll Number (corporate has none, so its sheet now starts at Name).

For **Aptitude**, the first type-specific column is **Time Taken** (`mm:ss`), ahead of Overall % / Critical Reasoning % / Quantitative % / Logical Reasoning %. It is read from `assessment.assessment_assigned_students.total_time_taken` — seconds, stamped by `submitAssessment` in student-node *before* score calculation — selected in both the college and corporate candidate queries and carried through each row as `totalTimeTakenSeconds`. Formatted by the shared `_fmtMmSs()` helper, which renders a **blank cell** (not `00:00`) for anyone who never submitted, so an empty cell means "no attempt" rather than "instant attempt". Same format as the `Time Taken` column in the institute schedules workbook (`_scheduleSheetColumns`).

Other types record time on the same column but do not surface it here; only Aptitude has the export column.

---

## Subscription Management

| Function | Purpose |
|----------|--------|
| `getSubscribedInstitutes({ pageNo, pageLimit, searchBy, order, sort, type_name, isSubscribed, isTrial, states, cities })` | Lists institutes with subscriptions. Deduplicated by `institute_id` using GROUP BY (not subscription_id). Returns aggregated tokens: `SUM(tokens_used)`, `SUM(token_limit)`, `MIN(start_date)`, `MAX(end_date)`. Uses `COUNT(DISTINCT institute_id)` for pagination counts. Also returns `institute_campus_id` for frontend navigation |
| `getSubscribedCorporates(...)` | Lists corporates with subscriptions. Deduplicated by `corporate_id` using GROUP BY (same pattern as institutes). Uses `COUNT(DISTINCT corporate_id)` for pagination counts |
| `getSubscriptionRenewalInstitutes(...)` | Lists institutes whose subscriptions are expiring soon |
| `getSubscribedInstitutesStates()` | All distinct states of subscribed institutes (for filter dropdown) |
| `getSubscribedInstitutesCities({ state })` | Cities within a state for subscribed institutes |
| `getSubscribedInstitutesByCity({ city })` | Institute list for a specific city |
| `getSubscribedAssessmentByInstitute({ institute_id })` | Assessments + subscription info for a specific institute |
| `getSubscribedAssessmentByCorporate({ corporate_id })` | Same for corporate |
| `getSubscribedCorporateStates()` | States for subscribed corporates |
| `getSubscribedCorporateCities({ state })` | Cities for subscribed corporates |
| `getSubscribedCorporateCompaniesByCity({ city })` | Corporate companies by city |
| `assignSubscription(entityId, assessmentTypes, entityType, subscriptionType, tokenLimit, durationDays, accessLevel, practiceDegreeSets, roleBasedTokenLimit, tokenLimits, whatsappNotificationEnabled, options)` | Creates or updates a subscription record. Sets per-type `tokenLimit` (via a `tokenLimits` map), `durationDays`, `subscriptionType` (trial/subscribed), `accessLevel`, `practiceDegreeSets`. Trailing `options = { contractStartDate, contractEndDate, unlimitedTypes }` writes the entity's contract window (upsert on the partial unique index) and the per-type `is_unlimited` flags. **Skips the update for any type whose limit/tier/unlimited flag is unchanged**, so editing one type's quota no longer rewrites `start_date`/`end_date` for every other subscribed type — *unless* an explicit contract window was supplied, which always refreshes every row's mirrored dates. `options.removedTypes` deletes the subscription rows for the types named in it (see below). |

### Removing a type from a subscription (DEV + UAT 2026-09-24; PROD pending)

`subscribed_institutes` / `subscribed_corporates` have no `is_active` flag, and the corporate create wizard
(`getSubscribedAssessmentByCorporate`) offers **every type that has a row**, ignoring `end_date` and `token_limit`.
Until this change `assignSubscription` only ever created or updated the ticked types, so unticking a type and saving
left its row behind and the type stayed selectable (Meesho on PROD, 2026-09-23: Communication, row deleted by hand).

- The Assign Subscription form (admin-react) remembers the types that were ticked when the saved subscription loaded
  and sends any the admin unticked as **`removedTypes`**. admin-node deletes exactly those rows in the same
  transaction as the upserts (`app/helpers/subscriptionRemoval.js`), records them — including `tokens_used` — in an
  assessment audit entry (`DELETE`), and returns them as `removed`.
- **Removal is never inferred from what the payload leaves out.** The form pre-ticks from the denormalised
  `corporate.corporates."subscriptionType"` list, which drifts from the real rows (one DEV corporate: 8 rows, 2 in the
  list), so "delete whatever was not sent" would wipe subscriptions the admin never saw. A type listed in both
  `assessmentTypes` and `removedTypes` is kept. Rows missing from the form's list still cannot be removed from the UI.
- A removed type behaves like one never bought: the create wizard hides it, and the assign/attempt quota gates treat
  a missing row as unlimited (pre-existing behaviour).

admin-node `37f4fa0` / UAT `5aebe8f`; admin-react `5f0d3305` / UAT `586766eb`.

---

## Assessment Access Enforcement — contract window + quota

There are **two independent gates**, always evaluated in this order. Both live in
the same helper per service (`app/helpers/assessmentQuota.js` in student-node and
admin-node) and are called at every chokepoint.

### Gate 1 — contract window (`assessment.entity_contracts`)

One row per entity: `entity_type` (`institute` | `corporate`), `entity_id`,
`start_date`, `end_date`, `is_active`. A partial unique index
`entity_contracts_active_entity_idx (entity_type, entity_id) WHERE is_active`
guarantees **one live contract per entity**, so the admin save upserts with
`ON CONFLICT (entity_type, entity_id) WHERE is_active`.

While the window is closed, **everything for that entity is locked** — no
assignment, no scheduling, and no candidate can start *any* assessment type,
**practice included**. This deliberately overrides the per-type quota: an
expired contract blocks even a type with credits left.

**Both bounds are optional and each is enforced only when set:**

| `start_date` | `end_date` | Behaviour |
|---|---|---|
| set | set | locked outside `[start, end]` |
| NULL | set | open until `end`, then locked |
| set | NULL | locked until `start`, then never expires |
| NULL | NULL | no contract gate (identical to having no row) |
| *no row at all* | | no contract gate — the legacy path every pre-existing entity is on |

The `entity_contracts_window_check CHECK (end_date > start_date)` is
**NULL-tolerant**, so it still rejects an inverted window while allowing a
half-open one.

Status codes returned: `SUBSCRIPTION_EXPIRED` and `CONTRACT_NOT_STARTED`
(HTTP **403** at attempt time, **400** at assign time).

**An attempt already `INPROGRESS` is never gated** — a contract that lapses
mid-test lets the candidate finish. Both gates only ever fire on the
`PENDING → INPROGRESS` transition, which is also why a resume is never blocked.

**There is deliberately no backfill.** `subscribed_*` rows carry auto-generated
`now() + 365 days` windows that nothing ever enforced; seeding contracts from
them would instantly lock out every entity whose window had silently lapsed.
An empty `entity_contracts` table is therefore the feature's off switch.

### Gate 2 — per-type token quota

Quota is stored per entity **and per assessment type** in `assessment.subscribed_institutes` / `assessment.subscribed_corporates` (`token_limit`, `tokens_used`, `is_unlimited`). `remaining = max(token_limit - tokens_used, 0)`.

- **No subscription row for a type ⇒ unlimited** (all guards are a no-op).
- **`is_unlimited = true` ⇒ never blocks on credits.** `tokens_used` **still increments**, so usage stays reportable for an unlimited type. This is the only way to express "no cap" while keeping the counter.
- **`token_limit = 0` ⇒ explicitly blocked** (0 remaining), **not** unlimited. (Previously `0` was misread as unlimited — fixed at all three enforcement sites.)
- Only the exhausted type is locked; the entity's other types stay available.

**Consumption is at ATTEMPT time** — the central gate in student-node (`app/helpers/assessmentQuota.js`) decrements when a student starts a one-time or scheduled assessment. **Practice attempts are never counted.** Role_Based one-time broadcast is the bind-time exception (charged when the set is bound).

> **Why this is a shared helper and not Fastify middleware.** The attempt-time
> gate runs *inside* the same transaction as the `PENDING → INPROGRESS` claim and
> holds `SELECT … FOR UPDATE` on the subscription row across check → claim →
> consume. A `preHandler` runs before the handler with no transaction, so two
> simultaneous starts would both pass and both consume, over-spending past the
> limit. The contract half alone could be middleware; the credit half cannot.

### Candidate-facing status

`GET /students/subscription/status/:studentId` (student-node) returns
`{ status, isLocked, message, endDate, daysToExpiry, expiringSoon, reportsLocked, lockedTypes[] }`.
It resolves the student's own institute **plus every corporate that has assigned
them anything**, and a lock on any of them wins. It is deliberately separate from
the assessment list because the banner must still render when that list comes
back **empty** — which is exactly what a closed contract can produce.

Rows from `getActiveAssessments` additionally carry `subscriptionLocked`,
`subscriptionLockCode` and `subscriptionLockReason` for per-card greying.

Copy adapts to the entity: *"Your **institute's** subscription ended … contact
your **placement office**"* vs *"Your **company's** … contact your **recruiter**"*.

Both reader paths **fail open** — a lookup error reports "unlocked" and logs,
because the hard gate is what protects correctness and a failed banner lookup
must never invent a lock the API would not apply.

**Two flags are wired but switched off**, so enabling either is a one-line change:
`LOCK_REPORTS_ON_EXPIRY = false` (reports/scores stay readable after expiry;
already threaded through to `status.reportsLocked`) and
`EXPIRY_WARNING_DAYS = null` (`daysToExpiry` / `expiringSoon` are already
returned; set a number to switch the pre-expiry warning on).

**Assign-time pre-flight guard** — `admin-node/app/helpers/assessmentQuota.js` → `assertAssignQuota` checks the **contract window first** (throwing `SUBSCRIPTION_EXPIRED` / `CONTRACT_NOT_STARTED`, HTTP 400 — this runs even for a zero-size batch, since the contract locks every type regardless of credits), then throws `QUOTA_EXHAUSTED` (HTTP 400, with structured `code / remaining / required / assessmentType`) when `batchSize > remaining`. `is_unlimited` types skip the batch check. It does **not** decrement (the per-student attempt-time cap is the hard limit); it only refuses to over-assign a batch. Wired at every chokepoint, before any rows/jobs are created:
  - `assignAssessment` (all direct types — Aptitude, Communication, Behavior, Custom, …).
  - `assignRoleBasedAssessment` (Role_Based uses its **own** endpoint — it needs its own guard).
  - `addStudentsToExistingAssessment` (`POST /assessment/addStudentsToAssessment`, the edit drawer, the end-date re-assign, and the Roles v2 engine adding later candidates to a stage's existing assessment). Checked on the **de-duplicated** batch before any row or invite (since 2026-12-04: admin-node DEV `38b0966` / UAT `5548d9d`; PROD pending). Before this, a later candidate got a PENDING row and an invite past quota, then hit "quota exhausted" on opening it. The error `code` now survives the rethrow.
  - `AssessmentSetGroupService` (Role_Based async queue, before `createJob`/enqueue).
  - `scheduleAssessment` (schedule creation — rejects immediately instead of failing silently at night).
  - Nightly `AssessmentSchedulerService` (re-checks at trigger time).

**Reading saved quota (prefill on revisit)** — `GET /assessment/getInstituteSubscriptionQuota` returns the stored `token_limit`/`tokens_used`/`isUnlimited` per type **plus the entity's `contract`** (`{ startDate, endDate, isLocked, code, message, daysToExpiry, expiringSoon }`). It takes **either** `institute_id` (campus id is resolved to the parent institute) **or** `corporate_id` (used directly — corporates have no campus). Omit `assessment_type` to get all types (`{ quotas[], contract, totalLimit, totalUsed, totalRemaining, hasUnlimited }`); pass it for a single type. Unlimited rows are **excluded from the totals** — their `token_limit` is inert, so counting it would report a cap that does not exist.

**Frontend** — admin-react `CreateAssessment` catches the 400 and renders a **"Assessment Quota Exhausted"** popup (`Modal.error`) showing Type / Remaining / Required when `error.code === 'QUOTA_EXHAUSTED'`; a generic error popup otherwise.

The Feature Access → institute/corporate screen (`AssignSubscription/index.js`) carries:
- an **optional Contract Period** range picker (antd v4, so **moment** not dayjs) with `allowEmpty={[true, true]}` so a half-open window can be entered, an inline alert when the window being saved is already closed or not yet started, and independent pre-fill of each bound on edit. It renders for **corporates as well as institutes**;
- a per-type **Unlimited** switch that disables the credit input and shows remaining as `∞`. A type only needs a limit when it is *not* marked unlimited.

`assignSubscription` accepts `contractStartDate`, `contractEndDate` and
`unlimitedTypes[]`; **either bound may stand alone**, and omitting both leaves the
saved window untouched. Dates are sent as the full inclusive local day (a contract
ending "16 Aug" stays open all of 16 Aug). Supplied bounds are **mirrored into the
`subscribed_*` rows** so `MetaDashboard` renewals reporting (which reads
`subscribed_*.end_date`) stays truthful; a bound left open falls back to the legacy
`now` / `now + durationDays` there, because those columns are `NOT NULL`.

Student-react greys locked cards (disabled **Locked** button with lock icon,
tooltip and reason line — colour is never the only signal) and shows a banner
fed by the subscription-status endpoint via the `useSubscriptionStatus` hook.

**Selectable types in Feature Access** — Behavior, Communication, Cognitive, Tech_MCQ, Tech_CODING, Aptitude, Role_Based, Custom_Assessment, **AI_Interview** and **AI_Interview_v2** shown as "Complete AI Interview" (corporates since 2026-10-14; institutes too since 2026-11-09, DEV + UAT) — see [ai-interview-v2.md](ai-interview-v2.md); the v1 Create Assessment list hides it (it is configured only in the v2 wizards). The list is declared in **two places that must stay in sync**: the admin-react picker (`AssignSubscription/index.js`, `assessmentTypes` memo) and the **Fastify body schema** `assignSubscriptionSchema.body.properties.assessmentTypes.items.enum` in `admin-node/app/schemas/assessment.js`. Adding a type to the picker alone makes the save fail at the route boundary with `400 FST_ERR_VALIDATION — body/assessmentTypes/<n> must be equal to one of the allowed values`, before the handler ever runs — exactly what happened to AI_Interview (picker updated 2026-08-05, schema enum fixed 2026-08-06, DEV+UAT). **No DB change is involved:** `assessment.assessment_type` is a **table**, not a Postgres enum, it already carries an `AI_Interview` row, and `assignSubscription` resolves types by name with `mode: "insensitive"`, then writes the raw array into `corporate.corporates."subscriptionType"` (jsonb). The schema enum is the only allow-list. `Hinglish` is in the schema enum but deliberately **not** in the picker.

**Corporate assessment creation toggle (DEV + UAT, 2026-09-16)** — Feature Access now includes **Allow assessment creation**, enabled by default for existing and new corporates. `POST /assessment/assignSubscription` accepts the optional boolean `assessmentCreationEnabled`; omission preserves the saved setting and institute saves do not change it. `GET /assessment/featureAccess` returns `ASSESSMENT_CREATION` alongside the WhatsApp flag. The admin form loads the selected corporate's flag, prevents stale responses when changing entities, and blocks saving if access could not be loaded.

Storage reuses `admin.feature_config`: the active `CORPORATE / ASSESSMENT_CREATION_DISABLED` row contains the opted-out corporate IDs in `journey_ids`. The row is created lazily with an atomic upsert on the existing partial unique index; enabling removes that corporate ID. No schema migration or backfill is needed. An absent opt-out means enabled; database errors propagate to the UI access lookup. Reads are uncached.

In **corporate-react-v2**, `/api/me/feature-access` scopes the lookup to the forwarded token's corporate. Disabled corporates lose Create assessment / Float Another Assessment actions, and direct navigation to the wizard displays an access message. This toggle is **UI-only**, per the 2026-09-16 correction: `/api/assessments/mix-match` does not read or enforce it and does not reject submissions because it is disabled. Existing sign-in, subscription and payload checks still apply. Existing assessment viewing remains available. Deploy admin-node before either frontend because both require the new response flag; an older upstream response is treated as unavailable.

**Corporate Manage assessment toggle (DEV + UAT, 2026-09-16)** — Corporate Feature Access also has **Allow assessment management**, default ON and independent of creation access. The optional `assessmentManagementEnabled` boolean on `POST /assessment/assignSubscription` persists the UI setting; omitted values preserve it and institute saves ignore it. The existing `admin.feature_config` store uses a separate `CORPORATE / ASSESSMENT_MANAGEMENT_DISABLED` opt-out row, created lazily, so no schema migration is required. `GET /assessment/featureAccess` exposes `ASSESSMENT_MANAGEMENT`; corporate-react-v2 `/api/me/feature-access` returns `canManageAssessment` alongside `canCreateAssessment`.

OFF hides only the **Manage assessment** gear and prevents its settings drawer from opening on the corporate assessment detail page (including closed-assessment configuration). Lists, results, Share, Add candidates and Reopen remain available. This is **UI-only**: no assessment mutation endpoint enforces the management toggle. The admin form will not save a corporate's settings until both flags load successfully. Deploy admin-node before the two frontends.

**Institute assessment creation toggle (DEV + UAT, 2026-10-08; PROD pending)** — College Feature Access also shows **Allow assessment creation**, **off by default**. It controls the **Create assessment** button in the institute v2 portal (TPO). Storage is opt-in: the active `INSTITUTE / ASSESSMENT_CREATION` row in `admin.feature_config` lists the allowed institute IDs in `journey_ids`, created lazily by the same atomic upsert as the corporate rows. `POST /assessment/assignSubscription` with `entityType: "college"` persists `assessmentCreationEnabled` (omit = keep). `GET /assessment/featureAccess?entityType=institute` returns only `{ ASSESSMENT_CREATION }`; reads are uncached and DB errors propagate. A PluginLive check-in into an institute can create regardless of this flag (see `shared-assessment-creation.md`).

**Known gap — de-selecting a type does not revoke it.** `assignSubscription` only creates/updates rows; it never deletes or expires rows for types the admin un-ticked. Un-ticking a type in Feature Access therefore leaves the `subscribed_institutes`/`subscribed_corporates` row in place and the Create-Assessment picker keeps offering it. Applies to **all** types, not just AI_Interview. A proper fix has to **expire** rather than delete, so `tokens_used` survives.

**Scheduler quota-exhausted alerts** — when the nightly scheduler hits an exhausted quota it emails the schedule creator **plus** all active rows in `assessment.quota_alert_recipients` (`email`, `is_active`) — editable in DB, no code deploy needed. The loader never throws (returns `[]` on error) so alerting can't break a run.

**Daily credits / contract warning email** (admin-node `app/service/QuotaContractAlertService.js`, cron `quota_contract_alert`, 09:00 IST, toggle in Question Manager → Manage Cron). One summary email to the active `assessment.quota_alert_recipients` (internal list only):
- **Credits** — each limited, non-unlimited `subscribed_institutes` / `subscribed_corporates` row at **50%**, **10%** and **0%** left (only the lowest mark if usage jumps past several). Corporate rows outside their start/end window are skipped.
- **Ending** — `entity_contracts.end_date` (locks everything) and `subscribed_corporates.end_date` (locks that type in Roles v2, corporate-node `evaluation/subscribedStages.js`) **2 days** and **1 day** before, in IST calendar days. `subscribed_institutes.end_date` is not checked because nothing enforces it.
- Each warning is sent once: `assessment.quota_alert_log` unique `(alert_kind, ref_id, tier, period_key)`. The period key holds the limit + end date (credits) or the end date (ending), so a top-up or renewal re-arms the warnings. A failed send deletes its claims, so the next day retries. No email when nothing is due.
- Dry run (no claim, no mail): `docker exec admin node -e 'require("./app/service/QuotaContractAlertService").sweep({dryRun:true}).then(r=>console.log(r.alerts.length))'`.
- DB script: DB-Scripts `Assessment Subscription Quota/20261221T102741Z__quota_contract_alert_log.sql`. **State 2026-12-21:** UAT live + job ON; DEV table only (code not merged to Development, job off); PROD not done.

---

## Geographic Filters (for Admin UI Dropdowns)

| Function | Purpose |
|----------|--------|
| `getAllInstituteStates()` | All states with active institutes |
| `getAllInstituteCities({ state })` | Cities in a given state |
| `getAllInstitutesByCity({ city })` | Institutes in a city |
| `getCorporateStates()` | All corporate states |
| `getCorporateCities({ state })` | Cities with corporates |
| `getCorporateCompaniesByCity({ city })` | Corporates in a city |

---

## Assessment Assignment

All assignment functions follow the same pattern:
1. Validate inputs
2. Resolve student data (fetch existing / create new)
3. Create `assessmentInstituteMap` or `assessmentCorporateMap`
4. Create `assessmentSet` + question mapping
5. Create `assessmentAssignedStudent` records
6. Send invitation emails via `StudentService`

### Drop-off timestamp (`dropped_at`, August 2026)

`assessment.assessment_assigned_students.dropped_at` (`TIMESTAMPTZ`, nullable) is the
instant an assignment was flipped to `status='DROPOUT'`. It is the source of the admin
dashboard's **"ASSMT. DROPPED OFF DATE & TIME"** column.

**What it replaced.** Nothing recorded the drop-off moment, so `getAssessmentDetails`
aliased the assessment window's deadline — `aim.end_time` / `acm.end_time AS dropped_at` —
into `droppedOffDateTime`. Every dropped-off candidate on an assessment therefore showed the
**same value, routinely weeks in the future** (invite sent 04 Aug, "dropped off"
02 Sep 11:59 PM). There was no other truth to read: the table has only
`assessment_started_at` / `submitted_at`, `audit_id` is NULL on these rows, and
`candidate_journey_events` records only `assessment_opened`.

**Who writes it** (student-node, all three paths that create a `DROPOUT`):
- `app/handlers/assessmentHandler.js` — reload of a live non-diagnosis attempt.
- `app/handlers/aiInterviewHandler.js` — restart of an already-started AI Interview
  (raw SQL: `SET status = 'DROPOUT', dropped_at = NOW()`).
- `script/updateDropoutStatusCron.js` — the per-minute sweep of attempts past their own
  `expires_at` (sitting duration + 5 min grace, see [attempt-expiry.md](attempt-expiry.md);
  was a flat 60 / 22 min until 2026-09-29). Here it is **detection time**, not the last keystroke.
  **A Mix & Match part is exempt from those per-part timers** and is swept as part of one
  sitting instead — see [Drop-off is a property of the sitting](mix-match-candidate-journey.md#drop-off-is-a-property-of-the-sitting-not-of-a-part-2026-08-20).

**Who clears it:** the cron's diagnosis reset (`is_diagnosis`, expired → PENDING) and admin-node's resend-invites
reset (`droppedAt: null` alongside `status: 'PENDING'`), so the timestamp never outlives the
status it describes.

**Two clocks, do not mix them.** `dropped_at` is a **genuine UTC instant**, unlike
`start_time`/`end_time` which store IST wall-clock in a UTC column (next section). The
admin-node container runs in UTC, so `moment().format()` on a real instant prints **IST minus
5:30** — which is why admin-node ships `dropped_at` to the browser as **ISO**
(`app/helpers/candidateTimestamps.js` → `toInstantIso`) and admin-react's
`formatEventDateOnly` renders it in the viewer's zone.

**No backfill.** Rows that dropped out before 2026-08-05 have `dropped_at IS NULL` and
admin-react renders `-`. There is no trustworthy historical source, and inventing one would
re-create the class of bug this removed. Applied DEV + UAT 2026-08-05; **PROD pending**
(`DB-Scripts/Assessment Dropout Timestamp/20260805T120510Z__assessment_assigned_students_dropped_at.sql`).

As of 2026-08-31, `startedDateTime` is rendered with
`moment(...).tz("Asia/Kolkata")`, so genuine UTC event instants display in IST in the admin
table and its export. The **corporate** query still sources this cell from
`aas.submitted_at` (aliased `attempted_at`), so for completed corporate rows it describes
submission rather than assessment start; the college path uses `assessment_started_at`.

### Sent date (`created_at` / `invite_sent_at`, August 2026)

`assessment.assessment_assigned_students.created_at` (`TIMESTAMPTZ`, DB-defaulted `now()`)
and `.invite_sent_at` (`TIMESTAMPTZ`, nullable) are the source of the admin dashboard's
**"ASSESSMENT SENT DATE"** column. Both are per-assignment.

**What it replaced.** `getAssessmentDetails` derived `sentDate` from the assessment's own
`start_time` (`aim.start_time` / `acm.start_time`) — a property of the **map**, shared by
every candidate under it. `addStudentsToExistingAssessment` (see above) maps new students
onto that same `assessment_institute_map_id` / `assessment_corporate_map_id`, so a student
added weeks after the assessment was created still showed the original window start as
their send date. The same field was independently re-derived two more ways in student-node's
`TpoDashBoard.js`: the college-list branch read `assessmentData.createdAt`, a field the model
never had (always `undefined`), and the corporate-list branch fell back to
`startedAt || submittedAt`.

**Who writes `created_at`:** nobody in application code — it is a DB column default, so
every one of the ~19 `assessment_assigned_students` insert sites in admin-node (bulk
`createMany`, single `create`, the raw `INSERT` in `aiInterviewHandler.js`, and the
assignment queue worker) gets it for free.

**Who writes `invite_sent_at`:** `admin-node/app/service/TrackingService.js`
`recordEmailEvent()` — the single chokepoint every invite dispatch already passes through,
for both the email and WhatsApp channels. Stamped only when `category === 'assessment_invite'`
and the send was accepted/delivered; guarded on `invite_sent_at IS NULL` so a reminder or a
re-invite never moves the original date.

**Read order** (`candidateTimestamps.js` → `resolveSentDate`, mirrored in student-node's
`candidateSentDate.js` for the TPO dashboard): `invite_sent_at`, then `created_at`, then the
map's `start_time` — so every row from before this shipped renders exactly as it did before.

**Two clocks, do not mix them** — same convention as `dropped_at` above: `created_at` /
`invite_sent_at` are genuine UTC instants (converted to the IST calendar date for display),
while `start_time` stores IST wall-clock in a UTC column (next section) and is still read
with `moment.utc`.

**Backfill.** Populated only from `email_events` (`category='assessment_invite'`,
`status IN ('accepted','delivered')`) — exact evidence a send happened. Deliberately not
guessed from `assessment_started_at`: for the common case (added at creation, attempted
mid-window) that would replace a correct window-start date with the attempt date, a
regression on far more rows than it would fix. Rows with no `email_events` match stay NULL
and keep rendering the map `start_time`. Applied DEV + UAT 2026-08-06 (10 of 27,489 rows on
DEV, 35 of 20,196 on UAT); **PROD pending**
(`DB-Scripts/Assessment Sent Date Per Candidate/20260806T095536Z__assignment_sent_date_per_candidate.sql`).

### Timezone convention for `start_time` / `end_time` (IST)

The admin picks start/end **date + time in IST**. `assessment_institute_map` and
`assessment_corporate_map` store `start_time` / `end_time` as `timestamptz`, but the
platform does **not** store the true IST instant. The stored convention is
**"IST wall-clock numbers written as UTC"** — e.g. an admin choosing `18:00` is stored
as `…T18:00:00Z`, not `…T18:00:00+05:30`.

This is intentional and **must stay consistent on both sides**:
- **Write** — every assignment path builds the Date with a trailing `Z`
  (`new Date(\`${date}T${time}:00Z\`)`). This applies to all assign flows
  (Communication, Aptitude, Hinglish, Behavior, Role-based, Custom, AI_Interview,
  diagnosis) and to the edit-end-date paths (`updateEditableAssessmentDetails` and the
  schedule-row `updateAssessmentEndDate`, `PUT /assessment/schedule/assessment-enddate`).
  As of June 2026 the edit path **honors an exact end time**: it parses an optional
  `hh:mm[:ss]` component from the incoming `endTime`/`newEndDate` and stores `…T${time}Z`;
  date-only callers still default to end-of-day (`…T23:59:59Z`), so older/other callers are
  unaffected. `updateAssessmentEndDate` got this same treatment in July 2026
  (`hotfix/assessment-tz-sync`) — it previously did `new Date(newEndDate).setHours(23,59,59)`
  in **server-local (IST)**, re-introducing the ~5.5h-early bug for edited schedule runs.
- **Read** — `student-node` `getActiveAssessments` computes `now` via `getNowForDB()`
  = `new Date() + 5.5h`, then compares `startTime <= now` / `endTime >= now`. The +5.5h
  cancels the wall-clock-as-UTC storage, so an assessment opens/closes at the selected
  **IST** time. `institute-node` mirrors this: `StudentListInfo.getschedulesInfo` **and**
  (as of July 2026) `getCorporateAssessmentsInfo` add `+5.5h` (`330 min`) before computing
  Ongoing/Upcoming/Expired status; the admin-node back-assign window
  (`assignStudentsToActiveScheduleAssessments`) also adds +5.5h to its `now+24h` cutoff.
  The hard question-fetch/start boundary (`getAssessmentQuestions`) independently loads the
  assigned row's map and converts both stored bounds to real instants by subtracting 5.5h.
  It returns HTTP 410 / `ASSESSMENT_WINDOW_CLOSED` outside the window, so a stale dashboard
  tab or direct request cannot start late. Practice assessments remain exempt.
- **Invite short links** — `InviteShortLinkService.computeLinkExpiry` converts the stored
  `end_time` to the real IST instant (subtract 5.5h) before persisting `expiresAt`. Link
  resolution and its scoped JWT clamp therefore stop at the same deadline instead of 5.5h
  late. The fallback TTL is used only when the map has no valid deadline.
- **Legacy candidate UI (v1)** — `Assessment-React` renders deadline digits with
  `moment.utc(... [IST])` and subtracts 5.5h for countdown arithmetic. This is display and
  guidance only; the student-node hard boundary above is authoritative.

**Gotcha (Communication/Behavior/Hinglish fixed June 2026; Aptitude/Role_Based/AI_Interview
fixed July 2026):** these assign helpers previously built the Date with `+05:30` /
local-time `new Date(y, mo, …)` (true IST instant). Because the reader still added +5.5h,
those assessments **opened and expired ~5.5h early in IST**. The June fix only reached
Communication/Behavior/Hinglish (which share a `formatDateTime(date,time)` `:00Z` helper);
**Aptitude, Role_Based and AI_Interview had no such helper and stayed buggy** — this caused
PROD incidents (Christ University Aptitude, 29 Jun & 6 Jul 2026, expiring at 6:29 PM instead
of 11:59 PM IST). The July 2026 `hotfix/assessment-tz-sync` routed Aptitude (sync+async),
Role_Based (`script/generateRoleBasedQuestions.js`) and AI_Interview (sync+async) through
the same `:00Z` helper. Fix: store as `Z` so all writes match the read-side offset. No
DB/schema change. Rows created *before* the fix remain stored as true-instant and stay ~5.5h
early until re-created — editing the assessment's end date, or `UPDATE … SET end_time =
end_time + interval '5 hours 30 minutes'`, re-writes it under the correct convention.

> Note: this is a fragile "store-as-UTC + read-side +5.5h" convention that assumes the Node
> containers run in UTC and that every reader applies the +5.5h. The durable fix is
> true-instant storage everywhere + a one-time data backfill (deferred — would require a DB
> migration).

### Assessment invite/reminder email date format (July 2026)

The assessment **invite** email (`assessmentStudentCorporate2` in
`user-management-node` `src/utils/emailTemplates/inviteStudent.js`) and the
**reminder** email (`assessmentRemainder.js`) render the `Start Date` / `End Date`
lines. Upstream callers (admin-node broadcast handler, `customAssessment`, the
assignment worker, direct `req.body`) each formatted these differently
(`toLocaleDateString()`, `DD MMM YYYY, hh:mm A`, ISO, …), so the emails were
inconsistent. A shared helper `emailTemplates/formatMailDate.js` now normalizes any
of those shapes — parsed as **UTC** (`moment.utc`) so the wall-clock digits show
verbatim — into **`Do MMMM, YYYY`** (e.g. `7th July, 2026`). Both templates call
`formatMailDate(start_date)` / `formatMailDate(end_date)` at the interpolation point
(single choke point, caller-agnostic). Non-date strings ("No end date",
"Available now") and unparseable values pass through unchanged.

### `assignCommunicationAssessment(create, entityId, name, instructions, assessmentType, startTime, endTime, startDate, endDate, bulkUploadData, email, assessmentDomain, entityType, allowProctoring, cefrLevel, isOneTime)`

- Selects from pool of available question sets matching `cefrLevel` and `assessmentDomain`
- Tracks set assignment per student to avoid repeating sets (`trackSetAssignment`)
- Gets available fresh sets for each student (`getAvailableSets`)
- Handles both Institute and Corporate entity types
- `isOneTime = true` → no schedule linkage
- Creates/updates students that don't exist

### `assignAptitudeAssessment(create, entityId, name, instructions, assessmentType, startTime, endTime, startDate, endDate, assessmentDomain, bulkUploadData, email, entityType, allowProctoring, aptitudeType, aptitudeSubtopics, difficultyLevel, difficultySettings, allowNegativeMarking, isOneTime)`

- Selects questions per subtopic + difficulty from pool
- Supports "pegging" (same student always gets same question set) via `global.peggingMaps`
- Creates main assessment + optionally two diagnosis assessments
- Runs student creation with concurrency control (`runWithConcurrency`)

### `selectAptitudeQuestionsForAssessment(aptitudeTypes, subtopics, difficultySettings, studentEmails, isPegging, excludeQuestionIds)`

- Core question selection logic for aptitude
- Selects only **unassigned** fresh questions per subtopic per difficulty
- Supports pegging: if `isPegging = true`, reuses previously assigned questions for the same student
- Excludes already-used `questionIds`

### `assignBehaviorAssessment(create, entityId, name, instructions, assessmentType, startTime, endTime, startDate, endDate, assessmentDomain, bulkUploadData, email, entityType)`

- Standard behavior assessment assignment
- No question generation required — uses existing behavior question bank

### `assignRoleBasedAssessment(create, entityId, name, instructions, assessmentType, startTime, endTime, startDate, endDate, assessmentDomain, bulkUploadData, email, entityType, allowProctoring, roleName, skills, seniority, jobDescription, industry_domain, generatedQuestions)`

- If `generatedQuestions` is null, calls `generateRoleBasedQuestions()` first
- Delegates to `createRoleBasedAssessment()` in `script/generateRoleBasedQuestions.js`

### `addStudentsToExistingAssessment({ assessmentInstituteMapId, assessmentCorporateMapId, scheduleId, bulkUploadData, entityType, email })`

Adds new students to an **already-live** assessment. Accepts `assessmentInstituteMapId` (one-time), `assessmentCorporateMapId` (corporate), or `scheduleId` (scheduled). At least one is required.

**Two flows based on `is_one_time`:**

#### One-Time Flow (`_addStudentsToOneTimeAssessment`)
1. Gets `assessmentSetId` from existing assigned students
2. Creates/resolves student records in batches of 10 (via `runWithConcurrency`)
3. **`degreeStreamMap` requirement:** student-node's `POST /students` API requires `degreeStreamMap: { degreeId, streamId }` as a **separate top-level body field** (not just inside `currentCourse`). The validation at `common.js:471-528` checks `req.body.degreeStreamMap?.degreeId && req.body.degreeStreamMap?.streamId` and returns 400 if both are missing. The `_addStudentsToOneTimeAssessment` method resolves degree/stream IDs with case-insensitive property access (handles both `DegreeId`/`degreeId` patterns from bulk upload data) and sets `userData.degreeStreamMap` before calling `StudentService.createPublicStudent()`.
4. Batch inserts `assessmentAssignedStudent` records using `createMany({ skipDuplicates: true })`
5. Sends reminder emails (non-critical — failures logged but don't fail the operation)

#### Scheduled Flow (`_addStudentsToScheduledAssessment`)
1. **Duplicate check** — batch raw SQL query checks if students already exist in any non-one-time assessment of the same type
2. **Diagnosis first (atomic)** — sends diagnosis via `_sendDiagnosisForSchedule()` BEFORE any writes. If diagnosis fails, nothing is written (natural atomicity via ordering)
3. **Student list update** — appends new students to `student_lists.students_data` JSON
4. **Active map assignment** — calls `assignStudentsToActiveScheduleAssessments()` to assign students to previously triggered assessment maps with >24 hours remaining before expiry. This step is non-critical (failures logged, don't roll back student list update)

#### Existing students are linked to the institute's campus (2026-09-28; DEV + UAT, PROD pending)

The **last step of both flows (college only)** is `linkUnlinkedStudentsToCampus` (`app/helpers/linkStudentCampus.js`). A student whose email already exists is assigned as an "existing student". Before this fix their profile was never touched, so a student first created by a corporate or manual send kept `students.institute_campus_id` NULL/`''` and no `current_course.ended_on`. Admin's passing-year views (`getschedulesInfo`, which joins the student's campus) therefore never counted them, while institute v2 did. PROD Swadha had two such students, Irfan and Lakshmi; their data was fixed by hand the same day.

What the step does now:
- **Campus:** set to the institute's campus, and `institute_campus_name` to that campus's name, only when the campus is empty. Students already on another campus are never moved. `source = 'TALLY_FORM'` students are never linked; student-node keeps those unlinked on purpose.
- **End date:** `current_course.ended_on` is filled from the add's `passingYear`, using the same encoding as the create path (`moment(year,'YYYY').format('x')`), only when it is empty. This also applies to a student who is already on this campus.
- **Why it runs last:** for an account still marked corporate in user-management, the reminder (`sendAssessmentReminder`) converts it to a student through student-node `updateStudent`. That call rewrites `current_course` without an end date. When the link step ran first, the passing year was wiped (seen on UAT). The conversion also sets the campus id but not `institute_campus_name`.
- **Failure handling:** errors are logged and don't block the add, the same as the invite send.
- **Still open:** `getAssessmentAssignedParticipants`, used by create and by the scheduler cron, has the same gap. Its existing-participant lookup only matches `ss.institute_campus_id = campusId`.
- **Commits:** admin-node `9282ec1` + `77d2394` (Development), `31c1bfd` + `5d05361` (UAT).

### `assignStudentsToActiveScheduleAssessments({ scheduleId, newStudentsData, assessmentTypeRecord })`

Assigns newly added students to **already-triggered** assessment maps for a schedule. Called automatically after adding students to a scheduled assessment.

- Fetches all `assessmentInstituteMap` records for the schedule where `endTime > now + 24 hours`
- Per map: filters out already-assigned students, gets `assessmentSetId` from existing assignments
- Batch inserts with `createMany({ skipDuplicates: true })`
- Returns `{ assignedCount, mapCount }`

**24-hour filter rationale:** Assessments expiring within 24 hours are too close to deadline for new students to meaningfully participate.

### Frontend: Add Candidate Button

The "Add Candidate" button appears in the **ACTIONS column** of the main assessment table (`UnifiedAssessmentTable/index.js`), NOT in expanded schedule rows.

- Clicking opens `EnhancedBulkUploadDrawer` (reused from create assessment, `mode = 'addCandidate'`)
- Supports manual entry and Excel upload
- Calls `POST /assessment/addStudentsToAssessment`
- Frontend integration in `InstituteAssessmentDashboard.js`

**Three assessment routing paths (institute side):**
- **Standalone/One-time** (`isStandalone || isOneTime || assessmentInstituteMapId`): Passes `assessmentInstituteMapId` in payload
- **Scheduled** (`scheduleId`): Passes `scheduleId` in payload
- **Corporate**: Always passes `assessmentCorporateMapId` directly

The Add Candidate button in `UnifiedAssessmentTable` detects standalone/one-time records and passes `assessmentInstituteMapId` (not `scheduleId`) to the parent's `onAddCandidate` handler.

Supports: Communication, Aptitude, Behavior, Role_Based

### Adding candidates warns how long is left, and offers to extend (2026-08-27)

Adding a candidate to an assessment that is nearly over handed them a window
measured in hours, and nothing in the drawer said so. The Add Candidate drawer
now opens with a band stating when the assessment closes, plus an **Extend end
date** control:

**Validity display (fixed on DEV + UAT 2026-09-10).** For a future one-time
assessment, candidate validity is the inclusive calendar window from the
assessment start date through its end date, not the countdown from today to
the end date. Each Add Candidate caller passes both dates into the shared
drawer. Thus a Saturday-through-Monday assessment displays **3 days of
validity**, even when Monday is four calendar days away at the time the drawer
is opened. If the assessment has already started, the count begins today; the
end date remains inclusive. The closing-date warning tone still uses the true
countdown so an imminent deadline is not understated.

| Days left | Tone | Copy |
|---|---|---|
| already closed | error | "This assessment closed on 20 Aug 2026." |
| 0 | error | "closes today" |
| 1 | warning | "closes tomorrow" |
| 2–7 | warning | "closes in N days" |
| 8+ | info | "closes in N days" |

**It is a gate, not a notice** (2026-08-27). Until the admin either extends the
end date or presses **Keep this date**, the drawer body is blurred and the
footer action is disabled — otherwise they pick candidates first and discover
the deadline afterwards, which is the problem this exists to solve. Extending
counts as settling it (nobody confirms the same date twice). Once settled the
band collapses to one line with a **Change end date** link, so confirming too
fast does not mean reopening the drawer.

The blur is decoration: the subtree also carries **`inert`**, which is what
actually removes it from pointer events, tab order and the accessibility tree.
The CSS (`filter: blur`, `opacity`, `pointer-events: none` under
`[data-gated='true']`) is the fallback for browsers without `inert`, where it
would otherwise still be reachable by keyboard. **React 18 only forwards
`inert` as a string** — passing a boolean drops it as an unknown attribute — so
it is spread in as `{...(gated ? { inert: '' } : {})}`.

Gating applies whenever there IS an end date, including comfortable ones: the
deadline is a decision made once per add, not a warning that only fires when it
is nearly too late. No end date means no gate, so the create flow and scheduled
rows are untouched.

**Extending moves the assessment's OWN end date**, so everyone already on it
moves too — the control says so before confirming. This was a deliberate
reversal: a first attempt gave the late joiner a *private* deadline
(`assessment_assigned_students.end_time_override`), which is invisible on every
assessment-level screen (the dates column, reports, at-risk bands), so the
assessment and the candidate disagreed about when it closed. That approach was
reverted in full — code and columns — see
`DB-Scripts/Corporate Per Candidate Validity/*__revert_corporate_per_candidate_validity.sql`.

**Current corporate v2 behavior (DEV + UAT, 2026-09-09).** Candidate validity
has returned with a different data model: one positive
`assessment_validity_days` value is stored on `assessment.mix_match_groups`,
not as a private deadline on each assignment. For each candidate the effective
deadline is calculated as
`min(overall assessment end, max(assessment start, candidate added time) + validity days)`.
Candidates added after creation therefore receive their full configured window
from the date they are added, unless the assessment's overall end date arrives
first. Historical groups with a NULL value retain the overall-window behavior.
Corporate v2 requires its visible validity input and sends exactly what the
recruiter entered; it has no hidden payload fallback. The duplicated stale
Admin v2 creation view still defaults a missing value to 3 days so it cannot
fail the float with `assessmentValidityDays must be a positive integer`.
Explicitly supplied invalid values are rejected. Manage Assessment reads and updates it,
invite/short-link expiry uses it, and student-node enforces it at both standard
assessment and AI Interview start boundaries. Migration:
`DB-Scripts/Mix Match Assessment/20260909T085036Z__candidate_validity_days.sql`
(DEV + UAT applied; PROD pending).

**Where it shows.** `POST /assessment/addStudentsToAssessment` has **four**
callers in admin-react and the gate is wired into three of them — every one that
opens the drawer with `mode="addCandidate"`:

| Caller | Screen |
|---|---|
| `Assessment/index.js` | the global **Assessments** page (Active College / Corporate Assessment card) |
| `ActiveCorporateList/CorporateAssessmentDashboard.js` | a company's assessment dashboard |
| `ActiveCollegeList/InstituteAssessmentDashboard.js` | a campus's assessment dashboard |
| `AssessmentDetails/index.js` | **not gated** — opens the drawer in the default `create` mode, a different add-students flow |

Corporate rows always carry it. A **scheduled** college row is one generated RUN
of a schedule — its dates come from the schedule's frequency and validity and the
next run would overwrite anything set here — so no end date is passed and the
band does not render. Its end date is edited on the schedule itself (Edit
Schedule).

**The "is this scheduled?" signal differs per table, which is easy to get wrong:**

- `UnifiedAssessmentTable` (college dashboard) → gate on **`isOneTime ||
  isStandalone`**, *not* on absence of `scheduleId`. It spreads `...record` into
  the standalone branch, so a genuine one-time row can still carry a
  `scheduleId` and would be wrongly skipped.
- `ActiveAssessmentTable` (global Assessments page) → **`scheduleId` is
  trustworthy**; `handleActiveAddCandidate` already branches on it to raise the
  scheduled-assessment confirm dialog.

Each caller passes the **same map id the add itself posts**, so the date the
admin settles is the one the candidates land on. Each also passes an
`onEndDateUpdated` refetch — extending rewrites the row's dates, and the global
page shares one `refreshActiveAssessments()` between the post-add refresh and
the extend action so a stale end date is never left on the row behind the
drawer.

**Backend.** The gate reuses the standard Edit Assessment contract:
`PUT /assessment/details` with `{ mapId, mapType, endTime }`. This works for
both institute and corporate maps and keeps the Add Candidate action aligned
with the action-column editor. Do not call the legacy
`POST /assessment/updateAssessmentEndDate` route from this UI: it is not
available in every deployed admin-node environment and caused the gate to fail
with a route-not-found error. The picker sends the same full wall-clock
date-and-time value as `EditAssessmentDrawer`.

**Timezone.** The day count is built in the IST-wall-clock-as-UTC frame these
end dates are stored in. Local midnight puts it a day out for every admin west
of IST, and for IST itself after 18:30 UTC. Date-only payloads default to
`23:59:59` in that same frame. Covered in
`admin-react/src/modules/Assessment/Partials/CreateAssessment/Drawers/assessmentEndDateNotice.test.js`
(plain-node, no runner: `node <path>`).

**Completed scheduled runs use the standard assessment editor** (2026-08-31).
The pencil beside an Ongoing, Completed or Expired child run in
`UnifiedAssessmentTable/ExpandableContent` opens `EditAssessmentDrawer` for
that run's `assessmentInstituteMapId`. It therefore reads and writes through
`GET/PUT /assessment/details`, including the same end-date-and-time picker and
validation as the normal **Edit Assessment** action. Do not restore the former
inline popover or its separate `PUT /assessment/schedule/assessment-enddate`
call; that duplicate path was the source of completed-run update errors.

---

## Question Generation (Admin-Triggered)

| Function | Purpose |
|----------|--------|
| `generateCommunicationQuestions(cefrLevel, assessmentDomain)` | Triggers `AssessmentSetGenerator` to generate a new communication question set for a given CEFR level |
| `generateAptitudeQuestions({ aptitudeType, aptitudeSubtopics, difficultySettings })` | Calls FastAPI to generate new aptitude questions for given types/subtopics/difficulties |
| `generateRoleBasedQuestions({ jobRole, skills, seniority, jobDescription, industry_domain })` | Calls FastAPI to generate role-based assessment questions. Returns the full question data structure |

---

## Student Communication

### Send and assignment API authentication (DEV + UAT, 2026-09-25)

The admin-node routes that create, schedule, assign, or send assessment communication now require a valid JWT (`isPrivate: true`): `sendReminders`, `resendInvites`, `assignSubscription`, the create/update schedule routes, `schedule/assessment-enddate`, `assignRoleBasedAssessment`, `initiateRoleBasedGeneration`, `setGroup/:groupId/assignStudents`, and `assignCustomAssessment`. The token middleware accepts both the legacy raw JWT and standard `Bearer <token>` authorization header formats.

Corporate v2 reminder requests still validate corporate ownership locally, then forward the caller's `Authorization` header when proxying admin-node's `sendReminders`. `assign-practice-assessment` remains intentionally public because Assessment-React invokes it without an authenticated admin session.

| Function | Purpose |
|----------|--------|
| `sendRemindersToStudents(assessmentInstituteMapID, entityType, selectedStudents, bulkUploadData, instituteId)` | Sends reminder emails to unattempted students. Accepts specific student emails or bulk data. Normalizes emails before sending |
| `resendInvitesToStudents(assessmentInstituteMapID, entityType, selectedStudents)` | Re-triggers the invitation email and resets the attempt (clears answers/scores, status back to `PENDING`). With an explicit `selectedStudents` (emails) it reaches candidates in **any** status — pending, in progress, dropped off or completed (completed candidates lose their scores); with no selection it resends to dropped-off candidates only (since 2026-09-30; before that it was drop-offs only in both cases). Also hands out a **different assessment set** — but only for question-bank types (Aptitude, Communication, Hinglish, Behavior). `CONFIG_BOUND_SET_TYPES` (AI_Interview, Role_Based, Custom_Assessment) keep their assigned set, because for those the set carries the campaign config (job role, language) — see `Assessment/ai-interview.md` |
| `sendRoleBasedAssessmentEmails(assessmentId, entityType, selectedStudents, bulkUploadData, instituteId)` | Sends role-based specific invitation emails |

---

## Student List Management (CRUD)

Admins can save reusable candidate lists ("Save as List" in the bulk-upload
drawer), referenced by schedules and reusable from "Select from Existing Lists".

**Scoping — a list belongs to an entity, college or corporate.**
`assessment.student_lists` carries both `institute_campus_id` and `corporate_id`
plus `entity_type`. `_resolveStudentListScope({ entityType, entityId, instituteCampusId })`
picks the column: `corporate_id` when `entityType === 'corporate'`, otherwise
`institute_campus_id`. This is the same convention `AssessmentSetGroupService`
uses for role-based set groups, so both writers agree. `entityId` is the
**selected entity's id** (institute id for college, corporate id for corporate) —
not the campus id. Callers may still send the legacy `instituteCampusId` field;
it is treated as a college-scoped `entityId`.

| Function | Purpose |
|----------|--------|
| `saveStudentList({ entityType, entityId, listName, studentsData, createdBy })` | Creates a new saved list, scoped to the institute or the company |
| `getStudentLists({ entityType, entityId, searchQuery })` | Returns the lists for that entity (with search) |
| `updateStudentList({ listId, instituteCampusId, listName, studentsData, updatedBy })` | Updates name and/or student data of an existing list |
| `deleteStudentList({ listId, instituteCampusId })` | Deletes a student list |

Notes / gotchas:
- The persisted student keeps `countryCode` + `phone`. Dropping them silently
  downgrades a reused list's candidates to an **email-only OTP** invite (see the
  `pickPhone` note in `Assessment.js`).
- There is **no unique index** on (scope, `list_name`); duplicates are rejected
  by an explicit lookup returning **409**, not by a constraint violation.
- `deleteStudentList` and `updateStudentList` have **no caller in any frontend**
  and are known-broken (`deleteStudentList` references an undefined `tx`/`listName`
  and has inverted 409/404 logic; `updateStudentList` writes a non-existent
  `updatedBy` column). Fix before wiring either to the UI.

---

## Practice Assessment Management

### Institute practice access (DEV + UAT, 2026-10-01)

Feature Access grants practice automatically for Communication and Aptitude
when that type is marked **Unlimited** for the institute. The separate practice
switches and qualification pickers have been removed. Access applies to all
students of that institute regardless of degree; limited-credit types and
missing subscription rows stay locked. Completing two regular assessments
no longer unlocks practice.

Assessment-React reads per-type access from student-node
`GET /students/practice-access/:studentId`, using
`assessment.subscribed_institutes.is_unlimited` and the institute contract
window. A closed contract still blocks practice. The locked page directs
students to their placement office.

admin-node also checks institute ownership, the Unlimited flag, and the
contract before `assign-practice-assessment` creates an attempt. Disabled
practice returns HTTP 403 with `PRACTICE_NOT_ENABLED`; closed contracts return
the corresponding contract error. Legacy `practiceDegreeSets` settings do
not control this flow. No schema migration is required.

student-node rechecks access when a saved **PENDING** practice attempt starts,
inside the start transaction. Practice maps use the synthetic corporate owner
`PRACTICE`, so this check resolves the assigned student's current institute
from their email instead of checking that synthetic owner. The institute must
still have the attempt's Communication/Aptitude type marked Unlimited and its
contract window must be open. Removing Unlimited, removing the subscription,
or closing the contract therefore blocks previously assigned attempts too.
The subscription row is locked until the start claim commits. Practice starts
consume no credits; attempts already INPROGRESS may resume and finish after
access is revoked or the contract expires.


| Function | Purpose |
|----------|--------|
| `savePracticeAccess(practiceData)` | Grants a student practice access (sets allowed assessment types and degree sets) |
| `assignPracticeAssessment(studentEmail, assessmentType, cefrLevel, selectedTopics, entityType)` | Routes to Communication or Aptitude practice assignment |
| `assignPracticeAssessmentCommunication(studentEmail, cefrLevel, entityType)` | Assigns a communication practice session using a fresh unassigned set matched to the student's CEFR level |
| `assignPracticeAssessmentAptitude(studentEmail, selectedTopics, entityType)` | Selects questions from `selectQuestionsForPractice()` based on student's weak topics |
| `selectQuestionsForPractice(subSectionIds, studentEmail)` | Picks fresh unattempted questions prioritizing student's weakest sub-sections |
| `calculateAptitudePracticeTopicPriority(studentEmail)` | Calculates which aptitude topics to focus on for practice based on past performance |
| `getStudentAttemptedQuestions(studentEmail)` | Returns IDs of all questions the student has previously attempted (for exclusion) |

---

## Assessment Scheduling

| Function | Purpose |
|----------|--------|
| `createAssessmentSchedule(scheduleName, assessmentType, assessmentConfig, scheduleStartDate, scheduleEndDate, frequencyType, frequencyValue, assessmentValidityDays, listName, studentsData, instituteCampusId, entityType, createdBy)` | Creates a recurring assessment schedule. Saves the student list + schedule config. See `schedule.md` for details |

---

## Proctoring Review (Admin-Side)

| Function | Purpose |
|----------|--------|
| `getProctoringDetails(assessment_assigned_id)` | Fetches full proctoring log for a student's assessment: all snapshots with face detection results (`faceDetected` count per snapshot), `isValid` final result, timestamps |
| `getAudioVideoProctoring(assessment_assigned_id)` | Returns audio-video proctoring event log for a student's session |

---

## Analytics & Reporting

### CEFR (Communication) Analytics

| Function | Purpose |
|----------|--------|
| `getPiChartDataForCefr(assessmentInstituteMapId)` | Returns CEFR level distribution (count per level: A1–C2) for all students in an assessment |
| `getSetOfstudentsForCefrPieChart(assessmentInstituteMapId, cefrLevel)` | Returns the list of students in a specific CEFR slice of the pie chart |
| `getCommunicationAssessmentGroupsWithNormalizedScores(assessmentInstituteMapId, passingYear)` | Groups students by assessment set/schedule, returns normalized scores per group. Powers the grouped score comparison graph |
| `getParticularCommunicationAssessmentStudentDetails(assessmentInstituteMapId)` | Returns per-student section scores for a communication assessment group |
| `_getCommunicationDiagnosisScores(studentEmails, commTypeId)` | Internal — fetches diagnosis-specific communication scores for a list of students |

### Aptitude Analytics

| Function | Purpose |
|----------|--------|
| `getPiChartDataForAptitude(assessmentInstituteMapId)` | Returns aptitude level distribution (Beginner/Learner/Competent/Advanced) |
| `getSetOfStudentsForAptitudePieChart(assessmentInstituteMapId, aptitudeLevel)` | Returns students in a specific aptitude level slice |
| `getAptitudeAssessmentGroups(assessmentInstituteMapId, passingYear)` | Groups students by schedule/passing year, returns per-group aptitude level stats |
| `getParticularAptitudeAssessmentStudentDetails(assessmentInstituteMapId)` | Per-student aptitude scores for a group |
| `_getAptitudeDiagnosisScores(studentEmails, aptitudeTypeId)` | Internal — diagnosis scores for aptitude per student list |
| `getAptitudeTopics()` | Returns all available aptitude sections + sub-sections with IDs |

### Consistency Analytics

| Function | Purpose |
|----------|--------|
| `getConsistencyData(assessmentInstituteMapId, assessmentType)` | Returns consistency distribution: percentage of students in High (≥80%), Moderate (60–80%), and Inconsistent (<60%) attendance categories |
| `getStudentsByConsistencyCategory(assessmentInstituteMapId, assessmentType, category)` | Returns the list of students in a specific consistency category |
| `getStudentsByScheduleAndPassingYear(scheduleId, passingYear)` | Returns students matching a schedule + passing year combination |

---

## Participant & Eligibility

| Function | Purpose |
|----------|--------|
| `getAssessmentAssignedParticipants({ bulkUploadData, entityId, entityType })` | Pre-checks which students in a bulk upload are already assigned to assessments. Returns existing assignments map |
| `getDegreeStreamMapId(degreeId, streamId)` | Resolves a degree-stream combination to a `degreeStreamMapId` |
| `getBatchDegreeStreamMapIds(students)` | Batch resolves degree-stream map IDs for multiple students (returns a `Map`) |

---

## Audit & Activity

| Function | Purpose |
|----------|--------|
| `createAuditEntry(operationType, changeDescription, metadata, email, transaction)` | Inserts a record into `assessment_audit` table. Links to assessment maps for traceability |
| `updateAuditEntry(auditId, changeDescription, metadata, email)` | Updates an existing audit entry (e.g., on completion of a generation job) |
| `getTopActivityLogs()` | Returns the latest audit entries for admin activity feed |

---

## Role-Based Assessment Helpers

| Function | Purpose |
|----------|--------|
| `getRoleBasedSectionId(sectionName)` | Looks up section ID by name (MCQ/Subjective/Video) |
| `selectRoleBasedQuestionsForAssessment(mcqSectionId, subjectiveSectionId, studentEmails)` | Selects fresh unassigned role-based questions for students |
| `getRoleBasedAssessmentWithConfig(assessmentSetId)` | Fetches assessment set + config (role name, sections, questions) |
| `updateRoleBasedAssessmentConfig(assessmentSetId, configData)` | Updates config for an existing role-based set |
| `createRoleBasedAssessment({ entityId, name, instructions, ... })` | Internal helper to orchestrate full role-based assessment creation (maps, sets, question mappings, assignments) |
| `getCefrProgression(currentLevel)` | Returns the next/previous CEFR level for progression tracking |

---

## TPO Dashboard Sent Count — Diagnosis Inclusion

**File:** `student-node/app/models/TpoDashBoard.js`

The TPO dashboard's "sent" count uses `_getAssessmentMapsUpToCurrent()` to determine which assessment maps to count for a given assessment position.

**`_getAssessmentMapsUpToCurrent({ assessmentInstituteMapId, instituteId, assessmentTypeId })`:**
- Fetches all non-one-time maps for the institute+type, ordered by `startTime`
- Includes all maps up to and including the current assessment's position
- Also includes diagnosis/standalone maps (where `scheduleId` is null) that appear AFTER the current position
- This ensures students added to an existing assessment via diagnosis get counted in "sent"

**Why diagnosis maps appear after current position:** When students are added to an existing scheduled assessment, `_sendDiagnosisForSchedule()` creates diagnosis maps with `startTime = today` (which may be after the current assessment's `startTime`) and without a `scheduleId`.

**CEFR/Aptitude pie chart filter fix:** The candidate list pie chart filters (CEFR level, aptitude level) only return students who have actually attempted the assessment. The filter checks `assignedIdMap[email]` with a truthy check (not just `|| {}`) so students without attempt data are excluded.

---

## Key Design Patterns

- **Entity Duality:** Almost every function supports both `entityType = "college"` (→ `assessment_institute_map`) and `entityType = "corporate"` (→ `assessment_corporate_map`) with separate query branches
- **Concurrency Control:** `runWithConcurrency()` limits parallel student processing to avoid DB overload during bulk assignments
- **Pegging:** The "pegging" system (`global.peggingMaps`) ensures a student always receives the same aptitude questions, preventing question pool gaming
- **Batch Queries:** `getBatchDegreeStreamMapIds()` and similar functions use batch lookups to avoid N+1 queries during bulk operations
- **Audit Trail:** All major operations (assignment, generation, schedule creation) create `assessmentAudit` entries for traceability
- **ExcelJS Export:** `exportStudentData()` uses ExcelJS to generate formatted XLSX files for download without a temp file

## A float of one is listed as that assessment, not as "Mix & Match" (2026-08-20)

A **College float is single-assessment by design** (the v2 wizard's `toggleType`
replaces rather than adds for a college), so every college row carried a
`mix_match_group_id` and the Active / Completed lists labelled it "Mix & Match
Assessment" — a bundle the admin had never sent.

`getActiveAssessments` / `getCompletedAssessments` (`app/models/Assessment.js`)
now decide four columns together through `floatIdentitySql()`:

    CASE WHEN <alias>.mix_match_group_id IS NOT NULL
          AND (SELECT COUNT(*) FROM assessment.<map table> m2
                WHERE m2.mix_match_group_id = <alias>.mix_match_group_id) > 1
         THEN ... group ... ELSE ... the plain assessment ... END

covering `id`, `mixMatchGroupId`, `assessmentType` and `assessmentName`. A group
of one presents as the plain assessment — real type, its own map id,
`mixMatchGroupId` NULL — so `decorateMixMatchRows` strips `parts` and the detail
screen takes the normal per-assessment path (it only takes the float path when
the id it is handed *is* a group id).

Two decisions worth keeping:

- **The part count comes from the group, not from the surviving rows.** A
  correlated subquery over the map table, not `COUNT(DISTINCT map_id)` — filtering
  the list by type would otherwise collapse a real three-part float to one row
  and relabel it as a single assessment.
- **The name stays the title the admin typed.** A single-part float is stored as
  `"<title> - Behavior"`; the type is already its own column, so the suffix only
  repeated it. Same reasoning applied to the candidate email.

## The float detail screen dates its rows across the parts (2026-08-26)

A float detail screen is served by **`getMixMatchAssessmentDetails`**, not by the
per-assessment branch of `getAssessmentDetails` — the Active list hands the
detail screen a **group id** where a normal row gives a map id, and
`getAssessmentDetails` routes anything that resolves to a
`assessment.mix_match_groups` row down the float path.

That path builds its candidate rows out of `getMixMatchConsolidatedReport`,
which carries scores and statuses but **no timestamps at all**. So until
2026-08-26 `sentDate` / `startDate` / `endDate` were simply absent from the
payload and **every date column on every tab of a float was blank** —
ASSESSMENT SENT DATE and ASSMT. START & END DATE on Assessment Sent / Pending,
plus the Inprogress and Dropped Off timestamp columns. The columns were never
broken; they had nothing to render.

**A float row is a candidate across every part, not a candidate in one
assessment**, so there is no single assignment to read these off.
`floatCandidateDates(parts)` (`app/helpers/candidateTimestamps.js`) derives them:

| Cell | Derivation |
|---|---|
| `sentDate` | earliest `invite_sent_at` of any part (then `created_at`, then the map `start_time`) via `resolveSentDate` — **one invitation covers the whole float**, and it is recorded against only the owner part, so the other parts carry no invite instant |
| `startDate` | earliest `assessment_started_at`, **formatted for display** as `DD MMM YYYY, h:mm A` in IST |
| `startedDateTime` | the same instant as **raw ISO**, for the UI to render in the viewer's zone |
| `endDate` | **latest** part `end_time` — the window closes when the last part closes |
| `droppedOffDateTime` | **latest** `dropped_at` — the last part they walked out of |

The shapes match the per-assessment payload exactly, because the same
admin-react table renders both: pre-formatted `DD MMM YYYY` for the map columns
(IST wall-clock in a UTC column → `moment.utc`), **ISO** for genuine instants
(`assessment_started_at`, `dropped_at` → the browser renders them in the
viewer's zone), and `"-"` rather than a missing key for start/end — the cell
renders `{start} - {end}` and only emits the separator when **both** keys are
truthy, so an absent key would glue the sent date to the end date. No frontend
change was needed. Covered by `test/floatCandidateDates.spec.js`.

⚠️ **`startDate` and `startedDateTime` are two different shapes of the same
instant, and mixing them up leaks an ISO string into the spreadsheet.**
`startDate` is the **display string the xlsx export writes**; `startedDateTime`
is the **raw instant the UI reads**. Until 2026-09-08 the float path assigned
the instant to both, so a Mix & Match export carried
`2026-09-03T15:33:19.989Z` in its Start Date cell while the Sent Date and End
Date cells either side of it were already formatted. The two non-float paths in
`Assessment.js` (the college and corporate `formatCandidate` functions) had
always formatted it as `DD MMM YYYY, h:mm A`; only the float path missed it, so
the column read differently depending on the assessment type.

Formatting uses `moment(...).utcOffset("+05:30")`, not `.format()`: **the
admin-node container runs with `TZ` unset (UTC)**, so a bare `.format()` prints
IST minus 5:30. It also deliberately avoids `.tz("Asia/Kolkata")` so the helper
does not pull in `moment-timezone`. Locked by
`test/floatCandidateStartDate.spec.js` (7 cases, including an assertion that the
value never matches an ISO pattern and one that it byte-matches the non-float
format). Fixed on DEV + UAT 2026-09-08; **PROD pending**.

Note the START & END cell shows the **attempt** start (falling back to the sent
date), not the window start — that is the per-assessment screen's long-standing
semantics, mirrored here deliberately rather than fixed on one screen only.

## Aptitude: the three blueprints, and two ways they were being missed

30 min → **25** questions, 45 → **30**, 60 → **40**. Difficulty changes the MIX
(Easy 60/30/10, Medium 30/50/20, Hard 20/50/30), never the total.
`APTITUDE_DIFFICULTY_MIX` in `app/helpers/aptitudeDistribution.js` is the source
of truth; the handler's `convertDurationAndDifficultyToSettings` just delegates.

Two bugs, both silent:

1. **Sub-topics are matched by NAME.** `_resolveAptitudeSelection` and
   `selectAptitudeQuestionsForAssessment` both match
   `LOWER(ss.sub_section_name) = ANY(...)`. admin-react-v2 was sending
   sub-section **ids**, so nothing matched, every question was filtered out and
   the part failed with *"No matching subsections found for selected subtopics"*
   — which, before the group-invite rework, took the whole float's invite with it.
2. **The difficulty level is read case-insensitively now.** The mix table is
   keyed lower case; admin-react sends `"medium"`, admin-react-v2 sends
   `"Medium"`. A title-cased level fell through to the `{0,0,0}` fallback, and
   that fallback is **not** safe downstream — `aptitudeLengthFromDifficulty`
   reads a sum of 0 as the 30-question paper, so a 60-minute float silently
   built 30 questions instead of 40 rather than failing anywhere visible.

## Event timestamps render in IST; window timestamps render as stored (2026-08-31)

Two kinds of timestamp reach the admin student table and they must be formatted **differently**:

- **Real UTC instants** — `assessment_started_at`, `attempted_at`, `dropped_at`, `invite_sent_at`, `submitted_at`. These are genuine instants and must be shifted into IST for display.
- **Map window columns** — `assessment_institute_map` / `assessment_corporate_map` `start_time` / `end_time`. These hold **IST wall-clock digits in a UTC-shaped column**, so they must be rendered *as stored* (`moment.utc`) and never shifted again.

`admin-node` `Assessment.js` built the in-progress `startDate` / `startedDateTime` cell with a bare `moment(...).format(...)` in a container whose `TZ` is unset (i.e. UTC), so a candidate who started at **10:56 IST** was shown as **"31 Aug 2026, 5:26 AM"** — the raw UTC digits of a real instant, the exact inverse of the window bug. Both call sites (the student list and the Excel export that inherits the same string) now use `moment(...).tz("Asia/Kolkata").format(...)`. The neighbouring `endDate` already used `moment.utc(...)` and was correct.

`admin-react` needs no change and was already correct: `StudentsTable/index.js` deliberately keeps two formatters — `formatDateOnly` (pinned `timeZone: 'UTC'`, for window columns) and `formatEventDateOnly` (browser-local, for instants). The server sends the started-at value **pre-formatted as a string**, which `formatEventDateOnly` re-parses and re-renders in the same local zone, so it round-trips unchanged — the displayed value is decided entirely by the `admin-node` format above.

DEV + UAT 2026-08-31; **PROD pending**.

### The counts and buckets that read the window (same pass)

`admin-node/app/models/Assessment.js` compared map `end_time` against a bare `new Date()` at six sites, so every one of them treated an assessment as still open for **5 h 30 m past its deadline**:

- `getActiveAssessmentCount` and `getAssessmentCompletedCount` — the Active / Expired tiles, so a just-expired assessment counted as Active all evening.
- the two dashboard listing queries (`entityType` college + corporate) that filter `end_time >= :currentTime`.
- the **pending** bucket in both the institute and corporate student-list builders (`assessment.endTime > currentTime`) — a candidate who never attempted stayed in *Pending* instead of moving to *Expired*.

The shift now lives in one place, `admin-node/app/helpers/candidateDeadline.js` → **`nowInMapWindowFrame(now?)`**, which returns `now + 5:30` for comparison against a wall-clock column. **Use it for any `start_time`/`end_time` comparison and never for a genuine instant** — the `assessment_started_at` elapsed-minutes diffs in the same functions are real instants and were deliberately left on `new Date()`. Covered by `admin-node/test/candidateDeadline.spec.js`.

`institute-node/app/models/DashboardV2.js` had the SQL version of the same bug: `window_closed` used `aim.end_time < NOW()` while `StudentListInfo.js` already used `NOW() + INTERVAL '5 hours 30 minutes'` — the two disagreed for 5.5h a day, and since only a *closed* window can be "missed", a missed attempt landed in the wrong at-risk band. Now uses the shifted `NOW()` in both places.

DEV + UAT 2026-08-31; **PROD pending**.


## Attempt archive — the entire attempt is kept before a resend reset (DEV + UAT 2026-10-01, PROD pending)

`resendInvitesToStudents` resets an attempt by deleting its data. Since
2026-10-01 it first writes one row per attempt to
**`assessment.assessment_attempt_archive`**, inside the same transaction and
before any delete. If the archive insert fails, the whole reset rolls back:
an attempt is never deleted without its copy.

| Column | Holds |
|---|---|
| `assessment_assigned_id`, `assessment_institute_map_id` / `assessment_corporate_map_id`, `primary_email` | which attempt (no FK — the archive outlives a removed assignment) |
| `assessment_type`, `entity_type`, `reason` (`resend`), `previous_status` | what was reset and from which state |
| `archived_by_id` (+ `_email`, `_role` when the token has them), `archived_at` | who/when — login JWTs carry only `_id` (+ role/institute/corporate id for some users), never an email; join `user_management.users` for it |
| `assignment` | `to_jsonb` of the full `assessment_assigned_students` row before the reset |
| `data` | object keyed by source table → array of `to_jsonb(row)`. **Archived and deleted by the reset:** `student_answers`, `question_student_map`, `communication_scores`, `aptitude_scores`, `role_based_scores`, `custom_assessment_scores`, `behavior_scores`, `behavior_competency_scores`, `behavior_proficiency_scores`, `behavior_student_report`, `behaviour_student_t_score_range`, `proctoring_logs`, `proctoring_reports`, `proctoring_events`, `candidate_journey_events`, `ai_interview_sessions`, `ai_interview_interactions`, `ai_interview_scores`. **Archived but kept:** `email_events` (mail log — the new invite lands here), `pre_assessment_responses` (a re-submit upserts over it), `calc_jobs` (audit only), `progression_history` (cross-attempt history) |

- Copied by Postgres (`INSERT … SELECT to_jsonb`), so new columns on those
  tables are captured without a code change. Code: `app/helpers/attemptArchive.js`
  (`ARCHIVED_TABLES` must match the deletes — the spec asserts it).
- **Append-only:** a trigger blocks `UPDATE`; `DELETE` stays possible for
  retention/erasure. Every resend adds a new row, so repeated resends keep the
  full history.
- **DB only** — no UI reads it yet. Lookup:
  `SELECT archived_at, previous_status, archived_by_id, data FROM assessment.assessment_attempt_archive WHERE lower(primary_email)=lower('<email>') ORDER BY archived_at DESC;`
- Migration: DB-Scripts `Assessment Resend Attempt Archive/20261001T072416Z__assessment_attempt_archive.sql`
  (DEV + UAT applied; **apply on PROD BEFORE deploying the admin-node change**,
  or every resend there rolls back).
- Verified on UAT 2026-10-01 with a real resend of the Jev QA float "QA SQL
  Submit 2026-09-24": archive row held status COMPLETED, the original
  submitted_at and the Role_Based score row; the live attempt reset to PENDING.

**Reset now clears the old proctoring verdict and invite click (DEV + UAT 2026-10-01, PROD pending).**
Before admin-node `2eb8c7e` (UAT) / `638e4c4` (Development) the reset deleted
`proctoring_logs` but NOT `proctoring_reports` / `proctoring_events`, and never
touched `candidate_journey_events`. A resent candidate therefore kept the wiped
attempt's Proctoring verdict ("Good") and Delivery "Opened" (corporate-node
`deliveryStatus.js` reads `invite_link_clicked`), and stale `proctoring_events`
could swallow the retake's events via `uq_proc_events_dedup`. All three are now
archived then deleted; Delivery falls back to the new invite's state (Sent).
Open: candidates resent BEFORE this fix still carry the stale rows (UAT dry
run 2026-10-01: 2 archived resends + 26 older not-started assignments with a
`proctoring_reports` row) — not cleaned up. `progression_history` keeps the
wiped attempt's point by design (deleting a middle point shifts later deltas).
College float resends mail via the portal reminder, which does not write
`email_events` (pre-existing); corporate invites do.
