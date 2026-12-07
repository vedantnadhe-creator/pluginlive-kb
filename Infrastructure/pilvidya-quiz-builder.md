# AIVidya Quiz Builder (`/teacher/quiz-builder`)

Current behaviour (UAT `119177a5`, 2026-12-07; PROD not deployed).

- A Quiz Builder quiz is a **teacher test paper**: saving calls `save_teacher_test_paper` (draft row in `assessments`
  plus one `question_bank` row per question, `assessments.question_ids` in order); **Publish** calls
  `publish_teacher_test_paper` with a due date 7 days out and assigns every approved student of that school whose
  class and board match. If there are none, the RPC refuses with *No eligible students found for this class, board and school.*
- The list shows the teacher's `assessments` (draft + published, newest 50) with the question count from `question_ids`;
  preview reads the `question_bank` rows by id.
- Class must be `1`–`12`; board must be `cbse | state | icse | ib` (normalised with `normalizeBoard`).
- History: until 2026-12-07 the page wrote quiz-set columns (`title`, `questions`, `question_count`, `status`) straight into
  `question_bank`, which has none of them → every save was HTTP 400 PGRST204. Found by the AIVidya UAT E2E run.
- Check: `~/pilvidya-checks/runlogs/jev-e2e-2026-12-07/follow-up/retest-fixes.cjs quiz-builder-fixed`.
