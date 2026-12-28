# Banking LMS (LMS v1) — college go-live, faculty Today, reminders, recovery, exam prep, employer proof

Status: **LIVE on UAT and PROD** (college gaps UAT 2026-12-05 / PROD v1.1.89–v1.1.91; Job Readiness Score UAT `f315304e3`,
PROD **v1.1.92** `f757d81e4`, backup `/data/backups/prod-job-readiness-20261205T174842Z`). Earlier status line follows.
Was: **LIVE on UAT 2026-12-05** (`UAT` = `47c718c86`, deploy snapshot `20261205T145152Z`). DEV database has the
migration; DEV app (`Development`) does not contain the College module. **PROD: not deployed** (migration pending).
Migration `supabase/migrations/20261205150000_college_gaps.sql`; DB-Scripts `Banking LMS College Mode/20261205T143328Z__college_gaps_golive_import_recovery_examprep_transcript.sql`.
DB check (rolls back): `supabase/tests/college-gaps.sql`; unit tests `src/test/collegeGaps.test.tsx`.

## Trainer session reporting and faculty marking safeguards on UAT, 28 December 2026

The trainer release entered UAT at [`0a4e0e500`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/0a4e0e500a8d76c66fedbd60bc59a7cf8192f557) and remains in the current UAT revision [`30a300967`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/30a300967255f8ed6a8ab7a4c6094c341c2a320f). This frontend-only release follows the college coursework release and has no database migration. The trainer dashboard requests only scheduled or live sessions at the source, so cancelled and completed sessions do not reappear in the upcoming-session list or its export. College faculty see the Faculty Profile label, while corporate trainers retain the corporate candidate terminology.

In Faculty Portal assignment review, marks are checked against the configured maximum before a save request. A corrected score accepts zero and decimal values within range, while negative and over-maximum scores stay on the form with an accessible error. Live-session module selectors use unique accessible labels, and candidate search exposes a clear reset action with a specific empty-state message. The UAT deployment rebuilt the browser bundle on the UAT host, synchronized the runtime, and retained the normal recovery snapshot at `~/banking-sb/snapshots/20261228T102853Z`. The active checkout, public site, and static asset verified at the current UAT revision; the bundle contains no DEV, staging, or design host.

## HOD approvals and faculty corrections, V1.1.197

In **Faculty Portal → Approvals**, each pending curriculum item opens the submitted lesson, textbook unit, admission batch, file or practice activity. A department head can approve or return submitted results for a course they also teach. A reviewer who prepared a lesson sees why another authorised reviewer must approve it. A failed decision keeps the review note available for a retry. Faculty see the reason for return in **My Courses → Content** and can submit a correction. Students see the published lesson under **Academic Curriculum** after independent approval for their validated batch.

UAT serves `ccec78f0e`. The migration `20261227103000_hod_approval_inbox.sql` added the submission-level inbox and the service-only textbook save operation. The deployed edge function matched the release source. Five database suites tested the faculty return, correction, approval and student access in transactions that rolled back. The signed-in RGCMS Finance HOD opened the live inbox and the selected Generative AI topic. At verification all 15 pending C2PE418 lessons on UAT belonged to that HOD and required an independent reviewer. UAT recovery snapshot `~/banking-sb/snapshots/20261227T132659Z`. [UAT approvals](https://banking.uat.pluginlive.com/journey/trainer?tab=approvals)

Production serves `3d437aa52` from its previously active V1.1.195 baseline. The release includes the HOD approval changes and their database migration. The independent V1.1.196 faculty bulk preparation candidate has its own release history. All 97 focused tests on the production revision passed. The signed-in RGCMS Finance HOD opened two Generative AI submissions and checked their decision controls. Of seven pending C2PE418 lessons, **Decision-making tools** was ready for this HOD to approve and six required another reviewer. The smoke check left all seven pending. The staged assets matched 29 public routes and files. The recovery snapshot at `/data/backups/prod-v1197-20261227T133037Z` includes the previous application, database archive and targeted function rollback. [Production approvals](https://lms.pluginlive.com/journey/trainer?tab=approvals) · [Release source](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.197)

## Faculty syllabus validation in production, 27 December 2026

Banking LMS V1.1.194 is live on the dedicated production host. Faculty open **My Courses → Content → Lessons from textbook**. A faculty member can choose a passage from the official syllabus PDF, correct a mismatch in place and send the mapping for independent review. For a batch with a current approval, **Continue to lesson preparation** opens the topic section. Retrying a submission preserves the reviewed mapping, including when a HOD has just approved it. [Release source](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.194)

A signed-in production test used an isolated MBA Finance course and a temporary PDF. The faculty member corrected the passage and submitted once. A separate HOD approved it. The faculty member reloaded, reached lesson preparation and retried the verification. The database retained the same approval, reviewer and evidence. The temporary course, identities and PDF were removed. The RGCMS MMS Finance approval records for the 2025 and 2026 admission batches also matched their pre-release values.

All 266 focused tests passed. The public production site matched the staged build across 28 routes and assets, including the entry asset `index-C1nxalXk.js`. The pre-release backup is `/data/backups/prod-v1194-20261227T090729Z` on the Banking production host. The full database archive passed a read-through with `pg_restore`. The backup includes the prior database function, frontend and edge code.

## Bulk curriculum and institutional YouTube lectures in production, 27 December 2026

Banking LMS v1 V1.1.193 adds degree and department filters for bulk academic curriculum preparation and institutional YouTube discovery. Faculty open **My Courses → Bulk academic curriculum and YouTube videos** for their assigned subjects. HODs can also open the same controls under **Programme Curriculum** for all subjects in their departments. Both roles can include draft curriculum versions explicitly. Access is checked on the server for every subject. [Faculty workspace](https://lms.pluginlive.com/journey/trainer?tab=my-courses) · [Programme Curriculum](https://lms.pluginlive.com/journey/trainer?tab=academic-curriculum) · [Release](https://github.com/PluginLive-Technologies/bankingjobreadiness/releases/tag/v1.1.193)

The production run saved 313 suggestions across all 82 subject entries in the requested MBA and Mechanical Engineering curricula. A separate check read every subject back and confirmed that all 284 distinct YouTube videos had an available embed. Of the 313 suggestions, 223 match a syllabus unit, 85 are subject-level resources and five are orientations for internship, project work or the NCC community-service entry. Twelve additional matching degree and department records had no published or draft subject catalogue.

| Institution and regulation | Curriculum status | Subjects with suggestions | Suggestions |
|---|---|---:|---:|
| SRM Easwari Engineering College, MBA AU R2025 | Published | 22 of 22 | 92 |
| SRM Easwari Engineering College, B.E. Mechanical AU R2025 | Published | 35 of 35 | 134 |
| SRM Easwari Engineering College, B.E. Mechanical AU R2021 | Published | 15 of 15 | 49 |
| Shiv Nadar University Chennai, MBA R2026 Semester I | Draft | 10 of 10 | 38 |

**Bulk academic curriculum** previews missing topics, available textbooks and syllabus validation. The author confirms the source and starts the run. Completed lessons are saved individually. A repeat run can continue outstanding work and retry the author's unfinished video checks.

**Bulk YouTube videos** finds institutional references and verifies YouTube embed availability. Suggestions are stored in the private `academic-lecture-drafts` bucket under the institute, subject and syllabus fingerprint. Under **Review lectures by subject**, staff can check the video and the publisher's source, choose an approved topic and submit the mapping through the existing video review. The targeted subjects had zero approved topic packages at the time of the run. The suggestions are visible to staff for review.

All 166 focused automated checks passed. Signed-in production Faculty and HOD accounts verified the menus, source preview, lecture discovery, saved suggestions and repeat runs. A student account had no access to the bulk workspace. The temporary college, test identities and test files were removed. The production backup is `/data/backups/prod-v1193-20261227T073543Z` on the Banking LMS v1 host. The database archive listing was verified before activation.

### UAT promotion on 27 December 2026

UAT V1.1.193 includes the bulk controls at `713a1aa1f` and retains UAT's existing curriculum generation timeout handling. The Banking deployment took snapshot `20261227T074617Z`, rebuilt the frontend on the UAT host and synchronized the curriculum edge function. Seven public routes and assets matched the UAT build. [UAT faculty workspace](https://banking.uat.pluginlive.com/journey/trainer?tab=my-courses) · [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/713a1aa1f24bb911a6cca1e51ebe41974cba9ebe)

All 194 focused automated checks passed. Signed-in UAT Faculty and HOD accounts opened the curriculum source preview and bulk video discovery, reviewed the same saved lecture and repeated discovery without duplicating it. Faculty saw their assigned subject and the HOD saw both subjects in the department. The temporary college, accounts and files were removed after verification. Production's tagged release was also verified, with 313 saved suggestions across 82 subject entries and 284 distinct YouTube videos.

## College Student production smoke test on 27 December 2026

LMS v1.1.190 passed signed-in production checks for a B.Tech Mechanical Engineering student on 27 December 2026. Verification finished at 06:03 UTC. The student signed in at `lms.pluginlive.com`. The site served `/assets/index-ByjlFP3R.js`. [GitHub release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/c2278a0888bd0a3d28652b6dc4148c86430975a3)

| Menu group | Destinations checked at 390 px and 1,440 px |
| --- | --- |
| Today | Today |
| Learn | Academic Curriculum, Robo Faculty, Learning Path, Foreign Language Practice |
| Practice | Assessments, Quiz Practice, Interview Practice, My Simulations, AI Coach, API Learning and Practice |
| Career | Job readiness, Share with employers, My Certificates |
| Me | My Courses, My Progress, My SWOT Analytics, My Profile |
| More | Reminders, Subscription & Plans |

Both viewport sizes passed all 20 menu destinations and the nine My Courses tabs. The tabs covered This semester, Job readiness, Transcript & CGPA, Electives, Leave & on-duty, Internships, Exam prep, My recovery plans and Share with employers. Separate sign-in and sign-out checks verified that reopening the curriculum requires a new login on both sizes.

- A student resumed an assignment draft, submitted it and reopened the closed assignment to read the faculty score and feedback. An interrupted submission recovered the same receipt and produced one saved row.
- The outcome dashboard opened the matching approved lesson and simulation. Mobile Chromium opened the approved course PDF with YouTube blocked, retained the learner’s answer through an offline reload and synced one score on reconnect. Practice improved from 0/1 to 1/1. The formal coursework grade remained 3/10.
- The student saved and resumed a scheduled weekly assessment. The review screen and the stored grade both showed 10/10. Robo Faculty reopened the enrolled classroom and completed a three-question assessment and debrief.
- My Simulations opened the mapped course scenario and the module catalogue. A lost simulation reply and a lost grading response recovered one turn and one scored debrief. A class scheduled by faculty appeared on Today, its join action opened the test destination, and cancellation removed the join action.
- Faculty set teaching and review dates for the same topic and previewed the student lesson.

The initial smoke found a missing Robo Faculty route and missing links to course assessments and simulations. Production now includes the UAT menu wiring. The section-test link also renders while the wider assessment catalogue loads. In a fresh signed-in verification browser it was visible by 2.0 seconds, compared with 23.3 seconds in the initial timing check.

The release passed 136 automated regression tests. The TypeScript checker reported the same 35 diagnostics as the unmodified release baseline. Production cleanup removed both test colleges, their eight temporary accounts and generated academic records. All 28 targeted residual-data checks returned zero for each test college.

## College semester work and offline recovery on UAT (26 December 2026)

In **Today → Work due**, a learner can open the assigned brief, resume a draft in the same tab and submit it. Reviewed work remains accessible under **Recent faculty feedback** after the assignment closes. **My Progress → Practice by course outcome** links a missed outcome to its published lesson, mapped simulation and retry. The learner sees dated practice attempts alongside the formal mark. In **Academic Curriculum**, **Download this unit** saves reviewed materials and practice for the signed-in learner. Pending offline work receives its score when the learner reconnects.

UAT snapshot `20261226T195624Z` covers the recovery fixes at `eff34b55c`. The subsequent V1.1.192 deployment (`bc68320d1`, snapshot `20261226T195800Z`) includes them. A dropped simulation response can be recovered from the learner’s own saved transcript and debrief. Submission receipts let the editor confirm an assignment after a dropped response without submitting it twice. The UAT post-deployment grants file `~/banking-sb/sql/05_sensitive_columns.sql` reapplies the migration’s table restriction on `public.college_study_events` after general grants. Student reads and writes go through the authenticated, scoped college functions. UAT returned the expected contents for the student routes, offline reader, service worker and public assets.

## Semester quiz practice and assessment results for college students (V1.1.189, 26 December 2026)

In **Quiz Practice**, a college student who has a trainer-assigned module can also open **Practise your semester subjects**. Each subject links to its topic quizzes. Subjects with a question bank also offer a practice paper.

After a student submits an assessment, **Submitted · Grading pending** shows their saved answers. If automatic grading was interrupted on an untouched multiple-choice submission, the student can select **Retry automatic grading**. The grader reads the stored answers and leaves completed grades and trainer-reviewed work intact. Once grading finishes, the student sees the result against the assessment’s configured pass mark. For written or other manually reviewed work, **Refresh grading status** checks for the reviewer’s result.

If AI Coach reports a request limit, the learner’s question stays in the input for another attempt. A session rejection triggers one retry after authentication refresh. A completed reply appears in conversation history.

A signed-in B.Tech Mechanical Engineering test student opened the assigned module and semester quizzes at 390 and 1,440 pixels on UAT. A normal assessment scored 5/5. An interrupted one recovered to 3/5 against a 70% pass mark. A private production test also verified the saved answers, recovered grade, repeated grading request and final report.

## College Candidate submissions, dates and transcript sharing (24 December 2026)

The five College Candidate fixes reached UAT in V1.1.175 and production in V1.1.175. The subsequent Corporate Trainer V1.1.176 UAT build contains the same College changes. The production release was built from the V1.1.174 production branch. [College UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/e712eac8b33ec4030b1bf198ca044f299210ef66) · [Production tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.175) · [Subsequent UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/be617132fb5f4ee8514cf2cc3740419e673c7284)

| Where to verify | Expected behavior |
|---|---|
| **My Courses → Leave & on-duty** | Sending the same draft twice creates one leave request. A retry after an interrupted save response uses the original record ID. |
| **My Courses → Internships** | Adding the same draft twice creates one internship. A separate new draft receives a new ID. |
| **My Courses → This semester, Leave & on-duty, Internships** | Timetable validity, the leave form’s initial dates and the starting status of a newly logged internship follow the student’s local calendar day. |
| **Share with employers → Copy link** | When the browser denies clipboard access, the full employer transcript link is selected and the student sees instructions for copying it manually. |
| **Learn → Foreign Language Practice** | New candidate menu defaults include this permission. The plan and language-course enrolment determine visibility. Administrators can enable the menu for an existing learner whose saved list omits it. Reseeding preserves an existing administrator-selected list. |

The database change updates the existing `public.seed_role_menu_permission_defaults(uuid,text)` routine. The deployment verified the new default and a restricted learner inside rollback transactions. Production retained the routine’s owner, execution grants and security settings. [Migration](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/d134ba81e3b924161a2336b21bd969ec2e2abcce/supabase/migrations/20261224154000_seed_college_language_menu.sql) · [Database regression](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/d134ba81e3b924161a2336b21bd969ec2e2abcce/supabase/tests/college-language-menu-default.sql)

A signed-in UAT learner retried both forms after each write committed and its response was interrupted. Each form produced one record. The learner also opened German A1 from the new default menu, saw the correct day at 01:45 IST, and selected the transcript link after clipboard denial. The four temporary UAT accounts and their college records were removed.

All 295 focused production-branch tests passed. A signed-in production QA learner opened My Profile, Leave & on-duty, Internships and Share with employers. A database check using the authenticated learner role confirmed that repeated submissions produced one leave request and one internship, then rolled back the test records. Four additional browser checks passed on each live build using controlled student records. They covered both submission retries, copying a transcript link with clipboard access denied, and the timetable after midnight in India.

The V1.1.175 recovery snapshots are `/home/ubuntu/banking-sb/snapshots/20261224T164958Z` on UAT and `/data/backups/prod-v1175-20261224T165735Z` on the dedicated Banking production VM.

## College journey recovery on UAT, 24 December 2026

Banking LMS **V1.1.173** includes the four college journey fixes and the V1.1.172 candidate reminder updates. The college fixes deploy the frontend and the shared simulation Edge function code. They require no database migration. The snapshot taken before V1.1.173 is `20261224T123357Z`. The deployment of the final test correction took snapshot `20261224T123929Z`. Production promotion is pending. [Application release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/3c2005a98ad71be315e9305f56b837b8fb4a2491) · [Deployed GitHub revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/afb793424b05c16012d8e0077655dd675052cb0e)

- **Student → Today.** If the live-class list returns an unexpected response, the list shows an error and the learner can still read their semester progress. The same response check applies to the academic simulation and section progress lists.
- **Faculty and HOD → My Courses → Content.** Staff can open older approved lessons with missing source excerpts, page references or optional simulation details. The lesson shows the available content and identifies missing source excerpts.
- **Student → Robo Faculty → Assessment.** If the quiz preparation request fails after the server saves the questions or result, the class reads the saved session so the student can continue.
- **Student → My Simulations → Course simulations.** Reopening a conversation that has reached its outcome restores the transcript and offers the debrief. A rejected reply returns to the draft field. On mobile, the error appears beside the conversation controls and the debrief button remains accessible.

Signed-in UAT browser checks covered each fix using a disposable college, a mobile student session, and separate faculty and HOD accounts. The student checks included a malformed live-class list, a simulated quiz preparation timeout and an actual rejected simulation turn. All 548 automated checks in the selected regression suite passed, along with three UAT database suites covering curriculum learning, curriculum generation and the semester journey. Each database suite rolled back its test records.

## College learning and live classes on UAT, 24 December 2026

UAT release **V1.1.171** includes the scheduled assessment, course-outcome SWOT and private coursework release, plus the four academic journey changes. The release is on the Banking LMS GitHub UAT branch at `ca559a618`. Production rollout is pending.

- **Faculty → My Courses → Students → Section progress** shows up to 25 enrolled students per page for the selected course. Search by name or learner code and select a student for unfinished lessons, missed tests and the latest result per approved simulation. Quiz accuracy weights the latest lesson answers by question count. A lesson with a quiz requires reading the lesson and scoring at least 60%. Unsubmitted tests become missed after their deadline. Faculty see their teaching allocation, HODs their department and academic leaders their authorised courses.
- **Student → My Progress** and **Today → My semester progress** use the same semester selector and activity data. Both show published lessons, quiz accuracy, recorded study time, assignments, tests and course simulations. The corporate candidate retains module reporting.
- **Student → My Simulations → Course simulations** lists approved scenarios belonging to the student's enrolled courses, including semester, unit, topic, completion and the score on the latest submitted run. Preview attempts are excluded. **Module simulations** retains existing module practice.
- **Faculty → My Courses → Classes → Live classes** schedules, edits or cancels a class for that offering. **Student → Today → Today’s live classes** lists the signed-in student's classes for the local day. Joining opens 15 minutes before start and closes when the scheduled duration ends. The server checks enrolment and cancellation before returning the HTTPS meeting link. Course attendance is recorded separately. The faculty and corporate schedulers share the date, duration and meeting-link controls.
- **Faculty → My Courses → Tests (CIA)** supports timed section and weekly tests, with saved answers and weighted gradebook entries. Students can reach these tests from **Assessments** or **Today**. Reviewed quizzes, tests and assignments contribute evidence to **My SWOT Analytics** when mapped to a course outcome. Faculty can submit private topic documents or MP4s for independent review and students can submit individual or group coursework files.

The SQL release is registered under `Banking LMS College Mode` in DB-Scripts. The repeatable database regression is `supabase/tests/college-semester-journey.sql`. The role and navigation tests are in `src/test/collegeSectionJourneys.test.tsx`. After deployment, the five-department transaction passed on UAT. A desktop faculty session and a mobile student session verified progress, opening a published simulation, scheduling, editing, joining and cancelling a class. The synthetic accounts and sections were removed.

## Set-up checklist and go-live (Academics → Set-up checklist)
`college_setup_checklist(institute)` reports, for the current semester: semester running today, departments
registered, every section has students, courses exist, **every course has faculty**, **every teaching department
has a HOD**, a principal/dean/director, **every course on the timetable**, **every course's curriculum
HOD-approved** (build course `content_review_status='approved'`, or a manual `curriculum_id`). Optional: parent
mobiles (≥80%), MSG91 configured. `college_set_live(institute, true)` refuses until all required steps pass;
`institutes.college_live_at` can only change through it (trigger `institutes_college_live_guard`).
**Nothing is messaged and no recovery plan opens for a college that is not live.**

## Bulk import (Academics → Bulk import)
1. **Staff CSV** `name,email,mobile,department,role` (Faculty/HOD) → `bulk-create-users`. A college's
   institute-role admin may now create **teacher/hod logins for their own college only** (server forces the
   institute; `admin_assign_managed_role` accepts that actor for teacher/hod). HOD rows also run step 2's HOD mapping
   so existing accounts get their department.
2. **Course faculty CSV** `section,course_code,email[,role owner|co_faculty]` and
3. **Timetable CSV** `section,course_code,day(Mon–Sun),start,end[,room,email]` → `college_import_rows(institute,
   kind, rows, dry_run)`. Staff are matched by email among the college's trainers; sections by name (current
   semester first). Re-importing a (course, day, start) replaces that slot. "Check file" = dry run.

## Faculty menus and Today
Account role `teacher` (faculty, HOD, principal) at a college org sees **only the College menus + Profile** in the
trainer console and lands on **Today** (`faculty_today()`): today's timetable classes with attendance status,
pending counts (submissions, mock papers, results returned / to approve, lessons to approve as HOD, mentee leave,
open recovery plans), at-risk learners in their courses, own impact index. Platform admins and plain trainers keep
the full console.

## Reminders (students and parents)
`guardian_alerts` now has `recipient` (`guardian`|`student`) and kinds `inactive`, `recovery_plan`,
`recovery_escalated`, `mock_exam`. Daily cron (03:30 UTC, `college-guardian-alerts {all:true}`) runs
`queue_attendance_alerts_all()` then `college_daily_jobs_all()` (service-role only, internal check) for live
colleges: early warning + inactivity (no activity 7+ days → student, weekly; 14+ days → parent too).
MSG91 settings: **Admin → LLM Config → "College WhatsApp & SMS (MSG91)"** = `llm_provider_configs` rows
`application_feature='college-reminders'`, `provider_key` `msg91_whatsapp` (default_model = approved template name,
metadata integrated_number/language) and `msg91_sms` (default_model = DLT Flow template id). Env vars
(`MSG91_AUTHKEY`, `COLLEGE_GUARDIAN_WA_TEMPLATE`, …) are the fallback. Templates need one body variable.

## Early warning → recovery plans
`remedial_plans`: opened when a learner is at risk (attendance below minimum, or provisional marks below pass) in an
unpublished course. Tasks: attend, redo each weak gradebook component, a personal **recovery practice paper**
(10 bank questions, if the bank has any), meet faculty/mentor. Refreshed daily; **recovered** automatically when
no longer at risk; **escalated** (parent message) after 21 days with no improvement. Staff may close with a reason.
Screens: Academics → Early warning (Run check now), Course → Recovery plans, student My Courses → My recovery plans.

## Exam preparation
`exam_question_bank` (per college + course code; staff-only RLS, students never read answers), CSV
`course_code,unit,question,type(mcq|descriptive),options(a|b|c),answer(option no. / model answer),marks,year,session`.
`mock_exams` (section-wide `mock` or per-learner `recovery`) built by `create_mock_exam`; students take them via
`start_mock_exam`/`submit_mock_exam` (MCQ auto-scored; written answers marked by faculty with `grade_mock_attempt`).
**Pass prediction** = 60% mock average + 40% internal marks (either alone if only one); below attendance minimum
= At risk. Screens: Course → Exam prep; student My Courses → Exam prep.

## Employer-facing proof
- **Verified skill transcript**: student creates a link (My Courses → Share with employers) → public
  `/transcript/<token>` (`verify_skill_transcript`, anon): published grades + course outcomes, employer-scored
  projects, completed internships; never phone/email. Valid 1 year, revocable.
- **Employer-scored projects**: faculty invite from Course → Projects → public `/employer-review/<token>`; 4 criteria
  0–10 (accuracy, business relevance, completeness, job readiness) → score /100, once per link, 30-day expiry.
- **Leaderboard** (Academics → Leaderboard, signed-in only): live colleges, score = 35% pass + 20% attendance +
  20% active learners (30 d) + 15% employer score + 10% recovery rate; filter by own state.

## Faculty impact index
`college_faculty_impact(institute)` (academic admin / leaders; CSV download) and `my_faculty_impact()` (own, on
Today): 40% pass rate + 30% recovery rate + 30% class improvement (first → latest gradebook component; 50 = no
change, ±2 per point); missing parts are re-weighted.

## Gotchas
- Pre-existing `supabase/tests/college-curriculum-agent.sql` fails on maker-checker publish (unrelated, predates this).
- PROD data on 2026-12-05: SRM Easwari 900 courses / RGCMS 285 / Thakur 8 — 8 with faculty, 1 HOD, 0 timetable slots;
  they need the colleges' staff + timetable CSVs, then go-live.

## PROD release — v1.1.89 (`e13e516a3`, cherry-pick of UAT `47c718c86`), 5 December 2026

- Migration `20261205150000_college_gaps.sql` dry-run on PROD in a rolled-back transaction with `supabase/tests/college-gaps.sql`
  (ALL COLLEGE-GAPS CHECKS PASSED), then applied; the DB test passes again on live PROD. DB-Scripts header PROD → applied.
- Release dir `/opt/banking/staged-college-gaps-e13e516a3`, backup `/data/backups/prod-college-gaps-20261205T155100Z`
  (dist, functions, app source, pg_dump). Functions `bulk-create-users`, `college-guardian-alerts`, `manage-llm-providers` updated.
- **No college is live** after release (`institutes.college_live_at` all NULL), so no reminders are queued; PROD also has no
  college WhatsApp/SMS templates configured. Nothing is messaged until an admin completes a college's go-live checklist and
  enters the MSG91 templates in Admin → LLM Config.
- Observed after release: college faculty (e.g. RGCMS Reema, Faculty, PROD) see only Today, My Courses, Foreign Language
  Practice, Academic curriculum, Subscriptions, My Profile — the trainer menus (Assessments, Grading, Dashboard, Reports,
  Manage Candidates) are hidden for college faculty by design of this release. Today says "not assigned to any course this
  semester" between terms (Sem 1/3 ended 30 Nov, Sem 2/4 start 14 Dec) although My Courses lists the Semester 2 courses.

## Faculty menus and Today semesters — UAT `1d4e62464`, PROD `v1.1.90` `7750acda9` (5 December 2026)

- College faculty (account role `teacher`, institute org) land on **Today** and see the college menus **plus** the teaching
  menus of the Faculty journey (`COLLEGE_FACULTY_TEACHING_TABS` in `TrainerJourney.tsx`): Dashboard, Candidate Progress,
  Candidate Engagement, Completion Funnel, Manage Candidates, Assessments, Create Assessment, Assessment Mapping, Question
  Bank, Grading, Proctoring, Assessment Reports, SWOT, Practice Analytics, Curriculum Insights, Coding Insights. Corporate
  menus (Modules, Module Content Builder, Simulations, LLM Usage, BI…) stay hidden.
- `public.faculty_today()` uses new `private.active_terms(institute)`: every term running today; if none, the next terms to
  start; if none, the latest started. `private.resolve_term` (single term, latest start) is still used by College overview,
  faculty impact and term reports, so a college running two semesters in parallel shows only one of them there (open).
- Migration `20261205170000_faculty_today_active_terms.sql`; DB test `supabase/tests/faculty-today-active-terms.sql`
  (rolls back). PROD backup `/data/backups/prod-faculty-today-20261205T162324Z`.
- Re-test kit: `~/banking-checks/rgcms-faculty/faculty-retest.cjs` (`ENV=uat|prod`, `ONLY=tab,tab`): RGCMS faculty Reema
  (9820000010) via admin magic link; checks sidebar 18/18, corporate menus hidden, each menu opens with no page error/failed call.
- Gotcha for tests: every full page load calls `/auth/v1/logout?scope=others` (single active session), so two testers using
  the same account cancel each other's sessions (403 on `/auth/v1/user`). Use separate accounts or `scope=local` sign-out.

## Faculty E2E fixes — Development `9c1844da9`/`98bc14e9f`/`3e3a525af`, UAT `c06ecab8e`, PROD `v1.1.91` `3ada06acb` (5 December 2026)

Found by the RGCMS Faculty-journey E2E run on UAT (Reema, MMS Finance Sem 2).
- **Assignment groups save members.** `private.check_assignment_group_member()` used `old` as a table alias, which PL/pgSQL
  treats as the trigger's `OLD` record → every insert into `course_assignment_group_members` failed ("ambiguous"). Migration
  `20261205153500_assignment_group_member_trigger_alias.sql` renames the alias (`existing_member`); function-only, no schema
  change. Checks it still enforces: learner in the course section, group size ≤ `max_group_size`, one group per assignment.
- **Proctoring events persist.** `TakeAssessment` sends `event_data: {}` instead of `null` (the column rejects null), and closes
  the audio context once (no "Cannot close a closed AudioContext" error on submit).
- **Question-level analytics count graded written answers.** A free-text response with no selected option but a grader verdict
  (`is_correct` set by manual review) now counts as answered/correct in Assessment Reports → question analytics.
- UAT deploy snapshot `~/banking-sb/snapshots/20261205T173252Z`; PROD backup `/data/backups/prod-faculty-e2e-20261205T173556Z`
  (dist, source, previous function definition, pg_dump). Verified on both: a rolled-back group-member insert succeeds (it fails
  on the old function), new bundles serve, `/login/trainer` loads with no page errors.

## Job Readiness Score (0–100)
Migration `20261205200000_job_readiness_score.sql`; DB test `supabase/tests/job-readiness.sql`; unit `src/test/jobReadiness.test.tsx`.
`private.job_readiness_rows(institute, student)` per student: learning modules 20% (avg `student_module_progress`,
keyed by students.id or auth uid), assessments 25% (best % per assessment, completed `assessment_attempts`),
simulations 15% (best `sim_attempts.total_score` per pack, submitted, not preview), AI interview 15%
(`interview_sessions.overall_score` is /10 → ×10, graded), projects 15% (faculty `course_project_reviews` marks/max +
submitted employer scores), attendance 10% (held classes in the **last 180 days**). Signals with no evidence are left
out and weights rescaled; `coverage` = % of weight with evidence. Bands (UAT `d809463df`: **Job ready / Nearly ready also need coverage ≥ 50%**, otherwise shown as Developing — `READINESS_MIN_COVERAGE` in `collegeGapsRules.ts`): ≥75 Job ready, 55–74 Nearly ready, 35–54
Developing, <35 Getting started.
Screens: student My Courses → Job readiness (score, bars, next step); Academics → Job readiness (TPO/academic admin;
department + minimum-score filter, CSV shortlist); trainer console College overview shows it to principals (whole
college) and HODs (own department); public `/transcript/<token>` shows the score (`verify_skill_transcript` →
`job_readiness`). RPCs: `my_job_readiness()`, `college_job_readiness(institute, department, min_score)`.
PROD 2026-12-05: only ~12 college students have any scored activity (activation gap); ~30 ms for a 1,000-student college.

## RGCMS exam bank (pilot content)
130 **university-pattern practice** questions (not past papers; session label "Practice — university pattern
(PluginLive)") for 10 MMS Finance subjects — C1PM402, C1PM404, C2PM414, F3PM507, F3SK508, F3PE509, F3PE516, F4PE533,
F4PE536, F4PE537 — 10 MCQ (2 marks) + 3 written (10 marks, model answers) each. Loaded into `exam_question_bank` for
RGCMS on UAT (b52ad5c7…) and PROD (940adefa…) on 2026-12-05. Source + loader: `~/banking-checks/rgcms-exam-bank`
(`questions.py`, `build_sql.py <dir> <institute_id>`). Real past papers to come from the RGCMS exam cell via
Course → Exam prep → Import; model answers need faculty review.

## College E2E5 UAT test fixes — UAT `d809463df`, PROD `v1.1.93` `8382acc79` (6 December 2026)

From the 5-college E2E5 journey test (`~/banking-checks/college-e2e5/run/REPORT.md`, re-test `verify-fixes.cjs` + `verify-b8.cjs`, all PASS on UAT).
Migration `20261206100000_assessment_and_sim_assignment_scope.sql` (function + policy only); DB test `supabase/tests/assessment-sim-scope.sql` (rolls back).

- **Assessment access is assignment-only in the DB too.** `private.user_can_access_assessment` = published + institute gate + (candidate
  override OR an accessible mapped module). The `metadata.student_visible` path (restored 2026-10-07 for seeded assessments) is gone: since
  2026-10-29 the UI already listed only assigned/module-mapped assessments, but any student could still read unmapped student_visible
  assessments and their `assessment_questions.correct_answer` through REST (16 published on UAT, incl. Trainer Create Assessment ones,
  whose builder still writes `student_visible: true`). Known open: an *assigned* candidate can still read `correct_answer` of their own
  assessment via REST (the take screen reads questions directly).
- **`sim_assignments` read scope**: own row (learner), admin, or curriculum staff for rows they assigned, packs they own, their institute's
  rows, or students `private.trainer_can_view_student_data` allows (was every trainer/teacher → all 1,215 rows).
- **Plan prices** come from the admin plan catalogue (`subscription_plans`, `usePlanPrices()` / `formatPlanPrice()` in
  `useMenuAccessControls.ts`); `TIER_META` no longer has prices (student badge was ₹599, catalogue ₹999). `InstituteSubscriptionView` keeps its
  own institute-contract price list.
- **Admin → Billing & Plans → Subscriptions** stats are live: candidates per tier (exact counts), paid-plan count, paid plans at list price per
  month. The old fixed "1,000 subscribers / ₹131.7K / 3.2% churn" and the made-up revenue-trend chart are removed.
- **Upgrade Plan — Manual Payment** offers only plans priced above the learner's current plan ("already on the highest plan" otherwise).
  UAT still has **no `public_payment_instructions`**, so Submit stays disabled until an admin enters real UPI/bank details.
- **Admin → Bulk upload** has an optional **Department** column; `bulk-create-users` saves `students.department` for candidates and, for a
  college, requires it to match one of `institute_programs` (stored with the programme's spelling). Existing E2E5 students 001–100 still have
  no department.
- **Role vs plan denials**: `ROLE_ACCESS_MESSAGE` ("This page is not available for your role…") for AdminRoute, InstituteRoute,
  AdminAccessDenied, Trainer Journey college-role tabs and non-college Academics; `MENU_ACCESS_MESSAGE` ("upgrade your plan…") only for plan locks.
- **Learning tracker** charts segments in minutes when the period total is under 2 h (sub-0.1 h segments used to vanish → "No learning time").
- **Create Assessment** labels are linked to their inputs (`ac-*` ids).

**PROD v1.1.93** (`release/prod-v1.1` `8382acc79`, cherry-pick of UAT `d809463df`), 6 Dec 2026 04:02Z: migration dry-run + `assessment-sim-scope.sql`
passed on banking_prod in a rolled-back transaction, then stage/publish (`/tmp/e2e5-stage` on the PROD VM; snapshot
`/data/backups/prod-e2e5-fixes-20261206T040205Z` incl. the old function/policy SQL for rollback); `bulk-create-users` redeployed; bundle
`index-fKkS5jEn.js`. PROD checks: 0 non-assigned access pairs on the 7 unmapped student_visible assessments (11 historic attempts by
non-assigned learners, none in 30 days, lose access to those assessments); 28/29 assigned overrides open (the 1 is blocked by the unchanged
institute gate); a college teacher now reads 0 of 1,215 sim_assignments; bundle has the role message, no ₹599/mo, no fake churn.
PROD also has **no `public_payment_instructions`**, so learner upgrade requests stay disabled there too.

## HOD My department, Approvals inbox, student Today — UAT `ace5aa5cb`, PROD `v1.1.98` `abbf9950c` (7 December 2026)

Migration `20261207100000_hod_department_workspace.sql` adds read-only RPC `department_course_overview(institute, department, term)`:
one row per course of the department in the semester (section, faculty, students, classes held, avg attendance, short and at-risk
learners, lesson-plan items/delivered, results status, pass % once published, last class). Same access as `college_overview`
(college leader or the HOD of that department; others 42501) and the same `private.term_learner_rows`, so numbers agree with
College overview; courses with no learners yet are still listed. DB test `supabase/tests/hod-department-workspace.sql` (rolls back);
UI tests `src/test/hodWorkspaceStudentToday.test.tsx`; live kit `~/banking-checks/college-e2e5/live-hod-today.cjs` (14 checks, PASS on UAT).

- **Trainer console, College menus**: **Approvals** (HOD, principal, mentors) and **My department** (HODs). HODs no longer see
  College overview (principal / academic-admin view). Plain faculty see neither.
- **My department**: headline Students · Average attendance · Students at risk · Syllabus covered · Results waiting; tabs Courses &
  sections (flags "Waiting for you" and "No faculty"; Open → course workspace as HOD), Faculty (built from the course rows),
  Students at risk (with reasons), Job readiness (department). Semester picker; department picker for multi-department HODs.
- **Approvals**: course results to approve/return (HOD, status `submitted`), principal sign-offs (status `approved`, not signed,
  only when the college's principal sign-off is on), syllabus versions / textbook lessons to check (`CurriculumReviewQueue`), mentee
  leave (mentors; leave is still decided only by mentors / academic admin). Today's "Waiting for you" items for results, lessons and
  leave link here.
- **Student Today** (`/today`): today's timetable classes (weekday + validity), unsubmitted assignments due within 7 days (overdue
  only if late work is allowed), open tests (published, assigned, not completed, within start/end) with Start, attendance warning,
  newly published grades, links to lessons / Robo Faculty / job-skills home, Job Readiness Score + next step, Share with employers.
  `/candidate/home` sends learners who are in a class section to `/today`; `/candidate/home?classic=1` keeps the job-skills home.
- **Student sidebar**: a "College" group first (Today, My Courses, Job readiness → `/my-courses?area=job-readiness`, Share with
  employers → `?area=share`), shown only to learners in a section and gated by the My Courses menu permission.
- **Plan provided by the college**: when `my_effective_access` says the organisation is a college whose subscription or default plan
  covers the learner (`isPlanProvidedByCollege`), Subscription & Plans shows "Your plan is provided by your college" instead of
  View Upgrade Options.
- Gotcha: running `vite` dev rewrites `supabase/functions/mcp/index.ts` (projectRef) — never commit that change.

## Learners join their class sections; college learning path (subject scores / job role) — UAT `c8f8c6c3e`, PROD `v1.1.97` `c7d6b67e8` (7 December 2026)

**Why:** only the bulk roster import placed learners in class sections. A learner added one at a time — faculty/trainer
**Add student** (`trainer-bulk-import` action `create-one`), institute onboarding — had no section, so My Courses, the
academic curriculum and Today were empty (PROD 9820000012 Mahalakshmi Prakash, RGCMS MMS Finance, added by Reema 12-06;
also 3213213213 / 4324324324). `batch_id` on those rows is the trainer roster ID ("1"), not an admission year.

**Section auto-enrolment** (migration `20261207140000_college_section_auto_enrol.sql`, test
`supabase/tests/college-section-auto-enrol.sql`):
- Programme = `institute_programs` with the learner's institute + degree + department (`metadata.specialisation` wins
  over department); must match exactly one programme.
- Batch = `students.metadata` `batch` / `batch_year` / `admission_year` (a year), else the batch of a core section of that
  programme they already have, else the programme's **newest batch with an open core section**.
- Joins every core (non-elective) section of that programme + batch whose term has not ended. Electives stay the
  learner's choice (`choose_elective`). A learner who already has an open core section in the programme is left as placed.
- Triggers: `students_join_sections` (after insert / update of institute, degree, department, metadata, status) and
  `class_sections_take_batch` (a new core section for a term takes its batch — next semester needs no roster upload).
- Backfill for learners without a section ran with the migration. Dry run on PROD (rolled back): 3 learners → their
  programme's 2026 batch Semester 2. UAT: none pending. Verified on UAT: Reema `create-one` → "MMS Finance 2026 batch —
  Semester 2", 11 subjects (`~/banking-checks/rgcms-e2e/add-student-wiring.mjs`, removes its test student).

**Learning path for college learners** (`/learning-path`, `src/lib/collegeStudyPlan.ts`,
`src/components/college/SubjectGoalsForm.tsx`, test `src/test/collegeStudyPlan.test.ts`). Learners with college subjects
see two tabs:
- **Subject score goals** — target % per subject of the semester in progress (between semesters: the next one; this
  differs on purpose from My Courses' "last started" rule) + study hours a week. Every syllabus topic not mastered
  (lesson read and quiz ≥ target) is spread over the weeks to the semester end; subjects furthest from target (×credits)
  come first (smooth weighted round-robin, syllabus order kept per subject). Current score = published result, else the
  average of lesson quizzes. One milestone per week + a revision/mock-exam milestone per subject in the last week. Each
  entry opens `/academic-curriculum?subject=&unit=&topic=&lesson=`. Saved in `learning_paths` with
  `metadata.kind = 'subject_scores'` (targets, hours); **Regenerate** keeps the targets. No LLM call.
- **Job role** — the existing role path (mapped role modules or `ai-learning-path`) plus up to four best-matching units per
  semester subject (top 3 subjects) by word overlap with the role name, description / JD and competencies.
- PROD has **0 `job_roles`** (UAT has some): the role tab uses the suggested roles + AI generation until roles are mapped.
- UAT browser check (`plan-ui.cjs`, RGCMS 9900000026, restores the learner's own path): Semester 2, 11 subjects, 263
  topics / 21 weeks / 31 milestones, entry opens the topic, regenerate keeps targets, Credit Analyst path + 6 subject
  units, 0 page errors. The DPDP notice was accepted for that UAT test learner.
- **PROD `v1.1.97`** (`c7d6b67e8` = cherry-picks of `6486fee52`, `1ae2a0824`, `c8f8c6c3e` onto v1.1.96; the HOD/Today commit
  `ace5aa5cb` is NOT on PROD). Published 2026-12-07 03:26Z, snapshot `/data/backups/prod-college-enrol-plan-20261207T032635Z`
  (`placed.txt` lists backfilled rows). Backfill placed 9820000012 Mahalakshmi Prakash and 4324324324 → MMS Finance 2026
  batch — Semester 2, 3213213213 → MMS Marketing 2026 batch — Semester 2. Read-only PROD check
  (`prod-9820000012-check.cjs`): 9820000012 sees 8 Semester 2 subjects (all with topics) in My Curriculum and the two
  Learning Path tabs, 0 page errors. Undo: drop triggers `students_join_sections`, `class_sections_take_batch`.

**PROD v1.1.98** (`release/prod-v1.1` `abbf9950c`, cherry-pick of UAT `ace5aa5cb`, on top of v1.1.97), 7 Dec 2026 03:32Z: migration + 
`hod-department-workspace.sql` rehearsed on banking_prod in a rolled-back transaction (passed), then stage/publish (`/tmp/hod-stage` on the
PROD VM; snapshot `/data/backups/prod-hod-today-20261207T033153Z`; no edge functions changed; bundle `index-D9RYD5nP.js`). Stage drift check
found PROD's `src/test/menuRbacReconciliation.test.ts` still at the `ea31c4343` copy (test-only, never installed by an earlier release);
accepted and replaced. PROD checks (read-only): the one PROD HOD (Finance) reads 15 courses / 375 learner rows via
`department_course_overview`; a student and a non-HOD faculty of the same college get "Not allowed"; `/today` serves the new bundle.

## UAT ↔ PROD sync, 7 December 2026 — UAT `ccba164f6`, PROD `v1.1.99` `c84c45ade`

Gap review (content diff of UAT vs `release/prod-v1.1`, not patch ids — PROD releases are cherry-picks/staged copies):
- **On hold by decision (do not touch):** new student LMS design (`src/student-lms`, off via `VITE_STUDENT_LMS_V2_ENABLED`) and
  the UAT-only video suggester fixes (`ai-video-suggest`, 4 Nov). `OtpRecoveryActions` keeps accepting the old
  `requestedAt` prop so the held LMS login needs no edit.
- **PROD → UAT (UAT was missing PROD fixes):** `execute-code` requires a signed-in account + validates input
  (0f0dacf74); one-minute resend window for sign-in codes (12255ab0a: `_shared/login-otp-timing.ts`,
  `reserveLoginOtpSend` on `auth_login_otp_rate_limits.last_sent_at`, `otp_cooldown` 429 + `retry_after_seconds`,
  Resend unlocks at the server deadline). Verified on UAT: code runner 401 signed out / runs signed in / 400 oversized;
  2nd code request within 60 s → 429 `otp_cooldown` (temporary example.com student, removed).
- **Local-only fixes shipped (UAT + PROD v1.1.99):** trainer/admin module list keeps mapped modules when topics fail to
  load ("Topic count unavailable" + Retry), wraps long titles (1c20a0ab2); simulation persona and assessor are told
  today's date in India (`todayLine()` in `_shared/sim-rules.ts`, 520297e76).
- **Shipped in v1.1.128 (11 December 2026):** UAT's individually assigned language-practice demos (ea0bd67ac/871c6b52c,
  `curriculum.metadata.private_language_practice` + Robo Faculty guard) differ in design from PROD's section-based demos
  (`PL-DEMO-LANG-` / `PL-PRACTICE-` codes) — not a missing guard on PROD. Local 5d7916ec8 (admin lesson approvals) is
  stale: its 12-03 migration would overwrite newer academic functions; needs rework before shipping.
- Test baseline: the full vitest run has 42 pre-existing failures on UAT (live-DB RLS probes etc.); the sync branch had
  the same 42 and no new ones.

## Trainer assessment report "View / Download" 403 — UAT `8f27db015`, PROD `v1.1.100` `b15aa4dc1` (7 December 2026)

The trainer's Assessment Reports / Grading list (`pil-admin/AssessmentAnalytics`) shows every attempt the trainer can read
under RLS (`assessment_attempts_scoped_read`: owner, admin, `grading` tab staff, or
`private.trainer_can_view_student_data` — institute / roster scope). The `assessment-report` edge function, which serves
**View / Download**, allowed a trainer only for candidates linked in `trainer_students`, so college faculty saw attempts
and got 403 `forbidden` ("API error"; UAT nginx 10:16Z 4×, reproduced as RGCMS Reema: 3 attempts, 3×403).
Fix: the function reads the attempt with the caller's own client and serves the report exactly when RLS returns the row.
Verified on UAT: Reema 3×200; an unrelated student on the same attempt → 403; owner → 200. Excel / PDF buttons are
built client-side and were not affected. Test: `src/test/instantAssessmentReports.test.ts`.
PROD (published 10:50Z, snapshot `/data/backups/prod-report-403-20261207T105047Z`): a rolled-back per-trainer RLS check
showed all 26 PROD trainers with visible attempts had been refused some reports (632 attempts in total); the new rule
serves every attempt their list shows.

## College student journey: five-part menu, one semester rule, college wording, lessons launch step — UAT `ff9c85e17` (7 December 2026, PROD not done)

From the 12-07 student-journey review (35 menu items, ~20 empty pages, semester shown differently per screen; PROD
RGCMS 1 approved lesson for 1,429 syllabus topics). **Scope: only learners in a college class section**
(`my_courses` has rows); corporate candidates, trainers (incl. college faculty) and admins are unchanged.
- **Menu** (`src/lib/collegeStudentMenu.ts`, used by `AppSidebar`): Today · Learn (Academic Curriculum, Robo
  Faculty, Learning Path, language practice) · Practice (Assessments, Quiz, Interview Practice, AI Coach) · Career
  (Job readiness, Share with employers, Certificates) · Me (My Courses, My Progress, Profile); every other permitted
  menu sits under one collapsed "More tools & reports" node — no access removed. Menu-access permissions still apply.
- **Semester rule** (`currentTermRows`): running semester, else the **next** one between semesters (same as the
  study plan), else the last. Today / My Courses add "· starts 14 Dec"; Today's results card shows the latest
  semester with published results; My Courses points to Transcript & CGPA before the semester starts.
- **Wording** (`useIsCollegeLearner`): Dashboard subtitle (no "bank job ready"), subscription badge "Provided by your
  college" (when the college supplies the plan), certificates empty state for college learners.
- **Launch checklist** (institute Academic setup only; migration `20261207160000_college_checklist_lessons_step.sql`):
  new required step "Every course has at least one approved lesson students can open" (approved academic topic
  package, or topics in a linked curriculum). Gates go-live like other required steps; live colleges stay live.
  UAT now: RGCMS 1/66, SRM Easwari 1/201, Thakur 0/8 courses ready.
- **Proof of scope**: crawl before/after on UAT (`~/banking-checks/student-journey-review`, `compare.py`): corporate
  candidates 2667788999 + 9687543258 (34 pages) and trainers 8452857836 + Reema → identical; college 9900000026 →
  only the intended 8 pages differ, 0 page errors. Tests `collegeStudentMenu.test.ts`, `currentTermRows.test.ts`,
  `supabase/tests/college-gaps.sql` (its "today's class listed" check fails after class hours IST, pre-existing).

## HOD bulk approval of topic lessons + approvals-queue count — UAT `b04608f9b`, `97575a736` (8 December 2026, PROD not done)

- **Bulk approval** (course preparation panel, `AcademicPreparationPanel`; college academic curricula only — reached by
  HODs from Trainer console → Approvals → Review): one review note (≥10 chars) and **Approve all ready topics (n)** or
  **Approve unit N (n)**. Ready = pending, prepared by someone else (maker-checker), video discovery `ready`/`no_match`.
  Each topic still goes through `review_academic_package` (validation, source + permissions, video, simulation rules);
  failures are skipped and listed with the reason; Stop after current topic. Bulk *generation* (25 topics per run)
  already existed in the same panel. Test `src/test/academicBulkApproval.test.tsx`.
- **Approvals queue count** (migration `20261208020000_review_queue_counts_topic_lessons.sql`): `curriculum_review_queue`
  counted only pending units ("0 unit(s) / topic packages waiting" with 2 topics pending); now "N unit(s), M topic
  lesson(s) waiting" and the topic maker's name. Test assertion in `supabase/tests/academic-learning-packages.sql`.
- Live UAT check (`~/banking-checks/rgcms-e2e/bulk-prep.mjs` + `bulk-approve-ui.cjs`): Reema prepared 2 RGCMS C2PM412
  topics (videos marked no_match for the test), Varun bulk-approved both from the UI → both `approved` with his note,
  0 page errors. They stay published on the UAT test course.
- Scope proof: corporate candidates 2667788999 / 9687543258 and trainers 8452857836 / Reema crawled after the deploy →
  identical to the previous crawl (34 pages + trainer menus).

## Academic Curriculum landing between semesters (2026-12-08)
Between semesters (RGCMS: Sem 1/3 ended 30 Nov, Sem 2/4 start 14 Dec) the landing page showed the semester that had
ended, whose subjects had no approved curriculum → every card "0 topics · 0 approved lessons" (looked blank).
- **UAT** (`bf536ea2c`, on top of `ff9c85e17`): `currentTermRows` = running term, else the **next** term, else the last
  (applies to Academic Curriculum, My Courses and Today). Landing lists subjects with topics first, heading names the
  semester, empty subjects read "Lessons coming soon" with a count of subjects waiting for the college.
- **PROD v1.1.104** (`4b7c3a967`, backup `/data/backups/prod-academic-curriculum-20261208T030820Z`): same landing UI;
  `currentTermRows(rows, today, "next")` used by Academic Curriculum only — My Courses/Today keep "last started" until
  `ff9c85e17` is released to PROD; when it is, take its `currentTermRows` (drop the `between` parameter).
- Data gap: PROD RGCMS has approved curriculum for 8/40 Sem 2 and 10/53 Sem 4 subjects; the rest show "Lessons coming soon".

## Today's study + code-review fixes — UAT `60eec1ef8`, `c2f173481`, `3f0519d16` (8 December 2026, PROD not done)

- **Today's study** (college learners' `/today`, `TodayStudyCard` + `src/lib/collegeDailyPlan.ts`): up to two published
  lessons to read and one quiz to take, in the order of the active subject-score plan (falls back to the syllabus when
  the plan points to another semester), else the syllabus with subjects in turn; each lesson used once; every step
  opens the exact topic. Weekly streak (Monday-start, calendar weeks) + this week's count. College lesson progress is
  NOT readable directly (`curriculum_topic_progress` restrictive policy `academic_progress_write` hides
  college_academic rows; academic RPCs own them), so the streak uses each lesson's `studied_at` from the subject index.
- **Code-review fixes**: launch-checklist lessons step also counts unit-review lessons (migration
  `20261208030000_college_checklist_lessons_unit_path.sql`); bulk approval reports the real count when stopped;
  Today shows work due / attendance of a semester that ended in the last 30 days and "Results published" only for the
  current semester or one ended ≤60 days ago; college "More" menu keeps the original nodes (icon-only sidebar works).
- **Performance (Modules / Tech Assessments / Reminders slow pages) — investigated, not shipped.** Causes measured on
  UAT: whole-table reads of `topics` / `admin_module_topics` (per-row `module_content_visible_to` ≈ 4 ms × 895 rows;
  ~37 ms per call) and `curriculum_assignments` (per-row access functions + nested `students` RLS; the Reminders query
  ≈7.6 s). A per-key RLS rewrite kept rows identical for 11 users but made single-module topic reads slower
  (35 → 354 ms) and did not speed the real Reminders query, so it was dropped
  (`~/banking-checks/student-journey-review/perf/attempt/`). Real fix needs a set-based rewrite of module visibility
  (`user_can_access_module` per user, not per module) and of `curriculum_assignments` / `students` read policies.
- **E2E on UAT after the final deploy**: corporate candidates 2667788999 / 9687543258 (34 pages) and trainers
  8452857836 / Reema → identical to the previous crawl; college 9900000026: Today's study → Read opens the topic →
  after reading, "1-week streak · 1 topic this week" and the step becomes "Take quiz"; 0 page errors; full vitest
  = the same 42 pre-existing failures, none new.

## Answer-key privacy, quick syllabus approval, online payment gateway, HOD leave, course groups — UAT `701e5cb26` (8 December 2026)

**PROD `v1.1.116` `7c02c1043` (10 December 2026):** answer-key privacy, quick syllabus approval, HOD leave and course groups, plus the repeated `erase_user_data`
(`20261209190000`). Snapshot `/data/backups/prod-v1116-20261210T063857Z`. **The online payment gateway is not on PROD** (needs provider test keys and one test payment).
Rolling the web app back needs the old read rule on `assessment_questions` back as well, because the old app reads that table directly (SQL is in `publish.sh` of the release).
Checks: `~/banking-checks/prod-release/check.cjs` (UAT, `ONLY=1|4|5|6`), `prod-look.cjs` (PROD, view only).

Migrations `20261208100000`–`20261208130000` (deploy snapshot `20261208T035338Z`); DB tests `supabase/tests/{assessment-answer-key,
quick-syllabus-approval,payment-gateways,hod-leave-approval}.sql`; UI tests `src/test/paymentGatewaysAndSyllabus.test.tsx`, `courseAreas.test.ts`.
DB-Scripts: `Banking LMS College Mode/…__quick_syllabus_approval.sql`, `Banking LMS Payments/…__payment_gateways.sql` (UAT applied, PROD pending).

- **Answer key**: candidates load questions through `candidate_assessment_questions(assessment)` — `correct_answer`, `correct`,
  `explanation`, `expected_answer` are blank until `private.can_review_assessment_answers` (max_attempts set and all used); unlimited
  tests never reveal them. Direct `assessment_questions` reads: admins, trainers (published), the creator, or a candidate who may review.
  TakeAssessment and the in-journey taker use the RPC; grading stays in `grade-assessment-attempt` (service role). Side effect: the
  student Question Bank no longer lists assessment questions with answers.
- **A course shows its syllabus only from its own department's published version** (`academic_subject_listing` joins the version's programme to the section's programme). Subjects shared by several departments
  (RGCMS Marketing, HR, Operations, Systems) need one version per department; linking them to the Finance version shows nothing. Publishing matches courses by **code**, so codes must agree with the syllabus document.
  Done for RGCMS on 11 December 2026 on PROD and UAT: every course is approved. C2PE419 follows "version 2" (Data Analytics & Visualisation instead of Prompt Engineering). SWAYAM courses and S4PE537 have no units.
- **Quick syllabus approval**: `course_offerings.syllabus_reference/url/approved_by/approved_at`; `approve_course_syllabus(offerings[],
  reference, url, approve)` and `syllabus_approval_queue(term, institute)`. Who: the course department's HOD; departments without a HOD →
  principal or academic admin. Counts for the checklist's "HOD has approved every course's curriculum" step (the "approved lesson" step is
  unchanged). Screens: Approvals inbox ("Course syllabus to approve") and Academic set-up → Curriculum agent (top).
- **Online payment gateway** (Admin → Billing & Plans → Online payment gateway): `payment_gateway_configs` (Razorpay / Cashfree / Stripe;
  test or live; one active; secrets only server-side — RLS without policies, masked admin RPCs), `payment_orders`. Edge functions
  `payment-gateway` (signed in: `create_order` at the catalogue price, upgrades only; `verify`) and `payment-webhook` (public,
  `?provider=…`, provider signature required). `apply_paid_payment_order` (service role only) records an approved `payment_requests` row
  (`payment_method online:<provider>`) and sets the plan on profiles/students once. Student "Upgrade Plan" shows "Pay ₹X now" when a gateway
  is active; Cashfree/Stripe return to `/payment/return`. Self-hosted gotcha: the webhook needs `"payment-webhook"` in `PUBLIC_FUNCTIONS` of
  **`~/banking-sb/function-fixups/main/index.ts`** (the deploy overlays that onto `functions/main`; editing functions/main alone is reverted).
  Done on UAT (backup `index.ts.bak-*-payment-webhook`). Functions read `SITE_URL` for the return URL. No gateway is configured yet; a
  real sandbox payment needs provider test keys.
- **HOD leave**: `private.is_student_hod`, `decide_leave_request` also allows the student's HOD, `hod_pending_leave()`; shown in Approvals
  ("Leave and on-duty requests", merged with mentee leave).
- **Course page**: the 16 views are grouped into Classes, Content, Work, Marks, Students (`src/lib/courseAreas.ts`).

## PROD release v1.1.105 (`169fdacc`, 8 December 2026) — college student journey + HOD bulk approval + Today's study

Cherry-picks of UAT `ff9c85e17`, `b04608f9b`, `97575a736`, `60eec1ef8`, `c2f173481`, `3f0519d16` onto v1.1.104;
migrations `20261207160000`, `20261208020000`, `20261208030000` (function replacements only), applied in one
transaction; snapshot `/data/backups/prod-college-p0-20261208T035730Z` (DB dump + dist + functions).
- `currentTermRows` on PROD had a `between: "next"` parameter (v1.1.104, used only by Academic Curriculum); it now
  matches UAT (next semester between terms for every college screen), and Academic Curriculum calls it without it.
- Remaining PROD↔UAT differences in touched files are PROD's own: Academic Curriculum has no individual
  language-practice demos (design split, not shipped), Dashboard keeps PROD's `useOrganizationType`.
- PROD launch checklist (lessons step): SRM Easwari 2/202, RGCMS 0/69, Thakur 0/8 courses with an openable lesson.
- PROD checks (test accounts only, read-only): Reema's trainer console identical before/after; RGCMS 9900000026
  sees the five-part menu (its 7 Learn/Practice links were already allowed inside collapsed groups), "Semester 2 ·
  starts 14 Dec", Today's study → opens C2PM412 "types of research", college wording; 0 page errors. Varun's
  Approvals loads (C2PM412 shows "0 unit(s), 0 topic lesson(s) waiting": course flagged pending with nothing waiting).
  No sanctioned corporate-candidate test account exists in PROD LMS; corporate safety rests on identical gated code +
  the UAT corporate before/after crawls.

## College student gaps 1–10 — UAT `e15203f50`, PROD `v1.1.109` `57899fe1f` (9 December 2026)
From the 12-09 college-student audit. Everything is gated on "college student" (`my_courses` rows, not admin/taxonomy
editor — `useIsCollegeStudent`); Corporate, Trainer and Corporate Candidate journeys are unchanged.
- **One home**: `/`, `/dashboard`, `/candidate/home` and `/journey/student` (without `?tab=`) redirect a college student to
  `/today` (`CollegeStudentToToday`). Today also shows *My learning hours*; the "Job skills practice" button is gone.
- **Menu**: corporate "More" group cut to Reminders + Subscription (`COLLEGE_MORE_KEYS`); Practice group adds Quiz +
  Interview Practice. Subscription tab lists only the college plan's menus (`COLLEGE_JOURNEY_KEYS`).
- **Practice**: Quiz with no assigned modules shows the semester subjects (topic quizzes + practice paper); Interview
  Practice lists current-term subjects as "Semester subject" modules (units + topics, max 12).
- **Exam prep**: `my_exam_prep()` uses `private.active_terms` (same rule as the rest) and returns `bank_questions`.
  **Self-serve practice paper**: `start_practice_paper(offering, n=10)` → `mock_exams.kind='practice'` built from
  `exam_question_bank` (3–20 questions, 30 min); only the course's students (42501), max 5/day, empty bank → P0001.
- **Job Readiness**: modules signal also counts academic lesson quizzes (`curriculum_topic_progress` of the student's
  own course curricula); assessments signal also counts graded `mock_exam_attempts` (practice papers / mocks). The
  next step only suggests things the student can do (lessons, practice paper, AI interview).
- **AI Coach** (`ai-coach`, `ai-personal-coach`, `chat` via `_shared/coach-safety.ts`): `my_coach_academic_context()`
  sends current-semester subjects → units → topics → approved lesson titles + 3 key points (through
  `academic_subject_content`, so the same approval gates apply; prompt capped at 16k chars). Prompt no longer says
  "authorized catalog"; empty module list reads "no assigned platform modules".
- **Speed**: `topics` / `admin_module_topics` SELECT policies now test `module_id = any(private.topic_module_ids(...))`
  (one init-plan) instead of `module_content_visible_to` per row; `private.learner_module_ids(uid)` is
  `user_can_access_module` written set-based. Parity test `supabase/tests/topic-rls-parity.sql` (every role + 40–60
  learners × every module, 0 diffs DEV/UAT/PROD). Reminders reads `curriculum_assignments` only for
  `my_assigned_curricula()`. UAT: Subscription 4.8 → 1.7 s, Assessments 5.3 → 1.5 s, Reminders 9.0 → 1.5 s.
- **Lessons for SRM Easwari / RGCMS / Thakur (PROD)**: nothing pending approval — current-semester lessons were never
  generated (SRM 11,850 syllabus topics / 436 courses, RGCMS 408 / 18 + 75 offerings without a build course, Thakur 146,
  no textbook). Generating them is a paid AI run, awaiting a decision.
- Tests: `supabase/tests/college-student-journey.sql`, `topic-rls-parity.sql`; perf kit `~/banking-checks/student-journey/perf.cjs`.

## College faculty journey — UAT `710237735`…`b8916d6e9`, PROD `v1.1.110` `353e7bce5` (9 December 2026)

From the faculty journey audit (Reema, RGCMS). Applies to **college-only staff** (`isCollegeOnlyStaff`: account role
`teacher` at a college org, not admin — college faculty accounts also carry `trainer`). Corporate trainers are unchanged.
Migrations `20261209150000_college_faculty_journey.sql` + `20261209160000_college_faculty_student_guard_fix.sql`
(DB-Scripts `ce3bac3` + `94a518b`, applied DEV/UAT/PROD). PROD backup `/data/backups/prod-college-faculty-20261209T094617Z`.
PROD notes: PROD has no quick-syllabus columns, so `course_file`/`faculty_course_readiness` read `syllabus_url` via `to_jsonb(o)`;
Until v1.1.116 PROD's course page kept its flat tab row (Overview & course file first, Tests (CIA) added) instead of UAT's grouped areas;
PROD's ProtectedRoute has no return path, so a signed-out student opening `/attend/<code>` lands on /login and must reopen the link. Tests: `supabase/tests/college-faculty-journey.sql`, `src/test/collegeFacultyJourney.test.tsx`;
live kit `~/banking-checks/faculty-journey/fj-e2e.cjs` (32 checks, cleanup `fj-cleanup.sql`).

- **Faculty Portal console:** header "Faculty Portal" with no plan/track badges or Domain/Tech banner; "Student" wording;
  new **Marking** menu. Hidden for college faculty: Completion Funnel, Curriculum Insights, Coding Insights, module Question
  Bank, Assessment Mapping (it rendered the same report as Assessment Reports). Foreign Language Practice only if they teach
  a language course. Since UAT V1.1.138, **Academic Curriculum** is a separate college-only sidebar section (Programme
  Curriculum). College leaders (HOD, principal, academic admin and platform admin) can open it across their permitted scope;
  a faculty member with at least one `course_faculty` assignment also sees it for their programme. Trainer access alone is
  not enough. The server repeats the programme-level `private.can_contribute_curriculum(program)` check for every operation.
  **Trainer Curriculum** remains a separate job-readiness workspace and excludes college-academic curriculum rows.
- **Own students only:** `my_college_student_ids()` = sections they teach + departments they head + mentees (leaders: whole
  college). Scopes Candidate Progress/Engagement, Practice Analytics, usage report and Manage Students (Reema: 25, was 251;
  usage report ~1 s, was 12–23 s). Trigger `students_college_faculty_guard` refuses direct client edits of other students (403).
- **Course page:** opens on **Overview** (students, classes held, average attendance, waiting to mark, results status;
  semester readiness: syllabus, timetable, COs, lesson plan; **Download course file** = printable HTML for NAAC/NBA from
  `course_file()`). **Marks → Tests (CIA):** test from the past-paper bank, optionally one CO and/or Bloom's level (bank CSV
  gained optional `co` and `bloom` columns); "Count in gradebook" adds a `test` grade component (graded attempt %).
  Students sit tests under Exam prep.
- **Marking:** `faculty_marking_queue()` — assignment submissions and test/mock papers waiting, oldest first; Mark opens the
  course on that item and saving moves to the next paper. Today's "Waiting for you" links there.
- **Today:** Semester readiness list (`faculty_course_readiness()`); "Take attendance" opens that course's attendance (today's
  class opens itself).

## Faculty dashboard and Programme Curriculum routing — UAT `099d39786` (22 December 2026)

No migration or data change. UAT deploy snapshot `~/banking-sb/snapshots/20261222T142645Z`; bundle
`index-Cn_KTaDf.js`. Unit checks: `src/test/collegeMode.test.tsx` and `src/test/collegeGaps.test.tsx` (33/33 passed).

- A College Faculty account can also carry the legacy `trainer` role. The generic trainer Dashboard therefore must never
  be used as its home: it reads trainer module assignments and could show corporate modules. `TrainerJourney` normalises a
  College Faculty `?tab=dashboard` URL to **Today**, removes Dashboard from the college-faculty teaching menu, and waits for
  the organisation lookup before it can render trainer dashboard data.
- The **Programme Curriculum** link now follows the same eligibility model as the server. It remains available while the
  faculty assignment lookup is loading, then stays visible only when the faculty is assigned to at least one course (or is
  a college leader/admin). The curriculum API/RLS remains authoritative and restricts a course faculty member to the
  programme they teach.
- **Class check-in:** in an attendance sheet, "Student check-in code" (6 chars, 10 min, `open_class_checkin`); students open
  `/attend` (or `/attend/<code>`) and are marked present (`class_check_in`, own section only, never overwrites the teacher's
  mark; unmarked default to absent while a check-in is open). Code + link only — no QR image (no QR library installed).
- **Phone:** trainer console content column has `min-w-0`; Today, My Courses and course attendance fit 390 px.
- Gaps left: no "nudge HOD" button for readiness gaps; platform-assessment manual grading stays in the Grading menu (not in
  the Marking list).

## College Faculty report terminology — UAT `008d39592` (22 December 2026)

No migration or data change. UAT deploy snapshot `~/banking-sb/snapshots/20261222T153648Z`; bundle
`index-B8LTh0Z9.js`.

- College-only Faculty reports now use academic language consistently: **My Assigned Students**, **Student Progress**,
  **Student Platform Usage**, Student table headings and Faculty roster wording. Corporate Trainer reports keep the
  existing **Candidate** / **Trainer** terms and the same report RPC/data contract.
- Verified live with the RGCMS Faculty account: a `?tab=dashboard` link redirects to Today; Student Progress and
  Student Engagement show the academic terms; Programme Curriculum opens; no page or `/sb/` API error occurred.
- UAT deployment safeguard: `~/banking-sb/deploy.sh` fast-forwards its locally cached `origin/UAT`. Run
  `cd ~/bankingjobreadiness && git fetch origin` before it whenever GitHub's UAT branch has just changed, otherwise it
  can rebuild the previously fetched commit.

## College Faculty corporate workspace isolation — UAT `6eba958bc` (22 December 2026)

College faculty can retain the legacy `trainer` role for sign-in compatibility, but that role must not expose the
separate corporate module and assessment workspace.

- The Faculty Portal hides the generic Trainer workspace. Bookmarked corporate workspace routes (including Modules,
  Assessments and Create Assessment) return the faculty member to **My Courses**. Faculty create and mark academic
  work through **My Courses → course → Marks → Tests (CIA)** instead.
- The corporate catalogue hooks are disabled while a College Faculty identity is resolved, so the browser does not
  request generic modules, admin modules or published corporate assessments.
- Migration `20261222154500_college_faculty_corporate_workspace_guard.sql` adds
  `private.is_college_faculty()` and a restrictive RLS guard to 13 corporate workspace tables. It applies only to a
  `teacher` attached to an `institutes.organization_type = 'institute'` organisation; platform admins and corporate
  trainers retain their existing access. A direct REST call or bookmarked URL therefore cannot recover the generic
  catalogue.
- UAT verification after deploy: the guard was active for a real college-faculty identity and returned zero rows from
  `modules`, `admin_modules` and `assessments`; all 13 restrictive policies were present. Snapshot:
  `~/banking-sb/snapshots/20261222T155448Z`; bundle `index-CABtFrE-.js`.

## PROD v1.1.128 (`38777f353`, 11 December 2026) — items that were only on UAT

- **Usage report Excel:** Candidate UID and Batch ID on every sheet.
- **College lesson generator rules:** see `banking-college-curriculum-agent.md`.
- **Module group assignment reads** (`20261113090000_module_group_assignments_read_speed.sql`): the read rules work out the caller's
  own student IDs and staff status once per query. A learner's full read on PROD went from 16.2 s to 0.04 s with the same 18 rows.
  Old and new rules returned the same rows for all 28 PROD users compared (all roles). Trainers and college staff followed in v1.1.129 (below).
- **Topic attachments:** a file whose database save fails shows an error and is removed from storage.
- **Individually assigned language practice:** offerings coded `PL-PRACTICE-*` (0 credits) open only for the learner named in
  `trainer_curricula.metadata.private_language_practice` who also has a `curriculum_assignments` row. The PROD German demo was
  switched to this; undo SQL is in the snapshot as `undo-german-practice.sql`.
- Snapshot `/data/backups/prod-v1128-20261211T175351Z` (`undo-policies.sql` restores the old read rules). `ALTER POLICY` needs a short
  exclusive lock: the publish script retries with a 3 s lock wait. A `docker exec … psql` that times out on the client keeps running in
  the database; check `pg_stat_activity` before a migration.
- Still only on UAT: online payments, the full-video checker, the new student LMS design, simulation chat copy-paste per account.

## Trainer and college staff reads of module group assignments — UAT `93128e015`, PROD `v1.1.129` `6852e2737` (11 December 2026)

`20261211180000_module_group_assignments_staff_read_speed.sql` (database only). The read policies now check membership in
`private.staff_visible_student_refs()` and `private.staff_managed_student_refs()`, which list the caller's students once per query.
They mirror `private.trainer_can_view_student_data` and `private.trainer_manages_student`: **change the conditions in both places.**
Writes (`WITH CHECK`) are unchanged.

- PROD reads for five users: trainers 16.3 s and 31.4 s, institute and college staff about 31 s → about 0.1 s, same row sets.
- Old and new rules compared for 127 users (every staff member plus 15 learners on UAT and on PROD): no differences.
- Test: `src/test/moduleGroupAssignmentStaffReads.test.ts`. Undo: `undo-policies.sql` in `/data/backups/prod-v1129-20261211T184207Z`
  (UAT: `~/banking-sb/snapshots/20261211T183615Z-trainer-reads`).
- Run publish scripts from a file. With `ssh … 'bash -s' < script`, the first `docker exec -i` swallows the rest of the script.
