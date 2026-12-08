# Candidate assessment frontend — `assessment-react-v2` is where changes go

**Decision recorded 2026-08-26.** The candidate-facing assessment experience has
moved to **`assessment-react-v2`**. Any new assessment work — bug fix, UI change,
proctoring rule, new question type — is written in **v2**. The legacy
`Assessment-React` app is **maintenance-only**: touch it only to keep a path that
still routes through it alive, and when you do, decide deliberately whether the
same change is also needed in v2 (it usually is — see *The code is not shared*).

Companion docs: [mix-match-candidate-journey.md](mix-match-candidate-journey.md),
[../Infrastructure/v2-apps-uat-topology.md](../Infrastructure/v2-apps-uat-topology.md),
[../ATS/Institute/v2-strangler-fig.md](../ATS/Institute/v2-strangler-fig.md).

## The two apps

| Repo | Checkout | Stack | Where it runs |
|---|---|---|---|
| `Assessment-React` (v1, legacy) | `~/frontend/Assessment-React` | CRA-style React + webpack, styled-components | DEV: docker `assesment` :3006 · UAT: docker · serves `/` |
| `assessment-react-v2` | `~/frontend/assessment-react-v2` | Next.js App Router + TS, `output: standalone` | DEV + UAT: docker `candidate-assessment-journey-v2` `127.0.0.1:3015→3000` · PROD: live |

Both sit on the **same host** (`assessment.<env>.pluginlive.com`) — a strangler
fig, exactly like institute-react-v2 and corporate-react-v2. Same origin means
the candidate's session survives crossing the seam.

```
assessment.<env>.pluginlive.com
  ├─ /                                → Assessment-React (v1)  :3006
  └─ /candidate-assessment-journey/v2 → assessment-react-v2     :3015
```

The prefix comes from **`NEXT_PUBLIC_BASE_PATH`** (`next.config.ts`, default
`/v2`), baked at build time, plus the matching nginx `location` blocks — which
must sit **above** `location /` or the v1 SPA swallows them. Verified 200 on
DEV, UAT and PROD (2026-08-26).

## What still reaches v1 — read this before assuming a v2 fix shipped

`admin-node/app/helpers/assessmentInviteEmail.js` → **`buildStartUrl()`** is the
single place that decides which app a candidate lands in, and today it still
branches:

| Invite | URL built | App that serves it |
|---|---|---|
| Mix & Match float | `/candidate-assessment-journey/v2?inviteToken=…` | **v2** |
| Single assessment | `/assessment/start/<inviteToken>` | **v1** |

Short links (`/s/<code>`, `buildInviteUrl` → `InviteShortLinkService`) resolve
through that same function, so they inherit the same split.

**Consequence:** until that branch is flipped, a fix made only in v2 does not
reach a candidate who opened a single-assessment invite. When you fix something
a candidate can hit *today*, check which of the two URLs their invite carries.
The direction of travel is that everything moves to the v2 URL; the branch is
the thing to delete when it does.

## The signed-in student handoff (`?assigned=`)

Institute students never get an invite: they sign in, see their assessments on
the **v1** dashboard, and pick one. v1 no longer runs any assessment itself —
`Assessment-React` `src/modules/Assessments/index.js` hands every chosen
assignment straight over, in the same tab:

```js
window.location.assign(
  `/candidate-assessment-journey/v2/assessment?assigned=<assessment_assigned_id>&back=<dashboard path>`
)
```

v2 (`src/app/assessment/page.tsx`) trades the student's login for the same
scoped session an invited candidate holds, via
`POST /v2/api/assessment/session/:assessmentAssignedId` →
student-node `POST /students/assessments/:id/session`. Past that point the two
kinds of candidate are indistinguishable, which is the point.

**Which login token is sent, and the 401 retry (2026-12-04).** The student
login can sit in two places: `localStorage.token` (OTP verify / refresh) and
redux-persist `persist:root` → `auth.token` (the v1 sign-in, which does **not**
overwrite the plain key). `getToken()` in `src/lib/auth.ts` used to prefer the
plain key, so a leftover `localStorage.token` from an earlier sign-in (no
`student_id`) was sent, student-node answered **401** ("A signed-in student
session is required") and the page showed "We couldn't load your assessments"
— the assignment stayed PENDING. Now:
- `getToken()` uses `pickNewerToken()`: the token with the later `iat` (else
  `exp`) wins; ties/unreadable tokens keep the plain key.
- `openStudentSession()` (`src/lib/studentSession.ts`), on a **401** from the
  session exchange, calls `forceRefreshToken()` (`/v2/api/auth/refresh` with
  the `pl_refresh_token` cookie), stores the new token in both places and
  retries **once**. A failed refresh signs the candidate out (`clearSession`).
  403 (not your assignment) and 409 (conflict) are not retried.
Development `ab4d7b6`; UAT cherry-pick `15d8ef2`; deployed DEV + UAT, verified
headlessly (stale plain token → 200; stale everywhere → 401 → refresh 200 →
retry 200). PROD pending.

**Completion returns institute students to v1 (2026-08-31).** The v2 completion
page uses the trusted return-path marker created by the signed-in handoff to
distinguish institute students from invite candidates. After clearing the
scoped sitting, an institute student is hard-redirected with
`window.location.replace('/assessment')`, crossing the nginx seam back to the
v1 student assessment dashboard without leaving the completed flow in browser
history. Invite/OTP candidates have no return marker and remain on the existing
completion screen. Implemented in `src/app/assessment/complete/page.tsx` with
the pure `src/lib/completionRedirect.ts` policy. Development `c20751e`; UAT
merge `317b46a`; deployed and HTTP 200 verified on DEV and UAT.

**Hydration race corrected 2026-09-01.** The first implementation exposed the
return marker through `useSyncExternalStore(..., serverSnapshot = null)`. On a
hydrated completion page, the cleanup effect could run against that null server
snapshot and delete `pl.v2.return_to` before React refreshed the client
snapshot, leaving the institute student on the completion screen. The effect
now calls `getReturnTo()` synchronously first, derives the redirect, and only
then clears the scoped session and marker. Development `ad366c2`; UAT merge
`64359a9`; rebuilt and HTTP 200 verified in both environments.

**Resumed-session origin gap corrected 2026-09-01.** The handoff originally
wrote `pl.v2.return_to` only inside `needsNewStudentSession(...)`. If the tab
already held a scoped session for the same assignment, the handoff reused it
and skipped the write; completion then looked exactly like an invite attempt
and stayed on “You can close this window now.” The handoff now refreshes the
trusted return marker whenever the URL carries `assigned`, regardless of
whether the scoped session is reused. Completion also treats the surviving v1
student login (`localStorage.token` or redux-persist auth token) as a fallback
institute-origin signal; v2 OTP invites store only their scoped token in
sessionStorage and therefore remain on the completion screen. Development
`0315804`; UAT merge `5b00951`; rebuilt in both environments.

**Corporate redirect regression corrected 2026-09-01.** The student-login
fallback above was too broad: a browser can retain a v1 login while opening a
corporate OTP invite, causing that corporate completion to redirect to the v1
student dashboard. Completion now redirects **only** when the explicit trusted
institute handoff marker exists. OTP invite verification also calls
`forgetReturnTo()` before persisting its scoped session, so a corporate invite
cannot inherit a stale institute marker from a reused tab. Institute handoffs
still refresh the marker on every `?assigned=...&back=...` entry. Development
`ac65609`; UAT merge `baef390`; rebuilt in both environments.

**Deployment reverified 2026-09-16.** Both sides of this seam were rebuilt in
DEV and UAT from their environment checkouts: `Assessment-React` serves the v1
assessment list and `assessment-react-v2` serves the completion policy. Both
public `/assessment` and `/candidate-assessment-journey/v2/assessment/complete`
routes returned HTTP 200 in both environments, both UAT containers remained
healthy, and the UAT v1 bundle contained no `*.dev.pluginlive.com` hostname.

**Institute invite and auto-submit gap corrected 2026-09-16.** The return
marker was previously created only by the v1 dashboard handoff. An institute
candidate entering through an email/OTP link therefore looked like a corporate
invite at completion, and automatic submission left them on the terminal
screen. After the live summary loads, v2 now uses its authoritative
`isCorporate` ownership flag: institute assignments set the `/assessment`
return marker and corporate assignments explicitly clear it. Manual, timed,
violation-limit, and re-entry submissions all share the same completion route,
so they now follow the same policy. Development `ccf7abb`; UAT `68cadc1`.

**The `assigned` id is used once, to mint the token — and never again.**
Everything downstream (`/students/mix-match/summary`, questions, save, submit,
proctoring) takes the assignment from `req.user.assessmentAssignedId` inside the
scoped JWT. The URL is not consulted.

> **Bug fixed 2026-08-31 — the session must be keyed on WHICH assignment.**
> The guard was `if (assigned && !sessionStorage.getItem(scopedJwt))`: mint a
> session only when the tab holds none. But a scoped session survives every exit
> except `/assessment/complete` (the only caller of `clearInviteSession()`) — a
> Back out of the summary, the error screen's *Return to overview*, an abandoned
> readiness check. And v1 hands over **in the same tab on the same origin**, so
> `sessionStorage` carries across the seam by design.
>
> So the second assessment a student opened silently ran the **first one's**
> session, and nothing downstream could notice because nothing downstream reads
> the URL. On a diagnosis pair this surfaced as *"took Assessment #2 first, now
> I can't take Assessment #1"*: opening #1 re-served #2, which the start guard
> refused with 409 `ALREADY_COMPLETED`. It worked on another machine because
> `sessionStorage` is per tab.
>
> The guard is now `needsNewStudentSession(assigned, heldAssignedId)`
> (`src/lib/sessionSwitch.ts`, import-free so `node --test` can reach it):
> re-mint whenever the URL names a different assignment, after
> `clearInviteSession()` and `forgetReturnTo()` drop the previous sitting. A
> refresh mid-attempt still resumes, because the id matches.

## What counts as a diagnosis

**Dropped diagnosis re-entry (2026-09-15).** v2 no longer groups every
`DROPOUT` with terminal attempts. When student-node confirms both
`status=DROPOUT` and the stored `is_diagnosis=true` flag, the candidate may
re-enter and the assignment-scoped `localStorage` attempt is hydrated instead
of automatically submitted. `INPROGRESS` diagnosis rows are blocked; the
question start boundary atomically changes an eligible dropped diagnosis back
to `INPROGRESS`, preventing concurrent re-entry. Completed and non-diagnosis
drop-offs remain unavailable. This applies to invite/OTP and signed-in student
handoffs.

**The stored `assessment_assigned_students.is_diagnosis` flag, written by
admin-node at assignment time — never the assessment's name, and never a
missing `schedule_id`.** Both guesses were in the candidate path until
2026-08-31 and both hid assessments students still had to sit:

| Guess | Where it was | How it broke |
|---|---|---|
| `title === "Assessment #1" \|\| "Assessment #2"` | v1 `AssessmentTable.js` — hid diagnosis from the regular table | A **scheduled** float named that way vanished from the dashboard (38 such rows on UAT); a renamed diagnosis appeared twice |
| same names | student-node `Assessment.js`, choosing Email Writing vs Dictation | Renaming the float dropped **both** sittings into the random branch, so the pair could get the same written format twice |
| `!corporateMapId && !instituteMap.scheduleId` | student-node `getActiveAssessments`, start guard, reload guard; admin-node TPO diagnosis-score queries | Every unscheduled Behavior / Role_Based / Custom / AI Interview assignment was labelled a diagnosis (2,532 rows on DEV, 740 on UAT) — and v1 hides diagnosis rows from its regular table, so that label is what made them unreachable |

Two further v1 rules changed with it:

- The diagnosis section shows **every** diagnosis still on the active list. It
  used to trim to `slice(0, 2 - completedOfThisType)`, counting unrelated
  completed papers — and the trimmed-off row was hidden by the table's title
  filter too, so it could be reached from nowhere. A submitted diagnosis has
  already left the active list, so there is nothing to trim.
- Regular assessments lock while *a diagnosis of that type is still
  outstanding*, rather than while *fewer than 2 of that type are completed*.
  The old rule locked a student who was never assigned a diagnosis at all.
  Since 2026-10-26 that decision is the **server's** — see *Diagnosis gate*
  below; the v1 list-derived check is only a second guard.

### Diagnosis gate — enforced by student-node (2026-10-26; DEV + UAT, PROD pending)

**Rule:** a *scheduled* institute Communication/Aptitude assignment
(`schedule_id` set, not one-time, not practice, not itself a diagnosis) cannot
be started while the same student has a diagnosis of the **same type at the
same institute** (`is_diagnosis = true`, non-practice) that is `PENDING` or
`INPROGRESS`, whose map window is open and not cancelled. A diagnosis is never
`DROPOUT` — the dropout cron resets an abandoned one to `PENDING` (see
[attempt-expiry.md](attempt-expiry.md)) — so those two statuses are the whole
"outstanding" set. An expired, cancelled or other-institute diagnosis never
locks anyone out.

**Why it moved server-side:** the lock used to exist only in v1's
`AssessmentTable.isAssessmentDisabled`, computed from the active list *on
screen*. The deadline filter (`duration=lt3|lt5|gt10`) and search are applied
**in student-node's query**, so whenever they hid the diagnosis rows (a
diagnosis window runs ~10 years, so "Less than 3 days" always hides it) the
lock vanished. PROD 2026-10-25: a student filtered on "Less than 3 days" and
sat scheduled Communication run #1 with both diagnosis papers untouched
(6 students affected across PROD). v2 never had the lock at all.

**Where it is enforced** (`student-node/app/helpers/diagnosisGate.js`):

| Surface | Behaviour |
|---|---|
| `getAssessmentQuestions` (v1 runner, invite links, Mix & Match/v2 parts — every start goes through it) | `409 DIAGNOSIS_PENDING` on a `PENDING` start, before the PENDING→INPROGRESS claim, so nothing is written. Resumes of an `INPROGRESS` row are not gated. |
| `POST /students/assessments/:id/session` (v1 → v2 handoff) | same 409, so v2 refuses at *open* rather than mid-start |
| `getActiveAssessments` | per-card `diagnosisLocked`, from **one** query over the student's full record (never the filtered list) |

Message: *"Please complete your {type} diagnosis assessments before starting
this assessment."* — v1 shows it in the existing "Assessment unavailable"
modal and disables the card; v2 (`lib/attemptConflict.ts`) shows the
**"Complete your diagnosis first"** blocked screen.

Progression is unaffected: `progression_history` treats the **first two
eligible papers in the chain** as the diagnosis (`index <= 1`), regardless of
which map they came from — the gate only stops the order being skipped.
Tests: `student-node/test/diagnosisGate.spec.js`,
`assessment-react-v2/src/lib/attemptConflict.test.ts`.

The Communication pair now derives its written format from the pair itself
(`student-node/app/helpers/diagnosisPair.js`): a sitting serves whichever format
its sibling did not, so the pair is correct **whichever one is sat first**, and
falls back to a stable id-based split when neither has started. Tests:
`student-node/test/diagnosisPair.spec.js`.

The institute side already read the flag — see
[institute.md](institute.md) → *Assessment type classification* and
`ATS/Institute/v2-strangler-fig.md` → *Diagnosis ownership is stored, not
inferred*.

## The code is not shared

v2 is a rewrite, not a wrapper. There is **no shared package** between the two
apps — each carries its own copy of the same concerns, under different names and
languages:

| Concern | v1 | v2 |
|---|---|---|
| Device capability tiers | `src/utils/deviceTier.js` | `src/lib/deviceTier.ts` |
| Fullscreen enforcement | inline in each `Partials/*/assessment.js` | `src/lib/fullscreen.ts` |
| Proctoring events | `src/utils/useProctoringCollector.js` | `src/lib/proctoringEvents.ts` |
| Tab-switch / violation counting | per-assessment-type, 5 copies | `src/app/assessment/take/page.tsx` (one place) |

So **porting is manual and is never automatic**. A worked example: the
mobile-call auto-submit fix. An incoming call backgrounds the page, and mobile
browsers report that identically to a deliberate app switch, so three calls
auto-submitted the paper. Fixed independently in each app, because there is
nothing to share — v1 as `Assessment-React` `448f87f` (DEV 2026-08-26), v2 as
`assessment-react-v2` `078241a` + `17bfa86` (DEV + UAT 2026-08-26). In v2 the
`isMobileDevice()` helper lives in `src/lib/deviceTier.ts` rather than a new
module — `node --test`
resolves sibling `.ts` imports by real path with no extension, so a test-covered
lib file here has to stay import-free (`proctoringEvents.ts` documents the same
constraint). `watchVisibility` and the `fullscreenTransition` exit in
`src/app/assessment/take/page.tsx` both now check
`isMobileDevice()` before counting a `TAB_VIOLATION` on the visibility change —
but **not** on the fullscreen exit, which counts everywhere (`17bfa86`; a phone
reports a deliberate app switch as a fullscreen exit and nothing else, so
exempting it made switching away free). See
[mix-match-candidate-journey.md](mix-match-candidate-journey.md) for the table.

**Superseded 2026-10-05 (v2 DEV `4efe1d5`, UAT `2397e39`; PROD pending):** the
mobile visibility exemption is gone for the *warning*. A hidden page now spends a
warning on every device (previously only desktop + iPhone), because an Android
phone that was not in full screen could switch tabs/apps for free. An incoming
call therefore costs a warning too — candidates should use Do Not Disturb. The
*report* still records a phone's `tab_hidden` as `low` / 0.25. On desktop, a
`window_focus_lost` blur that stays away 300 ms (`FOCUS_LOST_SETTLE_MS`, focus
still gone, page still visible) also spends a warning — Alt+Tab, clicking a
second monitor or a side-by-side app; phones are exempt from this one (the
notification shade blurs without leaving). All three signals go through one
`spendWarning()` in `take/page.tsx`, deduplicated **per interruption, not by
time** (v2 DEV `d4bba89` / UAT `062281d`, 2026-10-05): `createInterruptionCounter`
(`proctoringEvents.ts`) lets the first signal spend the warning and open the
interruption; every later signal (hidden, fullscreen exit, settled blur) is
absorbed until the candidate clicks **Return to assessment** on the warning
dialog, which covers the exam. So a phone app switch (hidden + fullscreen exit)
or Alt+Tab (blur + fullscreen exit) costs one warning, not two. The first cut
used a 1.5 s window (`VIOLATION_DEDUP_MS`, removed): phones suspend JS while
hidden and deliver `fullscreenchange` seconds later on return, so one app switch
spent two warnings (two switches → auto-submit), and two quick separate
interruptions were merged. Modal copy: "Leaving the assessment tab, switching to
another window, app or screen, or exiting full-screen mode is recorded."

One structural advantage when you do port: v1 repeats the violation logic once
per assessment type (Aptitude, Communication, Hinglish, Custom, Role-Based), so
a v1 fix is a five-file edit. v2 runs every type through one `take/page.tsx`, so
it is one.

A second worked example, and one where **v1 is still unfixed**: AI-interview
narration playing out of the phone's **earpiece** instead of the loudspeaker,
with the volume keys moving call volume rather than media volume. WebKit puts
the page into a play-and-record audio session as soon as the mic opens, and the
AI Interview holds the mic open for the whole session. Fixed in v2 only
(2026-09-02) by `preferLoudspeakerRoute()` in `src/lib/ttsPlayback.ts`, asserted
at the Begin gesture, the `getUserMedia` grant and every `startSttStream()`.
v1's `AIInterview/ttsAudio.js` has the same defect and single-assessment invites
still land there. Full write-up in
[ios-device-support.md](ios-device-support.md).

A third, running the other way — **v2 was the one missing a whole feature, and
silently.** v1 records the entire AI interview and pushes it to storage every
20s; v2 recorded the candidate per turn, used the blob for batch STT and
delivery telemetry, and dropped it. Nothing reached storage, so the admin
report's Audio button was empty for **every** interview v2 served: 0 of 16 PROD
sessions between 2026-08-24 and 2026-09-04, against 13 of 17 for the v1 route
over the same window. Nobody noticed for two weeks, because a v2 interview still
transcribes, scores and reports perfectly — audio is completely decoupled from
all of that. **The lesson for any port: a v2 screen looking and behaving right
is not evidence that everything the v1 screen wrote is still being written.**
Ported 2026-09-04 (`sessionRecorder.ts`, `sessionAudio.ts`, `uploadQueue.ts`);
full write-up in [ai-interview.md](ai-interview.md).

## Deploying

**DEV** — there is **no CI on this repo** (no `.github/workflows`, verified
2026-09-02), but the DEV box does carry this app in `auto_deploy.sh` as **menu
id 26**, and that is the path to use:

```bash
cd ~ && ./auto_deploy.sh candidate-assessment-journey-v2 Development
```

It copies `.env.dev` (or `.env.local`, which is what actually exists) to
`.env.prod` for the build, and — unlike a hand-rolled rebuild — **retains the
outgoing build's `/_next/static` chunks** and merges them into the new container,
so candidates whose tab loaded before the deploy do not hit a `ChunkLoadError`
mid-assessment. Note it begins with `git stash`: **uncommitted work in that
shared checkout is stashed, not built.** Commit before deploying.

The equivalent by hand, same Docker shape as UAT:

```bash
cd ~/frontend/assessment-react-v2
git pull origin Development
docker build --no-cache -t candidate-assessment-journey-v2:frontend .
docker stop candidate-assessment-journey-v2 && docker rm candidate-assessment-journey-v2
docker run -d --name candidate-assessment-journey-v2 --restart unless-stopped \
  -p 127.0.0.1:3015:3000 --env-file .env.prod candidate-assessment-journey-v2:frontend
```

Recreate rather than `restart`: the image is rebuilt, so the running container
must be replaced to pick it up. Keep `--restart unless-stopped` and
`--env-file .env.prod` — the server-only vars (`STD_API_URL`, `AUTH_API_URL`,
`FASTAPI_URL`) are read at **runtime** from the container, so a container
started without them comes up and then 500s on the API routes.

The DEV host is **`assessment.dev.pluginlive.com`**, not `dev.pluginlive.com` —
the latter 404s on this path and looks exactly like a failed deploy.

**UAT**
```bash
ssh ubuntu@uat.pluginlive.com
./auto_deploy.sh candidate-assessment-journey-v2 UAT     # menu id 22, type nextjs-docker
```

The build **must** run on the target box. `next build` inlines every
`NEXT_PUBLIC_*` into the client bundle, so a DEV-built image sends UAT
candidates to DEV APIs. The `nextjs-docker` deploy branch greps the built image
for `dev.pluginlive.com` and **fails the deploy** rather than serving it.

`NEXT_PUBLIC_DEMO_MODE` must stay absent outside DEV — it is what opens the
invite-less demo journey with the fixed OTP `123456`. See
[mix-match-candidate-journey.md](mix-match-candidate-journey.md).

`NEXT_PUBLIC_COPY_PROTECTION` is the copy/paste kill-switch and is **default-on**
— see *Copy protection* below. UAT sets it to `true` explicitly; leaving it
absent is also protected.

## Copy protection — one flag, default on (DEV + UAT 2026-09-02, PROD pending)

Copy, cut, paste, text selection and the right-click menu are suppressed across
the **whole exam screen**, for every assessment type.

This took two passes, and the first one was wrong in an instructive way. It
originally applied to `assessment.type === "Aptitude"` only. Widening it to all
types still left the guard bound to the **question panel**, which missed the two
places the text was actually reachable:

- **AI Interview** renders the prompt and a live transcript from
  `AIInterviewPanel.tsx`, a sibling of `QuestionPanel.tsx` — no guard at all.
- **The Communication read-aloud passage** (`.reading-passage.is-visible`, in
  `RecordingAnswer.tsx`) sets `user-select:text` **on the element itself**. An
  element rule beats a value inherited from an ancestor regardless of source
  order, so the wrapper's `user-select:none` never reached it and the one block
  of prose worth copying stayed selectable. This was reported from UAT.

The guard is therefore bound **once on the exam wrapper**, not per panel:

- `src/lib/copyProtection.ts` — the flag, the shared handler, and the
  `COPY_PROTECTION_CLASS` / `copyProtectionHandlers` exports.
- `src/app/assessment/take/page.tsx` — the only binding site:
  ``<div className={`exam-wrap${COPY_PROTECTION_CLASS}`} {...copyProtectionHandlers}>``.
  The question panel, the AI Interview, the section rail and the assessment
  track all render inside it.
- `src/app/_components/exam.css` — `.is-copy-protected` sets `user-select:none`
  + `-webkit-touch-callout:none` (the latter is what kills the mobile
  long-press "Search Google" menu), and
  `.is-copy-protected .reading-passage.is-visible` (0,3,0) outranks the
  passage's own rule (0,2,0).

**Do not re-add a panel-local guard.** A second, narrower copy is what let the
AI Interview drift out of step; the test suite asserts `QuestionPanel.tsx`
contains no `onCopy` / `is-copy-protected` of its own.

### The polarity is the safety property — do not invert it

```js
export const COPY_PROTECTION_ENABLED = process.env.NEXT_PUBLIC_COPY_PROTECTION !== "false";
```

**Only the literal string `false` turns it off.** An env file that never
mentions the var ships a *protected* bundle, so a new environment cannot go live
unprotected by omission.

This matters more than it looks. `NEXT_PUBLIC_*` is inlined by `next build`
**only when the var is set at build time**. When it is absent — as on DEV — Next
cannot inline it and leaves a **runtime lookup** in the chunk:

```js
ew = "false" !== e.i(47167).default.env.NEXT_PUBLIC_COPY_PROTECTION   // DEV, var absent
```

That expression evaluates against `undefined` at runtime, and `"false" !== undefined`
is `true` — so protection stays **on**. Written the other way round
(`=== "true"`), the same un-inlined lookup would evaluate to `false` and every
environment that forgot the var would silently serve an **unprotected** exam.
This is the same `process.env` non-inlining trap that has produced blank screens
and DEV-URL leaks in these webpack/Next bundles; the polarity is what defuses it.

When the var **is** set, it inlines and the ternary folds away entirely:

| Env file | Built chunk | Result |
|---|---|---|
| var absent (DEV) | runtime lookup, `"false" !== undefined` | protected |
| `=true` (UAT) | `className:"exam-wrap is-copy-protected"`, handlers unconditional | protected |
| `=false` | whole block dead-code-eliminated, handlers `void 0` | **not** protected |

Set `NEXT_PUBLIC_COPY_PROTECTION=false` in the target box's env file and rebuild
**there** to allow free copy/paste for a test run. It is build-time, not a
runtime switch — changing the container's env and restarting does nothing.

### What is deliberately still copyable

- **The code editor.** CodeMirror owns its own copy/cut/paste — external paste is
  already blocked by `src/lib/pasteGuard.ts`, which admits only text the
  candidate themselves copied. The panel handler therefore steps aside for it:
  `if (event.target.closest?.(".cm-editor")) return;`. Without that, a coding
  question becomes unanswerable-by-editing.
- **Answer surfaces.** `textarea`, `input` and `.cm-editor` re-declare
  `user-select:text` under the exam-wide `user-select:none`, or the candidate
  cannot caret-drag or select their own typing. Note the handler still blocks
  copy/cut/**paste** inside them — selection is for editing, not for pasting a
  prepared answer in.

### Covered

Everything inside `.exam-wrap`: the question panel, the **AI Interview** prompt
and transcript, the section rail and the assessment track. The only portalled
nodes are `ExamMenu`'s support and end dialogs (`createPortal` to
`document.body`), which carry no question text. The support dialog sends a real
message (email + #platform-activity) — see [support-queries.md](support-queries.md).

### Verifying it, not assuming it

Grep the **running container**, and beware the DEV box's retained chunks — the
DEV deploy deliberately merges the *previous* build's `/_next/static` files
forward so tabs opened mid-assessment do not hit a `ChunkLoadError`. Old and new
chunks coexist, so the first match you grep may be the pre-deploy code:

```bash
docker exec candidate-assessment-journey-v2 sh -c \
  "grep -rhoE '\(\"section\",\{className:\"card qpanel.{0,120}' /app/.next/static/chunks/*.js"
```

Protected UAT/PROD output has `exam-wrap is-copy-protected` followed by the
spread handler object, e.g. `e1={onCopy:e0,onCut:e0,onPaste:e0,onContextMenu:e0}`.

Selection is a **computed-style** question, not a grep one — a specificity fight
does not show up in the source. Pull the built CSS out of the container and
check it in a real engine:

```js
// chromium via playwright-core, against a stub of the exam DOM
getComputedStyle(document.getElementById('passage')).userSelect   // must be "none"
getComputedStyle(document.getElementById('answerbox')).userSelect // must be "text"
```

Run the same page without `is-copy-protected` as a control — the passage should
come back as `text`, or the harness is not proving anything.

## Analytics — PostHog in v2 (DEV + UAT 2026-08-31, PROD pending)

v2 shipped with **no analytics at all** until `4e9fe59`. v1's configuration and
event catalogue are now ported character for character, so both candidate
journeys land in **one funnel** and the existing insights keep working:

| Piece | v1 | v2 |
|---|---|---|
| Init + identify | `src/utils/posthog.js` | `src/lib/posthog.ts` |
| Event catalogue (36 events) | `src/utils/assessmentEvents.js` | `src/lib/assessmentEvents.ts` |
| Init call site | mount effect in `src/App.js` | `src/app/_components/PostHogInit.tsx`, mounted in the root `layout.tsx` |
| Passive view/section events | scattered per assessment type | `src/app/_components/useExamAnalytics.ts` |

Init config is **identical** to v1 (`capture_pageview: false`, `autocapture:
false`, `capture_heatmaps: false`, `capture_performance: false`,
`capture_exceptions: true`, `maskAllInputs: true`,
`session_recording.sampleRate: 0.3`) — see the v1 write-up in
[otp-invite.md](otp-invite.md) for why the funnel is built from explicit
`invite_*` / `assessment_*` events rather than `$pageview`.

### Replay sampling by assignment owner (UAT 2026-09-21)

Production samples institute session replays at `0.3`. Corporate assessment
sessions override that sampling decision with
`posthog.startSessionRecording(true)`, so every corporate sitting is requested
for replay once the authoritative summary identifies its owner. The
`isCorporate` value is stored with the scoped assessment session and the root
`PostHogInit` reapplies the override after a refresh or direct resume on
`/assessment/start` or `/assessment/take`. The marker is removed by the normal
assessment-session cleanup after submission.

DEV and UAT remain replay-disabled. UAT was enabled temporarily on 2026-09-21
to exercise the institute-sampled / corporate-forced policy, then disabled
again after five corporate sessions produced five recordings. This is an
application-side guarantee: ad blockers, disabled JavaScript, network loss,
browser termination, or a server-side PostHog recording policy can still
prevent delivery.

**Init is on mount, never gated on knowing the candidate.** This is the v1 bug
(fixed 2026-07-31) that made the entire OTP invite journey invisible for months.
v2 is invite-first, so the same mistake would cost more here.

### The event names are a contract — including the misspellings

`after_voilation`, `voilation_type`, `assessment_practice_session_dropedoff`,
`assessment_droppedoff`, `assessment_diagnosis_droppedoff` are carried over
**deliberately**. The existing insights are keyed on them; correcting them in
one app silently splits every chart in two. They change in a single migration
across both apps, or not at all. `src/lib/assessmentEvents.test.ts` pins the
full catalogue and fails the build if a name drifts.

The **diagnosis and practice events ship unwired** — v2 has no placement-prep
surface yet. The catalogue stays whole so those screens need no second migration
of event names when they land.

### Three deliberate departures from v1 (emitted property names unchanged)

- **The session spine is read, not threaded.** v1 passes
  `assessmentAssignId / assessmentType / isCorporate / entityName` down as four
  positional arguments through every component, which is why so many v1 events
  carry `undefined`. v2 reads them once from the tab's session
  (`INVITE_SESSION_KEYS`). **Invite events deliberately opt out** — they fire
  before a session exists, and on a shared browser the only thing
  `sessionStorage` could offer them is the *previous* candidate's assignment.
  The test asserts every `invite_*` event bypasses the spine helper.
- **`answer_value` reports prose by shape.** Choices go through exactly as v1
  sends them; `text` / `email` / `code` report `{ kind, length }` instead of the
  candidate's essay or source file, which is neither wanted nor readable in
  analytics and is already held properly by `student-node`.
- **Right-click is reported, not blocked.** v1 suppresses the context menu; in
  v2 `assessment_right_click` is a listener only.

### The DEV/UAT token split — the trap

There are **two PostHog projects**, and v2's `.env.uat` must not inherit DEV's:

| Env | Token | Project |
|---|---|---|
| DEV | `phc_YgAbqn…` | dev project |
| **UAT / PROD** | **`phc_y6PmDwg…`** | **"Assessment" (241173)** — what v1 `assessmentreact` and the other UAT frontends use |

The first UAT build of v2 went out carrying the **DEV** token, which sends UAT
candidate traffic into the dev project and defeats the whole point of the port.
Corrected the same day. `NEXT_PUBLIC_ENVIRONMENT` (`dev` / `uat`) is registered
as a super-property on every event and is what keeps the environments separable
inside the one project — set it, or every UAT row is indistinguishable from
production.

Confirm what a built image actually carries before trusting a deploy:

```bash
docker exec candidate-assessment-journey-v2 sh -c \
  'grep -rhao "phc_[A-Za-z0-9]\{20,\}" /app/.next/static | sort -u;
   grep -rho "environment:.[a-z]*." /app/.next/static | sort -u'
```

`.env*` is **gitignored**, so these three vars live only on the box. A new
environment starts with PostHog silently disabled: `initPostHog` warns
`PostHog API key or host is not provided` and captures nothing. That is
deliberate — there is **no fallback key or host**, because a wrong default would
post one environment's candidate telemetry into another's project.

### Verifying it end-to-end (headless will lie to you)

posthog-js `isLikelyBot()` suppresses **every** `capture()` under a plain
headless browser while `init()` still runs normally — so the assets load, the
config request fires, and no `/e/` POST is ever made. That looks exactly like a
broken analytics deploy and is not; see the gotcha in
[otp-invite.md](otp-invite.md). Launch with
`--disable-blink-features=AutomationControlled`, a real desktop `userAgent`, and
an init script setting `navigator.webdriver` to `undefined`. Ingest payloads are
gzipped, so `gunzipSync` the request buffer to read event names.

Verified on UAT 2026-08-31 by opening the app with a bogus `inviteToken`:
`$opt_in`, `PostHog initialized` and **`invite_link_invalid`** (props
`reason: "Invalid invite link."`, `environment: "uat"`) all POSTed to `/e/`.

## Exam header and Behavioural layout — DEV + UAT 2026-09-30, PROD pending

All in `src/app/assessment/take/page.tsx` + `src/app/_components/exam.css`
(Behavioural card: `QuestionPanel.tsx`). Frontend only — no API or payload change.

- **Header progress, every type (web):** module name, progress bar and answered
  count sit centered in the top bar (test name left); the module row under the
  header is gone. Phones keep the module drawer.
- **Mix & Match (web):** the header lists every module in the old module-row
  style — active one highlighted with its count, the rest locked. Blocks are
  58–92px wide; the test name hides between 641 and 1000px.
- **Behavioural:**
  - No question palette anywhere (desktop rail and mobile drawer legend removed) —
    it is a straight run with no going back.
  - Question card top-aligned like other types, no breadcrumb.
  - The last answer submits straight away: no Finish button, no confirmation,
    "Submitting your assessment…" held ≥ 600 ms (`HAND_IN_BEAT_MS`), then the
    completion screen. It calls the same `finish()` → `submitPart` as before;
    only a failed submit opens the final-submit dialog (the retry path).
  - Shown as **"Behavioural"** to candidates (`mixMatch.ts` renames the title,
    `examShapes.ts` the section). The API type/title value stays **"Behaviour"** —
    it is the student-node contract, and every code branch keys on `type`, never
    the display title. The submitted payload (`choicePayload`) is question id →
    option text, so the rename never reaches the backend.
- Commits: `fd7f955`, `68edb3e`, `5ef3778`, `6b62f9f`. UAT merge `8173bb1` promotes
  Development **only up to `54bedf0`** (PR #9). `7cdb3f7` (Help & support
  message) followed separately on 2026-09-30 as UAT `95c7290`, after admin-node
  `/support/query` reached UAT — see [support-queries.md](support-queries.md).
- **Known stale test:** `ModuleFinishDialog.test.ts` "offers review only for
  non-linear, non-timeout modules" regex-matches the `onCancel` condition that
  `68edb3e` extended with `type !== "Behaviour"`; it fails on Development and UAT
  until the regex is updated. Behaviour is intended.

## Next guard and irreversible-skip confirm — DEV + UAT 2026-12-08, PROD pending

**Why:** PROD 2026-12-08, BugleRock Capital Role Based (assignment `4008ffc4…`, support query `f5169c7e…`). The
candidate answered MCQ 1–8, then landed on Subjective with MCQ 9–20 never answered (no `student_answers` row) —
no timer, violation or auto-submit involved. Role Based is one-way (`freeNavigation: false`, no Previous, palette
can't go back) and allowed blanks, and Next had no repeat guard, so a double tap or a held Enter/Space on the
focused Next button walked through a dozen questions in about a second.

| Rule | Where |
|---|---|
| **Every type:** one Next per 600 ms (leading edge — the first press moves at once, the burst after it is dropped) | `src/lib/nextTapGuard.ts` (`createTapGuard`), applied in `take/page.tsx` `onNext` |
| **One-way modules that allow blanks (today: Role Based only):** Next on an unanswered question opens **"Skip this question?"** — *Answer it* / *Skip question*; Escape or scrim cancels. Focus lands on the dialog, not a button, so a held key can't confirm it | `isIrreversibleSkip` in `src/app/_mock/exam.ts`; `src/app/_components/exam/SkipConfirmDialog.tsx` |

Not affected: Aptitude/Custom (free navigation, the candidate can come back), Communication/Behaviour (Next is
already disabled until answered), AI Interview (no Next). Video questions still can't be skipped before recording
starts (existing `recordingIncomplete` gate). Skipping stays allowed on Role Based — it is confirmed, not blocked.

Commits: DEV `b653d51` (Development) · UAT `cfbe242` (cherry-pick onto `UAT`; context conflict only — UAT lacks the
mobile reload notice). Tests: `src/lib/nextTapGuard.test.ts`, `src/app/_mock/exam.test.ts` (last two tests).

## Still v1's job

Nothing in this doc moves the **backend**. Both apps talk to the same
`student-node` / `admin-node` APIs; v2 added Route Handlers that reshape
existing responses, it did not fork the API. Scoring, progression, reports and
proctoring processing are unchanged and live where they always did — see
[README.md](README.md).

## Direct audio/video upload — DEV + UAT 2026-09-22; PROD pending

`uploadQueue.ts` now requests a signed Oracle upload URL from student-node for ordinary
recordings, uploads the browser blob directly to Object Storage, then confirms completion.
This removes the student-node proxy leg and its full-file memory buffering. The queue does not
consider a take landed until confirmation succeeds. **Since 2026-10-29 the final submit no longer
waits for uploads** (it used to wait up to 10 min): it registers each queued take (`init`) and
submits; uploads run 3 at a time and finish on the completion screen. The submit also freezes the
paper and stops proctoring — see [submission-pipeline.md](submission-pipeline.md).

The server creates the pending answer before returning the URL, so scoring can distinguish an
upload in flight from a skipped response. If initialization fails for a non-authentication
reason, v2 automatically retries through the existing multipart path; 401/403 responses stay
on the authentication recovery path. See [assignment-calculation-queue.md](assignment-calculation-queue.md)
for the server-side settlement barrier, late-arrival recalculation, and progression behavior.

## Microphone readiness — DEV and UAT, updated 2026-09-17

`DeviceCheckDialog` does not treat browser permission as proof that recorded answers will be usable. It first rejects a microphone track that is browser-reported muted, disabled or ended, observes later mute/disconnection events, and rechecks readiness when the candidate presses Begin.

When biometric verification is enabled, the shared v2 preflight asks the candidate to say any few words (the UI suggests **“Hello, hello, hello”**). Recording starts **immediately** (no lead-in pause) in the same preferred browser containers as assessment answers (WebM/Opus on desktop, MP4/AAC on WebKit). The clip is **at least 3 s** (`VOICE_SAMPLE_MIN_MS`); after that it stops ~600 ms after the candidate goes quiet, with a 6 s hard cap (`VOICE_SAMPLE_MAX_MS`) — `createSpeechEndDetector` in `src/lib/voicePhrase.ts` (time-domain RMS ≥ 0.02 = speech; needs ≥150 ms of speech before it can end, so a click can’t cut it off). The clip goes in parallel to `/proctoring/detect-audio` (base64, via `/api/assessment/verify/audio`) and to the `/api/assessment/ai-interview/stt` batch proxy. **Pass = detect-audio hears a voice AND the transcript has any recognized alphanumeric word** — the same rule as PROD. Typical pass ≈ 4.5 s (3 s clip + ~1.5 s checks). If either service is unreachable the row says the speech check is unavailable and passes on the live-track result rather than locking candidates out. History: PROD (`release-v1.39-hotfix-14`) still records a fixed 6 s after a 1.2 s lead (≈ 9 s). `35cb69a` (2026-09-24) briefly dropped detect-audio and the minimum; `d762cd4` (2026-09-25, DEV+UAT) set the current 3 s-minimum rule after a probe showed detect-audio verifies a 3 s clip exactly as it does a 6 s one. Gotcha: the fixed RMS threshold means a noisy room never reads as silence, so the clip runs to the 6 s cap. **Gotcha (fixed `ead145b`, 2026-09-25): ElevenLabs Scribe (STT primary on DEV+UAT since 2026-09-25) returns audio-event tags for non-speech — `[pause]`, `[static]`, `[ticking sound]`, `[outro jingle]` — instead of `""`, so a silent candidate in a noisy room passed the any-letter check. `hasRecognizedSpeech` now strips `[...]`/`(...)` tags before looking for a word.** Also note `detect-audio`'s `audio_detected` is a level check only (and it even rates fan hum/clicks as `is_human_voice`), so STT is the only real speech gate; a loud background conversation can still pass.

Because this is the common candidate-v2 device dialog, the check protects Communication Paragraph Reading and Video Response as well as other biometric-enabled assessment flows that record candidate audio. It proves that the browser can create a decodable assessment-format clip and that STT can recover words; it is not merely a volume meter. Assessments with biometric verification disabled retain the permission/live-track check only. College biometric verification policy is unchanged.

Current free-form microphone-readiness revisions: DEV `5229aee`, UAT `b545650`. Both builds ran in their own environment through `auto_deploy.sh`; the UAT bundle contained no DEV hostnames and a headless UAT invite-error load returned HTTP 200 with no page errors. No production rollout.
