---
type: reference
tags: [banking, lms-v1, trainer, curriculum, source-grounding, uat, prod]
---

# LMS v1 — Source-grounded trainer curricula

**V1.1.180 is live on UAT and production.** The Trainer Portal’s Curriculum Builder turns uploaded material into a draft that staff can review, publish and assign. The source-grounded authoring and menu changes first shipped in V1.1.141, followed by the Foreign Language routing correction in V1.1.142.

## Long-workbook topic maps on UAT and production (25 December 2026)

In **Trainer Curriculum → Curriculum Builder**, open the existing curriculum and choose **Create a new draft topic-map version**. The builder reads the original PDF from private storage, including files uploaded before this release. It samples passages across the workbook and shows how many pages contributed evidence. The generator and reviewer use the same passage IDs. Each saved citation carries its source, page and verified quote.

Completing a build opens **Review topic map**. The saved report lists draft topics and the reason for each omission. Reopening a running curriculum resumes its status check. The database saves the reviewed topic, lesson, quiz and completion status in one transaction. A failed rebuild preserves the previous draft. `record_curriculum_source_build` and `save_curriculum_source_map` are restricted to the service role. Trainers can confirm rights on sources in a curriculum they manage through `save_curriculum_source_entry`.

Signed-in browser checks on both sites uploaded and inspected a private 318-page QA PDF, confirmed usage rights, rejoined a running build, opened Review and reopened the saved draft after refreshing. The saved topic cited page 318 and included a lesson and ten questions. One deliberately unsupported proposal appeared with its reason. The positive test ran the release handler against each site's private file and live database with controlled generator and reviewer responses. The hosted build endpoint handled the rights and active-job checks. Both sites' temporary accounts, files and drafts were removed.

Each release branch passed 138 focused tests. A separate Deno spreadsheet test passed, and both updated edge handlers passed type checking. An earlier local replay of the reported NISM workbook selected evidence from all 315 readable pages out of 318, including a verified citation to page 317. A read-only comparison confirmed that the original production resource, curriculum metadata and topic count were unchanged by deployment. [UAT commit](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/8d07c26fc1bf6539f799fa1d0a0afe8abe7f1a6a) · [Production release](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.180)

Recovery snapshots are `~/banking-sb/snapshots/20261225T073346Z` on UAT and `/data/backups/prod-v1180-20261225T074132Z` on production.

## Curriculum source uploads on UAT and production (24 December 2026)

V1.1.178 fixes HTTP 403 when a trainer saves a PDF or a learning link under **Curriculum Builder → Source
library**. The read policy on `curriculum_resources` used to look up the new source before the insert had
finished. It now checks staff access against the parent curriculum, so the insert can return the new source
ID. Assigned learners can read sources cited in the active published version. An unrelated trainer cannot
read or add sources to the curriculum. [UAT revision](https://github.com/PluginLive-Technologies/bankingjobreadiness/commit/040416f52adf34324c2b5be0e51c5faa5b751d6a) · [Production tag](https://github.com/PluginLive-Technologies/bankingjobreadiness/tree/v1.1.178)

On each site, a signed-in trainer on the Beginner plan uploaded a one-page test PDF and added a learning
link to a private draft. Both saves returned HTTP 201, the inspector extracted the PDF text, and both
sources appeared after refreshing. A separate database check on the reported **NISM - Mutual Funds** draft
confirmed that its owner could save a source and receive its ID. That check was rolled back. The temporary
test accounts, drafts and files were removed. All 26 focused tests passed on each release branch.

The UAT recovery snapshot is `~/banking-sb/snapshots/20261224T190325Z`. The production recovery snapshot
is `/data/backups/prod-v1178-20261224T190801Z`.

## Menu wiring (UAT and PROD V1.1.141)

- **Trainer:** `Trainer Curriculum → Curriculum Builder` is the upload-to-course path.
- **Admin:** both `Curriculum Builder` and `Upload Curriculum` open the same source-library builder. The old
  attachment-only upload screen is no longer used from the Admin Journey.
- **Candidate:** the sidebar item is **Trainer Curriculum**. It contains only a published, assigned trainer/admin
  curriculum from `MyTrainerCurricula`, so candidates receive the reviewed chapter/topic, Read/Board/Listen and
  practice flow—not a list of raw downloads.
- Raw files added through **Module Content Builder** remain reference material in their original module. They are not
  silently converted into a candidate course or sent to AI; a trainer/admin must use the course builder, review,
  publish and assign the derivative deliberately.

### Foreign Language boundary (UAT and PROD V1.1.142)

An individual or demo foreign-language offering is identified by its linked `course_offerings.code`
(`PL-PRACTICE-*` or `PL-DEMO-LANG-*`). It is returned only through the Foreign Language Practice course path,
not through **Trainer Curriculum**. Both `my_assigned_curricula()` and
`my_trainer_curriculum_content_v1()` enforce the same exclusion server-side, so a language course cannot appear
twice merely because it also has a trainer-curriculum record. Other trainer/admin assignments are unaffected.

## Staff flow

In Trainer → Curriculum / Admin → Curriculum Builder, staff create a curriculum and use **Upload & AI build**:

1. Add PDFs, PPTX, Word, Excel/CSV, video, text or an existing HTTPS link to `curriculum_resources`.
2. The **Source library** records a per-source version, upload date, rights confirmation and inspection result in
   `trainer_curricula.metadata.source_library`.
   - PDFs, slides and documents show extracted headings/sections and OCR/extraction warnings.
   - Excel shows sheets and requires a selected sheet/range; it is deliberately not turned into a raw-row reader.
   - Trainer video can be transcribed or given a trainer-approved transcript.
   - External links are never fetched by the platform; staff paste approved notes/evidence instead.
3. `inspect-curriculum-source` performs or saves those inspections. The source library never changes the original
   file.
4. **Create draft topics from approved sources** calls `build-curriculum-from-content`. It creates an
   `uploaded_ai` draft subject and source-grounded topics, lessons and quiz drafts. The configured LMS gateway is
   used; it is a quota-consuming action and must not be silently retried or auto-published.
5. Staff edit, combine, approve or remove each topic. Each topic needs a learning outcome, learning time, practice
   task and at least one source reference before publishing.
6. **Publish reviewed version** calls `publish_curriculum_source_derivative`. Publishing requires every draft topic
   to be approved, source-cited and to have at least 10 quiz questions. It activates this derivative version and
   archives the former active version atomically. The curriculum is then `published` for its existing assignments.

## Video rules

Trainer video comes first. A transcript/chapter proposal can suggest a topic match, but staff confirm or move the
mapping. Candidate-visible trainer videos have `mapping_status = confirmed` and are labelled **Trainer video**.

`discover-curriculum-videos` searches external YouTube options only when a topic has no confirmed trainer video.
It produces review-only options; staff must confirm one before a candidate can see it. Candidate labels distinguish
**Trainer video**, **Trainer-approved external video** and **Recommended for you**. The external search is
quota-aware and must not be launched implicitly.

## Candidate flow and access boundary

The candidate opens **Trainer Curriculum** (`tab=trainer_curricula`). `my_trainer_curriculum_content_v1()` is the one bundled
content read, and `student_has_curriculum` remains the grant decision for direct, cohort and institute assignments.

For a published source-derived course, the default action opens the next topic. The topic page provides:

- why the topic matters at work, remaining time and cited trainer material;
- a single Read / Board / Listen mode switcher, including narration language choice;
- the confirmed primary video with provenance;
- bounded “Ask Aira” choices: Explain simply, Give an example, Quiz me and Explain in Hindi;
- a short practice/mastery flow, with one question at a time and 10 or more approved quiz questions per published topic.

The migration `20261213100000_source_learning_derivative_access.sql` keeps candidates out of in-review material:

- only an active `uploaded_ai` derivative is returned by the candidate RPC;
- a source file is readable only when an active topic cites it;
- a proposed video is staff-only;
- an active cited source cannot be deleted until a replacement version is published.

This is enforced both by the learner RPC and restrictive RLS policies, rather than only by hidden UI controls.

## UAT verification

The UAT deployment applied the derivative-access migration and exposes both
`publish_curriculum_source_derivative(uuid, uuid)` and `my_trainer_curriculum_content_v1()`.

On 13 December, a disposable candidate and published source-derived course were created only for browser verification,
then fully removed. The live candidate journey passed: course assignment → next action → source evidence and Aira
choices → Read/Board/Listen → confirmed trainer-video provenance → 10-question mastery check. The first-visit welcome
and privacy-consent gates were completed as part of that journey. AI topic generation and external video discovery
were intentionally not invoked during this verification because they consume configured quota.

## PROD release and verification

### Foreign-language routing promotion — V1.1.142

The routing migration replaces only the two learner-read functions; no table, data, edge-function or environment
change was made. It was rehearsed in `BEGIN` / `ROLLBACK` against `banking_prod`, then applied in the release after
a database/frontend snapshot: `/data/backups/prod-v1142-20261214T025919Z`.

- For candidate `9820065335`, `my_assigned_curricula()` and `my_trainer_curriculum_content_v1()` now both return
  zero courses, while `my_academic_subjects()` returns `PL-PRACTICE-DE` / **German I**.
- The Trainer Curriculum and Foreign Language routes both return HTTP 200, and the production bundle serves V1.1.142.
- `banking-sb-db`, `banking-sb-rest` and `banking-sb-functions` remained healthy after the release.

### Menu-wiring promotion — V1.1.141

The clarified trainer/admin/candidate menu wiring was promoted without a database migration, edge-function change or
environment change. PROD was built from its own production `.env`, with the seven reviewed frontend/source files only.
The immutable build stage passed its production-host, version and feature-marker checks before publication. Recovery
snapshot: `/data/backups/prod-v1141-20261213T131004Z` (database, web assets and changed source).

- `https://lms.pluginlive.com/journey/student/tech?tab=modules&track=both` and the Admin Journey route return HTTP 200.
- The public bundle serves **V1.1.141**, **Trainer Curriculum** and **Admin Uploaded Curriculum** from the new assets.
- `banking-sb-db`, `banking-sb-rest` and `banking-sb-functions` were healthy after the switch.
- No real candidate course, trainer upload or AI job was created merely to verify the release. The full signed-in
  source-derived candidate journey remains the UAT verification described above.

PROD was promoted as `v1.1.137` from the UAT-tested feature, with only the source-grounded curriculum work and the
staff-visible version increment added to the previous live LMS v1 release. Recovery snapshot:
`/data/backups/prod-v1137-20261213T044005Z` (database, web assets, changed app source and deployed edge functions).

- The migration was first executed inside `BEGIN` / `ROLLBACK` against `banking_prod`, then applied as one transaction
  in the release. `publish_curriculum_source_derivative`, `my_trainer_curriculum_content_v1`,
  `curriculum_source_resource_read` and `curriculum_source_resource_active_delete` all exist live.
- The PROD VM built the bundle from its own `.env`; the result has no DEV, UAT or localhost origin and serves
  `https://lms.pluginlive.com/sb`. All 27 application-file hashes and five edge-function paths match the staged
  release. `banking-sb-rest` and `banking-sb-functions` restarted cleanly.
- Public candidate-route smoke passed with no page errors or LMS-host HTTP failures. Each new source-authoring edge
  function returns 401 before authentication, so no unauthenticated caller can inspect a source, search video or
  build a curriculum.
- There are currently **zero** active source-derived curricula and no assignment in PROD. No production candidate,
  course or AI/video job was created merely to test the release. The full assigned-candidate journey remains verified
  on UAT until a trainer publishes the first real PROD derivative.

## Operational notes

- The UAT checkout must include `744456384` (the current `2bfcea40e` does). Do not deploy only the frontend: the
  migration and edge functions are part of the feature.
- UAT’s `banking-sb/deploy.sh` uses its checked-out `origin/UAT` ref. Fetch the branch before deploying if it is stale,
  then use the normal UAT build slot and `auto_deploy.sh`.
- PROD requires the same three parts: frontend, edge functions and migration. The live release is `v1.1.137` at
  `d6d405881`; use its snapshot above for recovery. Publishing a source-derived course is a separate trainer action,
  not part of the software release.
