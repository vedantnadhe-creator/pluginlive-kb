# PilVidya (aividya) — Learning programmes

Live on UAT `69744620` (2026-11-12). Migration `20261117170000_learning_programmes.sql` (DB-Scripts `4b2f82f`).
Tests: `~/pilvidya-checks/chatsim-e2e/programmes-e2e.mjs` (API, 37 checks incl. refusals) and `/tmp/pvqa/prog-ui.cjs` (browser, 19 checks).
Plan menus: Advanced+ for test series, doubt desk, skill projects, science labs (student) and test series, doubt desk, skill reviews (teacher);
every plan for progress cards and teacher development.

## Test Series (`/teacher/test-series`, `/student/test-series`)
- `test_series` (school, title, exam_type NEET/JEE_MAIN/JEE_ADVANCED/CET/CUET/FOUNDATION, class_levels) + `test_series_items` (title, stage chapter/combined/full/foundation, subject for foundation, scheduled_on).
- Students see series for their school and class (RLS via `my_student_scope()`); tests open on/after their date.
- Competitive tests open `/competitive-exam?exam=&mode=actual_mock&series_item=`; the attempt saves `summary.series_item_id`.
- Foundation tests (Classes 6–10) open a mock with the scheduled item’s ID. The best mock score linked to that item determines the learner’s result. For attempts saved before 8 December 2026 at 03:00 UTC, an unlinked mock can qualify if it matches the subject, the item already existed, and the attempt fell on the scheduled date or one of the following seven days. Linked scores take precedence. [UAT scoring migration](https://github.com/PluginLive-Technologies/DB-Scripts/commit/859513a543a8051fe9e17976f6c79acbf7c94ed2)
- `test_series_results(item)`: best score per student, `rank()` and `cume_dist()` percentile within the school. Staff of the school see names; a student sees only their own row; other schools get `forbidden`.

## Doubt Desk (`/student/doubts`, `/teacher/doubts`)
- **Ask** uses the Doubt Desk plan and family AI-learning consent. **Still stuck? Send to my teacher** puts the question in the school’s teacher queue. **Messages → Contact your teacher** also reaches that queue directly, including when AI learning is off. AI questions and direct teacher messages share a limit of 20 per student in a rolling 24-hour period. Staff viewing as a learner have read-only access.
- Teachers of the school (or `is_teacher_for_student`) read and answer; trigger `doubt_answer_guard` allows only the teacher answer to change and stamps status/answered_by/at.

## Holistic Progress Card + Skill Passport (`/student/progress-card`, `/parent/progress-card`, `/teacher/progress-cards`)
- `hpc_entries` (student, academic_year `YYYY-YY`, term1/term2, source self/peer/parent/teacher, author, ratings on 6 domains × beginner/proficient/advanced, strengths, to work on).
- `hpc_guard` enforces: self = own; peer = classmate in the same school and class (not self); parent = verified linked child; teacher = student in the teacher's school.
- `hpc_card()` returns all sources with peer authors hidden, for the student, a linked parent or school staff. `my_classmates()` lists peers.
- `skill_passport()` = approved skill projects + completed Robo classes. Printable.

## Skill Projects (`/student/skills`, `/teacher/skill-reviews`)
- 6 `skill_modules` labelled with the CBSE skill module they align to (AI, Coding, Financial Literacy, Design Thinking for 6–8; Data Science, Mass Media for 9–10), 3 projects each. No 11–12 modules yet.
- `skill_project_submissions`: student writes the work (status forced to submitted, approved work locked); teacher can only set status/feedback.

## Teacher Development (`/teacher/development`) — hub since UAT `2200f71a` (2026-12-04)
Full detail: `pilvidya-teacher-growth.md` § Teacher Development hub. Summary:
- 9 `teacher_micro_courses`: 4 `platform` (AI in the classroom, Robo classes, chat simulations, competency-based assessment)
  + 5 `pedagogy` (better questions, checking understanding, differentiation, clear objectives & pacing, multilingual classrooms / NEP).
  Each has `skill_keys`, `cpd_hours` (1) and a `practice_task`.
- `teacher_micro_course_catalog` view (staff only) hides answers. `submit_micro_course_quiz()` grades on the server and sets
  `passed_at` only; the certificate (`AVS-<code>-<yymmdd>-<6>`) is issued by `submit_course_practice()` after the teacher's
  classroom reflection. `teacher_course_progress` is SELECT-only for clients; lessons are saved via `mark_micro_course_lesson()`.

## Classes 1–5
- 127 CBSE global `curriculum_topics` (school_name 'NEP foundational defaults'): English, Hindi, Mathematics for 1–5, EVS for 3–5. Competency-style topic names, not textbook chapters.
- `CLASSES`, `PUBLIC_MIN_CLASS` (1) and `resolveNep2020ClassLevel` (min 1) now allow Classes 1–5.

## Science Labs (`/student/labs?lab=ohm|pendulum|lens|indicator|atom`)
- Front-end only, computed from textbook formulas: Ohm's law (I = V/R, P = VI), pendulum (T = 2π√(L/g), Earth/Moon/Mars), convex lens (1/v − 1/u = 1/f, Cartesian signs, ray diagram), indicators (litmus, phenolphthalein, turmeric by pH), 3D Bohr atom Z 1–20 (shells 2,8,8,2, valency).
- Curriculum topic rows show a Lab button when the subject is science/physics/chemistry and the topic matches (`lib/scienceLabs.ts`).
