# Trainings (corporate v2) — LMS progress for assigned courses

**Status:** DEV + UAT since 2026-12-02 (UAT: corporate-react-v2 `4d1518f`, corporate-node `38e82525`, lmsv2 `28117a839`, superseded 2026-12-04 by the UAT = Development sync `03468ae32`). PROD not done.
**Where:** corporate-react-v2 `/v2/trainings` (sidebar **Trainings**), corporate-node `/corporates/:corporateId/trainings/*`,
lmsv2 edge function `ats-training`. PRD: `pl-uat-public-docs/prds/PRD-corporate-trainings-module-apis.html`.

A corporate assigns LMS (lmsv2) courses to people and follows their learning: a list of trainings, a page per training with
KPIs and a learner roster, a learner drawer (progress, learning curve, quiz scores, AI task debriefs, skills), CSV/PDF export
and reminders to inactive learners. Progress is computed **in the LMS with the learner's own rules**, so the corporate sees the
same completion and chapters as the learner's dashboard.

## Access

- Sidebar item and both pages need the corporate's **Feature Access → LMS access** (`admin.feature_config` journey CORPORATE,
  feature `LMS_ACCESS`, corporate id in `journey_ids`). Off → "LMS access is not enabled for your company".
- Assign Training, Retry enrolment, Export Sheet, Performance PDF and Send Reminder need the **`assignTraining`** permission.
  (Until 2026-12-02 export/reminder used the Assessment permissions `downloadReports`/`remindCandidates`; corporates without
  Assessments could never use them.)

## Assign Training (Trainings page) and the sidebar count

- **Sidebar:** the Trainings item shows the number of training rows (`GET trainings/assigned/count`, database only, no LMS call).
- **Picker:** a search box over the LMS library, grouped **Programmes** / **Courses** with course/chapter count and duration.
- **Candidate sheet:** `.xlsx` or `.csv`, header row first, **Email required** (headers like Email, Email ID, Mail ID), **Name
  optional** (email local part when empty), other columns ignored, up to 500 people; rows without a valid email are skipped and
  shown after parsing; people already on the training are not added twice. "Download sample sheet" gives a Name,Email CSV.
  Parsed by the shared candidate-sheet parser (admin-node `parseCandidateSheet`). (corporate-react-v2 DEV `c27fd8a` / UAT `9678798`,
  corporate-node DEV `d0685551` / UAT `ad98b1be`, 2026-12-02.)

## What a "training" is

One row = one assigned item from one source: an LMS **module** (one course) or **programme** (`module_groups`, several courses in
one row), assigned **through a role** (hires with an accepted offer, role page) or by **direct invite** (sheet upload on the
Trainings page). Row id `<module|group>.<itemUuid>.<roleId|direct>`. A programme's chapters are numbered across its courses; each
course keeps its own phases (a course without phases is one phase named after it).

## Learner status (corporate-node)

completion 0 → Not started · 100 → Completed · last activity ≥ 7 days ago → Inactive · else In progress.
Queued/failed deliveries show as Not started with a "Sending to LMS" / "Enrolment failed" chip and **Retry enrolment**.

## Numbers (lmsv2 `_shared/lms-progress`)

- **Completion** = the student LMS `courseProgress` units (each lesson, partly done counts partly, plus the chapter quiz when the
  learner's plan has quizzes), summed over the item's courses; never 100 before the last unit.
- **Plan gates apply per learner**: `menu_access_controls` × the learner's tier, but **every candidate is at least Advanced**
  (videos, quizzes, tasks/simulations, voice) since 2026-12-08 (DEV `30089a21b`, UAT `6ab00483e`; PROD pending). The floor is
  applied at read time in the learner app (`src/student-lms/lmsApi.ts` `loadAccess`), the simulations entitlement
  (`_shared/sim-core.ts`) and the progress/reports learner tier (`_shared/lms-progress/server.ts` `loadLearners`); stored
  Free/Beginner tiers no longer restrict anything (admin Plan Mapping may still *show* them). Enterprise stays Enterprise.
  New ATS learners are created with `students.subscription_tier = 'advanced'` (`ats-training`). No data backfill needed.
- **Score** = mean of chapter-quiz best scores (quizzes only). Chapter quiz results are recorded from 2026-11-30:
  `coach_quiz_sessions.scope = 'chapter:<week>'`; older passes show "Passed (score not recorded)".
- **Time spent** = tracked `student_usage_daily` minutes (learning, simulation, robo_assistant) for the item's modules plus
  untagged rows (ponytail: untagged rows count on every training of that learner).
- **Tasks** = Client Chat / Client Call / Workbook / Submission items of the course plan; a Workspace pack run as a voice call
  counts and shows as Client Call. Reports come from `sim_attempts.debrief` (speech metrics are not stored, so no "How it was
  delivered").

## APIs (corporate-node, all scoped to the token's corporate; another corporate's id → 404)

`GET trainings/assigned` (list) · `GET trainings/library` (picker, `assignTraining`) · `POST trainings/assign` (direct invite,
`{trainingId, candidates:[{name,email}]}` 1–500, dedup by email, "already on this training" skips) · `GET trainings/:tid` ·
`GET …/:tid/candidates` (`?fresh=1`) · `GET …/:tid/curriculum` · `GET …/candidates/:lid/insights|tasks` ·
`GET …/tasks/:taskKey/report?attempt=n` · `GET …/quizzes/:chapter/report` · `POST …/:tid/reminders` (only Inactive learners,
max 1 per learner per training per 24 h, logged in `corporate.training_reminders`) · `POST …/:tid/candidates/details` (PDF batch)
· `POST …/:tid/retry`. BFF: `src/app/api/trainings/**`. The old `GET trainings` (role-page catalogue) is unchanged.
Caches (in-process): structure 1 h, progress 60 s; writes bust them.

## LMS side (`ats-training`, server to server, `x-ats-key`)

New routes `structure`, `progress` (≤500 learners), `learner`, `report`, `remind`; `catalogue {withStructure}`. Learners are
returned only if they are in the corporate's LMS entity **or hold the item** (a person who already had an LMS account elsewhere
keeps that entity). `enroll` accepts `ref.assignmentId` for direct invites and writes `user_module_access.granted_by = students.id`
(before 2026-12-02 it wrote the auth user id, which the learner app hides as self-granted: a second course for an
already-signed-in learner never appeared; DEV had 1 such row, fixed; UAT had none). Since 2026-12-04 the UAT lmsv2 code is identical to Development (see `Infrastructure/lmsv2.md` "UAT branch = Development"): the UAT-only progress copy and the missing-`lesson_task_uploads` workaround are gone; the table exists on UAT. Corporate Trainings list/detail/candidates/curriculum verified 200 on UAT after the sync.

## Course index states (DEV + UAT 2026-12-25, builder courses)

`ats-training` `structure` for a builder course now sends, per sub-chapter, `topics: [{type, title}]` (real titles in
content order, repeats kept; `items` type list kept for old screens), per chapter `unlockAt` + `locked` (learner lock rule,
course time zone) and top-level `navigation` (`courses.navigation`, `linear|free`). Learner progress adds
`topicsDone: ["chapter.sub.topic", 1-based]`. corporate-node passes `topicsDone` on each candidate and `navigation` on
curriculum (E6). corporate-react-v2 `CourseIndex` `planOf`: with `topicsDone` the states are real (done topics; linear =
everything after the next step locked; free = nothing locked by order; the left-off sub-chapter is current); a chapter
with a future unlock date shows "Opens 3 Jan". Without `topicsDone` (legacy modules) it falls back to the old estimate
from `chaptersDone`/`leftOff`. Before: one row per type ("Client Chat" for tasks), all later chapters "Locked", progress mocked.

## DB

DB-Scripts `ATS LMS Training Assignment/`: `20261130T161739Z__training_assignments_direct_invites.sql` (applicant/role nullable,
`source role|direct`, `email`, `name`), `20261130T161740Z__training_reminders.sql`, `20261130T161741Z__lms_chapter_quiz_scope.sql`
(lmsv2 migration `20261130161311`). DEV + UAT applied, PROD pending.

## Known gaps

- The picker lists only the legacy `modules` table and module groups; courses that exist only in `admin_modules` can't be assigned.
- The learner UI chat/quiz screens can't be driven by Jev goal mode (free-text chat, multi-question quiz); e2e kit
  `~/wt/trainings/checks` (DEV) and `~/wt/trainings/checks/uat` drives them.
- UAT `ai-quiz` sometimes exceeds the edge-runtime wall clock; the UAT QuizPlayer then shows "f.context?.clone is not a function"
  (pre-existing client bug masking the real error); retrying works.
