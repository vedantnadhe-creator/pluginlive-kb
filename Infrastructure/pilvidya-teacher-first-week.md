# Aividya / PilVidya — teacher first week: wrap-up, six-job menu, draft timetable

LIVE on UAT since 2026-12-05 as `1543c37a` on `feat/indian-language-programmes` (feature branch
`feat/teacher-first-week`). PROD: not deployed. SQL: `supabase/migrations/20261206110000_teacher_first_week.sql`
(DB-Scripts `EduSpeak Postgres Migration/*__aividya_teacher_first_week.sql`).

Why: competitor/industry review (2026-12-05) — teachers spend most school time on admin work, new
schools showed an empty My Day (no timetable), and the teacher menu had ~38 entries.

## 1. After class: "Wrap up" on My Day

Every timetabled period (not Library / Self study) has **Wrap up** (`components/teacher/AfterClassDialog.tsx`):

| Step (each can be unticked) | Endpoint (same as its own screen) |
|---|---|
| Mark the topic taught | `topic_portion` upsert (Portion Tracker) |
| Set homework "Practice: <topic>", due next school day 17:00 **IST** (Sunday skipped) | `homework` insert (Homework) |
| 5-question quick check from the question bank (class + subject, topic match first; needs ≥3 questions) | `teacher-assign-assessment` create + assign to the class roster |
| Parent note: topic, homework, quiz | `send_parent_message` (My Class) — in-app message + notification |

Each period also shows **Next topic** = first curriculum topic of that class/subject (state edition /
school textbook aware, `loadClassTopics`) not yet in `topic_portion`, with a **Teach** link to Teach Mode
(`/teacher/teach?class=&topic=`). Hook: `hooks/useNextTopics.ts`; pure helpers + tests: `lib/teacherDay.ts`.
Timetable subjects are display names, curriculum subjects ids — matched via `questionBankSubjects()`.

## 2. Teacher menu: six jobs + All tools

`lib/roleNav.ts` teacher sections: **Today, Classes, Plan & teach, Assess, Grow, School** (School only
with permission). 16 specialist screens carry `tool: true` — out of the sidebar, listed in **All tools**
(sidebar button, Ctrl/Cmd+K, searchable; plan-locked items open the upgrade dialog). Tools: Student
Success, Student Comparison, Board Compliance, Skill Projects, Scan answer sheets, Test Series, Worksheets,
Question Bank, Create Test, Test Results, Robo Classes, Simulations, Foreign Language Content, Curriculum
Video Studio, Bulk Upload Students, State School Lite. Routes, plan gating, school Menu Access and the
Dashboard Hub are unchanged. Sidebar: ~38 → 25 entries for a teacher with School items.

## 3. First week for a new school

- **School setup → Draft the timetable** (`components/school/DraftTimetableCard.tsx`,
  `school_draft_timetable(p_replace, p_days 5|6, p_periods, p_start, p_period_minutes, p_lunch_after,
  p_lunch_minutes)`): for every current-year class with subject teachers, rotates its subjects over
  Mon–Fri/Sat × 7 periods (40 min from 09:00, lunch after P4), never booking a teacher twice in a period
  (that slot becomes "Library / Self study"). Classes with a timetable are kept unless Replace is ticked;
  classes without subject teachers are listed. Principal / school admin only (`_school_admin_school()`).
- **Year copy keeps class teachers**: `school_copy_classes` now also copies `class_teacher_profile_id`
  (same grade + section, like subject teachers already were).

## Verified on UAT (E2E5 Tamil Nadu school)

`~/pilvidya-checks/teacher-week/e2e.cjs`: principal drafts 2 classes · 84 periods (0 teacher clashes,
classes without subject teachers listed); teacher sidebar = six sections, 25 entries; Ctrl+K → "worksheet"
→ Worksheets; My Day 7 periods with Next topic; Wrap up → topic taught, homework (17:00 IST), quiz to 10
students, 10 parent messages; next topic advances; Teach opens Teach Mode on the topic. Student sees the
homework and pending quiz; parent receives the note. Year copy (rolled-back test): 11 classes,
4 subject teachers, 2 class teachers carried. Unit tests: `teacherDay.test.ts`, `roleNav.tools.test.ts`.

Not in this release: WhatsApp/SMS delivery of the parent note (providers not configured on UAT), teacher
leave/substitution requests, lesson-plan review, Indian-language UI.
