# aividya — Teacher workspace UX (UAT, feat/chat-simulations 104a20c9)

The teacher workspace is organized around a daily teaching loop rather than a long catalogue of screens. The initial release was frontend-only. Later UAT revisions add scoped teacher RPCs for daily actions and review queues.

## Daily actions, review queues and operations shortcuts (UAT `c20656a4`, 28 December 2026)

- **My Day** now begins with three count-based actions. **Take attendance** opens the next incomplete period or daily register, **Mark submissions** opens Homework filtered to work needing marking, and **Follow up students** opens the relevant My Class attention cohort. The attendance choice prefers the current period, then an earlier unfinished register, then a daily register before future periods. Saving attendance refreshes its action count.
- Follow-up totals use `teacher_day_follow_ups()`. It returns only the teacher's homeroom and assigned subject classes, counts a learner once even when the teacher teaches more than one subject, and uses the same attention flags as My Class. It is executable by `authenticated` and revoked from `anon`.
- **Progress Cards** has a clear **Choose a student to begin** state. `teacher_progress_card_roster(...)` gives the signed-in teacher a paged roster, count of unfinished six-domain ratings, and up to five Start review or Continue review shortcuts for the selected class, academic year, and term. A teacher's own completed ratings decide the queue. Another teacher's ratings do not complete it.
- **My workload** is available to every teaching staff member at `/teacher/my-workload`. It shows their own timetable, cover periods, homework to mark, lesson plans awaiting review, and leave requests with links to the relevant queues. Leaders retain the school-wide `/teacher/workload` comparison. Operations-only staff are sent to School Operations.
- **School Operations** keeps its searchable full catalogue. Its home also gives each role up to three permitted pinned tasks and retains five recent permitted tasks in browser storage, scoped by account, school, and role. A search does not replace the active task until the user chooses a result.
- Applied UAT migrations are `20261228100000_teacher_progress_review_queue.sql`, `20261228101000_teacher_homework_filters.sql`, and `20261228102000_teacher_day_follow_ups.sql`. They create or replace functions only and do not change tables or school data.

## P0 — start with today's work

- `/teacher` opens **My Day**. `/teacher/today` remains a supported direct route.
- My Day shows the current or next period, register completion, pending homework/marks/doubts, class-teacher registers, and a first recommended action.
- The teacher sidebar is grouped as **Today**, **Classes**, **Plan & teach**, **Assess & improve**, **Growth & support**, **School**, and **More**.
- **Insights** replaces the visible legacy **Dashboard** label. The legacy `/teacher#analytics` destination remains in the route catalogue but is hidden from the sidebar so old links and plan keys continue to work.
- School Admin and Fees are hidden for ordinary teaching staff. School leaders and authorised accounts/finance staff retain those entries.

## P1 — close the daily loop

- The header has one global **Create** menu for homework, tests, lessons, Teach Mode, and My Class.
- My Class shows student count, attention count, attendance risk, missing-homework count, filters for follow-up cohorts, and links to attendance, homework, and assessments.
- Doubt Desk sorts waiting questions oldest first, shows waiting/answered counts and age, preserves the AI answer for context, and has actionable error and empty states.

## P2 — make planning and teaching contextual

- My Lessons opens with all classes and subjects for the selected board; it no longer silently assumes Class 12 and Mathematics.
- Creating a lesson requires an explicit class and subject, followed by title, topic, and subtopic. The existing draft → approve → publish workflow is unchanged.
- Navigation places Curriculum Mapping, My Lessons, Teach Mode, and Portion Tracker together under **Plan & teach**. Assessments, Exams & Marks, Homework, Worksheets, and Test Series are together under **Assess & improve**.

## P3 — give teachers a reason to return

- My Growth has direct next actions to open a class or practise a teaching skill.
- Teacher Development shows **Continue where you stopped** for an unfinished course and keeps certificate progress intact.
- Copy is framed as a private weekly review against the teacher's own previous period; teachers are not ranked against colleagues.

## Compatibility and verification

- Existing hashes, menu keys, plan gates, and direct teacher routes remain supported.
- UAT release verification: `eduspeakreact:104a20c9`, public page HTTP 200, chunk manifest version `104a20c9`, no DEV pluginlive URLs in the served bundle.
- Focused frontend verification before release: 40 teacher/navigation tests passed, TypeScript passed, ESLint had no errors.

