# aividya — Homework and student Timetable & Attendance (UAT, feat/chat-simulations 51c60207)

The daily school loop: the teacher sets homework, the student submits an answer and/or photos, and the teacher marks
it or returns it for a redo. Students also see their own periods for the day and week, and their attendance.

## Where
- **Teacher → Homework** (`/teacher/homework`, menu key `teacher.homework`): set homework (class, optional section, subject, title, instructions, optional attachment, due date/time, max marks); "My homework" list with submitted counts; open one to see the class roster: each student's answer and files (signed links), **Mark** (marks ≤ max, optional feedback) or **Return to redo** (feedback required). Cancel stops it showing to students.
- **Student → Homework** (`/student/homework`, `student.homework`): tabs To do / Submitted / Marked. Submit = text answer + up to 5 files (jpg/png/webp/heic/pdf/doc, ≤ 10 MB each). Resubmit allowed until marked; a returned item goes back to To do with the teacher's note. Late = submitted after `due_at` (flagged, still accepted).
- **Student → Timetable & Attendance** (`/student/timetable`, `student.timetable`): Today with **Now** / **Next**, the week grid, and attendance: this month %, present/late/absent/excused, warning below 75%, last 30 days, last-90-days line.
- **Student dashboard → Due today & next 7 days**: homework not yet submitted (or returned) appears as kind "Homework" (Start → `/student/homework`).

## Homework history and family visibility on 19 December 2026

- Students can search homework by title or subject across their class and section. The To do, Submitted and Marked counts cover all matching work. Each page returns 25 summaries. Opening an assignment loads its instructions and the student's own submission.
- Teachers can search their assignments and the marking roster. The submitted, marked and late counts cover the class across all roster pages. Opening a student loads that answer. Returning work sends it back to To do with the teacher's feedback. Marking a resubmission makes the score and final feedback available to the student.
- Parents can open **Class homework** on Today or This Week for the selected, verified child. The open and overdue counts include returned assignments. Submitted counts work awaiting marking. Marked work shows the teacher's score. Each list previews up to five assignments. **Refresh homework** updates these figures independently of the daily AI digest. [Family home on UAT](https://pilvidya.uat.pluginlive.com/parent)
- The live parent query is restricted to the parent dashboard service. It checks the verified family link and uses the child's school, class and section to find assignments. Its response contains summaries and marks. The student's answers, attachments and written teacher feedback stay in the student and teacher journeys. [Application release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/441f4e5d2680fe45d87a9b3052eaa44f4cba31f5)

## Teacher homework action filters on 28 December 2026

- `/teacher/homework` combines a title or subject search, class picker, and **Needs marking**, **Due today**, and **Overdue** filters. The query and counts are filtered on the server before pagination, and changing a filter resets the page.
- **Needs marking** contains assignments with submitted work. **Due today** uses the Asia/Kolkata calendar day. **Overdue** contains an assignment past its deadline when an eligible learner in the assigned class or section has not submitted it or has work returned for revision. An assignment with every eligible submission recorded does not appear as overdue.
- `teacher_homework_history_page(search, page, size, filter, class)` limits a page to 50 assignments and returns the page, filtered total, and marking counts together. The older three-argument function remains and delegates to the unfiltered view for existing callers.
- Migration `20261228101000_teacher_homework_filters.sql` is applied on UAT. Both signatures are executable by `authenticated` and revoked from `anon`.

## Teacher timetable validation (2026-11-18)
- `/teacher/ops#timetable` keeps each period's mapped subject teacher rather than stamping the saving teacher on every period.
- UI and `teacher_replace_timetable_slots(uuid,jsonb)` reject assigning the same teacher to another class at the same day/period in that school. Duplicate day/period slots and invalid periods are rejected; selected teachers must belong to the school.
- Migration `20261205010000_timetable_subject_teachers.sql` is applied on UAT. The `51c60207` frontend was deployed after verifying the database function already matched. See [release and validation results](pilvidya-reports-downloads-and-dropdowns.md).

## Timetable generator and school timings (UAT `bec4b3e4`, 7 December 2026)
- **Generate timetable** (`/teacher/ops#timetable`) builds the week in the browser (`buildTimetable` in `frontend/src/lib/timetable.ts`). It no longer calls the `timetable-generate` edge function. That call took 40–50 s, and the browser dropped it on a second click ("Failed to send a request to the Edge Function"). The function is still deployed but nothing calls it. Generation is instant and gives the same result for the same inputs. It spreads each subject across the days, puts heavier subjects first, and skips any period where the subject's teacher teaches another class. Periods it cannot place are listed in the toast.
- **School timings** are editable: first period start, period length, periods per day (1–12), gap between periods (0–15 min), interval and lunch (after which period, and how long). Changing any of them re-times every period. The day must end by 18:00. The interval and lunch start as soon as their period ends, and the gap between periods applies only between back-to-back periods. The grid shows Interval and Lunch columns with their times. Timings are not stored separately: `start_time` and `end_time` on each saved slot are the record, and `inferTiming` reads the timings back from them. The smallest gap between periods is taken as the gap, the longest remaining gap as lunch and the next as the interval.
- **Conflict check on a saved week.** It uses that class's own subjects and counts (`subjectsFromSlots`), not the form's default list. Before this, a saved "Mathematics" week showed "Math 0/6". A clash with another class is one line per teacher and class. In the demo school, Class 3-A's only subject teacher is also timetabled in Class 9-A for every period. That is a real data clash, so Generate cannot place 3-A's periods.
- Checks: unit tests `frontend/src/test/timetableTiming.test.ts`; UAT browser check `~/pilvidya-checks/qa-31-34/timetable.cjs`, which does not save. [Changes](https://github.com/PluginLive-Technologies/eduspeak-india/compare/119177a5...bec4b3e4)

## Data (migration `20261118200000_homework_and_student_timetable.sql`)
| Object | What | Access |
|---|---|---|
| `homework` | school, teacher, class_level, section (null = whole class), subject, title, instructions, attachment_path, due_at, max_marks, cancelled_at | read: `can_see_homework` (student of that class/section, the teacher, school admin/principal); insert: own teacher school; update: owner or school admin |
| `homework_submissions` | text_answer, file_paths[], status submitted / returned / marked, is_late, marks, feedback, marked_by/at; unique per homework + student | read only (student own, staff who manage it); writes only via the functions below |
| `submit_homework(p_homework, p_text, p_files)` | files must be under `homework/<hid>/<student>/`, max 5; blocked once marked | student |
| `mark_homework(p_submission, p_marks, p_feedback, p_return)` | marks ≤ max_marks; return needs feedback | `can_manage_homework` |
| `homework_roster(p_homework)` | every student of the class with their submission | manager |
| `student_timetable()` | the signed-in student's `timetable_slots`; if the student has no `class_id`, all sections of their grade (page says so) | student |
| `student_due_homework(p_days)` | due-list items for the panel | student |
| Storage | bucket `pilvidya`, prefix `homework/<hid>/<student>/…`; policies "homework files read/write" via `homework_file_ok(name, write)` | student writes own folder; teacher/student read via signed URL |

Attendance on the student page reads the student's own `attendance_records` (last 90 days). Present + late count as
attended; excused is left out of the percentage.

## Gotchas
- Students see "Your school has not published a timetable" when staff have not added periods for their class (School Operations → timetable).
- Students without a `class_id` see every section's periods of their grade.
- Checks: `~/pilvidya-checks/homework/` (`homework-test.sql` 23 DB checks rolled back; `ui-check.cjs` stubbed; `live-check.cjs` + `seed-live.sql` + `cleanup-live.sh` for a live UAT run).
- PROD: none (no aividya PROD).
