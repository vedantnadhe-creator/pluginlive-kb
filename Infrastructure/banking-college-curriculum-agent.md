# Banking LMS — College curriculum agent

## Faculty recovery from an unsuitable textbook, V1.1.199

In **My Courses → Content → Lessons from textbook**, faculty select a permitted edition for the course. If that edition lacks coverage of the subject, bulk preparation stops after one source check and lists every affected topic. **Find or import another textbook** focuses the source search. Faculty can supply a searchable PDF from their device when a publisher blocks retrieval and confirm its usage rights. A problem limited to one topic allows the batch to continue with the others. Completed drafts and their review history are retained.

On UAT, a signed-in faculty member selected *OpenIntro Statistics* in the Generative AI elective and requested all five missing topics. The service returned one source correction, the screen listed all five topics, and no video request or draft change occurred. The four previously returned drafts retained their status. All four changed Edge files and 32 public routes and assets matched the deployed build. The UAT revision is `ba0505167`, the entry is `index-qoQQQ7aG.js` and the snapshot is `~/banking-sb/snapshots/20261227T174743Z`. [UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/ba0505167e6381a7fca23c6b99797c62f12fa02f)

Production serves `f68a8a6c9` with entry `index-CRQ8gthl.js`. For RGCMS **C2PE418 · Elective Course 1: Generative AI**, the release returned all seven unpublished drafts tied to the verified OpenIntro edition for correction. Their lesson and topic IDs and content fingerprints matched before and after deployment. The other 14 of the 21 topics have no draft. Faculty can use **Rebuild returned draft** for their own returned work and the bulk generator for missing topics after selecting a suitable textbook. Nothing from this course was published.

A signed-in production faculty member requested the 14 missing topics with the incompatible book selected. The UI listed all 14 after one HTTP 200 source correction, sent zero video requests, preserved all drafts and focused the replacement search. The app, four changed Edge files, 33 public routes and assets, and the independent HOD review function were verified. The release checks passed on both branches (327 UAT, 326 production). A PostgreSQL rehearsal exercised the faculty, HOD and student transactions and proved the data repair is safe to repeat. The repository-wide TypeScript diagnostics matched the respective V1.1.198 baselines byte for byte (38 UAT, 35 production). [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.199) · [Production faculty workspace](https://lms.pluginlive.com/journey/trainer?tab=my-courses)

The pre-deployment backup is `/data/backups/prod-before-faculty-source-v1199-20261227T175030Z` on the dedicated LMS v1 host. The database archive was decoded and all three archives passed SHA-256 verification. The database digest is `eca6a472f831d6a9ae27fa79e4bccb5e91e0e70839f1c73561b89c7419e7f761`. The activation rollback snapshot is `/data/backups/prod-v1199-20261227T175313Z`.

## Faculty bulk curriculum and lecture preparation, V1.1.196

In **Faculty Portal → My Courses → Bulk academic curriculum and YouTube videos**, choose the degree and department. Faculty see their assigned subjects. Department heads can also review the other subjects in their department. Bulk preparation reuses existing topic drafts, including titles that differ only by final punctuation. After an interrupted request, it checks whether the lesson or video decision was saved before asking for a retry. A subject needing a source or a retry has its own result.

Faculty can enter a start and end time when submitting a lecture segment for review. A student can open additional approved videos under **More lesson videos**. The existing maker, checker and source-evidence checks still govern publication.

UAT serves `01bdf14d5` with entry `index-D-sNY9mR.js`. In a temporary MBA Finance programme, faculty uploaded a syllabus and two textbooks. A separate HOD published two three-credit subjects. Bulk discovery returned one Harvard Business Review lecture for Industry Analysis and four IIT Roorkee lectures for Business Statistics. A second run reused the same results. The UAT backup is `20261227T131401Z`. [UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/01bdf14d50a4722467221468e9f8983174344351)

The same UAT run produced one lesson per subject with three evidence-checked questions each. An enrolled student could open both approved lessons and all eight video embeds. The reviewed Harvard Business Review and IIT Roorkee segments both opened at 02:00 and ended at 06:00 in the embedded player and the external link. The test removed its temporary college, accounts, uploaded files and generated lessons.

The production candidate builds on V1.1.195, requires no database migration and passed 257 automated checks. At the time of UAT verification the dedicated production host still served V1.1.195. [Production candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/572883d1cc633cae647f8bea24312ffacf419aa8)

## Faculty textbook lessons, V1.1.195

In **Faculty Portal → My Courses → Content → Lessons from textbook**, faculty can search by book title or subject and choose a matching, readable college copy. The selection carries through to lesson generation. A catalogue listing can supply a book reference. The generator needs readable pages from a permitted edition before it can create a draft. Faculty can specify the pages or let the generator locate them.

The curriculum agent uses the shared AI gateway. Invalid replies use a bounded retry, and a short quiz can be repaired while retaining questions that passed the evidence checks. Each saved draft includes the source book, lesson citations, three questions and a simulation for independent review. A missing or unsuitable source returns a correction to the faculty member.

UAT is on commit `35a2c9406`, served by `index-Bn6ff2-y.js`. The UAT snapshot is `20261227T091227Z`. A faculty test selected *OpenIntro Statistics* in the course and generated a draft on a temporary course with no offerings. Automatic page selection cited pages 18 and 32. A repeat request reused the draft. The test removed its course and generated records. A separate gateway check exercised the primary provider and a forced primary timeout with the backup provider. Both produced a cited draft. [UAT faculty courses](https://banking.uat.pluginlive.com/journey/trainer?tab=my-courses)

Production is on commit `a5ddaaacb`, served by `index-D3izAUol.js`. The recovery snapshot is `/data/backups/prod-v1195-20261227T091518Z`. This release builds on the V1.1.194 syllabus-approval fix and requires no database migration. All 275 release regression checks passed. A signed-in faculty member could open the syllabus evidence, search for *OpenIntro Statistics* and select the college's copy. The test generated a pending lesson, verified its citations on pages 25 and 32, checked its three questions and three simulation facts, and confirmed that a retry reused the draft. The temporary course and generated records were removed. [Production faculty courses](https://lms.pluginlive.com/journey/trainer?tab=my-courses) · [GitHub release source](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.195)

LMS v1 learners can restart narration after interrupting playback in Read or Board. This narration fix shipped on UAT at `b96dff7e5` and on PROD at `4e3e3966b`. The subject-first curriculum originally shipped on UAT in `a6711bd2e` and on PROD in v1.1.80. [LMS v1 curriculum](https://lms.pluginlive.com/academic-curriculum) · [GitHub tag v1.1.81](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.81)

SRM Python's 49 approved topic packages and their files are published in both environments.
Code: `bankingjobreadiness` — `supabase/functions/college-curriculum-agent`, `supabase/functions/_shared/curriculum-agent-checks.ts`,
`src/components/college/CurriculumAgentPanel.tsx`, `src/lib/curriculumAgentApi.ts`. Migrations `20261116150000_college_curriculum_agent.sql`,
`20261116160000_curriculum_agent_offering_link_no_fk.sql` (DB-Scripts folder *Banking LMS College Mode*).

**Quality controls** (source provenance, duplicate check, evidence-checked lessons, HOD maker-checker; see the section below) are
live on **UAT** (`e89cd43bb` + `69cf6c3ae`, 2026-11-18) and **PROD** (`release/prod-v1.1` `b831175c2`, tag `v1.1.27`, 2026-11-18, backup
`/data/backups/prod-20261118T045457Z`). Migration `20261118100000_curriculum_quality_controls.sql` is applied on DEV, UAT and PROD.

## Student topic activities in production, 27 December 2026

Banking LMS V1.1.192 went live at 06:24 UTC on the dedicated LMS v1 production VM. Commit `9d70beca95e660792301cd2fc0d75f92099713d6` includes the two subsequent V1.1.190 fixes for Robo Faculty, course simulations and access to section tests while the assessment catalogue loads. The production entry is `index-BjMZQXGT.js`. [Release source](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.192)

Faculty can choose from three MBA Finance and three Mechanical Engineering activities under **My Courses → Content → Topic materials**. A second HOD or academic admin reviews the activity for the section. Enrolled students find approved work under **Today → My semester progress → Topic activities**, **My Progress** or the corresponding syllabus topic. The production check finished with six available templates and zero approved sections after the two temporary cohorts were removed.

The public production site passed the following checks.

- A desktop Finance student and a mobile Mechanical Engineering student each completed three numerical experiments and case decisions. The first activity in each programme exercised the reviewed lecture timecodes, editable Excel import and PowerPoint download before and after the decision. Each learner could reopen saved work and received a different question when the one-week check became due. The test advanced only the first completed test record for each learner by 169 hours. Faculty could see each reassessment.
- A separately approved replacement kept each learner's earlier answers and exposed the second institutional lecture. Students could sign in through the candidate form, open their section tests, Robo Faculty classroom and both simulation tabs, and sign out. A mobile browser recovered the same saved activity after both a single failed startup download and an interruption that required manual reload.
- All 294 focused automated tests passed. Production matched the build on 23 public routes and assets. The production database transaction test verified independent approval, section access, private responses, version history and the weekly gate, then rolled back its fixtures. Cleanup checks found zero remaining test accounts, institutes, offerings, activities or responses. Two interrupted browser navigations were retried on an isolated test network. Video segment and player checks covered the configured embed. Streaming from external providers was outside this verification.

The single topic-practice migration is applied to DEV, UAT and PROD. The production database and post-deploy grants hook were checked after activation. The release has the same 35 TypeScript diagnostics as the preceding production revision. The older faculty syllabus-correction test still depends on `public.draft_college_unit_corrections(uuid,integer,jsonb)`, which is absent on the production baseline. [Applied database migration](https://github.com/PluginLive-Technologies/DB-Scripts/blob/b62b38825b523a05d51e85d4aed302b846fe5324/Banking%20LMS%20College%20Mode/20261226T192024Z__college_topic_practice.sql)

## Student topic activities for Finance and Mechanical Engineering on UAT, 26 December 2026

UAT [V1.1.192](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/bc68320d135f6454de1ba2a0b9bbb3165a44d8e8) includes [student topic practice](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/94fb71e640fc5a615993974adee6f25ab25103a3). The six faculty-selectable activities cover present value, project net present value, the cash conversion cycle, the first law for a closed system, constant-pressure boundary work and steady heat conduction through a wall.

- Faculty open **My Courses → Content → Topic materials**, choose a syllabus topic and select **Set up topic practice**. They can pair a numerical activity with a reviewed institutional lecture and an optional second perspective, set a viewing question and adapt a case they own or have permission to use. A different HOD or academic admin approves the activity for that offering.
- An enrolled student opens **Today** or **My Progress → My semester progress → Topic activities**, or opens the topic in **Academic Curriculum**. The activity offers a timecoded lecture when configured, a short written explanation, a prediction and an experiment. The editable Excel worksheet can be downloaded, edited and reimported for the same activity.
- The student inspects a case exhibit, submits a decision, reads the debrief and completes a follow-up. The four-slide PowerPoint includes the debrief after submission. A different question opens after 168 hours. Staff review results for their section. Students can resume a version already started after staff publish a replacement.
- The case slides and numerical exercises are original or faculty-authorised. Links point to institutional sources. The six templates are available to faculty. An activity appears for a real class after its section approves it.

The signed-in desktop MBA Finance and mobile B.E. Mechanical Engineering pilots completed all six activities on the public UAT release. Both students signed in through the candidate form and signed out. All 18 enabled menu destinations opened in each programme. One additional menu was locked by the fixture plan. Checks covered timecoded primary and alternate lectures, worksheet import, the case deck before and after a decision, resuming saved work, a new activity version and a different learner entering the replacement. The one-week test advanced only the temporary learner records by 169 hours. Both faculty views showed the resulting student evidence. Third-party streaming quality was outside the browser checks.

A mobile interruption during the initial dashboard download could previously leave the page blank. V1.1.192 retries a failed startup once and offers a manual reload if the interruption persists. A signed-in UAT browser recovered the same saved activity in both cases. The app passed 318 automated checks and the database transaction suite. UAT served `index-BVYnsN2I.js` from deployment snapshot `20261226T195800Z`.

The [database migration and release record](https://github.com/PluginLive-Technologies/DB-Scripts/blob/bc639950269fa76112678de94473b9339be300e6/Banking%20LMS%20College%20Mode/20261226T192024Z__college_topic_practice.sql) covers DEV and UAT. The UAT post-deployment grants hook preserves direct table restrictions after general grants. The two temporary institutes, their nine accounts and the practice records were removed after verification. The repository-wide UAT TypeScript check reported the same 39 diagnostics as its previous release. Production received V1.1.192 on 27 December.

## Faculty lecture previews and upload retries, 26 December 2026

**Programme Curriculum → Preview student view** opens an approved lecture with the same institution, start time and end time as the enrolled student sees. A stored segment of 04:00–12:00 gives both players a start of 240 and an end of 720 seconds.

**My Courses → Content → Lessons from textbook** keeps the YouTube URL, institution, official reference, rationale and timecodes after a rejected lecture review. Faculty can change the incorrect field and submit again. A segment requires both timecodes and must be 2–45 minutes long. A full lecture within the duration limit can be submitted with both time fields empty. The video becomes available to learners after the existing review and publication checks pass.

Under **Manual PDF upload**, a duplicate textbook keeps the form open for a replacement. When upload succeeds, the course closes the form and refreshes its source list. Programme Curriculum also refreshes the status of the submitted source. Faculty Today and the dedicated academic screens load their college data independently of the corporate candidate directory. [Release record](banking-job-readiness.md#college-faculty-curriculum-fixes-v11188-26-december-2026)

## Faculty simulation preparation on UAT and production, 26 December 2026

In **My Courses → Content → Lessons from textbook**, faculty select a permitted, processed PDF for their course. Changing the source clears the previous page range. The course and topic are checked against the selected pages before generation. A missing source, an unrelated book or a partial manual range gives the faculty member a correction on the preparation screen. The course retains its existing drafts.

The curriculum agent numbers the passages it sends to the model. It resolves lesson citations, checks each quiz answer's quote against its nominated passage, and constructs the simulation's three fact citations from those passages using the stored book ID. A successful generation saves one package for independent review, with three checked questions and a cited simulation. Opening a previously saved package reuses its ID. On UAT, the existing question-recovery step can replace missing questions against the same numbered passages without regenerating a valid lesson or simulation.

For the RGCMS Generative AI course whose only production textbook is *OpenIntro Statistics*, faculty need a permitted source that teaches the selected topic. The department reviewer can return an existing statistics-based draft. Its maker can then use **Rebuild returned draft** and select the relevant source. Publishing continues to require an independent reviewer.

The student usage tracker checks the current learner session before submitting a heartbeat and stops on sign-out or session replacement. Signed-in faculty can open course preparation without submitting a student heartbeat. [UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8816e9a41fa74ca024215c392ff184394f209296) · [Production revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/130f4f9c3397b27c66a953f7666012a01f303aa0)

## College journey release on UAT, 24 December 2026

The [GitHub UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/b07bb488cb7a995ac3025489afaab7a85feac111) includes the student semester dashboard, the direct Robo Faculty classroom and the faculty-reviewed lecture library. Redeploying this commit produced the same web entry, `index-DABpX6Gk.js`. The pre-deployment database, functions and web snapshot is `~/banking-sb/snapshots/20261224T044638Z` on UAT.

A temporary UAT Finance learner signed in, switched between two semesters, opened assignments, reached **Start class** in the selected Robo Faculty course and opened exam practice and the course-specific AI Coach. The test account and enrolments were removed. The database regression exercised five synthetic departments, faculty review, grading and principal access in a rolled-back transaction. All 62 focused release tests passed. The deployed academic function supports adding and reusing lectures, and the database still requires approved video review evidence for publication.

## RGCMS Data Analytics unit lectures (UAT, 23 December 2026)

Enrolled Semester 2 MMS students at Rajeev Gandhi College of Management Studies can open **Watch unit lecture** from any of the 34 teaching topics in **C2PE419 · Data Analytics & Visualisation**, in either Read or Board. Each of the 13 teaching units has one English lecture shared by its topics. The same reviewed mappings cover Finance, Human Resources, Marketing, Operations & Supply Chain, and Systems & Digital Business. Unit 14 is the internal assessment. [Find Types of Analytics on UAT](https://banking.uat.pluginlive.com/academic-curriculum?term=Semester+2&q=Types+of+Analytics)

Ten lectures are from IITs, one is from the University of Cambridge and two are chapter selections from Harvard CS50 SQL. The catalogue records the official source, learning focus and duration for each. All 13 passed the maker review, exact evidence check, independent checker and YouTube public embedding check. The one-time AI reviews cost $0.04024 across 40 requests. Learners opening the lecture incur no discovery or review calls. The player uses YouTube and needs network access to that service. [Reviewed mapping catalogue](https://github.com/PluginLive-Technologies/bankingjobreadiness/blob/be5087a031d3e7a690558dd1158f445aff8d4e18/src/data/rgcmsDataAnalyticsLectures.json)

Mappings require a validated syllabus matching the institute, programme, department, regulation, semester, course and unit topic list. Lectures are optional enrichment and carry no assessment credit. If faculty later publish a lesson for a topic, its Learn page can display the unit lecture alongside it and suppresses a duplicate of the same video.

UAT serves commit `be5087a03`, entry `index-3o41ZTbA.js`, with snapshot `~/banking-sb/snapshots/20261223T025653Z`. Fifty focused checks passed. An enrolled UAT Finance student reached Unit 1 from curriculum search, switched Read and Board, opened and closed the correct IIT Roorkee player and moved to the next topic at 1366 px and 390 px. The player fit horizontally and the LMS returned no request or page errors during those checks. YouTube required sign-in in the automated browser, so media playback on a learner's network still needs a human check. [IIT Roorkee Unit 1 lecture](https://nptel.ac.in/courses/106107220/lesson/39018)

PROD still serves v1.1.169. The scoped GitHub candidate builds on that live baseline and passed 22 focused checks. All 170 course-topic placements match the live PROD syllabus. Activation on the dedicated LMS v1 VM is pending because the shared v2 release workflow offers no LMS v1 target. [PROD candidate](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/67e4f84e864b78f0a965871469e4676e4ad6ce8c)

## Course-specific learning-source guard (UAT, 22 December 2026)

Before generating an academic topic package, the Curriculum Agent now checks that the selected source is suitable for the **specific course**, not merely available somewhere in its programme. A source named in the course syllabus passes directly; another permitted source must contain at least one meaningful course term in its title or extracted pages. This is a deterministic preflight check, not an LLM fallback or a replacement for the independent HOD review.

- The faculty member explicitly selects the source. The agent does not silently take the first programme-wide textbook.
- A failed source check returns the recoverable `needs_source_correction` result with the reason and saves no new package. It spends neither AI-generation nor YouTube-discovery quota.
- A failed existing draft is shown as **Revision requested**. A department reviewer returns it; its original maker selects a course-relevant source and rebuilds it. Video search and publication stay blocked until the rebuilt package passes.
- Passing packages store `quality.source_fit` (decision, matched terms and explanation). The approval RPC rejects a package explicitly marked as failed, while legacy packages without that marker retain their existing approval path.

The release corrected four unpublished **C2PE418 · Generative AI** drafts that had been built from *OpenIntro Statistics*: they were retained for audit but marked `returned` with `source_fit.approved = false`; nothing was deleted or published. The previous 422 (no evidence-checked lesson/questions) was therefore a source-evidence failure, not a broken fallback model.

UAT release: [`8f3e751d5`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8f3e751d5), migration `20261222162215_academic_course_source_fit_guard.sql`, snapshot `~/banking-sb/snapshots/20261222T164817Z`. Six focused test files passed (71 tests), TypeScript passed, the four affected packages are `returned | false`, the live approval function contains the course-source guard, and the deployed `college-curriculum-agent` route returns its expected unauthenticated `401`. This release is **UAT only**; it has not been promoted to PROD.

## Faculty-reviewed institutional lecture mapping and shared video library (UAT, 22 December 2026)

An authorised academic package maker can add a **specific public YouTube lecture** to a topic or re-use a published video from the same course's library. The form asks for the direct YouTube URL, institution/channel (for example IIT, IIM, NIT or an international university), an official course or channel reference, a short rationale, and an optional start/end segment. This is a provenance-and-review workflow, not a downloader or mirror: the LMS stores a public reference and selected segment; it does not copy the third-party YouTube content into PluginLive or Oracle storage.

Every route into a student-visible academic video now follows the same mandatory three-stage check:

- The **Maker** must propose an exact-topic mapping and quote both the topic lesson and the video metadata.
- A deterministic **hallucination guard** rejects a quote that is not word-for-word in that lesson or metadata.
- An independent **Checker** must separately accept the same exact-topic mapping with its own valid quotes.

The check is applied to manually added lectures, newly discovered videos and a course-library video re-used on another topic. Re-use is deliberately a fresh review, not a shortcut based on its first topic. A failed, incomplete or unavailable review saves or publishes nothing. The HOD/package approval remains separate; per-video HOD approval is intentionally not part of this release.

Only a video with `academic_video_review.status = approved`, approved metadata and `published_at` appears in **Faculty-shared video library**. On package approval, the database publishes only candidates meeting that condition; an unreviewed discovery candidate cannot leak through the package approval path. The staff library names the topic it was published for and lets a faculty member map it to another approved topic through the fresh review. Students receive only display-safe provenance (institution/channel, selected range and rationale), not the staff-only official-reference URL, and playback uses the privacy-enhanced YouTube embed for the approved segment.

UAT release: [`8d284a1e8`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8d284a1e8), deployed from GitHub `UAT` with snapshot `~/banking-sb/snapshots/20261222T151543Z` and bundle `index-Do1aNNAr.js`. Function-only migration `20261222120000_academic_video_library_review.sql` extends the staff projection and the package publication guard; the synced `college-curriculum-agent` adds `add_academic_lecture_video` and `reuse_academic_library_video` through the same review implementation. The deployed functions match the UAT checkout, the database contains both new function markers, and Academic Curriculum / Trainer routes returned HTTP 200. Twenty-five focused automated checks passed before release. This is **not yet a PROD release**.

## Student Robo Faculty navigation on UAT, 23 December 2026

**Learn → Robo Faculty** and the **Robo Faculty** shortcut on **Today** open the AI classroom. A learner with one enrolled course sees that course immediately. A learner with several courses chooses one, then selects a unit and topic to **Start class** or continues an existing class. Selecting a course saves it in the URL so a refresh reopens it. [Open Robo Faculty on UAT](https://banking.uat.pluginlive.com/robo-faculty)

**My Courses** opens the learner’s academic records. **Open Robo Faculty** within a course and the **Robo Faculty** link in semester progress open that course’s classroom directly. Only the current sidebar item is highlighted. Existing `/my-courses?robo=1` bookmarks redirect to `/robo-faculty` and carry the `course` parameter when present. A bookmark for a course outside the learner’s enrolments shows an unavailable-course message if the learner has other courses to choose from. [GitHub release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8e9162d81dd2192671ed3bcc338ec93e4ab87c40)

On the deployed site, a temporary enrolled Finance learner opened Robo Faculty from the sidebar, selected a course, refreshed, returned to My Courses and opened both legacy bookmark formats. The enrolment and classroom outline requests returned HTTP 200. The smoke test reached the enabled **Start class** button with zero uncaught browser errors. The test account and enrolment were removed. The UAT entry bundle is `index-DABpX6Gk.js`, the classroom bundle is `RoboFaculty-oQZy4o3F.js` and the pre-deployment snapshot is `~/banking-sb/snapshots/20261223T090403Z`.

## Robo Faculty class recovery on UAT, 23 December 2026

When the AI returns an incomplete answer, invalid JSON or a reply that fails the class language check, Robo Faculty retries once for a shorter answer. If both replies are unusable, the student can start or continue the class with an ungraded practice question in the selected language. The question uses the validated syllabus topic. The exchange is saved for resume and leaves the student's score and teaching stage intact. Generated teaching still goes through the independent source checker. A provider or checker outage returns a retryable HTTP 503. [GitHub release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/3248fa7ea305cb19a2b531507863025396a2d9f5)

All 130 focused tests passed, including forced incomplete answers on both attempts. After deployment, an enrolled RGCMS Semester 2 Finance test student opened **Types of Analytics**, sent a typed answer and reopened the same three messages. Start, send and resume each returned HTTP 200, with zero uncaught browser errors. The four function source files in the running edge container matched the release. The UAT recovery snapshot is `~/banking-sb/snapshots/20261223T085743Z`. [Open the class on UAT](https://banking.uat.pluginlive.com/academic-curriculum?subject=0fea4af4-3d42-4d4d-8df3-5873c96ade1d&unit=1&topic=Types+of+Analytics&tutor=1)

## Robo Faculty source-safe class continuation (UAT V1.1.166, 21 December 2026)

Robo Faculty still sends generated class turns through the independent source checker. When every generated teaching claim is removed because the approved course source has too little usable evidence, the class now continues instead of returning HTTP 422. It saves the learner's message and returns a deterministic, source-safe practice question in the selected class language. The prompt names the validated syllabus topic, or the unit title when a free-text topic is not in that syllabus. It makes no unsupported factual claim, adds no diagram, leaves the class in its current stage and does not score the learner's response. The normal reviewed reply, scoring and stage progression are unchanged. A checker or network outage remains a 503 and saves no partial turn.

The fix entered UAT in [commit `52b7b848c`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/52b7b848c8904d040dec821e72e09a462d3b00ea); snapshot `~/banking-sb/snapshots/20261221T153549Z`. The deployed `robo-faculty` handler and shared review source matched that release. Its public V1.1.166 bundle loaded, the function answered preflight with HTTP 200 and correctly rejected an unauthenticated class request with HTTP 401. A subsequent UAT head, [`ab33bc43f`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/ab33bc43f77dd64b74002a091585b43d217947a3), includes this fix; its deployed function source still matches the current UAT head. Ten focused suites passed 132 tests. No database migration is required.

PROD is [release `c6231da29`](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/c6231da299d5d0b71e54f9696830615822b39ea2), branch `release/prod-v1.1.168`, tag [`v1.1.168`](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.168). The activation took a recovery snapshot at `/data/backups/prod-v1168-20261221T154820Z`, including the database, prior frontend, application source, release driver and Edge Function tree. The live function sources match the staged release; its V1.1.168 public bundle and three referenced public assets match their staged hashes. The unauthenticated endpoint checks remain HTTP 200 for preflight and HTTP 401 for a class request.

## MMS semester progress and faculty preparation, 21 December 2026

LMS v1 UAT **V1.1.164** serves the RGCMS semester journey from [the UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/5e99c7d06543bdf14c121e1d9ac3c50bd28a3853).

- Students open **Today → My semester progress** to switch between the current term and earlier semesters. Each subject shows completed lessons, accuracy on the latest lesson quiz attempts, recorded time on topic screens, published individual or eligible group assignments, overdue work after the grace period, faculty marks and feedback, exams, simulations and Robo Faculty classes. Missing evidence has its own label. A graded zero stays visible. The weekly hours in a subject study plan are a target.
- A subject links to its next lesson, assignments, exam preparation, Robo Faculty and an AI Coach prompt. An available academic simulation links back to its lesson. Results load for eight subjects at a time and follow the signed-in student's enrolments.
- In **Academic Setup → Sections → Readiness**, authorised staff can see linked logins, repeated contact aliases, access ending before the term ends, faculty allocation and gaps in approved lessons or published coursework. The view reports counts without displaying students' email addresses.
- In the **Curriculum Agent**, a contributor can open a published programme and prepare corrections from the faculty syllabus JSON. The draft retains the whole programme and its existing approved topic references. The normal independent publication review applies. In a course's **Work → Assignments**, faculty can preview selected individual assignments and rubrics from the campus pack. Re-importing preserves existing work. Faculty choose what to publish.
- The RGCMS 2026 review pack contains Semester 1 revision, a case for each of 95 mapped Semester 2 units and two IIM Bangalore lectures. The faculty archive contains marking notes. The student archive holds the casebooks and student workbook.

The UAT release restored and checked the execution permissions on all five semester functions. Its public entry is `index-FJ76LARw.js` and the rollback snapshot is `~/banking-sb/snapshots/20261221T093644Z`. The five-department regression exercised enrolment scope, draft review and grading on UAT and rolled its temporary records back. Signed-in browser checks covered both semesters in Finance, Human Resources, Marketing, Operations & Supply Chain, and Systems & Digital Business across desktop and mobile. Each test learner opened assignments, Robo Faculty, exam practice, subject goals and a course-specific AI Coach draft. Staff readiness returned counts for all five sections. All temporary student accounts and roster entries were removed.

## Syllabus study guides for college learners (UAT and PROD, 15 December 2026)

In **Academic Curriculum**, an enrolled student can select **Open study guide** beside a topic in a validated syllabus while the faculty lesson is pending. The same guide opens from the topic’s expanded **Lessons** index or search. **Next topic** follows the syllabus order across units. When the college publishes a mapped faculty lesson, the same topic opens that lesson. [Business Statistics on UAT](https://banking.uat.pluginlive.com/academic-curriculum?browse=9d301772-a59c-452f-8e81-1584fd1a7d5d)

The guide is labelled **Robo Faculty study guide · AI practice**. Read puts the explanation, worked example, illustrative case and key takeaways on one page. Board highlights the teaching points. The voice player reads the complete guide and supports pause, resume and playback speed. **Lesson and voice language** offers Indian English and 14 Indian languages. Reading a guide is ungraded practice. The published faculty lesson and its assessment govern academic progress.

The `study_guide` action in `robo-faculty` checks student membership, the course’s language entitlement where applicable, syllabus validation and the exact unit/topic before serving a cached guide. The first request for a topic uses the learner’s AI allowance and an independent accuracy check. A failed check can request one revision. The content bank stores successful guides by offering and syllabus content, and translations by the exact guide text and language. New faculty lesson preparation also requests worked examples and cases when supported by the cited source. [UAT release commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/36c9b08bab1404c9e119dae3082e71c2ad7331bd)

The live UAT check used an enrolled college student at desktop and phone widths (1366 and 360 px). All 45 Business Statistics topics showed **Open study guide**. The **Types of variables** guide opened in Read and Board at both widths with no horizontal overflow or page errors. The selector offered 15 languages. On desktop, Hindi text and narration loaded, and playback speed, pause and resume worked. Opening a published faculty lesson in a second subject used the faculty material. All 211 focused automated tests passed. The UAT entry bundle was `index-BEvevs_J.js` and the pre-release snapshot was `20261215T095444Z`.

PROD release **v1.1.145** serves `bc9682b0a` on `release/prod-v1.1`. The release includes the same study-guide changes tested on UAT, built on the LMS v1 production server. The live entry bundle is `index-CZhRho4i.js`. The recovery snapshot at `/data/backups/prod-v1145-20261215T142926Z` contains the database dump, previous frontend, affected application source and edge functions. [Business Statistics on PROD](https://lms.pluginlive.com/academic-curriculum?browse=9d301772-a59c-452f-8e81-1584fd1a7d5d) · [GitHub release tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.145)

On PROD, an enrolled test student saw the guide action on all 45 Business Statistics topics. The **Types of variables** guide displayed all four sections in Read and opened in Board at 1366 and 360 px. The 15-language selector, Hindi translation and Hindi playback with speed, pause and resume were checked. The topic completion count held steady and the browser recorded no page errors or failed requests on either screen size. In a second class, the **types of research** topic opened the published faculty lesson directly on a phone. Both temporary students and their class memberships were removed. All 214 focused tests passed on the production release branch.

## College subject cards, lessons and multilingual voice (LMS v1 UAT and PROD, 2026-12-03)

Students open **Academic Curriculum → My Curriculum**, select their semester subject, and choose **Open**, **Lessons**, **Practise** or **Robo Faculty** on a topic. Subject search covers approved lesson titles. The learner can resume their most recent lesson or revisit a quiz. Open follows **Learn → Example → Key points → Quiz → Done**. Done shows the lesson summary and any submitted quiz result. Reading and quiz submission save independently. A lesson with a quiz requires reading and a score of at least 60% for completion.

**Lesson and voice language** selects both the translated text and the narration in Read and classroom Board. There are 14 Indian languages and Indian English. The regular Robo Faculty class picks up the preference and allows changing it before starting a session. The authenticated `academic-lesson-language` function checks access to the approved lesson and caches each translation against the source version and language.

Trainers and Principals select a programme in **Academic curriculum → Preview student view**, then a batch and section. Institute academic setup exposes the same preview under **Curriculum agent**. The preview shows published lessons and quiz questions within the role's course scope. Student progress stays private.

UAT release `a6711bd2e` applied the function-only migration `20261203153500_academic_curriculum_preview_and_index.sql`. Deployment snapshot `20261203T133251Z`, web bundle `index-CVL6ERQN.js`. Three password-authenticated Chromium journeys passed against UAT using a temporary QA college. The student played live Tamil audio in Board, Read and Robo Faculty, scored 1/1 and retained completion after reloading. Both staff previews left zero learner progress rows. The three temporary accounts and college were removed.

The standalone LMS v1 production release upgraded `v1.1.79` to `v1.1.80` on `lms.pluginlive.com`. The production bundle is `index-eOYc1qdb.js`. The function migration and its rollback were rehearsed against `banking_prod`, and all 13 installed Edge Function source files matched the release. The rollback snapshot is `/data/backups/prod-academic-curriculum-voice-20261203T140335Z`. It includes the previous frontend, Edge Functions, database backup and the previous curriculum function definitions.

Signed-in Chromium checks passed on PROD and on the subsequent UAT build `5a7a5675f`. The student opened a subject, played Tamil Board and Read narration, completed the five steps, scored 1/1, reloaded with progress retained, reopened practice, and received a spoken Tamil Robo Faculty reply. An assigned Trainer and a Principal previewed the published lesson, quiz and summary. The Principal also opened College overview. The database confirmed one completed student attempt and zero staff progress rows for the test lesson. Short speech samples for all 14 Indian languages and Indian English decoded with a non-silent signal on both sites. The three temporary test accounts and the QA college were removed from each environment.

## Contributor draft creation and console hygiene (UAT + PROD, 2026-12-01)

GitHub `UAT` and the live UAT application are at `ca14a70da` (snapshot
`~/banking-sb/snapshots/20261201T092726Z`). PROD release **`v1.1.73`** is
`release/prod-v1.1` `d61f8f96c`, live with rollback snapshot
`/data/backups/prod-curriculum-build-20261201T093947Z`. This fixes a false `409 Conflict` from
`college-curriculum-agent` when an authorised curriculum contributor pressed **Build curriculum**:
the function could verify a contributor but row-level security still blocked its attempt to create
the draft in `public.curriculum_builds`.

- Migration `20261201090628_curriculum_build_contributor_insert.sql` adds the deliberately
  insert-only `curriculum_builds_contributor_insert` policy. It requires
  `private.can_contribute_curriculum(program_id)`, makes the caller the `created_by` user, and
  requires the build's institute to equal the programme's institute. Existing administrators retain
  their policy; contributors do **not** gain publish, edit, or delete rights outside the existing
  maker-checker flow.
- `start_build` now performs the same contributor authorization before inserting, so a genuine
  access denial returns a clear 403 rather than an ambiguous database conflict. A unique draft race
  remains a 409; other failures are reported as retry-or-contact-admin errors without exposing
  database details.
- The curriculum screen explains why **Build curriculum** is disabled (missing regulation, no
  selected ready syllabus, or an active extraction) and exposes the explanation to assistive
  technology. This does not start AI extraction merely by opening the page.
- Trainer Profile’s password inputs now belong to a submitted password form with stable field names
  and autocomplete hints, removing Chrome’s “password field is not contained in a form” warning.
- Verification on both environments: the policy exists as `INSERT`, the deployed function contains
  the contributor guard, the rebuilt bundle contains the disabled-state explanation and Trainer
  password-form marker, the relevant routes return HTTP 200, and the bundle contains no DEV/UAT or
  hosted-Supabase endpoint. Targeted contract tests pass (8/8) on each release candidate.

The third-party Metabase inline CSP warnings and the browser’s report-only `data:audio` CSP notice
are not caused by this curriculum release; neither requires weakening the LMS CSP. The audio
`AbortError` is a benign browser race when playback is paused before `play()` resolves and should be
handled separately in the player if it recurs for users.

## Learning-source discovery and Google Books configuration (UAT + PROD, 2026-11-30)

GitHub **`UAT`** and the live UAT application are at `4d7e2de26` (snapshot
`~/banking-sb/snapshots/20261130T172216Z`). PROD release **`v1.1.69`** is
`release/prod-v1.1` `01167f9b5` (the two UAT commits cherry-picked onto `v1.1.68`), live on
`https://lms.pluginlive.com`; rollback snapshot
`/data/backups/prod-google-books-source-20261130T173804Z`. This includes the source-discovery
implementation (`957416678` / PROD `d7c4ade56`) and its administrator-managed Google Books
credential (`4d7e2de26` / PROD `01167f9b5`). No database migration was needed: the existing
feature-scoped `llm_provider_configs` table stores the setting.

- **Admin → LLM Config** has a separate **Learning source search · Google Books API** card. It is
  intentionally not a chat-model provider. An admin can add/rotate, test and delete the key; the
  page shows only a masked value and links to Google Cloud's Books API enablement page. The test
  performs one metadata-only catalogue lookup and never imports, downloads or extracts a book.
- The row is `provider_key = google_books`, `application_feature = learning_source_search`.
  `college-curriculum-agent` reads that enabled stored key on the server for source discovery and
  automatic public-domain PDF mapping. An existing deployment-only `GOOGLE_BOOKS_API_KEY` remains
  a backwards-compatible fallback, but no key is returned to the browser.
- Source discovery always queries Open Library and additionally queries Google Books when the key
  is available. Catalogue records remain reviewable; only an edition Google Books explicitly marks
  public-domain with a direct PDF can be automatically mapped. Commercial previews/e-books cannot
  be extracted or distributed automatically.
- UAT verification: the deployed checkout is `4d7e2de26`; the deployed
  `manage-llm-providers` and `college-curriculum-agent` function files match the release hashes,
  and the rebuilt public bundle returned HTTP 200 with no DEV or hosted-Supabase address leakage.
- PROD verification: the deployed release marker is `01167f9b55aa3161b650e77ba466ac846e8a4cf8`;
  both changed Edge-function files match the staged release hashes. Home, admin sign-in, the LLM
  Config route and Academic Curriculum returned HTTP 200 in browser smoke checks with no page or
  server errors. Anonymous calls to both protected functions return 401, and the PROD bundle has
  the Google Books/source-search markers with no DEV, UAT or hosted-Supabase address leakage.


## Topic completion and saved AI starter lessons (UAT + PROD 2026-11-25)

Live on **UAT** at `039169813` (GitHub `UAT`; deploy snapshot `~/banking-sb/snapshots/20261125T054324Z`) and **PROD** at
`release/prod-v1.1` `fa6d0b990`, tag **`v1.1.48`** (2026-11-25 06:05 UTC; backup `/data/backups/prod-starter-lessons-20261125T060543Z`).
PROD got the topic board (`5e536d73d`) plus these two commits only, not Mari's trainer-login change `4ab0ed2c0`. Gateway task
`pl/banking-starter-lesson` is registered on the UAT gateway (key `banking-app`) and the PROD gateway (ConfigMap `litellm-task-policy`,
60 tasks, key `banking-app-prod`); normal and forced-fallback calls verified on both.

- **Academic "Complete" needs a passed practice quiz.** A topic shows *Complete* only when every lesson is read **and**, where the
  lesson has practice questions, the latest attempt scored 60% or more (`trainerTopicComplete`, the Trainer Curriculum rule;
  server-side the same pass is `curriculum_topic_progress.completed` written by `record_academic_learning`). Read but not passed =
  *Practice due*. Lesson rows show "Practice x/y · Passed / Not passed"; *Practise* opens the first lesson still to pass.
  Code: `academicLessonDone` in `src/components/college/AcademicTopicBoard.tsx`. The topic count "n of m topics done" uses this rule.
- **Saved AI starter lessons** (Trainer Curriculum topics with no lesson text). *Get AI starter lesson* no longer sends a fresh prompt
  to AI Coach. Edge function `curriculum-starter-lesson` (`{action:"get"|"pdf", topic_id}`):
  - reads the topic with the **caller's own token** (curriculum RLS decides access; academic curricula excluded; returns
    `replaced` once the topic or any lesson has text);
  - one lesson **per topic**, shared by every learner, stored in `public.curriculum_starter_lessons` (service-role only: RLS on,
    no policies) keyed by `topic_id` + `source_hash` (curriculum/subject/topic title, description, outcome) — an outline edit
    regenerates it;
  - generation runs in the background (`EdgeRuntime.waitUntil`) after an atomic claim, `public.claim_curriculum_starter_lesson()`
    (one writer; failed attempts retry after 2 min, max 5; stuck claims after 6 min). The UI polls every 4 s ("Preparing your
    starter lesson…"), max 5 min;
  - AI task **`pl/banking-starter-lesson`** (gemini-2.5-flash → gemini-3-flash-preview → gpt-5.4-mini, 70 s), on the `banking-app`
    virtual key; output validated by `cleanStarterLesson` (2–4 sections, 3–5 key points, example, one 4-option practice question);
  - PDF rendered once by the shared renderer (`CERT_RENDERER_URL`) and cached at
    `curriculum-sources/starter-lessons/<topic>/<hash>.pdf`; the link is a 2-minute signed URL rewritten to `SUPABASE_PUBLIC_URL`.
  - The starter lesson's practice question is self-check only; it does not count towards completion.
  Code: `supabase/functions/curriculum-starter-lesson/index.ts`, `supabase/functions/_shared/starter-lesson.ts`,
  `src/components/curriculum/StarterLesson.tsx`, `src/lib/starterLessonApi.ts`. Migration
  `20261125060000_curriculum_starter_lessons.sql` (DB-Scripts *Banking LMS College Mode*). Tests: `src/test/starterLesson.test.ts`,
  `trainerCurriculumStudentLoad.test.tsx`, `academicCurriculum.test.tsx`.
- **Learner Trainer Curriculum follows the Academic flow** (UAT `d1321c91a` 2026-11-25, snapshot `20261125T062108Z`; PROD
  `3579bb58f` tag **`v1.1.49`**, backup `/data/backups/prod-trainer-flow-20261125T062520Z`). `/journey/student/tech?tab=trainer_curricula`
  (`MyTrainerCurricula.tsx`) no longer stacks every assigned curriculum as a card: curriculum chips (*All curricula* + one per
  curriculum, `SubjectChips`) open on the curriculum in *Next topic*; one curriculum's panel at a time (feedback, uploaded materials,
  topic board, assessment, submission); *All curricula* is a compact list (trainer · department · degree, status, due date,
  "x of y topics done", *Open curriculum*). Search, filters and group-by still apply; group-by groups the list.
- **Topics open in the aividya study flow** (UAT `d05e51c50` 2026-11-25, snapshot `20261125T120536Z`; **PROD not yet**). Ported from
  aividya `frontend/src/components/student/TopicLearnFlow.tsx` + `RoboBoardLesson.tsx` to `src/components/curriculum/` (helpers
  `src/lib/topicLearnFlow.ts`, `roboBoard.ts`, `roboBoardAudio.ts`): Learn (one part per screen, "Part X of N", Next part) → Example →
  Key points → Quiz (one question at a time) → Done; Read / Board toggle; Listen; Robo Teacher board with Play, speed, seek.
  - Board = aividya's zero-cost `fallbackRoboBoardManifest`, built in the browser from the lesson text (heading + first 3
    sentences per part); narration via `elevenlabs-tts` (≤ 2,400 chars per part). aividya's AI board agents
    (`pl/lesson-board`, `pl/lesson-visual-plan`) are not used.
  - **Academic** (`AcademicTopicFlow.tsx`): topic Start / Continue / Practise / lesson rows → one approved lesson in the flow
    (`?subject&unit&topic[&lesson][&tab=quiz]`; page header hidden). Reading is saved (`record_academic_learning`, null answers)
    when the learner leaves the Learn parts; the quiz is server-scored at the end (answer key never in the browser), then a
    review with correct answers and explanations. PDF, videos and simulation kept. *Open full subject* and Robo class
    (`tutor=1`) use `AcademicSubjectReader`. On UAT, a validated topic awaiting a faculty lesson opens the syllabus study guide described above. The subject reader displays the readiness message while validation is pending.
  - **Trainer** (`TrainerTopicFlow.tsx`): topic Start / Continue / Review / Practise and the *Next topic* card open the flow
    (`TrainerTopicOutline` `onStart`). Topic content/description + published lessons are the Learn parts, lesson key points the
    Key points step; the topic's practice quiz is scored in the browser and saved to `curriculum_topic_progress`;
    `content_viewed` is saved when the learner leaves the Learn parts. Topics without lesson text show the saved AI starter
    lesson (label "AI starter lesson · your trainer's version will appear here", PDF). The curriculum assessment and
    submissions stay on the curriculum panel.
- **Board diagrams (UAT `e695d7884`; PROD `v1.1.51` 2026-11-25).** The Board's visual panel used to stay empty for banking topics
  (the fallback board only drew tally/pictograph visuals on those keywords). Now the panel shows an **AI-drawn diagram**:
  `steps` (3–6 labels, a process) or `compare` (two columns, 2–4 rows). Typed JSON only, validated on the server
  (`cleanSectionVisual` in `_shared/starter-lesson.ts`: max 2 per lesson, labels ≤ 60 chars, bad diagrams dropped without
  failing the lesson), rendered as React text (`DiagramVisual` in `RoboBoardLesson.tsx`, labelled "AI-drawn from this lesson",
  full contrast, table-fixed with wrapping). Keyword tally/graph visuals still apply where no diagram exists.
  - *Trainer starter lessons*: the diagram comes in the same `pl/banking-starter-lesson` call (optional `visual` per section,
    flat union-free schema `sectionVisualSchema`) and is stored with the lesson. Lessons stored earlier have none.
  - *Academic approved lessons*: edge function **`academic-lesson-diagrams`** (`{offering_id, lesson_id}` → `{visuals:{[heading]: diagram}}`)
    reads the lesson with the caller's token via `academic_subject_content` (not enrolled → 403, anon → 401), skips
    validation-pending subjects, and asks **`pl/banking-lesson-diagrams`** for ≤ 2 diagrams tied to the lesson's own section
    headings. Most approved lessons are plain prose: then the whole lesson is one section, key `""`, drawn on the single Learn
    part. Stored once per lesson version (`ai_content_bank` kind `academic_lesson_diagrams`, scope = lesson id + content
    fingerprint; "no diagram" is stored too). The approved lesson text is not changed. Measured on UAT: first call 1.7–3.3 s,
    stored 0.1 s. Code: `_shared/lesson-diagrams.ts`, `src/lib/academicDiagramsApi.ts`, `AcademicTopicFlow.tsx`.
  - Gateway: `pl/banking-lesson-diagrams` registered on the **UAT** gateway 2026-11-25 (gemini-2.5-flash → gemini-3-flash-preview
    → gpt-5.4-mini, 30 s; backup `~/litellm/policy-backups/tasks-20261125T132206Z.json`) and granted to key `banking-app`;
    normal call and forced fallback (`mock_timeout`) verified. **PROD gateway** (same policy, 2026-11-25 14:36Z): ConfigMap
    `litellm-task-policy` (61 tasks; backup `policy-backups/tasks-20261125T143616Z.json` on the PROD builder, candidate
    `tasks-lesson-diagrams-20261125.json`), granted to `banking-app-prod`; normal 0.9 s, forced fallback 1.1 s (gemini-3-flash-preview).
  - Tests: `starterLesson.test.ts`, `lessonDiagrams.test.ts`, `topicLearnFlow.test.ts`, `roboBoardDiagram.test.tsx`.
- **Trainer Curriculum loads in one read (UAT `0d935ccaa`; PROD `v1.1.51` 2026-11-25).** The learner page took **87–107 s** before
  the first topic showed: it read curricula, subjects, topics, subtopics, videos, quizzes, quiz questions and resources table by
  table (~8 requests per curriculum), and those tables' RLS policies re-check each other row by row (subtopic → topic → subject →
  curriculum, plus restrictive `curriculum_audience_read` on each) — one 10-row read touched ~830k buffers. New
  `public.my_trainer_curriculum_content_v1()` (SECURITY DEFINER, `authenticated` only) applies the learner rule once —
  published, not `college_academic`, `student_has_curriculum(auth.uid(), id)` (same as `my_assigned_curricula`) — and returns per
  curriculum: the row, subjects, topics (except unapproved `academic_packages` topics), their subtopics/videos/quizzes/questions,
  and resources, in table shape. UAT: ~110 ms vs 73 s for the same learner, identical counts to the RLS reads for two learners;
  page shows topics in ~10 s (rest is the journey shell, assignments, submissions, attempts, progress, assessments).
  Migration `20261125140000_my_trainer_curriculum_content.sql` — **apply before the frontend** (applied UAT + PROD; DEV not).
- **Curriculum read rules computed once per query (UAT `fa0966891`; PROD `v1.1.51` 2026-11-25).** Root cause of the slow
  reads for every role: the restrictive `curriculum_audience_read` policies called `private.curriculum_subject_access` /
  `curriculum_topic_access` / `curriculum_read_access` per row, and with the default function cost (100) the planner ran them
  over whole tables (one topic check evaluated the subject check for all subjects: ~44k buffers). The helpers are
  SECURITY DEFINER owned by a superuser, so this was not RLS recursion. Migration
  `20261125160000_curriculum_rls_per_query_access.sql`:
  - `COST 10000` on the access functions (`COST 1000` on `is_course_student`, `academic_validation_ok`,
    `can_contribute_curriculum`) — planner only;
  - per-query sets (InitPlans, `= any ((select private.f())::uuid[])`): `my_curriculum_subject_ids` (= subjects where
    `curriculum_subject_access`), `my_curriculum_topic_ids` (= topics where `curriculum_topic_access`, with exact
    shortcuts: non-package topic or curriculum in `my_curriculum_staff_ids`), `my_curriculum_material_ids` (quiz questions and
    resources: `curriculum_read_access` + the old trainer_curricula EXISTS incl. its visibility). The seven restrictive
    `curriculum_audience_read` policies (subjects, topics, subtopics, videos, quizzes, quiz_questions, resources) use them;
    permissive and write policies are unchanged. **Access is still defined only by the original functions — edit those.**
  - `set lock_timeout = '5s'`: ALTER POLICY needs an exclusive lock; never let it queue user reads behind a slow one.
  - Proof: rolled-back before/after on UAT against the live rules — identical visible ids for learner, unassigned candidate,
    owning trainer, other trainer, admin, college student × 8 tables (48/48); PROD rehearsal 21/21 identical. UAT timings:
    subtopics 96–134 s → 0.8–3.4 s, videos 51–413 s → 0.3–0.8 s, quiz questions 7–12 s → 0.1–0.2 s, resources 4 s → 0.1 s;
    quizzes 0.5 s → 0.8–1.3 s on UAT (near-empty), faster on PROD. PROD after deploy (read-only, real learner): videos 63 s → 0.6 s.
  - Test `src/test/curriculumRlsPerQuery.test.ts` pins the shape. Still slow (not changed): `curriculum_assignments` reads (~8 s
    on the learner page on UAT) — the learner page is now ~10 s end to end, most of it that query.
- **PROD release `v1.1.51`** (2026-11-25 15:14Z, `release/prod-v1.1` `bf97b7625`, cherry-picks of UAT `d05e51c50` (study flow,
  a dependency of the board), `11886bc89`, `0d935ccaa`, `5c8787319`, `58ff0bbed`, `16102b6ff`, `5c2c96a40`, `4c6b7f22e`, `e695d7884`,
  `fa0966891`; not Mari's `4ab0ed2c0` / Google sign-in `f0ab48747`). Staged `/opt/banking/staged-board-diagrams-bf97b7625`
  (driver `deploy-release.py`, both migrations in one transaction); rollback snapshot
  `/data/backups/prod-board-diagrams-20261125T151429Z`; bundle `index-DpJC8PPA.js`.
- Gotcha: the UAT deploy's `03_grants.sql` gives `authenticated` table-level SELECT on every public table, including this one;
  with RLS on and no policies it still returns no rows.

## Production release and content scope (2026-11-22)

The user explicitly requested GitHub push and PROD deployment. Release `5bc68b2c0dada9a810392d59229b39e95a84304e`
(tag `v1.1.30`) promoted the academic reader/preparation/source verification dependencies and Fetch More YouTube.
The subsequent authorised promotion, `703fa3de7bd94fdf453697d4d5bbb09bdd0ff0d5` / `v1.1.31`, publishes the SRM
Python learning content and Semester 1 outline repairs and enables same-institute peer certificate editing. Corporate trainer delivery stays separate. The held
student LMS v2/designer changes and lesson-video watch-gate/AI-checker changes remain excluded. The `/v2` app is separate.

All six academic migrations are applied on PROD: `20261121120000`, `20261121130000`, `20261121190000`,
`20261121193000`, `20261121203000`, and `20261122023507`. Canonical application status is recorded in DB-Scripts /
*Banking LMS College Mode*. They were first applied and tested on an isolated production database copy, including both
academic SQL access/approval suites, then replayed successfully to check idempotency. No UAT database was restored over PROD.

PROD's 37 SRM syllabus PDFs had no fingerprint/official URL metadata. Every stored PDF was downloaded and byte-for-byte
compared with the current official Anna University CAC PDF and the prior verified UAT hash before updating provenance.
The migration then restored 74 existing SRM build/batch approvals; one verified TCET legacy mapping was backfilled by the
initial migration. No new curriculum authority, batch applicability or HOD identity was invented.

**SRM Python content is published in PROD.** The user's explicit content-promotion request was completed on 2026-11-22:
49 approved topic packages and lesson PDFs, 147 questions, 49 frozen approved simulation versions, 37 approved videos
across 25 topics, and eight permitted supplementary learning sources. All 57 transferred PDF objects are byte-identical
to UAT; the existing syllabus makes nine source downloads and 58 downloadable PDFs in total. Original maker/checker
identities, approval timestamps, source rights and citations are preserved. Both review actors already existed in PROD;
no users, student progress or personal recommendations were copied. The 74 rejected video candidates remain unpublished
audit rows and cannot be rediscovered as new candidates. The other 24 topics retain their approved no-video reasons;
students can use Fetch More on every topic.

The same guarded transaction restored the 25 empty Semester 1 subject outlines and consolidated MBA MB25C01 from
12 duplicated unit rows to six distinct units. It changed only the selected course content/link fields and outline fields,
after checking the exact live baseline. It did not overwrite other college data, enrolments or syllabus builds. The
transaction was rehearsed on a disposable production database copy before application; no new schema was required.

Production verification: all 49 topic pages render, all 37 approved video embeds appear, all 58 signed PDF downloads
work, quiz grading/progress survive reload, and the simulation player opens. Enrolment denial and hidden quiz/simulation
answers were checked. All 59 existing certificate tests and live owner/peer/other-institute/admin-catalogue/lock checks
passed. Final browser checks had no application JS errors, failed backend calls or mobile horizontal overflow. All five
temporary accounts, two QA institutes, two QA modules and their progress/consent were removed; the rehearsal database
was dropped. No paid content or simulation generation ran during promotion.

The v1.1.31 release was built on the PROD VM with the unchanged PROD environment through `auto_deploy.sh banking release/prod-v1.1`.
Its bundle was `index-DumayiN-.js`; only `module-certificate-settings` code changed from v1.1.30. Backup:
`/data/backups/prod-20261122T052441Z`; pre-import snapshot and SQL logs: `/data/backups/srm-content-20261122T051448Z`.
Operational evidence: `/home/ubuntu/banking-checks/srm-production-promotion-20261122/`. Student LMS redesign, video-watch
completion gate and AI video checker remain excluded under the existing hold.

Earlier v1.1.30 validation: 127 feature/navigation checks passed, plus 54 simulation checks. One additional unchanged baseline assertion
in `simulationAuthAndLogoutRegression.test.ts` still expects old inline ContentManager code in the wrapper file; both files
are unchanged by this release. Two obsolete academic navigation assertions were corrected to test the dedicated reader
and legacy redirect. New frontend files lint clean. Live isolated QA used the approved Python Error messages text: search
returned a retained Python video; owner-only storage, reload without another search, mobile width, region/Tamil controls,
unenrolled/foreign-topic denial, real YouTube player rendering and the simulation entry point passed. No application JS
errors or failed app calls in the final browser checks. The initial shorter synthetic topic produced a legitimate no-match;
this is not a promise of four results for every topic. No paid lesson/simulation generation was invoked.

All four temporary identities, their isolated institute/course/package/scenario, enrolments, consent and personal videos
were removed. The rehearsal database was dropped. No real student's progress or personal recommendations changed.
Evidence: `/home/ubuntu/banking-checks/academic-prod-20261122/` (deployment, SQL rehearsal, provenance hashes and browser logs).
Built on the PROD VM using its unchanged `.env`; bundle `index-DumayiN-.js` contains only the production API origin.
Deployment used `~/auto_deploy.sh banking release/prod-v1.1`; backup `/data/backups/prod-20261122T035809Z`, previous code
`7e561218b` / `v1.1.29`. Existing `main`, `mcp` and `live-session-rsvp` Edge overlays and the OTP relay were preserved.

## PROD journey verification and fixes — v1.1.32 (2026-11-22)

Following the user's request to exercise and fix candidate/faculty journeys in PROD, release `9ffb360b5` adds two
scoped fixes. Certificate settings validate persisted fields even when certification is disabled; invalid module codes
and zero/fractional planned duration return field-specific HTTP 400 responses instead of database HTTP 500s. Invalid
fields remain editable after switching certification off. Faculty video discovery now uses the same subject anchor as
learner Fetch More: every query retains the subject, and actual video metadata must contain subject evidence. An
isolated Python Error messages test had previously accepted tax/boiler videos; the corrected test returned four Python
error-handling videos. The AI video checker remains held; these are metadata checks followed by independent review.

The full simulation conversation exposed a separate PROD gateway configuration defect: `pl/sim-persona-turn` was
missing from the live policy, and both Gemini routes returned depleted-credit errors. Restored the task with an existing
available provider chain and registered `pl/banking-simulation` for generation/debrief calls. Both tasks use the PROD
banking service key and passed normal and forced-fallback probes. The candidate's actual reply and scored debrief then
passed through `sim-attempt`; no provider credentials or billing settings changed. Current policies are documented in
[centralized LLM routing](centralized-llm-routing.md).

Live checks used disposable faculty, HOD, same-institute peer, unrelated trainer, enrolled and unenrolled candidates:
PDF upload/parser; maker self-approval denial; HOD return with reason; returned-draft rebuild; Prepare missing topics;
cited lesson/three-question/simulation creation; four matching videos; independent HOD publication; enrolled candidate
visibility; all 49 real SRM topic pages; 37 approved embeds; quiz/read persistence; mobile layout; Fetch More retention;
full simulation turn and scored feedback; certificate save/preview, audit actor, institute lock and access denials.
All 58 signed PDF downloads passed, including byte checks on all 57 promoted objects. The 25 repaired subject outlines
and MBA's six distinct units still match the promotion. All 127 targeted automated tests passed.

Seven temporary auth identities (six test roles plus a harness helper), two institutes, two modules, the isolated course,
generated packages/scenarios, attempts, progress, enrolments, consent and uploaded QA PDF were removed. Real SRM
learning content and real-user progress were not changed. No schema migration or UAT deployment occurred. Built on
the PROD VM via `auto_deploy.sh banking release/prod-v1.1`; bundle `index-D6lmR_sT.js`; backup
`/data/backups/prod-20261122T115733Z`. Evidence: `/home/ubuntu/banking-checks/prod-journeys-20261122/`.
Student LMS redesign, video-watch completion gate and AI video checker remain excluded.

## UAT backport of journey fixes (2026-11-22)

The user requested the same fixes in UAT and GitHub. Commit `7be6da98d6d5b85537af149fb55a09629bf5c08d` on
GitHub `UAT` cherry-picks PROD `9ffb360b5`: certificate field validation while disabled, editable invalid fields, and
subject-anchored faculty video discovery. Only the six reviewed source/test files were backported; no schema migration
or production deployment was performed. Existing UAT features and environment settings were retained.

UAT simulation configuration now matches the corrected PROD routing: `pl/sim-persona-turn` uses gpt-5.4-mini then
gpt-6-luna; `pl/banking-simulation` uses gpt-6-luna then gpt-5.4-mini. Both use UAT's own gateway/service key and passed
normal and forced-fallback probes. The `simulation` LLM settings row now names the registered task instead of physical
Gemini. Unrelated tasks, provider credentials and billing settings were preserved.

All 127 targeted tests passed. Live UAT checks passed for candidate navigation, Fetch More with saved videos after
reload, a simulation reply and scored debrief, certificate validation/save/preview by an institute peer, correct audit
actor, cross-institute/student denial, catalogue restrictions and institute lock enforcement. Faculty discovery returned
Python-context videos for Error messages and retained the independent publication gate. The HOD saw the discovered
videos and returned the draft with a reason. All six temporary auth identities, two institutes, two modules, the test
course/package/scenario, simulation attempt, recommendations, progress and consent were removed; SRM's published
content was retained.

Built on UAT using its own environment via `auto_deploy.sh banking UAT`; live commit matches GitHub, bundle
`index-DlK7wPHB.js`, changed function hashes match the PROD fix, and no DEV/hosted API origins appear in the bundle.
Snapshot: `~/banking-sb/snapshots/20261122T121252Z`; gateway policy backup:
`~/litellm/policy-backups/tasks-20261122T121151Z.json`; simulation settings baseline:
`~/banking-sb/snapshots/uat-journeys-config-20261122/simulation-before.txt`. Evidence:
`/home/ubuntu/banking-checks/uat-journeys-20261122/`. The existing production hold remains unchanged.

## Fetch more academic YouTube videos (UAT + PROD, 2026-11-22)

UAT release `16204d925` (initial action `fe905c491`) adds **Academic Curriculum → subject → topic → Videos → Fetch More YouTube videos**.
The button is available even when the approved lesson has zero videos. It searches for up to four additional matching
videos and retains them in the learner's account. The choices are all permitted groups, English India, English
US/UK/Europe, English Asia/Middle East, and Indian languages (including Tamil). An Indian-language search requires
selecting a language. The platform's discovery tier permissions, caching and YouTube quota still apply.

- This fixes the missing student-side search action; the previous Videos tab only displayed links published with the
  lesson. It does not mean all syllabus topics already have faculty-approved video coverage.
- `college-curriculum-agent` action `fetch_academic_videos` checks the caller's enrollment and source/batch validation
  through `academic_subject_content` and `my_academic_subjects`. Search context comes from the approved subject/lesson,
  never a client-supplied title. Invalid, unpublished, cross-offering and inaccessible topics are refused before search.
- The shared metadata/relevance/embeddability checks run without generating new lessons or calling a generative model.
  Existing curriculum candidates (including rejected links) and the learner's saved links are excluded.
  Every query retains the subject context, and a subject anchor must appear in actual video metadata. This closes a
  gap caught during live QA: a bare fallback for Python "Error messages" accepted an unrelated boiler-repair video.
  That result existed only in the temporary QA account and was removed. Query text alone cannot pass the subject check.
- New links are **personal recommendations**, visibly separate from **faculty-approved lesson videos**. They do not
  change the published package or bypass its independent approval. Spoken language is not claimed as verified.
- Retention reuses `student_saved_videos`, with `module_id=academic:<offering UUID>` and `topic_key=<lesson UUID>`.
  The caller-scoped `save_student_module_videos` RPC atomically merges links; reloads do not repeat searches. It cannot
  overwrite the corporate curriculum's saved links or show another learner's discoveries. No new schema is required.
- Loading, empty-result and quota/configuration errors remain visible. Search is disabled while a request is running;
  a delayed result cannot appear under a different topic. Existing links remain visible after an unsuccessful search.

Code: `AcademicVideosPanel.tsx`, `useAcademicVideos.ts`, `academicVideosApi.ts`, and
`college-curriculum-agent/learner-videos.ts`. Validation: 67 focused tests passed; new frontend files lint clean.
TypeScript reports the same 24 existing diagnostics outside these changes. Built on UAT with UAT environment values;
final UAT snapshot `~/banking-sb/snapshots/20261122T031015Z`, bundle `index-CUbH-0IM.js`. PROD promotion is recorded above.
Operational checks: `~/banking-checks/academic-fetch-videos-20261122/`.
Live validation passed ten journey/access checks: the previously empty **Error messages** lesson fetched two Python
recommendations, rendered both links, and retained them across a full reload without another search. A separate player
check loaded the real YouTube embed with no console errors. Region/language controls (including Tamil selection), mobile
width, per-topic isolation, duplicate-free retention and owner-only access passed. The 49 approved packages were unchanged.
Both temporary learner accounts, their enrolment, personal video rows and QA consent were removed; no real learner's
recommendations, progress or consent was changed. This checks discovery and embedding, not full audiovisual/language review.

## Complete topic preparation and student downloads (UAT + PROD)

On UAT, **V1.1.185** keeps quiz questions that pass the evidence and duplicate checks. If the lesson, syllabus topic and simulation pass but the quiz has fewer than three valid questions, the generator makes one request for just the missing questions. It uses the same source pages and teaching language and excludes the accepted stems and questions already used in the course. If the quiz still falls short, the faculty member sees how many passed and why the others failed. The lesson is saved for review and video discovery can start only after all three pass. [UAT release](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/3b71ee9513fb5b5d0cbe82c90186b5b1d7f9ee65)

Live on UAT at `405d5a499` (2026-11-22; original feature `8b6b31e24`, source-rights fix `e71af26f3`, shared video formatter fix `6cb0ca2ca`).
Included in PROD `v1.1.30`. Original UAT snapshots: `20261121T170108Z`, `20261121T171019Z`. Migrations
`20261121190000_academic_learning_packages.sql` and `20261121193000_academic_source_permission_snapshots.sql`
are applied on DEV, UAT and PROD; canonical copies are in DB-Scripts / Banking LMS College Mode.

- Faculty/trainer: **My Courses → Open course → Lessons from textbook** now has source/batch verification, PDF URL
  import, topic preparation and review. Existing manual upload remains available. Trainer registration must also be approved.
- Verification downloads the public syllabus, compares SHA-256 with the uploaded copy and checks college/regulation
  evidence for the admission batch. A separate scoped HOD/principal/admin checks the submission. Autonomous mode
  rejects a non-autonomous syllabus; university mode remains available. SRM's user-confirmed Anna University mappings
  have **not** been replaced by Easwari's autonomous syllabus.
- `import_learning_source` accepts a permitted public PDF URL with permission confirmation and distribution evidence.
  Existing SSRF/redirect/size/PDF checks apply; file and extracted-text duplicates are rejected. Original book distribution
  is `reference_only`, `open_licence` or `college_permission`, independently of permission to prepare lessons.
- **Prepare topic / Prepare missing topics** generates one cited lesson, three evidence-checked MCQs and one academic
  application simulation per selected topic. At most 25 missing topics run sequentially; keep the browser open. Stop finishes
  the current topic. Saved packages are reused on retry. Generation uses the Admin `pl/college-curriculum` gateway/fallback.
- YouTube discovery follows preparation and uses the shared quota/cache/verification pipeline. All four region choices
  are available: English India, English US/UK/Europe, English Asia/Middle East, and Indian languages (including Tamil).
  Platform order uses permitted groups. Up to four distinct matching videos are saved. Metadata, embedding and relevance
  are checked; HOD must verify teaching quality/spoken language. Genuine no-match can be reviewed with a reason;
  quota/configuration errors block publication and must be retried.
- HOD sees the lesson, quotes/pages, permission evidence, questions/answers, video links and simulation goal/model answer/rubric.
  Self-approval is blocked. Return allows draft rebuild. Approval freezes the simulation and publishes only to validated,
  enrolled batches. Legacy unit review/rebuild cannot bypass this workflow or overwrite published topic packages.
- A different authorised reviewer can **Reject video** on a pending topic after entering a reason. The candidate stays in
  the audit record with the reviewer identity/time and is excluded from publication. A maker, unrelated reviewer, or caller
  targeting another topic or a published package cannot reject it. A topic with all candidates rejected returns to
  `no_match`; its maker may search again. Retries exclude prior candidates, fill only the remaining slots up to four, and
  reuse four retained videos without another search. English/Indian-language choices are also included in search text;
  this improves discovery but is not proof of spoken language, which still requires review.
- Generation asks for three source facts with exact quotes and zero-based citation indexes, and descriptive MCQ options
  rather than punctuation-only choices. MCQ option comparison preserves code punctuation (`/` versus `//`, empty strings,
  assignment versus equality). Citation pages are attributed deterministically to the actual selected PDF pages, including
  a quote spanning two consecutive pages. Citation checks tolerate PDF ligatures and line-break hyphenation only when the
  normalized text matches exactly; invented passages still fail. Rejected drafts report unsupported/duplicate/invalid
  question counts and are not saved.
- Student **Academic Curriculum** includes **Download source PDF**, **Download lesson PDF**, Read, Videos, Check understanding
  and Simulation. Signed downloads expire after 120 seconds. Original books require reviewed distribution permission;
  changing its evidence removes book-download access until reviewed again. Lesson PDFs are cached by content hash,
  cite sources/pages and exclude quiz answers and simulation solutions.
- Statuses: source missing, validation pending, preparation pending, review pending, revision requested and published.
  Existing `sim-attempt`/SimPlayer handles academic application practice with academic reasoning criteria. Corporate
  subscriptions/assignments do not grant academic access. Practice scores do not change college marks. Robo Faculty
  excludes pending topic drafts and textbook grounding for unvalidated batches.
- New tables: `academic_syllabus_validations`, `academic_topic_packages`; existing curriculum and immutable simulation
  tables are reused. Service-only atomic saves prevent partial package publication.

Checks: 96 automated tests; rolled-back DEV/UAT SQL access/approval tests; 37 distinct live API/browser checks.
One paid test produced a source-checked lesson/quiz/simulation; YouTube returned four videos. Faculty → HOD → student,
PDF downloads/A4 layout, quiz 3/3, simulation launch, mobile width and zero app errors passed. URL import, duplicate
rejection, private-address rejection and unenrolled download denial passed. A full paid simulation conversation was not run.
Test kit: `~/banking-checks/academic-packages-20261121/`. TypeScript retains 24 unchanged baseline diagnostics.

Real SRM Python preparation now uses the existing platform admin as maker and a **different existing authorised admin**
as checker, at the user's explicit instruction; no HOD identity is fabricated. Other real-course packages still need their own
preparation/review. Official Easwari R2023 was fetched and validated only in an isolated QA programme; this does not override
the earlier user-approved Anna University choice. Do not report all Semester 1 subjects as published.

UAT release `405d5a499` includes `0283d4001`, `500f39b1f`, `93e2551cc`, `a4f559959` and `dc756d9f6`.
Snapshots include `/home/ubuntu/banking-sb/snapshots/20261122T020135Z`, `20261122T020825Z`, `20261122T021755Z`
`20261122T022725Z` and final `20261122T023651Z`. Validation: 61 checks passed; one existing Robo Play source-location assertion fails because
`ttsAttemptId` moved from the page into `useVoiceRun.ts` in `7be86e04b` (both files unchanged by this release).
TypeScript has the same 24 existing baseline diagnostics.

The subject RPC previously repeated programme-wide permission checks for every lesson, including every PDF request.
`20261122023507_academic_content_scope_once.sql` checks enrolment and curriculum/batch access once, then selects only
approved packages for that course (or approved legacy unit material). SRM Python response hash was identical before/after;
database execution fell from **21.613 s to 53 ms**. The 28 rolled-back source, batch, outsider, maker-checker and publication
checks passed on DEV and UAT. Canonical DB-Scripts commit `0e5c11e`:
`Banking LMS College Mode/20261122T023507Z__academic_content_scope_once.sql` (DEV/UAT/PROD applied).
This performance follow-up adds no tables or columns; it is included in PROD `v1.1.30`.

## Real SRM Python topic publication (UAT + PROD, 2026-11-22)

The approved UAT records and private PDF objects were promoted to PROD with v1.1.31, preserving the review evidence below.

The user authorised preparation and approval using existing admin accounts. The maker and checker are different existing
platform admins; each review note explicitly records **user-authorised agent-assisted admin review**, rather than claiming
a human HOD performed it. Course `22ab4950-b7cd-4976-8fdf-0a27dee78d88`, CS25C02 **Computer Programming: Python**, Robotics
and Automation Semester 1, has **49 approved topic packages across six units**, 147 questions and 49 published simulation
versions. Student offering: `ce1f534b-bd03-4f07-b6bd-077a0d748835`. This is one subject, not every Semester 1 subject.

Eight permitted supplementary sources were imported through the source workflow: official Python 3.12.11 Tutorial,
Language Reference and Standard Library excerpts (PSF licence); official NumPy, SciPy, pandas and scikit-learn documentation
print extracts (BSD licences); and original PluginLive problem-solving notes (CC BY 4.0). Licences, origin URLs, fingerprints
and page citations are retained. They are supplementary learning materials, not asserted to be the college's prescribed
textbooks. The previously user-approved Anna University syllabus mapping remains in place.

Dictionary drafts that overgeneralised key eligibility and a SciPy draft that generalised all linear-algebra results to
2-D arrays were returned and rebuilt through the maker-checker workflow. Exact duplicate topic keys/questions: zero.
All 49 packages completed video discovery. Rejected candidates remain audited and unpublished. Retained video review is
based on titles, channels, relevance and embedding metadata; it is **not** a full spoken-language/audiovisual audit.
There are **37 published video links across 25 topics**. The other 24 topics have no retained suitable video; their cited
reading, quizzes and simulations were independently reviewed and approved with an explicit no-video reason. Four videos
is a maximum, not a coverage guarantee.

Read-only verification as the actual enrolled SRM student: all 49 topic pages and 147 question options render; each unit's
simulation entry opens; a video tab embeds the approved links; the browser download button works; mobile width is 390px
without horizontal overflow; no application page errors or failed backend calls. Student content API measured 97 ms.
All **nine source PDFs and 49 lesson PDFs** downloaded; the 49 lesson PDFs span 69 pages and had no empty pages or text
outside page margins. PDF and desktop/mobile screenshots were inspected. No real student quiz, simulation attempt,
reading progress or privacy-consent record was created or removed during this verification.
Operational kit: `~/banking-checks/srm-python-publication-20261121/` (preparation, review, publication and verification records).

## Historic published syllabus validation repair (UAT, 2026-11-21)

UAT runtime revision `a95b1f051` (status-record commit `5f361e77b`; snapshot
`/home/ubuntu/banking-sb/snapshots/20261121T180704Z`) restores the source/batch wiring for already-published curricula.
The same verified legacy repair was applied on PROD on 2026-11-22. The problem was not a student-menu or Robo Faculty route defect: published legacy builds pre-dated
`academic_syllabus_validations`, so `private.academic_validation_ok` correctly but misleadingly denied them as unvalidated.

- All 37 SRM Anna University syllabus PDFs were re-read from storage and byte-for-byte matched to their official Anna
  University CAC source URLs before their provenance fields were repaired. No textbook/e-book material was fetched or
  generated by this repair.
- Migration `20261121203000_backfill_verified_legacy_syllabus_validations.sql` created **75** historical records: 74 SRM
  build/admission-batch mappings and one already verified TCET mapping. It only includes a published/archived pre-workflow
  build with an accepted offering, a ready syllabus, a stored SHA-256 and an official source URL. New curricula still use
  faculty submission plus independent HOD review.
- The historical row records the original publisher/creator and explicitly says that no current HOD identity was inferred.
  It is not a blanket approval: `academic_validation_ok` still requires the saved hash and official URL to match the live
  source, so a source replacement immediately removes student and Robo Faculty access until it is revalidated.
- Exact read-only UAT check: the SRM Robotics & Automation 2026 student's **CS25C02 — Computer Programming: Python** now
  opens with the official source, **Download source PDF** and an available **Ask Robo Faculty** entry point; it has no failed
  app calls and no `validation pending` state. At that point it said **Preparation pending** because no licensed textbook
  topic package had been prepared. The 2026-11-22 Python publication above resolves that state for all 49 topics.

Canonical migration: DB-Scripts → *Banking LMS College Mode* →
`20261121T203000Z__backfill_verified_legacy_syllabus_validations.sql` (DEV/UAT/PROD applied).

## What it does

**Academics → Curriculum agent** (college-mode institutes; academic admins and platform admins build syllabus versions). Faculty,
HODs and principals work on lessons from the course workspace (tab **Lessons from textbook**) and the HOD inbox (see below).

1. **Documents.** Per programme the admin uploads the approved syllabus PDF (university / deemed / autonomous) and the prescribed
   textbooks (PDF, max 50 MB, bucket `curriculum-sources`, path `<institute>/<programme>/<uuid>.pdf`). A textbook needs the
   "college holds a licence or library copy" tick; its text is used to draft lessons. On UAT and PROD, original PDF downloads additionally
   require reviewed distribution permission through topic preparation.
   Every upload records its **source** (`issuing_body`: university, deemed university, autonomous, AICTE/UGC model curriculum,
   college website, publisher, author's e-book repository, library copy, other) plus optional link, publisher, edition, ISBN.
   `read_source` extracts text page by page (unpdf); under ~100 characters per page it is marked **scanned**.
2. **Build a version** (`start_build` → `extract_next` until it returns `draft`). The syllabus is read in page ranges of at most
   10 pages / 18,000 characters (8 pages for scanned PDFs, which go to the model as PDF pages). Each range returns courses
   (semester, code, title, credits, L-T-P, type core/elective/lab/project/audit/other, units with topics, prescribed textbooks,
   page numbers) plus the semester credit totals printed in scheme tables. The same code from several ranges is merged.
3. **Checks + self-repair.** Per semester the course credits (audit excluded) must equal the printed total; every non-elective
   course needs a semester and (except audit) credits; missing units / textbooks and odd code formats are warnings. If an error
   remains after the last range, one extra `extract_next` re-reads only the scheme pages with the failures listed and applies
   corrections **only for codes printed on those pages** and never to courses an admin edited. Remaining errors show in red.
3b. **Reconcile (deterministic, before and after the repair pass; `reconcile()` in the shared module).** An elective *option* with a
   real course code loses its semester (only elective *slot* rows belong to a semester). In a semester that matches the printed
   total only when its "audit" courses are counted, those courses become core (Anna University R2025 Life Skills / Physical
   Education are 1-credit and counted). Admin-edited courses are never changed. **Re-check against syllabus** (action `recheck`,
   draft only) re-runs reconcile + one more repair pass + the checks. The repair pass falls back to the first two page ranges
   when no scheme table was detected.
4. **Review.** Per semester: accept / reject / edit (semester, code, title, credits, type), "Accept all without errors".
   Edited courses are marked `edited`.
5. **Publish** (`publish_curriculum_build`): every pending course must be decided. Accepted non-elective courses are upserted
   into each section of the programme whose term has that semester number (`course_offerings`, matched on section + code,
   linked by `build_course_id`); elective options are reported and placed through elective groups. The previous published
   version of the same programme + regulation is archived; its courses that the new version dropped are removed unless they have
   activity (class sessions, grade components, assignments or lectures), which are kept.
6. **Delete** (`delete_curriculum_build`): same activity rule; kept courses are unlinked. **Regenerate**: new draft from the same
   syllabus with `replaces_build_id`; edited courses and already built lessons carry over.
7. **Lessons from the textbook** (`build_content`, per unit): the agent maps units to textbook pages once per textbook
   (`unit_pages`), then writes 3–6 lessons in its own words with page citations and 3 MCQs per lesson into a `trainer_curricula`
   (one subject per unit; rebuilding a unit replaces it), mapped to the institute. Every lesson and question must carry a word-for-word
   quote from the pages; see *Quality controls*. The unit waits for the HOD; the section courses (`course_offerings.curriculum_id`)
   are linked on approval. Scanned textbooks are refused with a message (upload the text PDF / ebook). A unit the book does not
   cover is refused ("… does not seem to cover unit N").

The agent does **not** search for or download textbooks; colleges upload licensed copies.

## Official syllabus-source finder and student curriculum route (UAT, 2026-11-21)

UAT commit `bc3b45a4c` adds a deliberately narrow way for an authorised curriculum contributor to find an
**official syllabus**, before the existing maker-checker flow begins. It is not a web-wide search or an automatic
publication feature.

- In **Curriculum agent → Documents**, the user can select the programme and choose **Find an official syllabus**.
  The finder starts with the institute's registered website and can accept up to four additional public source pages
  (for example, an official university, department, AICTE or UGC page). It follows only relevant links on the same
  site for one hop (at most 12 HTML pages and 30 PDF candidates).
- The Edge function accepts only public HTTP(S) URLs: no credentials, custom ports, localhost/private/reserved
  addresses or hostnames that resolve to them. It checks DNS at every redirect (maximum three), caps HTML at 1.5 MB
  and PDFs at 50 MB, and verifies the downloaded bytes are actually a PDF. A candidate is re-read from its source
  page when **Import & check** is clicked, so a caller cannot submit an arbitrary URL.
- Only an existing contributor (academic admin, principal, department HOD, or faculty teaching in that programme)
  can discover or import a source. `curriculum_source_contributor_access(program)` exposes that existing check to
  the caller-scoped Edge request before it fetches any external page.
- Import records the source URL and issuing body, stores the PDF in `curriculum-sources`, and then invokes the same
  `read_source` fingerprint/text duplicate checks as a manual upload. It does **not** run a generative model during
  discovery, create a curriculum version, or publish content. The HOD's separate review/publish step remains
  mandatory.

The student route was subsequently replaced by a dedicated learning page (below). The earlier
`/my-courses?area=courses&view=curriculum` link now redirects to `/academic-curriculum`.

Navigation: academic admin → **Institute Journey → Academic set-up → Curriculum agent**; eligible faculty/trainer
→ **Trainer Portal → College → Academic curriculum**; student → **Learn → Curriculum & Modules → Academic Curriculum**.

## Separate academic learning and trainer delivery (UAT, 2026-11-21)

UAT commits `43d912d56` + `ab98e4653` + `7a64c09b4` added `/academic-curriculum`; this is included in PROD `v1.1.30`.
This was the first learning-page/audience-separation release. YouTube discovery and a generated simulation per prepared
topic are available through the preparation workflow on both environments.

- **Academic Curriculum** has its own sidebar key (`academic_curriculum`), available through actual section
  enrollment. It shows subject cards, semester/search filters, syllabus units/topics and approved lessons.
  Each lesson offers reading, approved YouTube videos and a practice quiz. Practice scores do not change
  academic grades or attendance. Saving reading/quiz progress refreshes the subject cache so the status survives
  topic navigation. Topic labels in new generated lessons are matched to canonical syllabus labels;
  older lessons without an exact topic mapping remain accessible as unit reading.
- **Ask Robo Faculty** is optional within a unit/topic and prefills that context. Merely opening the curriculum
  does not start a class or generate anything. **My Courses** retains attendance, assignments, timetable and grades.
- **Trainer Curriculum** remains a separate destination and retains existing published corporate/general
  training assignments and module materials. A learner with both kinds of assignment can see both journeys;
  college enrollment no longer replaces the trainer-content menu or grants its subscription entitlement.
- **Topic board (UAT `5e536d73d`, 2026-11-25; not on PROD).** Both learner menus now list topics as numbered
  rows (aividya layout) with status badge and four actions. Shared UI: `src/components/curriculum/TopicBoard.tsx`.
  - *Academic Curriculum* opens on the subject the learner is working on, with subject chips across the top
    (**All subjects** = old subject list, `?browse=` param). Rows are grouped by unit and show lessons, practice
    question count, textbook/page and status (Not started / In progress / Complete = every mapped lesson read;
    topics without lessons show their readiness, e.g. Preparation pending). Actions: **Start/Continue/Review**
    (reader at that topic), **Lessons** (inline list, read state, practice score), **Practise** (reader on the
    quiz tab: `?tab=quiz&lesson=`), **Robo class** (reader with Robo Faculty open: `?tutor=1`; hidden while the
    syllabus is validation-pending). UAT also offers **Open study guide** for a validated topic awaiting a faculty lesson. **Robo Faculty** opens the interactive class.
    Component: `src/components/college/AcademicTopicBoard.tsx` (shares the `academic-content` query cache).
  - *Trainer Curriculum* (`TrainerTopicOutline.tsx`) keeps one card per curriculum (files, assessment,
    submission) but its topics are now rows with **Start/Continue/Review** (full content), **Lessons**
    ("Lessons in <topic>" index), **Practise** and **AI tutor** (AI Coach, grounded on the topic's lesson text).
    A topic without trainer lesson text shows **Get AI starter lesson** (AI Coach, prompt only, nothing stored;
    the trainer's lessons replace it once published); open topics also offer **Revise with AI**.
  - Known on UAT: Trainer Curriculum for a learner with 3 curricula took ~87 s to load (per-curriculum
    sequential queries, pre-existing); a missing uploaded file shows "File unavailable" (storage sign 400).
- `trainer_curricula.audience_type` is `college_academic`, `corporate_training` or `general_trainer`.
  The migration classifies proven academic links and exclusive corporate institute mappings. Ambiguous
  legacy rows remain general; no assignments or content are deleted. New academic-agent rows are classified
  by a trigger, and an academic row cannot be changed back through the legacy editor.
- `student_has_curriculum` requires academic section enrollment in the matching institute/programme and an
  accepted course in a published/archived syllabus version. A direct or institute-wide training assignment
  cannot grant academic access. Legacy direct/cohort/institute assignments retain their behavior; a trainer-only
  recipient is never interpreted as a student grant. The student training page uses `my_assigned_curricula`
  as the authority, rather than broadening it with client-side cohort matching.
- The training page resolves assigned curriculum IDs first, then restricts curriculum/assignment reads to
  those IDs and the student's recipient/cohort rows. The previous full assignment-table scan took ~43 seconds
  in a live UAT check with 2,706 assignments; it is no longer part of the learner page.
- Restrictive RLS guards on curriculum parents/children cover historical broad authenticated read policies.
  Draft/returned academic units and answer keys are hidden from learners. Academic writes go through the
  college agent and HOD review, not generic trainer editors/generation endpoints. Trainer editors omit academic rows.
- New authenticated RPCs: `my_academic_subjects`, `academic_subject_content(p_offering)` and
  `record_academic_learning(p_offering,p_topic,p_answers)`. The reader returns approved lessons and safe question
  fields only; the server validates enrollment/topic ownership, records reading and scores the submitted choices.
  Answer explanations are returned after submission. Direct academic progress writes are blocked.
- **Content readiness:** at the start of this release UAT had 7,795 parsed course records and **zero linked
  textbook curricula**. Published syllabus topics therefore appear immediately, but missing lesson content
  is shown as awaiting publication. Faculty still upload a licensed textbook, build units, and obtain independent
  HOD approval. No source books were downloaded or bulk-generated as part of this release.

Migration: `20261121120000_academic_curriculum_learning.sql`; archived under DB-Scripts → Banking LMS College Mode
as `20261121T151008Z__academic_curriculum_learning.sql` (DEV/UAT/PROD applied).
Checks: isolated SQL tests cover academic/corporate/dual-context access, cross-institute denial, HOD publication,
hidden drafts/answers, retained legacy subtopic videos and server quiz scoring. UI tests cover subject/topic navigation,
optional tutor context, quiz submission, missing material and unsafe video/source URL rejection.

Release verification: 52 targeted unit/component tests passed; 14 live browser checks passed on UAT, including
dual-context and corporate trainer delivery, server-scored quizzes, saved progress after changing topics, tutor
prefill and mobile overflow. Temporary QA users/institutes/curricula and their consents were removed (verified zero
remaining). Read-only SRM verification found 21 offerings for a sampled enrolled account; one sampled subject
exposed six units / 29 syllabus topics and no approved textbook lessons. Latest UAT deployment backup:
`/home/ubuntu/banking-sb/snapshots/20261121T152153Z`; final app/remote revision `7a64c09b4`.

## Curriculum-linked global language practice (UAT and PROD 2026-11-28)

UAT revision `fafad8db1` adds a first language-elective pathway to the existing Academic Curriculum and Robo
Faculty surfaces. It is deliberately course-scoped: it does not claim a qualification, award credit or set a grade.
The original UAT snapshot is `/home/ubuntu/banking-sb/snapshots/20261128T072359Z`; the UAT-built bundle was
`index-DgStfxbe.js`.

- A conservative course-title classifier recognises named **German, French, Spanish and Japanese** language-study
  electives, plus a generic `Foreign language` / `Modern language` title when a named target cannot be established.
  A target locale is exposed only for a genuine language-study title; courses such as *French Revolution* or
  *Japanese Literature* do not become language electives. CEFR is displayed only when the course code or title names
  one level.
- An approved language elective shows the **Global language pathway** in Academic Curriculum. It can prefill a Robo
  Faculty class in the course language (German `de-DE`, French `fr-FR`, Spanish `es-ES` or Japanese `ja-JP`), while
  retaining the existing Indian-language guidance choices. Validation-pending syllabi remain hidden from students.
  The college retains assessment authority: Robo Faculty is practice, not a certificate, grade or credit service.
- Student access to an academic language elective requires all three server-side conditions: enrollment in the offering, an approved/validated language
  syllabus, and the `foreign_language_practice` entitlement. The Robo Faculty outline, class start and existing-class
  read/continue actions enforce that entitlement. The user sees a clear account-access message when it is disabled.
- The migration `20261128100000_foreign_language_practice_rbac.sql` registers the entitlement for the student,
  trainer, teacher and institute audiences, mirrors it into role policies (`student` view; staff create/edit/view),
  and appends it to existing student allow-lists. All plan tiers start enabled, so an administrator can deliberately
  control it through the existing Menu Access/RBAC screens without silently removing current course access.
- Course faculty and college leaders continue to need their existing `robo_faculty_role` course authorization. Their
  Instructor playbook now displays the target language and named CEFR level, and its generation prompt asks for
  course-level reading, listening, speaking and writing practice where the unit supports it. Faculty remain the
  assessors of proficiency, grades and academic credit.

### Menu visibility correction (UAT and PROD 2026-11-28)

The original data/RBAC release correctly enabled the entitlement, but did not render a discoverable navigation entry
in the relevant journeys. UAT revision `eb9c6b673` and production v1.1.66 revision `3b8dbc1e5` correct that UI
visibility without changing the database or broadening access:

- **Student:** **Curriculum & Modules → Foreign Language Practice** opens
  `/academic-curriculum?focus=foreign-language`. It appears only when the student's own enrolled courses include a
  recognised language elective; the focused view contains only those language courses and keeps the focus while the
  student opens and returns from learning content.
- **Trainer / Faculty:** **College → Foreign Language Practice** uses the existing course workspace, filtered to
  language offerings the user teaches or heads. Existing course and `robo_faculty_role` checks still govern all
  content and practice actions.
- **Institute / college:** **Academics → Foreign Language Practice** is college-only, respects the existing
  `institute` menu control, and opens the academic course view filtered to recognised language offerings.
- **Platform admin:** **Users & Roles → Foreign Language Practice** opens Plan Menu Access pre-filtered to
  `foreign_language_practice`; the existing Plan Menu Access permission still governs that page.

Deployment verification on UAT: the migration created four menu-control rows and four role-policy rows; the deployed
`robo-faculty` source hash matched the UAT checkout; the built bundle contains `foreign_language_practice`; and the
live Edge Function CORS preflight returned 200. Sixty focused student, faculty, language and RBAC tests passed before
the original release. The visibility correction was rebuilt on UAT from revision `eb9c6b673`, with bundle
`index-Cox54v1c.js` and snapshot `/home/ubuntu/banking-sb/snapshots/20261128T153939Z`; 43 focused navigation,
curriculum, course-filter and RBAC tests passed. Existing lint diagnostics in UAT's shared LLM/TTS fixtures were
unchanged.

Production v1.1.65 is GitHub revision `9703d350d` on `release/prod-v1.1`. The migration committed in one
transaction in `banking_prod`. It registered four menu controls and four role policies and added the entitlement
to all 278 existing student access lists. All five plan tiers were enabled at release. The 81 focused student,
faculty, speech and RBAC tests passed on the release revision. The live site served the verified production bundle
`index-CpUSlZaq.js`, all nine deployed Edge Function files matched the revision, and anonymous browser checks
on `/academic-curriculum` and `/my-courses` reached sign-in.

Production v1.1.66 is tag `v1.1.66`, GitHub revision `3b8dbc1e5`, and is a frontend-only menu-visibility correction
(no migration). The live bundle is `index-gw9vIOxM.js`; the application snapshot is
`/data/backups/prod-language-menu-20261128T154810Z`. The public focused curriculum route and asset returned the
released bundle, all seven changed frontend source files matched the release manifest, and the bundle contained no
development or UAT origins. Production data verification remains four enabled audience controls, four view-capable
role policies, and 278 student permission lists containing `foreign_language_practice`.

The pre-migration backup of the three RBAC tables is in `/data/backups/prod-college-language-rbac-20261128T075535Z`
on the Banking production VM. The application rollback snapshot is in `/data/backups/prod-college-language-20261128T080002Z`.

### Individual German practice on UAT and PROD (2026-11-29)

The learner whose mobile ends in **5335** can open **Curriculum & Modules → Foreign Language Practice** on
both environments. UAT opens **Private German practice** directly. On PROD, select **German I** and open
the subject. **University syllabus for practice** shows three expandable units with six topics each.
Select a unit and topic in Robo Faculty to start a class in German. The original greetings warm-up and its
class history are also accessible.

The Curriculum Agent mapped **UC25F01 Deutsch I** from Anna University’s R2025 B.E. Civil Engineering
syllabus. The three units cover basics and introductions, grammar and everyday vocabulary, and everyday
communication. The practice page links to the original document. The PDF downloaded through the learner’s
LMS account matched the university copy byte for byte. [Anna University syllabus, pp. 54–55](https://cac.annauniv.edu/aidetails/afug_2025_fu/Civil/B.E.%20Civil%20Engineering%20.pdf#page=54)

| Environment | Individual zero-credit practice | Regular semester courses |
|---|---|---|
| UAT | `PL-PRACTICE-DE` | 13 at Rajeev Gandhi, MMS Finance |
| PROD | `PL-PRACTICE-DE` (was `PL-DEMO-LANG-DE` until v1.1.128) | 11 at SRM Easwari, B.E. AUTO |

The PROD demo had pointed to the general Foreign Language slot in the programme table. That slot has no
units. The selected subject now reads the outline from its assigned, published practice curriculum.
The outline is scoped to the learner and offering, with the existing course-access and language-entitlement
checks. The elective’s source and headings are stored in `trainer_curricula.metadata.practice_syllabus`.

For formal publication at SRM Easwari, the Curriculum Agent prepared **AU R2025 – Deutsch I elective v1**.
An independent authorised reviewer can open it through **Institute Journey → Academic set-up → Curriculum
agent → B.E. Civil Engineering**. The elective is in draft in both environments. The individual practice
is already live and carries zero academic credit.

UAT revision `871c6b52c` serves `index-DJApVbYH.js`. PROD release `v1.1.68`, revision `6da497a6d`,
serves `index-Bgu72DD-.js`. Signed-in browser checks on both environments opened Foreign Language Practice,
expanded the three units, matched all 18 topic labels to the Robo Faculty selector, and started a German
directions lesson. The learner’s semester course counts were also checked.

UAT has the pre-mapping data and rollback SQL in
`/home/ubuntu/banking-sb/snapshots/20261129T024153Z/german-outline`. PROD has the corresponding data
snapshot in `/data/backups/prod-german-outline-data-20261129T024236Z` and the application rollback snapshot
in `/data/backups/prod-german-syllabus-20261129T024622Z`. The earlier UAT snapshot
`~/banking-sb/snapshots/20261129T015853Z/private-german-demo/remove-private-access.sql` contains the
procedure for revoking the individual assignment while preserving class history.

### Guided Robo Faculty language practice (UAT and PROD 2026-12-01)

An approved foreign-language elective now presents a focused practice flow above the existing Robo Faculty
class controls. It reuses the existing class modes and session history rather than creating a second language
learner record or academic-grade system:

- **Learn phrases** (`teach`) provides up to three useful course-topic phrases and a short response; **Read &
  listen** (`revision`) provides a short original dialogue and comprehension check; **Speak with Robo** (`viva`)
  provides a short conversational cue; **Write it** (`example`) asks for one or two lines then gives a corrected
  version with at most two explained changes; and **Role-play** (`case_study`) provides a practical, topic-linked
  exchange. The prompt explicitly keeps each activity within the approved syllabus topic or essential beginner
  language needed to use it.
- The course language remains the target practice language. The learner's **Explanation language** selector
  changes Robo Faculty's explanation and feedback language only. The short assessment checks vocabulary and
  comprehension from that class and is not labelled as CEFR, proficiency, credit, grade, or speaking-pronunciation
  scoring.
- The activity header has Reading, Listening, Speaking and Writing indicators. Each is calculated only from
  completed existing Robo Faculty sessions for a real syllabus topic; it is topic coverage, not a proficiency
  claim. A language class loads up to 100 prior sessions so the coverage remains accurate beyond the usual recent
  history window.
- **Speak with Robo** adds explicit microphone disclosure before a conversation starts. Audio is sent to
  speech-to-text; the resulting text (not an audio recording) is stored in the class conversation. It has live
  captions, a Pause control, automatic pause when the tab becomes hidden, and a typed-response fallback. Transcript
  feedback may suggest a more natural phrase but does not claim phoneme, accent, or pronunciation scoring.
- Faculty narration has **Listen slowly** for language classes. The server TTS path receives `slow: true`, uses a
  separate cached rendition, and browser fallback lowers its speaking rate. This does not change standard course
  narration.

There is no schema migration, new provider, or new entitlement: the flow uses the existing
`robo_faculty_sessions`, `robo-faculty`, speech-to-text and `elevenlabs-tts` access controls. UAT is revision
`a069b19cf`, bundle `index-DZ4lUdsT.js`, snapshot
`/home/ubuntu/banking-sb/snapshots/20261201T022222Z`. The deployed `robo-faculty`, shared Robo Faculty prompt
helper and `elevenlabs-tts` sources match that revision byte-for-byte; both Edge Function CORS preflights return
200.

Production is **v1.1.70**, release-branch revision `e61b528b4` (tag `v1.1.70`), bundle
`index-WNU-tzse.js`. The atomic release made rollback snapshot
`/data/backups/prod-guided-language-practice-20261201T023210Z` before updating source, edge functions and the
frontend. The public candidate login, Academic Curriculum foreign-language route and My Courses each returned 200;
the public bundle has the activity picker, microphone disclosure and slow-listening control, and the three changed
Robo Faculty/TTS runtime files match the signed release manifest.

## SRM Semester 1 journey verification and repairs (UAT 2026-11-21; PROD 2026-11-22)

UAT revisions `fe7dc5cf6` and `7e6cab441` repair extraction and recover completed textbook builds after a lost
browser response. The code is included in PROD v1.1.30; the 25 outline repairs and MBA consolidation were promoted in
v1.1.31 using exact baseline guards. Original UAT backup: `/home/ubuntu/banking-sb/snapshots/20261121T155509Z`.

- The real-data audit covered **201 Semester 1 offerings across 22 SRM Easwari programmes**. All offering/build
  links were valid, with no duplicate course codes within a section. Student curriculum RPC reads were checked
  for all 201 offerings using disposable enrollment inside a rolled-back transaction.
- **25 empty outlines were restored from already-approved syllabus sources.** Twenty-two were matched to
  another approved extraction with identical course-section text; three were transcribed from exact source
  headings/topics (Biomedical EE25C04 and Structural Engineering ST25101/ST25102). This includes CSE English
  Essentials and Makerspace. No lessons or quiz content were invented or published into real student courses.
- MBA MB25C01 had each of its six unit numbers twice. The repair retains each distinct topic under one unit
  number. The exact guarded UAT data repair is tracked as `scripts/release/repair-srm-semester-one-outlines.sql`.
  Six Technical Seminar offerings retain no units because their uploaded sources contain only scheme entries.
- The extractor now explicitly includes unnumbered skill sections and lettered activity groups. `mergeUnits`
  combines repeated unit numbers and preserves distinct topics across extraction chunks. Previously `mergeCourse`
  retained whichever chunk had more units and could discard the other chunk's syllabus content.
- A live QA generation produced four evidence-checked lessons and twelve questions, but its browser connection
  closed before the response arrived. `buildUnitContent` now recovers a saved result after `FunctionsFetchError`:
  it performs up to 20 checks two seconds apart, restricted to the same faculty, book, unit and a save made
  after this request started. It never repeats the generation call. Server validation errors still surface directly;
  unsuccessful recovery asks the faculty to refresh and check before rebuilding.
- Faculty/HOD/student browser testing used four disposable accounts and a separate SRM QA programme/section
  containing copies of CSE's ten Semester 1 courses. Coverage included faculty subject access and PDF upload,
  duplicate rejection, HOD syllabus publication, return with reason, rebuild, independent approval, hidden drafts,
  hidden quiz answers, all ten student subject readers, filters, persisted reading/quiz progress, optional tutor
  context, mobile width, department isolation and self-approval denial. Real student consent/progress was untouched.
- **Real-use setup is still incomplete:** SRM has no faculty assigned to its Semester 1 offerings and no HOD
  mappings. The user was asked for the existing login emails and departments. Real programmes also have no
  textbook uploads or approved textbook lessons; the recovered syllabus outlines do not change that readiness.

Validation: 43 targeted unit/component tests passed. TypeScript has the same 24 pre-existing diagnostics as the
previous release, with no new diagnostics. Test scripts and evidence are in
`/home/ubuntu/banking-checks/srm-sem1-20261121/`; `audit-before.json` preserves the pre-repair outlines.
The final UAT browser smoke passed for all three roles. A controlled lost-response test recovered the saved
unit in the faculty page with exactly one generation request attempt (intercepted; no extra paid call).
Cleanup verified zero remaining owned QA accounts, programme/section, textbook objects or generated content.
All 201 original subject mappings remain; only the documented 26 outline corrections changed real curriculum data.

## Quality controls (UAT + PROD, 2026-11-18)

Roles (`private.can_contribute_curriculum(program)`, `private.can_check_curriculum(program)`):
- **Contributor** — academic admin, principal, HOD of the programme's department, faculty teaching any course in the programme
  (`course_faculty` → offering → section → programme). Contributors read the programme's sources/versions/courses, upload sources
  (storage + row; delete only their own) and build lessons.
- **Checker** — the HOD of the programme's department; when that department has no HOD, the principal or an academic admin.

Checks:
- **Duplicates** (`read_source`): sha256 of the file and sha256 of the normalised text (≥ 2,000 chars). A second copy in the same
  programme + kind, whether the same file or a re-saved copy with the same text, fails with "Duplicate of "<title>" uploaded on
  <date>. Delete this copy." (`duplicate_of` set). Hashes are written only by the agent (trigger `curriculum_quality_guard`).
- **Mapping**: the textbook must belong to the course's programme and institute.
- **Hallucination** (`_shared/curriculum-quality.ts`, `checkUnitContent`): each lesson needs ≥ 1 and each question 1 quote from the unit's
  pages, at least 5 words. A quote counts when it matches the pages exactly (ignoring case, punctuation and spacing), or when 80% of
  its 4-word runs are on the pages. Unsupported lessons and questions are dropped. If nothing survives, nothing is saved (422).
- **Duplicates in content**: lessons with ≥ 0.8 key-word overlap are dropped. Question stems already used in the unit or in other units
  of the course are dropped. Malformed questions (fewer than 2 or more than 6 options, repeated options, bad answer index) are dropped.
- **Report** saved in `curriculum_subjects.metadata.quality` and shown to the HOD: prescribed book yes/no (title match against
  the syllabus textbooks); kept/removed counts; lessons copying ≥ 12 words verbatim (flagged, not removed); syllabus topic
  coverage with the missing topics.

Maker-checker:
- Unit state lives in `curriculum_subjects.metadata` (`review_status` pending/approved/returned, `built_by`, `built_at`,
  `reviewed_by`, `reviewed_at`, `review_note`). The course aggregate is `curriculum_build_courses.content_review_status`
  (+ note, checked by/at). Clients cannot change these (guard triggers); only the agent and the definer RPCs can.
- `review_curriculum_content(course, 'approve'|'return', note)`: checker only. Return needs a reason. **The person who built
  a pending unit cannot approve it.** Approve links the section courses.
- `curriculum_content_for_review(course)` returns units, lessons, quotes, questions, report and `can_check` to contributors.
  `curriculum_review_queue(institute)` is the checker's inbox: draft versions to publish plus courses with pending lessons.
- **Robo Faculty** grounds a class only on units that are not pending or returned. Content without `review_status` (built before
  2026-11-18) counts as approved.
- **Publish** (`publish_curriculum_build` → `private.assert_can_publish_build`): only the programme's checker, and never the
  person who created the version. The academic admin still accepts or rejects courses. The HOD sees a read-only version review
  with **Publish** in the inbox. A college with one admin and no HOD or principal cannot publish its own versions; another admin,
  a principal or a PluginLive admin must.

UI: Trainer portal → **College overview** opens with *Curriculum waiting for your review*, shown only when there are items.
Course workspace → **Lessons from textbook**: pick or add a textbook, Build / Rebuild per unit or Build all, status, built by,
checks, an expandable lesson view with quotes and answers, and HOD Approve / Return. The admin Curriculum agent's "Lessons"
dialog is the same panel.

Measured on UAT 2026-11-18 (CS25C01, 6-page test book): 5 lessons and 15 questions, all verified, prescribed yes, coverage 16–17
of 18 topics. A build takes 16 s to about 3.5 min depending on the gateway (the page waits up to 4 min). If the page is closed
during a build, the result is still saved.

## AI route

Two tasks, both on the agent's **own gateway key** (alias `college-curriculum-agent`, model-restricted to these two tasks; soft
budget alert $25 UAT / $100 PROD, never a hard block) through its own `llm_provider_configs` row (`application_feature =
'college-curriculum-agent'`, priority 1). The agent prefers that row, then `generate-trainer-curriculum`, then `global`.
Spend per key: gateway `/key/info` (UAT key file `~/litellm/college_curriculum_agent_vkey.txt` on the UAT host; PROD
`~/pl-v2-setup/college_curriculum_agent_prod_vkey.txt` on DEV).

- **`pl/college-curriculum`** (text): gemini-2.5-flash, reasoning disabled → gpt-6-luna, 120 s, 0 retries.
- **`pl/college-curriculum-scan`** (any request carrying a PDF `file` part — scanned syllabus pages): gemini-2.5-flash,
  reasoning disabled → **gemini-3.8-flash** low, 120 s, 0 retries. Gemini-only so the fallback can still read the scan
  (GPT cannot). The gateway hook does not check file parts, so the agent picks the task (`callAi` in `index.ts`).

Registered 2026-12-07 on UAT (`~/litellm/apply_policy.py`, backup `policy-backups/tasks-20261207T020537Z.json`) and PROD v2
(ConfigMap `pl-ai/litellm-files` `tasks.json` — subPath mount, so `rollout restart deploy/litellm`; CM backup in
`~/pl-v2-setup/backups/`). Verified on both with the new key: text normal → gemini-2.5-flash, `mock_timeout` → gpt-6-luna;
scan with a PDF normal → gemini-2.5-flash, forced fallback → gemini-3.8-flash read the PDF correctly; any other task → 403.
Check kit: `~/banking-checks/curriculum-gateway/check.py <keyfile> <gateway> s.pdf`. DEV banking uses the UAT gateway.

## Measured behaviour (2026-11-16)

- 57-page KCG R2023 B.E. CSE syllabus: 131 courses, ~90 s, all 8 printed semester totals matched on UAT (twice) and in most DEV runs;
  a failed check is fixed by the repair pass or shown in red. 336-page CC-BY textbook: 5 units → 26 lessons, 78 MCQs, ~20 s per unit.
- 30-page ranges made the model skip most courses; `temperature: 0` made it loop until the 16k-token cut-off — don't add either back.
  A cut-off answer is a retryable 503; the browser retries each range twice (240 s timeout) before showing "Retry this part".
- The UAT gateway path cuts a single call at about 60 s; ranges are sized to stay under it.

## SRM Easwari Engineering College — Anna University curricula (UAT + PROD, 2026-11-16)

**PROD (2026-11-16 ~18:05Z, user's go):** the confirmed UAT result was copied, not re-generated: 37 PDFs uploaded to PROD storage at the same paths; `curriculum_sources` (37), `curriculum_builds` (37 published + 4 archived), `curriculum_build_courses` (7,787) and the 899 `course_offerings` imported with the same ids (institute, programme and section ids are identical on UAT and PROD); the 1,172 modelled courses removed (no activity; backup `/data/backups/srm_prod_old_offerings_20261116.csv` on the PROD VM). Fingerprint of (section, code, credits) identical on UAT and PROD; 0 empty sections, 500 memberships unchanged.

 Source: Anna University CAC pages for **non-autonomous affiliated
colleges** (`cac.annauniv.edu/aidetails/ai_ug_cands_2021ft.html`, `…ug_cands_2025ft.html`, `…pg_cands_2025ft.html`).
Batches → regulation: 2023/2024 batches (Sem 5–8) **R2021 (Revised)**, 2025/2026 batches (Sem 1–4) **R2025**; PG (2025/2026
batches) R2025. 37 official PDFs (15 UG × 2 + 7 PG; R2021 books 337–421 pages), one syllabus source + one version per programme
and regulation (`AU R2021` / `AU R2025`), all **published**. Kit: `~/banking-checks/srm-anna/` (`manifest.tsv`, `run.cjs`,
`recheck.cjs`, `publish-all.cjs`, `plan.json`); ~900 AI calls, ~45 min wall time with 8 in parallel.

**Review rule applied (as the reviewing admin):** accept non-elective courses with a real course code in the semesters the
regulation covers; elective slot rows ("PROFESSIONAL ELECTIVE – I") rejected; a semester whose accepted credits exceed the printed
total is **held** (rejected, old courses kept; hand-corrected the same day, see below): R2021 Civil Sem 5–6, CSBS Sem 7, IT Sem 5, and R2025 M.E. Structural Sem 3
(no printed totals, 17 courses). Result: **887** Anna University section courses placed; **1,132** old script courses removed from
sections that received agent courses (backup CSV `~/banking-sb/snapshots/srm_script_courses_removed_20261116.csv` on UAT); 40 old
courses remain only in the held semesters; 0 empty sections; 500 student memberships unchanged. R2021 Sem 5–8 carry few core
credits by design (most credits are elective slots), so the red total checks on those versions count the slot rows.

**Held semesters hand-corrected 2026-11-16 (user confirmed Anna University's affiliated curriculum is right for SRM Easwari).**
New versions copied from the published ones (no AI), corrected from the PDF scheme tables, published (old versions archived):
R2021 Civil Sem 5 CE3501/CE3502/CE3503/CE3511 lab/CE3512 project (12 cr = 21 − 3 PE) and Sem 6 CE3601/CE3602/AG3601/CE3611 lab
(11 cr = 23 − 3 PE − OE); R2021 CSBS Sem 7 GE3791 (2 cr = 14 − 4 slots); R2021 IT Sem 5 CS3591/IT3501/CS3551/CS3691/IT3511 lab
(16 cr = 22 − 2 PE); R2025 M.E. Structural Sem 2 ST25201/ST25202/ST25203/ST25204 lab (12 cr; 5 elective options removed) and
Sem 3 ST25301 training + ST25302 Project Work I (8 cr). Mixed-in elective options became unplaced electives; corrected rows are
marked `edited` (kept on regenerate). Script `~/banking-checks/srm-anna/held_fix.sql` (one transaction, temporary admin removed).
The last 40 script courses were removed (CSV `srm_script_courses_removed_held_20261116.csv` in UAT `~/banking-sb/snapshots/`).
**SRM on UAT now: 899 section courses, all from the agent, 37 published versions, 0 empty sections.**

Caveat (resolved — user confirmed Anna University's curriculum is correct): SRM Easwari is an **autonomous** institution with its own R2023 curriculum (codes like `231CSC301T`); Anna University's
affiliated-college curriculum was used on the user's instruction.

## Swaminarayan University catalogue and official-source map (UAT and production, 2026-11-23)

At the user's request, **Swaminarayan University** was mapped from its official current programme brochure, faculty pages and
official syllabus pages. Its registered website is `https://www.swaminarayanuniversity.ac.in/`. The catalogue has **159 active
degree/specialisation pathways across 18 faculties**. Specialisations are separate programme rows so a future syllabus or
admission batch cannot accidentally be attached to a neighbouring specialisation.

Production has its own active university record. Its campus is in Saij, Kalol, Gandhinagar district, Gujarat 382725,
as listed on the [university contact page](https://www.swaminarayanuniversity.ac.in/contact).
The release check matched all 159 programme records and their official PDF mappings on UAT and production.
Each of the 132 private production files was downloaded and verified against UAT by SHA-256, totalling 195,377,672 bytes.
The catalogue and repeatable verification queries are in the [Banking LMS release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/d41baa36173537ef7ee1fe2b629ddc47c0e2cbb8/QA/swaminarayan-university).

- **132 public, official University PDF sources** were imported through `import_official_source`, each with its public URL,
  SHA-256, page count and parsed text. They cover **42 programme paths / 6,185 pages** in the faculties where the University
  currently publishes programme-specific syllabus or teaching-scheme PDFs: Nursing, Law, Arts & Humanities, Education,
  Physiotherapy, Homoeopathy, Science and Engineering. The exact current/revised or honours document was selected where the
  source page also retained old-scheme material. One byte/text duplicate identified by the importer was removed; final source
  check: 132 ready, zero failed, zero duplicate URLs, zero missing URL/hash/page fields.
- At release, production had zero curriculum builds and no appointed Dean or HOD. Creating the production Dean appointment
  requires a verified production login. For student access, academic staff prepare a version from the applicable sources,
  obtain an independent review, validate the admission batch and assign the published courses to sections.
- On UAT the Dean received the institute role needed to start a build. The official 34-page B.Sc. (Hons.) Physics
  syllabus produced a 15-course draft. A separate one-course QA run verified HOD review, admission-batch validation
  and the enrolled student's PDF download. The fixtures were removed. The release rerun passed the UAT Dean access
  check and the academic learning-package regression.
- The University library points to its controlled e-resource / RemoteXs access at
  `https://library.swaminarayanuniversity.ac.in/Resources.aspx`. Both environments record the library link. Title-specific
  permission is pending for e-books used in lesson preparation.
- The official channel is `https://www.youtube.com/@swaminarayanuniversity7767`. It is recorded in the institute notes, but
  promotional channel videos are **not** curriculum videos. The platform discovers candidates only after a source-backed topic
  package exists, then requires a separate reviewer to assess relevance, teaching quality and language before publication.

### Demo access on UAT and production

For the demo account ending in 5335, **Institute Journey → Academic set-up → College** lists SRM Easwari Engineering College and Swaminarayan University first and labels them **(demo)**. Select **Curriculum agent** after choosing a college. SRM has 22 programmes and the account's existing learner enrolment gives it 11 SRM courses. Swaminarayan has 159 programmes and 132 official syllabus PDFs. Its student course list is empty until the university publishes courses and assigns a section.

The picker reads the account's `profiles.metadata.demo_college_ids` and displays matches from its authorized list of active colleges. Changing a demo preference preserves the user's home organisation, academic roles and class enrolments.

## Known gaps

- A college needs a checker before anything can be approved or published: a HOD per department (Academics → Heads of department),
  or else a principal or academic admin. Rajeev Gandhi College of Management Studies (PROD) had no HOD, no principal and no
  institute-role user on 2026-11-18, so only PluginLive platform admins could approve or publish there.

- Students see HOD-approved `course_offerings` through **Academic Curriculum** and can enter Robo Faculty from each
  subject. My Courses does not separately render a browseable textbook-lesson document library; Robo Faculty uses
  approved lessons as its grounded teaching content.
- Deleting a whole college that has sections fails in one cascade (older college-mode issue: `class_sections` →
  `academic_terms`). Delete in order (see `~/banking-checks/curriculum-agent/cleanup.sql`).
- `Development` has no college-mode code, so DEV deploys remove this function from the DEV stack.

## Checks

Quality controls: `~/banking-checks/curriculum-quality/` on DEV. On PROD (2026-11-18), `prod-rgcms/` ran the whole chain inside
Rajeev Gandhi College of Management Studies, on an isolated QA programme and section created by `fixture.sql`: 21 PASS covering
syllabus maker-checker (the creator cannot publish, faculty cannot, the HOD publishes) and lessons (duplicate refused, build, the maker
cannot approve, HOD approve, and a return with its reason). `db-rules.sql` also gave 20 PASS on PROD. Cleanup: `cleanup-files.cjs`
(storage API, so files leave the bucket), then `cleanup.sql`. `db-rules.sql` runs 20 role/maker-checker checks in a rolled-back
transaction (DEV + UAT 2026-11-18, all PASS). `e2e.cjs` is the live API flow (12 PASS): upload, both duplicate kinds, a student is
refused, build, faculty cannot approve, inbox, HOD approves. `neg.cjs` checks that an uncovered unit is refused. `ui.cjs` drives the
faculty tab and HOD inbox in a browser. Test book from `make_book.py`. Fixtures: `../journeys/fixture.sql` + `approve.sql`; cleanup
with `cleanup.sql`, then `../journeys/cleanup.sql`. Unit tests: `src/test/curriculumQuality.test.ts`.

`supabase/tests/college-curriculum-agent.sql` (rolls back; run on DEV, UAT and PROD 2026-11-16), `src/test/curriculumAgentChecks.test.ts`,
API/browser scripts in `~/banking-checks/curriculum-agent/` on DEV (`flow.cjs`, `content.cjs`, `publish.cjs`, `regen.cjs`, `rep.sh`,
`ui.cjs`; `CAG_ENV_FILE` / `CAG_BASE` point them at UAT). QA fixtures `fixtures.sql` / `cleanup.sql` + `cleanup-files.cjs`.

## Semester from course code, other-specialisation courses, medium of instruction — UAT `3f13254bd`, PROD `v1.1.94` `523fd8ea6` (6 December 2026)

**Semester from the code** (`_shared/curriculum-agent-checks.ts`: `semesterDigitByShape`, `semesterFromCode`, in `reconcile`).
For each code format (letters → A, digits → 9) the agent learns which digit is the semester from the version's own courses
with a known semester (≥ 6 courses, ≥ 90 % agreement, at least two semesters) and fills courses that have none. Elective
**options** get a code-stated semester only in stream-coded colleges (`hasStreamScheme`: codes `^[A-Z][0-9][A-Z]{2}[0-9]{3}$`,
C common + ≥ 2 other streams, e.g. RGCMS `H4PE533` → 4). Anna University options are borrowed from other programmes
(`GI3491`, `AU3791`: digit = owning programme's semester) and stay unplaced as before; AU core/audit courses do get the
code's semester (`GE3351` → 3, NCC levels → 2/4/6). Reviewer-edited courses are never changed. Elective options no longer
count in semester credit totals (their slot row carries the credits).

**Other specialisations** (`otherSpecialisationCodes`): in a stream-coded college, a department's version rejects other
streams' courses (only pending, unedited ones) and the review flags them "Belongs to another specialisation"; a reviewer
can still accept one. The department is passed to the checks in the agent (`applyReconcile`, `finalise`) and in both review
screens (`CurriculumAgentPanel`, `CurriculumReviewQueue`).

**Medium of instruction**: `institute_programs.medium` (default `en-IN`, 15 class languages) and `class_sections.medium`
override (migration `20261206090000_programme_medium.sql`, DB-Scripts `Banking LMS College Mode/20261206T044335Z__…`,
test `supabase/tests/programme-medium.sql`). Admin → Institute / Corporate Master → Colleges & departments sets it per
programme. `my_offering_media()` gives the learner's offerings' medium; Read/Board (AcademicTopicFlow) and Robo Faculty start
in it until the learner picks a language (`hasSavedLessonLanguage`). Since 2026-12-07 the agent **writes lessons in the
medium** (see below); English-medium programmes are unchanged.

**Data repair (PROD, 6 Dec):** a dry run over every draft/published PROD version showed one draft to repair — RGCMS MMS
Human Resources v2 (`c0d8a94b`). The agent's own `recheck` (temporary QA admin, removed) took it from 47 courses without a
semester to 4 (C1GE408–411, reviewer-edited generic electives) and rejected 19 Marketing/Operations/Systems courses; by
semester 1=10, 2=11, 3=42, 4=5. It stays a draft for the HOD. Published SRM AU R2021 versions would gain semesters only for
core/audit courses if regenerated; published versions were not changed. Kits: `~/banking-checks/curriculum-semester/`
(`recheck-uat.mjs` copies the PROD HR v2 draft into a temporary UAT draft and runs the deployed recheck; `medium-ui.cjs`).

**Learning sources (unchanged):** Open Library + Google Books are for textbook discovery only, not the syllabus. Only 38 %
of published courses have a prescribed textbook attached; NDLI / NPTEL / OpenStax / DOAB / Crossref lookups are proposed,
not built.

## End-to-end college sequence and three wiring fixes — UAT `e5e7433d7`, PROD `v1.1.95` `1e668f8db` (6 December 2026)

Tested on UAT with RGCMS MMS Finance as the real roles (faculty Reema 9820000010, HOD Varun 9820000011, temporary
student); kit `~/banking-checks/rgcms-e2e/` (`step1`…`step8`, state in `state-uat.json`; `lib.mjs` signs in by admin
magic link). The sequence that makes a lesson visible to a student:

| # | Who | Step | Where |
|---|---|---|---|
| 0 | Admin | College, programmes, sections with batch year, **students with logins enrolled in sections**, faculty/HOD, course faculty | Admin → Institutes, Users, Academics |
| 1 | Faculty/HOD (contributor) | Upload or import the official syllabus PDF(s) → agent reads → **Build** a version | Academic curriculum |
| 2 | Contributor | Accept / reject / edit each course of the draft | Academic curriculum |
| 3 | HOD (not the version's maker) | Publish → offerings linked by programme + semester + code | College overview → review |
| 4 | Faculty | Course → Lessons from textbook: validate syllabus source (exact passage) + admission batch | My Courses |
| 5 | HOD | Approve batch mapping | College overview |
| 6 | Faculty | Attach learning source (open licence / permission) → prepare topic → **video discovery** (required before approval) | My Courses |
| 7 | HOD | Approve the topic package | College overview |
| 8 | Student | Academic Curriculum: subject → topic → lesson / quiz | Student |

Fixes (migrations `20261206120000_curriculum_contributor_review.sql`, `…130000_publish_links_elective_offerings.sql`,
`…140000_publish_carries_validation_and_lessons.sql`; test `supabase/tests/curriculum-review-wiring.sql`, rolls back):
1. **Step 2 was silently broken** — Accept/Reject/Edit wrote `curriculum_build_courses` directly, which only academic admins may
   write; faculty/HOD clicks changed nothing without an error, so colleges without an academic admin could never publish
   (RGCMS PROD: only HR Sem I v1 ever published). Now `set_build_course_decision` / `save_build_course` (any curriculum
   contributor, draft only, loud errors); `src/lib/curriculumAgentApi.ts` uses them.
2. **Publish skipped electives** even when sections already list them (C2PE418, C2PE419, F4PE5xx) → no lessons, 0 topics.
   Publish now links them (same programme + code, same semester when set) and reports `electives_linked`.
3. **Re-publishing a version lost everything approved** — validation (keyed by build) and lesson packages (keyed by build
   course) stayed on the old version. Publish now carries approved validations for the same syllabus file and moves
   packages to the same course code + syllabus topic (`validations_carried`, `lesson_packages_moved`).

PROD RGCMS state (not changed by this release): 250 enrolled students are roster placeholders without logins
(`…@example.invalid`); the 2 RGCMS learners with logins are in no section; Finance/Marketing/Operations/Systems curricula
are unpublished Sem I drafts; HR v2 draft repaired 12-06; Sem II/IV autonomous syllabus is uploaded but unbuilt; no batch
validation, no lessons. Students see nothing until steps 0–8 are done on PROD.

### RGCMS go-live data, 6 December 2026 (UAT + PROD)

- **Students:** the 250 roster students (placeholders `rgcms<dept><batch><nnn>@example.invalid`) now have logins on UAT and PROD,
  keeping their roster rows and section places. Student n (Finance 2025 1–25, Finance 2026 26–50, HR 51–100, Marketing
  101–150, Operations 151–200, Systems 201–250) → mobile `99000000nn` (9900000001…9900000250), email
  `prakash.chinnadurai+(10+n)@gmail.com`, login `<mobile>@bankready.app`, role `student`. No onboarding emails were sent.
  Mapping CSVs: `~/banking-checks/rgcms-students/rgcms-students-{uat,prod}.csv` (identical); script `link.mjs` (resumable).
- **PROD MMS Finance (steps 1–7 as faculty Reema / HOD Varun):** version "RGCMS Autonomous MMS 2025-26" v1 built from the
  Sem I & III and Sem II & IV (v2) autonomous PDFs (493 pages, 101 courses, all with a semester, 42 other-stream courses
  auto-rejected), published by Varun (55 offerings linked: Sem 1 13/15, Sem 2 8/8, Sem 3 24/26, Sem 4 10/11; 32 electives).
  Batches 2026 and 2025 validated (source verified against rgcms.edu.in) and approved; first lesson C2PM412 "types of
  research" (OpenIntro Statistics, 3 questions, 2 videos) approved. Student 9900000026 sees 21 subjects with curriculum and
  the lesson; 9900000001 (2025 batch) sees 34. The older Finance draft "Autonomous MMS 2025–26 · Semester I" v1 is still in
  the HOD queue (superseded; not deleted). Kit `~/banking-checks/rgcms-e2e/` (`state-prod.json`).
- **Fix 20261206150000:** publishing links electives without renaming them (the syllabus prints slot headings such as
  "Elective Course 2: …"). The college's list and the syllabus disagree on some elective codes (e.g. F4PE534 is "Behavioural
  Finance" in the college list, "Fixed Income Securities" in the syllabus) — for the college to confirm.

## Own gateway key, scanned-syllabus fallback, lessons in the medium — UAT `0bf208641`, PROD `v1.1.96` `44c1f9894` (7 December 2026)

- **Own key / row** and **`pl/college-curriculum-scan`**: see *AI route* above.
- **Lessons in the medium of instruction**: `programmeMedium()` reads `institute_programs.medium`. For a non-`en-IN` programme
  the unit build (`buildContent`) and the faculty topic package (`prepare_academic_topic`) tell the model to write lessons, key
  points, questions, options, explanations and the simulation's learner text in that language and native script, with
  subject terms in English in brackets. **Evidence quotes and simulation facts stay verbatim in the source's language**, so the
  evidence checks are unchanged. The topic stores `metadata.language` (e.g. `ta-IN`); the HOD reviews it in that language.
  Read/Board does not offer to "translate" a lesson that is already in the learner's chosen language.
- **Duplicate checks for non-Latin scripts**: `norm()` keeps only `a-z0-9` (it matches English sources), so Tamil stems
  collapsed to their English terms and were dropped as duplicates (first UAT run: 422 "Questions kept: 2; duplicate: 1").
  Stem and lesson identity now use a script-aware key (`textKey` in `_shared/curriculum-quality.ts`); quote matching unchanged.
- Re-test: UAT RGCMS MMS set to `ta-IN` temporarily → "research approaches" package: Tamil lesson + 3/3 Tamil questions,
  English evidence verbatim, `language: ta-IN`, then medium reverted and the package removed (`medium-ta-check.mjs`).
  PROD: same topic in `en-IN` as Reema → 3/3 questions, `language: en-IN`, spend landed on the new PROD key; test package
  removed (`prod-medium-check.mjs`). Kits in `~/banking-checks/rgcms-e2e/`. No DB migration (config rows only).
- Tests: `src/test/curriculumQuality.test.ts` (Tamil stems/lessons), academic + curriculum suites 217 passed.

## Lesson generator quality rules + first open-textbook trial — UAT `dba2eef6b`, PROD `v1.1.128` (11 December 2026; the books and lessons are on UAT only)

`prepare_academic_topic` (college only; `learning.ts`, `_shared/academic-learning-quality.ts`):

- **Page choice.** `from_page`/`to_page` still works. New optional `page_ranges: [[from,to],…]` takes up to four ranges, 26 pages in
  total, for topics whose parts sit in different chapters. Bad ranges are refused. No screen sends it yet.
- **Headings.** `separateLessonHeadings` puts "## Worked example" / "## Summary" on their own line before saving. Models often
  write them inside the paragraph and the reader then shows raw `##`.
- **Repeats.** The prompt now receives the unit's earlier lessons. `repeatedSentences` refuses a lesson that copies two or more
  sentences (ten words or longer) from another lesson of the same unit. Repeated refusals mean the book has nothing separate on that topic.
- **Prompt rules.** Recalculate worked examples and reach an answer; no other country's laws, taxes or agencies; no source page,
  section or example numbers; cover every part of the topic that the pages support. These are instructions, not checks, so a
  person must still read every lesson.

**Open textbooks.** Only CC BY / CC BY-SA books without an AI-use ban are allowed (OpenStax bans AI use; NC licences are out
because colleges pay). RGCMS MMS Finance on UAT has Carr, *Principles of Financial Management* and Thompson, *Financial
Management* (both CC BY 4.0). C2PM414 Corporate Finance has 30 of 39 topic lessons waiting for HOD review. The other 9 need college notes.
Known error in Carr: Example 9.2A prints NPV $69,058 / IRR 13.7%; the correct values are $95,154 / 16.6%.

To replace a pending draft: HOD returns it (`review_academic_package`), the maker calls `revise_academic_package`, then generates again.
Always pass the book and pages: the bulk "Generate missing topics" button uses whichever book is selected first.
