# Mix & Match candidate journey (v2)

> The app described here, `assessment-react-v2`, is now **the** candidate
> frontend — all new assessment work lands in it, not in `Assessment-React`.
> See [candidate-frontend-v2.md](candidate-frontend-v2.md).

## DEV entry point

Universal Mix & Match OTP invites resolve to:

`https://assessment.dev.pluginlive.com/candidate-assessment-journey/v2?inviteToken=<signed-ticket>`

After OTP verification, the browser stores a candidate-scoped `assessment:run` JWT in session storage. The JWT identifies the owner assignment; it is not replaced with a second token.

### The invite-less demo route is DEV-only (2026-08-26)

Opening the v2 root **without** an `inviteToken` never resolved an invite — it fell through to the mock journey in `src/app/_mock/journey.ts`: the real sign-in UI wired to a fixed OTP `123456` (shown on screen as a "Demo code" hint) and mock assignments from `fetchDemoAssessmentSummary`. Because the app is deployed on every environment, a bare visit to `assessment.uat.pluginlive.com` or `assessment.pluginlive.com` served that screen, and anyone typing any email plus `123456` walked into a fake assessment.

That entry point is now gated on **`NEXT_PUBLIC_DEMO_MODE`** (`src/lib/demoMode.ts` — `process.env.NEXT_PUBLIC_DEMO_MODE === "true"`), baked into the bundle at build time from the box's own env file, and **off unless explicitly set**:

- **DEV** — `.env.local` / `.env.prod` on the DEV box carry `NEXT_PUBLIC_DEMO_MODE=true`, so the demo journey and the `123456` hint still work for testing.
- **UAT / PROD** — the env files carry no such key (and `.dockerignore` keeps a stray `.env.local` out of the image), so a token-less URL renders the fatal "Invite unavailable → *Open your assessment from the invite link we emailed you*" card, and `/assessment` reached without an `assessment:run` session redirects back to sign-in instead of loading mock assignments. The invite path itself is untouched — a bogus `?inviteToken=` still hits the resolver and reports "Invalid invite link".

Failure mode to remember: the flag defaults **off**, so a new environment that forgets it simply has no demo — the safe direction. Adding it anywhere candidates can reach re-opens a passwordless door.

Deployed DEV + UAT 2026-08-26; PROD pending (ships with the next hotfix).

## The candidate is invited to "an assessment", never to a "Mix & Match" (2026-08-20)

A float that bundles several types is still **one assessment** to the person
sitting it. The parts are how the sitting is built, not a second kind of
assessment the candidate has to learn — so no candidate-facing string names the
internal concept. Both invite channels were saying otherwise and were corrected
on the same day.

`sendMixMatchGroupInvites` (`admin-node/app/queues/assignmentWorker.js`) sends
**one** email per group, after every part is terminal, and picks the channel
from `svc.mixMatchInviteChannel(entityType)`:

| Entity | Channel | Template |
|---|---|---|
| corporate | `otp` | `sendAssessmentInviteEmail` → `mixMatchAssessmentInvite` |
| college | `reminder` | UMS `assessmentRemainder` (the portal reminder every college assignment sends) |

**OTP channel** (`app/helpers/assessmentInviteEmail.js`, commit `d4f5f44`):

    Your combined assessment invite from X   ->  Your assessment invite from X
    You're invited to a combined assessment  ->  You're invited to an assessment
    Start Combined Assessment                ->  Start Assessment

The subject's Mix & Match branch was deleted rather than left identical to the
plain one, so the two cannot silently drift. The **body** still names the parts —
the candidate should know what is coming, they just should not meet a new noun
for it.

#### The parts moved onto their own line (2026-09-02, DEV + UAT; PROD pending)

The parts used to sit inside the body sentence, which repeated the word
"Assessment" once per entry and buried the list mid-paragraph:

    You have been invited to <title>, containing Communication Assessment,
    Aptitude Assessment, AI Interview. Use the button below to begin and
    complete all parts in one go. We'll email a 6-digit code to verify it's you.

They now render on their own line under an `Assessment:` label, which is how the
WhatsApp template had always presented them:

    You have been invited to <title>. Use the button below to begin. We'll email
    a 6-digit code to verify it's you.

    Assessment: Communication, Aptitude, AI Interview

    Complete it by 04 Sep 2026 11:59 PM.

The line reuses `buildMixMatchPartList` — the **same builder the WhatsApp
template calls** — so both channels emit one identical list and cannot drift.
That retired `MIX_MATCH_PART_LABELS` (the long-form map, whose only consumer was
the old sentence); the bare-name map it duplicated took over the name now that it
serves both channels. The phrase "complete all parts in one go" went with the
sentence that carried it.

The line is gated on **2+ parts**, matching `resolveTemplateName`: under a
one-part float, `Assessment: Aptitude` tells the candidate nothing the sentence
above it did not.

**Reminder channel** (`svc.assessmentReminderCopy`, commit `1a128d1`): this path
is easy to miss because it does not use the invite template at all, and it
leaked the internal name twice — the template renders `${assessment_type}
Assessment` as the heading *and* an `Assessment Type:` details row, and
`assessment_type` was the literal string `'Mix & Match'`. It now carries the
part names, humanised from the enum values:

    Mix & Match Assessment                   ->  Communication, AI Interview Assessment
    Assessment Type: Mix & Match             ->  Assessment Type: Communication, AI Interview
    You have been assigned a combined
      assessment containing AI_Interview     ->  You have been assigned an assessment "<title>",
                                                 containing Communication, AI Interview.

A **single-part** float keeps the legacy single-assessment wording. A College
float is single by design, and "complete all parts in one go" describes a bundle
that candidate was never sent — hence `assessmentReminderCopy` branches on
`partTypes.length < 2`, not on whether the job carried a `mixMatchGroupId`.

The copy lives in `AssignmentJobService` rather than inline in the worker so it
is testable without the worker's DB (`test/mixMatchAssignment.spec.js`).

### The float writes its invite channel onto every part's map (2026-08-20)

`mixMatchInviteChannel` decides how the float invites — but until this fix
nothing wrote that decision down, and **every later flow reads the column, not
the function**. `assessment_corporate_map.is_otp_invite` kept its `false`
default (no caller sent the flag; the v2 wizard's BFF does not send it), so a
corporate float invited candidates with a no-login `/s/` link and then, for
anything that happened afterwards, was treated as a portal-credentials campaign:

| Flow | Reads | Was doing |
|---|---|---|
| `_addStudentsToOneTimeAssessment` | `assessmentMap.isOtpInvite` | created a portal account + activation/credentials email, then `sendRemindersToStudents` |
| `resendInvitesToStudents` | same column | portal reminder instead of the OTP link |
| `AutoReminderService` | `m.is_otp_invite` | portal "log in to view" reminder |

Worse than a wrong template: `provision` (`assignmentWorker.buildUserData`)
always sets `skipActivationEmail: true`, so those candidates have **no portal
password at all** — they were being sent to a login they cannot pass.

`assignMixMatchAssessment` (`assessmentHandler.js`) now stamps each part's body
with `isOtpInvite: svc.mixMatchInviteChannel(body.entityType) === "otp"` before
delegating to `assignAssessment`, so the column records the channel the invite
actually uses and the two cannot drift. College is unaffected — the institute
map has no such column and `assignAssessment` ignores the flag for it.

**Existing float maps needed a data fix** (DEV 2026-08-20, UAT 2026-08-20; PROD
pending):

```sql
UPDATE assessment.assessment_corporate_map SET is_otp_invite = true
 WHERE mix_match_group_id IS NOT NULL AND is_otp_invite = false;
-- DEV 79 rows, UAT 46 rows
```

### A candidate added to a float is invited ONCE, not once per part (2026-08-20)

`/assessment/addStudentsToAssessment` resolves a float id to its part maps
(`mixMatchPartMapIds`) and adds the candidate to **every** part — so letting the
parts mail meant one email per part for a single addition. The parts now take
`deferInvite: true` and skip their notification block entirely; the handler then
calls `Assessment.sendFloatInvites({groupId, partMapIds, entityType, emails})`
once every part has taken the candidate. It mirrors `sendMixMatchGroupInvites`:

- channel from `mixMatchInviteChannel` — corporate `sendAssessmentInviteEmail`
  (with `mixMatch: {title, assessmentTypes}` only when ≥2 parts assigned),
  college the portal reminder via `assessmentReminderCopy`
- the link is minted from the **first floated part** the candidate landed on;
  `MixMatchJourney.assertMember` resolves the group from any member assignment,
  so any part's link opens the whole journey
- a part whose assignment failed leaves no row, so it neither supplies the link
  nor is named in the email
- `AI_Interview` owners still get `role` / `durationMinutes` / the IST deadline
  label via `_getAiInterviewEmailMeta`
- non-critical: a send that throws is logged per candidate; the addition stands

The per-candidate plan is a pure function — `app/helpers/floatInvitePlan.js`
`planFloatInvites({parts, assignedRows})` — so ordering, partial assignment and
the bundle threshold are tested without a DB
(`test/floatAddCandidateInvite.spec.js`).

Verified on UAT: floating Behaviour + Aptitude to a corporate, then adding a
candidate, produces exactly one `mixMatchAssessmentInvite` per candidate and no
portal reminder.

### An add that adds nobody new invites nobody (2026-12-18)

**Incident (PROD 2026-12-17, Centricity Wealthtech):** 45 candidates got 3,149
invites (~65 each) in 24 min. The recruiter moved candidates into the "Multiple"
(Mix & Match) ATS round 1–2 at a time (~212 moves). Each move hits the ATS
stage-move path (`Assessment.js`, add to float parts with `deferInvite`), and
most candidates were already on the float, so `addedEmails` was `[]`.
`sendFloatInvites` treated an empty `emails` list as "everyone on the float" for
**every** intent, so each move re-invited the whole float.

Current rule:
- In `sendFloatInvites`, an empty `emails` list means "everyone" **only when
  `intent === "reminder"`** (Send Reminders with nothing selected). For
  `invite` / `resend` an empty list sends nothing (`{ invited: 0 }`).
- Both add paths (`addStudentsToAssessment` handler and the ATS stage-move path
  in `Assessment.js`) skip the call when `addedEmails` is empty; the resend path
  already did.
- Test: `test/floatInviteEmptyList.spec.js`.
- Live: DEV `df09674` + UAT `8bc0ff3` + PROD `5ba8248` (branch `release-v2.44-hotfix-4` → `v2-release`, image `v2-release-5ba8248e`, 2026-12-18).

### The WhatsApp invite names every part (2026-08-20)

The email above listed all the parts from day one; **WhatsApp did not**, and the
two channels disagreed about what the candidate had been floated. A candidate
sent Aptitude + Communication got *"You have been invited to complete the
Communication Assessment"* and was never told the Aptitude part existed.

Two independent causes, both in the WhatsApp leg only:

- `sendMixMatchGroupInvites` passes `assessmentType: assigned[0].assessmentType`
  — the **first** part, in `created_at` order, which is the order the admin
  added them in the wizard. Reverse the selection and the message names the
  other part instead.
- `sendAssessmentInviteEmail` forwarded that `assessmentType` to
  `sendAssessmentInviteWhatsapp` but **dropped `mixMatch` entirely**, so the
  part list never reached the template even though the caller had built it.

Every WhatsApp template predating Mix & Match is built around a single
assessment, so there was nothing correct to select. Two Meta UTILITY templates
were added, submitted and **approved 2026-08-20**:

| Intent | Template | Meta ID |
|---|---|---|
| invite | `corporate_multi_assessment_invite_deadline_v1` | 1794306421754329 |
| reminder | `corporate_multi_assessment_reminder_deadline_v1` | 1753818855768401 |

```
Hi {{1}},

You have been invited to complete {{2}} at {{3}}.

Assessment: {{4}}

{{5}}.

Open assessment: {{6}}

Registered email: {{7}}

All the best!
```

`{{1}}` name · `{{2}}` float title · `{{3}}` company · `{{4}}` part list ·
`{{5}}` deadline sentence · `{{6}}` link · `{{7}}` email.

**There is no role param**, unlike every other assessment template. A bundle is
floated against the group, not a role, so `role || "open"` rendered the literal
*"for the open role"* to real candidates on UAT before this.

`resolveTemplateName(assessmentType, intent, isMixMatch)` gained the bundle
axis, and it **outranks** the per-type AI Interview choice — a bundle containing
an AI Interview is still a bundle, and `aiinterview_*` can only name one part
either. The gate is **2-or-more parts**, not "has a `mixMatchGroupId`": the same
reason `assessmentReminderCopy` branches on `partTypes.length < 2` above.

Part labels are **bare** (`Aptitude, Communication`) because the template already
prints the word *Assessment* on that line — `MIX_MATCH_WA_PART_LABELS`, distinct
from the email's `MIX_MATCH_PART_LABELS` which keeps the full noun phrase.
Hinglish maps to Communication and duplicates collapse, so a float holding both
does not print it twice. An unmapped type degrades to its de-underscored name
rather than vanishing — a silently short list is the exact bug being fixed.
Neither `{{2}}` nor `{{4}}` can ever be blank (Meta rejects an empty body param):
they fall back to `your assessment` and `Assessment`.

Selection is env-gated on `WA_MIX_MATCH_INVITE_TEMPLATE` /
`WA_MIX_MATCH_REMINDER_TEMPLATE`, **set on DEV and UAT, PROD pending**. Unset
reproduces the old behaviour exactly, so rollback is commenting one line out and
restarting — no rebuild. Templates are WABA-scoped, so both already exist in
PROD; only the env vars are missing there.

Verified on UAT by replaying the worker's own invite construction against a real
five-part group (`all assesmnet`): `Aptitude, Communication, AI Interview, Role
Based, Custom` in one message, `email_events` row `whatsapp / delivered /
corporate_multi_assessment_invite_deadline_v1`. Before the fix that group would
have said only *"the Aptitude Assessment"*.

**The reminder template has no caller yet.** Auto-reminders fire per assignment,
so a five-part bundle still sends five reminders, each naming one part — the
same class of bug in a different place. Collapsing them to one group-level
reminder is unbuilt.

admin-node `54e1a21` (Development) / `3871fcd` (UAT).

### Retrying a failed Float is safe (2026-10-05, DEV + UAT; PROD pending)

`assignMixMatchAssessment` (admin-node `assessmentHandler.js`) creates the
`mix_match_groups` row first, then each part saves its map + assignment job in a
transaction and **then** enqueues the orchestrate job in Redis. On 2026-10-01 the
UAT disk filled, Redis answered `MISCONF … stop-writes-on-bgsave-error`, and the
enqueue threw *after* the part had committed. The admin saw the raw Redis error,
clicked Float again, and:

- the part's manual idempotency key (60 s window) **deduped** to the first job, but
  the retry had opened a **second group** and re-pointed the map at it;
- the deduped job was never queued — the retry reported "published" and sent no
  invite; `assignmentRecovery` re-drove it ~12 min later, claiming the invite on the
  **first** group while the candidate's map pointed at the second.

Current behaviour:

- **Resume by fingerprint, at any time within 24h.** The 60 s per-part window alone
  was not enough: a retry a minute later opened a new group and re-created (and
  re-invited) parts that had already saved. Each float is now fingerprinted
  (`floatResumeKey` in AssignmentJobService: sha256 of the whole request minus Custom
  `section_id`s, which the BFF re-saves on every attempt). Every part job stores
  `config_snapshot.mixMatchFloatFingerprint` + `mixMatchFloatKey`; inside a float,
  `buildManualIdempotencyKey` uses `mixMatchFloatKey` instead of the time bucket. A
  retry whose fingerprint matches a job from the last 24h resumes that job's group
  under the same key: saved parts dedupe, missing ones are created. A fresh float's
  key is `<fingerprint>:<60 s bucket>`, so a double-click still collapses. A
  *changed* request (other parts, candidates, dates) is a new float. `force: true`
  skips resume. Ponytail: an identical re-float inside 24h resumes rather than
  re-sending — use `force` (or the resend flow) for that.
- **Dedupe → adopt (concurrent double-click).** When the first part's job names another group
  (`config_snapshot.mixMatchGroupId`), the retry carries on in that group, deletes
  the empty group it just opened, and re-writes the pre-assessment form onto the
  adopted one. The response returns the original `mixMatchGroupId`.
- **`ensureOrchestratorQueued(job)`** (AssignmentJobService): a deduped job still in
  state `queued` is re-added under its stable BullMQ id `orch-<jobId>` — a no-op if
  the first add landed, and no second "assignment started" admin mail.
- **No empty groups left behind.** A failed Float whose group no job names (count on
  `config_snapshot->>'mixMatchGroupId'`) deletes that group (form cascades).
- **Plain error text.** admin-react-v2's BFF keeps admin-node's 4xx validation text but
  replaces 5xx / unreachable errors (Redis, Prisma internals, nginx HTML pages) with
  "The server couldn't finish floating this assessment. Please try again in a minute."
  (`src/lib/api/adminNodeErrors.ts`, same file in corporate-react-v2); the wizard never
  shows a bare "Float responded 500".

Tests: `test/mixMatchVerification.test.js` (retry adoption, late-retry resume, `force`, failed float cleanup). admin-node `e0aefeb` DEV / `38598bd` UAT.

### Resend restarts the candidate's validity window (UAT 2026-11-12, PROD pending)

A float with `mix_match_groups.assessment_validity_days` gives every candidate a personal
window: `min(map end_time, max(map start_time, assignment created_at in IST) + validity_days)`.
Three readers use that same formula, all anchored on `assessment_assigned_students.created_at`:
the invite mailer (`assessmentInviteEmail.js` `resolveAssignmentWindow`, which refuses to send
when expired: `sendAssessmentInviteEmail` returns `false`), student-node's start gate
(`helpers/assessmentWindow.js` `candidateEndTime`, which prefers `valid_until` when set), and the
AI Interview handler.

**Symptom before the fix:** the assessment was still Live, but a candidate whose days had run out
could not be resent. corporate-react-v2 showed *"Nobody was resent — none of the selected
candidates could be mailed (the assessment window may have closed)."* The resend did reset the
attempt (archive + wipe), but `sendFloatInvites` mailed nobody, and the link would have opened
"expired" anyway. On PROD (Knack Rcm Pluginlive, validity 5 days, Live to 5 Dec) everyone invited
before the 5 Nov opening had a deadline of 10 Nov. The workaround people used was remove + re-add.

**Fix:** `resendInvitesToStudents`'s reset `updateMany` now also sets `createdAt: new Date()`, so a
resend gives a fresh `validity_days` window that the map's `end_time` still caps. No schema change,
and PROD has no `valid_until` column. Note: the roster's invited date moves to the resend date.
Test: `test/resendInvitesSetPreservation.spec.js` ("restarts the per-candidate validity clock").
admin-node DEV `05baffa` (local, not yet pushed) / UAT `808c60d`. Verified on UAT: a candidate
invited 16 Oct on a 6-day float was resent on 12 Nov → `successCount: 1`, OTP invite accepted,
`created_at` = resend time.

## A signed-in student enters from the v1 dashboard (2026-08-20)

Corporate candidates arrive by invite and v2 is the whole journey for them.
**Institute students do not** — they sign in, see a dashboard of their
assessments, and pick one. v2 has no screen that lists a student's assessments,
so v1 keeps the dashboard and hands the chosen assignment over.

- **v1** (`Assessment-React`, `src/modules/Assessments/index.js` — the single
  funnel where a picked assessment becomes an instruction screen) redirects to
  `/candidate-assessment-journey/v2/assessment?assigned=<id>&back=<path>`, but
  **only** when there is a signed-in student *and* an assignment id. Otherwise
  it falls through to the existing v1 instruction screens, which is what keeps
  the practice journeys and invite routes working. The path is relative on
  purpose: an absolute one built from an env var is how a DEV URL ends up baked
  into a UAT bundle.
- **v2** trades the signed-in token (same origin, so readable) for the same
  scoped `assessment:run` session an invited candidate holds, via
  `POST /students/assessments/:assessmentAssignedId/session`. Everything past
  that first screen is identical for both — the runner has one way in, not two.
- The completion screen is a dead end by design, with one exception: a student
  who came from their own dashboard gets a **"Back to dashboard"** button. The
  return path is captured from `?back=`, **restricted to this origin** so the
  screen cannot become an open redirect, and held in the module so clearing the
  session does not take the button with it.

**Ownership is proved server-side.** The login token carries `student_id` and
*no email*, so the exchange resolves that student's primary email and requires
the assignment to be addressed to it. A completed or dropped-out assignment is
refused (409) rather than reopened; another student's assignment is 403.

**An assignment that belongs to no float is a sitting of one part.** Both
`assertMember` and `getSummary` treated a NULL `mix_match_group_id` as "no
rows", which is every assessment the institute dashboard hands out. The summary's
two per-entity branches collapse into one, with the group joined optionally and
its title falling back to the assignment's own assessment name.

## Creator's instructions appear under "Before you start" (DEV + UAT, 2026-10-15)

`GET /students/mix-match/summary` returns `additionalInstructions` (student-node
9de0d768 / UAT ec0b844b): the "instructions for candidates" the creator typed,
read from `assessment.communication_instructions` (one row per part map, keyed
by `assessment_corporate_map_id` / `assessment_institute_map_id` — the table
holds every type's instructions despite its name). Repeats across parts are
dropped; HTML saved by the v1 editor is turned into one plain line per
paragraph / list item; `null` when nobody wrote any. The candidate app
(assessment-react-v2 f1e703b) appends one numbered pointer per line after the
standard rules on the overview page.

## Candidate APIs

`student-node` exposes private Mix & Match routes. Every part-level route verifies that the requested assignment has the same Mix Match group and candidate email as the owner assignment in the scoped JWT.

- `GET /students/mix-match/summary`
- `GET /students/mix-match/assessment/:assessmentAssignedId/questions`
- `POST /students/mix-match/assessment/:assessmentAssignedId/submit`
- `POST /students/mix-match/assessment/:assessmentAssignedId/save-response`
- `POST /students/mix-match/assessment/:assessmentAssignedId/proctoring/image`
- `POST /students/mix-match/assessment/:assessmentAssignedId/proctoring/events`
- `GET  /students/mix-match/pre-assessment`
- `POST /students/mix-match/pre-assessment`
- `POST /students/mix-match/assessment/:assessmentAssignedId/upload-audio`
- `POST /students/mix-match/assessment/:assessmentAssignedId/upload-video`
- `POST /students/mix-match/ai-interview/:assessmentAssignedId/start`
- `POST /students/mix-match/ai-interview/turn`
- `POST /students/mix-match/ai-interview/complete`

The existing single-assessment APIs are unchanged. `assessment-react-v2` calls the routes through same-origin `/api/assessment/*` BFF handlers.

## Implemented assessment runners

As of 2026-08-17, the v2 combined runner serves live questions for every assessment type. No backend change was needed for the last four: the Mix & Match part routes delegate to the same generic question and submit handlers the single-assessment flow uses, which already branch per type.

- Communication: live assigned questions/sections, signed listening audio, audio/video recording uploads, v1-compatible final response payload, and real submission.
- AI Interview: real session start, generated question turns, browser speech transcript submission, server completion, and camera/microphone checks.
- Aptitude: `questionsBySection`, an object keyed by lower-cased section name, one MCQ subsection each.
- Behaviour: `behaviors[]`, one subsection per behaviour.
- Custom: `sections[]`, with question and option artwork rendered from the signed `question_image_url` / `option_image_url` the API resolves.
- Role Based: `sections[]` mapped onto the surface each needs — MCQ Question to single-select, Subjective Question to free text, Video Response to the recording surface, Coding Question to the code editor. Taken section by section, as in v1.

## How each type gets its questions at assign time

The runner can only serve what assignment created, and each type sources its questions differently. The Mix & Match wizard (`admin-react-v2`, `POST /api/assessments/mix-match`) must therefore send a different payload per part; `assignMixMatchAssessment` runs each one through the normal single-assessment dispatcher.

| Type | Where questions come from | What the assign payload must carry |
| --- | --- | --- |
| Communication | a pre-generated set, picked by CEFR level + domain + accent | `cefrLevel`, `accent`, `responseLanguage`, `enabledSections` |
| Behaviour | a pre-made active set for the stream's domain | `assessmentDomain` (Engineering / Management) |
| Aptitude | composed at assign time from sub-topics | `aptitudeSubtopics` — **sub-topic IDs, any number ≥1**; admin-node 400s if the picked topics hold fewer live questions than the paper needs |
| Role Based | generated at assign time from the role | `roleName`, `skills`, `seniority`, `jobDescription`, `industry_domain`, `questionConfig` |
| AI Interview | none stored — asked live, turn by turn | `interviewConfig` |
| Custom | admin-authored sections, questions uploaded ahead of time | `sectionConfigurations` with **persisted** `section_id`s |

### enabledSections is two different vocabularies

This is what served candidates an empty Communication paper. The wizard picks the four **skills** — Reading / Listening / Speaking / Writing — but student-node filters the assigned set by each question's **question section**: `Paragraph Reading`, `Audio Question`, `Video Response`, `Question Based Response`, `Email Writing`, `Dictation`, `Sentence Completion`, `Sentence Build`. Storing skill names on the assignment map matches nothing, so every question is filtered out and the API returns `communications: []`.

Skills expand as follows (`src/lib/assessments/communicationSections.ts`, mirroring v1's `SECTION_GROUP_MAP`):

- Reading → Paragraph Reading
- Listening → Audio Question
- Speaking → Video Response
- Writing → Question Based Response, Email Writing, Dictation, Sentence Completion, Sentence Build

**All four selected must store `[]`**, not the expansion: an empty list means "no filter", so any section the map does not enumerate is still served. Existing DEV maps holding skill names were cleared to `[]`.

### Known gaps

- **Custom Assessment cannot be floated from v2 yet.** It needs `sectionConfigurations` pointing at sections already persisted with their questions, and the wizard still holds both client-side under generated ids with no endpoint to save them. The BFF now refuses it with that reason — previously it sent the draft shape, admin-node threw `No valid section configurations provided`, and the **whole group** failed, taking every other type with it.
- **Aptitude sub-topics are all-or-nothing per topic.** Production opens a sub-topic modal per topic card; v2 has no such modal, so choosing a topic sends every selectable sub-topic under it. Critical Reasoning has only 7, so selecting it alone is refused by the BFF for falling under the 10 minimum.

### Communication sections with missing media

Listening audio and question images live in Oracle object storage and are presigned per request. When the object is gone the API **still returns the section**: `getAudioURL` throws `NotFound` and the error is swallowed to `audioUrl: null`, while `generatePreSignedURLImage` signs without checking existence at all, so it returns a URL that 404s on fetch. Candidates got a listening question with no audio, a dictation with nothing to transcribe, and an image question with no image.

The runner now drops a section whose required media the API did not resolve — Audio Question without `audioUrl`, Dictation missing audio on any sentence, Question Based Response without `imageUrl` — and an image that fails to load renders an explanatory panel instead of a broken tile. Sections needing no media are never dropped. If every section drops, the part fails with "No Communication questions are available for this assignment."

Sets generated around 2026-03-31 on DEV have DB rows pointing at audio/image objects that are no longer in the bucket; sets from 2026-06 presign fine. A set that looks fine in the admin UI can therefore still serve a half-empty paper — check the objects, not just the question count.

### Sub-question text is not always the question

Two sections carry the *answer* in their sub-question text, so it must never be used as the prompt:

- **Dictation** — `sentence` is the sentence to transcribe. Printing it as the question handed the candidate the answer.
- **Sentence Completion** — `sentence` is the fill-in-the-blank surface, so using it as the question rendered the same line twice.

Both use a fixed instruction from `SECTION_PROMPTS` instead (`src/lib/examShapes.ts`).

### Video Response is filmed

Video Response maps to `communicationMode: "speaking"`, which captures camera **and** microphone and uploads under `kind=video`. The runner shows a live camera preview while filming and asks for camera permission by name — without the preview it was indistinguishable from an audio answer.

### The AI Interview speaks in ElevenLabs

The interviewer's questions are spoken by the ElevenLabs voice the admin chose, **not** by the browser's `speechSynthesis` — that read every question in whatever voice the candidate's OS shipped.

The chain: the admin picks a voice in the wizard → its **ElevenLabs `voice_id`** is sent as `interviewConfig.voiceId` at assign → stored on `ai_interview_config.voice_id` → returned as `voiceId` by `POST /students/mix-match/ai-interview/:id/start` → the runner posts `{ text, voice }` to its own `/api/assessment/ai-interview/tts`, which proxies FastAPI `/ai-interview/tts` and streams back `audio/mpeg`.

The two curated voices (ElevenLabs Creator tier) are:

| Voice | `voice_id` |
| --- | --- |
| Payal (default) | `CpLFIATEbkaZdJr01erZ` |
| Anika | `RABOvaPec1ymXz02oDQi` |

Samples for the admin picker live at `…/pl-uat-public-docs/ai-interview/voice-samples/{payal,anika}.mp3`. Placeholder ids like `"payal"` must never be stored — the speech endpoint cannot resolve them.

`FASTAPI_URL` is a **server-side** var on `assessment-react-v2` (v1's `REACT_APP_FASTAPI_URL`), read at request time by the proxy route, so it is not baked into the bundle. The typing reveal is only a floor: audio decides when the candidate may answer, and if speech fails the response still opens rather than stalling.

### Full screen is a condition of sitting, not a button

The runner requests full screen as the attempt opens. Browsers only grant that
during a user gesture, so when the automatic request is refused the guard dialog
covers the exam until the candidate clicks — it appears whenever full screen is
inactive, not only after they leave it.

**"Full screen" is not the same question as `document.fullscreenElement`**
(fixed 2026-08-20). That property only answers for full screen entered through
the **Fullscreen API**. A candidate who pressed **F11**, or who is on a device
whose browser has no window chrome (a kiosk, a tablet), is looking at a page
that fills the screen while the API insists it is not full-screen — so the guard
covered an exam that was already exactly as the guard wants it, and the only way
past was to leave real full screen and click the button to re-enter it a
different way.

`src/lib/fullscreen.ts` answers it as **"the API says so, OR the viewport fills
the screen"**. The threshold (`FILL_RATIO = 0.95`) sits between the two cases it
has to separate: a *maximised* desktop window still shows tabs and an address
bar and lands around 88% of screen height, while F11 and kiosk are ~100%. It
excludes the first and tolerates a scrollbar or a thin system bar in the second.

Two related faults fixed with it:

- The `fullscreenActive` state started `false` and nothing corrected it until
  something happened to fire `fullscreenchange`, so a page that opened *already*
  full-screen wore the guard regardless. It syncs on mount.
- Leaving F11 fires **`resize`**, not `fullscreenchange`, so the guard could
  never come back once dismissed. `resize` is watched too — and because it fires
  constantly (a rotated phone, a shown keyboard), a `fullscreen_exit` proctoring
  event is recorded only on a real transition **out**, not on every event.

`enterFullscreen` no longer asks the API for something the candidate already
has: that request can be refused, and a refusal read as a failure.

### Interview evaluation parameters come from the model

The wizard's "AI Suggestion based on Role" calls `POST /ai-interview/suggest-parameters` on admin-node (which forwards to the FastAPI engine), through the BFF route `/v2/api/assessments/ai-interview/suggest-parameters`. It answers `data.parameters[]` of `{id, name, description, weight, min_pass_rating}`; the wizard takes the first five names and weights, and only splits 100 evenly if the engine omits weights. Note the admin-node route is **not** auth-gated upstream, though the BFF still requires an admin session.

### Answers are saved per question, not only at submit

v1 writes every answer as the candidate gives it, via `POST /students/assessments/saveResponse` with `{ payload: { questionId, answer, assessment_assigned_id, timeTaken } }`. The Mix & Match runner does the same through `POST /students/mix-match/assessment/:id/save-response`, debounced and best-effort — the final submit still sends the whole attempt, so this is the recovery copy, not the record of truth. Without it a browser that dies mid-test loses everything.

The scoped route exists rather than reusing the student one because `saveResponse` trusts whatever `assessment_assigned_id` the body carries. That is safe for a logged-in student, who only holds their own token; an invite token is scoped to one group, so membership is checked before the answer is stored. Verified: a token for one candidate saving to another's assignment gets `403 Assessment is not part of this Mix & Match invite`.

Answer shape per type — the same values the submit sends, so the two cannot disagree:

| Type | `answer` |
| --- | --- |
| Communication, sub-question | `{ subQuestionId, selectedOption }` |
| Communication, single-response (Email Writing, Question Based Response) | the plain value |
| Aptitude, Behaviour | the option **text** |
| Role Based | option **id** (MCQ), trimmed text (subjective), `{code, language, test_results}` JSON (coding) |

Not sent through this path: **recordings** (the media upload already writes the row, with a storage key this endpoint has no field for), **Role Based video**, and **Custom Assessment** — `saveResponse` throws `Unsupported assessment type: custom_assessment`, which is why Custom stores only at submit.

### Two answer values that were unscoreable

Both were found in `assessment.student_answers` on DEV and are fixed in the shared value transform:

- **Sentence Build** stored the drag handles' ids (`"…-item-1 …-item-0"`) because the reorder answer keeps ids rather than words. v1 saves the arranged content, which is what the scorer compares against.
- **Recordings** stored `{"durationSec":3}` as the answer text, overwriting the row the upload had already written with the real storage key.

### Recordings are uploaded from a queue that outlives the page (2026-08-20)

A recording used to be POSTed straight from MediaRecorder's `onstop`, and
nothing else held the blob. On a phone that is a coin toss: a video response
over a mobile link takes tens of seconds, and the moment the candidate switches
app, the screen locks, the page navigates or the assessment is submitted, the
in-flight request is killed and the take is gone — with a toast as the only
trace. The nginx logs for a failed sitting show **no upload request at all**.

The blob is now written to **IndexedDB** (`pl.v2.uploads`, store `pending`)
first and uploaded from there, so it survives a reload, a crash, a lost
connection and the submit itself, and is picked up again by whatever page loads
next — including the completion screen. Retries back off (2s → 60s cap) for as
long as the store holds the blob and resume on `online` and on the tab
becoming visible. **A take is never dropped for want of attempts** — only when
the server refuses it outright (see *A recording that lands after scoring*,
below).

- v1 tracked in-flight uploads and drained them before finalising
  (`createInflightUploads`). That guarantee is kept: the final submit awaits the
  queue, **bounded** (20s) so a dead network can never trap a candidate on a
  submit button. Outliving the page is the part v1 never had.
- Each record carries the **scoped token it was made under**, because the
  completion screen drops the session on purpose and a recording still going up
  at that moment must not be stranded by it.

**The upload goes straight to student-node, not through the candidate app.**
The body used to cross the box twice, which meant two `client_max_body_size`
limits to keep in step — and the one covering the Mix & Match upload routes was
never raised, so a video came back **413** while the identical upload succeeded
on the v1 path. The browser now posts to
`POST /students/mix-match/assessment/:id/upload-audio|upload-video` directly,
carrying the same scoped token, and the BFF `media/[kind]` route is gone.

The base URL is asked of the server per session
(`GET /api/assessment/upload-url`, derived from `STD_API_URL`) rather than
compiled into the bundle — the same reason the live-transcription socket URL is
(see `ai-interview/stt-url`): a build-time constant pins the host per build,
which is how UAT traffic ended up pointed at DEV.

Two things the proxy had been doing quietly, which going direct exposed:

- student-node verifies `authorization` **verbatim**. A `Bearer ` prefix fails
  the check — send the RAW token.
- The handler only writes its `student_answers` row when **both**
  `assessmentAssignedId` and `questionId` are in the multipart body, *before*
  the file boundary (fastify-multipart only exposes parts parsed before it).
  Without the assignment id the upload answers **200 with `storedInDb: false`**:
  the recording reaches object storage and is never linked to the attempt.

**nginx.** `/students/mix-match/assessment/:id/(upload-audio|upload-video|proctoring/image)`
now has its own `client_max_body_size` on both DEV (100M) and UAT (150M),
matching the v1 `/students/assessments/upload{Audio,Video}` locations next to
it. Without it those routes inherit `location /`'s **1M** default.

### Recordings go straight to object storage, compressed at record time (DEV + UAT 2026-09-24, PROD pending)

**Size.** Scoring a Video Response uses only the transcript: Deepgram nova-3
turns the speech into text and Gemini grades it (`video_calculation.py`).
Nothing reads the picture except admins playing it back. Chrome's recorder
defaults (full camera resolution, about 2.5 Mbps) made a 2-minute take 15–40 MB.
On a phone uplink that upload often never finished: the knack rcm candidates on
2026-09-23 got a string of 499s and a Speaking score of 0. The Video Response
recorder (`RecordingAnswer.tsx`, `src/lib/sharedMedia.ts`) now:

- **clones** the shared proctoring camera track and calls `applyConstraints` on
  the **copy** to set 640×360 at 15 fps. Proctoring keeps the full stream. When
  there is no shared stream, the same limits go straight to `getUserMedia`.
- passes `videoBitsPerSecond: 400_000` to `MediaRecorder`. Audio stays at the
  browser default, so transcription is unchanged. A 2-minute take is now about
  7 MB at most.
- stops the copy when the recording ends (on stop, error, a failed start,
  leaving the question and unmount). The copy belongs to the recorder, and a
  copy left running keeps the camera light on.
- falls back quietly: a camera that refuses to scale down records at full
  resolution, and the bitrate cap still limits the size.

Read-aloud (Paragraph Reading) is audio only and is unchanged. Commits:
v2 `6152339` (DEV), merged to UAT as `44f9718`.

**Transport.** `uploadQueue.ts` `send()` tries the direct path first, then falls
back to the multipart route:

1. `POST /students/mix-match/assessment/:id/recording-upload/init` with
   `{ questionId, kind, filename, contentType }`. student-node checks that the
   candidate is a member of the Mix & Match group and that the question belongs
   to the assignment. It creates the `student_answers` row, or clears its
   `object_key` when the candidate re-records, then returns a presigned OCI
   `putObject` URL that expires in 15 minutes.
2. The browser `PUT`s the blob straight to Oracle storage. The bytes never pass
   through student-node.
3. `POST …/recording-upload/complete`. student-node `HEAD`s the object, sets
   `object_key`, then either triggers a rescore (if the attempt was already
   scored) or wakes the pending calculation.

If `init` returns 404 or 5xx (an older or broken student-node), the queue falls
back to the multipart `upload-audio|upload-video` route. AI Interview
session audio (it has chapters) and answer clips (`persistAnswer: false`)
always use multipart. Every retry calls `init` again, so the URL never goes
stale.

**Scoring waits for the recording.** Because `init` creates the row before any
bytes are sent, the calculation worker skips an attempt whose Paragraph
Reading or Video Response row still has a NULL `object_key`. The sweeper
re-queues it later. A recording that is still uploading no longer scores
"Video not attempted". Commits: student-node `8ed55eb1`, v2 `1231d64` (DEV +
UAT 2026-09-22).

**Uploads never score an attempt that is still in progress** (student-node
`51de9942`, DEV + UAT 2026-09-24, PROD pending). All three upload paths
(`recording-upload/complete`, `upload-video`, `upload-audio`) go through
`rescoreIfAlreadyScored` (`helpers/lateRecordingRescore.js`). It returns
`in_progress` for an attempt that is unsubmitted and still `PENDING` or
`INPROGRESS`, and then nothing is enqueued and nothing is reset. The calc that
submit enqueues picks up the stored recording.

This guard was missing before. The read-aloud clip landing mid-sitting woke
the calc queue, and the worker scores unsubmitted attempts (the dropout path).
The next recording then reset the attempt and scored it again, and the submit
calc found those scores. It stored its result as a second set of
`communication_scores` rows with `is_retake=true`: 16 rows for 8 sections,
three AI scoring runs per sitting. Attempts scored before the fix keep their
duplicate rows (not cleaned up).

A submitted attempt or a `DROPOUT` whose recording lands after scoring is
still reset and rescored.

**Still open:** there is one `PUT` for the whole file, so a dropped connection
restarts the upload from zero, and the fetch has no timeout. OCI multipart
upload (resumable parts) is the next step if compression alone is not enough.

### A recorded answer keeps the container it was recorded in (2026-08-20)

Safari — which is every browser on iOS — records **MP4**, not WebM. Three
places assumed otherwise, and together they are why a video that uploaded
perfectly well still came back "Video not available" in the report:

1. the client named the part `.webm` regardless;
2. `uploadToOracle` appended `.webm`, so an MP4 landed as `video-x.mp4.webm`
   while the answer row recorded `video-x.mp4`;
3. `generatePreSignedURLVideo` appended `.webm` too, signing a valid URL for a
   key nothing was ever written to.

All three now resolve the real container (`resolveVideoContentType`,
`resolveVideoObjectName`, and the client's `recordingFilename`). The audio path
had been fixed for this long before; video never was.

### The read-aloud is recorded once, and it closes its own passage (2026-08-20)

Paragraph Reading was judged against a 15-second minimum it offered no way to
meet: the take could only be replaced *while* it was too short, and every
question on that passage stayed locked until it wasn't. A candidate who stopped
early got "Record again" and a section that would not open.

The flow is now: **record → stop starts the 90-second silent reading
immediately, whatever the take's length → the questions on that passage open.**
No re-record is offered. Length is deliberately not a gate, because the
recording cannot be retaken.

- The gate reads the silent-reading **deadline** (`silentReadingEndsAt`) rather
  than a flag the on-screen timer clears, so leaving the passage mid-window no
  longer strands it — an elapsed window is finished whether or not anything was
  mounted to notice.
- The passage is open while it is being read (aloud, then silently) and
  **closed again once the silent reading ends**, so returning to the question is
  not a way to re-read it while answering. The text carries `aria-hidden` when
  closed.
- A still-sealed question carries a **"Go to the passage"** button rather than
  instructions for finding it.

### A listening question holds navigation until the recording is done (2026-08-20)

The palette already refused to open a sealed listening question; Previous and
Next were the way around it. Both are now disabled until the candidate is done
with the recording, and Next says why ("Finish the recording to continue").

That lock needs an exit when the recording itself is broken — DEV has lost
question audio before, and a signed URL for a missing object looks valid until
it is fetched. A recording that fails to load or play now says so and offers
**"Continue without it"**, rather than leaving the candidate on a question they
can neither answer nor leave.

### Question text is Markdown, and is rendered as such (2026-08-20)

Aptitude questions are authored in Markdown and were printed raw, so a candidate
read literal asterisks and backticks — and, worse, **every line break was lost**.
A coding-and-decoding question collapsed its digit/code table and its numbered
conditions into one wall of prose. Of 2,558 aptitude questions, **864 carry line
breaks**, 250 bold, 106 code runs and 288 lists; Role Based goes through the
same panel.

Six constructs cover the bank: paragraphs, hard breaks, bulleted and numbered
lists, `**bold**`, `` `code` ``, and `$…$` — which is **not** maths but a LaTeX
habit of the generator wrapped around plain text (exactly one question in the
bank contains a LaTeX command), so its delimiters are dropped and the text kept.
That is not worth a Markdown library, let alone a maths one: it is a small
parser (`_components/exam/markdown.ts`) with the constructs pinned by tests.

Question text stays **data**: it is parsed to spans and rendered as React
elements, never HTML, so a stem cannot introduce markup. Code runs keep their
spacing, which is what lines the code table's columns up. The stem cannot be an
`<h1>` any more — it is regularly several paragraphs and a list — so it carries
the heading role explicitly.

### Proctoring

Report-only, as in v1: nothing warns, interrupts or auto-submits, and the whole runner is inert unless the invite carried `allowProctoring`. Two streams, at v1's cadences:

- **Snapshots** — a hidden camera sampled every **13s**, uploaded as multipart to `POST /students/mix-match/assessment/:id/proctoring/image`. Lands in `assessment.proctoring_snapshots` (`snapshot_key`, joined to `proctoring_logs`).
- **Events** — batched and flushed every **30s**, plus on submit and teardown (`keepalive`, so a closing page does not drop the last batch), to `POST /students/mix-match/assessment/:id/proctoring/events`. Lands in `assessment.proctoring_events`.

Snapshots follow whichever part is open when they fire. The event envelope must match what the report scores: `{ type, source, startMs, endMs, durationMs, severity, confidence, evidenceObjectKey, meta }`, with `startMs` relative to the start of the sitting.

Only **`tab_hidden`** and **`fullscreen_exit`** are reported — the signals the screen genuinely observes. v1's gaze, head-turn and no-face events come from a MediaPipe FaceLandmarker collector loaded from CDN, which v2 does not run; emitting them without it would put unearned findings into a report a human acts on.

**On a phone the visibility change is not punitive; the fullscreen exit always is (2026-08-26, `078241a` then `17bfa86`).** An incoming call backgrounds the page, and the browser reports that identically to the candidate deliberately switching apps — so three calls used to spend all three warnings and auto-submit the paper. The two halves are now treated differently, and the split is deliberate:

| Event | Mobile | Desktop |
|---|---|---|
| `visibilitychange` → hidden | recorded at `severity: "low"`, `confidence: 0.25`; **no violation** | recorded `high`; violation |
| fullscreen exit | recorded `medium`; **violation** | recorded `medium`; violation |

`watchVisibility` in `src/app/assessment/take/page.tsx` checks `isMobileDevice()` (`src/lib/deviceTier.ts`) and skips the `TAB_VIOLATION` dispatch; the `fullscreenTransition` exit dispatches unconditionally. `proctoringEvent` gained a `confidence` option for the low-confidence signal; it was hardcoded to `1`.

The first cut (`078241a`) exempted **both** events on mobile, and that was wrong: a phone reports a deliberate app switch as a fullscreen exit *and nothing else*, so switching away mid-exam cost nothing at all. `17bfa86` made the fullscreen exit unconditional and deleted the grace window and interruption timestamp that existed only to suppress it.

**Known trade-off, accepted:** a call that drops full screen now costs one violation (it used to cost two before any of this, and zero between the two commits). No browser API distinguishes a call from an app switch, so the choice is which error to make; leaving the switch free was the worse one. Live DEV + UAT.

Both upstream endpoints (`/students/assessments/proctoring/{image,events}`) take the assignment **from the request body and never check ownership** — safe for a logged-in student, not for an invite token scoped to one group. The candidate routes verify membership first. The snapshot route cannot rewrite a streamed multipart body, so it passes the verified id out-of-band and `uploadImage` prefers `req.proctoringAssignmentId` over the form field. Verified on DEV: no auth `401`, another candidate's assignment `403`, own assignment `200` with rows written.

Note `studentId` is optional upstream and deliberately so — OTP-invite candidates have no portal student id, and requiring it used to 400 them and skip proctoring entirely.

### Pre-Assessment Registration

The admin builds a field list in the wizard; the candidate fills it in at `/assessment/start` before the sitting.

**The overview decides whether that route is reached at all.** It originally called `preStages` on the *demo scenario* config, so an invited candidate's real form was never consulted and registration silently never appeared. It now fetches the float's actual form and the interview's resume policy, and routes on what the float carries. The form belongs to the **group**, not a part — it is collected once per float however many assessments it contains.

- **Storage** — `assessment.pre_assessment_forms` (one row per group, `fields` is the admin's `FormField[]` verbatim) and `assessment.pre_assessment_responses` (one row per candidate per form, upserted on re-submit). Migration `20260818T063235Z__pre_assessment_registration.sql`.

  **Neither table is in any Prisma schema** — both are reached only by raw SQL
  (`admin-node` `assessmentHandler.assignMixMatchAssessment`, `student-node`
  `models/PreAssessmentForm.js`), so `prisma migrate` will never create them and
  a deploy cannot self-heal a missing one. The migration has to be applied to
  each environment by hand.

  **If it is missing, the whole float 500s.** The insert runs immediately after
  `mix_match_groups.create` and is *not* in the same transaction, so the group
  row is already committed when the raw insert throws
  `42P01 relation "assessment.pre_assessment_forms" does not exist`. The admin
  sees only a failed float; the database is left with an **orphaned
  mix_match_group carrying no parts**, one per retry. This hit UAT on
  2026-08-19 11:56–12:09 UTC ("Pre assessment submission is not able to
  assign") and left 18 such rows before the migration was applied. Floats
  *without* a registration form are unaffected, which is what makes it look
  intermittent.

  **PROD is still pending this migration** — the same 500 is waiting there the
  first time someone floats with a registration form.
- **Admin** — `admin-react-v2` sends `preAssessmentForm: { fields }` as a **top-level** field of the Mix & Match payload, not as a part, since registration is not an assessment. `assignMixMatchAssessment` writes it against the new group.
**Routing to it.** The overview decides whether a float has pre-assessment steps from the **real** form and the interview's resume policy. It used to call `preStages` on the demo `?pre=` scenario config, so an invited candidate's authored form was never consulted and the step silently never appeared.

- **Candidate** — both routes take the candidate from the scoped token and the float from that candidate's own assignment, so there is no id to tamper with: an invite can only ever read or write its own float's form. Answers already on file come back with the form and take precedence over the local draft, so returning to a half-finished registration shows what was actually submitted.

#### `file` answers are stored in object storage (2026-09-08, DEV + UAT; PROD pending)

Until this, a `file` field recorded only `{ name, size }`. The dropzone handed the
real `File` to the parent and the registration form dropped it — so the upload
never left the browser, a recruiter saw a filename with nothing behind it, and
the attachment did not survive a refresh (a `File` cannot be serialised into the
draft).

- **Bucket** — the **PRIVATE** one (`OCI_BUCKET_NAME`), under
  `pre-assessment/<assessmentAssignedId>/<uuid>.<ext>`. Deliberately *not*
  `uploadAnyFileToOracle`, which writes to `PUBLIC_OCI_BUCKET_NAME`: these are
  candidate CVs, and on that bucket anyone handed or guessing the URL can read
  the object while an object ACL is a no-op. The uploader's filename never
  reaches the key — it would put a caller-controlled string into an object path —
  and lives in the answers JSON instead.
- **The answer records the KEY, never a URL.** `{ name, size, key }`. Reads are
  signed on demand for 15 minutes (`signPreAssessmentFile`), not the 7 days the
  proctoring images use: that expiry exists so a report can embed a snapshot
  later, whereas this is handed to a recruiter who is clicking Download now.
- **Upload** — `POST /students/mix-match/pre-assessment/upload`, scoped by the
  invite token like the get/save pair, drained with `req.parts()` for the
  ordering reason written up on `uploadImage`. PDF/DOC/DOCX and 6 MB are
  re-validated server-side; the candidate app enforcing them is not a reason to
  trust the boundary.
- **Signing** — `POST /students/assessments/preAssessmentFileUrl` is
  unauthenticated like the other service-to-service routes here, so it runs its
  own check: `PreAssessmentForm.ownsFile` confirms the key appears in that
  email's own answers before anything is signed. **Without that it would be a
  signing oracle for any object in the bucket.**
- **Candidate app** — the file is uploaded on **attach**, not on submit, which is
  what makes a file answer serialisable at all. The value is set only once the
  upload succeeds, so a required field keeps blocking submit until the bytes are
  stored; Continue also waits on an in-flight upload, which is what stops an
  *optional* attachment being dropped silently by someone who moved on.
- **Recruiter** — corporate v2's candidate drawer renders the answer as a button
  that fetches a signed URL at click time (`GET .../candidates/registration-file`).
  Two independent checks, neither trusting the other: corporate-node's tenant
  guard plus a confirmation that the key is on this candidate's registration for
  this float, then student-node's own `ownsFile` re-check.
- **AI Interview resume** (corporate-node `795750d5`, DEV + UAT since 2026-11-17) — the
  resume attached on the AI Interview's resume step is stored by student-node on
  `session_metadata.resumeFile` (`key`, `name`). The candidate profile read returns
  it as `resume: { name, fileKey }` (tenant-scoped through the float's map ids, newest
  session wins) and `registration-file` accepts that key as well as registration
  attachments; student-node's `ownsFile` still re-checks before signing.
- **Older answers carry no `key`**, so their filenames still render as plain text
  with nothing to click, rather than linking to a file that was never uploaded.

**Chrome blank-tab trap (fixed 2026-09-09, DEV + UAT).** The recruiter link
originally called `window.open("", "_blank", "noopener,noreferrer")` before
fetching the signed URL. Chrome creates the *and displays* that tab but returns
`null` to the caller when `noopener` is supplied as a window feature, leaving no
handle to redirect after the async request. The drawer now opens a normal blank
tab inside the click gesture, immediately sets `tab.opener = null`, then assigns
the signed URL to that retained handle. Opener isolation is preserved and the
PDF opens in the tab the recruiter just requested.

Before this, the wizard collected the field list and `partFor` returned `null` for it, so the config never left the browser and the candidate journey fell back to its `?pre=` scenario mock. That mock still drives the demo route, which has no invite to ask.

#### That upload feature shipped a render loop that trapped candidates (fixed 2026-09-08, DEV + UAT)

`98a6ed1` above also stalled the whole journey for a fortnight-sized class of
floats. The candidate filled the registration form, passed the readiness check,
clicked **Begin assessment** — and the button sat on **"Starting…"** forever.
No error, no navigation, no way forward.

The navigation was never the problem: Next had already fetched
`/assessment/take`'s RSC payload AND its chunks. The transition simply never
**committed**, because the form underneath was re-rendering roughly **20,000
times a second** and a render loop starves React's navigation transition.

The loop, in `RegistrationField.tsx`:

```js
useEffect(() => () => onBusyChange?.(false), [onBusyChange]);   // the bug
```

`onBusyChange` is an inline arrow, so its identity changes every render → the
cleanup runs every render → the cleanup calls the parent's `setUploading`,
whose `ids.filter(...)` **allocates a new array even when it removes nothing**
→ a new array is a state change → render → new arrow → forever.

Now an unmount-only effect (`[]`) reading the callback through a ref, and the
parent returns the *same* array when there is nothing to remove, so an unstable
callback can never re-arm it. Guarded by
`scripts/check-registration-no-render-loop.mjs` (7 checks).

**Why it looked intermittent — this is the part worth remembering.** Only floats
whose form has **no resume step** break. Those hand the readiness check straight
to the registration screen, so the looping form is *still mounted* when the
navigation is issued. A float WITH a resume step has already unmounted the form
by then, and navigates fine. Since the resume step exists only when the float
carries an AI Interview, the rule is: **a registration form on a float without
an AI Interview could not be started at all.**

The same dependency was quietly breaking what the busy flag is *for* — any
re-render mid-upload dropped the field's id, so Continue stopped waiting on an
in-flight attachment, which is the exact guard the section above describes.

Diagnosing this class of bug: a stuck transition looks like a dead button, so
measure renders rather than reading code. A `MutationObserver` on `document.body`
counting mutations for a few seconds separates "nothing happened" (a handler that
never fired) from "everything is happening" (a loop): it read 121,824 mutations
in six seconds before the fix and 8 after.

### The readiness check verifies a face and a voice, not just permission

The device check used to mark Camera and Microphone "ok" the moment `getUserMedia` resolved — true of a lens pointed at a wall or a muted mic. It now asks the same engine v1's `BiometricCheck` uses, proxied through `/api/assessment/verify/[kind]` so the engine URL stays server-side:

| Check | Upstream | Passes on |
| --- | --- | --- |
| Camera | `POST /proctoring/verify-frame` | `success && face_detected` |
| Microphone | `POST /proctoring/detect-audio` + `POST /api/assessment/ai-interview/stt` | `audio_detected` AND transcript has any recognized word |

Since 2026-09-25 (DEV+UAT) the mic row records from the moment "Say a few words…" shows, for at least 3 s, then until ~600 ms after the candidate goes quiet (6 s cap). PROD still records a fixed 6 s after a 1.2 s lead. See `candidate-frontend-v2.md` → voice readiness.

**The rows wait for the verdict** (fixed 2026-08-20). They used to flip to
"Ready" the moment permission was granted and only *then* ask the engine, so the
candidate was told they had passed a check that had not been made and "Begin
assessment" was live throughout it — which is why it looked like nothing was
being checked at all. Both rows now stay running until the answer lands, and the
camera preview follows the **stream** rather than the check's status, because the
candidate has to see themselves to get in frame while the check runs.

The face check looks at up to **three frames** rather than the first one it can
grab: a candidate is usually still settling when the camera produces that, and
one unlucky frame should not be the difference between Ready and a dead end. Any
frame with a face passes; only a run of clean no-face verdicts fails.

An engine that cannot answer — unreachable, 5xx, or no invite token on the demo
route — returns `unchecked`, which **leaves the permission result standing**: a
service blip must never become a locked door in front of a candidate who is
ready to sit. It is no longer dressed up as a pass, though — the row reads
"Camera on — face check unavailable" rather than claiming a detection that never
happened.

Requires `FASTAPI_URL` (server-side only, v1's `REACT_APP_FASTAPI_URL`).

### Leaving mid-test

`beforeunload` raises the browser's own confirmation while an attempt is live, dropped once it is submitted so the completion page never argues about leaving. No site can choose that prompt's wording — every major engine has shown fixed text since 2016 — so the consequence is also stated in plain sight next to the timer: *"Don't reload or close this tab — your assessment will be submitted as it stands."*

**And it now is (2026-08-26).** That sentence was empty for as long as it existed: dismissing the prompt and reloading landed back in the exam with *"Welcome back — we picked up where you left off"*, because the take page resumed the localStorage attempt (`isResumable` → `reconcileAttempt`). A candidate could reload out of any position with no consequence at all. The rule now matches the warning — **re-entering a live attempt submits it**:

- The stored record is still hydrated, so the answers go with it, and the submission runs through the **same `finish()`** the third tab violation already used — every non-AI part submitted as it stands, unanswered questions included, recordings drained first.
- That load never shows the exam again. It shows *"Submitting your assessment"*, then the completion screen; a failed submit turns the same card into a retry rather than stranding the candidate.
- **Back is trapped** (`popstate` re-pushes the entry while the attempt is live, as `Assessment-React` v1 does). Back is a client-side navigation, so `beforeunload` never fires on it — untrapped, it would have submitted a paper the candidate was never warned about.
- The AI Interview part is not submitted here (it owns its own completion endpoint); its `startSession` single-attempt guard already flips a reloaded interview to `DROPOUT`, and the sitting-level dropout cron covers the rest.

Scope, deliberately: the record is per-browser (`examStorage.ts` ponytail), so leaving on one device and re-opening the invite on **another** still resumes — the server's own start guard treats an `INPROGRESS` part as a resume. Closing and re-opening in the same browser is covered; a different device is not. Worth knowing: an OS-level tab eviction on mobile also comes back as a reload, and therefore now submits.

Deployed DEV + UAT 2026-08-26; PROD pending.

### The completion page is a dead end, deliberately

It used to offer a Done button routing to `/`, which is the sign-in screen: a candidate who had just submitted could enter their email, take a fresh OTP and walk back into a finished assessment. The invite and candidate sessions are now cleared on arrival and the button is gone, so neither it nor the back button leads anywhere that can reopen the sitting.

### The resume step is the AI Interview's call

The resume screen follows the AI Interview's `resumePolicy` (`mandatory` / `optional` / `not_required`), surfaced on the summary — **not** a `file` field on the registration form. The interview is the only part that reads a resume, so a float without one, or with the policy set to `not_required`, no longer asks for a document nobody will open.

### Duration is a sum of what is known

`totalDurationMinutes` used to require *every* part to have a configured duration, so one unknown blanked the whole total: the candidate saw no duration and the runner fell back to a hard-coded 60-minute clock regardless of the sitting. It now sums the parts that have one, with `durationPartial` flagging that the real sitting is at least that long.

### The candidate is quoted the length and count the admin set (2026-08-20)

Only **Role Based, AI Interview and Custom** store a duration — Role Based on
`assessment_config.duration_minutes`, AI Interview on
`ai_interview_config.interview_duration`, Custom summed from its section times.
On DEV, of sets created in the preceding ten days: Aptitude 39 sets / 0 with a
stored duration, Communication 2 / 0, Role Based 4 / 4.

Everything else falls through `estimatedDuration()` in
`student-node/app/models/MixMatchJourney.js`, and that estimate had nothing to
do with what the admin picked — Aptitude used its *question count* as minutes
(a 60-minute paper read as 40) and Communication used 12 minutes per section.
Both now derive the admin's own number:

| Type | Candidate clock |
|---|---|
| Aptitude | inverted blueprint — 25 questions → 30 min, 30 → 45, 40 → 60 |
| Communication | summed from the sections enabled — 30 min for the full paper (see [communication.md](communication.md#duration-is-summed-from-the-enabled-sections-2026-08-21)) |
| Behavior | 45 min since 2026-11-09 (30 from 2026-11-02, 20 before; see [behaviour.md](behaviour.md#duration-45-minutes-dev--uat-2026-11-09)) |

The Aptitude blueprint is 1:1 and invertible, so reading it backwards returns
exactly the duration that was chosen. **Nothing is persisted per assignment on
purpose:** Communication sets come from a shared pre-generated pool and
`assessment_config` is 1:1 with a set, so writing one assignment's duration
there would change it for every other assignment reusing that set. The rule
lives in two places and the two must agree — `estimatedDuration()` in
`student-node/app/helpers/attemptDuration.js` (candidate clock + dropout
deadline) and its port in `corporate-node/app/helpers/assessmentDuration.js`
(corporate v2 list / detail / dashboard "Duration"). admin-react-v2 no longer
quotes a per-type duration (`typeSummary.ts` is gone).

`estimatedDuration()` takes the map's `enabled_sections` as its third argument
for Communication and delegates to
`student-node/app/helpers/communicationDuration.js`. **Empty means the whole
paper, not no sections** — see the Communication doc; reading its length as a
section count is what made the fullest paper the shortest one.

### Communication is counted in questions, and the count is 7

A Communication set holds **one question per section** — the set rows confirm
it, 8 sections and 8 mapped questions — so the number the admin used to see
labelled "7 sections" was already the question count wearing the wrong unit. It
reads "7 questions" on both sides now.

The candidate side was separately reporting **8**: it counted the mapped rows,
but student-node serves exactly one of **Email Writing** or **Dictation** per
candidate (the `IsEmailWriting` flag drops the other, `Assessment.js` ~3165), so
the raw count was always one too many. A `comm_counts` lateral in the summary
subtracts the twin when both sections are present.

**Behaviour still disagrees:** the summary reports the whole domain bank (115 on
DEV) while the wizard shows a hardcoded 15. The two *times* agree at 20 min.
Unresolved — neither number has been checked against what the Behaviour runner
actually serves.

### A module is finished explicitly, then goes read-only

Every module's last question carries a **"Finish <Module>"** control rather than
a plain Next. `isPartComplete` is now the same explicit-finish signal for every
module — previously only the AI Interview worked that way.

**The question is asked before anything is committed** (fixed 2026-08-20). It
originally locked the module and moved the candidate on, then raised the dialog
saying so — meaning every way *out* of that dialog (Cancel, the scrim, Escape)
still left them in the next module, because the decision had already been taken.
On the last module it was worse: that path opens the final review, so "Keep
working" returned to a module that was already closed. `commitModule` is now the
single place a module closes, both dialogs route through it on confirm, and
neither does anything on the way out. The copy follows the same logic —
"Finish Aptitude?" not "Aptitude submitted", "your answers *will be* locked in"
not "are locked in".

Confirming opens either a **Module Complete** summary ("Begin <Next Module> →")
or, on the last module, the Review and submit dialog.

**A finished module stays open to revisit, but every answer surface renders
disabled** — options, textareas, the reorder list, the code editor, recording
controls. This is enforced **in the reducer** (`SELECT` / `CLEAR` /
`TOGGLE_MARK` refuse a locked module), not only in the UI, so a stale component
or a devtools poke cannot write to a module the candidate has closed. Only one
module is open at a time (`canOpenAssessment`, gated in both the track and the
`SWITCH_ASSESSMENT` reducer case).

**Negative marking is surfaced, and changes the finish prompt.** Aptitude
questions carry `negativeMarking` and show a "Negative Marking" tag. A module
flagged with it **skips the unanswered-count caution** on finish — leaving a
question blank there may be a deliberate choice to avoid a penalty, not an
oversight, so nagging about it would push candidates into guessing.

**On mobile, both question tags sit above the stem** (`bf5d9c7`, 2026-08-25,
DEV + UAT). "Negative marking enabled" and "Marked for review" used to render
parallel to the question text, where a narrow viewport squeezed them into
leftover whitespace. They now group into a single `.qtags` row above the
question, top-left, with a `.qtag-sep` divider when both are present. Desktop
layout is unchanged. Grep the built bundle for `qtag-sep` to confirm a deploy
actually carried it.

### The last module's commit-on-open regressed, and the finish button had a second stuck state (fixed 2026-08-27, DEV + UAT)

The 2026-08-20 fix above made `commitModule` the single place a module closes,
on confirm — but `finishCurrentModule` (`app/assessment/take/page.tsx`) still
dispatched `COMPLETE_PART` for the **last** module before opening
`FinalSubmitDialog`, not after. That dialog dismisses on scrim-click and
Escape, same as `ModuleFinishDialog`, so backing out of it re-landed the
candidate on a last question that was already `readOnly`: the control read
**"Module completed"** and was `disabled` (`doneReviewing` in
`QuestionPanel.tsx`), the clock kept running, and there was no route back to
the review or to submit. The dispatch was also duplicated (fired twice,
harmless but pointless). Fix: `COMPLETE_PART` no longer fires on the way into
the final review — only submission itself closes the part, mirroring
`commitModule`.

**Single-module assessments now use the same final confirmation** (2026-09-16,
DEV + UAT; PROD pending). Finishing the only module used to call `finish()`
immediately, while a multi-module assessment opened `FinalSubmitDialog` with
the answer count and the irreversible-submit warning. The voluntary finish
path now opens that dialog for every question-based assessment; its copy uses
the singular "1 module" when appropriate. A completed AI Interview is the
exception: every response has already been finalized through the interview
endpoint, and earlier modules cannot be reopened, so a last or standalone AI
Interview submits directly. An AI Interview with a following module still
shows the non-dismissible handover before that module's timer starts. Manual
**End interview** keeps its own early-end confirmation. Forced submissions
remain forced: final-module timeout, the violation limit, and dropped-attempt
re-entry still submit without asking for confirmation.

**Separate bug, same symptom ("stuck"), different cause:** finishing a module
— draining the upload queue, saving the last response — reused the `busy`
flag that means "media is playing or recording" (owned by `QuestionPanel` for
recordings/audio playback). On a slow recording upload the Finish button
showed **"Finish what is playing or recording first"** with nothing actually
playing, and no indication anything was happening. `busy` and the finish flow
now have separate state (`finishingModule` in the page, `submitting` prop on
`QuestionPanel`); the button shows a spinner and "Finishing…" instead of the
media hint while draining.

**Third bug, found alongside it:** `uploadQueue.ts`'s module-global `failed`
counter was never reset once a recording exhausted its 8-attempt retry budget
and was dropped. From that point every later `drainUploads()` — including the
one `finish()` awaits — rejected on the stale count, so **one undeliverable
recording could permanently block that candidate from finishing the module or
submitting the attempt** for the rest of the sitting. `drainUploads` now
reports the failure once and clears it (`reportFailure()` in
`lib/uploadQueue.ts`), so the candidate is warned but can still submit
everything else.

Reported via two screenshots from the same UAT sitting
(`prabha+bwuo80@pluginlive.com`, "mix and match apt and comm", Communication →
Video Response, recording saved but Finish stuck) and a second candidate stuck
on Aptitude's last question reading "Module completed" mid-review. Commit
`18987eb` on Development, merged to UAT as `6484f0a`.

### Non-linear modules can return from the finish prompt to change answers (fixed 2026-09-02, DEV + UAT)

The module hand-over was made universally non-dismissible in `5a461da`, even
though Aptitude, Behaviour and Custom are deliberately free-navigation
modules. Reaching the last question therefore put the candidate behind a modal
whose only action closed the module and advanced; Escape, the scrim and a Back
action were all unavailable. Confirming then set `completedParts`, after which
both the reducer and the option controls correctly refused further edits.

`ModuleFinishDialog` now offers **Back to questions** when the assessment has
`freeNavigation`, completion was candidate-triggered, and the type is not AI
Interview. The same callback handles the button, Escape and scrim click, and it
only closes the prompt: `COMPLETE_PART` is not dispatched, the module clock
continues, and answers remain editable. Communication and Role Based remain
one-way because they are sequential; AI Interview remains one-way when its
conversation completes; every timer-expiry hand-over remains one-way regardless
of type. The final whole-assessment review keeps its existing dismissible
behaviour.

All 278 frontend tests passed, including new policy/wiring regressions. Commit
`c4f4f10` on Development, merged to UAT as `9021c44`; both containers rebuilt
successfully and the public DEV/UAT entry points returned HTTP 200.

### A timed-out last Communication question stranded the candidate before Aptitude (fixed 2026-08-31, DEV + UAT — PROD pending)

The most-reported Mix & Match failure — *"Aptitude questions don't load after
Communication ends"* — was never a question-delivery problem. Every part's
questions are fetched up front in one `Promise.all` (`lib/liveExam.ts`
`fetchLiveTest`), so Aptitude was already in the browser. What failed was the
**hand-over between modules**.

Three correct behaviours collided:

1. Communication is answered question by question, so `NEXT` refuses to leave an
   unanswered one behind (`app/_mock/exam.ts`, the `a.type === "Communication"`
   guard).
2. A per-question section clock — Sentence Completion 25 s, Sentence Build 180 s,
   Dictation 25 s (`lib/communicationTimers.ts`) — **deletes** whatever the
   question held when it expires, so the server's explicit "not attempted"
   marker is never overwritten by a half-typed value
   (`EXPIRE_COMMUNICATION_TIMER`).
3. `commitModule` closes a module with `COMPLETE_PART` and then hands over with
   `NEXT` (`app/assessment/take/page.tsx`).

So when the clock ran out on the **last** question of Communication — the common
case, since `communicationTimerExpiryTarget` returns `undefined` there and
finishes the module by itself — the guard refused the `NEXT` that was supposed to
open Aptitude. Communication was already in `completedParts`, which means
`readOnly`: the primary control reads **"Module completed"** and is disabled
(`doneReviewing`), the module track cannot switch (`SWITCH_ASSESSMENT` is a
deliberate no-op), and Aptitude never opened. The only exit was the exam menu's
**End assessment**, and `finish()` submits *every* part — so Aptitude went in
untouched and scored zero.

**PROD evidence (2026-08-31, last 12 days of Communication + Aptitude floats):**
11 sittings with a fully worked Communication part (24–36 saved answers) and
**0 Aptitude answers out of 30**; 13 completed Aptitude parts hold a stored score
of **0 out of 45–52** in `aptitude_scores`; three more sat there until the dropout
sweep took them. The signature in the DB is both parts sharing the same
`submitted_at` second (the one-shot `finish()`), and the last Communication answer
landing in a section *before* the paper's final one — sittings that reached
Aptitude all end on Sentence Build, answered by hand.

**Fix:** the guard stands down once the module is closed —
`if (a.type === "Communication" && !locked)`. It exists to stop the candidate
skipping ahead *inside* Communication, which is unchanged; it has no business
vetoing a hand-over `commitModule` has already authorised. Two regression tests
in `app/_mock/exam.test.ts` cover both directions. Commit `e334371` on
Development, merged to UAT as `59f4032`.

**PROD is still on `release-v1.38-hotfix-1` and still has this bug.**

### Ending the AI Interview stranded the whole batch (fixed 2026-09-01, DEV + UAT — PROD pending)

The same hand-over defect as above, reached by a different door: the exam menu's
**End interview** on a Mix & Match sitting left the candidate on the finished
interview with Communication, Custom and Role Based never opening. Reported
against a live DEV sitting ("Assessment 678") ended on turn 3 of 8.

The root cause is one wrong signal used in three places. **`nextStep` answers
where the *Next control* leads from the question in hand, not where a module
ends.** It reports `{ kind: "question" }` whenever the current module still has
slots left — and an AI Interview ended early *always* has slots left, because
the interview is a conversation the server (or the candidate) can close at any
turn while `aiAssessment` synthesises a fixed `questionCount` of them. Reading
that signal at a module boundary produced two distinct wrong outcomes:

1. **`completeInterview` never saw a boundary at all.** With `step.kind` reported
   as `question`, it fell past the hand-over branch to `setFinalConfirming(true)`
   — the **whole-test submit review**, offered with every later module still
   locked and unattempted. Same ending as the Communication bug (the rest of the
   batch submitted untouched, scored 0), reached without the candidate ever
   choosing it.
2. **`expireCurrentAssessment` submitted the entire test.** A module whose own
   clock ran out mid-paper hit the `else` branch and called `finish()`. Each
   module has its own timer (`START_ASSESSMENT_TIMER` per assessment), so this
   was never meant to end anything but that module.
3. **`NEXT` walked to the next SLOT, not the next module.** Even once the
   hand-over dialog appeared, confirming it committed the cursor and moved to
   slot 4 of a closed, read-only interview; `currentAssessmentId` never changed.
   This is the same shape as the Communication guard fix — `NEXT` on a `locked`
   module now means only the hand-over `commitModule` dispatched it for.

**Fix:** module boundaries read the batch order through a new
`followingAssessment(test, a)` in `app/_mock/exam.ts` (which `nextStep` now uses
for its own last-slot case), and `NEXT` on a closed module hands straight over.
All three call sites in `app/assessment/take/page.tsx` were converted.

**Second, independent defect in the same click — ending submitted the answer in
hand against the session it was closing.** `endInterview` called
`stopResponse()`, which runs the full delivery pipeline (finalise Deepgram,
batch-transcribe the local take, POST the turn) while `interviewAction("complete")`
closed the session underneath it. That pipeline resolved seconds later and
**overwrote `phase`**: an empty take took the silent-retry branch and re-asked
the question, so the interviewer started speaking again behind the hand-over
dialog; a non-empty one posted a turn the server rejected as *"Session already
completed"* and dropped the candidate to "Ready when you are" on a finished
interview. The answer in hand is now **abandoned** — ticket bumped, `onstop`
detached before `stop()`, chunks dropped, STT aborted, narration paused —
ending is single-flight behind `endingRef`, `beginResponse` refuses to reopen the
microphone on a closing session (a TTS playback guard could still fire), and a
failed completion hands back a `listening` screen that can record again instead
of a dead recorder.

**Verified** by replaying the reported sitting against the reducer — AI Interview
ended on turn 3 of 8, `COMPLETE_PART` + `NEXT` — which lands on Communication on
the fixed code and asserts `must open Communication, not stay on the closed
interview` on the parent commit. 266 tests, lint and production build pass.
Commits `bdbb6d5` + `874c95d` on Development, merged to UAT as `131cac3`.


### A recording from an EARLIER sitting in the same browser stranded a finished module (fixed 2026-09-08, DEV + UAT — PROD pending)

Reported as *"Mix n match — 1 section is Custom — not able to go to next
assessment"*. **Custom is a red herring.** The bug stranded whichever module the
candidate finished **first**, because that is simply the first place
`drainUploads()` is awaited.

The upload queue (`lib/uploadQueue.ts`) is IndexedDB-backed, **durable, and
shared by every sitting the browser has ever run** — one `pl.v2.uploads` store
per browser profile, not per candidate and not per attempt. Each record carries
the scoped JWT frozen into it at enqueue time. A take left behind by an earlier
candidate on the same machine — a QA laptop, a shared campus lab PC — can
therefore never upload: its token expired when that sitting ended. But `401`
was classed **retryable**, so the record burned all 8 attempts with backoff and
`pending` never reached zero. All three call sites in
`app/assessment/take/page.tsx` — `finish()`, the final-review dialog and
`finishCurrentModule` — `await drainUploads()` *before* handing over, so the
drain blocked for its full 180s, then **rejected**; the `catch` showed a toast
and never called `setModuleConfirming`. No hand-over dialog ever opened. The
button read **"Finishing…"**, disabled, indefinitely, and the candidate had no
route into the next assessment.

Three changes:

1. **The drain is scoped.** `drainUploads(assignmentIds?, timeoutMs?)` waits
   only for records whose `assignmentId` belongs to this sitting's parts
   (`test.assessments.map(a => a.id)`). Waiters carry their scope and are
   settled per pump pass, so a waiter whose own uploads have landed is released
   immediately rather than held behind a queue it has no stake in. The
   module-global `failed` counter became a **`Set` of `assignmentId`s** for the
   same reason — another sitting's lost take must not fail this candidate's
   drain, nor steal the warning that belongs to the candidate whose recording
   it actually was.
2. **A 401 is permanent, not a blip.** The token is frozen at enqueue time and
   only ever gets older, so retrying it 8 times spends every backoff to be
   refused again. It is now worth exactly **one** retry with whatever token
   this tab holds live — so a recording from *this* sitting whose session was
   renewed still goes up — and a second 401 drops the take. The upload base is
   also resolved with the live token: a dead one cannot even learn the address,
   which is how a record could spend its whole retry budget without ever being
   refused at the endpoint.
3. **A failed drain never vetoes the hand-over.** `drainSittingUploads()` wraps
   all three call sites; a failure warns via toast and nothing more. This is the
   honest trade: recordings are best-effort by design (the queue keeps uploading
   from whatever page loads next) and **every answer is already saved
   server-side question by question**, so a recording that is never going up
   must not cost the candidate the module they finished, the hand-over when
   their clock runs out, or the submit itself.

### A recording that lands after scoring, or never (2026-09-21)

Reported from PROD as *"Speaking/Reading — video/audio missing for some
candidates"* (corporate float `Campus 17 Sep 26`, map `093941ec`): 8 of 68
submitted candidates had **no `student_answers` row for the Video Response**
(`77cdd51f`), one of them also none for the read-aloud, all scored 0 on
Speaking. 7 of the 8 sat inside one 90-minute window on 18 Sep.

**What it was not.** Loki for that window (`{namespace="api",filename=~".*student-node.*"} |= "VIDEO_UPLOAD"`)
showed every upload that reached the handler was written — 68 starts, 54 rows
created + 14 updated, 0 skipped, 0 DB failures. The bucket held 130 objects
against 99 rows, but the 31 extra were first takes replaced by the allowed
one-time re-record (same row updated) — harmless. The mix-match upload ingress
allows 150 MB / 600 s. The recordings simply **never arrived**.

**What it was.** Uploads that *did* land in that window took **10–31 minutes**
(the filename carries the recording timestamp; the row's `submitted_at` is
when it landed) — ~40 candidates on one campus link pushing 20–40 MB each.
Against that, the client (`lib/uploadQueue.ts`, `take/page.tsx`):

- deleted a take from IndexedDB after **8 refused attempts** (~3 min of
  backoff) — gone for good;
- the final submit's `drainUploads` gave up after **180 s** and submitted
  anyway, so the part was scored without the video → Speaking 0;
- a take that landed *after* scoring was stored by `uploadVideo`/`uploadAudio`
  but **nothing re-scored** the part (`scores_calculated` stayed `true`).

Either way the score was 0, and the take was lost or ignored.

**Current behaviour.**

1. `uploadQueue.ts` — a take is dropped only when the server **refuses it
   outright** (4xx other than 401/408/429 → `rejected`, flagged as
   undeliverable, toast on the next drain) or on two 401s (`unauthorized`,
   another sitting's stale token). Network failures, 5xx, 408 and 429 retry
   with the capped backoff for as long as the blob is in the store, from
   whatever page loads next (`resumeUploads` on the take **and** completion
   pages). `STALLED_ATTEMPTS` = 8 only marks the point at which a stall is
   reported.
2. `FinalSubmitDialog` shows *"N of your recordings are still uploading…"* for
   **this sitting's** pending takes (`useUploadsPending`, scoped by assignment
   id via `UploadState.pendingAssignments`), so the candidate can choose to
   wait. The 180 s drain bound is unchanged — a dead network must never trap
   a candidate on the submit button.
3. `student-node` `uploadVideo` / `uploadAudio` — after the answer row is
   durable, `helpers/lateRecordingRescore.js` checks the assignment: if
   `scores_calculated` is already `true`, it calls
   `resetAssessmentForRecalculation` (scores deleted, flags reset, calc job
   re-enqueued — see `assignment-calculation-queue.md`) so the late take is
   scored. Not scored yet → nothing to do, the queued calc reads the row.
   `is_processing` → skipped (ponytail: a calc mid-flight may already be past
   that section; upgrade path is to re-enqueue once it clears). Skipped for the
   AI Interview session audio, which has its own post-completion scoring. The
   upload response never depends on the outcome.
4. Telemetry — every take's fate is a PostHog `recording_upload` event
   (`outcome` landed / stalled / rejected / unauthorized, `kind`, `attempts`,
   `bytes`, `queued_ms`, `status`), installed once per tab by
   `lib/uploadTelemetry.ts`. Before this there was no client-side signal at
   all for this path. A float whose `queued_ms` runs to minutes is the early
   warning for Speaking zeros.

The 8 PROD recordings are unrecoverable (never landed; the scoped JWT lasts
~5 h). Other Speaking zeros in the same float are different causes: a video
present with `word_count = 0` is the quiet-mic / nova-3 empty transcript
(`communication.md`), and 8–25 words echoing the prompt is the candidate
reading the question aloud (< 30 words → 0 by rule).

Shipped DEV + UAT 2026-09-21: `assessment-react-v2` `9a60fe1`, `student-node`
`294ee55a`. PROD pending. Covered by `src/lib/uploadQueue.test.ts` (a refused
take is kept and lands when the service returns; an outright 4xx is dropped
and reported; a landed take reports its wait) and
`test/lateRecordingRescore.spec.js`.

**Evidence** — UAT group `298491be` ("All assesment in view", Custom → Aptitude
→ …): `prabha+niwjwooo` and `prabha+tyuuwiiw` each answered all 6 Custom
questions in ~20s and then stopped dead. student-node logs show the page alive
for ~3 more minutes, proctoring snapshots still POSTing to the **Custom**
assignment id (so `currentAssessmentId` never moved), interleaved with
`POST .../7a7a62cf-.../upload-audio → 401 jwt expired` retries — and `7a7a62cf`
is **`prabha+shyu8090`'s AI Interview from 2026-09-07**, an entirely different
candidate.

**Reproduced** in a headless browser against a DEV probe float: planting one
record in IndexedDB `pl.v2.uploads` with a foreign `assignmentId` and a dead
token reproduced "Finishing…" disabled for ≥60s with no dialog; with the fix the
hand-over dialog opens in under 5s. Covered by `src/lib/uploadQueue.test.ts`
(fakes IndexedDB and `fetch`), which asserts that a foreign take does not hold
the drain, that this sitting's own take still *is* waited for, and that an
expired token costs one retry rather than eight. 319 tests, lint and typecheck
pass. Commit `9a0f7d8` on Development, merged to UAT as `a7d9a50`.

> **Deploy note.** `~/auto_deploy.sh` on the **DEV** box is hardcoded
> `ENV_NAME="DEV"` and drives the *local* `./deploy.sh`; its second argument
> selects only the **branch**. Running `./auto_deploy.sh
> candidate-assessment-journey-v2 UAT` from the DEV box therefore builds the UAT
> *branch* onto the **DEV** container — it does not touch UAT. The UAT box has
> its own `~/auto_deploy.sh` (`ENV_NAME="UAT"`, menu id **22** rather than DEV's
> **26**); a UAT deploy must be run there over SSH.

### Promoted to UAT alongside the hand-over fix (2026-08-31)

Three earlier `Development` commits rode into UAT with the promotion merge
(`59f4032`) — the branch is promoted whole, never cherry-picked:

- **`4ba399d` — the exam menu's dialogs are portalled, and Support is a real
  form.** The topbar's `backdrop-filter` gives it a containing block, so a
  `position: fixed` scrim rendered inside it (the menu lives in the topbar's
  `aside` slot) sized against the 58px bar rather than the viewport and rendered
  squeezed and clipped. Both dialogs now portal to `document.body` and return
  focus to the `...` trigger on close. Support replaced its static mailto notice
  with a name/email/message form (email pre-filled, submit disabled until
  valid); **submission is still stubbed pending the backend endpoint** — it logs
  in dev, resolves after a delay, and closes the dialog with the usual toast, so
  a candidate's message currently goes nowhere.
- **`575dbcf` — Sentence Build drag runs on Pointer Events.** iOS Safari never
  fires `dragstart` for touch, so the HTML5 drag-and-drop API this reorder
  question used fell through to the platform's text-selection gesture and the
  cards could not be reordered on an iPhone. Pointer Events fire identically for
  mouse, touch and pen; `touch-action` / `user-select` / `-webkit-touch-callout`
  stop iOS claiming the gesture first. A guard test fails the build if the HTML5
  DnD API is reintroduced here.
- **`4e9fe59` — PostHog lands in v2.** v2 had no analytics; v1
  `Assessment-React`'s configuration and event catalogue are ported character
  for character, misspellings included (`after_voilation`, `voilation_type`,
  `dropedoff`), so both candidate journeys land in one funnel and the existing
  insights keep working. Init happens on mount in the root layout, never gated
  on knowing who the candidate is — v1 initialised inside an effect waiting for
  a signed-in profile and therefore dropped every event an OTP-invited candidate
  produced. Reached UAT 2026-08-31; the first UAT build shipped the **DEV**
  PostHog token and was rebuilt with the "Assessment" project token the same
  day. Full write-up, including the token split and how to verify ingest past
  posthog-js's headless-bot suppression, in
  [candidate-frontend-v2.md](candidate-frontend-v2.md).

### Communication locks its subsections one at a time

`loadCommunication` in `liveExam.ts` was hardcoded to `freeNavigation: true` on
the **live** path while the mock build already sequenced them, so the two
disagreed about the same assessment. Communication now matches Role Based.

Previous/Next are also disabled while a recording (read-aloud, speaking, video)
or a dictation playback is actively running, and Previous now respects the
post-read-aloud silent-reading window that Next already did.

### A stale chunk reloads instead of killing the attempt

"Begin assessment" crashed to the root error boundary whenever a candidate's tab
had loaded its JS **before** a deploy replaced that build: a client-side
navigation then 404s on a chunk hash that no longer exists (`ChunkLoadError`).
`global-error.tsx` swallowed it silently and its "Try again" only reset the
boundary — re-rendering the same stale tree asking for the same missing chunk,
so it could never recover.

It now logs the error and, when the shape is chunk-load-like, **hard-reloads
once** to fetch the current build, with a 15-second guard against looping if the
server itself is broken. The detector is a pure function in
`lib/staleChunkError.ts` with tests. This matters here more than in most apps:
deploying mid-sitting is normal on DEV/UAT, and the candidate cannot simply be
told to start over.

`reconcileAttempt` also backfills `completedParts` on a restored attempt — it
backfilled `audioSettled` and `tabViolations` but not this, and the module lock
reads it unguarded on every render, so a record stored before the lock existed
took the whole screen down on resume.

### Drop-off is a property of the sitting, not of a part (2026-08-20)

> **2026-09-29:** still true, now implemented as one stamped `expires_at` shared by the
> sitting's unfinished parts (`helpers/attemptExpiry.js`); `mixMatchDropout.js` /
> `splitMixMatchParts` are deleted. See [attempt-expiry.md](attempt-expiry.md).

Opening a float claims **every** part at once: `fetchLiveTest` (`lib/liveExam.ts`)
runs one `Promise.all` over the whole float, and fetching a part's questions is
what marks it started. So every non-AI part is `INPROGRESS` from the first
second, long before the candidate reaches it — `helpers/assessmentStartGuard.js`
already relies on exactly this to treat an `INPROGRESS` part as a resume rather
than a second device.

`script/updateDropoutStatusCron.js` did not know that, and timed each part from
its own `assessment_started_at`. **Live candidates were therefore declared
dropped mid-sitting**, and `DROPOUT` is terminal (`NOT_STARTABLE`), so the start
guard then refused to let them back into parts they had never opened. One DEV
sitting started its four parts 70ms apart:

```
Communication      14:49:45.211      Custom_Assessment  14:49:45.243
Role_Based         14:49:45.234      Aptitude           14:49:45.278
```

Under the old rule three of the four were dropped at **t+23 min** while the
candidate was still working; the fourth at t+61. The DB signature is two parts
started milliseconds apart and dropped 38 minutes apart.

**The rule now:** a float's open parts share one clock.

- **clock** — the last thing we saw the candidate do anywhere in the float: the
  latest part start **or part submission**. Submitting Communication at minute
  20 restarts the clock there, instead of pretending Aptitude began at minute 0.
- **allowance** — the sum of the per-type timeouts of the parts **still open**
  (60 aptitude, 60 AI Interview, 22 everything else). Finishing a part shortens
  what is left to wait for.

Every still-open part of an expired sitting is dropped **together**. Nothing is
dropped earlier than the per-part rule dropped it — only later. A float with a
single open part is unchanged by construction (allowance = that part's own
timeout), which is what the first UAT sweep after deploy exercised: one
abandoned Aptitude part, started 60 minutes earlier, correctly dropped.

**A dropped part is now scored (2026-09-02, DEV + UAT; PROD pending).** The
answers a candidate gave before walking away used to be orphaned: scoring was
gated on `submitted = true` in both the enqueue-on-submit path and the sweeper,
and a drop-off never submits, so the row sat at `scores_calculated=false` with
`calculation_attempts=0` forever. The same cron now hands abandoned parts to the
calculation queue if they hold at least one stored answer — see
`Assessment/assignment-calculation-queue.md` for the rule and its four limits.
The PROD sitting that prompted it (knack rcm, 2026-09-02) had a candidate answer
23 Communication questions and 14 Aptitude questions across a Comm + Aptitude
float, close the tab, and receive nothing.

The decision is a pure function — `app/helpers/mixMatchDropout.js`
(`splitMixMatchParts`), tested in `test/mixMatchDropout.spec.js`. The cron
selects **every** part of any sitting that has an open one (submitted parts
included — they carry the submission that moves the clock) and holds the open
ones out of the three per-part sweeps by id. Raw SQL, because student-node's
Prisma schema does not carry `mix_match_group_id` on either map.

An AI Interview part is **not** claimed at sitting open — `loadAssessment`
returns it without fetching questions — so it starts when the candidate reaches
it. Its single-attempt guard in `aiInterviewHandler.startSession` (flip to
`DROPOUT` on a second `start`) is unchanged and is not float-specific;
`startInterviewOnce` dedupes in memory, so it only fires on a real reload.

### Finishing is the candidate's call

Finish is always available. It used to be disabled until every part was complete and refused outright while the AI Interview was unfinished; the confirm dialog already lists what is unanswered, which is where that belongs rather than in a button that cannot be pressed.

### The readiness check verifies, it does not just ask permission

The device check used to confirm only that camera and microphone permission had been granted. It now asks the same FastAPI engine v1's `BiometricCheck` uses:

- **Face** — `POST /proctoring/verify-frame` with `{student_id, frame_number, image_data, min_confidence}` → `face_detected`. Uses MediaPipe (`detect_face_fast`), not RetinaFace: this is the gate every candidate hits, so it needs liveness, not landmarks.
- **Voice** — `POST /proctoring/detect-audio` with `{student_id, audio_data}` → `audio_detected`, on a clip of at least 3 s (verified equivalent to 6 s), combined with batch STT returning any word.

Both are proxied through `/api/assessment/verify/{face,audio}` so `FASTAPI_URL` stays server-side, and both return a flat `{ ok }`.

**An engine that cannot answer leaves the permission result standing.** A timeout, a 502 or a missing token resolves to `unchecked`, never `failed` — a service blip must not become a locked door in front of a candidate. Only a positive "no face" / "no voice" downgrades the check.

### Leaving the exam

Browsers no longer let a page choose the wording of an unload prompt, so the consequence is stated next to the timer where the candidate is already looking, and `beforeunload` raises the browser's own confirmation while an attempt is live. The listener is dropped once `finalSubmitted` is set, so the completion page never argues about leaving.

### The completion page is a dead end, deliberately

It used to offer a Done button that routed to `/` — the sign-in screen — where a candidate who had just submitted could enter an email, take a fresh OTP and walk back into a finished assessment. The invite session is now cleared on arrival and there is no button: nothing leads anywhere that can reopen the sitting.

### Submit payload per type

Each type is scored from a different shape, so the runner builds a different payload per part. These live in `assessment-react-v2/src/lib/examShapes.ts`, which imports only types so the transforms are unit-tested without a browser.

| Type | `response` shape | Answer identified by |
| --- | --- | --- |
| Aptitude, Behaviour | `{ [questionId]: answer }` | option **text** |
| Custom | `{ [questionId]: answer }` | option **id** |
| Role Based | `{ mcqQuestions, subjectiveQuestions, codingQuestions, videoResponses }` | option **id**; video by `objectKey` |
| Communication | one array per section (`paragraphReading`, …) | per-section |

Getting the option-id-versus-option-text distinction wrong scores a candidate zero without failing anything, so both directions are pinned by tests in `examShapes.test.ts`.

Coding answers submit `{ code, language, test_results: [] }`. The empty results are deliberate — the server re-runs the test cases itself and only trusts frontend results when they are supplied.

Nothing executes in the browser. Pressing **Run** posts `{ questionId, language, code }` to the v2 BFF route `POST /api/assessment/parts/:assessmentAssignedId/run-code`, which forwards to student-node and on to the code-runner sandbox; all six languages the sandbox runs are offered, and the same harness scores the attempt at submit time. See [Role Based → Coding runs server-side](rolebased.md#coding-runs-server-side-test-case-inputs-and-outputs-are-now-graded-correctly-2026-08-20-dev--uat) for the whole chain.

Role Based video clips are uploaded while recording; that upload already attaches the storage key to the attempt server-side, and the submit payload repeats it as a safety net exactly as v1 does.

Unanswered questions are omitted rather than sent blank: the server rejects an empty answer, and a missing row scores the same as an explicitly skipped one.

### Refresh and resume

The take-page loader is single-flight because fetching questions claims a single-shot assessment (`PENDING` to `INPROGRESS`). This prevents React remounts from issuing a second start request.

That claim happens for **every part in the group** the moment the combined test opens, so `INPROGRESS` is the normal state of a part the candidate has not reached yet. The start guard used to read that as "already running on another device", so one browser refresh answered `409 ALREADY_IN_PROGRESS` for every part at once and ended the sitting with no way back in.

`resolveAssessmentStartConflict` now takes an `isMixMatch` flag and treats an `INPROGRESS` Mix & Match part as a same-candidate resume. The flag is set only by `getMixMatchAssessmentQuestions`, after `assertMember` has verified the scoped invite JWT owns that assignment — a caller who merely knows an assignment id cannot set it. `COMPLETED` and `DROPOUT` are still refused, so a submitted or abandoned part cannot be reopened.

On the client, a restored attempt is re-seated against the test that actually loaded (`reconcileAttempt`). Questions are fetched again on every mount and a part can come back with different ones (Aptitude regenerates its set when the candidate's level has moved), so a persisted cursor could name a question that no longer exists — which rendered nothing at all and stranded the candidate on the loading skeleton. Answers are keyed by question id, so a refresh costs the candidate their place, not their work.

A combined final submission is blocked until AI Interview is complete. Every other part is submitted with one request each. The overall timer uses the same backend submission path as manual finish.

### Delivery status on the consolidated report

A Mix & Match row represents several `assessment_assigned_students` rows, but
the bundle sends one invitation and records its `email_events` against only the
owner part. The consolidated report must therefore resolve delivery across all
part assignment ids. It uses the normal precedence (`Opened` > `Sent` >
`Processing` > `Failed`) and merges the channel detail for the hover. Looking up
only one arbitrary part produces a false untracked dash even when another part
owns the email/WhatsApp event.

Fixed and deployed to DEV in `admin-node` `8c8464e` (2026-08-21). Verified on
the live `Test assessment` float: `vedantmnadhe+ss@gmail.com` now resolves to
`Opened` with its email leg present instead of `—`.

### First AI turn after a module hand-over had no speech or live transcript

On mobile, starting AI Interview after an earlier Mix & Match module could show
the complete first question without playing its voice, and the first answer had
no live transcript; later turns worked. The initial **Begin assessment** click
had unlocked audio, but mobile browsers could suspend that session during the
preceding module. The hand-over click changed modules without waking audio, and
STT then created another `AudioContext` after user activation had ended.

`assessment-react-v2` now re-primes audio synchronously from **Continue to AI
Interview** and shares one assessment-wide, user-authorised `AudioContext`
between TTS and the PCM transcription worklet. The worklet module is registered
once per context and reused across turns. This keeps first-question subtitles
locked to audible speech and lets first-answer PCM reach Deepgram immediately.
Regression coverage is in `AIInterviewPanel.test.ts` and `ttsPlayback.test.ts`.
Live DEV `d290bbc` and UAT `ced6ffd` on 2026-09-01; PROD pending.

## DEV deployments

- `student-node` commits `e60c67b2`, `9f7dfca5`, `1f43c573`, `b6eeeb63`, `5fd5e9d7`, `69470352`
- `assessment-react-v2` commits `4602376`, `c70bee7`, `d1822b4`, `b7c78b4`, `da1432a`, `518203e`, `936a10d`, `6fafe50`, `8b0d903`, `2b5c9b3`, `19fe1e4`, `071666e`, `d2484f1`, `52e0aa1`, `bf5d9c7` (mobile question tags; DEV + **UAT 2026-08-25**)
- `admin-react-v2` commits `741a9b4`, `c17e420`, `892f520`, `5e44c23`
- `admin-node` commits `8d04f84`, `d4f5f44`, `1a128d1`, `8c8464e` (delivery status on consolidated rows; DEV 2026-08-21, UAT/PROD pending)
