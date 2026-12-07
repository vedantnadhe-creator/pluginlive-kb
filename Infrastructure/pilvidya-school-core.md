# Aividya school core on UAT

UAT runs `bec4b3e4` on `feat/indian-language-programmes` (7 December 2026, timetable fixes in `pilvidya-homework-timetable.md`). Earlier that day: `19c5e462`; before it `9a1395c0`. The earlier 4 December 2026 school and teacher release was `456db210`. The earlier year-end promotion revision is `8eb4bdbc`. [Four application commits](https://github.com/PluginLive-Technologies/eduspeak-india/compare/6c488f79444339c2dbed1a1c62fd355a92ec3d78...456db2105d55477421eb555b49563e7468123bc3)

The day-to-day running of a school. Every write is a SECURITY DEFINER function that checks the caller; the browser
never writes these tables directly. Migrations: `20261118210000_school_setup_day_and_exams.sql`,
`20261118220000_parent_messaging_and_fee_collection.sql`.

Teacher workspace navigation and retention surfaces are documented in `pilvidya-teacher-workspace-ux.md`. Parent shell
navigation, Today actions, session recovery and parent-facing retention surfaces are documented in
`pilvidya-parent-experience.md`.

Academic intervention cases, staff-owned actions and independently reviewed family updates are documented in
`pilvidya-student-success-agent.md`.

## Teacher test papers and student quiz fixes on UAT, 7 December 2026

- **Test paper drafts.** Generate Test Paper and Upload Questions from File both save the paper as a draft (`save_teacher_test_paper`) and open its preview at `/teacher?draft=<id>#create`. Drafts are listed in Test List with **Open draft**. Students cannot see them because `assessments_student_read` requires `status = 'published'`. Saving needs a teacher profile that is approved and linked to a school. Demo logins `teacher@` and `teacher.demo@pilvidya.in` have no teacher profile, so `principal@pilvidya.in` is the working demo account.
- **Publish.** `publish_teacher_test_paper` assigns the paper to approved students in the teacher's school with the same class and board. It accepts board aliases, and a student with no board on file matches any paper board. Each paper stores its own question copies under `mode = 'teacher-assessment:<id>:<n>'`. Without that, the board-blind unique index `idx_question_bank_unique` dropped questions already stored for another board, which caused "No saved questions found for publishing". Do not use `ON CONFLICT` or `RETURNING` when inserting into `assessments` as a teacher: either one makes Postgres apply the SELECT policy `can_manage_assessment` to the new row, which cannot see the row yet, so the insert fails.
- **Run as Student** previews the saved paper itself and creates no attempt.
- **Upload.** The upload shows "Reading file…", then "Extracting questions…". It gives up after 85 seconds with a retry option. It accepts PDF, DOCX and CSV but not `.doc`. `process-questions-upload` now requires a signed-in user or the service-role key. Before this release, any caller was treated as service role.
- **Students.** Virtual Tutor shows voice settings only to staff and admins; students get the default teacher voice. Ask AI replies render Markdown. The end of a lesson quiz lists each answer, the correct answer and the explanation. **Print or save notes** prints the lesson notes, using a portal on `body`.

[Application changes](https://github.com/PluginLive-Technologies/eduspeak-india/compare/3e76cb0d...19c5e462) · [Database functions](https://github.com/PluginLive-Technologies/DB-Scripts/commit/a5aa9c3) · UAT checks: `~/pilvidya-checks/qa-23-30` (`draft-flow.cjs`, `publish.cjs <draft-id>`, `student-tutor.cjs`)

## Teacher materials and student lesson assessment on UAT, 4 December 2026

- **My Class.** “Homework not completed” counts students with overdue submissions in the past 30 days. The attention badge requires two overdue assignments. The parent-message preset selects students with overdue homework from the past seven days.
- **My Lessons → Content Library.** The owner can edit the title, curriculum details, notes, file and quiz questions. Save revision keeps the published material available. Approve revision applies the changes to the same material ID. A reader of shared content cannot edit the owner's revision. Concurrent edits prompt the editor to reload. Changing only the title or notes preserves the original quiz, including older answer-key formats and explanations.
- **Student quizzes.** The upload and curriculum-mapping forms extract selectable text from PDFs. A teacher can supply a transcript for a scan. Initial and replacement questions use the published lesson text. A teacher can also attach their own questions. Generated scores are bound to the learner and the published material revision. A chapter flagged for review needs an owner or administrator to verify its board, chapter and text before scored questions resume.
- **Student narration.** In Explain, Listen now starts the selected lesson. An advancing playback clock activates Stop teacher voice. A stalled recording offers retry, the written explanation and device voice where available. A retry can reuse the downloaded clip.
- **Progress and assessment.** Mark lesson as read persists an acknowledgement for that learner and material. Lessons count available steps. Reading, watching and reopening do not create quiz attempts. Each submitted quiz has an attempt ID and its own score. A retry of the same submission counts once, and a new retake preserves the best lesson score.
- **UAT Science correction.** The published Grade 8 “Revision Notes” now contains its PDF text on conservation. The school entry says Chapter 7 and the PDF says Chapter 5. The chapter review is pending. The 21 empty attempts and two upload-note questions were archived separately and excluded from the affected learner’s Science totals. [Application changes](https://github.com/PluginLive-Technologies/eduspeak-india/compare/456db2105d55477421eb555b49563e7468123bc3...9a1395c088dd1dc09b4153d9374d6db14fcca7b6) · [Database migration](https://github.com/PluginLive-Technologies/DB-Scripts/commit/132edceb9635653f208de7fe568ce457dc05b528)

UAT browser checks covered teacher revision approval, PDF text extraction, mobile initial and replacement quizzes, narration through completion, and persisted reading progress. The original submission and its network retry counted as one attempt. A lower-scoring retake kept its actual score and the previous best.

## School and teacher fixes on UAT, 4 December 2026

- **Teacher sign-in.** Opening Students or Insights before sign-in returns the teacher to that page after authentication. Opening the admin login in a second tab preserves the staff session. My Day and My Class wait for the session, retry a read once after token expiry, and distinguish permission and connection errors. An idle learner is sent to student sign-in, including from lessons outside the `/student` route prefix.
- **Teacher Students tab.** Add Student and Bulk Import link new learners to the teacher who added them. If the teacher leads one eligible section for that grade, the learner is placed there. With multiple eligible sections the teacher can see the learner while the principal chooses a section. Bulk Import uses the same CSV template and validation as Bulk Upload. Single add shows the learner's mobile number, temporary password, student sign-in address and a Copy button. Bulk import offers downloadable login slips.
- **Principal school setup.** The academic year name and dates, class and section have visible required labels. In the class student picker, Select all operates on the results of the current search in each list. The principal can review the selection before saving.
- **Attendance.** The register offers today and the previous seven days. A whole-school or class holiday closes the register on every date it covers, including its end date. Staff-only holidays leave it open. Daily and period attendance writes enforce the rule in the database. For database restores and replays, use the release SQL in DB-Scripts. Its `attendance_holiday` lookup checks `can_teach_class`, the permission used by the attendance sheet. [Holiday migration applied to UAT](https://github.com/PluginLive-Technologies/DB-Scripts/commit/1279ecfeb66824c320ada39eb1f6f117ae7e7d7a)

Board selection in school onboarding and teacher curriculum mapping are documented in the corresponding guides. [School onboarding](pilvidya-platform-admin.md#one-way-to-add-a-school-one-place-to-maintain-it-18c0a8da) · [Teacher curriculum mapping and lesson subjects](pilvidya-school-curriculum-agent.md#teacher-curriculum-mapping-and-lesson-subjects)

The release passed 64 focused frontend tests. Live UAT browser checks covered admin onboarding validation, principal class setup, teacher sign-in and navigation, lesson subject selection and student idle expiry. Two temporary Grade 9 learners created through single add and CSV import appeared immediately in the teacher's roster. Both had a teacher link and the correct section in the database, and both were removed after the check. State Board Class 1 draft generation with and without an approved source was checked with local service fixtures.

## Who sees what
| Screen | Who | What |
|---|---|---|
| School Admin → **School setup** (`/teacher/school-admin`, first tab) | Principal | Academic years (one current), terms (inside the year, no overlap), classes & sections (Nursery, LKG, UKG, 1–12; section upper-cased), class teacher, subject teacher per class, move students in/out of a section; banner with students in no section |
| School Admin → **Year-end promotion** | Principal | Create next year's classes, review exam warnings, select a section in the next grade and mark any students who will repeat. Class 12 can graduate. Copying classes carries over subject teachers from the same grade and section. Assign each new class teacher in School setup. |
| **My Years** (`/student/history`, `student.history`); parent Report Cards → "Year by year"; My Class → click a student | Student, linked parent, staff of the school | `student_year_history()`: one card per academic year — class (current class, or `student_promotions.from_class` for past years), promotion outcome, attendance %, report cards, published exam marks by subject, homework set/handed in/average mark. Nothing is copied at promotion; past rows are read by year |
| **My Day** (`/teacher/today`, `teacher.my-day`) | Teachers | Today's periods from `timetable_slots` (+ cover periods from `teacher_substitutions`), Now badge, "Take attendance" per period (starts from the day's register, so absentees stay absent); class teacher's register; to-do: homework to mark, exam marks to enter, escalated doubts, homework due in 2 days |
| **My Class** (`/teacher/my-class?class=`, `teacher.my-class`) | Class / subject teachers, principal, HOD | Per student: attendance % and absences (30 d), homework done/set (30 d), last **locked or published** exam %, parents linked; flags <75% attendance, 2+ overdue assignments not submitted, <40% exam. Message parents: presets Absent today / Homework not completed (7 days) / Needs attention / Whole class, or ticked students |
| **Exams & Marks** (`/teacher/exams`, `teacher.exams`) | Principal/HOD create & publish; subject teacher enters marks; class teacher writes remarks | Exam = class level + subjects (max, pass, date) + optional term. Status draft → marks open → marks locked → published (locked/published can reopen; unpublish deletes the exam's report cards) |
| School Operations → **Report cards** | Staff; students/parents in their Report Cards | Exam report cards appear in the existing panel + PDF; principal can add a remark on exam cards |
| **Fees** (`/teacher/ops#fees`, `teacher.fees`) | All staff see invoices; only principal, finance ops role, `institute_users.role` accounts/institute_admin, platform admin can record payments and see "Who has not paid" | Record payment → numbered receipt, parents notified in-app |

## Rules worth knowing
- **Register** (`mark_daily_attendance`): class teacher, principal, HOD only; today or last 7 days. Absent/late → one in-app `notifications` row per linked parent per child per day.
- **Period attendance** (`mark_period_attendance`): anyone who `can_teach_class` (class teacher, mapped subject teacher, teacher with a slot, principal/HOD); unique per student/date/period.
- **Marks** (`exam_save_marks`): only while marks open and only for a subject the teacher is mapped to for that grade (`teacher_class_mappings`, by class_id or class_level) or principal/HOD; 0 ≤ marks ≤ max; absent → AB.
- **Report card** (`_exam_build_report_cards` on publish): per subject marks, `marks_pct`, CBSE 8-point grade (A1 >90, A2 >80, B1 >70, B2 >60, C1 >50, C2 >40, D ≥33, E), descriptor "42 / 50"; overall total, %, grade, rank ("Rank 1 of N"), result PASS / NEEDS IMPROVEMENT (below pass mark in any subject or <33%) / NOT ASSESSED; attendance over the term (or year) up to the exam end; class-teacher remark; co-scholastic grades A/B/C in `standards_summary.coscholastic`. Stored in `report_cards` with `exam_id`.
- Students and parents read exams/marks/notes only once **published**, only their own.
- **Parent messages**: read/insert/mark-read limited to the parent of the student and that student's own teachers (`can_message_about_student`); a trigger lets participants change only `read_at`. Before this, any teacher could read/write every school's messages and mark-read failed (missing `updated_at` column).
- **Fees**: `fee_record_payment` locks the invoice, refuses more than is due, needs a reference for UPI/cheque/DD/bank transfer, writes `payment_receipts` with `RCT-<school code>-<year>-<00001>` from `fee_receipt_counters`. Trigger `trg_fee_invoices_guard_paid` blocks direct `amount_paid`/paid status edits by signed-in users (service role and platform admins allowed, so reconcile/Razorpay functions still work).
- `terms` / `academic_years`: any teacher could write them before; now only the setup functions (principal) and platform admins.

## Teacher-assist AI (suggestions only, the teacher saves)
- **Draft remarks with AI** (Exams & Marks → Remarks · class): `school-ai` action `draft_remarks` → `exam_remark_context` (class teacher / principal / HOD only) → gateway task `pl/report-remarks`. 1–2 sentences per student from this exam's marks, attendance and homework; no exact marks, rank or comparisons. Fills only empty remark boxes; nothing is saved until Save remarks.
- **Suggest** (Homework → submission): `school-ai` action `suggest_homework_mark` → `homework_ai_context` (teacher of the homework or school leader) → reads the written answer and up to 3 photos (jpg/png/webp ≤ 4 MB; PDF/Word skipped and listed) → gateway task `pl/homework-mark` → marks (half marks, clamped to max) + feedback filled in; nothing is saved until Mark.
- Measured on UAT 2026-11-13: remarks ~2 s for a class of 2, photo marking ~4 s.

## How promotion and the curriculum work
- A promotion updates the student's current class and grade. The curriculum, timetable and homework for the new grade then appear in the student journey.
- **My Years** keeps the former class and section, promotion outcome, attendance summary, homework and marks, published exam results and report cards together for each academic year. The student profile ID stays the same. Detailed lesson, quiz and practice progress stays in its original records. A frozen copy of the previous grade's curriculum is a separate proposed feature.
- In a UAT rollback test, every field of a fee invoice, its payment receipt, an open library loan, a completed curriculum topic with a quiz score and its topic-practice result matched before and after the student moved from 9 A to 10 B. Fees and loans remain available through their own screens.
- Both the screen and `school_promote` restrict the destination to a section in the next grade. Class 9 A can move to Class 10 B. Students repeating a grade keep their grade and section in the new year. A class with only repeaters, an empty class or a graduating Class 12 needs no promotion target.
- Include every occupied class in the plan. A rejected plan leaves all placements and the current year intact. A successful move records its outcomes and makes the destination year current. Repeating the request preserves the original outcomes.
- Publish every exam before promoting: an unpublished exam lists students by their *current* class, so after promotion it no longer finds them.
- Subject-teacher rows are per class (`teacher_class_mappings_class_unique` includes class_id), so the same teacher can hold 10 A Maths in two years.

The November 25, 2026 UAT release includes a rollback-only PostgreSQL test in `supabase/tests/year_end_promotion.sql`. The migration is archived in [DB-Scripts](https://github.com/PluginLive-Technologies/DB-Scripts/commit/6811d050afd4a47a43a669a4db40c31f8f7c1297).

UAT verification covered 10 principal, teacher and student browser checks and 18 promotion and history checks. In a separate test school, a principal submitted one plan through the live screen. One student moved from 9 A to 10 B, one repeated 7 B and one graduated from Class 12. The database recorded all three outcomes and returned 9 A in the promoted student's history. The test school, students and principal account were removed after verification.

## Gotchas
- Removed 2026-11-13: `frontend/src/components/ai/` (56 files nothing imported), `AdminClassRegistry` page and `admin-manage-classes` function (replaced by School setup). Still declared in `App.tsx` but never routed: TargetVsAchievement, AdminParentRegistry, AdminFeeManagement, AdminAttendanceDashboard, AdminCommunicationGateway, AdminLibraryManagement, AdminCertificateGenerate, AdminReportCardGenerate, AdminHRManagement, AdminTransportManagement, AdminCurriculumManagement.
- UAT has no Razorpay keys: "Pay link" fails; offline payments with receipts work.
- New alerts/messages are in-app only (no WhatsApp/SMS provider on UAT).
- My Day is empty until the school enters a timetable (School Operations → Timetable).
- The 56 held edge functions (`~/eduspeak-sb/functions.hold`) are not needed by these screens and stay held.
- Checks: `~/pilvidya-checks/school-core/` — `school-core-test.sql` (54) + `messaging-fees-test.sql` (27) + `year-end-test.sql` (18) rolled back; `year-end-live-check.cjs` + `year-end-cleanup.sql`; `ui-check.cjs` (28, stubbed); `live-check.cjs` with `seed-live.sql` / `cleanup-live.sql` (live UAT).
- PROD: none (no aividya PROD).


**2026-11-15 (d28ddf6e):** student/parent fee totals count part payments (paid part under Paid, balance under Pending/Overdue; `partial` shows under the Pending filter with a "Part paid" badge); teacher Fees tab checks `can_collect_fees` before requesting dues; parent-fees no longer fails on a phantom `school_id` column. See `pilvidya-state-language-and-journey-fixes.md`.

**2026-11-24 (bdd18f0a):** a student can read and download only receipts whose invoice belongs to their own profile. Admissions now use atomic inquiry/application, offer-response, conversion, enrolment and payment RPCs so retries cannot leave a half-created application, expose a draft offer, duplicate a payment or exceed the balance. The migration record is in `pilvidya-schools-staff-and-operations.md`; it is applied to UAT only (DEV/PROD pending).
