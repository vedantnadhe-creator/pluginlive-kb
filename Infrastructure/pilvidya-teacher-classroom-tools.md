# PilVidya (aividya) — Teacher classroom tools: Teach Mode, Portion Tracker, Worksheets

First released on UAT in `66fecda5` (2026-11-12). Menu items for teachers; plan keys `teacher.teach-mode`, `teacher.portion`,
`teacher.worksheets` are on for every plan. Migration `20261117160000_teach_portion_worksheets.sql`.

## Ask AI Coach history

Teachers open **My Lessons → Ask AI Coach → History** to reopen a saved answer or delete it. The list shows the teacher's 100 most recent saved questions. A failed history request shows **Reload history**. If the Coach answers but saving fails, the answer stays on screen with a warning. [Teacher Lesson Content on UAT](https://pilvidya.uat.pluginlive.com/teacher/lesson-content)

UAT build `8218db4a` adds the private `teacher_coach_questions` table. The Coach service saves answers. Each teacher can read and delete only their own entries. [Database migration](https://github.com/PluginLive-Technologies/DB-Scripts/commit/780e89ffd43836ab1b5dd4a76e2a81b688be99e5)

## Teacher-generated lesson videos

Teachers open **My Lessons → AI videos**, choose their lesson, optionally describe the scene and select **Generate video**. The clip is eight seconds. The video uses the board, class, subject and topic of the selected source lesson. [Teacher AI videos on UAT](https://pilvidya.uat.pluginlive.com/teacher/lesson-content?tab=videos)

UAT release `a5744213` prefers the platform **Gemini Secret Key** in **Admin → Provider API Keys**. The form displays **8-second clip with Google Gemini** after checking the key against Google's model catalog. Google charges the key's project when a teacher requests a clip. Google's paid video access and available quota are required. The admin's key test and the teacher's availability check use read-only model requests. Saving a replacement platform key takes effect on the next gateway request.

Existing Lovable jobs continue through Lovable. An installation with only the Lovable Secret Key can still create lesson videos through that provider. A Google request keeps its original provider on refresh or retry. If Google rejects a new clip for lack of quota, the teacher can submit a fresh request after quota returns. Temporary quota errors while checking an existing clip leave its Google job ID available for the next status check. Other jobs can proceed. If the result of submitting a paid request is unknown, the renderer pauses for operator reconciliation. Teachers can use **Check again** without losing their lesson and scene direction or **Open visual lessons** for narrated diagrams.

The render job tracks queue progress. Its lesson video starts as a private draft, changes to rendering, then becomes ready for review after the MP4 is saved. Returning to AI videos reconnects the teacher to the pending request. Retrying a lost response with the same request key reuses the job. Reviewers preview via a signed, browser-accessible link at **Admin → Video Approval**. Students can play the clip after approval for the matching school, board and class.

For an older lesson with an empty board, UAT build `8218db4a` uses the board on the author's teacher profile when the author requests the clip. The request requires a board, class, subject and topic before it can reach the renderer.

UAT verification covered a signed-in Class 10 ICSE Science teacher, the saved-key test and Google model lookup. An eight-second private test MP4 played for the teacher and, after administrator approval, for the matching Class 10 student. The Class 12 student was denied access. These playback checks used a locally created fixture.

On 27 December 2026 at 17:43 UTC, UAT rebuilt `a5744213`. The public build matched both GitHub branches. All 11 gateway and render-job tests passed. A signed-in UAT teacher saw **Google Gemini** and **Generate video** under **My Lessons → AI videos**. Google accepted the configured key for a read-only model lookup. The smoke test did not request a clip.

## Visual lessons for ICSE Class 10 Science

Teachers open **Plan & teach → My Lessons → Visual lessons**. The direct UAT entry is [Lesson Content](https://pilvidya.uat.pluginlive.com/teacher/lesson-content?tab=visual). The editor opens on ICSE, Class 10 and the Science subject group. The original starter lessons cover refraction in Physics, litmus in Chemistry and transpiration in Biology. Teachers can also select approved published school material with a board, class and subject.

A lesson has one goal, three to five named scenes, a source excerpt and page, section or timestamp for each scene, a prediction with a reveal and a distinct later question. Editable narration doubles as a caption. Teachers can translate an English draft, review the translation, save a draft and try it as a student. Publishing releases the reviewed version to matching board and class sections in that school.

Students open **Learn → Subjects & Topics → Visual lessons**. They can listen, study stills, play an approved video with chapter captions, or tap the diagram or caption for a hint. Asking a free-text question requires active AI-processing consent and uses the approved excerpt for that scene. If the model cannot supply a supported answer, the player shows the teacher's hint. Returning to a video restores the paused position. A student can study without recording a prediction when consent is absent.

**Project lesson** has a full-screen option and displays anonymous prediction counts. **Results** shows the recorded first answer for each eligible student and groups students by answer. The teacher can choose a subset of a wrong-answer group, edit the practice task, set its due date and schedule a fresh question. Students open their assigned scene in Visual lessons and take the later check in Assessments. A completed correct response shows **Improved**. Playing a scene creates no score.

The UAT release is `729559cd`. The migration is `20261227143000_visual_lessons.sql`. The authoring and learner endpoints are `visual-lesson-author` and `visual-lesson-student`. The teacher's school and the pupil's device session, class, board, consent and assigned roster govern access. Teacher preview and whole-class projection do not write pupil responses.

The release was checked on UAT with a synthetic Class 10 teacher and learner in all three science subjects. The learner’s incorrect refraction prediction led to targeted practice, a scheduled new question scored 1/1, and an **Improved** result for the teacher. A separate approved video test verified that returning from a diagram question restored the same playback position.

In UAT build `8218db4a`, opening a scene label pauses its video. **Return to scene** resumes a video that was playing. If the learner immediately pauses again, the player respects that choice. A playback failure that needs a retry shows a message with the next action.

On December 27, a signed-in UAT teacher reopened a saved Coach answer after reloading and deleted it. In a separate private visual draft the teacher played a signed clip, resumed it and paused it immediately. Seven teacher screens opened without an uncaught browser error or failed backend response. That smoke test preceded the Gemini video release described above.

## Try an AI activity and share it with colleagues

On UAT, open **Teacher → Simulations → New simulation**, choose the curriculum topic and select an approved lesson. Published and approved teaching material and principal-approved lesson plans can supply the source. The draft records the lesson used. An approved plan with a learning objective supplies the initial goal. Teachers can edit the goal, when to offer hints and the marking rubric. [Teacher Simulations on UAT](https://pilvidya.uat.pluginlive.com/teacher/simulations)

**Publish for colleagues** asks the author to complete the content-safety checklist. An activity based on a school-specific lesson can be shared only within that school. In **Assign**, the teacher or a colleague can inspect the published lesson, goal, hint rule and rubric, choose the learners, and select **Try as student**. **Return to assignment** keeps the roster and dates. A staff rehearsal has its own preview record and contributes no student score. If the published version changes before assignment, the teacher must reopen it to review the new version.

**Simulations → Simulation Builder → Open a saved activity** resumes the teacher’s own draft or opens a copy of a certified activity available to the school. **Preview as Student** opens the player for decision trees, written responses, interviews and worksheets. Spreadsheet calculations in a draft use the authenticated `preview_worksheet` action of `sim-teacher`. The older generation, student spreadsheet and grading functions remain on UAT’s hold list. Teachers can create new AI activities through the approved-lesson flow.

UAT release `79476473` uses `sim_approved_lessons` to recheck the source during generation and `assign_reviewed_sim` to verify the published version when assigning.

## Board selection and school lessons

The teacher’s school board is the initial selection in Create Test, Assessments, My Lessons, Curriculum Mapping, foreign-language authoring, Simulations, Classroom Delivery and AI Paper Builder. A manual board selection persists while the teaching context loads. ICSE and ISC use the same stored board key, `icse`. A teacher-created curriculum topic inherits its school, so a published school lesson is available in Portion Tracker and Teach Mode. [UAT release, 26 December 2026](https://github.com/PluginLive-Technologies/eduspeak-india/commit/2534139c764d270d4b0b26d311f810e243ae6f41)

## Teach Mode (`/teacher/teach`, optional class, section and topic)
- Pick class, subject, topic. Slides: title (topic, textbook ref, subtopics) → published `curriculum_content.lesson_markdown`
  split at `##` headings → video (first approved video) → up to 5 approved `question_bank` questions for the topic
  (Show answer + explanation) → blank whiteboard.
- No published lesson: calls `topic-lesson` (same generator students use, ~15–40 s) and uses its reading
  (intro, sections, key points, summary) and, if the bank has no topic questions, its 5-question quiz. AI-written, not teacher-approved.
- Pen overlay on every slide (4 colours, eraser, clear), resets per slide (not saved). Arrow keys / PageUp/Down, F = full screen.
- The Teach shortcut carries the class, section and topic from Portion Tracker. **Mark as taught** saves today’s date against that section in `topic_portion`. An empty section records whole-class coverage.

- **Live poll** (on the Teach Mode setup screen): question + 2–6 options for a whole class level or one section; students answer on their dashboard (`LivePollCard`, polls every 10 s); teacher tally refreshes every 3 s. Edge function `class-polls`, tables `class_polls` / `class_poll_responses` (service-role only). See `pilvidya-teacher-content-sharing-qr.md`.

## Portion Tracker (`/teacher/portion`)
- My class: class + optional section + subject → topics in syllabus order with textbook ref, planned date, taught date,
  status (Not planned / Planned / Overdue = planned in the past and not taught / Taught), Taught today, Teach shortcut.
- Textbook editor per topic: book, chapter (1–99), pages, "checked against the book" (`textbook_verified`).
  Students see the reference on `/student/curriculum` only when verified.
- School coverage tab: taught / tracked topics and overdue count per class, section, subject (tracked = has a plan or taught date).
- `topic_portion` RLS: platform admin or `school_id = ANY(sim_teacher_schools())`; trigger stamps updated_by/at and taught_by.

## Worksheets (`/teacher/worksheets`)
- Approved `question_bank` questions for the teacher's board + class + subject (subject ids mapped to the bank's display
  names, e.g. science → Science, social → Social Studies). Filters: search, topic, difficulty, Bloom level, competency-based only.
- Inline tagging writes `question_bank.competency_level` (remember…create) and `is_competency_based` (teacher update policy).
- Print / Save as PDF: header with name/section/roll/date lines, numbered questions with a–d options, answer key with explanations on its own page.

## Data notes (UAT)
- `curriculum_topics.textbook_name` seeded "NCERT <Subject> (Class N)" for CBSE global NCERT subjects (400 rows); chapters and pages are
  NOT seeded (topic order ≠ chapter order).
- Question bank has no topic tags for e.g. Class 9 Science (104 questions with empty topic), so topic filters/quiz slides are thin there.
- `curriculum_content` has only 61 rows (59 published); most topics use the topic-lesson fallback.
- Teacher My Day, My Class (message parents) and Exams & Marks: see `pilvidya-school-core.md`.
