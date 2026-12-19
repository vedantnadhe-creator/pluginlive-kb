# Aividya portal pagination

Aividya UAT build `7182fbd4` went live on 19 December 2026. The student, teacher and admin lists below fetch 25 records by default. Search, filtering and total counts use the full selection the signed-in user may see.

| Portal | Screens | Behaviour |
|---|---|---|
| Student | Subjects & Topics and the Robo Teacher topic picker | The catalogue returns subject and topic summaries for the student's curriculum. Opening a lesson fetches its content. A deep link or the next lesson can open a topic on a later page. |
| Student | My Assessments, Written Papers and Live Classes | Lists request assignment metadata, question counts or class details by page. Written-paper scores appear after release. |
| Teacher | Analytics, Leaderboard, My Students, progress, assessments and results | The server calculates class and school summaries. Opening a student or an assessment fetches that record's detail and history. |
| Teacher | Robo Classes, Portion Tracker and Lesson Content | Each tab fetches its own list. Portion Tracker reads topics for the selected class and subject. School coverage loads when the teacher opens that tab. |
| Admin | Overview, student and teacher registries, Parent Experience, School Learning Oversight and Admin 360 | Summary cards use aggregate counts. Search and page controls request matching records. Admin 360 writes a snapshot only when an administrator chooses Refresh. |
| Admin | Audit logs, Student Leave, Condonation and Shortage Alerts, Fee Reconciliation and Concessions/Refunds | Histories support server-side paging. Audit entries use the timestamp, source and record ID to keep entries with identical timestamps distinct. Large before/after values open on demand. |

Registry and audit CSV exports fetch successive batches of up to 100 matching records. Registry bulk actions retain selections across page changes.

## Deployment

Eight migrations were applied together to `eduspeak_uat`. They install 34 database routines, eight indexes and four attendance administration tables. The attendance tables use platform-admin row policies and explicit grants for reading, inserting and updating. PostgREST's schema cache was reloaded after commit. Production deployment is pending. [DB-Scripts release record](https://github.com/PluginLive-Technologies/DB-Scripts/commit/847cd39e99fdea2ac21a9a1c33e0c9698b8246e4)

The UAT release uses the same revision on `feat/indian-language-programmes` and `feat/paginate-learning-portals`. The frontend was built on the UAT host, and the five changed Edge handlers matched their Git revisions.

## UAT verification on 19 December

- The signed-in admin opened two distinct 25-student pages. Each reported 712 students. Searching for a term with zero matches left the Overview total at 712. The audit log returned 25 of 188 events. Parent Experience and Admin 360 both reported 712 students. School Learning Oversight counted 706 approved students and returned 25. Fee Reconciliation opened successfully.
- A teacher opened Analytics, My Students, a 16-topic class and subject in Portion Tracker, and the school coverage tab. The Robo assignments list returned 19 assignments.
- A student on a phone-sized screen saw 12 subjects, opened a 14-topic subject, and switched from Pending to All assessments to reach an older assignment. A read-only database check covered 13 written assignments across six learners. All nine unreleased results withheld marks.

## Homework pagination and four-role UAT regression

UAT served build `441f4e5d` on 19 December 2026. GitHub branches `feat/homework-history-pages` and `feat/indian-language-programmes` both point to that release. The public chunk manifest and the running frontend image matched. [Application release](https://github.com/PluginLive-Technologies/eduspeak-india/commit/441f4e5d2680fe45d87a9b3052eaa44f4cba31f5)

The student and teacher homework histories and the teacher marking roster request 25 rows at a time. Their counts cover the whole filtered result. The family view reports the linked child's current assignment status on Today and This Week. Its two previews each contain at most five rows. UAT applied four read functions in total. Production is pending. [History and roster database record](https://github.com/PluginLive-Technologies/DB-Scripts/commit/cd0dd54) [Family homework database record](https://github.com/PluginLive-Technologies/DB-Scripts/commit/2554a94)

| Role | Routes and tabs opened | Transactions verified on the final build |
|---|---:|---|
| Student | 20 | Submitted homework, read the teacher's request for revision, resubmitted and saw 8/10 with the final feedback. Saved one answer in a two-question assessment, reopened it at the unanswered question and scored 1/2. |
| Teacher | 19 | Created homework, searched the roster, returned work and marked the revision. Created two questions from a CSV, assigned them to the selected student and saw the 50% average in Results. |
| Parent | 19 | Saw the linked child's homework move through assigned, submitted, returned and marked. The score was 8/10. Switching to a sibling removed that assignment. An in-app notification setting and an alert-channel preference each persisted and were restored. |
| Admin | 68 | Created an inactive, admin-only dashboard. It remained in the default list after reload, disappeared when Active only was selected and returned when the filter was cleared. |

All four roles signed in and signed out. Opening a protected page again led to the corresponding sign-in screen. The 126 route and tab checks recorded no browser exceptions or failed application API responses. The separate live data checks covered student catalogues and assessments, teacher rosters and portion tracking, admin directories, audit log, parent totals and school oversight. The admin directory returned 25 rows per page with a total of 712 students.

Both database regression scripts passed on UAT with rolled-back fixtures. Thirteen focused frontend test files passed all 46 cases. The API documentation endpoint returned HTTP 200 with its OpenAPI 3.0.0 document. The repository-wide syntax scan still flagged 42 functions on the existing UAT exclusion list. Every function included in the release passed that syntax scan. The temporary homework, assessment, question-bank items, score history, new progress row, dashboard draft and newly created preference rows were removed after verification.
