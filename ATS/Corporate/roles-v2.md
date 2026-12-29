# Corporate Roles v2 (ATS) on corporate-node

Live on DEV since 2026-10-29 and on **UAT since 2026-11-04**. PROD pending.

The Roles screens in `corporate-react-v2` (`/v2/roles`, `/v2/roles/new`, `/v2/apply/<id>`, short links `/v2/a/<code>`) are served by **corporate-node**. `corporate-node-v2` is no longer used for Roles; on UAT its service still runs but nothing routes Roles traffic or the score webhook to it.

## Flow

1. Recruiter creates a role (paste or attach a JD), picks the application form, and floats it. Each invited campus gets one invite mail (POCs + wizard contacts + campus email, with the recruiter's CC).
2. Candidate applies on the PluginLive form. An uploaded CV goes to the private bucket under `role-applications/`; the answers go to `job_role_response` and the role's Google Sheet in the FormData folder. A contact-only form can be submitted without a CV, address or education.
3. form-data-normalization picks the sheet up, normalizes it and calls student-node `create-full`, which creates the applicant (`job_role_student_map`) and, when provided, copies the CV to the public docs bucket as `cv_url`.
4. The evaluation engine (BullMQ, 5-minute scan plus events) starts applicants in the live workflow. With an enabled Screening stage, corporate-node AI match scores the applicant and a candidate with no CV is held for the recruiter. Without Screening, applicants go straight to the first enabled stage; an assessment stage sends its invite.
5. student-node posts each score to `/v2/hooks/assessment-scored`, which queues the advance pass. The response carries `submissionId: null` for platform applicants — only application-form candidates have a submission (on PROD 7,547 of 7,549 dispatches have none); before corporate-node-v2 `056f952` (LIVE DEV + UAT 2026-12-03, PROD pending) that null failed response validation and every matched callback returned 500 *after* its jobs were queued, so nothing was lost but the error rate was noise. student-node's call is fire-and-forget with a 3 s timeout and no retry; the 5-minute scans reconcile anything missed. A recruiter fit override holds a candidate only in the round it was made in.

## Evaluation setup gate

A process can't be saved until every **enabled** stage is configured. The green tick on a stage row and the save button read the same check (`isStageConfigured` in `roles/[id]/_constants.ts`): the stage has a type, and an assessment type passes `configIssues`. This covers **Setup Now / Save changes** in the Setup evaluation dialog and **Continue** on Quick Evaluation's "Set up evaluation" step. While a Role Based or AI Interview stage is still being prepared, or its prefill failed, the button stays off and a note names the stages ("Still to set up: ..."). Disabled stages don't count: they are never prefilled, and corporate-node's `unconfiguredStages` skips them too. A live process with an unfinished enabled stage can't save edits until that stage is fixed. Quick Evaluation's Start evaluation retry only runs on a live process with no unsaved edits.

When corporate-node still refuses the save (PUT `/workflow` → 4xx), the screen shows **its reason**, not a generic "Try again" (since 2026-12-04, DEV + UAT; corporate-react-v2 `workflowSaveError.ts`). Applies to Start evaluation on Quick Evaluation and Setup Now / Save changes in the Setup evaluation dialog. `stages[N]: …` reads as `Stage N+1: …`; a 5xx or network failure keeps "Couldn't save the evaluation process. Try again." Typical 422 reasons: "Every stage must be configured before the evaluation goes live" (server `stageConfigIssues`, read through the sanitiser, e.g. a Role Based stage with >20 skills or a skill >80 chars counts as no skills), "These stages can't go live yet. <stage>: <cause> …" (subscription expired / no credits / contract ended / not subscribed, since 2026-12-09), and the application-deadline checks. The role's Evaluation tab toast is still generic. corporate-node does not log the 422 message, so the screen (or DevTools → Response) is the only place to read it.

AI interview stages use the assessment module's own forms: stage type `ai_interview` opens the single scrolling form and floats `AI_Interview`; `complete_ai_interview` opens the five-step form and floats `AI_Interview_v2` (package `assessment-creation` 0.1.2-bugfix.28, adapter `src/lib/stageConfig/interviewPanels.ts`). Both store instructions and the second language. Communication & Language's 20% comes out of the other parameters, so the total stays 100. Dispatch keeps the ids the form sent, because the scorer finds the locked parameter by id `communication`; only a parameter with no id gets a name slug. Setup Now also refuses a Complete AI Interview flow admin-node would reject at float time: a reading, listening or custom row with no instructions, more than 50 questions on a row, more than 50 voice questions, or a parameter weight of 0. Hand-written choice questions are still only checked by admin-node at float time. Only companies subscribed to `AI_Interview_v2` see the stage type. Each flow row's instructions (the pasted question bank) and the stage's interview instructions keep up to **20,000 characters**, the same cap as admin-node and the AI engine planner (`MAX_FLOW_INSTRUCTIONS` in `services/evaluation/workflowSettings.js`; corporate-node DEV 97f40bc8, UAT cb878029, 2026-12-09; PROD pending). Before that corporate-node cut rows to 8,000 characters without an error: a long bank lost a listening scenario's recall questions, the planner rejected the paper ("scenario has no recall questions"), the build job failed and candidates sat on "Invite not delivered yet" with Remind finding nobody (PROD, 03 + 08 Dec). Text over 20,000 is still cut silently, and a role saved before the fix keeps its cut bank until it is pasted again.

## Degree & department master

The picker's list comes from the platform search service (since 2026-11-26, corporate-react-v2 DEV `68c97d6` / UAT `1994437`): the BFF `GET /api/roles/degrees` (`src/lib/api/searchService.ts`, server-only env `SEARCH_API_URL` + `SEARCH_API_KEY`, the same values corporate-node uses; missing = "Couldn't load degrees") calls `POST /search/degrees/streams/specialisations` with `q: ""`, `size: 3000` and the filters `status=1` (the degree↔department link, `degree_stream_map.status`), `degreeStatus=1`, `streamStatus=1`. The filters apply per row before the service groups by degree, so switched-off links drop out (without them DEV returned 424 deactivated departments that the save refuses). `src/lib/degreeCatalogue.ts` (`degreeGroupsOf`, tested in `tests/degree-catalogue-search.test.ts`) builds `{ degree, level, departments, shortForm, specializations }`: names whitespace-collapsed, degrees with the same name merged, duplicate departments/specialisations listed once, degrees without an active department left out. PHD counts as PG, PG diplomas as Diploma, and ITI as ITI. The result matches the active master exactly (DEV 1,011 / UAT 1,135 degree-department pairs). Corporate-node `GET degrees/v2` still exists and is still used by the save's Select-all collapse (`compactEligibility`); it reads institute-node `institutes/search/degreeStreams` with `pageLimit=5000` (was 700 until corporate-node DEV `fb6618e4` / UAT `bdce7f29`: institute-node ignores `status=1` and pages over all 1,018 UAT master rows, so 700 dropped B.Tech › AI and Robotics, M.Sc › Global Finance and Analytics, PGDM and Medical Lab Technician on UAT).

Names are UPPER CASE (the search view applies `upper()`), as in v1. Roles saved before 2026-11-26 carry the master's mixed case; the picker maps saved picks to the tree's spelling ignoring case and spacing (`canonicalPicks` in `degreeChips.ts`), and corporate-node's save matches names case-insensitively, so old picks still tick and still save. The typed search runs in the browser (`matchesName`), not in the search service: no fuzzy matching or autocorrect.

Specialisation scope: `institute.degree_stream_specialisation_master_view` used to join specialisation links by stream only, so a link scoped to one degree (`specialisation_master_stream_map."degreeStreamMapId"`) showed under every degree sharing that stream (635 of 3,381 options on DEV, refused on save). DB-Scripts `Search Service Postgres Migration/20261126T084236Z__degree_spec_view_scope_specialisations_to_degree.sql` adds `AND (smsm."degreeStreamMapId" IS NULL OR smsm."degreeStreamMapId" = ds.id)` and refreshes `search_engine.mv_degree_stream_specialisation_master` (DEV + UAT applied 2026-11-26, PROD pending). v1 role creation reads the same view, so it stopped offering those options too.

Specialisations (since 2026-11-12): `degrees/v2` also returns, per degree, `specializations` ({ department: names }) and the master's `shortForm` ("B.COM", matched by the picker's search only when typed in full since 2026-11-23). Since 2026-11-26 the picker takes them from the same search-service response as the degrees (above). corporate-node's `services/evaluation/degreeSpecialisations.js` (search index + master lookup, cached 1 h per pod) is now used only by the save, to resolve a specialisation pick's id; it drops links scoped to another degree, the same rule the view now applies. The picker's search matches from the start of a word only. The picker (since 2026-11-17, corporate-react-v2 `d2fe441`) shows each degree as an accordion with "Select all" and one option per department plus one per specialisation, labelled "Department with Specialisation"; every option is its own pick and a tick applies at once (no Clear / Apply). Chips read "Degree · Department with Specialisation". A department pick saves as `Degree · Department` and still means the whole department, any specialisation; a specialisation pick saves as `Degree · Department · Specialisation`, which `resolveEligibility` writes exactly as v1 does: the item's `specialisationId: [id]` plus `job_roles.specialisations` / `specialisations_ids`. A specialisation not offered under that department is refused (422), never widened. Up to 500 eligibility labels after compaction (since 2026-11-24, below). Picker layout (since 2026-11-17, corporate-react-v2 DEV 53f2bed / UAT 20e9400, frontend only): the menu is placed only between the wizard's top bar (`.wz-topbar`) and its Back/Continue bar (`.wz-actions`), flipping up only when there's more room above; long chips truncate with "…" (full text on hover) and keep their ×. The four-row cap on the active chip field (eca4f1d) was ROLLED BACK on 2026-11-18 (DEV 72f92e0, UAT 0e4ad88): `.rd-degree` is shared by Office location, Skills and Qualifications, whose menus render inside the box, so `overflow-y: auto` + `max-height` clipped them and their dropdowns stopped opening. Never put overflow on `.wz-root .rd-degree.is-active`; scope any cap to the Degree picker's own class. Master data quirk: specialisations hang off the stream, so some odd ones appear (e.g. under B.Com · Accountancy).

**Office location dropdown (`LocationSelect.tsx`, create + edit role).** Its states come from the state master (`GET /api/cities/states`, since 2026-12-11; see "States come from the state master" below), its cities from the cities endpoint. Placement (since 2026-11-26, corporate-react-v2 DEV `870bae0` / UAT `c8ad173`): it opens below the field when there's room down to the wizard's Back/Continue bar (`.wz-actions`). It opens above (`.loc-menu--up`) when the space below is under 240 px and the space above (up to `.wz-topbar`) is larger. Height is capped to that space, 160–320 px. It re-measures on open, resize, scroll and when chips are added; with no wizard chrome it falls back to the viewport. Search: with no text, the list shows Pan India, then States, then Cities, with picked cities that aren't listed pinned at the top. While searching it shows **matches only**: no pinned picks, Pan India only if it matches, empty groups hidden, and "No state or city matches “<text>”." when nothing matches. Opening (since 2026-11-26, DEV `db19326` / UAT `6b6fd6e`): a click anywhere on the field (a chip, "+N more" or the gap between chips) focuses it and opens the list. "+N more" is a real button ("Show all N selected"). A chip's × only removes that pick. Nothing opens when Remote only is on. A prebuild guard, `tests/location-select-journey.test.cjs` (DEV `41ba249` / UAT `77b8c91`), fails the build if a role screen's Office location or city typeahead isn't `<LocationSelect>`, if Create/Edit role stop rendering it through `RoleDetailsFields`, or if it loses any of these actions. **Candidate application form (`/apply/:id`) dropdowns** (Permanent / Current Address - State, UG/PG/Diploma/ITI - State, every DROPDOWN question; shared `components/ui/CreatableSelect.tsx`, so also the College field and the Users Add/Edit role picker), since 2026-11-27, DEV `b8df2e4` / UAT `2f81836`, frontend only: the list opens below or flips above when the room below (to the viewport bottom) is under min(list height, 180 px) and the room above is larger, height 120–280 px. It re-measures on open, resize, scroll and when the option count changes. A click on the text, the chevron or the padding opens the list (a second click outside the text closes it). Search matches any part of an option, case-insensitive (unchanged). City questions on the form stay free text: `/api/cities` needs the corporate login.

Degree-picker interaction follow-up (2026-11-19, DEV `6a4a14b`, UAT `27f002c`): clicking anywhere in the field, including chips and the "+N more" area, opens the menu. The chevron toggles it and each chip's × removes only that pick. The four-row scrolling cap is scoped to the degree picker's own field; other wizard dropdowns retain their existing overflow behavior.

Candidates tab Degree & Department filter (client-side, since 2026-11-17): grouped per degree; a "Department" option matches candidates in that department **without** a specialisation, "Department with Specialisation" matches that specialisation. Applicants: `profile.specialization` comes from `current_course.specialisation` (rarely filled; may hold several, comma-separated). The applicants Export Sheet adds "Avg. Performance Score" (the table's rule: status until scored, then the finished scores summed over ALL the role's assessments — an unfinished one counts as 0 — with "X/N assessments"; `helpers/rolePerformance.js`; since 2026-11-17). The match column is headed "Match Score" (was "Resume Match Score" until 2026-12-16) and one column per assessment when there are several, once the process is live.

Saving: `resolveEligibility` maps a master label ("Bachelor Of Technology · Civil Engineering", or the bare degree for every stream) to its `degree_stream_map` rows. Curated labels on older drafts and JD-inferred picks ("B.Tech / B.E. · Civil") still resolve through `DEGREE_CATALOGUE`, show as chips, and aren't ticked in the tree. Unknown labels get a 422.

A whole-degree pick is stored as a degree-only item with no map id, so every save rebuilds `degree_stream_map_ids` and `domainIds` for kept items from the master. Without that, the next autosave left the ids empty and AI Suggested showed 0 colleges.

AI Suggested lists every match, not a page: the wizard calls `matched-institutes` with `limit=100000` (the route's ceiling, above the whole campus table) in one response, about 0.9 KB a college. So the tab count, search, tiers and Select all cover all matches on the client. Cards and the Selected column mount 100 at a time as they scroll (`useRevealOnScroll`). Measured on DEV: 13,497 colleges for an 809-map draft took 7.8 s and 12 MB. Other colleges (since 2026-11-25) loads the first 40 enriched rows from `institutes/v2`, then every other match with `lite=1`, so its list and Select all cover the count on the tab (see the 2026-11-25 section below). Publish bulk-inserts invites; past 200 campuses the links and mails finish after the response (see "Any number of invited institutes" below).

A draft stores invited campuses as ids (`invite_email_template.campusIds`); the role response adds `inviteCampusNames` (`findCampusNames`), which the wizard seeds its name map from so Resume draft lists them by name.

Degree chips and preview (since 2026-11-26, DEV + UAT; PROD pending): the picker field groups picks
per degree (`roles/new/_components/degreeChips.ts`). A degree with every department and specialisation ticked is
kept in the form as its bare name (`compactWholeDegrees`, the same compaction corporate-node does on save) and shows
as ONE chip in its full name, whose × removes it; untick any option and it expands back to the remaining picks,
each a chip in the master's short form ("BBA · Artificial Intelligence", full text on hover; no short form → full
name). The role page preview's "Degree & department" (`eligibilitySummary`, also the apply page card) reads per
degree: the full name for a whole degree, else "Degree: Dept, Dept with Spec, …" listing every pick (was "first +N
more"). corporate-react-v2 DEV `27d3281` + `0149a00`, UAT `97488a7` (live with `bdb1189`, 2026-11-26).

Known gap: `12th` and `Certifications` are offered by the picker but exist in neither the master nor `DEGREE_CATALOGUE`, so picking one fails on save with "Some degrees are not known". Test rows in the master ("BACHELOR OF TEST DEGREE") show up on DEV and UAT.

## Applicant export

**Export Sheet** on the candidate list's selection bar downloads the server workbook for the ticked rows: `POST /corporates/:corporateId/roles/v2/:roleId/applicants/export.xlsx` with `{ applicantIds }` (BFF `POST /api/roles/:id/applicants/export`, `exportApplicants` permission, up to 50,000 ids — was 5,000 until 2026-12-07; body limit 4 MB — 422 otherwise). `GET` on the same path exports by list filter. Both add one column per application form question from `job_role_response`. A FILE_UPLOAD question (Upload CV) is a "<Name> - CV" hyperlink (other files "<Name> - <question>") to its first file, signed for 7 days (`fileAnswerUrl`; the S3 v4 maximum, so re-export for fresh links); with no upload on the form the CV column falls back to the profile CV (since 2026-12-03, corporate-node DEV `b3770673`, UAT `3388842f`; before that FILE_UPLOAD questions were left out). Uploaded sheet columns that are no form question (`extra: true`, see `bulk-candidate-upload.md`) are left out of the export (since 2026-12-03, DEV `355ec783`, UAT `432ce5c6`). The stage and final-candidates drawers still export their own short CSV of the tier on screen.

Column order (since 2026-12-03, corporate-node DEV `4bcb9c84`, UAT `7fd2a31e`; PROD pending):
**Applied Date & Time** (IST wall clock, `dd-mmm-yyyy hh:mm`) → **Name** → **Email** → **Phone** → **Stage** → **Status** →
**Match Score** (header "Resume Match Score" before 2026-12-16) → every other form question (normalized values, form order) → the score columns below.
The **Match Score** column is only exported when the role's **live** evaluation has an enabled Resume Screening stage, or it is a legacy (v1) role with interview rounds — `showsResumeMatch` (since 2026-12-04; live-only since 2026-12-11, corporate-node DEV `30960f24`, UAT `9fb80f81`, PROD pending). A draft evaluation, or none at all with no v1 rounds, never shows it: its stages aren't running, so every row read "Not screened". It appears once Setup evaluation is finished with Resume Screening on. The applicants table follows the same rule (`viewContextOf` in `_applicantView.ts`, corporate-react-v2 DEV `7247ad17`, UAT `4c405a8f`; ship both repos together): without it there is no Resume Match column, no **Fitness** filter and no Resume Match Score range (the Score filter disappears if the role also has no assessments), and Applied rows read "Waiting for you to move them". See `cv-jd-match-scoring.md` → Skipped roles.
Name / Email / Phone are the form answers (`formContact`: First + Last Name, else Full Name / Name; Primary Email
Address / Email Address / Email; Mobile Number / Phone Number / Phone — keys from `rolesV2Intake.SLUG_TO_LABEL_KEYS`),
falling back to the profile when the form has none; those questions are not repeated among the form columns. The old
Institute, Pipeline, Fit, Fit override and profile Gender / Degree / Department / Specialization / Passing year / Skills
columns were dropped (the form's own Gender, college, degree etc. questions stay). Tests: `test/roleApplicantsV2.spec.js`
"name, email and phone as on the form".

Score columns (since 2026-11-26, DEV + UAT; PROD pending): "Avg. Performance Score", then one column per assessment
stage when there are 2 or more (a finished Behavior stage shows its level, e.g. "Practitioner"). Then
`breakdownColumns` (`corporateRoleApplicantsV2Handler.js`) adds, from the raw round results (`scores.loadRoundResults`):
for a **Mix & Match (Multiple Assessments) stage**, one column per assessment in it ("<Stage> · <Type>": score, status
or Behavior level); and for **every scored assessment**, standalone or a part, one column per section ("<Stage> ·
<Section>", or "<Stage> · <Type> · <Section>" for a part). Sections come from the same breakdown as the candidate
report (`CorporateAssessmentDetailV2.buildTypeReports`): Aptitude categories, Communication's four skills, Role Based
and Custom sections, and AI Interview parameters. Section cells are filled only once that attempt has a score;
columns appear only for what an exported candidate has. `combineParts` now keeps `typeName` on a single-assessment
result for this. corporate-node DEV `59a0e7b2` + `73939fd8`, UAT `1569f693` + `16c5570f`. Checked on UAT role
"QA-BRC-REPLICA Private Banker" (Mix & Match Communication + Aptitude, JD-Based, Psychometric) and DEV "Senior Full
Stack Developer" (Role Based sections).

## Empty lists

The Roles and Assessments lists tell "nothing exists" from "filters hid everything" with `isNarrowed` (a status tab, search or filter is on; `useRoleFilters`, `useAssessmentFilters`). Not narrowed: the first-run empty state, "No roles yet" / "No assessments yet" / "No candidates yet", with no button of its own because the top bar's Create action is already there and permission-aware. Narrowed: "No ... match these filters" with Clear filters, which also returns the list to the All tab.

## Resuming a draft and the JD parser

Autosave stores every wizard field, blanks included. On resume, only values the recruiter set (`recruiterSetFields` in `roles/new/_utils.ts`: filled in and different from the form default) are protected from a JD parse, so an upload fills a blank draft and never overwrites their edits. DEV + UAT, 2026-11-04.

The parser's text is not stable: the same PDF has returned about 1,400 to 3,100 characters across runs.

## Evaluation stages follow the subscription

Rule (product, Khushal 2026-12-09): an assessment type the company hasn't bought, whose subscription has expired or not started, that has no credits left, or whose PluginLive contract has ended is **not usable in Role evaluation until the contract is extended or credits are added** — and it is **shown disabled with its cause, never hidden**. DEV + UAT since 2026-12-09 (corporate-node DEV `03043380` / UAT `842cbd54`; corporate-react-v2 DEV `6749e027`→`c5aa7386` / UAT `a81d0461`→`a91a2053`; wizard package `assessment-creation` 0.1.2-bugfix.37, design-system branch `fix/type-unavailable-cause-0.1.2-bugfix.36`). PROD pending.

- **Where the rule lives:** corporate-node `services/evaluation/subscribedStages.js`. Checks, in order: Assessment access (Feature Access ASSMT. / `corporates."accessLevel"` 2 or 3) → contract window (`assessment.entity_contracts`, active corporate row) → per-type subscription row whose `[start_date, end_date]` covers today (`assessment.subscribed_corporates`) → credits (`is_unlimited`, or `token_limit − tokens_used > 0` summed over current rows). Each blocked type gets `{ reason, label, message }`: `no_assessment_access` "Not in your plan", `contract_ended` "Contract ended", `contract_not_started`, `not_subscribed` "Not subscribed", `subscription_expired` "Subscription expired" ("Your Communication subscription expired on 23 Jun 2026. Contact PluginLive to extend it."), `subscription_not_started` "Starts 5 Jan 2027", `no_credits` "No credits left", `too_few_types` (Multiple needs two usable types).
- **API:** `GET /corporates/:id/assessment-options/v2` returns `unsubscribedStageTypes` (unchanged) plus `stageAvailability` (stage type → cause). New `GET /corporates/:id/assessment-options/v2/type-availability` → `{ unavailable: { <admin-node type name>: cause } }`, read by the Assessments wizard so both screens say the same thing.
- **Setup evaluation UI:** the Stage type dropdown lists every sendable type; a blocked one is disabled with an amber chip and the full cause under it (`RowSelect` disabled options). A stage already of a blocked type keeps its place: amber warning mark in the stage list ("Role-based · No credits left"), a warning box on its card, and on a **draft** the footer reads "Can't set up yet: <stage> (<cause>). Turn that stage off or change the type." with Setup Now disabled. Multiple Assessments lists blocked parts disabled with their causes.
- **Setup Now (server):** 422 "These stages can't go live yet. <stage>: <cause> … Turn the stage off or remove it to continue." with `details.unavailableStages[]`. A **live** role keeps running a stage it already runs, even after its plan lapses (send-time quota/contract checks in admin-node still apply).
- **History is not filtered:** "From your other roles" and Duplicate role copy a blocked stage **switched off** instead of dropping it (before 2026-12-09 they were cut out). AI proposals and the default process still leave blocked types out (they are suggestions).
- **Assessments wizard (Assessments tab):** `/api/entities/assessment-types` folds in `type-availability`; step 1 disables the card with the cause chip instead of a blanket "Not Subscribed"; the line above the cards appears only for a company-wide contract cause (contract ended / not started), once (since 2026-12-15, package bugfix.38; per-type causes live on the chips only). The Mix & Match float refuses such a type with the same message (403). Before, admin-node's `getSubscribedAssessmentByCorporate` ignores `end_date`, so an expired type was still offered here. If corporate-node can't be reached the wizard falls back to the admin-node list.
- **Not covered:** admin-node's assign-time quota check and student-node's attempt-time check still ignore subscription expiry (only credits + contract window); the v1 corporate portal is unchanged.
- **Root case (UAT 2026-12-09):** demo replica meesho's Communication row ended 2026-06-23 (997 credits left). Role evaluation hid it while the Assessments tab still offered it. Fix for the customer is data: extend the subscription (it was renewed the same day, to 2027-01-21).

## Screening Auto-Pilot is opt-in (since 2026-11-17, DEV + UAT)

The Screening card has an Auto-Pilot switch (corporate-react-v2 `9fe6dd1`). corporate-node honours it only when `config.autoPilot === true` (`rounds.stageAutoPilot`); unset or false = screening scores everyone but moves and closes nobody (strong fits held as recommended, medium/weak held for the recruiter). On: strong fits advance to the next stage, weak fits are closed, medium is held. A recruiter fit override or a missing resume is always held. The frontend reads an unset Screening as off (`useWorkflow.defaultAutoPilot`); rounds still default on.

Data reset at rollout: the frontend used to write `autoPilot: true` on every stage, Screening included, before any switch existed, so those were reset to false (DEV 80 rows 2026-11-16, UAT 26 rows 2026-11-17; rollback id lists `~/deploy-backups/screening-autopilot-true-ids-2026111{6,7}.txt` on each box). **PROD: run the same reset BEFORE deploying corporate-node with this change:**
`update corporate.workflow_stages set config = config || '{"autoPilot": false}'::jsonb, updated_at = now() where stage_type='screening' and config->>'autoPilot'='true';`

Before 2026-11-17 (from 2026-11-05) screening never moved anyone regardless of config.

## Workflows without Screening start at stage 1 (since 2026-11-19, DEV + UAT)

`screenRole` checks the enabled stages with `hasScreeningStage`. Without Screening, it batches eligible applicants through `dispatchToStage` for the first stage, sending an assessment invite or entering a human round as appropriate. This path does not run resume screening, save a screening verdict, or request an AI match. It does not require a CV or resume-match score. Later scans leave already-dispatched or decided applicants alone and retry failed dispatches.

Recruiter **Advance** on an applicant with no workflow dispatch also enters stage 1. Previously the Screening fallback treated that applicant as already in stage 1, so Advance skipped to stage 2; the automatic pass assigned the stage without sending its assessment. Workflows with Screening keep their existing rules. Closing an application still uses the first-stage fallback when Screening is absent.

corporate-node DEV `ec313b50`, UAT `f9d5e589`. Both running containers verified on 2026-11-19. Tests in `test/roleEngineV2.spec.js` cover the first-stage invite, no duplicate on the next scan, no screening verdict or AI-match request, unchanged Screening holds, and manual Advance to stage 1. No schema migration or historical-data rewrite is included.

## Stage deadline and candidate validity (since 2026-11-17, DEV + UAT)

Each assessment stage's config carries `candidateValidityDays` (days each candidate gets; Review Assessment drawer, required in the UI) and optional `stageDeadline` (`YYYY-MM-DD`, stage card). corporate-node (`rounds.stageWindowOf / windowEnd`, `dispatch.js`):
- the deadline, when set, is the float's end date (wins over the role's end date); otherwise the validity (else `durationDays`, floor `ROLES_V2_MIN_RUNWAY_DAYS` = 7) sets how long the float stays open from now;
- Setup Now fails if the deadline has passed or is sooner than today + validity (IST day, same wording as the frontend's `windowIssue`);
- moving a candidate into a stage whose deadline has passed fails ("closed on <date> — move its stage deadline…");
- a Multiple Assessments (Mix & Match) round sends `assessmentValidityDays`, so each candidate gets their own days from their invite;
- since 2026-11-19, single-assessment stages send `candidateValidityDays` to admin-node on creation, later additions, role resends and reopening reminders. Values are whole days from 1 through 365. admin-node stores each candidate's real UTC expiry in the existing `assessment_assigned_students.valid_until`: the earlier of the stage's closing instant and `max(assignment created_at, stage opening instant) + validity`. Map dates contain IST wall-clock digits and are converted before this calculation.

Queued assignments persist the policy in `configSnapshot` and set the expiry when inserting the assignment. Synchronous assignments set it before issuing the invite. A delivery retry or reminder preserves the stored expiry; a role resend resets the attempt and starts a fresh window capped by the stage deadline. Existing integrity-retry deadlines and Mix & Match group policies are preserved. Invite text, short-link expiry and student-node's existing start gate read the same `valid_until`; manual reminders prefer it over the shared map date. Legacy requests without a candidate-validity policy keep their existing behavior. No schema migration is needed on DEV/UAT.

Code: corporate-node DEV `ee5f352d` / UAT `5f6182bc`; admin-node DEV `4cb6da1` / UAT `d20db60`. PROD pending.

## Contact-only application form and screening (since 2026-11-19, DEV + UAT)

New roles start on the **suggested PluginLive template's full question set** (the role's `pickTemplateType`, ticked in "Use a template"; since 2026-12-01, corporate-react-v2 DEV `5a02337` / UAT `b38645c` / PROD `v2-release` `71eb065` — before that (2026-11-19 `f714083`, reverted on 12-01) only First Name, Last Name, Primary Email Address and Mobile Number). Picking another type loads its full questions; company templates retain their saved questions. **Any template pick replaces the whole form, custom questions included** (since 2026-12-16, corporate-react-v2 DEV `4357fee6` / UAT `7ef55fa4`, PROD pending): `chooseType` clears the custom questions, and when the form has recruiter-added questions the "Use “<template>”?" confirm ("Replace form") is shown for PluginLive templates too, not only saved ones. Before, a duplicated role kept its custom questions after switching to e.g. the Fresher template. **Reset to default** (since 2026-12-17, corporate-react-v2 DEV `771a8fcd` / UAT `40c1f3bb`, PROD pending) leaves only First Name, Last Name, Primary Email Address and Mobile Number — no template ticked, custom questions removed; its confirm reads "Every question is removed except First Name, Last Name, Email and Mobile Number. You can add questions again or pick a template. This can't be undone." A saved draft reopens exactly as saved, a bare four-field one included (the old `isBareContactForm` rule that re-filled such drafts with the suggested template was removed the same day). Resumed drafts and edited roles keep their saved forms. A CV remains required when the recruiter includes a required upload question.

**Which PluginLive template a new form starts on** (`pickTemplateType`, `src/lib/roles/applicationForm.ts`) follows the role until the recruiter picks one from "Use a template": every picked degree a diploma (master names like "Ug Diploma", "Diploma In Technology"; post-graduate diplomas excluded — the same regex as corporate-node `defaultTemplateType`) → DIPLOMA; every picked degree ITI ("ITI", "Industrial Training Institute") → ITI; with no degree picked, Educational qualifications only "Diploma" → DIPLOMA, only "ITI" → ITI; otherwise by experience (fresher → OFF_CAMPUS_FRESHER, experienced → EXPERIENCED, both → OFF_CAMPUS_BOTH). The chosen type is saved with the form. Before 2026-11-27 the rule compared the degree to exactly "Diploma", so master-catalogue names never switched it (corporate-react-v2 DEV `75cf0f4` / UAT `747ab25`; PROD pending).

The intake and normalization pipeline accepts missing CV/address/education. Applicants expose missing facts as null or empty collections. With a Screening stage, an applicant without a CV and score is immediately held for the recruiter, with a missing-resume reason rather than a pending scoring message. The screening pass does not queue a CV match for this state. Once a CV is available, the missing-resume hold permits a scoring retry, including after an earlier failed match. Workflows without Screening still enter the first enabled stage.

Frontend: DEV `f714083`, UAT `af842be`. Screening: corporate-node DEV `ee5f352d`, UAT `5f6182bc`. Verification covers four-field intake, required-CV validation, sparse applicant responses, holds and retry after a CV is added.

## Completed attempt awaiting a score (since 2026-11-19, DEV + UAT)

The role round outcome reads **Attempted — Awaiting Score** when `attempt === "COMPLETED"` and `score == null`. The shared `roundOutcome()` helper in `CandidateDrawer.tsx` supplies the candidates table and drawer. Once a score exists, the pass-bar outcome still takes precedence; rejected, failed and manual states retain their existing labels. This replaces "Sat it — awaiting scoring" without changing assessment state or scoring. corporate-react-v2 DEV `e0d8a7a`, UAT `7195702`.

## Applied vs in screening (since 2026-11-17, DEV + UAT)

Applied = in (ACTIVE), with no workflow dispatch, and either in no stage or only on the role's Screening stage because the screening pass put them there (since 2026-11-26, "Option A"). The screening pass writes `jrsm.stage` = the Screening stage name for every new applicant and scores them, but that is not a move: the candidate stays **Applied**, keeping their AI match score and verdict (role page sub-label "Screened · waiting for your decision"), until a recruiter moves them or Screening Auto-Pilot advances them (both create a dispatch). corporate-node: `helpers/rolesV2.AUTO_SCREENING_SQL` (stage name equals a `workflow_stages.stage_type = 'screening'` name of the role) and `APPLIED_SQL` (roles-list `pipeline.applied`); `RoleApplicantsV2` buckets such rows `applied` (`auto_screening` column), returns them with `stageId: null`, and leaves them out of stage filters/facets. corporate-react-v2 `isApplied` = under evaluation and no `stageId`. Screening scoring, Auto-Pilot and moves are unchanged. `GET /roles/v2` leaves Applied out of `underEvaluation` (the bar's Applied segment); the roles-list caption "N Applied" is everyone who applied (`pipeline.applicants`). Each applicant still carries `awaitingScreening` = Applied and not scored yet. Before this, a scored candidate counted under Resume Screening (PROD: Jershini's test application on role 2dd855b3). On UAT 1,061 candidates on 42 live roles moved back to Applied. corporate-node DEV `82b64e49` / UAT `b4a3cf29`; corporate-react-v2 DEV `31673fb` / UAT `e825452`; PROD pending.

## Rich-text JD, role page layout, offers accepted, arrears (since 2026-11-27, DEV + UAT)

Backend for corporate-react-v2 db19326 / 07eeaf6 / 0dc9d88. corporate-node DEV `5758d85c` + `db592f4d`, UAT `c363e0f1` + `69e11320`; PROD pending. Frontend (Abhimanyu, 11 commits db19326..984c827) cherry-picked to corporate-react-v2 UAT `7185108` on 2026-11-27, with the stage-move reason backend (corporate-node ce114f7b → UAT `644d7682`: applicants carry `stageMove { reason, by, at }` from the latest `role_activity_events` stage.advanced / candidate.rejected / offer.sent with a reason).

- **JD formatting.** `job_roles.description` may hold the v2 editor's `<b>`, `<i>`, `<u>` (nothing else; line breaks stay `\n`). `helpers/htmlText.jdTextOf` keeps those marks untouched and only runs `htmlToText` on real v1 HTML, so Manage role / Edit role and the role detail return the formatting (before this, a read stripped it and an Edit role save lost it). `jdPlainOf` = words only (v1 HTML converted, marks dropped); every AI prompt/payload in `services/evaluation` (`dispatchPayload`, `stageConfigService`, `workflowProposals`, `humanRoundGuidance`) uses it. The role-profile cache key also hashes the plain text. Other apps that read `description` (student/institute apps, emails) still see the raw tags.
- **Role page layout.** New columns `job_roles.section_order text[] NOT NULL DEFAULT '{}'` and `show_ctc boolean NOT NULL DEFAULT true` (DB-Scripts `Corporate ATS v2 Roles Integration/20261127T044727Z__roles_v2_job_role_section_order_show_ctc.sql`, DEV + UAT applied, PROD pending — run before deploying). Wizard fields `sectionOrder` (JobCard cardOrder keys: `about`, `responsibilities`, `requirements`, `skills`, `facts:<title>`, `extra:<n>`; max 30, unique) and `showCtc` are accepted on POST / PUT / PATCH, returned in `setup`, and copied on Duplicate. They form the `layout` column group: never locked and never spend the role's one edit. `GET /public/roles/v2/:id/apply` returns both in `role.details`; with `showCtc: false` it drops `ctc`, `ctcPeriod`, `compensationStructure`, `variableValue`, `stipend`, `unpaid` and returns `role.ctc: null`. The wizard sends both on create / draft save (`buildCreateRoleBody`, corporate-react-v2 DEV `fe539c5` / UAT `6070076`, 2026-11-27); Edit role sends them as changed keys; resume and edit read them back from `setup`; `/apply` (`roleCardModel`) honours both. Roles saved before that keep the defaults (pay shown) until re-saved.
- **Age read-back.** `setup.ageMin` / `ageMax` are `""` when the role has no limit on that side (were the 16 / 60-year slider ends), so a no-age or minimum-only role reopens as saved.
- **Dashboard.** `application-tracking` `roles[].pipeline.offerAccepted` and `totals.offerAccepted`: applicants with offer status `ACCEPTED` or current dispatch `offer_accepted`.
- **Arrears filter.** Each role applicant's `profile.currentArrears` = current course `no_of_arrears`, `profile.arrearsHistory` = `history_of_arrears` (frozen snapshot rows when the role has them). `history_of_arrears` is NOT NULL DEFAULT 0, so it is sent only when `no_of_arrears` is set or history > 0; otherwise both are null and the frontend falls back to the form's arrears answers. Range sliders (`NumericRangeSlider`, also the score filters) with both handles on one value (e.g. 0 – 0) used to be stuck — a press always grabbed the low handle, which cannot pass the high one; since 2026-12-01 the drag direction / Arrow key picks the handle (DEV `349a581` / UAT `928b0aa`, PROD pending).

## Pay: CTC on conversion is optional for Internship + PPO (since 2026-11-27, DEV + UAT)

- **CTC above the API ceiling is caught on Compensation** (since 2026-12-14, corporate-react-v2 DEV `52f2897e` / UAT `e4dce843`; PROD pending). corporate-node caps `min/maxCompensation` at ₹100 crore (`vNumber({ max: 1e9 })` rupees). The wizard (`detailsErrors`, `MAX_COMPENSATION_RUPEES`) now raises it on the CTC field — Annual: "That's N lakh a year. LPA is lakhs per annum (e.g. 18 for ₹18 lakh); for a monthly figure like ₹18,000, pick Monthly"; Monthly / stipend: "above ₹100 crore a month". Before, e.g. 18000 typed with Annual (LPA) passed Compensation and the save failed later on the application-form step as a bare "Some fields are not valid".

- **Which types need what.** Internship and Apprenticeship take only a monthly stipend (or **Unpaid**) and have no CTC field. Internship + PPO takes the stipend plus the **CTC on conversion**, which is now tagged *optional* and can be left blank. Many companies set it only at conversion. If it's partly filled, it is still checked (a range needs its max, and max ≥ min). Full-time and the other salaried types still require a CTC. The backend never required it.
- **Blank = 0, and 0 is never shown.** A blank conversion CTC is saved as `min/max_compensation = 0`. `formatCtc` returns nothing for a 0 band, so the wizard's role preview shows only the stipend (no "0 LPA on conversion"). The invite email's *Compensation* line falls back to the stipend. The roles list and role details already showed "—", because corporate-node's `formatCtc` returns `ctc: null` for 0/0.
- **Student app (student-react v1).** For an `INTERNSHIP_PPO` / `INTERNSHIP+PPO` role with 0/0 pay, the job list no longer shows "No Stipend", and the job page no longer shows "Annually ₹ 0 (Fixed)". Both hide the pay line. The job page also hides it for any role with 0/0 pay unless `stipend === false`.
- Commits: corporate-react-v2 `c76ae61` (Development) / `69edcf3` (UAT); student-react `2ef8d4c0` (Development) / `345b14f6` (UAT). PROD pending.

## Educational qualifications: ITI folded into "Diploma/ITI" (since 2026-11-27, DEV + UAT)

The role wizard's *Educational qualifications* dropdown offers 10th, 12th, **Diploma/ITI**, UG and PG. ITI is no longer a separate option because ITI is stored under Diploma in the DB. This is a label change only (`QualificationsSelect.tsx`): the saved value stays `"Diploma"`, so nothing changed in the backend or DB. A role saved earlier with `"ITI"` still shows an "ITI" chip, which can be removed. corporate-react-v2 `a6be1f0` (Development) / `b91ffdf` (UAT); PROD pending.

## Dashboard Applicant funnel: Offer accepted + Training assigned (2026-12-16, DEV + UAT, PROD pending)

Dashboard → Application Tracking → Active roles → **Applicant funnel** (all open roles, or the hovered role) lists Applicants → Under evaluation → Offered → **Offer accepted** → **Training assigned** → Rejected, each as a share of applicants. `GET /corporates/:id/dashboard/v2/application-tracking` sends `pipeline.offerAccepted` (offer status ACCEPTED or round status offer_accepted; was already sent and shown only as the table's "Offers accepted" column) and `pipeline.trainingAssigned` per role and in `totals` = the role's hires in `corporate.training_assignments` (ATS Assign Training) with status queued or assigned; a failed LMS hand-off and direct (no-role) assignments don't count (`RolesDashboardV2.roleRows` CTE `trn`). corporate-node DEV `4f5426db`, UAT `eb567889`; corporate-react-v2 DEV `da8da184`, UAT `4a024e4f`. No DB change. Ship both together (the Training assigned row hides until the backend sends it).

## Fixes 2026-12-16 (Kushal's PROD list; DEV + UAT, PROD pending)

corporate-node DEV `8eda7a80` / UAT `4213a5c4`; corporate-react-v2 DEV `2779e19b` / UAT `34210cee`. Ship both together.

- **Roles list pipeline tooltip counts every applicant.** It used to count the first page of `GET …/applicants` (100 by default), so a 900-candidate role read "Applicants · 100". New BFF `GET /api/roles/:id/pipeline` runs `buildPipeline` (now pure, `roles/_hooks/pipeline.ts`) over the role's cached snapshot (`roleSnapshot`) and returns only the `PipelineView`. The cell loads it on the first hover / focus / click, so the Roles page makes no per-row calls on load; until then the bar uses the list's whole-role `pipeline` counts.
- **Remind covers every pending assessment.** BFF `/api/roles/:id/applicants/remind` sends for every round the candidate was sent (`rounds[].status = 'sent'`, plus the current round), not only the current stage; corporate-node's `…/candidates/reminders` still skips started / finished candidates. The automatic sweep (`services/evaluation/reminders.js`) no longer drops an earlier stage's reminder because a later stage was also dispatched; only a rejected / offered dispatch ends it. The sweep is still off on UAT and PROD (`ROLES_V2_REMINDERS_ENABLED` unset).
- **Resend on an edited Multiple Assessments round.** Resend used to re-send the candidate's own Mix & Match group even after the round was edited (PROD role `0af9962c`: sent as Communication + AI Interview on 11-19, edited to Communication + Aptitude 20 min later, Resend kept mailing AI Interview). Now `advance.isStaleMixMatch` (row fingerprint ≠ `mixMatchFingerprintOf(stage)`, or an older group than `config.mixMatch.groupId`) sends the candidate the round's current group through `dispatchAssessment`, moves their dispatch row to it and closes the old parts' links. Test: `test/resendEditedMixMatch.spec.js`.
- **Remind: one reminder per Mix & Match round** (later 2026-12-16; corporate-node DEV `db4e63b8` / UAT `50ebadbf`, corporate-react-v2 DEV `5d37a296` / UAT `925195d6`). Applicant detail `rounds[]` now carries `mixMatchGroupId` (dispatch `external_ref`); the BFF reminds that group once (corporate-node `…/candidates/reminders` resolves a group id to its parts, admin-node mails one message naming the parts left) instead of each part map. Comm + Apt (Mix & Match) + AI Interview = 2 reminders, not 3. Rounds floated per part before Mix & Match still remind per part.
- **Bulk remind skips another company's assessment** (2026-12-22; corporate-react-v2 DEV `2d17b775` / UAT `684ed38e`; PROD pending). The BFF calls corporate-node's `…/candidates/reminders` once per assessment with `Promise.allSettled`; a 404 (the assessment isn't the caller's company's, e.g. candidates moved in from another company's role keep that company's links) counts as skipped instead of failing the whole batch (`src/lib/roles/remindResults.ts` `remindSentCount`, test `tests/remind-skip-foreign.test.ts`). Any other upstream failure still fails the request. Seen on PROD: Centricity role a23b79c4, 129 selected → "Assessment not found" because 3 candidates moved from Buglerock on 12-16 still hold Buglerock's Mix & Match group; only Buglerock / PluginLive admin can remind those.
- **Send Reminder button matches the BFF** (2026-12-17; corporate-react-v2 DEV `5dcd5247` / UAT `c2fc105e`; PROD pending). The bulk bar's **Send Reminder** shows when a selected candidate (still under evaluation) has any assessment round they were sent and not started (`attempt = PENDING`, or any Mix & Match part PENDING), not only the current round. Before, a candidate moved past a round (e.g. JD-Based not started, Psychometric finished) had no reminder button: 77 such candidates on PROD on 12-17. The confirm names the assessments and counts (`JD-Based Assessment (3)`). Logic: `applicants/remindable.ts` `remindStageIds`, test `tests/remind-any-round.test.ts`.
- **Variable component** (`variableValue`) accepts up to 10,000 characters (was 500, which blocked floating; column `variable_amount` is `text`).
- **Whole degrees read back bare.** `RoleWriteService.eligibilityOf` collapses a degree whose every master department is stored (v1 rows, roles saved before `989dbbea`) to the bare degree label, items kept together under it. The apply page then shows "POST GRADUATE DIPLOMA IN MANAGEMENT" as the preview did, not 53 departments (PROD role `4d86786e`). Department names compare ignoring case **and spacing** (`eligibilityCompact.collapseWholeDegrees`, since corporate-node DEV `fb533861` / UAT `9326f87f`, PROD `b56b01b5`, 2026-12-16): PROD MBA has 8 master names with doubled/trailing spaces ("SYSTEMS ", "SALES  AND  MARKETING") that the master lookup trims but role labels keep, so a Select-all MBA role read back as all 90 departments on the PROD apply page (role `faa78bd1`). UAT MBA has one such name ("Artificial Intelligence  Data Science And Machine Learning").
- **Manage Invites → Add institutes: Select all picks every match** (corporate-react-v2 DEV `2ef66665` / UAT `bcb5029a`). The directory search still pages 50 at a time, but Select all now reads the rest of the matches (`useInstituteSearch.loadAll`, 100 a page, 4 at a time) and ticks every one not already invited — e.g. all 1,589 — with the full count on the row. Invite then goes out 50 campuses per `POST …/institutes` call, one after another (corporate-node caps a call at 200 and mails each campus in turn; the BFF times out at 120 s), showing "Sending n / total…"; if a batch fails, the batches sent stay invited and only the rest stay ticked. The search field draws at most 50 chips, the rest as "+N more".
- **PROD "Couldn't load trainings / roles"** was not code: KEDA flapped corporate-react-v2 between 1 and 2 pods (~22× in 3 days, cpu request 25m vs 70% target) and nginx sent requests to the removed pod → 502 after 5–10 s. Fixed on PROD 2026-12-16: fixed 2 replicas, no ScaledObject (`pl-oci-v2-infra` release-v2 `f3443db`, helm revision 11). Other v2 frontends still autoscale on 20–25m requests.

## Dashboard "Actions to be taken" (since 2026-11-17, DEV + UAT)

`GET /corporates/:id/dashboard/v2/application-tracking` → `needsAttention`, ordered by tier then largest backlog (`corporateRolesDashboardV2Handler.buildNeedsAttention`): deadlines (`role_closing`) → broken (`invites_failed` = current round dispatch failed, `resumes_unscreened` = AI match failed / screening error and no score) → offers (`hiring_target_reached` offers ≥ vacancies, `offers_declined`, `offered_no_offer` = SELECTED with offer NOT_RELEASED, `offers_awaiting_response` = RELEASED/NEGOTIATED) → decide (`awaiting_decision` = human round, `results_ready` = every part COMPLETED/DROPOUT, `held_for_review` = screening held a medium fit) → `strong_matches` → chase (`yet_to_start` = every part PENDING) → set-up (`no_applicants` open 7+ days, `no_activity`, `draft_roles` corporate-wide with `roleId: null`). Counts come from one grouped query (`RolesDashboardV2.roleRows`, current dispatch + latest assignment per part) plus `draftCount`. Candidate rows cover open and application-closed roles; offer rows every scoped role. `offer_outcome_pending` and `awaiting_review` are no longer sent. The frontend skips a kind it doesn't know instead of crashing — ship corporate-react-v2 ≥ `7775b43` (UAT `35f6d22`) with corporate-node ≥ `ea1d0498` (UAT `217532e0`).

## Fixes 2026-11-27 (DEV + UAT)

corporate-node DEV `c6ab73ed..bf1278ce`, UAT `4b20e2ed` (7 cherry-picks); corporate-react-v2 DEV `29bc8e1..4c380ae`, UAT `6fbf739` (12); assessment-react-v2 DEV `4c2297f`, UAT `5c36955`. PROD pending.

- **Create role search** (`components/ui/degreeTreeSelection.filterGroups`, also the applicants' degree filter): a query naming a degree (short form in full, or its whole name / the start of it) plus a department or specialisation finds it under that degree, either order ("MBA marketing", "btech cse with ai", "M.A communication & journalism"). Filler words (and, &, of, in, with) are ignored, typed words match in order, initials match per department / specialisation part, a degree named outright beats one named by the start of its name, and a query that is a degree's whole name isn't split. Checked on the live master: every degree × department (DEV 998, UAT 1,117) and specialisation (DEV 2,641, UAT 2,663) in 6–8 phrasings, 100%. **A degree named outright on its own** ("mba", "bcom") **holds other degrees to options containing the typed text as a phrase** (since 2026-12-14, corporate-react-v2 DEV `9518b5ab` / UAT `707abc39`; PROD pending): before, "mba" also kept any department whose words start M…B…A (initials) in other degrees, so PROD showed Doctor of Philosophy for an MBA search.
- **Create role**: the close (×) works in the Quick Evaluation flow (its branch now renders the leave dialog); a `?resume=` for a role floated since offers "Create a new role" (full page load) and "Open this role".
- **Manage role**: a floated role's read-only JD has Show more / less (`LockedJobDescription`, rich text kept).
- **Roles list**: Duration shows the role's start date → end date (`toListItem` returns `startDate`; publish date only without one).
- **Applicants**: bulk "Move to a Stage" is disabled until the evaluation process is live.
- **Manage institutes**: Backspace in the empty search removes the last pick; the drawer is read-only once applications have closed (end date passed) as well as closed / completed.
- **Invites on closed roles** (`corporateRoleApplicantsV2InstitutesHandler.inviteBlockOf`): invites, Add new institute and reminders answer 409 for application_closed / closed / completed / draft roles, using the derived status (`getRoleContext.derivedStatus`), not only `job_roles.status`.
- **Removed college** (`RoleIntakeV2.getCampusLink`, `listInvitedCampuses`): a withdrawn invite's link (`?c=`, `/a/<code>`) answers "This application link is not valid" and it leaves the general link's college dropdown.
- **Apply form**: an optional dropdown can be emptied again (`CreatableSelect clearable`: re-pick the ticked option, or erase and leave).
- **Applicant export**: a URL answer (e.g. "Upload CV (PDF)", stored as INPUT_TEXT) is an Excel hyperlink "<name> - CV"; AI Interview parameters get no breakdown columns (its own score stays).
- **Activity log**: close / reopen record `role.closed` / `role.reopened` ("Reopened the role, open until …"); PROD's `update_job_roles_trigger` logs every job_roles update twice into `job_roles_log`, so the feed keeps one row per moment and drops log rows within 15 s of a recorded event. Actor: RoleWriteService / bulk / workflow now read the token's `_id`; the feed names actors from `user_management.users` — "You" only when `actor_id` is the viewer, else the name, else "A team member" (older events without an actor). `type=you` filters to the viewer (the You tab). Candidates the recruiter uploaded (sheet, CV or typed — `job_role_response.source = 'bulk_upload'`) get only Intake's "Added <name> to this role."; the synthesized v1 "Applied to this role." row is skipped for them (since 2026-12-08, corporate-node DEV `237c4119` / UAT `ce81cf98`).
- **Candidate journey** (assessment-react-v2 `src/lib/candidateTitle.ts`): titles drop corporate-node's internal " · <8 hex>" suffix (re-sent stage setup / part stage id).

## Fixes 2026-12-02 (DEV + UAT)

corporate-react-v2 DEV `438a83d`, UAT `44f6cc7`. PROD pending.

- **Candidates table, Current stage**: the status line under the stage name (e.g. "Scheduled — link goes out at the set start time") wraps instead of being cut with an ellipsis (`role-page.css` `.appl-stage > .appl-who__sub`).
- **Create role, Generate JD with AI on typed text**: when the role has no title yet, the title guessed from the typed line is no longer written above the generated JD — the draft replaces the typed brief (`useCreateRoleForm.generateJd` passes an empty title to `_generatedJd.formatGeneratedJd`, which then prepends nothing). With a real role title it still goes first. Roles saved before this keep the typed line until edited.

## Moving a candidate back

Move to a Stage warns on a move to an earlier stage, and says when an assessment goes out again. A move back to an assessment round the candidate already has a row on resends it (`resendMapIdFor`, `resendStageAssessment`): the assessment window is extended if needed, then admin-node `resendInvites` with a selection resets the attempt and re-invites. admin-node archives the old attempt first, but its score leaves the screens. The resend runs before anything moves, so a failure leaves the candidate where they were. Forward moves, same-stage moves, and human or screening rounds send nothing. Moving forward to a round they left reactivates it with no new invite.

**Moving to a later round keeps the old link open** (since 2026-12-11, corporate-node DEV `46b4bc3c`, UAT `98765ddd`, PROD `a0f74b20` 2026-12-11; reverses the 2026-11-06 rule): Move to a Stage and Advance close nothing, so a candidate can still finish a round they were moved on from, until its normal deadline. A late result is recorded on that round and moves nobody, because Auto-Pilot acts only on the candidate's current round.

Unused links close only when (`advance.assessmentsToClose`): the candidate is marked Not selected or Offered, or Auto-Pilot rejects them (every round still open); or they are moved back (the rounds after the target). Closing a role closes every round; reopening it reopens every round a candidate still holds, except for rejected or offered candidates (`roleAccess.accessTargets`). Closing calls admin-node `POST /assessment/candidateAccess`, which sets `valid_until` to now on an untouched attempt (student-node `assignmentWindowState` then answers "This assessment is no longer available."). Nothing is deleted, because removing an assessment's last assignment row loses its question set. Coming back reopens it with a reminder; `resendInvites` clears `valid_until` too. Attempts already started or finished are left alone, as are candidates deleted from a role. Links the old rule closed between 2026-11-06 and 2026-12-11 were not reopened. PROD needs the `valid_until` column.

The candidates list ignores `moved_back` dispatch rows, so it shows the round the candidate is on now.

## Fixes 2026-11-11 (DEV + UAT)

- Closing or cancelling a role closes every assessment round its candidates were sent to (`setRoleAssessmentAccess`, admin-node candidateAccess). Reopening opens only each candidate's current round. A role reaching its end date keeps evaluating.
- Stage assessments are named "<role> — <stage>" with no stage id. `findMapId` only adopts maps no workflow stage owns, so a duplicated role never joins the original's assessment. The 17 existing UAT names were renamed; a backup is at ~/backups/acm_names_backup_20261111.json on the UAT box.
- New Aptitude stages default to every section, with topics spread across sections (`completeAptitudeSelection`).
- Candidates filter: "Current arrears", from the form's current arrears/backlogs answers (the highest). Since 2026-11-27 replaced by Current arrears / Arrears history sliders reading `profile.currentArrears` / `arrearsHistory` first (see above).
- Degree and department search, and filter-panel search, match short forms (CSE, ECE, BE, MBA, btech) via `lib/nameSearch.ts`.
- Campus invites: an institute with an ATS subscription (`institute.institute_subscription.accessLevel` 1 = ATS or 3 = ATS + Assessment) gets the invite **Pending** (status 0) and approves or rejects it on its Roles page; every other institute is accepted at once (status 1). The wizard (`inviteCampuses`) and the role page's Invite institutes drawer, re-invites included, both apply it through `CorporateSavedAssetsV2.acceptNonAtsInvites`. Apply and evaluation never read that status (since 2026-11-12; earlier invites keep theirs).
- Duplicate role saves the copy at step 2, so the wizard opens on Role details and never re-runs the AI JD fill over the copied fields.
- Apply form: a date question whose label names a work end date (`end`, `leaving`, `last working`, e.g. "End Month-Year") offers "Currently working here". Ticking it answers `Present`; corporate-node `validateAnswers` accepts that even on a required question and stores a blank end date, which normalization reads as still employed. A date or the tick is required.
- Setup evaluation on a new role keeps the "Designing the evaluation process" loader until every assessment stage is built (a role-based paper takes about 40 s), or a build fails, or 90 s pass. Stages still building later show "AI is building…" on their row.
- Add contact details (TPO contacts) mounts 100 colleges at a time as it scrolls and only the open college's fields.
- A user without dashboard access lands on Roles whenever the company has Roles (`DashboardAccessGate`).
- A Custom Assessment round has no PDF report: the timeline and Export Reports download that candidate's Custom sheet (`exportCandidates`, `.xlsx`) instead (`getRoundReport`).
- Other colleges count subtracts only the suggested campuses the search returned. The Roles empty state names the search. Role screens say "already applied for this role".

## Passing score and Auto-Pilot

An assessment stage's pass bar is its "Passing score: N%" evaluation parameter. With Auto-Pilot on, that row can't be removed and only its number is editable (0-100; left blank, it goes back to the previous value). Turning Auto-Pilot on, or loading a stage with parameters but no bar, adds the line at the stage's bar or 60, the backend default. A stage with no parameters gets it from the AI build. UI rule only: a save without a bar still runs on 60.

## Public link for Tally roles (since 2026-11-20, DEV + UAT)

Manage institutes → **Public link** shows the role's stored general link, `job_roles.general_tally_form_url`. `RoleWriteService.getRoleWriteExtras` returns it as `generalApplyUrl` for every role. Before this fix it returned the link only for `application_form_provider = PLUGINLIVE`. That made older Tally roles fall back to `/v2/apply/<roleId>`, which says "invalid URL" because that page serves PluginLive forms only.

- A PluginLive role shows its short `/v2/a/<code>` link, as before.
- A Tally role with a stored general link shows its `tally.so/r/...` form. "Open application form" opens the same link.
- A Tally role without one shows a note asking you to share each invited institute's own link. Most old Tally roles have none (DEV: 24 of 7,240). Their per-campus links come from `job_role_institute_map.tally_form_url`.
- Links copied earlier as `/v2/apply/<id>` for Tally roles still fail; there is no redirect to Tally.

Commits: corporate-node DEV `62c0affd` / UAT `3f12a15d`; corporate-react-v2 DEV `444610c` / UAT `b6a49ec`. PROD pending.

## Apply form details

"Same as permanent address" sits above the first Current Address question (after Permanent Address - Pincode), when the form has matching Permanent and Current Address questions (`addressCopies`). While ticked, Permanent Address answers copy into Current Address as they are typed; editing a Current Address field unticks it. Not in the form builder, and nothing extra is stored.

"Let AI fill this in from my resume" sits above the resume upload, which is pinned first, so it is directly below College. Date and month fields open the calendar on a click anywhere in the box (`showPicker`); typing still works.

## Locked application form fields

On a locked field with options, a recruiter can add options (DEV + UAT, 2026-11-04). PluginLive's own options stay read-only because normalization relies on them; added ones can be edited or removed.

**Since 2026-12-01 (DEV `c501160` / UAT `667fa70`, PROD pending) PluginLive template questions are editable per role.** Except the four contact fields (First Name, Last Name, Primary Email Address, Mobile Number — `isContactField`, still "Required · always collected"), every PluginLive question has "Mark as required" and a delete button. `withLockedEdits` (`src/lib/roles/applicationForm.ts`, was `withLockedOptions`) folds added options, Mandatory / Optional and removals into the role's `mandatoryQuestions`. This changes **only the role's form**; PluginLive's template is untouched (re-pick it from "Use a template" to get removed questions back). Types stay fixed.

**Since 2026-12-09 (corporate-react-v2 DEV `ade84cc5` + `c0e4165e` / UAT `53a5a770` + `aeb26768`; corporate-node DEV `b952e752` / UAT `464fecd9`; PROD pending) template questions can also be renamed and removed on a published role.** Every question except the four contact fields gets an editable label and a delete button, in the wizard and in Manage role (`typeLocked` no longer hides delete). `withLockedEdits` folds a renamed label into the question (a blanked label keeps the original). corporate-node `formLockViolations` now refuses only removing or renaming a contact question (`CONTACT_QUESTION`) and changing the template type. PluginLive's **own options stay read-only** (normalization validates answers against them, see the gap below); recruiter-added options stay editable. Consequences on a role that already has applicants: answers are keyed by label, so a renamed question starts a new export column (old answers stay under the old label) and a removed question's answers drop out of the export. CV-link detection matches any label containing CV / Resume.

**Field order (since 2026-12-22, corporate-node DEV `6b591bf3` / UAT `3be58ed0`; corporate-react-v2 DEV `e3ef0979` + `02817722` / UAT `6ce2b82b` + `ecbf9fbb`; PROD pending).** Every question can be dragged anywhere in the builder, PluginLive template questions included; only the four contact fields have no drag handle (they stay where the template puts them — full templates interleave them, Upload CV first). The form is still two lists (`mandatoryQuestions` = PluginLive's, `customQuestions`), so the shared order is stored as an optional `applicationForm.order` (question ids, each at most once, ≤ 120; corporate-node `validateApplicationForm` refuses anything else with `errors.order`, `normalizeApplicationForm` keeps it, `RoleApplyService` passes it to `/apply/:id`). `inOrder` / `questionsInOrder` (`src/lib/roles/applicationForm.ts`) sort by it in the builder, the live preview, the preview modal and the candidate apply page; ids not listed follow in the old mandatory-then-custom order, and no `order` = old behaviour. `templateOfFields` writes `order` only when the cards differ from mandatory-then-custom. Picking a template or Reset clears it. **Saved company templates don't keep the order** (no column; `saveTemplate` strips it). Ship corporate-node first: an old corporate-node rejects the unknown `order` key (422).

**Drag autoscroll (since 2026-12-22, corporate-react-v2 DEV `c954af3d` / UAT `dd70d1b3`; PROD pending).** A full form is ~14,000 px and the wizard scrolls inside `.wz-root` (under the sticky topbar), so the browser's own drag autoscroll never fires: before this, a question could only be dragged within what was on screen, and dropping it on the topbar snapped it back. `StepApplicationForm` now scrolls `.wz-root` while a card or palette item is dragged within 120 px of its top/bottom edge (document `dragover` + rAF, faster nearer the edge). Real-mouse check: `~/jev-qa/checks/form-order/drag-{dev,uat}-realmouse.mjs <roleId>` under `xvfb-run` (headed Chromium; headless never delivers a mouse-driven drop).

**Continue → "Save this form as a template?"** (`worthSavingAsTemplate`) is asked when the recruiter added questions **or** edited PluginLive's (vs the template as it ships), and not when a PluginLive or saved template is used unchanged. The prompt reads "Your changes apply to this role only. Save the form as a template to reuse it for future roles."

Known gap: normalization validates Gender against `gender_normalizer._GENDER_MAP`, so a candidate who picks an unrecognised added value can fail normalization and never reach the role. Safe additions: Transgender, Intersex, Non-binary, Prefer not to say, Other. State and year fields are checked too. Nothing warns the recruiter yet.

## Department and Specialisation are separate questions (since 2026-12-14, DEV + UAT, PROD pending)

The PluginLive templates for Off-campus fresher and Experienced (`helpers/roleFormV2.js`) ask **UG - Department** (required, ids `oc_e10` / `ex_e3`) and **UG - Specialisation** (optional, `oc_e10s` / `ex_e3s`), and **PG - Department** / **PG - Specialisation** (both optional, `oc_p5` + `oc_p5s` / `ex_e7` + `ex_e7s`), instead of one "Department / Specialisation" question per level. corporate-node DEV `30f33380`, UAT `16b4f350`. Only roles created (or a template re-picked) after this get the new questions; existing roles keep their saved form, and their combined answers are still split by normalization (`resolve_combined_department_specialisation`, see `Infrastructure/form-data-normalization.md`).

Why: with one combined question, 1,360 of 3,797 PROD department answers in 60 days were really specialisations (Finance, Marketing, HR, Business Analytics…), and Finance / Marketing / HR exist both as a department (stream) and as a specialisation master, so the split had to guess.

No normalization change was needed: a separate `<LEVEL> - Specialisation` answer becomes `education_<level>_specializations` and is written to `currentCourse.specialisation` / `specialisationId` (specialisation master, `OTHERS` when unmatched). The drawer and Export Sheet show it as its own answer: `normalizedAnswers.FORM_FIELDS` maps `department` and `specialisation` (the combined label still maps to the department), from the current course (`g.specialization`) and education rows (`ep.specialisation`). Bulk upload maps a `UG - Department` column like the combined one (`rolesV2Intake.SLUG_TO_LABEL_KEYS`). Not done yet: a Specialisation filter on the candidates list (ISS-mx2qfsyr7e479a, frontend).

## One application per email

A role takes one application per email (DEV + UAT, 2026-11-04). `RoleIntakeV2.hasApplied` counts a stored response or an applicant row, including one the recruiter soft-deleted, so a deleted candidate cannot apply to that role again. Submit answers 422 on the email question. The form also calls `POST /public/roles/v2/:roleId/apply/check-email` when the email field loses focus (60 checks per 10 minutes per IP). A candidate can no longer resubmit to correct an application. Matching is by email only, and Tally-form roles are not covered.

The form's dropdowns and College picker are the DS `CreatableSelect` without `onCreate`: a searchable select.

## Custom Assessment stages

A Custom Assessment stage uses the assessment module's builder (package `assessment-creation` 0.1.2-bugfix.29): saved question banks, Excel or manual sections. A stage references sections by id, so Apply saves each new or edited section through `/api/assessments/custom-banks`; an unedited bank is reused, and a reopened stage reads its questions back. Saving needs `createAssessment` or `manageEvaluation`. Apply refuses what corporate-node would drop the whole section list for: more than 20 sections, a name over 200 characters, marks below 1, or a time that isn't whole minutes.

## Resend Assessment (candidates bulk bar)

**Since 2026-12-17 (DEV + UAT, PROD pending) the recruiter picks the round per candidate.** The Resend Assessment modal (Move to a Stage layout) has one row per selected candidate still in evaluation, offering every assessment round they were sent (workflow order, with the attempt status, e.g. "Aptitude · Completed"); nothing is preselected and only picked rows are sent. The BFF posts `{ resends: [{ applicantId, stageId }] }` to corporate-node `POST …/applicants/resend` (`applicantIds` still works = current round). `advance.resendApplicants({ stageByJrsm })` resends the picked round; an EARLIER round is resent only when its dispatch row is `sent` and the application is open (not rejected/offered) — a failed or scheduled earlier round is skipped, because re-dispatching it would move the candidate back. The retake replaces that round's score; the auto-advance pass acts only on the current round, so it does not move them. A role without a workflow (409) resends the picked round's assessment directly from the BFF. Tests: corporate-node `test/resendPickedRoundAndMoveFrom.spec.js`, `test/applicantNotesAndResendPicks.spec.js`; crv2 `tests/notes-resend-bff.test.ts`. corporate-node DEV 0dab6824 / UAT f281ed03; corporate-react-v2 DEV 87ba7fa1 / UAT 20d9241a (on top of the DESIGN port 891c8a7c → UAT 8c270da1).

Before that: the Roles bulk bar resent each candidate's current assessment round, through `POST /api/roles/:id/applicants/resend`, with `remindCandidates`. It reaches any candidate sitting in an assessment stage, in any state, and resets the attempt. A finished candidate's score is cleared (admin-node archives the attempt to `assessment_attempt_archive` first), the dialog says so, and the round scores the retake normally, so with Auto-Pilot on a retake can advance or reject them. admin-node's `onlyDroppedOff` option on `resendInvites` exists but nothing sends it. Selected emails match regardless of case, and a mix-match float where nobody was reset mails nobody.

## Candidate notes and stage-move history (since 2026-12-17, DEV + UAT, PROD pending)

- **Notes** (candidate drawer → Notes icon): stored in `corporate.applicant_notes` (`job_role_id`, `job_role_student_map_id`, `body` 1–2000 chars, `stage_id`/`stage_name` at writing time, `created_by`/`created_by_name`, `created_at`; index (role, jrsm, created_at DESC); DB-Scripts `Corporate ATS v2 Roles Integration/…__roles_v2_applicant_notes.sql`, DEV + UAT applied, PROD pending). API: `GET` / `POST /corporates/:cid/roles/v2/:roleId/applicants/:applicantId/notes` `{ text }` → `{ notes }` newest first (cap 200) / `{ note }` (201). Both need `viewApplicantProfile`; tenant- and role-scoped, 404 for an applicant not on the role. The server stamps the stage label (Offered / Rejected / stage name / Applied), author and time. BFF `/api/roles/:id/applicants/:submissionId/notes`; `useCandidateNotes` in `CandidateNotesModal.tsx`. Notes are shared with teammates (before 2026-12-17 they were browser localStorage only). No edit/delete yet.
- **Stage move "from"**: a recruiter Move to a Stage / Not selected / Offered records `payload.from` (the stage name they left, or Applied / Rejected / Offered) on the engine's activity row (`stage.dispatched`, `applicant.moved`, `applicant.rejected`, `offer.marked`; `advance.moveFromLabel`). `RoleApplicantsV2.fillStageMoves` returns `stageMove { reason, by, at, from, to }` from the latest legacy move event OR engine event carrying `from` — engine roles had `stageMove = null` before this, since it only read the legacy event types. Moves made before 2026-12-17 have no `from` (UI shows "Previous stage"). Only the latest move is returned.

## Moves and offers

A Move can carry a reason per candidate (`moves[].reason`, 500 characters). With **Same for all** ticked, the reason is shared too: typing it on any row fills every row, and ticking the box copies a reason already typed (corporate-react-v2 DEV `976a812b` / UAT `95fbe058`, 2026-12-04; before, only the stage was copied and every other row demanded its own reason). It is stored as the dispatch's `move_reason` and shown in the activity feed as "Reason: …". The engine's default reason is not shown. An offer answer (accepted or rejected) no longer needs the offered step: `/applicants/offers` moves the candidate into Offer first, and the final round accepts it from `offered` or `offer_sent`. A candidate marked not selected can't get an answer recorded. Deploy the backend before the frontend, because the frontend no longer sends the offered step.

## Undo window for ATS actions, held on the server (2026-12-22, DEV + UAT, PROD pending)

**What the recruiter sees.** Move to a Stage, Reject, Mark offered and Offer accepted / rejected (bulk bar and row hover) apply with **no confirm dialog**. The row shows the new stage at once and a dark **Undo** toast (bottom centre, 4 s) opens; the Undo button's fill drains, and hovering or focusing the toast pauses it (capped at 30 s in total). **Undo** puts the row back: nothing was changed and nothing is emailed. The old ↻ "Undo offer answer" control is gone (see below); accepted ↔ rejected still switch directly. Design: 22 Dec DESIGN → DEV port (changelog `2026-12-22-design-port-undo-timeline-duplicates-trainings`).

**How it works.** The action is *held* by corporate-node, not run:

| Step | Call (corporate-node, under `/corporates/:cid/roles/v2/:roleId`) | Effect |
|---|---|---|
| Click | `POST applicants/actions` `{ kind: move \| offers \| final_decision, body }` → 202 `{ actionId, expiresAt, holdMs }` | Stored in `corporate.role_pending_actions` as `pending`; nothing runs. Needs the original route's permission (`moveApplicants` / `manageOffers`). `body` is exactly what `applicants/move`, `applicants/offers` or `final-round/decision` take. |
| Toast ends (timeout, ✕, newer toast, leaving the page) | `POST applicants/actions/:id/commit` `{ applicantIds? }` | Replays the stored request through that endpoint's own handler in-process (`handlers/rolePendingActionReplay.js`), so validation, emails, invites and the answer (`{ applied, skipped, message }`) are the same as calling it directly. `applicantIds` narrows it to the candidates the toast still holds. A second commit returns the stored answer. |
| Undo | `POST applicants/actions/:id/undo` | `pending → undone`; only the recruiter who made it (403 otherwise). 409 "Too late to undo" once applied. Logged in Activity as `ats.action.undone` ("Undid a move for N candidates before it was applied."). |
| Tab closed / crashed | roles-v2 worker job **`ats.sweep`** (every 15 s) | Commits any `pending` action 45 s after it was held. Runs only where the roles-v2 worker runs (`ROLES_V2_ENGINE_ENABLED`, `BACKGROUND_JOBS` on). |

Stacking: a newer held action on a candidate takes them out of the role's older pending action (an emptied one becomes `superseded`). Every state change is a guarded `UPDATE … WHERE status = 'pending'`, so the browser's commit, the sweep and Undo can race without an action running twice. Status values: `pending`, `committing`, `committed`, `failed` (the endpoint refused; its answer is stored), `undone`, `superseded`. The frontend (`src/lib/roles/atsUndoWindow.ts`, BFF `src/app/api/roles/[id]/applicants/actions/**`) falls back to sending the request directly at the end of the window when the hold fails (older corporate-node, more than 500 candidates, network error); only then does closing the tab show "Leave site?".

Code: corporate-node `services/RolePendingActionService.js`, `models/RolePendingActionsV2.js`, `handlers/corporateRolePendingActionsV2Handler.js`, test `test/rolePendingActions.spec.js`; corporate-react-v2 `lib/pendingActions.ts` (`MAX_HOLD_MS`), test `tests/ats-undo-window.test.ts` (prebuild). DB-Scripts `Corporate ATS v2 Roles Integration/20261222T…__role_pending_actions_undo_window.sql` (DEV + UAT applied, PROD pending). Commits: corporate-node DEV `e0f41548` / UAT `d8daea27`; corporate-react-v2 DEV `64a72df4` (DESIGN port) + `d2688c39` + `8ba4c0a4` / UAT `35b1a98e` + `d41bd345` + `f81be59b`. The duplicate-applications primary pick is team-wide on DEV + UAT since 2026-12-22 (next section).

## Duplicate applications: AI same-person check + team primary pick (2026-12-22, DEV + UAT + PROD)

**What the recruiter sees:** unchanged from the 22 Dec DESIGN port. A row shows **"N Duplicates Found"**, and the pop-up lists every application, newest first, with **Mark as primary**. Two things changed behind that:
- **More look-alikes are grouped.** The exact rules (corporate-react-v2 `_duplicates.ts`: same email, same name + last-10 phone digits, or every non-contact answer and profile identical with ≥ 4 answers) still decide first. corporate-node `services/RoleDuplicateService.js` also picks pairs that look alike without matching exactly: the same phone under another name, the same full name (2+ words) with other contact details, or the same surname + first initial at the same institute. Blocks of more than 15 (common names) are skipped, and at most 100 pairs are asked per role per run. Each pair goes once to the gateway task **`pl/corp-duplicate-decision`** (decision modality: `gemini-decision-1` → `openai-decision-gpt-6-luna`, 15 s, 0 retries), asking "were both submitted by the same real person?". Only **≥ 0.90** joins the group (chained: A~B and B~C put all three together). Below that, the pair counts as different people: there is no "possible duplicate" state. The cost is about $0.00005 a pair.
- **The primary pick is shared by the team.** It is stored in corporate-node, not in the browser's localStorage (picks made in a browser before 12-22 are not carried over). This visit's own clicks apply at once; a reload can take up to the BFF copy's age (≤ 20 s, rarely up to 5 min) to show a pick made elsewhere.

**Wiring.** `GET /corporates/:cid/roles/v2/:roleId/applicants/duplicates` → `{ pairs: [[idA, idB]], primary: { groupKey: applicantId } }`. A read also queues the `duplicates.role` job (BullMQ roles-v2 queue, ≤ 1 per role per 5 min per process). `PUT …/applicants/duplicates/primary` takes `{ key, applicantId }`; ids are not checked against the role (display only). The BFF snapshot (`lib/roles/applicantSnapshot.ts`) reads it with the role, so the view, Select all (`selection`) and the evaluation page group the same way; an older corporate-node without the route falls back to the exact rules. BFF route `api/roles/[id]/applicants/duplicates` (GET + PUT).

**Switch:** env `ROLES_V2_DUPLICATE_AI=true` (corporate-node `.env.dev` on DEV / `.env.uat` on UAT — `auto_deploy` copies it over `.env`); the background worker must also run (`ROLES_V2_ENGINE_ENABLED`). Off = no AI calls; the stored pairs are still served.

**Primary = furthest along in the rounds; roles list counts each person once (2026-12-23, rule changed 2026-12-25; DEV + UAT; PROD pending).**
- Until the team marks one, the primary of a group is the application **furthest along**: offered beats any round, then the most rounds reached; the **earliest** application wins only a tie (e.g. one copy in round 1 and one in round 3 → the round-3 copy is primary). Rounds reached = `Applicant.stageIds.length` on the frontend = count of `corporate.stage_dispatches` not `failed` / `moved_back` / rejected-in-Applied in corporate-node. A rejected copy in a later round still beats an active one in an earlier round (round-only rule). The primary is the row shown, carries the Primary tag, and the pop-up says "The one furthest along in the rounds is primary (the first application if they are level); mark another to keep it instead." A team pick always wins. Before 12-25 the earliest was always primary; before 12-23 there was no primary and the list showed the latest.
- The Roles list "N Applied" caption and pipeline bar (corporate-node `CorporateRolesV2.pipelineCounts`, also used by the role detail summary) subtract the folded copies. `duplicateCopyIds` loads every live application of the roles (email, name + 10-digit phone from the frozen applied snapshot, offered, rounds) plus AI pairs ≥ 0.90 and team picks, and the pure `CorporateRolesV2.copiesOf` unions them into groups (union-find, so 3+-application AI chains are now covered) and keeps the pick, else the furthest-along one — the same copy the role page shows, so per-stage counts match. The copies' buckets are counted with the same FILTERs and taken off. The hover tooltip BFF (`api/roles/[id]/pipeline`) runs `collapseDuplicates` before `buildPipeline`. Example PROD OET role 99e4ed0f: 6 applications → 4 people.
- Not covered in the list count (ponytail): groups found only by the "every answer identical" rule still count twice there. Dashboard (`corporateRolesDashboardV2Handler`) totals still count every application.
- Commits: 12-23 corporate-node DEV `c5e15e86` / UAT `0f0bf2c7`, corporate-react-v2 DEV `7952c36f` / UAT `87471410`; 12-25 furthest-round rule corporate-node DEV `5b822d9a` / UAT `1041afb1`, corporate-react-v2 DEV `65a96a68` / UAT `9f7d5d20` (ship both together). Tests: corporate-node `test/duplicateCopyIds.spec.js`, `test/rolesV2.spec.js`; corporate-react-v2 `tests/applicant-duplicates.test.ts`.

**Still display-only:** hidden copies are not closed and can still be sent round invites, and dashboard KPIs and exports count every application (the Roles list count does not, since 12-23). Waiting on design (Abhimanyu): a reason line per row, and a "Not the same person" action.

DB: `corporate.applicant_duplicate_checks` (job_role_id, a_id < b_id, probability, model; one row per asked pair) and `corporate.role_duplicate_primary` (job_role_id, group_key → applicant_id, picked_by). DB-Scripts `Corporate ATS v2 Roles Integration/20261222T103049Z__applicant_duplicate_checks_and_primary.sql` (DEV + UAT + PROD applied). Gateway: task registered and granted to the corporate-node key on DEV, UAT and PROD (normal + forced-fallback calls verified). Tests: corporate-node `test/roleDuplicates.spec.js`, corporate-react-v2 `tests/applicant-duplicates.test.ts`. Commits: corporate-node DEV `49edc8f0` / UAT `9e4e85f4`; corporate-react-v2 DEV `3f6bcdf2` / UAT `f6048c2f`.

**PROD (live 2026-12-22, ~19:30 UTC):** DB script applied; task `pl/corp-duplicate-decision` added to the `pl-ai` `litellm-files` ConfigMap (backup `~/pl-v2-setup/backups/litellm-files-20261222T185852Z.yaml`) and granted to key `corporate-node-prod` (normal → `gemini-decision-1`, forced fallback → `openai-decision-gpt-6-luna`, both 200). Released from branch `hotfix/prod-dup-20261222` (fast-forwarded into `v2-release` and `release-v2.45`): corporate-node `b402e818` (= `49edc8f0` without the Undo-window routes/jobs), corporate-react-v2 `ad162f1e` = only the duplicates + **Institute + degree column** parts of the DESIGN port `64a72df4` (`_duplicates.ts`, `DuplicatesModal`, `FormDetailsModal` + `FormAnswers`, view/selection routes, evaluation page) plus `3f6bcdf2`. **Not on PROD:** the Undo window (`e0f41548`, `d2688c39`, its DB table), stage timeline, drawer decision pointers, edit-role live preview, Location tree, sticky scrollbar and the trainings course index. Vault `ROLES_V2_DUPLICATE_AI=true` in `pl-v2-svc-corporate-node` + `-worker` (backup `~/pl-v2-setup/vault-backup-20261222T193125Z-agent-corporate-node`). Cost estimate: 86 roles / ~14,000 applicants in 60 days; each pair asked once at ~$0.00005. First PROD run (Customer Support, 1,502 applicants): 100 pairs asked, 100 answered by Gemini in 10.7 s, none ≥ 0.90. Existing applications are covered: the exact rules group on every list read, and the AI check runs over the whole role on a role-page read.

## Assign Training (LMS, since 2026-11-17, DEV + UAT)

Hires whose offer is accepted (`_applyRoleStatus` SELECTED and `_offerStatus` ACCEPTED) can be given an LMS training from the bulk bar: **Assign Training (n)**, needs `assignTraining`. The LMS is **lmsv2**; the ATS only assigns, and learning, progress and certificates stay in the LMS.

- **Catalogue:** `GET /corporates/:corporateId/trainings` (BFF `GET /api/trainings`) lists **every published** lmsv2 module group ("Programmes": name, module count, total `learning_minutes`) and every published module. It is not limited to the corporate's own LMS content. Ids are `group:<uuid>` or `module:<uuid>`.
- **Assign:** `POST .../roles/v2/:roleId/applicants/training { applicantIds (1-500), trainingId }`. The training is re-checked against the catalogue; hires without an accepted offer, without an email, or who already have that training are skipped with the reason. One training per hire: a new pick replaces the old one, and the LMS removes the old access.
- **Delivery:** each assignment is a row in `corporate.training_assignments` (`queued` -> `assigned` | `failed`), delivered by the roles v2 worker job `training.enroll` (5 attempts, exponential backoff from 30 s; on an env with the engine off it is sent in-process, one attempt). An LMS 4xx is final at once. The row shows "Training: <name>", "sending to the LMS" while queued, and "Not delivered · Retry" (risk colour, error in the tooltip) when failed. Retry: `POST .../applicants/training/retry { applicantIds }`. Activity log: `training.assigned`.
- **LMS side** (lmsv2 edge function `ats-training`, routes `/catalogue` and `/enroll`): server to server only, gateway anon key plus header `x-ats-key` compared with the function secret `ATS_SHARED_KEY`. `/enroll` finds the learner by email or creates a `students` row (`metadata.source = 'ats'`) under the corporate's LMS entity, then grants a group (`module_group_assignments`, scope `student`) or a module (`user_module_access`, or `pending_module_access` until first sign-in). It is idempotent. New learners get the LMS welcome email and sign in with their email and a one-time code; the first sign-in creates their login and releases held module access.
- **Corporate <-> LMS entity:** `corporate.corporates.lms_institute_id`. If it's empty, the LMS matches a `corporate` institute by exact name (case-insensitive) or creates one (`notes` "Created from the PluginLive ATS"), and the ATS stores the id. Two LMS corporates with the same name answer 409; set `lms_institute_id` by hand then.
- **Env (corporate-node):** `LMS_ATS_URL` (`http://172.17.0.1:8240/functions/v1/ats-training` on DEV and UAT, the lmsv2 gateway's bridge port), `LMS_ATS_ANON_KEY` (lmsv2 anon key), `LMS_ATS_KEY` (= lmsv2 `ATS_SHARED_KEY`). Missing values fail loudly ("Couldn't load trainings"). The secret is read when the edge-runtime container is created: after changing it run `docker compose up -d --no-deps functions` in `~/lmsv2-sb`, not a restart.
- **Picker rules (2026-11-18):** a training every selected hire already has (delivered or queued) is shown but disabled ("Already assigned"); one only some of them have says how many will be skipped. The server skips them too, so nothing is assigned twice.
- **Offer state (2026-11-18):** the role page treats a hire as accepted when the application says so (`Offer accepted` recorded from the Applicants tab), even if the final round's dispatch still reads `offer_sent`; `/applicants/offers` updates the application only, not the final-round dispatch (open).
- **Trainings page (2026-12-02, DEV + UAT):** assigned trainings, learner progress, reports, direct invites (sheet upload) and reminders live on the corporate v2 **Trainings** page — see `ATS/Corporate/trainings-v2.md`. Since then `/enroll` records `user_module_access.granted_by = students.id`; before, a second course for an already-signed-in learner was hidden in their LMS as "self-granted".
- **DB:** DB-Scripts `ATS LMS Training Assignment/20261117T064737Z__ats_lms_training_assignments.sql` (DEV + UAT applied, PROD pending). Apply it before corporate-node: the applicants list joins `training_assignments`.

## Apply form colleges

`GET /public/roles/v2/:roleId/apply/colleges?search=&limit=` searches active colleges by name or city (2+ characters, 25 results, 300 per minute per IP). It returns id, name and city, never contacts. The College field lists invited colleges first, then the search, and removes duplicate master rows by name and city. Submit accepts any active college and stores it by name, like Others. Off-campus roles show no College field, because the answer was never saved (`collegeSearch` on the apply response). Every CV upload is an autofill call, limited to 60 per 10 minutes per IP.

Invites carry `tier` (the company's own tier first), and applicants carry `assessmentTitle` for their current stage.

## Normalized data on applicants

**PROD snapshot fill (2026-12-14).** Existing students who applied while `APPLIED_SNAPSHOT_PAYLOAD_CAPTURE` was off on PROD had their old, empty profile frozen, so the drawer showed the raw answers (`be`, `cse`). The flag has been ON on PROD since 2026-12-14 06:09Z. A one-off fill-blanks-only update filled 19 frozen current courses (degree + department from `candidate_job_details`, education level set to the degree's type) and 9 frozen campuses. Text a student had entered was never overwritten (6 skipped), and one junk degree master was excluded. Kit and undo (`revert.sql`, CSV of the old rows): `~/scripts/snapshot_fill_20261214` on DEV and on the PROD app server.

The candidate drawer's Candidate details and the Export Sheet show normalized values, not what the candidate typed. `RoleApplicantsV2.withNormalizedAnswers` overlays the form answers (`helpers/normalizedAnswers.js`): college, degree and department for UG, PG, Diploma and ITI come from the current course and education rows, Select Your College from the campus, current and permanent address city and state from the frozen personal profile (`role_application_personal_profile.corr_*` / `perm_*`, since 2026-11-17), and education city and state from `response_data`, then from the course / education rows' own `city` / `state` (the matched spelling: `response_data` keeps the pre-match one, e.g. `coimnatore`), and UG / PG / Diploma marks from `average_marks` / `marks` as a percentage (a CGPA 8.9 shows 89; since 2026-11-30, corporate-node DEV `d17e967f`, UAT `cc8af5ed`). For an existing student the frozen `response_data` is their old profile (payload capture keeps scalar columns only), while the personal profile is overlaid from this application, so it carries the normalized city (e.g. `chnai` → Chennai). A blank work end date whose start date is answered shows as **Currently working** in the drawer (`formOf`), matching how normalization reads it. A blank answer stays blank, nothing normalized leaves the form answer, and custom questions are never changed.

Experience reads `work_experience`, then the stated `total_experience` when that is 0. `work_experience` is derived from the resume, and a role with no end date yields 0, so the card, export and experience filter use the stated figure.

form-data-normalization matches each `education_<level>_city` through the city matcher without the candidate's pincode, which would steer a college's city (`_match_education_cities`). Arrears fall back to the form's own column (`PG - No. of Current Arrears/Backlogs`) when the LLM leaves a level out. Both apply to new applications only; rows ingested earlier keep their stored values.

The fix lives in the worker, and `auto_deploy.sh form-data-normalization` only replaces the API container. Recreate `datanormalization-worker` and `-cron` on the new image too.

## Role assessments stay on the role

A stage's assessment name ends in ` · <first 8 of the stage id>` (`assessmentNameFor`); dispatch finds the assessment by that name, so it stays stored. The Assessment performance tab hides it (`withoutStageId`). Anything else that reads the stored name still shows it.

Add candidates (role page drawer, Quick Evaluation) accepts sheets, CVs and manual entry. A sheet is read by admin-node `parseCandidateSheet` for the count only; accepted headers are `SHEET_COLUMN_ALIASES` in `app/helpers/candidateSheetRows.js` and match exactly (`Email Ids` is on the list, `Secondary Email` is not). All rows (sheet, CV, manual) are listed and editable (since 2026-12-08, see Sprint 44 batch 2). The Assessment page drawer still lists sheet rows.

Since 2026-12-08 (Sprint 44 QA, corporate-react-v2 DEV `d4575654`/`c91b6f43`, UAT `2e77b74d`/`0b382705`):
- The skipped notice ("N without an email address skipped.") lists each skipped row: `Row N: <name or email> · <reason>` (missing/invalid or duplicate email), from `useAddCandidates().skippedRows`.
- Quick Evaluation **Summary** names every candidate, sheet rows included (first 8, then "+ N more").
- The **Evaluation set up** dialog says "set up for N candidates" from what the import accepted (`created + duplicates`, handed off as `roles.arrival.candidates`); the role's own `applicants` count stays 0 until enrichment finishes, so it uses the larger of the two.
- **Review assessment** drawer: what a form fills in on open (the fixed Communication & Language parameter missing from an AI-suggested AI Interview) is part of the baseline, so an untouched stage no longer shows "1 Unsaved Change" or the discard prompt (`StageConfigDrawer` `opened` ref).

On save the original file goes through `/bulk-upload/inspect` then `/commit` (`addRoleCandidates`), on the mapper's proposed mapping with no review step; a tab with no email mapping is skipped, and a workbook with none is refused. CV and manual rows go first, as a small built workbook, so someone in both keeps the CV. A CSV is converted to a workbook in `inspectUpload`. A row already on the role counts as a duplicate, so a retry is safe.

Mapped columns reach normalization. Unmapped columns are stored in `job_role_response.response` but are not written to the role's Google Sheet (`buildSheetRow` keeps only the sheet's headers), so normalization never sees them.

Assessments a role floats for itself (evaluation stages, Quick Evaluation) stay off every assessment surface: the Assessments list, candidate-wise list, dashboard KPIs and Active Assessments, week rail, Schedule and financial-year counts. One rule covers them: `NOT_ROLE_EVALUATION` in `helpers/corporateAssessmentSql.js`. The Usage quota in the header still counts them. DEV + UAT (2026-11-04).

## Sign-in lands on v2

Corporate users land on `/v2/signin#token=` and then `/v2/dashboard`, on DEV and UAT since 2026-11-04.

- `CORPORATE_LOGIN_V2="true"` in user-management-node `.env.dev` / `.env.uat` drives password, Google and account-selector sign-ins (`utils.getLoginUrl`). PROD: not set, so corporate logins still open v1.
- An admin Checkin (`/user/portal/signin`, journey CORPORATE) always returns the v2 link, with or without the flag.
- The v2 menu has no links back to v1, so v1-only screens such as the Interviewer dashboard are reachable by direct URL only. v2 ignores the multi-account token (`mat`).
- Rollback: remove the flag from the env file and redeploy user-management-node.
- `/user/portal/signin` (check-in and check-out) needs the caller's JWT and only re-scopes their own internal account (`helpers/portalCaller.js`), on DEV and UAT since 2026-11-04. It is not `isPrivate` on purpose: check-out signs out first and then calls it with that token, so a token signed out in the last 2 minutes is still accepted. PROD code does not have this check yet.

## Permissions

24 Application Tracking actions in `app/helpers/corporatePermissions.js` (same list as the frontend `ActionKey`). Routes declare `can: "<action>"`; `helpers/requireAction.js` answers 403 and caches a user's access for 30 s. `GET .../users/v2/me/access` returns `knownActions`, which turns frontend enforcement on.

`shareRoleLink` and `editInviteEmail` only hide buttons. `assignTraining` guards the training catalogue, Assign Training and Retry (see below).

**Order matters:** run `scripts/sql/backfill-application-tracking-permissions.sql` before the corporate-node deploy, or saved users lose Roles access. A missing key means off.

## Company Feature Access

`corporate.corporates."accessLevel"` (admin Feature Access, ATS and ASSMT. columns: 0 neither, 1 ATS, 2 Assessment, 3 both) limits v2 for everyone in the company, Admins and PluginLive check-ins included. `CorporateUserAccessService.getMyAccess` removes the off module's actions from `permissions` (`limitToCompanyModules`) and returns `modules: { ats, assessment }`, so `can:` route guards refuse them too. User Management actions are never removed.

- Sidebar: Roles needs `modules.ats`; Dashboard and Assessments need `viewAssessmentDetails`.
- Landing: `/roles` without ATS goes to the dashboard gate. That sends an ATS-only company to Roles, a company with neither to Manage Users (or "no access" without User Management).
- A change takes up to about 90 s: 60 s `FeatureAccessService` cache plus the 30 s `requireAction` cache. The browser reads it on page load.
- The roles list API has no check of its own; only the page is gated.
- Create role **Only Evaluation** (Quick Evaluation) path shows for `manageEvaluation` **or** `createAssessment` (`roles/new/page.tsx` `canQuickEvaluate`). Before 2026-12-17 it needed `createAssessment`, so an ATS-only company (Assessment off) lost the path and its resume screening. Assessment stage types the company lacks show disabled ("Not in your plan" / "Not subscribed") in the stage card, so only Screening and human rounds can be used. corporate-react-v2 DEV a6d4558d, UAT e81faf12; PROD pending.

## Env (corporate-node)

`ROLES_V2_ENGINE_ENABLED`, `ROLES_V2_REMINDERS_ENABLED`, `ROLES_V2_INTERNAL_TOKEN` (equals student-node `CORPORATE_ATS_TOKEN`), `OCI_*` (same private bucket as student-node), `NORMALIZATION_API_URL` (use the docker bridge IP, not localhost), `NORMALIZATION_API_KEY`, `LITELLM_PROXY_URL`, `LITELLM_VIRTUAL_KEY`, `CORPORATE_V2_APPLY_BASE_URL`, `MSGPACKR_NATIVE_ACCELERATION_DISABLED=true`. student-node `CORPORATE_ATS_URL` must point at corporate-node.

UAT values: engine on, reminders off, bucket `pl-uat-assessment`, `CORPORATE_ATS_URL=http://172.17.0.1:8080`. UAT mail goes through real SES, so floating a role really emails campus contacts.

## Gateway tasks

`pl/corp-workflow-design`, `pl/corp-stage-prefill`, `pl/corp-ats-search`, `pl/corp-answer-facts-design`, `pl/corp-answer-facts-tag`, `pl/corp-assessment-paper`, `pl/corp-interview-guidance`, `pl/corp-apply-autofill`, `pl/corp-resume-contact`, `pl/corporate-jd-generation`. Service key alias `corporate-node`.

## Database

DB-Scripts folder `Corporate ATS v2 Roles Integration` (DEV + UAT applied; PROD pending). Latest: `role_pending_actions` (Undo window, 2026-12-22).

## UAT vs Development differences

- `corporate-node` UAT carries the Roles commits by cherry-pick; the branches stay diverged. `index.js` needs `efc21261` (`BACKGROUND_JOBS`): the Roles worker block reads `runsBackgroundJobs`.
- `corporate-react-v2` UAT is a merge of Development (design system, ui 0.2.6, wizard 0.1.2-bugfix.27), so the old `-uat` wizard line ended there. UAT keeps the revert of `ffba377`: the Assessments list has no scoped search or status tabs.
- The UAT-only rule hiding ATS from assessment-only corporates (`hasAtsAccess`) went with the Back to ATS bridge, and Roles has no access-level gate: assessment-only corporates see Roles in the sidebar.
- Design catalogue labels (`empty_states`, `negative_actions`) drop the `.dev.` host on UAT, because the UAT deploy refuses a bundle containing `dev.pluginlive.com`.
- Held `[attempt-integrity]` commits in admin-node and institute-node were not moved by this release.

## Known limits

12th and Certifications eligibility labels return 422. Applicant matching ignores qualifications and age (lives in normalization). The apply form skips captcha while `ROLES_V2_CAPTCHA_SECRET` is unset.

## Testing the form by script

The file part name must be the normalized label (`upload cv pdf`). Any other name is ignored silently, the application still returns 200, and the CV answer is stored as null.

- Complete AI Interview stages open built (since 2026-11-13): the stage prefill does what the five-step form's Generate does — role parameters from admin-node `suggest-parameters` (max 7), Communication & Language first at 20 with the rest sharing 100, one flow row per parameter (Introduction voice, then subjective, 2 questions each), `maxQuestions` and `interviewDuration` from the flow (`prefillCompleteAiInterview` in `stageConfigService.js`). A flow or parameters already set are kept. Complete AI Interview is offered only to companies subscribed to `AI_Interview_v2`; Multiple Assessments sends since 2026-11-13 (see below).


## Multiple Assessments rounds (since 2026-11-13)

A `multiple` stage holds its parts in `config.assessments[]` (`{ stageType, settings }`). **Since 2026-11-13 (DEV + UAT) the round floats ONE admin-node Mix & Match group**: the first dispatch calls `POST /assessment/assignMixMatchAssessment` (inside the create lock), which creates `assessment.mix_match_groups` + one `assessment_corporate_map` per part tagged `mix_match_group_id`; the stage records the group and per-part map ids in `config.mixMatch`. Later joiners are added to the group (`addStudentsToAssessment` with the group id), so each candidate gets **one invite / one link** for all parts. Resend, move-back retake, reopen and the reminder sweep go through the group too (one mail per candidate; `rounds.stageInviteIdsOf` = group id, else each map); deadline extension and access close/reopen stay per part map. An edited setup gives later joiners a new group. Rounds dispatched per part before this keep working per part (UAT role `6f076f3c`, stage `8e4c20be`). Gap: a Role_Based part is floated without its locked paper (admin-node's group path only takes queued parts), so admin-node generates the paper from the same role/skills — the recruiter's preview is not what candidates sit (`ponytail:` in `dispatch.js`; fix = admin-node background Role_Based path accepting `generatedQuestions`). Before 2026-11-13 each part was its own assessment with its own invite.

Each dispatch row has `assessment_type = 'Multiple'`, `external_ref.parts = [{ mapId, assessmentType, name }]` (`assessmentCorporateMapId` = the first part) and `external_ref.mixMatchGroupId`. `scores.loadRoundResults` reads every part (`DISPATCH_MAPS`) and `combineParts` gives the round: COMPLETED, scored with the average of its scored parts, only when every part is completed and released (a Behaviour part counts as released with its level and is left out of the average — since 2026-11-18); otherwise INPROGRESS once any part is started or done, DROPOUT if one was dropped, else PENDING. The applicants API passes each part's standing as `results[].parts`; the Applicants table's Performance expand splits a Mix & Match round into one column per part (score or status), the collapsed cell keeps the round average (`_performance.ts`). Auto-Pilot decides on the combined result. Move back (resend), moving on (close), reopen, role close/reopen and reminders act on every part (`stageMapIdsOf`); the candidate drawer's timeline Download report (since 2026-11-18) fetches every finished part (`?part=n`, from applicant detail `rounds[].parts`) and saves one `<stage>-reports.zip` — a single assessment still saves as its PDF (corporate-node DEV e8b249ee / UAT 553a533b; corporate-react-v2 DEV 38c936b / UAT c317e56; helpers `roles/[id]/_reportFiles.ts`, shared with the bulk download). Bulk **Report Download** on the Candidates table (since 2026-11-18) downloads one file per finished part: `GET …/applicants/:applicantId/rounds/:stageId/report?part=<n>` (1-based `results[].parts[].partNo`, the dispatch's `external_ref.parts` order) serves that one part; without `part` it behaves as before. Files are named `<candidate>-<stage>-<part type>-report.pdf` (Custom = .xlsx). Since 2026-12-17 (DEV + UAT, PROD pending) the bulk download no longer fetches files one by one in the browser (that took ~10 s per PDF, minutes for a cohort): it queues admin-node's bulk report job, the Assessments page's mechanism — live progress panel, zip downloads if the recruiter waits, otherwise it is emailed (see `assessment-dashboard.md` → *Several floats in one export — the ATS*). The candidate drawer's single-candidate download still fetches directly. Setup Now needs each part complete (`stageConfigIssues`) and every part's type subscribed. The type shows in the builder when the company has 2+ subscribed assessment types.


## One assessment per round, resends on the current setup (since 2026-11-13)

- **Create race:** inside the create lock, dispatch re-reads the stage's recorded assessment (`roundsRepository.getStageMapId`) before `findMapId` (which skips maps a stage owns) or creating one; a request that didn't get the lock waits on the stage record. Before this, two concurrent dispatches could create two assessments for one round (UAT role `b51b06a0`: 106 + 105 candidates on two Aptitude maps). Those rows are not repaired: everything below reads the candidate's own assessment.
- **The candidate's own assessment:** applicant detail `rounds[].assessmentIds` and the round report download use the dispatch row's `external_ref` (parts, else `assessmentCorporateMapId`), the stage's only as fallback.
- **Setup fingerprint:** when a stage's assessment is created, the stage records `config.assessmentFingerprint` (hash of `settingsFromConfig`); dispatch rows carry it too. After an edit, later joiners get a new assessment built from the current setup, named `… · <fingerprint 8>`.
- **Resend** (`POST …/roles/v2/:roleId/applicants/resend { applicantIds }`, `remindCandidates`; BFF `/api/roles/:id/applicants/resend`): a candidate whose row was built from the current setup is resent their own assessment (attempt reset); one whose setup changed or was never recorded gets the new assessment (created once per round), their row moves to it and the old link is closed. A Multiple Assessments round resends through its Mix & Match group (one mail); older per-part rounds resend each part. A role without a workflow answers 409 and the BFF resends directly as before. A candidate whose current-round invite **failed** (`status = 'failed'`, e.g. the question set wasn't ready) is dispatched afresh through `dispatchToStage` (added to the assessment, row set to `sent`, invite mailed) instead of being reported as "skipped"; if it fails again the reason is shown in the message (since 2026-11-19: corporate-node DEV 0f6db60e / UAT 835e94f0; PROD release-v1.43 still skips them).
- **Candidate UI:** admin-node `getInviteTokenPayload.isRoleEvaluation` also matches an assessment a dispatch row was sent (own map or Multiple part), so those invites open the v2 candidate journey.
- **Review assessment drawer:** Multiple Assessments has an editor (parts list, Add assessment pre-built via stage-prefill, each part edited with its own type's form; role-based papers generated on Apply). Module Select menus (`ul.pl-assessment-overlay.sf-panel`) open above drawers.
- **Role-based stage Seniority (2026-12-09, DEV + UAT; PROD pending):** the dropdown offers the engine's five levels — Fresher, Junior, Mid, Senior, Lead (`ROLE_BASED_SENIORITIES` in `corporate-node/app/services/evaluation/workflowSettings.js`; options come from the API, no frontend change). It used to offer only fresher / intermediate / senior, so Junior and Lead were unreachable. Stages saved as `intermediate` are read as `mid` (`LEGACY_ROLE_BASED_SENIORITIES`) — the same level the engine already built them at, so no data migration. The AI prefill picks by experience: 0-1 yrs fresher, 1-2 junior, 2-5 mid, 5+ senior, 7+ leading a team lead. Changing the level does not touch an already generated paper — regenerate it. Commits: corporate-node `04c312f9` (Development), `d806da47` (UAT, cherry-picked alone).

## Candidate drawer: a Multiple Assessments round is one assessment (2026-12-16, DEV + UAT, PROD pending)

Candidate drawer → **Assessment performance**: a Multiple Assessments round is ONE accordion (round name, "N assessments", the round's combined score and status), with each of its assessments as a sub-section inside it, named by its type (Communication, Aptitude, Role Based, Behavioural…), each with its own score, status and report tabs; one sub-section open at a time. The whole-assessment proctoring grade sits inside the round. Before, each part was its own top-level accordion, all titled "<role> — <round>". Single-assessment rounds are unchanged. Frontend only: `rounds[].assessmentIds` (part order) + `rounds[].parts[]` (type per `partNo`) were already sent. Grouping in `roles/[id]/_components/evaluation/assessmentRounds.ts` (test `tests/drawer-round-groups.test.ts`, in prebuild). corporate-react-v2 DEV `9643e669`, UAT `350d4608`. Since 2026-12-16 (corporate-react-v2 DEV `ff8c16ab` + `a3de65bf` / UAT `9a16a4a0` + `b3c2acf2`, frontend only) the round opens as the Mix N Match report: Overview, one tab per assessment type and Proctoring; finished parts show while another part is still scoring, and a part that fails to load doesn't blank the round. The wizard's optional End date and Application deadline no longer have a clear (✕) action (UAT `d42fa3fe`).

## Score filter: one slider per assessment in a Multiple Assessments stage (2026-12-16, DEV + UAT, PROD pending)

Role → All Candidates → Filters → Score. A normal assessment stage keeps one slider (id = stage id). A **Multiple Assessments** stage has no slider of its own; each assessment inside it gets one ("Communication score", "Aptitude score"; the stage name is added when two share a type), id `stageId:index`, filtering on that part's own score (`results[].parts[]`). Behavioural (stage or part) has no slider: it gives a level. An unfinished part has no score, so a range on it excludes the candidate. **Avg. Performance Score** still averages stage scores only. The server-side candidate list applies the same rule (shared `roleFilters.ts` → `matchesView`). Frontend only, no API change: corporate-node already sends `parts[]` with `partNo` (1-based, the stage's `config.assessments` order, `evaluation/scores.combineParts`). A part the candidate has no assignment row for is left out of `parts[]`, so the frontend matches parts on `partNo`, not position (`_performance.ts` `partAt`; the expanded assessment columns use it too). A filter saved against the old single stage slider still applies on the stage's combined score but has no slider; clear it from its chip. corporate-react-v2 DEV `9e84fbd3` + `6a11c00c`, UAT `de052952`.

## Candidate drawer overview card: no resume screening bar (2026-12-23, DEV + UAT, PROD pending)

The drawer's dark overview card (`CandidateDrawer.tsx` `OverviewCard`) shows one bar per round **after** screening on the right; the resume screening round has no bar, since its result is already the "Match score N%" tag under Avg. Performance Score. "N rounds after screening" counts those rounds only (was counting the screening round too). The Outcome summary sentence ("Screened at 60%…") is unchanged. corporate-react-v2 DEV `3c87dea1` / UAT `162177f1`.

Note on PG "Specialisation" showing e.g. "Chartered accountant" with PG College/Degree/Department N/A: that is the candidate's own form answer (PROD Credit Analyst role 1facd0bf, Aman Mantri typed CA into "PG – Specialisation"); the drawer shows it as given. CA/CS/CFA are not PG degrees and forms have no professional-qualification field yet.

## Candidates list Institute filter (since 2026-11-13)

Each applicant carries `instituteLocation` ("City, State") from `institute.institutes_campuses.city/state` of their campus. A candidate who typed their college (no campus id) gets it from the campus master by name (`RoleApplicantsV2.fillLocationsByName`, indexed name lookup) only when every campus with that name has one location; an ambiguous name (e.g. "Thiagarajar School of Management" in Chennai and Madurai) stays blank rather than guessed. The Institute filter shows the location under each name and its search matches any part of the name or the city/state ("garajar", "madurai", "sikkim"), plus short forms. Wrong cities in the campus master (e.g. IIM Bangalore → "Chennai, karnataka" on DEV) show as stored — a data fix, not code. DEV + UAT.

## Which college the Institute column and the drawer's UG/PG "College Name" show (2026-12-23)

`RoleApplicantsV2.baseCte` → `institute`, in this order:
1. the campus picked on **this application** (`job_role_student_map.institute_campus_id`);
2. this application's own education row at its course level (`role_application_education_profile` at `role_application_current_course.education_level`), **only when that level differs from the account's course** (`student.current_course`, one row per student). If that row names the same college as the account campus (same `institution_id` or same name), the master name is kept;
3. the account campus (`ic.campus_name`, then `students.institute_campus_name`), then the highest college row, then the college typed on the form (unchanged).

Why: the account campus is set once, from the account's first course. PROD 2026-12-23 (corp care, Investment Associate – Private Credit): a June form asked "PG Degree (MBA/ PGDM/ CA/ CFA)", so the account got campus **CFA Institute** (a PROD campus row) + course PG "CFA Level II Candidate". His December B.Com application then showed "CFA Institute" as Institute and as UG College Name (`helpers/normalizedAnswers.normalizedValues` puts `current.college` on the current level). The form, CV parse and FDN normalization of that application were all correct.

PROD read-only check: the rule changes 1 of 16,166 applicants that have an account campus; the 126 where the account campus and the typed same-level college differ only by spelling (e.g. "Annie Besant Women's College" vs "Annie Besant College for Women") keep the master name. A name-similarity rule was rejected (CFA Institute vs IITM scores 0.71). Same speed (12k role ~200 ms).

corporate-node DEV `e889c9bc` (deployed with `auto_deploy.sh`; the Development CI run did not start), UAT `20e75a55` (cherry-pick); PROD pending. UAT end-to-end 2026-12-23 (test applicant `prabha+ugpg1223@pluginlive.com`): with the frozen copy linked to another college by id (PROD's state), old code showed that college, new code shows the UG college. On UAT a typed account college with no campus id already fell through to the right answer.

PROD data repair for the reported candidate (account campus → IITM, account course → UG B.Com (Honours), and that application's `role_application_student` copy); undo tables `student.revert_20261223_ujjwal_*`. Fixing the account alone does not change the drawer: each application reads its frozen `role_application_student` copy.

**Still open (not fixed by this change):** account campus and course are still created from the first form's highest level, so a CA/CFA answer in a PG question becomes a PG degree ("cfa level 2" degree row) and a college ("CFA Institute"); later applications never update the account. Talent Search therefore indexes "CFA Institute" as a college and takes batch year / marks from the account course (blank for this case); CV skills and CV work experience of an existing student are not added; colleges are matched by stored name, so "&" vs "and" spellings miss.

## Evaluation step keeps a draft's edits (since 2026-11-13)

In Create role, the evaluation builder autosaves a **draft** process 1.5 s after an edit (`useWorkflow.autosave`: PUT `/workflow` with `autosave: true`; new stages take the ids the server returns, so later saves update them). Going back to the JD and returning reopens the recruiter's process; the AI tailored design only auto-applies over the untouched seeded placeholder. corporate-node records no `workflow.saved` activity event for an autosaved draft. Edits made while the first AI design is still building are not saved until it settles. Also: the Applicants tab requests `/final-round` only for a live workflow (no more 400s), and `public/data/skills.json` is shipped again (was a 404). DEV + UAT.


## Feature Access subscribed types vs live rows (2026-11-13)

What a company can use is the live `assessment.subscribed_corporates` rows (Roles stage types, admin Create Assessment). The admin Feature Access screen used to pre-tick from the copied `corporates."subscriptionType"` list, which drifts (UAT Client Demo Corporate `94ced481`: list = AI_Interview only, rows = Aptitude, AI_Interview, Behavior, Custom_Assessment), so admins thought types were unsubscribed while Roles offered them. admin-react (DEV f4110541, UAT 8ea516a3) now also ticks every type that has a live row (once per entity) and clears ticks when another entity is picked; untick + save deletes the row as before.

## Institute filter one option per college + N/A answers (2026-12-14)

- Candidates Institute filter groups institute names ignoring case and spaces (`roleFilters.ts` `instituteKey`): "Demo College" and "demo college" are one option; saved filters with the raw name still match.
- N/A: an answer that is missing, blank, or typed `na`, `n/a`, `n.a.`, `nil`, `nill`, `null` or `-` reads **N/A** (corporate-node `helpers/notAvailable.js`; corporate-react-v2 `candidateProfile.ts` `isNotAvailable`, keep the two in step). Applicant drawer (`formOf`): such answers show N/A instead of being dropped, and role form questions (`application_form_template`, non-upload) the candidate has no answer for at all (bulk upload / CV import without that column, e.g. Aadhaar) are listed as N/A; the ID card shows N/A (was "Not provided") and ignores N/A answers. Export: every role form question gets a column even if nobody answered it; empty / na-like answer cells, an empty file column and an empty Phone read N/A.
- corporate-node DEV 1df113bf / UAT d6021a4c; corporate-react-v2 DEV 891192a5 / UAT a9d815f4; PROD pending.

## Campus invite emails and Add new institute (2026-11-13)

- *(Superseded 2026-11-27 — invites now go out from the recruiter's own Gmail; see "Campus invite emails go out from the recruiter's own Gmail".)* Previously: Publish / Manage institutes invite / remind mails (`helpers/roleInviteEmail.js`) went out as the signed-in recruiter: From name `<First Last> (<Company>)`, Reply-To the recruiter's email (`inviteSender`, user from `getAuditContext().actorId` → user-management `GET /user/:id`). The From **address** stays the verified sender (`mandate@pluginlive.com`) so DMARC passes. Chain: corporate-node → user-management `/notification/bulkEmail` (`fromName`, `replyTo`, schema max 120 / email) → Mail-Server `send-email` `fromName` (`_sender_name`: CR/LF stripped, 120 chars, default `MAIL_SENDER_NAME`). Lookup failure falls back to the default sender. UAT's mailer builds from `~/mail-server` (lowercase checkout, not pulled by `auto_deploy.sh mail-server` — `git pull` it first); DEV runs `mail.service` from `~/Mail-Server`.
- Add new institute (`POST …/institutes/new`): city and contact phone are optional (a given phone must match `PHONE_RE`); institute-node accepts empty strings.
- Add new institute creates the college **active** (`institute.institutes.status = 1`; was 0 = shown "InActive" in admin) via institute-node `/institutes/crud/studentcollege` (since 2026-12-14). That route reuses an existing college with the same name (case-insensitive) + city as-is, so an existing inactive one stays inactive. corporate-node DEV 1df113bf / UAT d6021a4c; PROD pending.

## Placement contacts and application deadline (2026-12-16, DEV + UAT, PROD pending)

Backend for the 15 Dec DESIGN port (changelog `2026-12-15-design-port-contacts-match-score-apply-by`). corporate-node DEV `634eb520`, UAT `b83a3d02`; corporate-react-v2 DEV `696ae240`, UAT `1636d21c` (UAT also took the frontend chain it builds on: DESIGN port 1b008a66, invite From picker, Add-institutes scrollbar fix, DESIGN port 6eec95ae). DB script `Corporate ATS v2 Roles Integration/20261216T054005Z__placement_contact_position_and_application_deadline.sql` (DEV + UAT applied, PROD pending; **run it before the code**). Ship corporate-node and corporate-react-v2 together.

**Several placement contacts per campus.** A corporate keeps an ordered list per campus in `corporate.campus_placement_contacts` (`position`, 0 = primary; unique per corporate + campus + lower(email)).
- `POST /corporates/:cid/institutes/v2/:campusId/contacts` body `{ contacts: [{ name, email, phone?, code? }] }` (max 20) **replaces** that corporate's list for the campus in order; `[]` clears it. The legacy body `{ name, email, phone?, code? }` still adds one contact. A PluginLive user's primary also fills the campus master contact where it has none (unchanged rule).
- **Email stays required** on every contact (product decision 2026-12-16): invites and reminders are mailed. Phone: +91 = 10 digits, other codes 6–14.
- `POST …/roles/v2/:id/institutes/new` takes `state` and `contacts[]` (first = primary, at least one; legacy `contactPerson/contactEmail/contactPhone` still accepted). Every contact is stored, added to any list the corporate already keeps for a matched existing college, and sent to institute-node as `pocDetails` (primary `isPrimary: true`).
- Invite rows (`GET …/institutes`, `RoleInstitutesV2.toInvite`) and the directory search (`GET /corporates/:cid/institutes/v2`) return `contacts[]`. **The corporate's own list is authoritative once it has a row** (since 2026-12-16, corporate-node DEV `5238b1d5` / UAT `be60f863`): `helpers/placementContacts.mergeContacts` returns only that list; with no own list it falls back to the v1 POCs, then the campus's registered contact. Before, the own list was merged with the v1 POCs, so an edited contact showed next to (and was mailed with) the old one. Invite rows also send `contactPhone` (primary) and `state`. The directory now counts the corporate's own contacts, so those campuses no longer show "Contact missing".
- Frontend: the role wizard and Manage Invites save every row; the wizard re-saves only the institutes whose contacts changed; the Selected list shows the directory's contacts with "+N more" (read-only when they came from the directory).
- Invite recipients follow the same rule (`roleInviteEmail.recipientsOf`): a campus with an own list is mailed only those addresses; without one, v1 POCs (`corporate_institute_details.poc_details`) and the campus contact as before. Saving an edited contact in the wizard therefore replaces the old address on screen and in invites / reminders.
- **Suggested colleges carry every contact**: `matched-institutes` (`workflowLookups.matchedInstitutes`) returns `contacts[]` per college (same merge), and the wizard's Edit on an AI Suggested college opens with all of them (corporate-react-v2 DEV `7d1fd5fc` / UAT `7f38cf80`). Before, Edit pre-filled one contact and the replace-save deleted the others.
- Wizard Selected list (Abhimanyu, corporate-react-v2 DEV `65558753` + `a38a5712` / UAT `2849aeb3` + `871e26ab`): every selected institute shows its on-file contact and has Edit, and a pick keeps its contact after the search text changes.

**Application deadline, separate from the end date.** `corporate.job_roles.application_deadline` (IST wall clock, end of day). NULL = applications close with `end_date`; a deadline on the end date's own day is stored as NULL, so it keeps following later end-date changes.
- Applications close on `COALESCE(application_deadline, end_date)` (`rolesV2.APPLY_BY_SQL`): `/v2/apply` (`RoleIntakeV2.hasEnded` → closedReason `ended`), role status `application_closed`, dashboard "closing soon" and `closesOn` in the roles list / dashboard. The role stays live (status, evaluation, moves) until its end date; a role with no end date never closes by date. The Roles table **validity** filter still reads `end_date`.
- Create / PUT accept `applicationDeadline` ("yyyy-mm-dd", "" or null); Manage role PATCH accepts it in `changes`. Rules: not in the past, not before the start, not after the end ("The deadline can't be …"). In Manage role a saved deadline that has since passed doesn't block other edits; changing it doesn't spend the role's one edit (same lock as the end date). `setup.applicationDeadline` is "" when it follows the end date; it is also in the public apply page's setup.
- The Screening stage's "Application deadline" (`workflowService.screeningDeadlineOf` → `RoleWriteService.setApplicationDeadline`) now writes `application_deadline` and **no longer moves the end date**; a day after the role's end date is refused (422). Role edits mirror the apply-by day back into the Screening stage config.
- Tally roles: forms close on the apply-by date. Reopen clears a deadline that has already passed (a future one stays). Duplicate copies it.

## Saved lists "From your previous roles" + Manage Invites Export Sheet (since 2026-12-17, DEV + UAT; PROD pending)

Backend for Abhimanyu's DESIGN ports (corporate-react-v2 DEV `a9497659` + `c4774f5f`, UAT `9554864c` + `4ebd44d6`).

- **Role wizard › Invitations › Saved lists** has two groups: *Your saved lists* (unchanged, `/api/institute-lists`) and **From your previous roles**: up to 10 of the company's most recently floated roles, each "N institutes · Floated <date>"; picking one adds that role's invited institutes via `applyInstituteList` (Suggested vs Other colleges split as usual). Loaded on the first open of the menu, then kept until reload; states "Loading your previous roles…", "No institutes invited on your previous roles yet.", "Couldn't load your previous roles. Try again".
- Data comes from one call: `GET /corporates/:cid/roles/v2/recent-institutes?limit=10` (BFF `GET /api/roles/recent-institutes`; corporate-node DEV `29314805` / UAT `acfe56ac`, corporate-react-v2 DEV `c07b2379` / UAT `655aa52c`) → `{ roles: [{ id, title, floatedOn, institutes: [{ campusId, name }] }] }`. One SQL (`RoleInstitutesV2.listRecentRoleInvites`): non-draft (`status <> 0`), not deleted / archived roles with at least one live invite (withdrawn invites excluded, declined kept), newest `COALESCE(posted_date, created_at)` first. `limit` 1–20 (default 10). Tenant from the token (`assertCorporateScope`, another corporate's id in the path → 403); permission `viewRoleDetails`, like the per-role invites list. Before the endpoint the frontend made 1 + up to 10 calls (`/api/roles?limit=20`, then `/api/roles/:id/institutes` each).
- **Manage Invites › Export Sheet (N)** (first in the selected-institutes bar, no permission check): downloads `<role-title>-invited-institutes.csv` built in the browser (`lib/csv.downloadCsv`) with Institute, State, City, Tier, Placement contact, Contact email, Contact phone, Other contacts, Status, Invited on, Applications, Last reminded, Application link. Every column comes from the existing invites list (`toInvite`: `state`, `tier`, `contactPhone`, `contacts[]`, `applicants`, `lastRemindedAt`), so no backend change was needed. It is a CSV, not .xlsx (`ponytail:` in `InstitutesDrawer.tsx`).
- Ship corporate-node with corporate-react-v2: the new frontend on an older corporate-node gets a 404 and shows "Couldn't load your previous roles".

## Manage institutes: TPO to master only for PluginLive users (2026-12-14)

Who adds an institute or a missing TPO in Manage institutes decides where the TPO is stored. **PluginLive user** = the caller's auth-service profile (`GET /user/:id` for the JWT `_id`, never the JWT itself) has a `pluginlive_id` (a check-in) or an `@pluginlive.com` email (`corporate-node helpers/pluginLiveUser.js`). A failed profile lookup answers 500 and creates nothing.

- **Add new institute** (`POST …/institutes/new`): the college is created **active** for everyone: `institutes.status = 1` and `is_active = true` on both the institute and the campus (the `studentcollege` schema defaults `isActive` to false, which hid the campus from the corporate's own directory search, `c.is_active`; colleges added before corporate-node DEV 5d8a7148 / UAT 874dbe51 may still have `is_active = false`). PluginLive user → the TPO is written as the campus's master contact (`contact_person` / `contact_email` / `contact_number`, role `TPO`). Corporate user → the master contact fields are sent as empty strings (not omitted: the `studentcollege` schema would default them to `xyz@gmail.com`, which invite emails would then reach), and the TPO is kept only under that corporate (`institute.corporate_institute_details.poc_details` + `corporate.campus_placement_contacts`). The campus still appears in that corporate's directory search through its mapped TPO; other corporates don't see it (not onboarded, no master email).
- **Add missing TPO** (`POST /corporates/:id/institutes/v2/:campusId/contacts`): always saved under the corporate. A PluginLive user also fills the master contact.
- Master writes go through institute-node `PUT /institutes/instituteCampus/:id/tpoContact` `{ name, email, phone? }` → `{ updated }`. It is **fill-only**: it writes only where the master `contact_email` is blank or the `@plugin.com` placeholder, never overwrites a real contact, and refreshes the campus in Elasticsearch. When an existing college is matched by name + city, a PluginLive user's TPO fills it the same way.
- Both responses carry `savedTo: "master" | "corporate"` (not shown in the UI yet).
- Deploy institute-node before corporate-node (the PluginLive path calls the new route).
- Jev can't drive Add new institute in the UI on UAT: the drawer requires the recruiter's Gmail to be connected first (`gmailReady`), and the Jev corporate account (`qa.jev.meesho@pluginlive.com`, itself a PluginLive user) isn't. Verified on UAT 2026-12-14 through the API instead.
- institute-node DEV 1e0cd8b / UAT 9b1be5e; corporate-node DEV 96b5aed6 + 5d8a7148 / UAT 0674071b + 874dbe51; test `test/instituteMasterByPluginLive.spec.js`. PROD pending.

## Role assessments stay off the Assessments surfaces (2026-11-16)

`NOT_ROLE_EVALUATION` (`helpers/corporateAssessmentSql.js`; Assessments list, candidate view, dashboard, calendar) now excludes every id in `ROLE_EVALUATION_IDS`: `workflow_stages.assessment_corporate_map_id`, `config.mixMatch.groupId` + `parts[].mapId`, older per-part `config.assessments[].settings.assessmentCorporateMapId`, and each dispatch row's `external_ref` (`assessmentCorporateMapId`, `mixMatchGroupId`, `parts[].mapId`). Before, a Multiple Assessments (Mix & Match) round and a round's re-built assessment showed on the corporate Assessments page (UAT: "AR caller (experience) — Operations Technical Round"). One uncorrelated array per query, nulls dropped; ~20 ms over 1,471 UAT maps. corporate-node DEV be660d78, UAT 2ba03fee.

## Select lists above stacked drawers (2026-11-16)

Select option lists (`.sf-panel`, and the assessment module's `ul.pl-assessment-overlay.sf-panel`) use `--z-popover` (90). Manage evaluation process → Review assessment opens a drawer at z 71 (above the modal scrim at `--z-tooltip` 70), so lists at 70 opened behind it and e.g. the AI Interview primary/second language could not be changed. corporate-react-v2 DEV 78d5f6d, UAT 306244b (`src/styles/ds/app.css`). The assessment module's own dialogs (`div.pl-assessment-overlay.modal-scrim`) use `--z-dialog` (80) (DEV d4a89fc, UAT 7cfff48). Complete AI Interview → Set Instructions (`CustomiseContentModal`) also needed a module change: it portalled into the first `.wz-root` in the page, which on a role is the Setup evaluation modal behind the drawer, so no z-index could lift it. Since assessment-creation 0.1.2-bugfix.34 (design-system 6b92464, local branch `fix/customise-modal-portal-0.1.2-bugfix.34`) it portals to `<body>` in a `display: contents` wrapper (`.pl-assessment-creation.wz-root.pl-portal`) that keeps the style scopes. corporate-react-v2 DEV 5b3d9ca, UAT a9e57f0 (2026-11-18). A dialog portalled into `.wz-root` lands in whichever modal comes first in the DOM; portal new ones to `<body>`.

## Candidate profile facts are frozen at apply; Gender falls back to the form (since 2026-11-17)

The candidates list, filters, facets, drawer and export (`corporate-node` `app/models/RoleApplicantsV2.js`, `baseCte`) read the
candidate's profile from the **applied-role snapshot** (`student.role_application_*`, see
`ATS/Student/AppliedRoles/applied-role-snapshots.md`) when `APPLIED_SNAPSHOT_READS=true` (DEV + UAT), joined on
`(student_id, role_id)` from `corporate.job_role_student_map` (`is_applied = 1`). There is **no per-row fallback to the live
profile**: an applicant without a snapshot would show blank profile fields and drop out of every profile filter
(coverage on 2026-11-17: DEV 97/97, UAT 766/766 PluginLive-form applicants).

- Profile-based filters (frozen): gender, institute, degree, department, passing year, marks per level, skills (must hold all),
  age, experience. Degree/department match on text, case-insensitive.
- **Marks per level** (since 2026-12-03, DEV + UAT; PROD pending) = the profile's education / current-course marks, with
  the apply form's `10th marks in` / `12th marks in` / `ug marks in` / `pg marks in` answers (0–100, numeric) filling any
  level the profile lacks (`FORM_MARK_LEVELS` in `RoleApplicantsV2`; profile wins on a clash). The Minimum marks pane
  lists the role's configured levels **plus** every level any candidate carries, ordered 10th, 12th, Diploma, UG, PG —
  before, a role with only a UG minimum showed only UG although the form collected 10th/12th.
- Application-based filters (live): search, stage, fit, score, applied date, form answers.
- **Gender** = the frozen profile gender, else the apply form's `gender` answer (`FORM_ANSWER_SQL("gender")` over
  `job_role_response`). The drawer already showed the form answer, so a candidate whose profile had no gender showed "Male" in
  the drawer but never matched the Male filter. Fixed: corporate-node DEV `6ccf54fe`, UAT `ccf44bbb`.

## Location filter and "Applied time" (since 2026-11-19, DEV + UAT)

Candidates filter → **Add More Filters → Location** (first category; removable like any custom filter). One search box and an
accordion per kind: **Current location**, **Permanent location**, **Preferred location**. AND across kinds, OR within one
("Current = Pune AND Permanent = Nagpur"); chips read "Current location: Pune". A kind with no data for the role's applicants
is left out and named in one muted note ("Preferred location isn't recorded for these candidates yet."). Filtering is
client-side; picks live in the filter state under `custom["pl:location"]` as `deptKey(kind, city)` and are never sent to the
API. The role's location form questions (Current city, Current Address - City, Preferred location…) are no longer offered
as their own custom filters. The **Applied on** filter is renamed **Applied time** (same date range).

**State filter (since 2026-11-20, DEV + UAT).** A second "Add More Filters" category, **State**, next to Location, with
**Current state**, **Permanent state** and **Preferred state** lists (AND across lists, OR within one; chip
"Current state: Tamil Nadu"). Location stays city-only, so typing "Tamil" there finds nothing; use State. Data:
`RoleApplicantsV2.baseCte` sends `profile.currentState` (`spp.corr_state`), `permanentState` (`spp.perm_state`) and
`preferredStates` (`state_name` of the chosen `preferred_job_location` entries). No application-form fallback (the form
asks for cities). Names are title-cased in the UI so "TAMIL NADU" and "Tamil Nadu" merge. Picks live in
`custom["pl:state"]` as `deptKey(kind, state)`, client-side like Location. corporate-node DEV `922cea21` / UAT `78d3faf8`;
corporate-react-v2 DEV `19e95af` + `a11d16c` / UAT `cdd7f52` + `78ce204`. PROD pending.

The Location pane (and Degree & Department) scrolls inside the filter panel: `.fp-custom:has(> .dept-tree)` is a flex
column in `styles/ds/app.css`, so the `.dept-tree` gets a bounded height. Before 2026-11-20 a long list was clipped at the
panel's bottom with no scrollbar (corporate-react-v2 DEV `688bf01`, UAT `d0f724c`). Since 2026-12-03 every custom pane
scrolls (`.fp-custom { overflow-y: auto }`): Score's per-assessment sliders, Arrears and Minimum marks were cut off.

**Role header location tag** (`RoleMetaTags.tsx`): first location + "+N more" (all in a popover). With no location a
Complete role shows a muted "Location not set"; a Quick Evaluation role (`mode: "quick"` from the role detail GET) shows no
location tag, since that path never asks for one (DEV `688bf01`, UAT `d0f724c`, 2026-11-20).

**Quick Evaluation role header menu** (`HeaderActions.tsx`, `isQuick`): no Share icon, no Manage Invites and, since
2026-12-04, **no Manage role** (DEV `94fc955c`, UAT `bbf64c97`). The role takes no applications, its assessment is sent
at creation and evaluation has its own "Manage evaluation process" button. Its ⋮ menu is Add candidates · Duplicate
role · Close role · Cancel role. `/roles/:id/edit` still opens if reached directly by URL.

- **Data** — `GET .../roles/v2/:id/applicants` sends, on each applicant's `profile` (`RoleApplicantsV2.baseCte`, from the
  frozen personal profile `spp`):
  - `currentLocation` = `spp.corr_city`
  - `permanentLocation` = `spp.perm_city`
  - `preferredLocations[]` = city names from `spp.preferred_job_location` (jsonb array). Entries with `selected: false`
    are dropped (the picker saves unchosen rows); a state-only entry (`{state_name: "Tamil Nadu"}`) is sent as the state.
- The frontend (`candidateLocations()` in `RoleCandidateFilters.tsx`) prefers those fields and only falls back to the role's
  location form answers (matched by label) when the profile has none; values are sentence-cased so "pune" = "Pune".
- Coverage depends on the profile: on UAT role "Normalisation logic with cv parser" 38/38 applicants carry the fields, 28 with
  a current city, none with a preferred one.
- Code: corporate-node DEV `d648ec4a`, UAT `9d0811fa`; corporate-react-v2 DEV `6793919` `bd33dd5` `d4e0dd6` `b90d82d`,
  UAT `8aa4c73` `1fd2b37` `064ae16` `045b9d1`. `d4e0dd6` also restyles the shared `DegreeTree` (every Degree & Department
  picker) to the DS Accordion: chevron on the right, 1px rule between items, animated open. PROD: not deployed.

## Auto-Pilot on a Behavioural round (DEV + UAT 2026-12-11, PROD pending)

A Behavioural assessment gives a level and no score, so there is no pass bar. `runRoundAdvancePass` treats a completed,
released result that has only levels (`isLevelOnlyResult` in `services/evaluation/scores.js`; also a Multiple round made only
of Behavioural parts) as cleared: Auto-Pilot on moves the candidate on whatever the level, off recommends them. A stored
`passBar` is ignored. Before this, such results were skipped and candidates stayed until a recruiter moved them. Setup shows
no "Passing score" line on a Behavioural stage. corporate-node DEV `7fce92ae` / UAT `8d62ced4`, corporate-react-v2 DEV
`5b1dffbb` / UAT `5acd5de1`.

**Before the PROD release:** count candidates already waiting on a finished Behavioural round with Auto-Pilot on; the first
pass moves all of them and sends their next invites (UAT had 0 with Auto-Pilot on).

## Behaviour results on the candidates table (since 2026-11-17)

A Behaviour assessment has no score: its result is a level. Round results (`services/evaluation/scores.js` `loadRoundResults`) carry `level` on a single Behaviour round and on each Mix & Match part, as the median of the attempt's `assessment.behavior_proficiency_scores` levels (`helpers/behaviorLevel`, the assessment roster's rule; an even count takes the lower middle). The applicants list passes it through (`results[].level`, `results[].parts[].level`), and the Performance column shows the level ("Practitioner") instead of "Preparing Report"; "Preparing Report" now means completed with neither a score nor a level. Since 2026-12-14 a finished Behaviour (level, no score) counts as **done** in "X/N Assessments" and is left **out** of the average (was 2/3 with the Behaviour as 0 — PROD Wealth Management Associate showed 61% for 94/97 + 88 + Expert); same rule in the export (`helpers/rolePerformance.js`) and the table (`_performance.ts`). When **only** a Behaviour is finished (nothing scored yet) the cell shows the other assessments' latest status plus "1/N Assessments" (export: "Not started · 1/3 assessments") — it used to read "Completed"; a role whose only assessment is Behaviour shows the level in the export too (was "Preparing Report"). The applicants export adds one column per Behaviour competency (`<stage> · <competency>` = the awarded level, from `assessment.behavior_proficiency_scores` × `behavior_competencies`, `CorporateAssessmentDetailV2.behaviorCompetencies`). corporate-node DEV f0870f17 / UAT 0d260295; corporate-react-v2 DEV e90cef70 / UAT c20b752b; PROD pending (2026-12-14). corporate-node DEV 0d3284cd / UAT 09095a35; corporate-react-v2 DEV 8d2a04b / UAT cfca8fb. Fixed 2026-11-18: a Mix & Match round with a Behaviour part used to stay unscored ("Sat it — awaiting scoring", counted 1/3 instead of 2/3); its score is now the average of the scored parts (UAT "AR caller (experience)" Sanjay R: Ops Technical Round 61%). corporate-node DEV ccb2e7ae / UAT b8dfc1f3; corporate-react-v2 DEV e32d663 / UAT 1310925.


## 2026-11-19 fixes: stage deadlines and Communication score timing

- **Assessment stages with a deadline could not be sent** (since 7683ec21, 11-16): `evaluation/dispatch.js` checks the stage deadline with `istDayOf` from `./rounds`, which `rounds.js` never exported, so every such dispatch failed with "istDayOf is not a function" and the candidate showed "Invite could not be sent". Fixed by exporting it; `test/evaluationImports.spec.js` now fails if dispatch.js imports a name rounds.js does not export. Failed dispatches are retried by the engine's next 5-minute pass, no manual step.
- **Later joiners saved as failed while the round's assessment was still being built** (PROD, 2026-11-19): a candidate joining an assessment another request is creating waits for its question set (`adminNode.waitForSet`). That wait was 30 s; creation took ~64 s, so two candidates got "has no questions yet" and a `failed` row, and Resend skipped them (it only accepted `sent`). Since 2026-11-19 (DEV 0f6db60e / UAT 835e94f0) the wait is up to 3 min (60 × 3 s) and Resend retries `failed` rows. Test: `test/resendFailedDispatch.spec.js`. PROD not yet deployed.
- **Communication score showed in the assessment list before the drawer report was ready**: `helpers/assessmentScoreSql.js` summed `communication_scores` section rows as they landed, while the drawer (`RESULT_RELEASED_SQL`) waits for `scores_calculated`. The section aggregate is now gated on `aas.scores_calculated = true` (as `AI_V2_SETTLED` does for AI Interview v2), so an in-progress attempt reads "Preparing Report" in both. PROD check: all 13,165 scored Communication attempts already had the flag.
- corporate-node DEV 2fc416fd/1879690f, UAT f58e0a70/c7338ffc, **PROD `release-v1.43-hotfix-1`** (image `pl-corporate-api:2026-11-19-07-03-59-release-v1.43-hotfix-1`; rollback `…2026-11-18-14-44-28-release-v1.43`). Known pre-existing failure: `test/aiInterviewV2Wiring.spec.js` expects `RESULT_RELEASED_SQL` without the `scores_held_at` line.

## Bulk candidate upload on PROD (2026-11-19)

PROD form-data-normalization ran `release-v1.38-hotfix-1` (4 Sep), which has no `/api/corporate-bulk/*` endpoints, and PROD corp-node had no `NORMALIZATION_API_*`, so "Add candidates → upload" returned "not configured". Fixed:
- form-data-normalization **`release-v1.38-hotfix-2`** = hotfix-1 + only the 4 corporate-bulk commits (d652813, f39068d, c99d9b8, f2a86bb as 57d8e66/071ec96/c4fca66/45ff30d). Image `form-data-normalization:2026-11-19-07-11-54-release-v1.38-hotfix-2` on all three deployments (api, worker, cron — always move them together). Built with `~/fdn_deploy_v138hf2.sh build|deploy <image>` on the PROD builder. Rollback image `…2026-09-04-05-31-54-release-v1.38-hotfix-1`. The DB script (`Corporate Bulk Candidate Upload/20260831T083545Z…`) was already applied on PROD 2026-09-01.
- Tests: the image has no pytest (the hotfix-1 script's test step never ran anything). Run per file in a throwaway container with pytest installed: 101 pass incl. 18 corporate-bulk; `test_arrears_slug_families`, `test_current_course_from_erp_sheet`, `test_export_email_delivery`, `test_languages_from_sheet` hang without network on the builder on the OLD image too.
- corp-node `corp-api-config`: `NORMALIZATION_API_URL=http://form-data-normalization`, `NORMALIZATION_API_KEY` = normalization's own `API_SECRET_KEY`. Verified from the corp-node pod: no key → 401, key → 422 (field validation), i.e. reachable and authorised. A real upload was not run on PROD.

## 2026-11-20 fixes: who moved a candidate, and undelivered invites (DEV + UAT)

- **Recruiter actions are credited to the recruiter.** `corporateRoleApplicantsV2Handler` passed its activity-log actor
  (`{actorType, actorId, actorName}`) to the evaluation engine, which reads `{type, id, name}` (`roundsActivity.actorFields`,
  `dispatch.js` `movedBy`). So every recruiter **Move** and **Resend** left `stage_dispatches.moved_by` null and was logged as
  system / "Evaluation engine", and manual moves looked like Auto-Pilot (PROD role 0af9962c, 2026-11-19). `engineActorOf()`
  now passes the engine's shape on both engine calls. corporate-node DEV `eb50a0ce`, UAT `8c4742d9`; PROD pending. Rows
  written before the fix keep "Evaluation engine". Tell a manual move from an automatic one by `move_reason`
  ("moved by recruiter to …") and the matching `POST …/applicants/move` in the API log.
- **"Invite not delivered yet".** A round whose dispatch is `sent` but which has no `assessment_assigned_students` row
  (`attempt` null in the round result) used to read "Invited — not attempted yet" while the score column said "Not sent".
  That happens when admin-node's queued assignment job (AI Interview v2 plans its paper first) is still preparing or has
  failed; corporate-node is not told about a later job failure. `roundOutcome()` (`CandidateDrawer.tsx`) now says
  "Invite not delivered yet" for it. corporate-react-v2 DEV `26ee0cf`, UAT `97a10d8`; PROD pending. Check the job in
  `assessment.assessment_assignment_jobs` / `_items.last_error`.
- **PROD gateway (2026-11-20):** `pl/interview-skeleton`, `pl/interview-slot`, `pl/interview-v2-score` were missing from
  PROD's `litellm-task-policy`, so every AI Interview v2 assignment job failed from the 11-19 release ("Unknown centralized
  LLM task"). Added 07:19 UTC (55 tasks; backup `policy-backups/tasks-20261120T071910Z.json` on the PROD builder);
  normal + forced-fallback calls verified. Candidates whose job failed need a Resend.
- **Office location / Skills / Qualifications dropdowns (create-role wizard) clipped again (2026-11-20).** `27f002c`
  (UAT) / `6a4a14b` (DEV) re-landed the four-row cap (`max-height` + `overflow-y: auto`) on every active
  `.wz-root .rd-degree`. Those three fields render their menu INSIDE that chip field, so the menu was clipped to the
  field's height (same break as 11-18, `eca4f1d`). Only the Degree picker portals its menu out, so the cap now lives on
  `.rd-degree--capped` (DegreePicker only). `tests/degree-picker-open.test.cjs` (prebuild) fails if the shared
  `.rd-degree.is-active` rule gets a `max-height`/`overflow-y` again. corporate-react-v2 DEV `0dc1a1d`, UAT `5f95006`;
  browser-verified on both (Office location menu 320 px, 28 options). PROD: not affected unless 27f002c ships.
- **A round adopted another role's same-named assessment (2026-11-20).** `adminNode.findMapId` recovers a stage's
  assessment by name (`<role title> — <stage name>`) + corporate, skipping maps another stage owns. A corporate with
  many same-titled roles (UAT: 11 "QA Engineer" roles, 6 maps named "QA Engineer — QA Technical Assessment") left
  unowned maps behind, so a Communication round (UAT role ac9a37ea) adopted a 5-Nov **Aptitude** map; candidates sat
  Aptitude and Auto-Pilot rejected on it. Now `findMapId` / `waitForMapId` also require the stage's assessment type
  (`assessment_type.type_name`) and `acm.created_at >= workflow_stages.created_at` (only the stage's own map).
  corporate-node DEV `7b829f30`, UAT `cad2d2fc`; PROD pending (same lookup on release-v1.43). UAT ac9a37ea cleaned up:
  round 2 detached from a0d47ce2, Delzeen reopened, both candidates' Aptitude access closed, both re-invited to a new
  Communication map 2a9659a4 (backup `~/deploy-backups/ac9a37ea-wrong-assessment-20261120.json` on the UAT box).
- **Candidate drawer "Download report" on a Mix & Match round gave only the first part (2026-11-20).** The drawer asks
  for each finished part (`…/rounds/:stageId/report?part=<n>`) and zips them, but the BFF route
  (`src/app/api/roles/[id]/applicants/[submissionId]/rounds/[stageId]/report/route.ts`) dropped `?part`, so corporate-node
  served the first part (e.g. Aptitude) every time and the zip held that report repeated. The BFF now forwards a validated
  `part` (1–999; anything else 400). corporate-node already honoured `part` on every env. corporate-react-v2 DEV
  `39e00cd`, UAT `add6ccd`; PROD pending (release-v1.43 has the same route).

## 2026-11-23 fixes (DEV + UAT)

Commits: student-node DEV `ea8d1205` / UAT `6286ab33`; corporate-node DEV `5d95f3f6 33b9cddc 3810c66d 9db6a714` / UAT
`36b48885 9b48612a f7f0f662 1b8655c0`; corporate-react-v2 DEV `d9cb4f6…9a83923` (9 commits) / UAT `…8981ebd`;
design-system `66081ac` (assessment-creation **0.1.2-bugfix.35**, branch `fix/ai-interview-context-0.1.2-bugfix.35`).
PROD pending for all.

- **Institute-link applications count for the invited campus.** create-full (student-node `upsertJobRoleStudentMap`)
  now sets `job_role_student_map.institute_campus_id` from the stored application (`job_role_response.tally_form_id` =
  `pl:<jrimId>` or the campus's Tally form id → `job_role_institute_map.institute_campus_id`), falling back to the
  student's own campus; on an existing row it overwrites the campus only when an invite campus is found. Manage
  institutes' applicant count reads that column. Rows written before (UAT: 25 of 26 per-campus applications) were NOT
  backfilled. **A general-link "Select Your College" pick of an invited college** is attributed since 2026-12-03 (DEV +
  UAT; PROD pending): `RoleApplyService.submitApplication` files it as that campus's link (`tally_form_id =
  pl:<jrimId>`, `listInvitedCampuses` returns `jrimId`), so the Institute column shows it. "Other" and colleges found
  by search (not invited) are still not attributed.
- **Add Custom Filter offers a recruiter's own "skills" question.** `skills?` left the `COVERED` list
  (`RoleCandidateFilters.tsx`): the built-in Skills filter matches the role's skills against the profile, never answers.
- **One-shot dialogs.** `?setup=1` (open evaluation setup after create / duplicate) is removed from the URL once used.
  "<name> created" (assessments, wizard adds `&t=<ms>`) and "Role created" / "Evaluation set up" (roles, keyed by role
  id) show once per browser tab via `lib/oneShotNotice.ts` (sessionStorage). Cause: `history.replaceState` strips the
  query but Next's router keeps the original URL, so returning from the sidebar remounted the list with it.
- **Duplicate of a Quick Evaluation role** opens the wizard on the path choice with Quick Evaluation picked
  (`/roles/new?resume=<copy>&path=quick`). The original's assessment is not copied.
- **Candidate drawer offer answer.** `GET …/applicants/:id` now returns `status` (the list's value, e.g.
  `offer_accepted` from `_offerStatus`). The drawer chip reads Offer accepted / Offer rejected; the final round on the
  Stage timeline reads "Cleared — offer made / accepted / rejected / ready for an offer" with a done tick
  (`evaluation/offerTimeline.ts`). Mark Offered leaves the final round's dispatch at `offer_sent`; the answer lives on the
  candidate.
- **Custom Assessment round report = this candidate only.** `getRoundReport` passed the selection to
  `exportCandidates` by setting `method = "POST"` on a derived request; Fastify's `request.method` is a getter, so it
  stayed GET and the sheet held every candidate. It now goes on `query` (`customSheetQuery`).
- **v1 roles' JD reads as text.** v1 stored the JD as rich-text HTML in `job_roles.description` (UAT: 7,039 of 7,155
  roles). `helpers/htmlText.js` `jdTextOf` converts it on read (role detail `description`, setup `jdText`: Manage role,
  Duplicate / edit wizard, apply page); plain-text JDs are untouched. Saving from v2 stores plain text.
- **Degree picker:** a short form counts only when typed in full ("mba" ≠ "MBA-CA", which the master has on
  "CHARTERED ACCOUNTANT" with ~25 junk departments: data not cleaned). While searching, a degree's arrow collapses it
  (`isDegreeOpen` / `toggleDegree` in `degreeTreeSelection.ts`).
- **Experienced template requires the CV** (`ex_b1` required in `roleFormV2.js`); the recruiter can switch it (see
  Locked application form fields). Existing roles keep their saved form. The apply form refuses a required upload
  ("Upload a file").
- **Unnamed application field.** Continue on step 3 commits a label still being typed, then says which card ("Field 7
  (Dropdown) has no name…"), flags every unnamed card (red, "Name this field, or remove it.", `aria-invalid`) and
  focuses the first. UAT roles 9ee7151d and 5d3a0731 carry blank custom questions from older saves.
- **Role-stage AI Interview / Complete AI Interview** keep Seniority, Industry / domain and Region editable ("Interview
  context") while the role supplies job role and JD (`hideRoleContext`).

## Degree picks are compacted before the 500 limit (since 2026-11-24, DEV + UAT)

Floating or saving a role with degrees failed with "Some fields are not valid" for two reasons:
`eligibility: must have at most 500 items` (one pick per department AND specialisation, so a Select all on UAT's
BACHELOR OF ENGINEERING alone is 550) and `eligibility: must not repeat a value` (the master repeats some departments
in another case, e.g. "Computer Science" / "COMPUTER SCIENCE" under BACHELOR OF ENGINEERING; 41 such labels on UAT).

Now (corporate-node `helpers/eligibilityCompact.js`, `RoleWriteService.compactEligibility`, before `resolveEligibility`):
a request may carry up to 6,000 picks (`MAX_ELIGIBILITY_PICKS`; the UAT master is 3,778) and is no longer
case-unique-validated; picks that differ only in case merge (the master lookup is case-insensitive); a specialisation
under a picked department is dropped (the department already means any specialisation); above 200 picks the catalogue
is read and a degree with every department picked (compared ignoring case and extra spaces) becomes the bare degree. The 500 limit
(`MAX_ELIGIBILITY_LABELS`) applies after that, with "N degree / department picks; up to 500 are allowed. Pick whole
degrees (Select all) instead of many departments." UAT: Select all on BE + B.Tech (1,039 picks) saves; the whole
catalogue compacts to 112 labels. The picker (corporate-react-v2) shows a saved bare degree with every department and
specialisation ticked. corporate-node DEV `bdc5d0a1 1ee2b4cb` / UAT `c2066a9d 10e38a19`; corporate-react-v2 DEV `9f12b9b`
/ UAT `5370a3e`; PROD pending. The wizard still shows only the generic message for other 422s (the field detail is in
the BFF log: `journalctl -u corporate-react-v2`).


**Non-breaking spaces in master names (since 2026-11-24, DEV + UAT + PROD).** PROD streams
"COMPUTER<U+00A0>TECHNOLOGY" (2d00e522) and "FINANCE AND SPORTS<U+00A0>MANAGEMENT" (a5cceb07) contain a non-breaking
space. The picker normalises names with JS `\s` (a plain space), but `findMasterDegreeStreams` used Postgres `\s`, which
doesn't match U+00A0, so saving "Bachelor Of Engineering · COMPUTER TECHNOLOGY" failed "Some degrees are not known".
The lookup now replaces every JS-`\s` character (`NAME_SPACES` in `CorporateSavedAssetsV2.js`) before comparing.
corporate-node DEV `0248212a`, UAT `5a9ff521`, PROD `release-v1.43-hotfix-5` `6db5fa02` (live 2026-11-24 10:42 UTC; draft fd06ddfe then saved with COMPUTER TECHNOLOGY). Find such rows:
`SELECT id, name FROM institute.streams WHERE status = 1 AND name ~ '[  -​  　﻿]';`

**Candidates bar shows Offered only for a live evaluation (since 2026-11-27, DEV + UAT; PROD pending).** The bar is
Applied → the process's rounds → Offered (Rejected is a filter only). A DRAFT process shows no rounds (corporate-react-v2
`bdb1189`/`88f4c7b`, Raj). Offered is reachable only through a live process's final round, so `ApplicantsTab`
`showOffered` = `workflowStatus === "live"` **or** someone already sits in Offered (an older move, so the count never
vanishes). No evaluation at all, a draft, or the untouched seeded placeholder → the bar is just Applied. History:
`b6d5f01` (UAT `0d17b94`, 11-26) hid it for drafts only; a role with no evaluation still showed "1 (Applied) · 0
(Offered)" (UAT role d49ae26f, 11-27) → corporate-react-v2 DEV `8f87500` / UAT `acf5e3b`.

**Full roles: nothing moves until the recruiter moves it (since 2026-11-30, DEV + UAT; PROD pending).** For a
**full** (Sourcing + Evaluation) role, `screenRole` (`advanceScreening.js`) leaves every Applied candidate untouched —
no jrsm stage, no AI match, no screening verdict, no Auto-Pilot advance/close — whatever round 1 is:
- **No Screening stage:** applicants wait in Applied (was: straight to stage 1 via `sendToFirstStage`, invites
  included; PROD 2026-11-30 a 1,499-row bulk upload was scheduled into a Communication round).
- **Screening stage:** only candidates the recruiter **moved into Screening** (an active `stage_dispatches` row on the
  screening stage) are screened: AI match → verdict against the pass bar (default 80% since 2026-12-15, was 75%; a stage's own `passBar` wins) → with Screening Auto-Pilot on,
  strong fits advance to the next stage and weak ones close; off, all are held for the recruiter. A move into
  Screening queues the role's screening pass at once (`moveApplicantsAndScreen` in `evaluation/index.js`). Before,
  every applicant was auto-screened and a manual move into Screening made the candidate "settled" — never screened.
- **Quick Evaluation** (`evaluation_workflows.mode = 'quick'`): with a Screening stage every applicant is still
  screened. **With no Screening stage, applicants wait in Applied like a full role** (since 2026-12-03, DEV + UAT;
  PROD pending): moving to round 1 is always the recruiter's Move / Advance, including candidates already on the role
  at Start evaluation. Before, `advanceScreening.sendToFirstStage` sent every new applicant to stage 1 on its own
  (PROD 2026-12-03: a bulk-uploaded candidate got the Multiple Assessments invite with nobody choosing).
corporate-node DEV `a4b4cb3f` + `1059fa5b` / UAT `4ad328ea` + `28a0d213`.

**Fixing a mistaken offer answer (since 2026-11-30 on UAT; DEV 2026-11-27; PROD pending). Superseded on DEV + UAT on 2026-12-22:** the ↻ Undo offer answer control and the confirms below are gone; a wrong answer is undone inside the 4 s Undo window (see "Undo window for ATS actions") or switched accepted ↔ rejected directly. The rest still describes PROD. On the role page an
offered candidate with a recorded answer shows ↻ **Undo offer answer** on hover (back to Offered, awaiting answer); the
bulk bar has **Offer accepted (n)** / **Offer rejected (n)** counting every offered candidate whose answer would change
(so accepted ↔ rejected switches directly) and **Undo offer answer (n)**. Accept, Reject and Undo all confirm; nothing
is emailed. **Move to a Stage** shows for every selection, offered and rejected included. Routing: candidates in a live
evaluation's final round → `POST /final-round/decision` (`accepted|rejected|offered`); everyone else →
`POST /applicants/offers`. corporate-node `isDecisionApplicable` (`services/evaluation/rounds.js`): `accepted` from
`offered|offer_sent|offer_declined`, `rejected` from `offered|offer_sent|offer_accepted`, `offered` (undo) from anything
but `rejected|offer_sent`; the same answer twice is still refused. Build guard `tests/offer-marks-confirm.test.cjs`
(prebuild). DESIGN's BFF calls corporate-node-v2, which still mails a new offer on Undo and refuses switches — test on
DEV/UAT only. corporate-node DEV `b69a4435` / UAT `94685918`; corporate-react-v2 DEV `19bbfdb` `cf3a012` `840aea0` / UAT
`0bf5a66` `6ea5a00` `0c76962`.

**Old (v1) roles: move a candidate out of Offer (since 2026-11-30, DEV + UAT; PROD pending).** v1
`updateStudentStatus` pins an Offer candidate's stage to `offer`, so `legacyMovePlan` used to refuse Offer → round.
Now it returns `{ leaveOffer: true, nextStage: <round> }` and `applyLegacyPlans` writes it directly (`leaveOffer` in
`corporateRoleApplicantsV2Actions.js`): jrsm + `student.student_role_mapping` stage = the round, status
`TO_BE_SCHEDULED` (mapping `ACTIVE`), `_offerStatus` = `NOT_RELEASED`, the last `{to: "offer"}` entry leaves
`stage_history` (a `{from, to: round}` entry is added when the round differs), role metrics recounted
(`BulkUpdateJobRoleMetrics`). The mapping row is written with a parameterised query (round names may hold quotes).
Offer → Offer is "already in Offer"; Offer → not selected goes through v1 as before. corporate-node DEV `367b6be7` /
UAT `4ecd4f7f`.

**Role page speed for big roles (since 2026-11-30, DEV + UAT; PROD pending).** PROD role 7e27310f (2,691 candidates)
took 6–12 s per 1,000-row `/applicants` page. The `baseCte` skills lookup joined `jsonb_array_elements_text` to
`student.skills`; the planner guessed 100 ids and hash-joined all 19.7k skills per candidate. Now
`sk.id = ANY(ARRAY(SELECT jsonb_array_elements_text(...)))` probes `skills_pkey`: page query 2,576 → 106 ms, facets
(CTE materialised for every candidate) 6,671 → 225 ms, output identical. The candidates table draws 100 rows and
reveals 100 more on scroll (`useInfiniteScroll` from assessments, reset on search/filter/sort); select-all, counts,
filters, export and bulk actions still use the whole list. Hover still re-renders the drawn rows (ponytail note).
corporate-node DEV `5f325289` / UAT `c2cab620`; corporate-react-v2 DEV `61fdfde` / UAT `ed2a798`.

**Old (v1) roles show their interview rounds on the role page (since 2026-11-30, DEV + UAT; PROD pending).** A role
with `job_roles.interview_workflow.rounds` and no v2 workflow (or only the untouched seeded placeholder) gets
`workflowStatus: "legacy"` from corporate-node `GET /evaluation` (`helpers/legacyRounds.js`), with the rounds as
stages. The roles list (`usePipelineDetails`, anything but `draft`) drew them, but the role page only drew stages for
`"live"` — so the list showed e.g. "Assessment - Communication and Role based: 20" while the role page showed only
Applied and "No rounds sent yet" (PROD Relationship Associate bb141b20, 2026-11-30). Now `hasActiveRounds()`
(`src/lib/types/evaluation.ts`: `live` or `legacy`, never `draft`) gates the KPI row stages and `ApplicantsTab`'s
bar/filters/move targets; corporate-node already moves legacy candidates by round id (`legacyMovePlan`). Final round,
Performance column and the "Manage evaluation" header label stay live-only (old roles still say "Setup evaluation").
PROD scope: 808 of 810 roles with v1 rounds. corporate-react-v2 DEV `28639a6`, UAT `67cd3e6`; FE-only (PROD
corporate-node `release-v1.43-hotfix-7` already has the legacy adapter).

**Cancel on Setup evaluation leaves no draft (since 2026-11-26, DEV + UAT; PROD pending).** Opening Setup evaluation
applies the AI-tailored process and autosaves it as a DRAFT workflow 1.5 s later (`useWorkflow.autosave`, PUT
`autosave: true`). Cancel used to only close the dialog, so a role that had no process was left with a draft: the
pipeline bar showed its rounds and every move answered "Finish Setup evaluation before moving candidates." (the rule
below). PROD: Equity Advisor 313319a6 and Project Manager 6dd99317, 2026-11-26. Now `useWorkflow` records, on its
first load, whether the role had no process (workflow id "" or the untouched seeded placeholder). If so, Cancel and
"Discard changes" (`EvaluationSetupModal`) wait for any in-flight autosave, stop later ones, and call
`DELETE /corporates/:id/roles/v2/:roleId/workflow` (BFF `DELETE /api/roles/:id/workflow`, `manageEvaluation`), then the
role page reloads its evaluation. corporate-node `WorkflowService.discardDraft` → `RoleWorkflowsV2.deleteUnusedDraft`
deletes only a draft with no stage_progression, stage_dispatches, stage_runs or interview_records (stages cascade);
a live or used draft is refused with 409. A role that already had a draft when the dialog opened keeps it. Drafts
created before this fix stay until Setup Now (or a manual delete). corporate-node DEV `91a596a1`, UAT `691171a5`;
corporate-react-v2 DEV `c0a4bf5`, UAT `0d83c48`.

**The role page shows a draft's rounds nowhere (since 2026-11-26, DEV + UAT; PROD pending).** A draft can also come
from the Create-role wizard: its evaluation step autosaves the draft and the role can be floated Live without Setup Now
(UAT "manual tester" b9609484, 2026-11-26). The candidates bar, its stage filter and the KPI row on the role page now
take stages only from a **live** workflow (`ApplicantsTab` `stages`, `page.tsx` → `RoleKpiRow`), the same rule as the
roles list (`usePipelineDetails` `isSetUp`). With a draft the bar shows Applied and the outcomes only, and Setup
evaluation stays. This covers drafts from every path (wizard, dialog, duplicated role) and old drafts with no data
fix. Guard: `tests/role-page-one-view.test.cjs`. corporate-react-v2 DEV `88f4c7b`, UAT `bdb1189`.

**Moving candidates while the evaluation is a draft (since 2026-11-24, DEV + UAT + PROD).** A role whose
evaluation workflow is still a Draft (Setup evaluation opened and edited, Setup Now not clicked) moves no one:
Move to a Stage and Mark offered answer 409 "Finish Setup evaluation before moving candidates." (Resend: "…before
resending assessments."). Offer accepted / rejected still record answers for candidates already offered. Before, the
move went to the engine (any non-placeholder workflow counted as `hasWorkflow`), which refuses non-live workflows,
and the handler showed a generic "Couldn't move those candidates" (PROD "Industrial Trainee" 2d9fc1ba, draft since
11-20). `getRoleContext.workflowLive` (latest workflow `status = 'live'`) now decides: live → engine; draft → refused
with that message; no workflow → legacy moves. Engine 4xx refusals reach the recruiter with their own message.
corporate-node DEV `4b6240db` + `74e6d69d`, UAT `7e317220` + `297734d4`, PROD `release-v1.43-hotfix-6` (`b0fa3cd2` + `8b98d9ef`, live 2026-11-24 12:41 UTC) (a short-lived version of 4b6240db let a draft
role move the legacy way; replaced the same day by product decision).

**Candidate drawer and filter panel (2026-11-25, DEV + UAT; PROD pending).** A form answer holding a link to a
file (a signed storage URL) shows as the file name with the download icon (`evaluation/fileNameOfUrl.ts`); other
long links shorten with "…", so the drawer no longer scrolls sideways (corporate-react-v2 DEV `40c250b`, UAT
`4d719dc`). The open filter panel (`components/ui/FilterPopover.tsx`) stays where it opened while the page scrolls;
it used to follow the Filter button on every scroll and slide off the top of the screen. It is re-measured only on
a window resize, and `placeFilterPanel` never puts it above the screen's top edge (DEV `f2e75ea`, UAT `1a54449`).

**Create role fixes (2026-11-25, DEV + UAT; PROD pending).** Four PROD reports from corporate.pluginlive.com/v2:

- *Review step blank below 1600px (e.g. 90% zoom on a laptop).* Under 1600px every `.live-preview` becomes a floating
  drawer opened by a Preview button (`opacity: 0; visibility: hidden` until `.is-open`). The Review step's role page
  (`.live-preview--page`) has no button, so it stayed hidden. The drawer rules now use
  `.live-preview:not(.live-preview--page)` (`roles/new/role-create.css`).
- *"Pay structure: Fixed" on the apply page when none was picked.* The wizard sent `"fixed"` for a blank pick and
  corporate-node defaulted to Fixed. Now nothing picked crosses as `compensationStructure: null` (create / PUT; PATCH
  `changes` accepts `""`), stores `job_roles.ctc_type = NULL` (already nullable Json, no migration), and reads back
  `""`, so the role card and apply page show no pay structure. Older rows with `ctc_type` NULL now read as "not set"
  too. Stipend roles still store FIXED.
- *After publishing, the success dialog shared the previous role's link.* The PROD data was right (each role has its
  own `role_apply_short_links` code); the dialog was wrong. Next 16 reuses its cached Roles page **including its URL**:
  after a second publish, `router.replace('/roles?created=<new>')` landed on `/roles?created=<previous>` (seen on DEV
  by logging `history.replaceState`), and `useSearchParams` kept the stripped query too. Create role now hands the
  new role over in sessionStorage (`roles.arrival`, `handOffArrival` in `roles/_components/CreatedRoleDialog.tsx`,
  read once and deleted); the dialog never reads `?created=` / `?evaluationReady=` (it only strips them), so a sidebar
  return or refresh doesn't replay it. **Never drive a one-shot list notice from the query string on this app.**
- *Select all on 105 Chennai colleges picked 39.* Other colleges fetched 40 rows (`limit=40`) while the tab showed
  `total`; Select all covered only loaded rows (40 minus 1 already in AI Suggested). `GET
  /corporates/:id/institutes/v2?lite=1` (BFF `/api/institutes?lite=1`) returns every match up to 5000 without the
  per-campus domains / invite-history laterals: about 0.25 s for all 1,577 DEV campuses, against about 19 s with
  them. The list shows the enriched first page, then the light rows (`useCampusSearch().all`), mounted 100 at a time.
- *Other colleges tab 64,081 but Select all took 4,090; "st joseph" 60 vs 53 (Kushal, PROD, 2026-12-22).* Two causes:
  the tab count subtracted only the AI-Suggested campuses found on the 40-row first page, while the list hides every
  suggested campus; and the lite list stops at 5,000 rows. Fix (corporate-react-v2 DEV `4959f6c0` / UAT `a7a496b2`,
  frontend only, PROD pending): `useCampusSearch(query, excluded)` gets the suggested campuses and subtracts every one
  that matches the search (same name/city/state contains-rule as `CAMPUS_MATCH_SQL`); once the lite list covers the
  total, the count is the list's length. When it doesn't (more than 5,000 matches), the button reads **"Select first
  N"** (`SelectAllToggle` `partial`) instead of claiming all. UAT check: "st joseph" tab 60 → picked 60; no search tab
  74,002 → "Select first 4,180" → 4,180. Select all is still capped by the 5,000 lite rows (corporate-node `LITE_LIMIT`).

**Any number of invited institutes (since 2026-11-25, replaces the same-day 200 cap).** `inviteCampusIds` accepts
up to 20,000 ids (a sanity bound; 20k ids is about 0.8 MB, under corporate-node's 5 MB body limit), and the wizard's
`MAX_INVITED_INSTITUTES` is 20,000, so Select all takes every match (UAT AI Suggested: 5,497). Publish
(`RoleWriteService.publishRole`): invite rows and metrics rows are bulk-inserted 500 at a time (`createMany`, metrics
with `skipDuplicates` on its unique (campus, role) key). Up to `INLINE_INVITES` = 200 campuses publish exactly as
before (links and mails inside the request). Above 200, the general apply link is written before the response (the
success dialog shares it), then `finishLargeInvite` writes the per-campus links in batches, sends the in-app notice
and one invitation mail per campus **after** the response, in-process. Follow a run in the container log:
`large invite started` / `large invite done: role <id>, N campuses, M emailed, S s`. The role activity records
`emailQueued: true` instead of the emailed count. A pod restart mid-run leaves the rest unlinked/unmailed
(`is_email_sent` false); Resend on the role recovers them. Upgrade path: a BullMQ job. DEV test (emails off): 1,577
colleges published in 5.3 s, all 1,577 links done 17 s later. **Manage institutes on the role page
(`POST …/institutes`) still allows 200 per request** (`MAX_INVITES` in `corporateRoleApplicantsV2InstitutesHandler.js`).
corporate-node DEV `1e165373`, UAT `994446c5`; corporate-react-v2 DEV `afc24ee`, UAT `8a9c2cd`.

corporate-node DEV `e4f6ff11`, UAT `cd21f34c`. corporate-react-v2 DEV `4ee573e` `80cfa49` `ea2ec2d` `e3d18b6`, UAT
`17e2d1d` `08391c6` `4cb52bc` `7758399` (cherry-picked). Verified in a browser on DEV and UAT (1440px window):
Review preview visible; Chennai Select all 135/135 (DEV) and lite 136/136 (UAT); second publish shows its own role
and link, no replay from the sidebar; pay structure saves blank and reads back blank.


**Duplicate copies the evaluation rounds (since 2026-11-25, DEV + UAT; PROD pending).** `duplicateRole` now saves the
source role's rounds on the copy as a **draft** evaluation (`RoleWriteService.copyEvaluationProcess`): the same stage
copy "Setup evaluation › From your other roles" makes — name, type, settings, order — never the source's assessment
links (the copy creates its own on Setup Now); a stage type the company can't use now is copied switched off (since 2026-12-09; before, it was left out). Before,
the copy had no process, so Setup evaluation (Only Evaluation path, or later on the role page) designed a fresh AI
process: UAT "AR caller" with 2 rounds came back with 5. The copy's workflow mode is "full" (the Only Evaluation path
sets "quick" when it starts). A failed copy never fails the duplicate. Candidates, invites and assessment results are
still not copied. corporate-node DEV `774c51e7`, UAT `ec737ed2`.

## Applicant list: age and college location fallbacks (since 2026-11-25, DEV + UAT)

corporate-node `RoleApplicantsV2.baseCte` (Development `40fc530a`, UAT `4077e149`; PROD pending):

- `age_months` = profile `dob` (`YYYY-MM-DD`) as before; with no DOB it falls back to a whole-number `age` /
  `age in years` form answer × 12, so the Age filter matches the age the drawer shows (UAT role
  60534466: the two age-25 candidates were excluded by 23y 11m–25y 6m; now returned). `age cq` answers
  ("0 years 0 months 22 days") are not ages and are ignored.
- A `dob` is used only if it is `YYYY-MM-DD` **and** `pg_input_is_valid(dob, 'date')` (since 2026-11-30;
  corporate-node DEV `6102f07a` / UAT `6b8b8503` / PROD `release-v1.43-hotfix-8` `143733cf`, image `2026-11-30-16-58-20-release-v1.43-hotfix-8`, live 2026-11-30). Profiles hold impossible dates such as
  `1997-20-11` (day/month swapped) or `1999-09-31`; they passed the shape check, made `dob::date` throw
  (Postgres 22008) and 500'd the whole applicant list ("Couldn't load candidates" on the role page; PROD
  role fb9d5152 and others). Such a DOB now falls back to the Age answer like a missing one. The same guard
  covers the four age-filter branches in `DriveRoleCandidateMap`. PROD on 2026-11-30: 377 live profiles
  and 67 applied snapshots with invalid DOBs; UAT: 0. Needs Postgres 16+ (DEV 17, UAT 16.14, PROD 16.15).
- `institute_location` falls back to the current course's `city, state` when the candidate has no campus link
  (form/bulk candidates); normalization now stamps that from the matched campus.
- **Skills filter** (since 2026-12-15, DEV + UAT; PROD pending — ISS-mwfue08w395687): an applicant's skills =
  profile `s.skill_ids` names **∪** `job_role_student_map.ai_match_score.skills_found` (the role's own skills the AI
  resume match found in the CV / profile / form answers). Profile skills alone were almost always empty (UAT: ~5% of
  applicants since Nov; role 0b9c6f58 had 0/10), so every option showed 0. Flow: `aiMatchHandler.evaluateCandidate`
  sends the role's skill names (`roleSkillNames`) as `skills` to fastapi `/resume-match/evaluate`; the same LLM call
  returns `skills_found`, filtered server-side to the role's names in the role's spelling (`pick_role_skills`); it is
  stored in `ai_match_score`, and `RoleApplicantsV2.baseCte` unions it into `skills`, so the list, the filter clause,
  the option counts and the drawer all see it. **Only candidates scored after the deploy** have `skills_found`; older
  ones need a re-score (paid AI call; worker skips anyone whose `ai_match_score` is set). Profile skills still come
  from normalization/create-full (`Infrastructure/form-data-normalization.md`, 2026-11-25). When every count is 0 the
  pane shows "No candidate shows this role's skills yet…" instead of greyed zeros (corporate-react-v2
  `RoleCandidateFilters.tsx`). Commits: fastapi DEV 68cec95 / UAT f96fa54; corporate-node DEV da594a18 / UAT 436de6bf;
  corporate-react-v2 DEV 1cfa1e1b / UAT 22bc9c44. Deploy the engine with or before corporate-node (an old engine
  ignores `skills`). Verified by API 2026-12-15: UAT role 0b9c6f58, re-scored candidate c1627848 → 8 role skills,
  `?skills=BRDs` → 1, `?skills=Data lineage` → 0.
- **CV skills also go to the central student record** (since 2026-12-15, DEV + UAT; PROD pending). The same evaluate
  call returns `cv_skills` (every skill in the CV, max 40). After a score is stored, corporate-node
  `saveDetectedSkills` sends `cv_skills ∪ skills_found` to student-node `POST /students/:studentId/skills/detected`
  (system JWT; add-only into `students.skill_ids`, the student's own skills keep their order; names matched to
  **active** master skills by the `skills_active_name_key_uq` key, unknown names returned, never created; no write when
  nothing is new). Best effort: a failure is logged, scoring still succeeds. From there Talent Search and the version
  history pick them up by trigger (`Infrastructure/talent-search.md`). The Roles v2 list keeps reading the applied
  snapshot + `skills_found`, so a non-role CV skill (e.g. Jira on a BA role) is searchable in Talent Search but is not
  a filter option there. Commits: student-node DEV 0ccf8307 / UAT 5c6b192e; fastapi DEV 0de85c1 / UAT d773ece;
  corporate-node DEV 608320df / UAT ff2a8f95. UAT proof 2026-12-15: Jershini c1627848 → 20 skills added, 6 unmatched,
  talent row 20 skills, version 2, Talent Search "Jira and Power BI" finds her.


## 2026-11-26 fixes: stage names, JD headings (DEV + UAT; PROD pending)

- **A stage needs a name.** The evaluation builder (Quick Evaluation step, Setup evaluation dialog, wizard step) counts
  an unnamed stage as unfinished: Continue / Setup Now / Save stay off with "Name the untitled stage to continue.", and
  the empty Stage name field is marked invalid (required, max 200 like the server). Before, Continue let it through and
  Start evaluation failed with "stages[0]: name is required" (UAT role f394f7d8).
- **JD headings after the lists get their own section.** `components/jobs/jd.ts` `splitJd`: after "Responsibilities" /
  "What we're looking for", a heading-only line ("Benefits:", "## Perks", "**Why join us**") starts an `extras`
  section shown under its own title (wizard preview + public apply page). Before, "Benefits:" and its lines showed as
  bullets under "What we're looking for". Intro text before the lists is unchanged.
- corporate-react-v2 UAT `04b7255` (with the sheet preview, see bulk-candidate-upload.md).

## 2026-12-04: JD section headings without a colon (DEV + UAT; PROD pending)

`components/jobs/jd.ts` `splitJd` (Create role preview, Edit JD reorder, public apply page):
- **"Mandatory / Essential / Key / Minimum / Basic / Core / Job Requirements"** start the requirements list
  ("What we're looking for"), with or without a colon. Before, `REQ_HEAD` only matched headings *starting* with
  "Requirements" etc., so "Mandatory Requirements" and its bullets showed as more Key responsibilities (sprint ticket
  "9. Job Description – Entered content does not match role page preview").
- **Other headings without a colon get their own `extras` section** inside a list: a whole-line bold line from the JD
  editor (`<b>Benefits</b>`), or a short non-bullet line (≤ 40 chars, no `. : !`, optional trailing `?`) when the list
  above uses `- `/`•` bullets and more content follows — e.g. "Benefits", "Perks & Benefits", "Why join us?".
  Still read as items: lines in a list written without bullets, the JD's last line, and `Key: value` lines
  ("Work location: Chennai"). `joinJd` round-trips these sections unchanged.
- Tests: `tests/role-jd-sections.test.cjs`. corporate-react-v2 DEV `91aad00f` + `1f505f1c`, UAT `76feb34b` + `9c991c16`.

## 2026-12-08: JD lines with only formatting tags are not bullets (DEV + UAT; PROD pending)

The JD editor leaves lines holding only tags (`<b>`, `</b><b>`, `</b>`) when bold is toggled on a blank line.
`splitJd` read each as a list item, so the public apply page showed empty bullets (PROD role `09719c54…`, Pranitya
Wealth — that row's `description` was cleaned by hand on PROD on 12-08; backup on pl-v2-app
`~/role-09719c54-description-backup-20261208.txt`). Now a line whose `jdPlain` is empty is not an item: its tags are
carried onto the next line with words (after its bullet marker; empty pairs like `<b></b>` / `</b><b>` dropped), so the
heading after it keeps its bold in `RichJd`. Test in `tests/role-jd-sections.test.cjs`. corporate-react-v2 DEV
`760cf064`, UAT `ba42d490`. Stored JDs are not rewritten — other roles with these lines render fine once the release
reaches PROD.

## 2026-12-16: JD preview shows the JD as written (DEV + UAT; PROD pending)

`components/jobs/jd.ts` `splitJd` / `joinJd` + `JobCard` (Create role preview, Edit JD reorder, public apply page):
- **Headings are shown as the JD writes them.** `JdSections.titles` keeps each section's heading text
  ("Responsibilities", "Must have", "About the role"); the card shows those. "Key responsibilities" /
  "What we're looking for" / "About the role" are only the fallback when the JD has no heading. `joinJd` (Edit JD
  reorder) writes the JD's own headings back. Before, every JD was re-titled with the app's names.
- **A second list heading is its own section** ("Requirements" then "Must have" → two sections).
- **A short line alone between blank lines, over a block of 2+ lines, is a heading** even in an unbulleted list —
  e.g. "Good to have". Before, "Good to have" became a bullet inside the requirements list and its lines were merged
  into Must have. Unbulleted short items separated by blank lines ("Python\n\nSQL") still stay items.
- **Text above an explicit "About the role" heading stays above it** (`JdSections.lead`, e.g. "Location: …" first),
  shown above the sections; before, it was put under the About the role title.
- **A line that is only a label ("Location:") renders bold** (`boldLabels`, display only — the JD text is not changed).
- Tests: `tests/role-jd-sections.test.cjs`, `tests/jd-sections.test.ts` (`npm run test:jd-sections`).
  corporate-react-v2 DEV `0e96d33c` + `f3b4ca39`, UAT `bddebddb` + `8e20b157`. Stored JDs are not rewritten.

## Closing a moved-off round's link is best effort (since 2026-11-26, DEV + UAT; PROD hotfix ready)

> Since 2026-12-11 a move to a later round no longer closes the old link — see "Moving a candidate back". This section
> still applies to the closes that remain (move back, Not selected, Offered, role closed).

Moving a candidate off a round calls admin-node `POST /assessment/candidateAccess` (corporate-node
`services/evaluation/adminNode.setCandidateAccess`, from `dispatch.closeStageAssessment` / `reopenStageAssessment` and
`roleAccess`) so the old round's link stops working. PROD admin-node `release-v1.43` does **not** have that route: it
was reverted on 2026-11-18 (`fc8b5cc`) with the attempt-integrity hold, because it writes `valid_until` and reads
`integrity_retry_of_id`. On PROD every move off a round therefore failed with "admin-node /assessment/candidateAccess
responded 404: Route POST:/assessment/candidateAccess not found" — the new stage's dispatch was created but jrsm was not
synced, so the row kept its old status (Digital Marketing Manager 0a233035, a Mix & Match reject moved to AI Interview).
Now a 404 from that route is logged and skipped (the old link stays open, as before 2026-11-06); any other admin-node
error still fails the move. `AdminNodeError` carries `.status`. Remove the 404 branch once PROD admin-node ships the
route with attempt-integrity. corporate-node DEV `082b01b0` / UAT `8967bbac`; PROD branch `release-v1.43-hotfix-7`
(`f4a7ec61`, local, not pushed).

## Campus invite sender: PluginLive email for corporate users, own Gmail only for PluginLive users (since 2026-12-14, DEV + UAT; PROD pending)

Replaces the Gmail-only rule below for who sends. Every v2 campus mail (Publish, Manage institutes › Invite / Add new
institute, Send reminder) now picks its sender **on the server** (`helpers/roleInviteEmail.resolveFromAccount`):

- **Normal corporate user** → always the **PluginLive account**: user-management `POST /notification/bulkEmail?wait=true`
  → Mail-Server, From address `EMAIL_SENDER` (`mandate@pluginlive.com` on DEV + UAT), From name **`PluginLive`** (since 2026-12-22,
  corporate-node DEV `7556b3bb` / UAT `56ceb25c`, PROD pending; before it was `<First Last> (<Company>)`, which made the
  mandate-account mail look like it came from the recruiter), Reply-To the recruiter. No Gmail needed. Whatever the client sends (`fromAccount: "own"` included) is ignored.
- **PluginLive user** (auth profile has `pluginlive_id` or an `@pluginlive.com` email, `helpers/pluginLiveUser`) →
  their own Gmail by default (the old path below, `GMAIL_NOT_CONNECTED` still applies), or PluginLive when they pick it.
- Choice: `inviteTemplate.fromAccount = "own" | "pluginlive"` (stored on `job_roles.invite_email_template`, used by Publish
  and invites; any other value → 422 / dropped); a reminder takes `body.fromAccount`, else the template's. Saving a
  reviewed template without `fromAccount` resets it to the default.
- **Gmail is asked for only when it is the sender** (since 2026-12-16; corporate-react-v2 DEV `2d6e78ab` / UAT `d336d370`). Floating with campuses, Manage Invites Invite / Send reminder / Add new institute used to demand a Gmail connection whatever the sender. `lib/gmailConnect.senderNeedsGmail(fromAccount)` mirrors `resolveFromAccount`: only a PluginLive user (check-in or `@pluginlive.com`) whose template is not `pluginlive` must connect Gmail; corporate users and a "PluginLive account" pick never are. Reminders follow the role's template. The From cards are shown to the same users (check-in or `@pluginlive.com`).
- **The wizard / Manage Invites From cards send it** (since 2026-12-16; corporate-react-v2 DEV `9a17caec` / UAT `87fc9f4d`, corporate-node DEV `49f49264` / UAT `c81975e8`). Before, `InviteTemplateModal` saved only `{ subject, body, cc }` and the role save's `vInviteTemplate` rejected `fromAccount`, so a PluginLive user who picked "PluginLive account" in the wizard still sent from their own Gmail. The dialog now saves `fromAccount` (internal admins only) and reopens on the saved choice. Roles floated before keep their stored template (no `fromAccount` → own Gmail) until it is saved again.
- `?wait=true` (user-management `sendBulkEmailNotifications`) waits for the mail server: 200 `{sent, failed}`, **502**
  when nothing was accepted, **422 "Recipient suppressed …"** when the provider refused every mail as an earlier bounce
  or complaint. Without `?wait` the endpoint stays fire-and-forget for its other callers (student-node,
  corporate-node-v2, old_std_node). A refused PluginLive send throws, so the campus is not marked emailed.

**Manage Invites "Invalid email" (`status: "bounced"`).** New column `corporate.job_role_institute_map.email_bounced_at`
(DB-Scripts `Corporate ATS v2 Roles Integration/20261214T144925Z__roles_v2_invite_email_bounced_at.sql`; DEV + UAT
applied, PROD pending — run before the corporate-node release, Prisma selects it). Set when an invite / publish /
reminder mail gets the 422 above (`RecipientSuppressedError`, `RoleInstitutesV2.setEmailBounced`); cleared by the next
successful send. `toInvite` returns `bounced` only for a still-pending (`invited`) campus. A refused reminder answers
422 `{ bounced: true }`. Limits: only OCI suppression-list refusals on the PluginLive path, and only when every
recipient (CC included) is refused; a first-time bad address is accepted and bounces later unseen (Mail-Server has no
async bounce feed); own-Gmail sends are never marked.

**Invite rows carry `state`** (`ic.state`, Manage Invites State filter / "State · Tier · City").

Frontend: the From choice cards (DESIGN `InviteTemplateModal.tsx`, `feature/unified-ai-interview-rounds`) are **not on
DEV/UAT yet** — until then PluginLive users always send from their own Gmail and the modal's "connect Gmail" warning
still shows for everyone. Code: corporate-node DEV `6b77c962` + `9cb329e5` / UAT `bac5b361` + `7249568b`;
user-management-node DEV `41a69dd` + `0eed0d4` / UAT `d41713b` + `69f0f3d`. Tests `test/roleInviteSender.spec.js`,
`test/handlers/bulkEmailWait.spec.js`.

## Campus invite emails go out from the recruiter's own Gmail (2026-11-27 – 2026-12-14; now only for PluginLive users, see above)

As v1 Role Links' "Send Email": every v2 campus mail — invites on Publish (campuses picked in the wizard), Manage
institutes › Invite / Add new institute, and Send reminder — is sent from the signed-in recruiter's Gmail, not from
`mandate@pluginlive.com`. corporate-node `helpers/roleInviteEmail.emailCampus` → `UserService.sendGmailAsUser` →
user-management `POST /gmail/sendRoleEmail` (v1's endpoint; the per-user encrypted Google refresh token
`user_management.users.google_refresh_token_custom_email`). It posts with the **recruiter's own JWT** from the request
(RestClient pins SYSTEMJWT, which would look up the system user). No PluginLive fallback, as in v1: a recruiter who
has not connected Gmail gets `GMAIL_NOT_CONNECTED` — invite returns `gmailNotConnected` and stops mailing, remind
answers 409, publish stops mailing. Recipients, wording, links and CC are unchanged.

corporate-react-v2: before sending, `lib/gmailConnect.ensureGmailConnected` checks BFF `GET /api/gmail`
(auth `gmail/isAuthorized`); if not connected it opens Google's consent screen in a popup (BFF `POST /api/gmail` →
auth `gmail/auth/start`; URL must be `https://accounts.google.com/…`) and re-checks when the popup closes. A user who
connected in v1 is not asked again. Closing it without connecting: "Connect your Gmail to email campuses — invitations
go out from your own mailbox." and nothing is sent. Gmail / Google Workspace only (as v1); Outlook/Zoho users cannot
send. Callbacks: `https://api-auth.<env>.pluginlive.com/auth/google/callback` (must be an authorised redirect URI on
the Google OAuth client; PROD had 5 connected users on 2026-11-27). corporate-node DEV `ec0d4477` / UAT `9ee71270`;
corporate-react-v2 DEV `97e6178` / UAT `4d1d3ad`.

**Subject encoding (since 2026-11-30, DEV + UAT; PROD pending).** user-management `helpers/googleCustomEmail.sendGmailAsUser`
wrote `Subject:` as raw UTF-8, so clients read non-ASCII as Windows-1252 — the default invite subject "Hiring at …:
<role> — invitation for <campus>" showed `â€"` for the em dash (also ₹, Tamil/Hindi, emoji; affects v1 Role Links'
Send Email too). Now `encodeHeader` writes RFC 2047 `=?UTF-8?B?…?=` encoded words (10 code points each, ≤75 chars,
folded); ASCII subjects pass unchanged; CR/LF become a space (no header injection). Mails already sent keep the
symbols. user-management-node DEV `f9e9823` / UAT `737b734`; test `test/helpers/gmailSubjectEncoding.spec.js`.

## 2026-11-27 fixes: big roles, bulk actions, Gmail reconnect (DEV + UAT; PROD pending)

- **Role page loads every candidate.** `useApplicants` used to read one page of 1,000, so a bigger role (PROD Operating
  Engineer Trainee, 3,062 applied) showed Total candidates / pipeline bar / table capped at 1,000. It now reads every page
  (limit 1000, pages 2… three at a time; order `applied_at DESC, id` is stable; de-duped by id). UAT check: 1,582-applicant
  role → 1,000 + 582, no overlap.
- **Bulk actions over 500 go in batches.** corporate-node caps every bulk applicant call at 500 (`MAX_BULK`: move, delete,
  fitness, resend, …) — Select all → Move on 1,000 failed "moves must hold 1 to 500 items". `ApplicantsTab.mutate` now
  splits any `moves` / `submissionIds` / `applicantIds` / `changes` list over 500 into sequential calls and reports one
  total (`bulkBatches.ts`); a failure mid-way says how many went through and reloads. Selection itself has no cap.
- **Bulk calls go 50 at a time (since 2026-12-22, DEV e276535b / UAT 14b14b8c; PROD pending).** A move into an
  assessment round sends each invite inline (~0.4 s per candidate), so a 500-batch took ~3.5 min; the gateway cut it at
  ~60 s (504), corporate-node still moved all 500, and the screen stopped before the next batch (UAT Client demo
  corporate: Select all 580 → only 500 moved). `BULK_MAX` in `bulkBatches.ts` is now 50 (~20 s per call); the server
  cap stays 500. Side effect: the server-held Undo (`atsUndoWindow.holdAll`) only holds actions of ≤ 50 candidates;
  bigger ones use the browser Undo window and then go in 50s. Stop-gap — the real fix is corporate-node moving first and
  sending invites in a background job, after which `BULK_MAX` can return to 500.
- **Dead Gmail connection = reconnect.** A saved Google token Google no longer accepts (`invalid_grant`: revoked/expired)
  made invites fail silently while `gmail/isAuthorized` still said connected (UAT Front line sales c83e8c73 "Not emailed").
  user-management `checkGmailAuth` now asks Google for an access token: `invalid_grant` → token cleared, `authorized:false`
  (so the consent popup shows before Publish/Invite); other failures keep the user connected. `sendRoleEmail` clears it too
  and answers 400 "not authorized for Gmail (connection expired…)". corporate-node maps `invalid_grant` to GMAIL_NOT_CONNECTED.
- **"Not emailed" campuses can be emailed at once.** The bell reads "Not emailed yet — send the invite email…", and a
  successful send marks the campus emailed. (Since 2026-12-16 there is no 1.5-day wait for any campus — see
  "Manage Invites, campus directory, AI Suggested and Screening Auto-Pilot (2026-12-16)".)
- Commits: corporate-react-v2 DEV `cbfba1d` / UAT `1156e95`; corporate-node DEV `59129c66` / UAT `e09ad08e`;
  user-management-node DEV `b3ae625` / UAT `860865e`.

## Publish email follows the Invite template dialog (since 2026-11-27, DEV + UAT; PROD pending)

The wizard's Invite template dialog pre-fills a default ("Hiring at <company>: <role> — invitation for [Institute name]",
"Dear Placement Officer, <company> is hiring for <role> …", role / company / location / compensation / apply-by lines).
"Save & continue" on an unchanged default saved nothing (`onSave(null)`), as did never opening the dialog, so
`invite_email_template` stayed null and Publish fell back to corporate-node's old v1 copy ("Job Opportunity for
Students - Application Form …") — UAT role 19c448ce. Now, with campuses picked and no saved edit, the wizard's submit
sends the dialog's default for this role (`InviteTemplateModal.defaultTemplate`, company from `/api/me/corporate`); it is
saved on the role, so later Manage institutes invites and reminders use it too. corporate-node `inviteCopy`'s fallback
(roles with no template, e.g. older ones) uses the same subject/body without the terms lines. corporate-node DEV
`53b2717a` / UAT `f471a421`; corporate-react-v2 DEV `bdb286a` / UAT `db84ecd`.

**Show CTC off hides pay in campus mails (since 2026-12-03, DEV + UAT; PROD pending).** With the role's `show_ctc =
false`, the wizard / Manage Invites default invite and the reminder default leave out the *Compensation* line, and
corporate-node `emailCampus({ showCtc })` strips any `Compensation:` / `CTC:` / `Stipend:` / `Salary:` line from the body
before sending — so a template saved before the toggle was turned off doesn't leak it either. All three send paths
pass it: publish / large invite (`RoleWriteService`, from the job_roles row), Manage institutes invite and reminder
(`getRoleContext` now returns `showCtc`). corporate-node DEV `c7d3b628` / UAT `df9a1bc7`; corporate-react-v2 DEV
`4728f7ba` / UAT `51243fd6`.

## Invite review, application deadline, assessment start (since 2026-11-27, DEV + UAT; PROD pending)

Design port (corporate-react-v2 `4c4d472` + `18dbf3f`, Abhimanyu) plus the backend wiring of its B1–B3:

- **Manage Invites → Invite → "Review the invite email".** Invite opens the invite-template dialog (CC, subject,
  body) prefilled from the role's saved template (else the default for the role); **Send email** sends exactly what is
  on screen as `inviteTemplate` on `POST …/institutes`. corporate-node `parseInviteTemplate` checks it (subject ≤ 200,
  body ≤ 10,000, CC ≤ 10 valid emails → 422), saves it as the role's `invite_email_template` (merged, wizard campus
  picks kept) and uses it for this send — later invites/reminders match. Mail goes from the recruiter's own Gmail.
- **Screening → Application deadline** (`stage.config.applicationDeadline`, yyyy-mm-dd) **is the role's apply-by
  date.** `WorkflowService.saveWorkflow` calls `RoleWriteService.setApplicationDeadline` before saving: `job_roles.end_date`
  = that day 23:59:59.999 IST (the existing close rule: RoleIntakeV2 `hasEnded` → apply page "ended"), Tally form close
  dates synced; a past day or one before the start date → 422. `editRole` mirrors an apply-by change back onto the
  Screening stage (`mirrorDeadlineToScreening`, only when the stage already has a deadline). Last edited wins.
- **Assessment stage → Assessment start** (`stage.config.trigger` = `{ afterDays?, time? "HH:MM" }`, IST).
  `dispatchToStage` (assessment kind, not `ignoreTrigger`) writes a `stage_dispatches` row with status `scheduled` and
  `external_ref.scheduledFor` instead of sending (`scheduledStart.scheduledStartOf`: N days after at HH:MM; time only →
  next HH:MM; days only → N×24 h). The 5-min `advance.role` pass (`advance.sendDueScheduled`) sends due rows only to
  candidates still on that stage and not closed. No schema change. UI: "Scheduled — link goes out at the set start time".
  **Editing the start re-times waiting links** (since 2026-12-03, DEV + UAT; PROD pending): saving a live workflow
  (`onWorkflowUpdated` → `advance.rescheduleWaiting`) recomputes `scheduledFor` for every `scheduled` row from when the
  candidate reached the stage (`external_ref.queuedAt`, else the row's `updated_at`); a start now in the past or
  removed is due on the next pass. Only rows still `scheduled` are touched (`roundsRepository.retimeScheduledDispatch`),
  so a link already sent is never re-sent. Before, an edit left waiting links on the old time (PROD 2026-12-03:
  queued for 21:00, start changed to next day 10:08, link still went at 21:00).
  **Candidates are told the opening time at once** (since 2026-12-14, corporate-node DEV `d72b4c82` / UAT `a7fb2625`;
  PROD pending): when a row is written `scheduled`, `evaluation/scheduledNotice.sendScheduledNotices` emails each
  candidate "Upcoming assessment: <stage> — <role> at <company>" with the IST opening time ("we will email you the link
  then"); a re-time that moves the start to a new future time sends "New start time: …" only to rows actually re-timed
  (none when the start is now past/removed — the link itself goes on the next pass). PluginLive sender shown as the
  company (`fromName`), user-management `/notification/bulkEmail` in chunks of 100, best effort (a mail failure is
  logged, never fails the move). Email only, no WhatsApp, no link in it. Before, the first mail was the link at the
  start time, so a future start left candidates hearing nothing.
- Commits: corporate-node DEV `68c4f36f` / UAT `81f7a284`; corporate-react-v2 DEV `e3d16eb` / UAT `53d64f4`,
  `40edc78`, `46f9615`.

## Apply page: College field only with invited colleges (since 2026-12-01, DEV + UAT; PROD pending)

The general apply link of an on-campus role asks "College" (dropdown of invited colleges + college search + "Others") **only when the role has invited colleges** (`invitedCampusesToAsk`, corporate-node `RoleApplyService.js`, DEV `c6dffed1` / UAT `ef901ac0`). With none invited, `GET /public/roles/v2/:id/apply` returns `collegeSearch: false`, `campuses: []`, the frontend hides the field, and submit skips the college check — such applicants have no college recorded. Off-campus roles and per-college (`?c=`) links are unchanged. Before this, an on-campus role with no invites showed a required College dropdown holding only "Others". Test: `test/roleApplyCollegeAsk.spec.js`.


## Candidate list loads from the server, 50 rows at a time (since 2026-12-07 DEV, 2026-12-08 UAT; PROD pending)

Replaces the 2026-12-02 progressive load (the browser no longer holds the whole list). PRD:
`pl-uat-public-docs/prds/PRD-roles-v2-server-side-applicant-list.html`. Same screen; only new UI is the bulk bar's
**"Select all N matching"**.

**How it works.** The corporate-react-v2 BFF (Next server) keeps a short-lived copy of each open role's whole list and
runs the *same* TypeScript rules the browser used to run, so results cannot drift from before:

- `src/lib/roles/applicantSnapshot.ts` — per-role copy (`corporateId:roleId`), built from corporate-node
  `GET …/roles/v2/:roleId/applicants?all=1` (one call, no facets; corporate-node caps it at `ALL_CAP` 50,000 and the
  BFF pages on past that or on an older corporate-node), plus `GET …/roles/v2/:id` and `/evaluation`. Every request
  first re-authorises with the caller's token (`applicants?page=2&limit=1`); a changed applicant count rebuilds.
  Freshness: plain read ≤ 20 s (TTL); 20 s–5 min serves the copy at once and rebuilds in the background;
  `fresh=1` (recruiter's own action) rebuilds unless a build is running / < 3 s old; `fresh=live` (live SSE event)
  reuses ≤ 15 s — a busy role costs at most one rebuild per 15 s. Concurrent callers share one build. LRU 20 roles per
  Next process, ~1 KB per applicant (ponytail: move to corporate-node SQL / shared cache past tens of thousands).
  **Several replicas (PROD runs 2 pods) — `since`/`covers`:** each pod keeps its own copy, and a stage move keeps the
  applicant count, so the pod that didn't serve the post-move refresh used to keep serving its mid-move copy (PROD
  2026-12-18: 49 moved, list showed 18 / 31 again until a page refresh). Every view reply now carries `covers` (server
  time the copy is current to: its build start, or the `since` it was rebuilt for). After the tab's own change
  (`fresh=1`) the browser remembers that `covers` per role and sends it as `since` on every later view read and on
  Select all; a pod whose copy doesn't cover it rebuilds once. Skew-safe (a rebuild covers `max(now, since)`); a
  `since` more than 5 min ahead of the pod's clock is ignored. Live events (`fresh=live`) don't raise `since`, so
  another recruiter's change can still lag ≤ 15 s on the other pod. (`forgetRole` removed — it was never called.)
  Since DEV `6e99fd3f` / UAT `a237a031` / PROD `v2-release-bd1323e8` (2026-12-18, infra `b5ffb14`); two-pod check `~/scripts/rv2-since-check/check.sh` (DEV box).
- Pure rule modules shared by browser and BFF: `roles/[id]/_applicantView.ts` (view context, segment, search+filters,
  sort, keyset cursor `[sortValue, appliedAt, id]`, summary), `_components/applicants/roleFilters.ts` (filter rules +
  `filterFacetsOf`: option counts against the other filters, one pass per filter instead of per option),
  `_components/roleKpis.ts` (KPI digest).
- `GET /api/roles/:id/applicants/view?s=<JSON {search, filters, sort}>&cursor&limit(≤1000, default 50)&summary=1&fresh&since`
  → `{ total, matching, applicants, nextCursor, covers, summary? }`; summary = `segments` (pipeline bar), `facets` (filter
  panel), `kpi` (KPI cards), `institutes` (institutes drawer counts). Bad JSON/filters → 400.
- `POST /api/roles/:id/applicants/selection {s, since}` → every matching candidate (answers/profile/rationale stripped) for
  "Select all N matching"; bulk actions then go through the existing endpoints in 500-id batches; export accepts it
  all. `{only: "emails"}` → emails for Add candidates' duplicate warning (loaded only when that drawer opens).
- Browser: `useApplicantView(roleId, view)` (page owns search/filters/sort); new view = new first page (250 ms
  debounce), sentinel loads the next 50; a refresh asked for during a load waits for it (one refresh after), never
  aborts it — on a 12k role live events every few seconds otherwise restarted the ~20 s load forever. Filter/search/sort
  change clears the selection. Evaluation page still uses `useApplicants` (whole list) — not migrated yet.

**Measured on a 12,372-candidate DEV load-test role** (old → new): first download 14.9 MB / 13 calls → 0.17 MB / 1;
browser frozen 9.1 s → ≤ 0.5 s; search 2.2 s (frozen) → 1.1 s; cold open 13.5 s → ~8.5 s (corporate-node building
12k rows ≈ 6 s), warm ~2 s; select-all ~1–2 s. Pipeline bar, KPIs and all 12,372 ids in order identical.

**Tests:** `tests/applicant-view-parity.test.ts` (30 filter/search/sort cases, paging, mid-scroll arrivals, counts vs
the old in-browser code) and `tests/applicant-snapshot.test.ts` (one call, fallback paging, freshness, stale serve, `since` across replicas)
both run in `prebuild`. Live kit: `~/wt/rv2-list/checks` (DEV box).

**Load-test role (DEV only):** "[LOAD TEST] 12k applicants" `e84cfbb2-05ed-40e4-8f0f-67767eacf26b` under DEV corporate
"Prabha Corporate Crew Chennai", invented candidates `loadtest+NNNNN@example.invalid`; remove with
`~/wt/rv2-list/loadtest/cleanup.sql`. Lesson: seeding applicants into a role with a LIVE workflow makes the cv-jd-match
worker score them (paid Gemini calls via fastapi `/resume-match/evaluate`) — create the workflow as draft and give
every row a non-null `ai_match_score` (`'{}'` = not screened) before making it live.

**Commits.** corporate-node DEV `55c4e33e` (export cap 5,000 → 50,000 + O(n²) fix) + `550b0bdc` (`all=1`) /
UAT `5db33fc2` + `44f31213`. corporate-react-v2 DEV `0414f558`, `27075bb5`, `394bee40`, `beacd695` / UAT `32a00df0`,
`d15ef80a`, `f05270ef`, `a272ba1b`; UAT also needed Raj's `c147b090` (refresh after upload enrichment) → UAT
`7b2ac55a`. PROD pending — ship corporate-node first, then corporate-react-v2.

## Rejecting from Applied (since 2026-12-03, DEV + UAT; PROD pending)

A dispatch row needs a stage, so Move → Not selected for a candidate in **Applied** (no current stage) files the
`rejected` row under the Screening stage or stage 1, marked `external_ref.rejectedInApplied = true`
(`advance.moveApplicants` → `dispatch.rejectApplicant({ inApplied })`). The candidate list (`RoleApplicantsV2`,
`IN_APPLIED_REJECT_SQL`) gives such a row no stage, so the table reads **Rejected — At Applied** and the row is not
counted under that stage; the activity event says stage "Applied". Before, it read "At HR Interview" (the first stage).
Moving the candidate back to a stage later works as before. corporate-node DEV `4a9a35aa` / UAT `84b0ca31` (same
commit carries the Quick Evaluation, Assessment start and general-link college changes above).

## Quick Evaluation roles have no sourcing (since 2026-12-03, DEV + UAT; PROD pending)

A Quick Evaluation role (`evaluation_workflows.mode = 'quick'`) evaluates the candidates the recruiter adds; it never
went through the sourcing steps (application form, invitations), so:
- **Apply link closed.** corporate-node `RoleIntakeV2.getApplyRole` returns `workflowMode`; `RoleApplyService.closedReasonOf`
  answers `closed` for a quick role, so `/v2/apply/<id>` reads "Applications closed" and a submit gets 409.
- **Role page:** no Share button and no **Manage Invites** in More actions (`HeaderActions.tsx`, `isQuick`).
- **Manage role** (`roles/[id]/edit`) is one step — Role details, then **Update role**; no Application form step.
  Sourcing + Evaluation roles are unchanged.

Apply page / create-role preview skills (`components/jobs/JobCard.tsx`): **+N more** is a button that shows every skill,
then **Show less** (before it was a plain label).

corporate-node DEV `88909856` / UAT `46c7bd19`; corporate-react-v2 DEV `4f33ac49` / UAT `01ff0387`. Browser check:
`~/jev-qa/checks/corp-quick-role-no-sourcing.mjs <quickRoleId> <fullRoleId>` (PASS DEV 8/8, UAT 6/6 — UAT's QA login owns
no quick role, so its role-page checks were DEV only).

## JD experience from a short brief (since 2026-12-03, DEV + UAT; PROD pending)

"Full Stack Developer with 6 YOE" → Generate JD with AI used to come out as Fresher, 0–1 yr: the drafter's rules
(corporate-node `workflowLookups.js` GENERATE_RULES) forbade any years-of-experience line, and the wizard's
`inferFromJd` (corporate-react-v2 `roles/new/_utils.ts`) read only "N+ years", "N-M years" and "minimum N years".
Now the drafter keeps a stated figure as an **"Experience: N years"** line (still never invents one), and `inferFromJd`
also reads "N YOE", "N years of experience" and "Experience: N years" → Experienced, N to N+2 years. corporate-node DEV
`f199f150` / UAT `f3cc0a7f`; corporate-react-v2 DEV `14294a4c` / UAT `717a19c7`. Browser check
`~/jev-qa/checks/corp-jd-generate-experience.mjs` PASS on DEV and UAT. UAT JD drafts take 18–28 s on gemini-3.8-flash
(task `pl/corporate-jd-generation`, 60 s limit); one of four test calls timed out at 60 s, since the gpt-6-luna fallback
is dead on UAT.

**Role title from a one-line brief (2026-12-03, DEV + UAT; PROD pending).** Typing "Full Stack Developer with 6 YOE" and
pressing Generate left the Role title empty ("Untitled role") or a bad guess ("Full", "Role assessment"):
`formatGeneratedJd` dropped the draft's first line (it repeated the typed brief) and the JD parser then guessed the
title. Now the drafter writes the job title alone on line 1 (GENERATE_RULES item 1) and the wizard sets the Role title
from it (`titleFromGeneratedJd` in `roles/new/_generatedJd.ts`, only when the title is still empty; strips an experience
qualifier). corporate-node DEV `b5e33f55` / UAT `e4074685`; corporate-react-v2 DEV `5d10a4ef` / UAT `5315ddc3`. The
browser check `corp-jd-generate-experience.mjs` now also requires title "Full Stack Developer", skills and no error toast:
PASS on DEV and UAT.

## Filter range sliders stay inside the pane (since 2026-12-04, DEV + UAT; PROD pending)

Filters → Score showed a horizontal scrollbar: the shared range slider's 20 px end handles sat centred on the bar ends,
10 px outside the filter pane. corporate-react-v2 `src/styles/ds/app.css`: `.nslider__track` / `.nslider__scale` are inset
12 px on each side, and `.fp-custom:has(.nslider)` (a filter tab holding sliders) gets 12 px side padding. Handles now sit
14 px inside each edge, no horizontal scroll. Applies wherever `NumericRangeSlider` is used (role Score filter,
Assessments page filters); list / search / tree filter tabs are unchanged. DEV `011b541b`, UAT `47074953`.

## Manage Invites institute search: state + Load more (since 2026-12-08, DEV + UAT; PROD pending)

Role page → More actions → **Manage Invites → Add institutes** (`roles/[id]/_components/InstitutesDrawer.tsx`, hook
`roles/[id]/_hooks/useInstituteSearch.ts`).

- **Search matches campus name, city or state** (was name or city). One clause, `CAMPUS_MATCH_SQL` in corporate-node
  `app/models/RoleWorkflowsV2.js`, feeds `searchCampuses` (enriched and `lite`) and `countCampuses`, so the create-role
  wizard's *Other colleges* tab also matches state. DEV: "tamil nadu" → 273 reachable campuses.
- **Paged, 50 a page.** Before, the drawer fetched `limit=12` and showed no count, so a search for "polytechnic"
  (32 on DEV) hid 20. Now `GET /corporates/:id/institutes/v2?search=&limit=50&offset=N` (BFF `/api/institutes`
  passes `offset`; handler clamps 0–5000; `lite=1` ignores it and still returns every match). The dropdown shows
  "Showing X of Y institutes" and a **Load more** button that appends the next page. Sort is
  tier, name, **id** (id added so offset pages are stable). A stale page from an older query is dropped.
- **Select all ticks only the loaded rows** — load more first to pick more than 50.
- Only *reachable* campuses ever appear: not deleted, active, and either onboarded with a contact email **or** mapped by this corporate with its own TPO (see the next section).
- Rows show "City, State · contact person"; placeholder "Search by name, city or state".

Commits: corporate-node Development `96fe6837` / UAT `db504541`; corporate-react-v2 Development `a299f989` / UAT
`c0182671` (cherry-picked). Ship both together.

## Sprint 44 QA fixes, batch 2 (2026-12-08, DEV + UAT; PROD pending)

corporate-react-v2 DEV `8e409e72..b7145087` / UAT `..713b29cd`; corporate-node DEV `989dbbea..fb854490` / UAT `..66b229d3`.

- **Edit role / Manage role, empty Educational qualifications** (corporate-react-v2 DEV `68794dc7`, UAT `ffeb28a3`): on a failed Continue the screen opens the first invalid field's section by `[aria-invalid]` — the qualifications multi-select (`ChipMultiSelect`) only sets `data-invalid` on its wrapper, so the error stayed inside the closed Additional inclusions section and Continue looked dead (UAT role 9ed23154, first edit of a role floated before qualifications existed). `firstInvalidField` also matches `data-invalid`, focusing the wrapper's aria-invalid input if any (stipend / CTC / marks unchanged), else its first control.
- **Edit role / Manage role**: validation covers only the sections the screen shows. A role floated before Educational qualifications existed has none; that check sat in the hidden Additional inclusions section and made Continue do nothing (no message, no request) — UAT role c9438c40 couldn't be republished. `editErrors` in `_hooks/useRoleEdit.ts`, test `tests/role-edit-hidden-errors.test.ts`.
- **Invitations**: the AI Suggested and Other colleges tabs keep their own search and count (`InstitutesPanel.tsx`).
- **Select all under a search** (shared `DegreeTree`: role Degree picker, candidate Location/State filters) ticks only the matching options; with no search, the whole group.
- **Degrees**: a degree with every active department picked is saved as the whole degree (`compactEligibility` always collapses, one DB query for the department list). Fixes "Select all shows 115, preview 52". Roles saved earlier as department lists show the partial count until saved again.
- **Create new role after Discard draft**: a `?resume=` for a deleted (or other company's) draft opens a blank wizard; Discard replaces the history entry.
- **Matched institutes' contact**: uses the invite sender's rule (`recipientsOf`): company POC → added contacts → `institutes_campuses.contact_email`. No more false "Contact missing".
- **Custom stage sections**: `configIssues` checks each section like the server (name, marks ≥ 1, whole minutes ≥ 1), so the stage loses its tick and "Still to set up" names e.g. "Section 2: time in minutes" instead of the bare 422.
- **Quick Evaluation role page**: 3 KPI cards (no Institute conversion / Applicant flow); empty list says to use More actions → Add candidates.
- **Add candidates**: sheet rows are editable like CV rows. An untouched sheet imports as its original file (all columns); an edited sheet imports as its rows through the built workbook (name, email, phone only — a note says so).
- **Scheduled stage invites**: the candidate drawer shows "Scheduled — link goes out <date, time IST>" (`scheduledFor` from `stage_dispatches.external_ref`); Resend on a scheduled candidate says when the link goes out instead of "not on an assessment round" (it does not send early).
- **Moved-back candidates**: per-round result columns ignore `stage_dispatches.status = 'moved_back'`, so a round the candidate no longer is in reads "Not sent". The invite itself is not cancelled (open question).
- **Reports**: recording players (Role Based, Communication, AI Interview full interview) open above the candidate drawer (`--z-dialog`); the AI Interview Hiring Recommendation shows the same verdict as Overview (recruiter override, else AI verdict).

Open (needs decision): candidate invite email preview before inviting; an "assessment scheduled" email at dispatch time for future-start stages.

## Manage Invites reminders: no filters (since 2026-12-17, DEV + UAT; PROD pending)

Kushal 12-17 ("329 invited, Send Reminder showed 256 — do not filter"). corporate-node DEV `8d33c5fd` + `3ffe9607` /
UAT `65abfb2a` + `63db35e2`; corporate-react-v2 DEV `b63a73e1` + `b011b090` + `694769b4` / UAT `48763c8e` + `d7531a71` + `c2739a5b`.
Ship corp-node first.

- **No applicants rule.** `RoleInstitutesV2.reminderBlockReason` blocks only a withdrawn campus (status -1); a campus
  that already sent applicants can be reminded. `InstitutesDrawer.reminderState` matches.
- **No @plugin.com filter.** `roleInviteEmail.recipientsOf` mails every valid address, including the campus master's
  placeholders (`sample@plugin.com`, `some.emaill@plugin.com`) — for invites (Publish / Add institute) as well as
  reminders. plugin.com has no MX record, so those mails are expected to bounce ("Invalid email" on the row). Kushal
  chose this knowingly. The drawer's POC "Available" and Send Reminder count = every campus with any email.
- PROD role 78aa1a20 (Industrial Trainee): 329 invited = 256 real-email + 10 with applicants + 63 placeholder-only;
  after this release Send Reminder shows 329.
- The 12-16 notes below that a campus with applicants is blocked, and the 12-16 placeholder filter, are superseded.

## Manage Invites, campus directory, AI Suggested and Screening Auto-Pilot (since 2026-12-16, DEV + UAT; PROD pending)

Kushal's 2026-12-16 asks. corporate-node DEV `f255feb1` + `4d5cbbe8` + `8051d537` / UAT `e5b154ba` + `d3841b9f` + `3e8589d4`;
corporate-react-v2 DEV `596249e5` + `7708bda4` / UAT `2ec7ba39` + `644cec4b`.

- **Reminders any time.** `RoleInstitutesV2.reminderBlockReason` no longer has a 1.5-day gap (`REMINDER_MIN_GAP_MS`
  removed): a campus can be reminded right after its invite or its last reminder. Still blocked: a withdrawn campus and
  one that already has applicants. The drawer (`InstitutesDrawer.reminderState`) follows the same rule.
- **Placement email = any real contact.** The drawer used to check only the campus's own `contactEmail`, so a contact
  added with the pencil (corporate contacts / POCs) still read "no placement email". It now checks every contact the
  reminder goes to (`contactsOf`). The bulk bar says "already have applicants" when that is the block.
- **Campus directory = every active campus.** `REACHABLE_CAMPUS_SQL` (Other colleges tab + Manage Invites → Add
  institutes, `GET /corporates/:id/institutes/v2`) is now only `c.deleted IS NOT TRUE AND c.is_active` — no `is_onboard` /
  `contact_email` gate. ~87k campuses (was ~1.6k); search ~240 ms on DEV; Select all still capped at 5,000 by the client.
- **Placeholder emails are never mailed.** Most of those campuses' master `contact_email` is a `@plugin.com` placeholder.
  `recipientsOf` (`helpers/roleInviteEmail.js`, invites + reminders) drops `@plugin.com` addresses, the directory search
  returns no `contactEmail` instead of the placeholder, and the drawer doesn't count one as a placement email. Inviting
  such a campus creates the invite row ("Not emailed"); add a contact in Manage Invites, then Send reminder emails it.
- **AI Suggested matches on the educational qualification** when the role picked no degree. `matchedInstitutes` falls
  back to `RoleWorkflowsV2.degreeStreamMapIdsForLevels(jr.qualifications)`: UG → `degree_type` UG, PG → PG + PHD,
  Diploma → DIPLOMA / P.G.DIPLOMA / P_G_DIPLOMA (not ITI), ITI → degree named "ITI". 10th / 12th match nothing.
  DEV: UG = 464 degree/department pairs, ~13k campuses (one response, see the AI Suggested size note above).
  A picked degree still wins.
- **Screening Auto-Pilot advances a strong fit with no CV.** `advanceScreening`: a candidate scored without a resume
  (form / profile only, `evidence_source` not `RESUME_*`) that is a strong fit now advances like anyone else; the reason
  adds "(Scored on the application form — no resume on file.)". A weak no-CV fit is **held**, never auto-rejected
  ("No resume on file — … held for the recruiter."). UAT check: role `70135117` (Inside Sales Executive) — 98/90/90/60%
  moved to HR Round on the next 5-minute pass, 44% and 38% held.
- **Screening Auto-Pilot works without a resume (2026-12-24, DEV 5e6580f2 + UAT 6dcd031c; PROD pending).** Jershini:
  Auto-Pilot only acted on candidates who uploaded a resume. Two changes in `advanceScreening`: (1) an unscored no-CV
  candidate (`hasResume` only reads `students.cv_url`) is queued to the AI match instead of being held "No resume on
  file" before scoring — the AI match scores profile + form answers and finds CVs sent to other roles; (2) a weak
  form-only fit is **closed** under Auto-Pilot like a CV-scored one (supersedes the 12-16 "never auto-reject no-CV"
  rule above). Reason text: "… (Scored on the profile and application form — no resume on file.)". Only
  `ai_match_status='no_resume'` (no CV, empty profile, no answers) is still held.

## Campus picker lists the corporate's mapped TPO colleges (since 2026-12-08, DEV + UAT; PROD pending)

> Superseded 2026-12-16 for the list itself: the directory no longer requires onboarded / mapped (section above).

Applies to both callers of `GET /corporates/:id/institutes/v2` (BFF `/api/institutes`): the create-role wizard's
**Other colleges** tab and **Manage Invites → Add institutes**.

- **Before:** only onboarded campuses (`is_onboard`) with a `contact_email` — 1,927 on PROD. Colleges a corporate
  mapped its own TPO for in `institute.corporate_institute_details.poc_details` (the per-corporate mapping sheets, e.g.
  Anand Group, 613 colleges) were hidden when the campus was not onboarded — 497 of Anand's on PROD.
- **Now** (`REACHABLE_CAMPUS_SQL` + `MAPPED_TPO_CTE` in corporate-node `app/models/RoleWorkflowsV2.js`): active,
  not deleted, and **(onboarded with a contact email) OR (this corporate has a `poc_details` entry with an email that
  is not `@plugin.com`)**. Count and list are per corporate (`countCampuses({ corporateId, search })`). Other
  corporates see nothing new. PROD estimate: Anand 1,927 → 2,412; corporates with no mapping unchanged.
- Each row's `contactPerson` / `contactEmail` is the mapped TPO (first non-placeholder POC, primary first) instead of
  the campus master contact (`searchInstitutes` in `app/services/evaluation/workflowLookups.js`).
- Invite recipients (`recipientsOf`, wizard publish, Manage Invites, reminders): since 2026-12-16 (DEV + UAT, PROD pending) the
  corporate's own `corporate.campus_placement_contacts` list alone when it has rows; otherwise `poc_details`, then the campus
  `contact_email` (see "Placement contacts and application deadline").
- **Data gotcha:** the campus master's `contact_email` is a placeholder for ~99% of non-onboarded campuses and ~79% of
  onboarded ones on PROD (`maskedmaill@plugin.com`, `sample@plugin.com`…). Since 2026-12-16 `recipientsOf` drops it. Removing `is_onboard` alone would list ~64k campuses, almost
  all unreachable — rejected; options and counts in
  https://bmv2bqg5gpcd.compat.objectstorage.ap-mumbai-1.oraclecloud.com/pl-uat-public-docs/prds/roles-v2-other-colleges-list-options-20261208.html
- State search does not alias old names: the master says "Odisha", Anand sheets say "Orissa" (0 results).

Commits: corporate-node Development `6455e4fb` / UAT `bd838edd`. Test `test/searchInstitutesMappedTpo.spec.js`.
Backend only. DEV check: a corporate with 6 mapped non-onboarded campuses 1,577 → 1,583; UAT 1,585 → 1,591.

## Application form: no length limit on questions or options (since 2026-12-08, DEV + UAT; PROD pending)

The form builder (`roles/new/_components/FieldCard.tsx`) cut a question label at 120 characters, and corporate-node
`validateQuestion` (`app/helpers/roleFormV2.js`) refused a question over 300 or an option over 200 characters. Both
limits are removed (recruiter request); only the request-body limit bounds the form, and still at most 200 options
per question. The builder card shows a long label on one line with "…" (full text on hover and while editing); the
saved form and the candidate's `/apply` page get the full text (stored as JSON in `job_roles.application_form_template`).

Commits: corporate-react-v2 Development `f2a63680` / UAT `cf738526`; corporate-node Development `5f39c0b6` / UAT
`c1a8acb1`. Ship both together.

Builder card preview after the limit was lifted (corporate-react-v2 Development `4ecfc4db` / UAT `257aa360`): the grey
"Candidate fills in their <label>" box repeated the whole label and spilled over the cards below. `candidateHint`
drops labels over 40 characters ("Candidate fills this in"); `.fb-field__input` is one line with an ellipsis and
`.fb-field__textarea` clips and wraps (`overflow-wrap: anywhere`). Both classes are used only by `FieldCard.tsx`.

## Sprint 44 QA fixes, batch 3 (2026-12-08, DEV + UAT; PROD pending)

corporate-node DEV `73dbc379`, `686d3095` / UAT `fdc139fd`, `fc6811d5`. No frontend change.

- **Public apply page shows the age range**: `PUBLIC_SETUP_KEYS` (`RoleApplyService.js`) now includes `ageMin`/`ageMax`, so `/v2/apply/<id>` "Who can apply" matches the create-role preview. Reverses the 2026-11-02 choice to keep age private; gender, open positions, marks and backlog limits stay private.
- **Applicant Institute fallback** (`RoleApplicantsV2.js`): invited / picked campus, then the saved campus name (unchanged), then the education row at the current course level, else the highest college-level row (PG → PG Diploma → UG → Diploma; never 10th/12th), then the college typed on the application form ("Other College Name", then PG/UG/Diploma/ITI college name). Fixes "—" for candidates who chose "Other". The export's "Select Your College" reads the same value, so those rows show the college instead of "Other". DEV: 10,676 of 23,378 applicants had an institute before and after; none changed.
- **Export End Month-Year**: a blank work end date with an answered start date exports "Currently working" (`exportAnswerCell`, same rule as the drawer's `isCurrentlyWorking`). "Currently working here" is stored as a blank end date, so an optional blank end date with a start also reads this way.
- **ATS dashboard without an ATS subscription** (ISS-mx8rnr7x2d0aa1): already fixed by corporate-react-v2 `a1e4286c` (2026-12-04, DEV + UAT + PROD): `useDashboardAccess` shows Application Tracking only with `modules.ats`, Assessment only with `viewAssessmentDetails`, All only with both; one view → no tabs.

## States come from the state master (since 2026-12-11, DEV + UAT; PROD pending)

A role could not be saved or published with Ladakh, Puducherry or "Dadra and Nagar Haveli and Daman and Diu" as a
location: 422 "Some locations are not known cities or states". The picker had its own typed list of states, and the
save check (`RoleWriteService.resolveLocations`) reads `user_management.states`, which had older names.

- **No typed list any more.** `LocationSelect` loads states with `useStates` (`GET /api/cities/states` -> corporate-node
  `/corporates/:id/cities/v2/states`). A failed load shows "Couldn't load states" with Try again; there is no fallback list.
- **Application form:** the State questions of PluginLive's templates get their options from the same master
  (`CorporateSavedAssetsV2.listStateNames` -> `pluginLiveTemplate(type, states)`). A form already stored on a role keeps
  the options it was saved with.
- **Save check** accepts only active master states. A city also matches its master alias when read from a JD
  ("Puducherry" -> city Pondicherry), instead of a hardcoded synonym.
- **Master data** was corrected by the script in `Infrastructure/master-data-dedup.md` ("State master").

Commits: corporate-node Development `80411868` / UAT `684442db`; corporate-react-v2 Development `dabb8aab` / UAT
`0cd91c8d`. PROD 2026-12-11: data script applied 14:37 UTC, services `a0f74b20` / `04f457f8`.
Guards: `tests/location-select-journey.test.cjs` (prebuild) fails if a state list is typed into the app again.

## Filter chat: AI read, word lists, short-answer matching, "what's there" list (DEV + UAT 2026-12-24; PROD pending)

The role page's filter is a chat box (`FilterChat.tsx`, replaced the filter panel 12-23). How it works now:

- **What's there** (no AI): opening the chat lists every filter with its number of values ("College 14 · Current
  city 8 · Notice period 3 · Work experience 0–2.5 yrs …", `_filterCatalog.ts`, built from the role's facets). Open
  one to see each value with its candidate count; click a value to apply it, click again to remove (search box past
  12 values). Range filters put an example sentence in the box. Questions like "which colleges are they from?" /
  "how many different notice periods" / "what can I filter by" open that list without an AI call.
- **A value nobody in the role has is still a filter (DEV + UAT 2026-12-28; PROD pending).** City, college, degree,
  skill, form answer and passing year are applied as asked, so the list shows the chip, "0 results found" and **"No
  candidates match"** with Clear all. "I couldn't find a filter in that" is only for things no filter covers ("who play
  cricket"). Before, the AI saw only the role's own values and called "from Mumbai" unsupported when nobody was from
  there. Stage, fitness, status and gender stay fixed lists. "Not from <city>" works (current city). "Freshers" =
  under 1 year or no experience on record; the panel's experience slider follows the same rule when its top is under
  12 months. "More than 3 years" is now 3y 1m and up (was 4y). "From <city>" checks the **current** city only.
  corporate-node 6f20d958, 33a71f93 / UAT aea0e7c4, a799dfd0; corporate-react-v2 2cf40a96 / UAT b71e9e10. Deploy
  corporate-node first.
- **AI read**: other sentences go to `POST /corporates/:cid/roles/v2/:roleId/applicants/ask` (corporate-node
  `RoleAtsSearchService`, gateway task `pl/corp-ats-search`, corporate-node key). The browser sends the role's
  filters as an attribute list (built-ins, every custom form question, email/name/phone); the AI returns
  requirements, never sees candidates. Reply cached in-process per role + sentence (1 day). On any failure the old
  word rules answer.
- **Form answers**: choice questions → list filter; number-like answers (CTC, notice days; "6 LPA" = 600000) →
  range; other answers → text. For text the AI returns a **word list** (python → django, pandas, numpy…; leadership →
  led, team lead, captain…) and a candidate matches any word (chip "contains python / django +3 more").
- **Short answers** (≥80% of a question's distinct answers ≤ 40 chars: company, designation, city): the browser
  also sends the distinct answers (`answers`, never shown to the AI); corporate-node sends them with the asked words
  to pg-vector-api-service `POST /api/v1/match-values` (local MiniLM ≥ 0.75 + exact / contains / acronym / trigram,
  no API cost) and turns the requirement into the role's own matching answers (TCS → "TCS Ltd", "Tata Consultancy
  Services"; Mumbai → "Bombay", "Navi Mumbai"). Matcher down → keyword filter. Env `ENTITY_MATCH_API_URL`.
- **Long answers**: covered by answer facts (next section). Facts the role doesn't have (and untagged
  applications) fall back to word lists.
- UAT: corporate-node b79ede42 (+ `ENTITY_MATCH_API_URL=https://vector-search.uat.pluginlive.com/api/v1/match-values`
  in `.env.uat`), corporate-react-v2 51ef00ce (incl. the 12-23 filter-chat/Invited port a9cb0823 and the Invited
  stage 1c98660d), pg-vector-api-service 83340ca, UAT gateway task `pl/corp-ats-search` (= `pl/talent-search`:
  gemini-3.8-flash → gemini-3.8-flash-studio → gpt-6-luna; fallback verified 12-24; aligned with DEV 12-25: gemini-3.1-flash-lite → gemini-3.8-flash → gpt-6-luna). DB script
  `Roles v2 Talent Search Invites/20261223T132127Z__talent_search_invite_source.sql` applied on UAT.
- Security note: the pg-vector service's admin API (`/api/v1/admin/*`) has no auth and is public on DEV.

## Long-answer facts: long form answers searched by meaning (DEV 2026-12-24 + UAT 2026-12-25; PROD pending)

Recruiters can filter on what long answers *say* ("worked in banking", "not comfortable with field sales", "used
Jira") without any AI reading answers at search time.

- **Fact list per question** (`pl/corp-answer-facts-design`): for each long question of a role (template PARAGRAPH,
  TEXTAREA answers, or INPUT_TEXT averaging ≥ 60 chars; url/email/phone/address/name questions ≤ 40 chars skipped)
  the AI makes up to 7 facts once — `yes_no`, `choice` (always with "unclear") or `tags`; always
  `activities_skills`, `organisations_sectors`, `experience_status`. The JD may only add a fact, never narrow a menu.
  Stored in `corporate.job_role_question_facts` (key role + labelKey, `source_hash` = question + JD). Made when a
  role is created/edited (fire-and-forget) or on first need; a changed question/JD remakes it and re-tags the role.
- **Tagging is event-driven**: `RoleIntakeService.upsertResponse` (Tally, PL apply page, bulk upload) only queues
  BullMQ job `answers.facts.one` (jobId `<roleId>~sha1(email)`, not awaited — apply is never slowed). The worker
  (`AnswerFactsService.tagOne`, `pl/corp-answer-facts-tag`) reads all the applicant's long answers in one AI call and
  saves `job_role_response.answer_facts` (`{labelKey: {fact: value|[values]}}`) with `answer_facts_src` =
  md5(response). Values outside the menu become "unclear" (+ up to 3 extra tags). Forms with no long answer save
  `{}` without AI.
- **Safety net + backfill**: job `answers.facts` every 15 min picks rows whose src ≠ md5(response) (and older than
  5 min), batches of 100, loops up to 8 min. 3 failed tries stop a row (`answer_facts_tries`). Heartbeats
  `roles-v2:answers.facts(.one)` in `corporate.job_heartbeats`.
- **Search**: the ask endpoint adds the role's facts as list attributes "Application form fact: <question> → <fact>"
  (values by count, ≤ 120 attrs); the AI returns a fact requirement (one per thing asked, negatives pick the
  negative value). crv2 applies it on `applicant.answerFacts` (MoreFilter kind `fact`, field `f:<labelKey>`);
  an untagged candidate fails a must.
- **Accuracy** (PROD answers, 14 queries, hand labels): word lists F1 0.39 → facts 0.76 (AI reading every answer per
  query 0.81 — rejected on cost). Before PROD: per-query scores + QA recruiter queries.
- Gateway: **same policy on DEV and UAT** (consistency): primary gemini-3.1-flash-lite → gemini-3.8-flash →
  gpt-6-luna, timeout 40 (`pl/corp-ats-search` same models, timeout 20). On UAT gemini-3.1-flash-lite was registered
  2026-12-25 (Vertex, location global, `vertex_credentials: /app/vertex-sa.json` — without it calls fail "default
  credentials not found" and silently fall back). corporate-node key granted; forced fallback verified both envs.
  UAT lists + tags were redone with it (4,658 rows, 0 failed, 122 lists). PROD: check the model is registered first.
- DB script `Roles v2 Long-Answer Facts/20261224T192813Z__answer_facts.sql` (DEV + UAT applied, PROD pending).
- Replies: models may send the bare fact list (gemini-3.5-flash-lite does) or tags without the `answers` wrapper —
  both accepted. A failed row waits 10 min (`answer_facts_at` = last try) so its 3 tries span sweeps; CV / resume /
  upload questions are never fact questions. UAT backfill 12-25: 4,656 / 4,658 rows, 87 with facts, 122 lists.
- Commits: corporate-node Development b673a02a…30d440f9 + 8aaa39c9 / UAT de992f36 + 3d24afd5; corporate-react-v2
  Development 7a12b002 / UAT 144c850d. Specs `test/answerFacts.spec.js`; `test/setup.js` forces the engine off in
  mocha so specs never queue real jobs.


## Application intake: Sheet or queue (DEV + UAT 2026-12-25; PROD pending)

Per role `job_roles.intake_mode` — `queue` is the default and every role is on it (DEV + UAT 2026-12-25); `sheet` is legacy. Queue roles hand applications to
form-data-normalization through `corporate.application_intake_jobs` + BullMQ `intake.dispatch`
instead of the Google Sheet (apply → searchable ~20 s vs minutes). See `application-intake-queue.md`.

## Education timeline: certifications and Class 10/12 years (DEV 2026-12-28, UAT 2026-12-29; PROD pending)

The role page's Educational Qualification cell / hover timeline reads `profile.certifications` and `profile.levelYears`;
corporate-node never sent either, so certifications never showed. `profileOf` (`app/models/RoleApplicantsV2.js`) now sends:
- `certifications`: `"Name · Issuer · Year"`, newest first, undated last, from the application's frozen
  `student.role_application_resume.courses` (live `student.resume` when `APPLIED_SNAPSHOT_READS` is off). Ordinary courses
  are in the same list and show too. Year known but no issuer → blank issuer slot (`"CFA Level II ·  · 2025"`): parts are read by position.
- `levelYears`: `{ "10th": "2018", … }` from education rows' `ended_on`, read in IST (many rows are 1 Jan 00:00 IST, the previous year in UTC).

No schema change, but PROD must have `student.role_application_resume` (its DB-Scripts header still says PROD pending): check before release.
Commits: corporate-node Development b96ca2f1, UAT a0b70c99.

## UAT release 2026-12-29 (PROD pending)

- corporate-node UAT `5fa1953a`, corporate-react-v2 UAT `51faf5d7`: edit a candidate (this application only, email locked once an
  assessment or training was sent), delete own note, notes for up to 50 candidates, screening status, Add candidates › Invited
  (emails the application link), undated certificates above the school entries.
- student-node UAT `f2a8ea16`: an existing student's new application fills blanks in their profile (off switch
  `EXISTING_PROFILE_MERGE=false`); proctoring finalize is skipped when proctoring was off.
- fastapi-ai-engine UAT `a330cd4b`: the CV parser reads each certificate's issuer.
- form-data-normalization UAT `bb604fcd`: see `Infrastructure/form-data-normalization.md`.
- Not released: Google Shared Drive changes, Job Readiness changes.
