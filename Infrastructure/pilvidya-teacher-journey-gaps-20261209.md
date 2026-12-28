# Aividya / PilVidya — teacher journey gaps 1–8 (agent audit 2026-12-09)

LIVE on UAT since 2026-12-09 as `a2659477` on `feat/indian-language-programmes` (feature branch
`feat/teacher-journey-gaps-20261209`, commits `226f59e2` + `a2659477`). PROD: not deployed.
SQL: `supabase/migrations/20261209100000_teacher_journey_gaps.sql` (DB-Scripts
`EduSpeak Postgres Migration/*__aividya_teacher_journey_gaps.sql`, UAT applied, PROD pending).
Follows `pilvidya-teacher-first-week.md` (1–3) and `pilvidya-teacher-journey-4-9.md` (4–9).
Audit kit: `~/pilvidya-checks/teacher-agent/` (inventory/walk/mobile); UAT E2E: `~/pilvidya-checks/teacher-gaps/e2e.cjs` (37 checks).

| # | Gap found | Now |
|---|---|---|
| 1 | Any teacher could set the school's AI provider keys / model overrides | **School leaders only** (app role `principal`, or `institute_users.role` principal / vice_principal / institute_admin): `_shared/school-leader.ts` used by `admin-set-secret` and `llm-config`; others get 403 "Only the principal or the school admin…". Schools may override only `YOUTUBE_API_KEY`, `WHATSAPP_API_TOKEN`, `WHATSAPP_PHONE_ID` (`SCHOOL_SETTABLE_SECRETS`); AI model keys stay with the platform admin / gateway. Sidebar hides AI Configuration for non-leaders; `/teacher#llm-config` shows "managed by your principal". Frontend twin: `isSchoolLeader` in `lib/instituteRoles.ts`, hook `useCanManageSchool`. |
| 2 | Period attendance and the daily register were separate (class teacher marked twice); parents were alerted only from the register | `mark_period_attendance` also calls `write_daily_register(..., only_missing => true)`: students with no register mark today get one from the period (the class teacher's register still wins and can be edited). `write_daily_register` (no grants; called by both marking RPCs) sends the parent in-app note and queues a WhatsApp copy (`whatsapp_outbox`, template `attendance_alert`, → `outbox.dispatch`) for absent/late, once per child and day; parent opt-out = `alert_preferences(alert_type='attendance')`. |
| 3 | My Day said "Nothing urgent" while My Class flagged students | My Day To-do + Start here show class-teacher follow-ups (below 75 % attendance, homework not submitted, below 40 % last exam) from `class_teacher_overview`, linking to `/teacher/my-class?class=…&view=attendance|homework|attention`. Helper `classFollowUps` in `lib/teacherDay.ts`. |
| 4 | Insights / Teacher 360 showed zeros; My Growth "Assignment completion" ignored homework | Insights opens with **My classes** (`MyClassesInsights`: students, attendance, homework done, last exam, need attention per class — same source as My Class); Teacher 360 renders only when it has data. `_growth_compute` E1 now counts homework (submitted/marked/returned) with Robo classes and simulations. |
| 5 | Forms opened on CBSE · Class 9 · English (or "Choose") | `teacher_teaching_context()` → school board/state + the teacher's classes/subjects (subject mappings ∪ timetable), busiest first. Hook `useTeachingDefaults` prefills Curriculum Mapping, lesson upload, AI lesson plans, Portion Tracker, Progress Cards (class-teacher class), Teach Mode (unless `?class=`) and Homework. |
| 6 | 24 menu items + 38 tools, duplicates, admin items | Sidebar for a plain teacher: 18 items. Added **Lesson plans** (Plan & teach → `/teacher/ops#lessons`) and "Plan a lesson" in Create. Moved to All tools: Practice scores (was Student Progress), Curriculum Mapping, Subscription. Leaders only: Bulk Upload Students, Curriculum Video Studio, AI Configuration. No Dashboard Hub / Home rows for plain teachers. Stream bar (PCM/PCB…) only for teachers with a Class 11–12. |
| 7 | Phone: periods below the fold, squeezed rows, no Create | `TeacherMobileNav` bottom bar (My Day · My Class · Create · Homework · Menu) on `/teacher*` below `md`; My Day hides the 3 summary tiles on phones and stacks period rows; Homework shows "My homework" before the form on phones. |
| 8 | No roll numbers | `student_profiles.roll_number` (1–999), backfilled A–Z per class; trigger `trg_student_roll_number` gives a joiner the next number; students cannot change it (guard); `class_renumber_rolls(class)` (class teacher / leader) = **Renumber A–Z** in My Class. Registers (`class_attendance_sheet`) and My Class (`class_teacher_overview`) sort and show by roll. |

Sign-in was not slow: real time from submit to My Day periods is ~2.3 s (the 13 s in the audit was the test kit's fixed waits).

## Daily operations follow-up (UAT `bf2c4a96`, 2026-12-28)

- **Plan reviews are leadership-only in the application.** The page waits for the membership-role lookup before loading
  its review queue. A non-leader who opens the route directly gets an explanatory state and a link to their own lesson
  plans; a principal's authenticated application role remains sufficient while the institute membership lookup is pending.
- **My Day now counts the whole teaching remit.** `teacher_day_follow_ups()` combines class-teacher and assigned teaching
  classes, deduplicates learners, and returns the flagged-student total plus per-class low-attendance (<75%), missing
  homework and low-mark (<40%) counts. The My Day action opens the matching **My Class → Needs attention** filter instead
  of leaving the teacher at an unfiltered roster.
- **Progress-card review is usable for large classes.** `teacher_progress_card_roster(...)` verifies the teacher's school,
  pages 25 learners at a time, supports search, returns a pending-review count and provides five unfinished review
  shortcuts. It only reads the caller's teacher-authored HPC entries for the selected term.
- **Homework history is filterable.** Teachers can search or constrain their own active assignments by class and by
  **Needs marking**, **Due today**, or **Overdue**. The RPC caps a page at 50 rows and retains the three-argument
  `teacher_homework_history_page` compatibility wrapper for older clients.
- These are function-only UAT migrations: `20261228100000_teacher_progress_review_queue.sql`,
  `20261228101000_teacher_homework_filters.sql` and `20261228102000_teacher_day_follow_ups.sql`. They are applied on
  UAT; PROD remains out of scope. See the
  [combined UAT release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/bf2c4a9668847bdf15e3769501b6e801676a76e4).

## Gotchas
- React Query keys: My Class caches `[overview, targets]` under `class_teacher_overview`; My Day / Insights use
  `class_overview_students` for the bare overview. Sharing the key crashed My Day → My Class ("This screen needs to restart").
- WhatsApp attendance alerts reach parents only when a WhatsApp provider is configured (UAT: `sent_stub`).
- The 4–9 E2E (`teacher-journey-4-9/e2e.cjs`) uses a fixed leave day (2026-12-07); its "cover periods" check fails once that day is past.
