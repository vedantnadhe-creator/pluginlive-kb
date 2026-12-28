# aividya — Student learning journey: Curriculum, Subject Lessons, My Portal, Foreign Languages (UAT build `6453de07`, 2026-12-12)

The UAT release on 19 December 2026 added paged topic pickers, assessments and live class lists. [Student and teacher pagination](pilvidya-portal-pagination.md)

## Which page is which
- **Curriculum** (`/student/curriculum`): the student's own syllabus, fixed to their board and class (`curriculum_content` + `curriculum_topics` + `student_curriculum_progress`), with topic progress and Robo mastery vs target. Teacher uploads (`student-360` `portal_content`) appear in a **From your teachers** section grouped subject → topic ("Whole subject" for uploads without a topic), inline under the matching topic row, and as a count on each subject card.
- **AI Topic Lessons** (`/lessons`; `/topic-lessons` is an old alias, not in the menu; renamed from Subject Lessons 2026-11-13): AI topic lessons (`generate-topics`, `topic-lesson`, `topic-media-catalogue`) incl. YouTube video picks; any board/class can be picked; no teacher content, no progress. **Gated by menu key `student.lessons`** (since a4d3a202, 2026-11-17; the menu entry had been hidden and is restored): principals switch it in *Teacher → School Admin → Menu access*, platform admins per school in *Admin → Plan Menus* (school selector). `generate-topics` and `topic-lesson` enforce it server-side via `_shared/lesson-access.ts`: a student call needs a valid `student_profile_id` + `session_token` and `student_menu_enabled(student,'student.lessons')`; staff calls need a JWT with admin/principal/hod/teacher/trainer role; anonymous → 401, switched off → 403. Subjects & Topics uses the same switch for AI starter lessons/quizzes.
- **AI content reuse:** quizzes, mock tests, labs, competitive questions, FL packs and flashcards are stored once and reused across students, never repeated for the same student — see `pilvidya-ai-content-reuse.md`.
- **Subjects & Topics → Lessons button** (a4d3a202): expands the topic's lesson choices inline directly under that topic (`aria-expanded`, panel `topic-lessons-<id>`); before, the list rendered after the whole topic list so the button looked dead. Each choice requests its own subtopic lesson (`topic-lesson` mode standard, cached in `topic_lesson_cache`; first uncached open takes ~20–40 s).
- **My Portal** (`/student/portal`): published curriculum lessons + the school's teacher uploads for the student's board/class, **My goals**, completion and subject progress.

## Student messages and progress

On UAT, **Messages → School messages** loads notices for the signed-in student. Opening a notice marks it as read. **Clear** marks all of the student’s notices read. **Contact your teacher** sends a question directly to the school’s teacher queue. Students can reopen their questions and teacher replies here. [Student Messages](https://pilvidya.uat.pluginlive.com/student/messages)

After an assessment, **Your progress so far** includes earlier answers and totals recorded under the subject’s identifier or board-specific name. **My Progress** uses the same subject names for recent tests and trends. For ICSE learners, work saved as `computer` appears under **Computer Applications**. The trend chart groups up to the latest 50 tests into eight seven-day periods or six calendar months. Each test contributes to one period per chart, and accuracy uses the number of questions answered correctly divided by the total number of questions in the period’s tests. [Student progress](https://pilvidya.uat.pluginlive.com/student/progress)

**My Progress** labels all six views on phones and shows which view is selected. Small screens use two rows so students can reach **Trends**, **History** and **My subjects** by name. [26 December UAT release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/7bdb657f3c9a2c57641c5296cc9ca795b2f53164)

The release check used a dedicated Class 10 ICSE student. All 32 student destinations opened on desktop Chromium and emulated Android. The student reopened a completed school lesson, its subject catalogue and the expected saved assessment result for each of 16 subjects. A newly submitted Computer Applications paper scored 100%, and the scheduled Foundation mock showed 20%. The weekly and monthly accuracy charts matched the underlying test history. The student also reopened a school teacher’s reply on both devices.

The UAT catalogue has 72 globally mapped ICSE Class 10 topics across nine subjects. On 26 December 2026, those topic IDs had zero linked published curriculum lessons and zero linked global question-bank items. The subject checks used the test school’s published lessons and assessments.

## Student privacy and resilient AI requests (UAT `bf2c4a96`, 2026-12-28)

- **Test Series is private for learners.** `test_series_results(item_id)` returns a signed-in student only their own
  `{ score }`. It does not return a class rank, cohort size, percentile, another learner's id or name. School staff keep
  their scoped result board, including those fields, for academic follow-up. `/student/test-series` therefore shows the
  learner's own best score only.
- **The former comparison deep link is safe.** `/student/progress#compare` remains supported for bookmarks but is labelled
  **My subjects** and is built only from the learner's already-loaded subject progress. It makes no peer-result query and
  has no ranking or comparison language.
- **Ask AI has a hard client deadline.** AI Coach aborts the browser request after 35 seconds through `invokeEdge`'s
  authenticated direct transport (the Supabase functions SDK does not honour an `AbortSignal`). The selected subject and
  topic remain in place and the learner gets a plain retry message rather than a raw Edge Function error. The service
  keeps its 12-second provider-attempt and 30-second interactive-request budgets; question generation has the same
  bounded interactive request path.
- **Robo board payloads are provider-compatible.** The generated board response uses one display-content shape with
  optional table rows rather than a strict JSON-schema `oneOf`, which some providers reject.
- **Small-screen fixes:** curriculum cards may shrink without horizontal overflow, the Due Today refresh control retains
  its label, and the Today primary touch target is at least 44 px.
- **Release check:** the deployed student privacy screen contained no ranking language; when the lesson service was
  unavailable, AI Coach showed its retry state in about 3.5 seconds with no raw function error. See the
  [UAT release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/bf2c4a9668847bdf15e3769501b6e801676a76e4).

## Assigned MCQ assessment integrity (UAT `015cca3e`, 2026-11-30)

- An assigned MCQ opens through the authenticated `assessment-attempt` Edge Function, not a browser read of
  `assessment_assignments` / `question_bank`. It confirms that the JWT belongs to the assigned learner, the assessment
  is published, school scope and deadline are valid, and every published question id is valid for that school.
- The initial response contains only question text, options and difficulty. Answer keys and explanations remain on the
  server until `submit`; the function validates answer indexes, scores against the server-side bank, records status and
  score, then returns the reviewed questions. The student UI shows a secure-submission state while this completes.
- Learners no longer have direct `question_bank` access or an answer-key offline cache. Teachers retain scoped bank
  access; assessment owners and platform admins retain scoped assignment management. Descriptive/video submissions
  remain available through the explicitly limited written-assignment path.

## Teacher uploads → students
- Teacher → Lesson Content → Upload (`TeacherContentUploadPanel`) inserts `teacher_content` (`pending_review`, unpublished) → the teacher Approves then Publishes (`teacher-360` `manage_content`, own school only; admins any).
- Students see approved + published rows for their board (aliases cbse/CBSE…), class and school (or `school_id` NULL) in Curriculum and My Portal; Start opens `/student/lesson/teacher/<id>` (written notes = `body_markdown`, quiz = `quiz`).
- Subject-wide uploads (no topic) are listed; uploads store the subject **name** ("Mathematics"), curriculum rows the **id** ("mathematics") — compare via `SUBJECTS`.
- UAT fixes 2026-11-13: `teacher_content` had no `body_markdown` / `extracted_text` (written lessons were saved as links, notes in description, quiz dropped) and its `content_type` CHECK allowed only pdf/video/link/image/document (lesson/ppt/doc/xls failed). DB-Scripts `…__teacher_content_lesson_text_columns`, `…__teacher_content_type_lesson_office`; PROD pending.

## Goals
- One row per student and subject in `goal_target (student_id, subject name, target_percent)`; written by the student (RLS `current_student_profile_id()`), read by teachers, parents, Robo Teacher.
- My Portal **My goals** (`PortalGoalsCard`): every subject of the class (`getCurriculumSubjects`), target input, current = Robo Teacher mastery (avg of last 5 classes, `robo-teacher get_coach`) else practice/mock accuracy (`student_progress`), "N points to your X% goal", lessons done.
- Dashboard Learning Goals uses accuracy % (was a correct-answer count); gap is green only when reached.
- `components/ui/progress.tsx` track is `bg-muted` (theme `--secondary` is blue, so empty bars looked full).

## Foreign Languages
- Languages come from `foreign_language_catalog` (falls back to `lib/foreignLanguages.ts` only when the table is empty): 10 on UAT incl. Korean (`ko`) and Indonesian (`id`), added 2026-11-13.
- A **Foreign Language** (2nd/3rd language) subject card shows on Curriculum and AI Topic Lessons for Class 6–12 (CBSE/ICSE/State) and every IB class (`offersForeignLanguage` in `subjectMatrix.ts`); it opens Foreign Languages. It is not in the topic-mapped subject list (mock tests, practice, teacher mapping).
- Curriculum YouTube videos: `curriculum-videos` → `_shared/video-verification.ts` maker (deterministic) + checker (`pl` gateway, Gemini). Query from `lib/foreignLanguageVideoScope.ts`: `Learn <language> <CEFR> <topic> <beginners|intermediate|advanced> lesson`. For CEFR scopes the maker accepts topic word stems (5 letters) and level words, and the checker does not require a board/class mention. Results cached in `topic_media` for 7 days. UAT 2026-11-13: French A1 / Spanish A2 12 approved each (was 0).

## Teacher material opens
- The lesson page calls `record_material_view` (open, then completed) → `teacher_content_views`, used by Teacher Growth. See `pilvidya-teacher-growth.md`.

## Dashboard: Due today & next 7 days (UAT `121e7e94`, 2026-11-13)
- `StudentDueTodayPanel` on `/student`: counters Overdue / Today / Next 7 days / Fees to pay (₹), type chips with counts; both drill down. Items grouped Overdue → Today → Next 7 days → No due date; tap opens Start (assessment `/assessment-submit/<id>`, test `/student/test-series`), Pay (`/student/fees`), Open (Robo `/student/robo-teacher?subject=&topic=`, simulations, tasks `/student/progress`).
- Data: `student_due_items(p_days)` (SECURITY DEFINER, `current_student_profile_id()` + own school/class): pending/in-progress assessment assignments, chat sim assignments not scored (`sim_assignments` + `sim_attempts`), test-series items (class in `class_levels`), fee invoices not paid/void with amount left, school events (audience all/students/class_N), live classes, `student_learning_tasks` not completed. Overdue window 60 days. Robo assignments (not done) and spaced revisions come from `robo-teacher get_coach` (`lib/dueItems.ts roboItems`).
- Fixed: `trg_emit_alert_scan()` read `NEW.school_id`; `assessment_assignments` has no such column, so every assignment insert failed (none on UAT since 2026-10-22). Now `to_jsonb(NEW)->>'school_id'`.
- No homework table exists; library returns / transport dues not included.

## Student Today and Progress summary (UAT 104a20c9, database 2026-11-15)

- `/student` is the student's single home: it opens on the next best action, due work, fees, weekly activity, resume items, weak topics and a question of the day instead of the former multi-dashboard landing experience.
- `/student/progress` reuses the same learning summary so streaks, recent activity and weak-topic recommendations do not disagree between screens.
- `public.student_learning_summary(uuid)` is the scoped RPC used by the browser and `parent-weekly-insights`. It accepts the student's profile id only when the caller is the student, linked parent, same-school teacher or platform admin; the service role is allowed only for already-authorised edge functions.
- The RPC counts a learning day only for a real action (answer, completed topic/quiz, homework submission, assessment, Robo class or practice), uses India time for streaks, and returns resume items, weak topics, subject trends and a class/board-matched question of the day.
- `public.topic_lesson_cache` is an RLS-protected service-role cache used by `topic-lesson`; students do not receive direct table access. `student_question_history.created_at` and `sqh_student_created_idx` support the summary's recent-activity queries.
- The migration is recorded in DB-Scripts as `EduSpeak Postgres Migration/20261115T125311Z__pilvidya_student_today_learning_summary.sql` (`19dfd1f`); UAT is applied to `eduspeak_uat`, DEV is hosted Supabase, and PROD remains pending.
- After applying this migration or any new RPC on UAT, run `NOTIFY pgrst, 'reload schema';` and verify the authenticated student path. The live check for student `9820065335` returned RPC HTTP 200 with no page errors or failed requests.

## Tests
- `~/pilvidya-checks/due-items/` — `due-items-test.sql` (rolled back), `ui-check.cjs` (LIVE=1 for live), `seed-live.sql` / `cleanup-live.sql`.
- `~/pilvidya-checks/student-journey.cjs` (BASE=UAT URL; 16 checks: upload→approve→publish, My Portal + Curriculum listing, Start for teacher and curriculum lessons, written notes, goals, languages, French videos).
- Homework (Student → Homework) and Timetable & Attendance (Student → Timetable & Attendance): see `pilvidya-homework-timetable.md`.

## Curriculum topic page = 5-step learn flow (UAT 2e1d2b71, 2026-11-15)

`components/student/TopicLearnFlow.tsx` (+ pure helpers `lib/topicLearnFlow.ts`) replaces the old long topic page.

- **Steps**: Learn (lesson split by `####` sections, one per screen, "Listen" via Robo Teacher TTS in the subject's
  language) → Example (AI `examples` from topic-lesson, previously discarded) → Key points (the lesson's "Key Points"
  list + summary) → Quiz (one question at a time, Check answer → why; "Different questions" = fresh AI set) → Done
  (score, Revise with Robo Teacher, Ask AI Coach, Quiz again, mock test for Class 6+, Print or save notes). Steps
  without real content are skipped.
- **Only real content**: the fallback pack's template lesson / quiz (`mappedTopicToContentRow`) is never displayed —
  skeleton while generating, one automatic retry, then "This lesson isn't ready yet · Try again". Removed for students:
  template takeaways, coaching tips (invented institutes), case studies, study materials, study meter, YouTube-API
  button, Regenerate / Create more / AI PDF search, duplicate PDF + mock-test buttons, prerequisite tip (it compared
  rows across subjects).
- **Language subjects** (tamil, kannada, marathi, …) request the AI lesson and quiz in that language and get larger body
  text; "AI starter lesson" chip only when no published lesson exists (`mapped_only`).
- **Notes**: browser print of `#topic-print-notes` (index.css print rule) replaces the jsPDF export, which could not
  render Indian scripts.
- **Progress fix**: `saveTopicProgress` sent the curriculum_topics id as `curriculum_content_id` for mapped topics →
  FK 409 → progress for curriculum-table topics never saved. Now null for mapped rows; quiz scores save.
- Live check: `~/pilvidya-checks/student-9820065335/learnflow-live.cjs <Subject> "<Topic>" <tag>` (screenshots in `flow/`).

## Student menu: Today · Learn · Practise · Ask · Me (UAT `893fa43b`, 2026-12-05)
- 19 visible items (was 25). Sections: Today (Today, Timetable), Learn (Subjects & Topics, Library, Robo Teacher, AI Topic
  Lessons, **Skills & Labs**), Practise (Homework, Assessments, Written papers, Test Series, Practice, Mock Tests,
  Competitive Exams from Class 9), Ask (Ask AI, Ask Your Teacher), Me (My Progress, My Lessons & Goals, Fees).
  `RoleNavSidebar` orders student sections explicitly.
- English Lab, Foreign Languages, Science Labs, Simulations, Skill Projects and Aptitude Lab are `inMenu: false` (section
  `Skills`) and open from the new hub `/student/skills-labs` (`StudentSkillsLabs.tsx`), which lists the `Skills` items from
  `roleNav` with the same school switch (`schoolOff`) and plan lock (`isEnabled`). Their routes stay plan-gated
  (`planGatedItemForPath`). Robo Teacher changes (quick class, Continue, assignment roster): `pilvidya-robo-teacher.md`.

## My learning hours (UAT `764f426b`, 2026-12-08)
- My Lessons & Goals shows **My learning hours**: This week (from Monday) / This month / This quarter (calendar) /
  Overall, IST, with a bar per activity: Learn (Subjects & Topics, Library, Robo Teacher, AI Topic Lessons, Skills & Labs
  incl. its six skill pages), Practise (Homework, Assessments, Written papers, Test Series, Practice, Mock Tests,
  Competitive Exams), Ask (Ask AI, Ask Your Teacher). Page → activity map: `frontend/src/lib/learningTime.ts`.
- `useLearningTimeTracker` (AppLayout, signed-in students only, not admin previews) counts 15 s ticks while the tab is
  visible and the student interacted in the last 2 min or audio/video is playing; sends every 60 s, on page change and on
  hide. Server `log_learning_time(activity, seconds)` accepts ≤ 120 s per call and never more than the real time elapsed
  since that student's last report; daily cap 16 h; table `student_learning_time` (own rows readable only).
  `my_learning_hours()` returns totals + per-activity seconds. History starts at deployment.
- Learning days / streak (`student_learning_summary`) now count a day with ≥ 1 min of learning time instead of
  `student_daily_activity` (written only by demo seeds).

## Analytics corrections (UAT `4087b51e`, 2026-12-08)
- Built-in dashboards (`class-performance`, `student-dashboard`, `parent-dashboard`, `admin-dashboard`) are computed per
  viewer by `dashboard_live_panels(slug)` (teacher school / self / linked children / platform admin); they were typed-in
  JSON (68/61/74, 88%, 86%). Custom dashboards are labelled "Static". Global (school_id NULL) dashboards are now readable
  by the matching role (they were admin-only, so staff saw "No dashboards yet").
- Principal morning brief: fees outstanding = unpaid part of pending + partial invoices; late = present; IST date;
  "Open alerts" removed (read a non-existent table).
- HPC prefill: assessment % = correct/total (older rows store a raw count in `score`); term dates from the school's own
  terms (fallback Jun–Nov / Dec–Apr). `report-card-generate` no longer invents per-standard scores; grade entries limited
  to the report period.
- Superseded by UAT `64f41d44`: the subscription-status SWOT page was removed, SWOT generation now uses real
  result data, and admin test figures come from test history; see the next section.
- Checks: `~/pilvidya-checks/learning-hours/{dryrun.sql,analytics-dryrun.sql,live.cjs}`.

## SWOT from real results, admin SWOT page removed, admin tests from history (UAT `64f41d44`, 2026-12-08)
- `/swot` reads `swot_item` + `swot_report`. Writers: `generate_student_swot(student)` (the student, their teacher, admin)
  and `generate_school_swot()` (teacher's students; principal/HOD whole school, ≤ 600) → `_build_student_swot`. Rules
  `rules-v1-2026-12-08`, no AI: subject average (exam marks + completed assessments via `_assessment_pct` + Robo Teacher
  mastery, last 12 months, ≥ 2 results) ≥ 75 Strength, < 50 Weakness, 50–74 Opportunity ("Improving" when last 30 days ≥
  earlier + 5); Threats: subject dropping ≥ 10 points, attendance < 75% (≥ 10 days, last 60), ≥ 3 homework overdue.
  Students' own SWOT is built on first visit ("Update my SWOT"); staff have "Rebuild from latest results".
  `score_snapshot` (outcome scores) stays empty — needs learning outcomes.
- The held `ai-swot-classification` / `ai-swot-report` / `ai-swot-scoring-engine` write the unused `swot_classifier` /
  `swot_reports` tables; nothing calls them — they stay held.
- Admin "SWOT Analytics" page (`/admin/swot-analytics`, subscription status relabelled) removed; the path redirects to `/swot`.
- Admin dashboard tests/accuracy are derived from `student_test_history` (`progressFromHistory`); `admin-dashboard-data`
  no longer returns `student_progress` (mostly demo seed: 592 "tests" vs 62 real). Check: `~/pilvidya-checks/learning-hours/live-swot.cjs`.

## Student journey flow fixes (UAT `6453de07`, 2026-12-12)

- **One clear next action:** `/student` now recommends work in this order: overdue, due today, a resumed topic, a weak
  topic, work due this week, then a weak subject's one-tap practice. With no relevant work or learning history it starts
  a 5-minute Robo Teacher class instead of sending the learner to an unfiltered subject list. The weak-subject action
  passes `?subject=<id>&start=weakest` to `/practice`; Practice preselects a topic so the learner can start immediately.
- **Fees are not learning work:** fee invoices remain in the distinct **Fees to pay** total. They do not increase the
  Overdue, Today or Next 7 days learning counters or appear when a learner drills into those time buckets.
- **Ask AI starts with the question:** `/ai-coach` is labelled **Ask AI** for students and has a free-text question box.
  It makes a conservative subject guess from the learner's own subjects, lets the learner change it, and opens `/tutor`
  with the question, subject and the learner's class. This avoids the former subject → topic → class gate for a simple
  doubt. Its strengths (>=70%) and support areas (<60%) are mutually exclusive and are calculated from real completed
  `student_test_history`, not seeded `student_progress` totals.
- **Less waiting and better ordering:** Subjects & Topics puts core board subjects before electives, offers an unopened
  core topic first, and warms one mapped-only suggested lesson in the background. The first uncached lesson now says that
  it is being written and may take about 15 seconds instead of leaving an unexplained spinner.
- **Phone navigation and plain language:** the bottom tabs are **Today · Learn · Practise · Ask · Me**. Ask includes Ask
  AI and Ask Your Teacher; Skills & Labs sits within Learn; SWOT sits within Me. Route titles use the same vocabulary
  (Practice, Mock Tests, Ask AI, Competitive Exams), and the former "Doubt Desk" heading is **Ask Your Teacher**.
- **Honest empty/offline states:** the offline shortcut only appears while the browser is actually offline. Foreign
  Languages opens on a language with lessons for the student's board/class when available and lists ready alternatives
  if the chosen language has none. Unassigned chat simulations explain that a teacher assigns them and offer a 5-minute
  Robo class or science lab. SWOT hides implementation rule ids and rank numbers, showing a short human-readable evidence
  basis instead (for example, "Based on 3 results").
- **Release verification:** the focused `studentToday` and curriculum-detail tests pass (16/16). The Today test supplies
  the same React Query context the application uses, because its Indian-language entry component queries data on render.

## Chat simulation feedback and report (UAT `7cdd1182`, 2026-12-13)

- A student still enters assigned chat simulations from **Skills & Labs → Simulations** (or the direct route
  `/student/simulations`). After completing an attempt, **Feedback** shows only that student's debrief and the existing
  teacher-review request control.
- Feedback now includes **Print / save PDF**. It opens a separate escaped report document containing the simulation
  context, score/review state, strengths, growth areas, rubric feedback and next step; it does not expose the hidden
  pack specification or any other student's information.
