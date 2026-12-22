# Institute Portal

This folder contains module-wise documentation for the PluginLive Institute (TPO) Portal — the primary interface used by Training & Placement Officers to manage students, corporates, events, job roles, placements, and assessments.

**Frontend:** `institute-react` (v1) · `institute-react-v2` at `/v2` (see [v2-strangler-fig.md](v2-strangler-fig.md))
**Route prefix:** `/` (authenticated institute user)

## Modules

### Core Modules (Nav Menu)

| Module | Folder | Route(s) | Description |
|--------|--------|----------|-------------|
| TPO Dashboard | `TPODashboard/` | `/tpoDashboard` | Placement analytics — job profile status, CTC analysis, student placement with PDF export. Still v1: the sidebar Dashboard entry points here |
| Dashboard | `Dashboard/` | `/dashboard`, `/dashboard/roles/:corpID`, `/dashboard/drives/:roleID/:corpID`, `/dashboard/roles/drive/:driveID/:roleID` | Drive and role metrics overview with drill-down |
| Students | `Students/` | `/students` | Student CRUD, bulk upload, blacklist, opt-out, notifications |
| Corporate | `Corporate/` | `/corporate`, `/corporate/newCorporate`, `/corporate/editCorporate/:corporateId` | Institute-level corporate/company management |
| Roles | `Roles/` | `/roles`, `/roles/details` | Job roles listing, details, accept/reject, save |
| Placement | `Placement/` | `/placement` | Batch folders — course-wise student placement data |
| Job Roles | `JobRoles/` | `/jobRoles`, `/jobRoles/newRole`, `/jobRoles/editRole/:roleId`, `/jobRoles/newRole/companyDetails` | Job role management with filters, export, duplicate |
| Job Preview | `JobPreview/` | `/jobRoles/jobPreview/:roleId` | Detailed job role view with candidates, placement history, resume viewer |
| ATS | `ATS/` | `/jobRoles/ats/:roleId` | Applicant tracking — interview rounds, candidate evaluation, status updates, bulk upload |
| Events | `Events/` | `/events`, `/events/newevent`, `/events/editevent/:eventID`, `/events/drafts`, `/events/:eventId` | Event creation, listing, calendar, drafts, bulk upload |
| Users | `Users/` | `/users` | TPO user management (create, edit, activate, delete) |
| Rule Engine | `RuleEngine/` | `/ruleEngine`, `/ruleEngine/draft-page`, `/ruleEngine/yet-to-set-rule`, `/ruleEngine/setting-new-rule`, `/ruleEngine/setting-new-rule/:ruleId`, `/ruleEngine/rule-creation/:ruleId` | Placement eligibility rules per degree/department |
| Approvals | `Approvals/` | `/approvals` | Hub for profile, opt-out, job-specific & restriction approvals |
| TPO Approval | `TPOApproval/` | `/tpoApproval`, `/tpoApproval/approval-listing`, `/tpoApproval/student-resume/:studentId` | Field-level profile approval config, approval listing, student resume review |
| TPO Requests | `TPORequests/` | `/tpoRequests` | Job-specific student requests — approve/reject with priority & filters |
| Reports | `Reports/` | `/reports`, `/reports/studentreports` | Management & student reports with export (CSV/Google Sheets) |
| Settings | `Settings/` | `/setting` | Institute info, tax info, partners, additional settings |
| Courses | `Courses/` | `/courses` | Course (degree-stream) management with ElasticSearch sync |
| Assessment | `Assessment/` | `/assessment` | Legacy assessment dashboard. **The sidebar entry no longer opens this** — since 2026-08-06 it routes to the v2 cockpit at `/v2/dashboard` (see [v2-strangler-fig.md](v2-strangler-fig.md)); the v1 route is kept only for in-flight links |
| Drive Info | `DriveInfo/` | `/drives/driveInfo` | Drive detail view with candidate list |

### Supporting Modules

| Module | Folder | Route(s) | Description |
|--------|--------|----------|-------------|
| Auth | `Auth/` | `/signin` | User authentication (sign-in, token management) |
| OnBoarding | `OnBoarding/` | `/onboarding` | Institute registration and initial setup wizard |
| Manage Profile | `ManageProfile/` | `/manageprofile` | User profile management, password change, OTP phone verification |

---

## Architecture

- **State Management:** Redux (actions → reducers → selectors pattern)
- **API Layers:** Multiple Axios instances — `instRequest`, `studentRequest`, `corporateRequest`, `adminRequest`, `elasticSearchRequest`
- **UI Framework:** Ant Design (antd) + styled-components
- **Routing:** React Router v6

## Student table search (name or email)

Every student table in the institute portal searches by **name or email** (case-insensitive, partial match), and the search box says "Search by name or email". Placement's folder view is the exception: it still searches folder names.
Live on DEV and UAT since 2026-12-22 (student-node `46822376`, institute-react `6e784e9e`). PROD is pending.

| Table | API | Where email is matched |
|---|---|---|
| Students (roster, every card incl. Incomplete Profile) | `GET /students/:campusId/lists?searchBy=` | student-node `Student.list` → `studentPersonalProfile.primaryEmail` |
| Approvals › Profile Approval Listing | `POST /institutes/:campusId/profile-approval-listing` (student-node) | `StudentProfileApprovalRequest.getStudentWiseListing` (in-memory filter on name or email) |
| Placement (student view) | `POST /students/institutes/:campusId/batch/list` | `Student.getBatchStudentsList` → `sp.primary_email ILIKE` |
| Events › event students | `GET /students/events/:eventId/instituteCampusId/:campusId/studentlist?searchBy=` | `Student.listforevent` |
| Job role › candidates (JobPreview) | `GET /students/role/:roleId/instituteCampus/:campusId/candidate/list?search=` | `Student.ClosedRoleCandidateList` |
| Dashboard › drive candidates | `GET /students/drive/:driveId/candidate/list?searchBy=` | `DriveRoleCandidateMap.list` (single-word searches) |
| ATS › role evaluation | `POST …/jobs/:jobId/evaluation/candidate/list` | `common.jobRoleTPOCandidateList` (already matched email; also phone, degree, department) |
| Assessment › all students, TPO list, CandidateList, Diagnosis | student-node `getStudentListofInstitute`, `TpoDashBoard.*`; admin-node `getAssessmentDetails` | already matched email |

Gotcha: search text in a GET query string must go through `encodeURIComponent`, otherwise the `+` in an address like `name+tag@gmail.com` reaches the API as a space and matches nothing. The frontend actions for these tables encode it. Also never parse a query with `URLSearchParams` and rebuild it as raw `${key}=${value}` — the values come back decoded and the `+` is lost again (this broke the Students cards until 2026-12-22, fixed in `Students/index.js` by encoding each value).

## Documentation Structure

Each module folder contains a `README.md` covering:
- Overview & purpose
- Key UI components (Container, Partials)
- Redux actions & API endpoints
- Filters, sorting, pagination
- Related backend services
