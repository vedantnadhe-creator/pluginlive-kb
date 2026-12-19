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
