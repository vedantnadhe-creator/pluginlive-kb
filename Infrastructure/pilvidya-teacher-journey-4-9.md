# Aividya / PilVidya — teacher journey 4–9 (leave & cover, plan reviews, HPC prefill, languages, workload, parent WhatsApp)

LIVE on UAT since 2026-12-06 as `f25a68ba` on `feat/indian-language-programmes` (feature branch `feat/teacher-journey-4-9`).
PROD: not deployed. SQL: `supabase/migrations/20261206120000_teacher_journey_4_9.sql`
(DB-Scripts `EduSpeak Postgres Migration/*__aividya_teacher_journey_4_9.sql`). Follows `pilvidya-teacher-first-week.md` (1–3).

| # | Feature | Where | Backend |
|---|---|---|---|
| 4 | Teacher → parent messages (My Class, Wrap up) also go to the parent's WhatsApp | automatic; parents can switch off "Messages from teachers" in alert preferences | `send_parent_message` inserts `whatsapp_outbox` (template `teacher_message`) unless `alert_preferences(alert_type='teacher_message')` is disabled / WhatsApp off → `outbox.dispatch` event → `whatsapp-send` |
| 5 | Leave & cover | `/teacher/leave` (menu Today → Leave & cover) | `teacher_leave_requests`; `teacher_request_leave`, `teacher_cancel_leave`, `school_leave_requests`, `school_decide_leave` — approval puts every timetabled period (Mon–Sat) of the leave days into `teacher_substitutions` with the free colleague who has the fewest covers that day (principals excluded); none free → `unassigned`. Substitute gets a notification; cover shows on their My Day. |
| 6 | Lesson-plan review + observation | teacher: School Operations → Lesson plans → My saved plans → Submit for review; leaders: `/teacher/plan-reviews` | `lesson_plans.review_status` draft/submitted/approved/changes_requested, `planned_for`, `review_note`; trigger `trg_lesson_plans_review_guard` (no self-approval, fills `school_id`); `teacher_submit_lesson_plan`, `school_review_lesson_plan`, `school_lesson_plan_queue`; "Observe this lesson" → `lesson_observations.lesson_plan_id` |
| 7 | Progress Cards prefill | `/teacher/progress-cards` → choose class → Prefill from evidence | `hpc_class_evidence(class, from, to)`: learning = exams + tests (≥75 advanced, ≥45 proficient), responsibility = homework handed in (≥80 / ≥50 %), wellbeing = attendance (≥90 / ≥75 %); other 3 domains left to the teacher. Saves `hpc_entries` (source teacher) with an evidence note. |
| 8 | Teacher shell in Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi | sidebar language picker (teacher) | `frontend/src/lib/uiLanguage.ts` — sidebar sections + items, All tools, Home/Logout, My Day headings, Wrap up/Take attendance/Next topic/Teach; other screens stay English (fallback) |
| 9 | Teacher workload | `/teacher/workload` (School, leaders only) | `school_teacher_workload()`: periods/week & today, cover this week, leave, homework to mark, classes, plans waiting; load = periods + 2×cover + homework÷10 |

## UAT config
- `app_event_types.outbox.dispatch` **enabled** on UAT 2026-12-06 (outboxes were empty). With no MSG91 /
  WhatsApp token on UAT, `whatsapp-send` records `sent_stub`; adding the keys makes the same flow deliver.
- Test teacher `e2e5.tn.t3@example.com` (no timetable) exists as the free substitute.

## Verified on UAT
`~/pilvidya-checks/teacher-journey-4-9/e2e.cjs` (31/31): Tamil/Hindi shell + persistence; leave request →
principal approves → 7/7 periods covered by TN3, on TN3's My Day and Leave page; plan submit → changes asked →
resubmit → approve → observation prefilled and linked; Class 8 prefill saves 10 teacher entries with evidence
notes; workload table; My Class message → WhatsApp row dispatched (`sent_stub`) and parent opt-out stops it.
Regression crawls principal 28/28, teacher 26/26, student 20/20. Unit tests: uiLanguage, hpcPrefill, roleNav.tools.
