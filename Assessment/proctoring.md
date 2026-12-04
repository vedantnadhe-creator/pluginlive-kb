# Report-Only Proctoring

Behavioural / integrity proctoring that runs **silently during an assessment** and produces an **after-the-fact integrity report** for human review. It never interrupts, warns, or auto-submits the candidate — that existing in-exam flow (tab-switch / fullscreen warnings → auto-submit at `MAX_TAB_SWITCH_WARNINGS`) is unchanged. Proctoring here only *collects signals* and *computes a report*.

> **Nothing is recorded or counted once the final submission starts (DEV + UAT, 2026-10-29):** Esc,
> closing or switching the tab on "Submitting…" is not a violation; events, snapshots, gaze and
> environment watchers stop. See [submission-pipeline.md](submission-pipeline.md).
>
> **Candidate enforcement (DEV + UAT, 2026-08-27):** auto-submit now occurs on the fourth counted violation, with a blocking five-second acknowledgement modal before submission. See [Auto-submit on the Fourth Proctoring Violation](fourth-violation-auto-submit.md). This does not change report-only signal collection. PROD is pending.

**Live on:** DEV + UAT. PROD pending.
**Enabled for assessment types:** Aptitude, AI Interview, Communication, Role_Based, Custom_Assessment, Behavior (the `PROCTORED_TYPES` set in `student-node/app/models/ProctoringReport.js`, mirrored in `app/queues/proctoringWorker.js` — **both lists must change together**: the submit path finalizes through the worker, so a type missing from the worker list never gets a report even if `ProctoringReport.js` allows it). Other types are short-circuited. Behavior was added 2026-10-13 (DEV + UAT, PROD pending; student-node DEV `4f171ec3`+`9770992e`, UAT `8bf4ce2e`+`83536ca9`): snapshots and events were captured but no `proctoring_reports` row was ever written, so the corporate v2 roster's Proctoring column showed "—" and the drawer said "No integrity report was generated". All 8 completed UAT Behavior attempts (4 corporate + 4 institute — institute rows have `assessment_institute_map_id`, so filter by type via `assessment_sets`, not the corporate map) were backfilled by running `finalizeProctoringReport(id)` in the container; DEV had none to backfill. Note: `reconcileCompletedProctoring` (Assessment.js) is not scheduled anywhere, so older attempts never self-heal — re-run finalization by hand (or `POST /students/assessments/:id/proctoring-report/finalize`). Behavior is NOT in `scoreRelease.js`'s list, so its scores are never held for proctoring. Custom was added 2026-10-06 (DEV + UAT, PROD pending): its candidates always uploaded snapshots, but no `proctoring_reports` row was ever written, so the corporate roster column, drawer and Excel export showed a blank Proctoring status. Custom attempts submitted before that deploy still have no report until finalization is re-run for them (`finalizeProctoringReport(id)`).

## What it detects

Two cheat classes, because gaze alone only catches one:

| Cheat | Looks like | Caught by |
|---|---|---|
| **Second device** (phone beside laptop) | Eyes/head leave the screen plane (down/side) | Gaze + head-pitch tracking |
| **Same device** (another tab: ChatGPT/Google) | Eyes stay on screen | Interaction telemetry (tab-hidden) — gaze is blind to this |
| **Reading an answer aloud** (speaking/video) | Fast, even, disfluency-free speech | Deepgram WPM + filler analysis, confirmed by an LLM verification layer (see below) before it's flagged |

## Architecture

### Client collector — `assessment-react/src/utils/useProctoringCollector.js`
MediaPipe **FaceLandmarker** (loaded from CDN at runtime; `baseOptions.modelAssetPath` is **mandatory** — without it the landmarker throws and the collector silently no-ops) runs **on-device** on the existing hidden proctor `<video>`. No video leaves the browser for gaze — only derived, time-bounded **events** are batch-POSTed every 30s to `students/assessments/proctoring/events`.
- **Gaze + head pose**: horizontal/vertical iris ratio + **head pitch** (the dominant "looking down at a phone" signal) + yaw. Calibrated from the first 3s of detected-face time (a per-candidate baseline; "weak" if too few samples).
- **Event types**: `no_face`, `multi_face`, `spoof_suspected`, `calibration`, plus interaction/fusion types below.
- **Per-question read-from-device fusion** (`setActiveQuestion` / `recordAnswer`): counts read-glance cycles + off-screen dwell ratio + answer-right-after-glance, and emits `external_reference_suspected` only when **≥2 independent signals agree**. **Since DEV + UAT 2026-10-27 (PROD pending) a client hit alone no longer counts** — see "Gaze-only device reference is not reading" below. "Off-plane" (a glance away from the screen) is direction-agnostic — down, up, or either side all count, since a second device/notes can sit anywhere around the webcam, not just below it.
- **Tier-1 interaction signals** (tee'd from the page's existing handlers, not duplicated): `tab_hidden` (the same-device cheat), `fullscreen_exit`, `second_display` (`window.screen.isExtended`).
- **v2 candidate app (assessment-react-v2) records `window_focus_lost` on window `blur` (DEV + UAT 2026-09-18; PROD pending).** v2 recorded `tab_hidden` only on `visibilitychange`, which does not fire when the candidate switches to another window, another browser window/tab on a second monitor, or a split-screen app — a real tab switch during an AI Interview on UAT left no proctoring event at all. `src/lib/proctoringEvents.ts` `shouldRecordFocusLoss` gates it: ignored in the first 1 s after the module starts (the initial focus dance), 2 s cooldown between records, and not recorded when the page is already hidden (that is `tab_hidden`'s event). Severity `medium`, confidence 0.9. Since 2026-10-05 (v2 DEV `4efe1d5` / UAT `2397e39`, PROD pending) a desktop focus loss also spends an on-screen warning toward the 4th-violation auto-submit, and a phone tab/app switch does too, one warning per interruption until the candidate acknowledges it (DEV `d4bba89` / UAT `062281d`) — see `candidate-frontend-v2.md`. `useProctoring` also flushes and restarts its clock on every part change so events land on the part they happened in.
- **`tab_hidden` is `high` severity on every device (changed 2026-09-01, DEV+UAT; PROD pending).** Mobile app-switches used to be downgraded to `severity: 'low'`, `confidence: 0.25` via `isMobileInterruption` in aptitude / communication / role-based (AI Interview always used `high`), on the theory that a phone backgrounding the browser is often an incoming call or notification. That also made switching to WhatsApp mid-assessment a near-invisible `low` event that never drove the integrity band or the end-of-report event table. All four modules now record `severity: 'high'`, `confidence: 1`. `isMobileInterruption` is still used for the *other* mobile-specific behaviour (aptitude returns early instead of counting an in-exam tab-switch warning, and the video-recording flush path), only the proctoring event severity changed.
- **Split-screen on a phone is still not reliably caught.** Direct `split_screen` detection compares `outerWidth/outerHeight` against `screen.availWidth/availHeight`; on Android split-screen the browser commonly reports the *reduced* app area as the available screen, so the two match and nothing fires. Chatting in a split-screen WhatsApp may surface as `window_focus_lost` (OS/browser dependent) or, if the browser actually backgrounds, as `tab_hidden` — which is why `tab_hidden` was raised to `high`. Desktop split-screen/occlusion (`split_screen`, `window_occluded`, `window_focus_lost`) works as designed.
- **v2 candidate app (assessment-react-v2) now runs the full gaze + environment collector (DEV + UAT 2026-09-30; PROD pending).** From ~2026-09-03 (v2 go-live) until this date v2 emitted only `tab_hidden` / `fullscreen_exit` / `window_focus_lost`, so every gaze and window penalty below had no producer (last client gaze rows: DEV 07-28, UAT 08-18) and reports read clean. Port of `useProctoringCollector.js`: `src/lib/faceLandmarker.ts` (one shared MediaPipe loader, also used by `readingGaze.ts`), `proctoringGaze.ts` (pure `GazeTracker` + read-glance fusion), `proctoringCollector.ts` (10 fps on the hidden proctor video), `proctoringEnvironment.ts` (`split_screen` — only evaluated when not fullscreen, `window_occluded` — rAF paint gap ≥2.5 s while visible, only when the watchdog timer itself ran on time (a long task / GC / sleep-resume stalls both and is ignored) and the window does not hold focus, `second_display` — `screen.isExtended`, checked once at start). Emits client `no_face`, `eye_contact_lost`, `gaze_below_screen`, `gaze_off_side`, `head_turned`, `calibration`, `external_reference_suspected` on **every** proctored type (v1 had gaze off for typed types). The client never emits `multi_face` (server CV only). A high-severity suspicion densifies snapshots to every 3 s for 30 s. Environment watchers run even if the camera or MediaPipe fails. Commits: v2 DEV `c86ff4d` / UAT `403feb7`. Follow-up DEV `d30d96a` / UAT `9acbf6b`: every consumer calls `getFaceDetector()`, which owns a strictly increasing MediaPipe timestamp and reuses a same-frame result per video — before it, the collector and AI Interview reading-gaze passed the same rAF timestamp to one VIDEO-mode instance, the second call threw (swallowed) and reading-gaze could return no evidence.
- **Screenshot guard — `screenshot_attempt` (v2, DEV + UAT 2026-09-30; PROD pending).** `src/lib/screenshotGuard.ts`, attached by the take page while the attempt is open. On PrintScreen, Cmd+Shift+3/4/5/6 (Mac only), Win+Shift+S (non-Mac only — Cmd+Shift+S is Save As on a Mac) or Ctrl/Cmd+P, matched on the physical key `code` since Shift turns `key` into the glyph, it silently blanks `.exam-wrap` for 2 s (`html.is-screen-shielded`; no message is shown), wipes the clipboard after PrintScreen, prevents the print dialog and records a high-severity `screenshot_attempt` (deduped within 1 s). **Focus loss does not blank the paper or count as a screenshot** (DEV `d084177` / UAT `5d0b3b6`, 2026-10-21; PROD pending): the old blur shield + "Screenshots are not allowed during the assessment." overlay fired on every tab switch, permission prompt, OS notification and app backgrounding and could stick on screen. Focus loss is still recorded separately as `window_focus_lost` / `tab_hidden`. Consequence: a snipping tool opened without a key the browser sees (tray icon, OS-swallowed Win+Shift+S) is not blanked and only shows up as `window_focus_lost`. `@media print` hides the paper. **Limits:** an OS screenshot cannot actually be blocked from a web page; macOS usually swallows Cmd+Shift+3/4 before the browser sees it and they do not blur the window; a phone photo of the screen is only visible to the snapshot phone detector. Commits: v2 DEV `339da6a` + `d30d96a` / UAT `a2db0ac` + `9acbf6b`.
- **Adaptive snapshot burst**: on a high-signal suspicion the page densifies server CV snapshots (e.g. 20s→5s / 13s→4s) to try to catch the device on camera.
- **The snapshot loop needs only `assessment_assigned_id`.** Each assessment screen's proctoring-setup `useEffect` resolves `(assessmentAssignedId, studentId)` and then calls `setupProctoringInterval()`. `studentId` is **optional** — `student-node uploadImage` ignores it and derives identity from `assessment_assigned_id → primary_email` — so the effect must gate on `assessmentAssignedId` alone, or OTP-invite candidates (no portal login, no redux `studentData`) get no snapshots at all (see Gotchas).

### Server CV — `fastapi-ai-engine`
The periodic snapshot cron runs server-side CV (face count / multi-face / no-face, plus the phone verdict below) and emits `source:'server'` events.

**Phone verdict = central LLM task `pl/proctor-phone`, YOLO last (DEV + UAT 2026-11-13; PROD pending).** `/proctoring/detect-faces` sends the image to the gateway task `pl/proctor-phone` (`Proctoring/ImageProctoring/phone_decision.py`, `decide_phone`). The gateway answers `{"probability", "model"}` from **Gemini Decisions** (`gemini-decision-1`, low image resolution) and falls back to **OpenAI Decisions** (`gpt-6-luna`); see `Infrastructure/centralized-llm-routing.md` → *Decision tasks*. `phone_detected = probability >= 0.5`. **YOLO's own phone count is used only when the gateway gives no verdict** (gateway down, both providers failed, malformed answer, 35 s whole-request deadline). Each result now also carries `phone_probability` and `phone_source` (`gemini-decision-1`, `openai-decision-gpt-6-luna` or `yolo`); fastapi logs `action=proctor_phone_decision status=ok|fallback_yolo`. Only `phone_detected` is persisted (`proctoring_snapshots.phone_detected`); probability and source are in the fastapi log, not the DB.
- **Why:** YOLOv8n (COCO "cell phone", conf 0.5) reads headset boom mics, pens, calculators and hands at the face as phones. A Customer Support candidate on PROD got `review 20/100` from two "phones" that were her headset mic (report corrected by hand 2026-11-13). Blind test on 200 PROD snapshots (100 YOLO-flagged + 100 not, 26 real phones): YOLO caught 25/26 but **75 of its 100 flags were false**; Gemini Decisions caught 24/26 with 1 false flag (a white earphone remote at the mouth). Misses: a tiny phone charging on a wall, a plain phone back held at the edge. On the 28-image set through the live gateway: Gemini 7/7 with 0 false flags; the OpenAI fallback 6/7, 0 false flags.

**Face count = central LLM task `pl/proctor-faces`, RetinaFace last (DEV + UAT 2026-11-20; PROD pending).** In the same `/proctoring/detect-faces` call, `Proctoring/ImageProctoring/face_decision.py` (`decide_faces`) asks the gateway two yes/no questions per snapshot in parallel with the phone check: *is a human face visible* (counted even when partly cut off, turned, covered by a hand or dim) and *are two or more real people present* (photos, posters, paintings, mirrors and faces on a screen do not count). Chain: Gemini Decisions → OpenAI Decisions. The answer is folded into the existing `face_count` contract so student-node is unchanged: `p(face) < 0.2` → `0` (no face), else `p(2+ people) >= 0.3` → `max(2, RetinaFace count)`, else `1`. RetinaFace's own count is kept in the result as `retinaface_face_count` and is used **only** when either question gets no verdict (gateway down, both providers failed, bad answer, 35 s deadline); each result carries `face_present_probability`, `multi_person_probability`, `face_source`. fastapi logs `action=proctor_face_decision status=ok|fallback_retinaface`. Gemini's probabilities are compressed (an all-black frame still scores ≈0.11 "face visible"), hence the low cut-offs. Commits: fastapi Development `0f4a746` / UAT `cc88c85`.

**PROD v2 release 2026-12-04 (proctoring).** Released through `deploy/release/v2-release.sh` on pl-v2-runner (the GitHub workflow could not be dispatched from DEV: the token lacks Actions access): student-node(+worker) `v2-release-c86dc28f`, corporate-node(+worker) `6feb5333`, admin-node(+worker) `e2d4ff57`, fast-api `b1b8e145`, assessment-react-v2 `68368147` (infra `release-v2` 21ba7ce). PROD gateway: `litellm-files` ConfigMap `pl_decisions.py` = multi-question version (backup `pl-v2-setup/backups/litellm-files-20261204T165833Z.yaml`); PROD `pl/proctor-faces` = Gemini Decisions → OpenAI Decisions (`openai-decision-gpt-6-luna` registered on PROD 2026-12-04 17:4x UTC with the key copied from PROD's `gpt-6-luna` row inside the gateway pod; it had been missed when the decision tasks were set up on PROD 11-20, so PROD ran with no fallback until then). `pl/proctor-phone` is not registered on PROD (no longer called). Worker `PROCTORING_CONCURRENCY=10` (Vault `pl-v2-svc-student-node-worker` `.env`). Verified on PROD: one call per snapshot, local CV skipped, phone verdict from Gemini; the 2,363-job backlog from 12-03 drained to 0. **Gotcha:** assessment-react-v2 `v2-release` was behind PROD's `release-v1.43-hotfix-1` (6 live fixes); the first build `14d7c68c` dropped them and was rolled back within minutes; `release-v1.43-hotfix-1` was then merged into `v2-release`. Before releasing any v2 frontend, `git cherry origin/v2-release origin/<PROD release branch>` must show no `+` lines. Its Vault build-env `pl-v2-build-env-assessment-react-v2` was switched from `*.v2` to live hosts the same day.

**Local CV runs only as the fallback (DEV + UAT + PROD 2026-12-04).** `face_decision.judge_snapshot` awaits the phone and face decisions first. RetinaFace + YOLOv8n (~3 s of CPU per frame on `background_executor`) run **only when either decision returns no verdict**. Before this change they ran on every snapshot in parallel and their answer was then discarded. When both verdicts arrive, the result carries `local_cv: "skipped"`, `retinaface_face_count: null` and `phone_count: 0`. student-node reads none of these fields; it reads only `face_count` / `face_detected` / `phone_detected`. A multi-person verdict then stores `face_count = 2`, not RetinaFace's larger count. Tests: `tests/test_proctor_face_decision.py` (`test_local_cv_*`). Commits: fastapi Development `bd22167` / UAT `58e0e6c`.

**One gateway call per snapshot (DEV + UAT + PROD 2026-12-04).** `face_decision.decide_snapshot` asks the face, extra-person and phone questions in **one** `pl/proctor-faces` call: the system message is `{"questions": {"face": …, "multi": …, "phone": …}}` and the gateway answers `{"probabilities": {...}, "model": …}`. The gateway's decision provider (`~/litellm/pl_decisions.py` on each gateway host, not in git) supports this multi-question form for both Gemini Decisions and the OpenAI fallback; a missing answer fails the whole call (no partial verdict). The image is billed once: on the 204 labelled PROD frames, 48.7% fewer tokens with every verdict identical (max probability difference 0.038). Live cost about 664 tokens = **$0.000066 per snapshot** (was ~$0.000134 with three calls). `pl/proctor-phone` is no longer called. **Deploy order on a new env: update `pl_decisions.py` on that env's gateway first**, otherwise every snapshot falls back to local CV. Commits: fastapi Development `47d36c1` / UAT `9b665ef`. Capacity and cost plan: PRD `prds/PRD-proctoring-decision-cost-capacity.html` on the public docs bucket.

**A head bowed or turned away is not "no face" (DEV + UAT + PROD 2026-12-04).** When `p(face) < 0.2`, `decide_snapshot` asks one more `pl/proctor-faces` question (`HEAD_AWAY_QUESTION`): is the candidate's head in frame but looking down or away? `p >= 0.6` counts as present (`head_away_probability` in the result). On 169 "no face" PROD frames the 4 real looking-down/away frames scored 0.86-0.93 and every true absence (phone held over the face, camera at the ceiling, black/covered, empty seat) scored <= 0.25. Commits: fastapi Development `2dff35d` / UAT `b68fc28`.

**Looking down / away removed (DEV + UAT + PROD 2026-12-04).** `eye_contact_lost`, `gaze_off_side`, `gaze_below_screen` and `head_turned` ("Head turned away") are no longer accepted by `ingestEvents` and are ignored in stored rows (`REMOVED_GAZE_TYPES` in student-node `ProctoringReport.js`): no penalty, no timeline row, no PDF "Looked away / down" metric. Reports finalized earlier still carry the rows in their saved timeline; they are hidden at read time by student-node `getReport` + `_shapeIntegrityForPdf` (`withoutRemovedGaze`), corporate-node `mergeProctoringReports` and admin-node `ProctoringReportService`. **Saved scores are not recomputed** (old gaze penalties stay in old scores until re-finalized). The off-camera answer check (`OFF_CAMERA_TYPES`) now uses `no_face` only. Candidate apps still emit the events (dropped server-side); the v2 collector still computes gaze for the reading check's `down_glance_ms`. Commits: student-node Development `4d3c808b`, `8dab3c7f` / UAT `5c308a40`, `3c71915b`; corporate-node `b739d520` / UAT `f18a1605`; admin-node `4a92f5c` / UAT `ee5c8f1`.
- **Why / evidence:** 204 PROD snapshots from Meesho (AI Interview) and Knack (Aptitude, Communication, Role_Based), stratified (YOLO phone flags, RetinaFace 0 and 2+ faces, unflagged frames of phone-flagged attempts, random clean frames), labelled blind (12 no-face, 29 two-or-more people, 10 phones). RetinaFace: no-face precision **0.29** (29 false flags, 22 of them clear faces), 2+ faces precision **0.57** / recall **0.79** (posters, framed photos, murals, dolls counted as people; a second person only partly in frame missed). YOLO phone precision **0.18** (36 false flags, 18 of them headsets). Deployed DEV and UAT code on the same 204: no-face 12/12 with 1 borderline false flag, 2+ people 29/29 with 0, phone 10/10 with 0. The cut-offs were chosen on this same set, so treat them as a starting point. Kit: `~/proctor-decision-eval` on the DEV box (`tools/score_img.py`, `tools/dev_check.py` — a script run via `docker exec` must `load_dotenv("/app/.env")` or every gateway call silently falls back).
- **Cost:** Gemini ≈435 input tokens per question at $0.10/1M; three questions per snapshot ≈ $26/month at PROD's ≈197k snapshots/month.
- **Google's safety filter refuses ~1 in 200 frames** (a blurry skin close-up returned 400 "Prohibited Use"); the router then answers from OpenAI.
- **Gallery:** the corporate v2 candidate drawer marks phone frames. student-node `getProctoringSnapshots` returns `phoneDetected`; corporate-node `buildSnapshots` flags a frame when `faceCount !== 1` **or** `phoneDetected`, labelled e.g. `1 face · Phone`. Before this a single-face phone frame was unflagged, so "Phone detected: 2" had no visible image. Commits: fastapi DEV `2d7d2ec` / UAT `3148b8a`; student-node DEV `68ea3435` / UAT `8559bd9f`; corporate-node DEV `abd0b092` / UAT `676e11a4`. The admin timeline previously rendered a **"CV"** (then "Computer Vision") badge for these; that badge was removed entirely — the `source` field is still stored on events but no longer surfaced in the UI (only the timeline label + severity tag are shown). For the AI Interview, `routers/ai_interview.py` `stt-stream` surfaces Deepgram per-word timings (`speech` summary) so the client computes accurate WPM from real spoken duration.

### Read-aloud (speaking / video responses)
- **AI Interview in candidate v2 (DEV + UAT, 2026-09-09):** the browser keeps the original candidate-only `MediaRecorder` blob for every answer (normally WebM/Opus), records its delivery telemetry and a gaze summary for that question, and uploads the raw clip against the assignment + interaction ID. The mixed full-session recording is still retained for administrator playback. The raw clips are temporary evidence: student-node supplies them to the reading-analysis batch after the interview, then deletes them once verdicts are persisted. New attempts therefore avoid extracting/recompressing answer ranges from the mixed MP3; legacy attempts can still use that retained recording as a fallback.
- **AI Interview reading analysis is triggered by the session-audio upload *or* by the finalizer.** If the last upload landed before completion (the clock ran out, or the tab closed during "Submitting…"), the finalizer queues reading from the already-stored recording 60 s after completion. Before 2026-10-05 that case left the report missing forever. See `assignment-calculation-queue.md` → "Reading recovery" (DEV + UAT 2026-10-05; PROD pending).
- **AI Interview reading = decision model ONLY (DEV + UAT 2026-12-01, PROD 2026-12-04).** `/verify-reading-batch` no longer calls the `pl/reading-audio` judge. Each answer's own clip goes to `pl/proctor-reading` (Gemini Decisions) via `Proctoring/reading_decision.decide_answer`, with the **"cues"** question ("Can you hear the candidate reading words off a page or screen? Listen for: every phrase at the same even speed and melody, pauses at commas and full stops rather than where a speaker would stop to think, words sounded out or corrected mid-word, skipping or repeating a line, a flatter 'reading voice'. Fluency, formal wording, an accent or the language spoken do not count."). Rule:
  - **read** when `p_read ≥ 0.5`; **or** when `p_read ≥ 0.35` **and** ≥ 3 pauses in the answer audio have a downward glance within 400 ms ("eyes locked to pauses", signal `gaze_cadence_lock`). Gaze alone never flags.
  - Pauses: the clip is decoded with ffmpeg (16 kHz mono); 25 ms frames / 10 ms hop RMS, voiced threshold = 20th pct + 0.15 × (95th − 20th), voiced stretches ≥ 100 ms, a pause = ≥ 300 ms quiet after one (same rule as the DEV simulator). Glances come from the candidate app: `assessment-react-v2` `readingGaze` now sends `gaze_pattern.down_glance_ms` (ms from answer start of each move into "down", max 120; `src/lib/readingGlance.ts`).
  - Verdict fields: read → `confidence = p_read`, `signals_used` `["decision_model"(, "gaze_cadence_lock")]`, `outcome: "read"`; human → `confidence = 1 − p_read`, `outcome: "spontaneous"`; no gateway answer → `human`, `outcome: "uncertain"`, signal `decision_unavailable` (never flagged). fastapi logs `action=proctor_reading_decision_only … p_read gaze_hits glances`.
  - **student-node** (`ProctoringReport.isConfirmedReadVerdict`): a verdict whose `signals_used` contains `decision_model` counts as given; the 0.7 confidence bar is kept only for the older judges (otherwise every 0.35–0.7 decision read would be dropped).
  - `/verify-reading` (single answer, Communication/Role_Based — currently skipped) keeps the earlier judge → decision second-opinion flow (`SECOND_OPINION_QUESTION`).
  - **Why / evidence:** tuned on the DEV proctoring simulator (`dev.pluginlive.com/proctoring/`, decision-only + gaze route): a reviewer's own read (English) and spontaneous (Hindi) answers were all judged right on the final runs; the "cues" wording caught 10/38 judge-labelled reads at ≤ 2% false flags vs 6/38 for the previous wording (prompt study `~/proctor-decision-eval`). Lowering the plain cut-off to 0.4 instead would have false-flagged 18/113 not-reading PROD answers (11 regional-language), hence the gaze condition. Commits: fastapi Development `303edd8` / UAT `fa52e40`; student-node `3ea38500` / `74c56591`; assessment-react-v2 `df0aede` / `4c2298e`.
- **AI Interview reading analysis — audio-first, evidence-gated judge (DEV + UAT 2026-10-06 → replaced on DEV + UAT by the decision-only rule above on 2026-12-01; still what PROD runs):** `POST /proctoring/verify-reading-batch` orchestrates the completed interview; FastAPI judges each non-empty answer independently on its own candidate-only raw clip (`_judge_answer_audio` in `routers/proctoring.py`, prompt + gate in `Proctoring/reading_judge.py`, Gemini fast model with thinking on, temperature 0, up to three concurrent). No minimum word count; only empty turns are skipped.
  - **Why it changed:** PROD flagged ~14% of Meesho answers (47% of interviews had ≥1 read) by convicting on reused customer-support phrasing, monotone delivery and "no fillers" — mostly regional-language and short answers. The old 0.7 confidence cutoff filtered nothing (every read came back 0.75–1.0). The disfluency number is unusable as evidence (STT strips fillers; filler list is English-only).
  - **Inputs:** question, transcript (comprehension only — its punctuation/cleanliness is never evidence), raw audio, and an **expected-language list**: the answer's `questionMetadata.questionLanguage` first (sent by student-node as `question_language`), then the interview's other question languages, transcript scripts, then English. Code-switching is allowed; the model reports `spoken_languages` from the audio. No WPM/disfluency/pause telemetry and no other-answer excerpts are sent any more.
  - **Neutral cues (cannot flag, even combined):** flat pitch, steady/fast rhythm, robotic impression, sentence-boundary or long pauses, few fillers, formal/generic wording, trained customer-service phrases, repeated wording across questions.
  - **Only concrete, timestamped audio events can flag:** `passage_skip_repeat` (not stutters or repeating a list item), `lost_place_resume` (not a pause or a topic change after a pause), `text_decoding_correction` (not mispronunciation/accent/semantic self-correction), or `fed_words_repeated` for **prompting** (another voice feeds words the candidate repeats). Each event needs start/end seconds inside the clip, the words heard, an alternative explanation and `alternative_ruled_out: true`; otherwise the code gate downgrades the verdict to `uncertain`.
  - **Gaze** is consulted only after audio qualifies as read, cannot create or reverse a flag, and only adds `gaze_corroborates` to `signals_used`.
  - **Response contract unchanged:** `verdict` is still `read | human`. `read` and `prompted` → `verdict: "read"` (confidence = `p_read` / `p_prompted`, reasoning prefixed `read:` / `prompted:`, `signals_used` = event kinds); `spontaneous` and `uncertain` → `verdict: "human"` (confidence = 1 − p_read). New fields `outcome` (read/prompted/spontaneous/uncertain) and `spoken_languages` are persisted in `ai_evaluation.reading`. student-node still counts only `read` with confidence ≥ 0.7, so prompting shows as "Suspected reading".
  - **Decision-model second check on every "read" (DEV + UAT 2026-11-20; PROD pending).** After the judge (and the gaze review) returns `verdict: "read"`, `Proctoring/reading_decision.py` (`confirm_read_verdict`) sends the answer's own audio clip plus the interviewer's question to the gateway task `pl/proctor-reading` (Gemini Decisions, `gemini-decision-1`). `p_read < 0.5` → the answer becomes `verdict: "human"`, `confidence = 1 − p_read`, reasoning prefixed `cleared by decision model (…, p_read=…)`, signal `decision_cleared`; otherwise the flag stands with signal `decision_confirmed`. `outcome` keeps the judge's own value so reviewers can see both. No gateway answer (outage, unsupported audio format, bad reply) → the judge's verdict is unchanged; fastapi logs `action=proctor_reading_decision status=ok|unavailable|skipped`. There is **no fallback model**: OpenAI Decisions accepts only `input_text` / `input_image` / `input_json`. Wired into both `/verify-reading-batch` (AI Interview) and `/verify-reading` (single answer; dormant while Communication/Role_Based skip the reading check, see below). Commits: fastapi Development `d1b98f4` / UAT `bad8145`.
  - **Why / evidence:** on 126 Meesho PROD answers (64 judge "read": 15 English/Hinglish, 15 Hindi, 34 Telugu/Kannada/Tamil/Malayalam/Bengali; 62 judge "human") the decision model cleared 58 of 64 flags, including 31 of 34 regional-language flags, and flagged none of the 62 spontaneous answers. A reviewer listened to the 63 changed verdicts (`dev.pluginlive.com/reading-label/b2/changed.html`, basic auth) and agreed with the decision model. Deployed check: DEV cleared 58/64, UAT 56/64 (two answers sit at ≈0.5 and vary run to run). Its probabilities are compressed (max ≈0.72), so it is used only as a confirmation of the judge, never as a standalone detector.
  - **Evaluation (offline, PROD Meesho clips, no human labels — F1 not established):** reported false-positive candidates (Haseeb, Lipika, Palak, Nisha) 0/48 flagged (PROD 11); 116 PROD-flagged/regional/one-liner clips → 5 flags (2 read, 3 prompted). Harness and results in `~/reading-tune/` on the DEV box. `/verify-reading` (single answer, used by Communication/Role_Based) still runs the old prompt.
  - **Audio sources, per answer (DEV + UAT 2026-10-06 fix):** each answer's raw clip is downloaded on its own; an unavailable clip (no presigned URL, failed/blocked download) does not discard the others. Only answers still missing a clip are cut from the retained session audio, and only if their chapter offsets are usable (session audio is not downloaded otherwise). An answer with no usable audio returns `outcome: "uncertain"`, `verdict: "human"`, confidence 0.5, reasoning `uncertain: no usable answer audio`, with no model call — text alone never flags. The old multi-answer text-oriented batch prompt is **removed**. Every ffmpeg call (clip duration decode, session-audio cut) runs under a 60 s deadline (`FFMPEG_TIMEOUT_SEC`) and is killed and reaped on timeout or request cancellation.
  - **Deploy note:** fastapi DEV + UAT run this as a file overlay (rollback tags: pre-v3 `fastapi:api-pre-reading-v3` on DEV / `fastapi-ai-engine:api-pre-reading-v3` on UAT; pre-fix `…:api-pre-reading-v3-fix` on both); a full fastapi rebuild is blocked by unpinned torch. Commits: fastapi Development `6f0c74b` + fix `a07e9de` / UAT `387d1f7` + fix `a5827ec`; student-node Development `aed2eb57` / UAT `8c75edfd`.
- **Legacy AI Interview / suspicion events:** live delivery telemetry can still produce `reading_pace_suspected` (fast + clean) and `delayed_fluent_answer` (long pause then a fast polished answer = read-while-thinking), and the retained full-session audio is cut per answer when that answer's raw clip does not exist.
- **Communication / Role_Based** (batch STT): FastAPI already returns WPM (`speech_rate_analysis.words_per_minute`) / word + filler counts; `ProctoringReportService.emitReadingPaceFromWpm()` is called per question from `CommunicationCalculations.js` + `RoleBasedCalculations.js` and emits a server-source `reading_pace_suspected` when WPM is high and disfluency unnaturally low. `Role_Based`'s `rolespecific.py` originally only had a placeholder `estimated_wpm` (word_count / fixed 240s) that was never even returned, so this never fired for Role_Based — fixed to compute real WPM from Deepgram word timings (`words[-1].end - words[0].start`), same approach as Communication's `video_calculation.py`.

### LLM verification layer (second layer, before a "reading" flag is trusted)
The WPM/gaze heuristic alone false-positives on fast, articulate speakers who glance away to think — it's a *suspicion*, not a verdict. Every `reading_pace_suspected` / `delayed_fluent_answer` hit is passed through a second-layer LLM check before it counts toward the integrity score, appears in the timeline, or is shown as flagged next to a specific answer:
- **`POST /proctoring/verify-reading`** (`fastapi-ai-engine routers/proctoring.py`) takes the question, the transcribed answer, and the delivery telemetry (WPM, disfluency rate, spoken duration, silence-before-first-word) and judges `"read" | "human"` (binary since 2026-10-15; an off-schema model reply → 502, never a silent clearance) via Gemini (through the LiteLLM gateway, reusing `_gemini_json_background` from `ai_interview.py`). Defaults to NOT flagging when ambiguous — a wrong "read" verdict is the worse mistake.
- **`POST /proctoring/verify-reading-batch`** is the AI Interview completion path. "Batch" means one post-assessment orchestration request, not one multi-answer model judgement: each eligible answer receives an independent verdict from the evidence-gated judge described above (not the `/verify-reading` prompt), with concurrency capped at three. It accepts approved OCI object-storage URLs for the mixed recording and raw per-answer evidence.
- **`ProctoringReportService.verifyReadingConfirmation()`** (student-node `ProctoringReport.js`) calls that endpoint and writes the verdict onto the flagging event's `meta.confirmedReading` (+ `meta.llmVerdict`). Called from: `CommunicationCalculations.js` / `RoleBasedCalculations.js` right after `emitReadingPaceFromWpm` creates an event (awaited, so it lands before the post-scoring re-finalize); and `aiInterviewHandler.submitTurn` fire-and-forget when the client's `interview.js` sends `deliverySignals` (only populated when its own heuristic suspected the turn — the client also force-`flush()`s the collector first so the event is already ingested before the server looks it up, since the collector otherwise batches every 30s).
- **`_buildReport()`** in `ProctoringReport.js` gates `reading_pace_suspected` / `delayed_fluent_answer` on the stored LLM verdict (`read`, confidence at least 0.7); unverified, human, uncertain and low-confidence results are excluded from scoring and display. `external_reference_suspected` counts only when corroborated (`isCorroboratedReference`, DEV + UAT 2026-10-27). As of DEV + UAT 2026-10-16, `summary.readingFlaggedQuestionIds` contains the unique question/interaction ids from both accepted sources, so question tags cover the same concerns as the reading metric.
- **Per-question tags (DEV + UAT 2026-10-16; PROD pending):** `Assessment.js` uses `ProctoringReportService.getSuspectedReadingQuestionIds()`, a live read of reading events, before shaping AI Interview / Communication / Role_Based answers. AI Interview shows a **Suspected reading** tag beside the affected question in the on-screen transcript and PDF. Complete AI Interview fixed questions and task answer slots carry the same flag through `AIInterviewV2.reportTurns` and `pdfTranscriptTurns`; the tag is not limited to recorded-answer markup.
- **Gaze-only device reference is not reading (DEV + UAT 2026-10-27; PROD pending).** The client fusion's two cheapest signals (≥2 glances of 0.4–8 s + off-plane ≥25% of the question) fire on thinking, on coding questions (eyes on the keyboard) and even on silent answers. PROD 30 days: 40–68% of proctored attempts carried a reading flag, and one hit forced the review band (PROD Role_Based Chandramouli, 22 Oct: Q13 with no speech marked "Suspected reading", plus 2 coding questions → Proctoring Bad, score 0). `_buildReport` and `getSuspectedReadingQuestionIds` now drop an `external_reference_suspected` unless `meta.readAloudPace === true` (client audio signal D) or `meta.offCameraWhileSpeaking === true` (below). Dropped hits do not score, show, tag a question, or trigger the hard-cheat override; the look-aways stay scored by the timed gaze rules (`eye_contact_lost`, `gaze_*`, `no_face`). Helper: student-node `app/helpers/readingCorroboration.js`.
- **Off-camera answer check (AI Interview v1 + v2, DEV + UAT 2026-10-27; PROD pending).** The audio-first judge only convicts on audible tracking errors, so smooth reading of an LLM reply passes as spontaneous (UAT `prabha+fullfacetui89` read ChatGPT for Q4–6; all judged human 0.85–0.9). After the reading batch, `ProctoringReportService.flagOffCameraReading` checks each answer window (`asked_at`→`answered_at` minus `proctoring_logs.session_start`): if `no_face` (client **and** server snapshot rows, overlaps merged; the gaze types were dropped from this check on 2026-12-04) covers **≥8 s and ≥30%** of it **and** the answer restates the question in order (`questionEchoRatio` ≥ 0.7 over the first 1.5×+15 words; questions under 6 words never match), it writes a server `external_reference_suspected` with `meta.offCameraWhileSpeaking`, `offCameraMs`, `windowMs`, `questionEchoRatio`, `startMs` = real answer offset. Replay on 30 days of PROD AI Interview answers: 2 of 6,901 flagged, no attempt with 2+. It does not catch reading from the same screen with the face on camera (prabha Q4). An answer given with the camera fully off and the question echoed also gets this flag (UAT QA logins).
- **Re-score stored reports:** `node script/refinalizeReadingCorroboration.js --since <date> [--aa <id>] [--apply]` (dry run by default) runs `flagOffCameraReading` for completed AI Interviews and force-finalizes every affected report (part + whole-assessment). Run on DEV 2026-10-27 (56 reports, no band change) and UAT 2026-10-27 (286 reports: 11 review → clean, 11 new off-camera flags all on QA logins; 1 skipped — `a23a5112` has a null `assessmentSet`). **Must be run on PROD after the PROD deploy**, otherwise stored bands keep the old gaze-only flags.
- **Role_Based / Communication still have no audio reading check:** since 2026-09-09 (`9203b039`) `emitReadingPaceFromWpm` / `verifyReadingConfirmation` return early for every type except `AI_Interview` (UAT shows ~0 `reading_pace_suspected` for them since). Left as is on purpose: re-enabling would bring back the old content-first `/verify-reading` prompt. For these types the only reading evidence is now a corroborated device reference, i.e. effectively none.
- **Scope note:** `external_reference_suspected` (gaze + answer-timing fusion) is not passed through the audio LLM gate; it counts only when corroborated (above). In the corporate drawer and report PDFs it shares the **Suspected reading** label with verified audio reading. Aptitude PDFs still exclude reading/gaze through `behavioralOnly`.

### Aggregation + report — `student-node/app/models/ProctoringReport.js`
`finalizeProctoringReport(assessmentAssignedId)` aggregates all events + snapshots into a `proctoring_reports` row: summary metrics, a denormalised timeline, an **integrity band** (`clean` ≥85 / `review` ≥60 / `high_concern`) and an **integrity score** (0–100, per-type capped penalties). Proctoring is queue-first on DEV + UAT as of 2026-09-10 (PROD pending): every stored snapshot immediately creates an idempotent `proctoring-snapshot-<env>` BullMQ job, and assessment submission creates an idempotent `proctoring-finalize-<env>` job. Snapshot workers claim `face_detected=-1` as `-2`, call server CV, save face/phone results, and enqueue finalization when an ended session has no pending evidence. The finalizer retries while snapshots remain, then calculates legacy validity, emits server events, and upserts the integrity report. A late upload re-enqueues finalization, so it cannot leave an already-built report stale. Since 2026-09-30 (DEV + UAT) the finalizer also releases a held score: `scores_calculated` only turns true once this report is final (or after a 15-min fallback) — see `assignment-calculation-queue.md` → "`scores_calculated` waits for proctoring".

**Face/gaze scoring policy (DEV + UAT 2026-09-21; PROD pending):** timed
signals have one cumulative 3-second allowance per signal type per sitting, not
per incident. `no_face` costs 0.6 points/second after the allowance (45-point
cap). The looking-down / looking-away gaze penalties (`gaze_below_screen`,
`gaze_off_side`, `head_turned`, `eye_contact_lost`) were **removed on
2026-12-04 (DEV + UAT + PROD)**, see *Looking down / away removed* below.
`multi_face` is discrete at 25 points per server-CV incident (75 cap), and two
or more incidents force at least the Review band. Server snapshots that contain
no face are coalesced into timed `no_face` spans before scoring; they are no
longer zero-duration events that can never clear the allowance.

**Window / environment / screenshot penalties (discrete, per event):**
`second_display` 20 (cap 20), `screenshot_attempt` 20 (cap 40), `external_reference_suspected` 16 (cap 64),
`split_screen` 15 (cap 30), `window_occluded` 12 (cap 36), `window_focus_lost` 8 (cap 32).
Band overrides (Review regardless of score): one `screenshot_attempt`, `split_screen`, `second_display` or
*corroborated* `external_reference_suspected` (gaze-only hits are dropped since 2026-10-27); two `window_occluded`; `window_focus_lost` never alone. A single event on
DEV/UAT `proctoring/simulate` scores: screenshot 80 Review, second display 80 Review, external reference 84
Review, split screen 85 Review, occluded 88 Clean. `screenshot_attempt` is counted as `summary.screenshotAttemptCount`,
shown in the PDF metrics / incident table / concerns line, and labelled "Screenshot attempt" on the admin
timeline (student-node DEV `99cd0f74` / UAT `833fe185`, admin-node DEV `0c268e5` / UAT `a7aae72`).
**Overlapping time counts once (DEV + UAT 2026-12-01, PROD 2026-12-04).** Client `no_face` (collector) and server
`no_face` (snapshot CV) describe the same absence (UAT `e885a75c`: browser 1,387 s, server 1,401 s, 1,387 s overlapping)
and used to be summed, so an absence cost twice. `_buildReport` now takes the **union of `[startMs, endMs]` spans per
type** (`app/helpers/proctoringIntervals.js` `unionMs` / `longestSpanMs`; both sources use ms since session start) for every
timed penalty, `noFaceMs` / eye-contact % and `longestAbsenceMs`. A 30 s shared absence now costs 17.4, not 35.4. On the
UAT DB 41 of 163 attempts with both sources get a lower `no_face` penalty; rebuilt in memory, `7d2f538b` moves from 55
review to 65 clean. **Stored reports keep their old score until re-finalized.** Commits: student-node DEV `1c6615da`, UAT
`51a886ae`. Test: `test/proctoringIntervals.spec.js`.

The one-minute proctoring cron is now recovery-only. It performs no CV or report calculation itself: it re-enqueues up to 500 `face_detected=-1` snapshots and sessions of COMPLETED attempts missing validity/report output (since 2026-10-26 the session no longer has to carry `session_end` — see *Snapshot evidence for unclosed sessions* below). Finalization recovery is restricted to the report-supported types (`Aptitude`, `AI_Interview`, `Communication`, `Role_Based`, and `Custom_Assessment` since 2026-10-06), preventing unsupported Hinglish rows from churning forever. Stable job IDs make upload, submit, worker follow-up and sweep recovery safe to repeat. The separate ten-minute task resets orphaned `-2` processing locks after a crashed worker; the next recovery sweep re-enqueues them.

## Database (`assessment` schema)
- `proctoring_logs`, `proctoring_snapshots` — session + per-frame CV (pre-existing).
- `proctoring_events` — every behavioural/interaction event. Unique dedup index `(assessment_assigned_id, source, type, start_ms)` makes ingest idempotent.
  - ⚠ **Server reading flags store a dedup key in `start_ms`, not a time.** The AI Interview reading batch writes 12 hex digits of the interaction id (`0x<id>` → values like `280220122088321`) and the pace/content-verify paths write the question index, purely so re-scoring can't insert the same flag twice. **Never read `start_ms` of a `source='server'` `reading_pace_suspected`/`delayed_fluent_answer` row as an offset.** `finalizeProctoringReport` re-times them via `_withReadingOffsets`: `atMs = ai_interview_interactions.asked_at (meta.questionId|interactionId) − proctoring_logs.session_start`, clamped ≥0, `null` (rendered "—") when unresolvable; the stored key is left alone. Before this fix (student-node DEV `95c9b7a2` code only, UAT `8b3b7d2b` deployed 2026-10-15; PROD pending) the PDF printed "1863095413m 28s" and the corp drawer "—"/`00:00` (Jershini). **Reports finalized before the fix keep the bad `timeline` JSON until re-finalized** (no backfill run yet).
- `proctoring_reports` — one finalized report per `assessment_assigned_id`.
- `proctoring_assessment_reports` — **one whole-assessment verdict per candidate per assessment** (PK `assessment_key, primary_email`; `assessment_key` = `mix_match_group_id` for a multi-part float, else the part's `assessment_assigned_id`). Written by student-node on every part finalize; see *Whole-assessment verdict* below. DB-Scripts `Whole Assessment Proctoring/20261019T190219Z__proctoring_assessment_reports.sql` — DEV + UAT 2026-10-19, PROD pending.
- Identity is the assignment's `primary_email` — there is **no hard student_id FK** on these tables.
- Migration: `DB-Scripts/Aptitude Proctoring Report/001_proctoring_events_report.sql`. Applied DEV + UAT. PROD pending.
- **Retention**: `proctoring_snapshots` and `proctoring_events` carry a `purged_at` marker (DEV + UAT; PROD pending). Snapshots are due to move to Infrequent Access at 90 days and be deleted at 365 — see [Media Retention](media-retention.md). Nothing is tiered or deleted yet: the sweep ships disabled and no bucket lifecycle rule exists. When it runs, snapshot **rows are kept** (only `snapshot_key` is nulled), because the IP-address view and per-snapshot face counts are derived from them.

## Where it surfaces
- **Candidate guidance**: the "How to take this assessment honestly" panel (eye-contact / stay-in-frame / don't read from notes-or-phone / camera-on rules) is shown on the **assessment instruction page**, not the verification (BiometricCheck) screen. It's a reusable `Assessment-React/src/components/ProctoringGuidelines.js`, imported into each proctored type's `instruction.js` (aptitude, communication, role-based, behaviour, hinglish, custom) and rendered only when proctoring is enabled (`assessment?.allowProctoring !== false`). **AI Interview is intentionally excluded** (its instruction screen omits it). The old duplicate `ExpectationsPanel` on `BiometricCheck.js` was removed.
- **Camera guard**: `useCameraGuard.js` detects camera loss for all four proctored types. As of 2026-07-15 there is **no blocking popup and no pause** — the old `CameraRequiredModal.js` (which froze the timer/mic and forced the candidate to click "Resume assessment") was removed. Instead, on camera loss each assessment/interview screen silently retries re-acquiring the proctor stream every 5s in the background (`reacquireCameraSilently`, one instance per screen in `aptitudeassmt/assessment.js`, `Communicationassmt/assessment.js`, `RoleBasedassmt/assessment.js`, `AIInterview/interview.js`) — the candidate's session is never interrupted, and the pre-start camera-on gate is now best-effort (won't block starting the assessment if the camera isn't yet live). The guard still deliberately ignores `document.visibilityState === 'hidden'` while evaluating track state, because browsers suspend/mute the camera track on tab-switch (which is handled separately by the in-exam tab-switch flow, not the camera-guard).
- **Multi-face is server-CV only.** The client (MediaPipe per-frame `faces.length > 1`) is too noisy — sub-50ms double-hits from glasses re-detect, hands near face, re-alignment opened/closed a fresh `multi_face` incident on the client and accumulated 60+ spurious rows per session while the actual snapshot images (server YOLO) showed a single person. Client now tracks only `no_face` (candidate left the frame). The snapshot cron's YOLO on a real frame is the only source of `multi_face` events.
- **Admin dashboard**: `admin-react` `StudentReport/ProctoringReportPanel.js` fetches `GET /assessment/:assessmentAssignedId/proctoring-report` (admin-node `proctoringReportHandler`) — integrity band, score, an external-reference (cheating) metrics grid, gaze metrics, and the timeline.
- **Snapshot gallery** (the "Proctoring Data → Snapshots" grid in `StudentReport/index.js`, both `admin-react` and `institute-react`): fed by `GET /assessment/getProctoringDetails` (admin-node `getProctoringDetails`), which returns **`sessions[]` newest-first** plus an `overallSummary` aggregated across all of them. The screen reads **every** session — `StudentReport/proctoringView.js` (`collectSnapshots` / `primarySession` / `collectIpAddresses`) flattens snapshots oldest-capture-first, takes face-detection stats from `overallSummary`, and shows session details from the session with the most snapshots. It used to read `sessions[0]` only, which showed **exactly one image** on any attempt that ended with a straggler session (see Gotchas).
- **Snapshot face-count states (admin-react DEV + UAT 2026-09-21; PROD pending):** `face_detected=-1` means queued/unprocessed and `-2` means claimed/processing; neither is a face count. Admin renders both as grey **“Processing…”**. It renders `0` as **“None”**, `1` as **“1 (Valid)”**, and only values `>1` as **“N (Multiple)”**. This prevents an in-flight snapshot from being mislabeled as `-1 (Multiple)` or `-2 (Multiple)` while server CV catches up.
- **Corporate drawer merges every part of a Mix & Match float (DEV + UAT 2026-09-21; PROD pending).** corporate-node's `/candidates/profile` used to take the *last-finalized* part's `proctoring_reports` row for the verdict, summary counters and event timeline (only the score was averaged), so on a float the other parts' events vanished — UAT float `031cae75` had an AI Interview `fullscreen_exit` in the DB but the drawer showed only Communication's 8 `no_face` and "Fullscreen exits 0". `helpers/reportDimensions.mergeProctoringReports` now folds all parts: worst band wins (`high_concern > review > clean > no_data`), each part retains its own PDF score (see score parity below), counters (`*Count|*Incidents|*Detections|*Ms`) are summed, `longestAbsenceMs` is the max, `pctEyeContact` is weighted by each part's `sessionDurationMs`, booleans OR, arrays concatenate; the timeline holds every part's events tagged `part` (display type) ordered by part start + offset, `atMs` staying relative to its own part (the drawer shows the part as a chip on mix floats). Note events recorded by the v2 candidate app before 2026-09-18 used the FLOAT clock, not the part's (an AI Interview event at 605 s of a 7-minute part) — fixed by the per-part clock in `useProctoring` (0fbdfa6).
- **Corporate candidate drawer** (`corporate-react-v2`, Proctoring tab, DEV + UAT 2026-09-17): the same gallery as admin's, but served by student-node `POST /students/assessments/proctoring/snapshots` (all sessions of an attempt, oldest first, presigned in-process; `pending` while any frame still has `face_detected` -1/-2, i.e. unprocessed — NOT while `is_valid` is null, which is only ever finalized for closed sessions of proctored types: AI Interview sessions are never closed and Custom is not in that list, so gating on `is_valid` hid those parts entirely — a UAT float with 91 frames showed 55 in corporate (fixed 2026-09-18; admin's own `getProctoringDetails` still has that blind spot)) merged per part by corporate-node into `/candidates/profile` → `proctoring.snapshots` + `snapshotStats`. See `ATS/Corporate/assessment-dashboard.md` → "Proctoring snapshot gallery".
- **Report PDFs**: all four report PDFs (aptitude, communication, role-based, AI interview) carry a brief **2–3 line proctoring summary at the top** of the report (band + score + plain-English headline, noting the detailed report is at the bottom) and the full **"Integrity & Proctoring" detail section at the end**. `Assessment.js _buildIntegrityHtmlFor` returns `{ summary, detail }` (via `_renderIntegritySummaryHtml` / `_renderIntegrityDetailHtml`), injected through two placeholders `{{{integritySummaryHtml}}}` (top) and `{{{integrityDetailHtml}}}` (bottom). Self-gating: nothing renders when no finalized report exists, and a `no_data` band (band/score null) is used instead of fabricating a clean/100 when no events/log/snapshots were captured. The banner headline must **not** point at the detail section itself — `_renderIntegritySummaryHtml` already appends "Full event timeline is at the end of this report" gated on `hasEvents`; the headline used to hardcode the same sentence, so a report whose detail section rendered empty still promised a breakdown that wasn't there.
- **`no_data` when proctoring was turned OFF (DEV + UAT 2026-10-16; PROD pending).** `finalizeProctoringReport` is gated by assessment *type*, not by `allow_proctoring`, so an assessment with proctoring disabled still gets a `no_data` report — and the admin report panel + PDF used to print the alarming "No proctoring data was captured … (camera off or proctoring not run). This is not a clean verdict." (22 such rows on DEV). Now `no_data` is split by `proctoringDisabled`: student-node `_getAssignmentMeta` returns `allowProctoring` (institute map `??` corporate map), finalize stores `summary.proctoringDisabled`, and both read paths resolve it live when the stored summary lacks it (student-node `ProctoringReport.getReport` for the PDF; admin-node `ProctoringReport.getReport` → top-level `proctoringDisabled` for admin-react `ProctoringReportPanel`), so older rows need no backfill. Proctoring off → band label "Proctoring off" + "Proctoring was turned off for this assessment, so no integrity data was collected."; proctoring on but nothing captured keeps the "not a clean verdict" wording. The v2 corporate/institute drawers already gate on their own `proctored` flag ("Proctoring was disabled for this assessment.") and were unchanged. Commits: student-node 711d77f1 / UAT 291b525c, admin-node d862e40 / UAT d72ddaf, admin-react 24f156e1 / UAT 3e9486cf.
- **What goes in the end-of-report event table** (`_shapeIntegrityForPdf` → `events` / `hasEvents`): every **discrete band-driving incident at any severity** (`INCIDENT_EVENT_TYPES` in `helpers/integrityConcerns.js`: every concern-bearing type — `tab_hidden`, `fullscreen_exit`, `second_display`, `phone_detected`, `multi_face`, `no_face`, `split_screen`, `window_occluded`, `screenshot_attempt`, `window_focus_lost` — plus `external_reference_suspected`), **accepted reading incidents at any severity**, plus **continuous gaze noise only at `high`** (`eye_contact_lost` / `gaze_*` are already summarised as the eye-contact percentage in the banner, so listing every medium glance would bury the real incidents). `behavioralOnly` (aptitude) still narrows this to `BEHAVIORAL_TIMELINE_TYPES` on top. The table was previously filtered on `severity === "high"` alone, which **suppressed the whole section on every Role_Based report** in practice: role-based's dominant signal `external_reference_suspected` is emitted as `medium` unless 3+ independent signals agree (`useProctoringCollector.js` `finalizeQuestion`), and its gaze/`no_face` events land low–medium, so only `tab_hidden` ever qualified. Communication / AI Interview routinely produce high-severity gaze and `no_face` events and so rendered the table normally — which is why this read as "role-based is missing the proctoring table". On UAT at the time of the fix: 6 of 12 role-based reports had a high-severity event, and the two most recent attempts produced a "Needs Review 84/100" banner with a zero-byte detail section.
- **PDF headline concerns = one rule table (DEV + UAT 2026-10-27; PROD pending).** `helpers/integrityConcerns.js` `CONCERN_RULES` is the single source for the top-of-report headline (`integrityHeadline(integrityConcerns(summary, { readingDetected, behavioralOnly }))` → "No integrity concerns flagged." or "Flagged: top 3, and N more.") **and** for `INCIDENT_EVENT_TYPES` (the end-of-report table). Each row = `eventType`, `measure(summary)`, `describe(n)`, optional `gazeBased` (dropped for Aptitude). Add a new signal as one row — never a separate if-branch. Why: the headline used to be a hand-written if-chain with no `no_face` branch, and the table's type set also lacked it, so a no-face-only attempt's PDF read "No integrity concerns flagged." with no table row while the v2 institute/corporate drawers said "1 integrity event was recorded" (Prabha / cinmcoo report). `no_face` now reads "face not visible for 12s" (from `summary.noFaceMs`, any amount > 0, Aptitude included). Already-generated PDFs keep the old headline until regenerated. Commits: student-node DEV `acbb93b1`, UAT `ef83529c`. Test: `test/integrityConcerns.spec.js`.
- **Unified reading presentation (DEV + UAT 2026-10-16; PROD pending).** `external_reference_suspected`, verified `reading_pace_suspected`, and verified `delayed_fluent_answer` display as **Suspected reading**. `helpers/proctoringReading.mergeReadingTimeline` merges evidence for the same question within the same assessment part, retaining the strongest severity and available snapshot evidence; unrelated questions and events without a question id remain separate. Raw detector events and integrity scoring weights are unchanged (but see "Gaze-only device reference is not reading": uncorroborated device references are dropped before scoring). The PDF headline names this concern once rather than listing read-aloud delivery and another-device reading separately.
- **Reading count and historical reports.** `summary.suspectedReadingCount` counts the merged reading incidents; `readingFlaggedQuestionIds` supplies the unique known question ids for tags. The PDF and corporate drawer prefer the unified count, with legacy timeline/counter fallbacks. `ProctoringReport.getReport` refreshes reading presentation from current source events, including their real question offsets, without writing or recalculating the saved integrity score/band. When source rows are absent, saved report findings are retained. For legacy corporate rows that lack the unified counter, corporate-node refreshes reading summary/timeline via the authenticated student-node report endpoint, forwarding the corporate request token after resolving tenant-scoped attempt ids. An upstream failure is logged and falls back to the saved row; no data backfill is required.
- **Corporate drawer “Attempt integrity” metrics (DEV + UAT 2026-10-16; PROD pending).** **Integrity score is the first metric and has a distinct highlighted background**, followed by the existing measured counters including **Suspected reading**. Mix & Match retains each part’s own highlighted score rather than creating an average. The AI report’s proctoring panel and the PDF summary also lead with a highlighted integrity score. “Split screen” remains absent from the native corporate grid and “Window covered” remains hidden; detection, scoring and timeline evidence for those signals are unchanged. Release commits: student-node DEV `a8d04a37` / UAT `300a6457`; corporate-node DEV `2dc9b1f3` / UAT `c1b52dc5`; corporate-react-v2 DEV `fb22624` / UAT `1e31c4a`.
- **Drawer durations match the PDF (corporate-react-v2 DEV `a33f3ad` / UAT `5702af5`, 2026-10-26; PROD pending).** "No face" and "Looked away / down" in the corporate drawer used to print raw `noFaceMs` / `lookedAwayMs` (e.g. `429891ms`) while the PDF showed `7m 10s`. `src/lib/assessments/proctoring.ts` `fmtMs` now mirrors the PDF formatter in student-node `Assessment.js` (`850ms`, `4.2s`, `42s`, `7m 10s`); test `proctoring.test.ts`. Institute v2 shows no ms durations (only the snapshot "No face" count), so it needed no change.
- **Status consistency**: the admin badge reads the same `integrityBand` the PDF headline uses, so a "high concern" PDF can't show as "Good" in the UI. Download is gated on report availability (`checkReportAvailability` / `getProctoringDetails`), with an AI-Interview fallback to "a finalized score exists" because `scores_calculated` lags for interviews.

## Whole-assessment verdict — one verdict per assessment, not per part (DEV + UAT 2026-10-19; PROD pending)

A Mix & Match float is ONE assessment taken in parts, and each part has its own `proctoring_reports` row. Readers used to pick from those rows differently: the corporate v2 **roster** (and the admin Excel export) took the part finalized **last**, the **drawer** the worst part. PROD `mistu729@gmail.com` on a Knack RCM float: Aptitude part `review`/0 (14 `external_reference_suspected`, ~197 s looking below the screen), Communication part (finalized later) `clean`/91 → roster **Good**, drawer **Bad**. PROD had 13 such candidates across 55 floats (392 multi-part candidates) on 2026-10-19.

**Writer (student-node `ProctoringReport.js`).** `finalizeProctoringReport` now calls `rebuildAssessmentReport(id)` after every part write (final, `no_data`, or a pending part's report removed). It resolves the float via `COALESCE(acm.mix_match_group_id, aim.mix_match_group_id)`:
- **Multi-part:** every part the candidate holds (latest attempt per map, practice excluded) — the parts' raw `proctoring_events` (reading offsets via `_withReadingOffsets`) are concatenated on one clock and run through `_buildReport` **once**, so penalty caps, the 3 s allowances and hard-cheat overrides apply to the whole assessment. Consequence: the whole verdict is never better than the worst part, and can be `review` when every part alone was `clean` (two parts of ~50 s no-face each). A part whose report has a timeline but **no raw events** (legacy, or replicas copied without `proctoring_events`) cannot be re-scored — its stored band/score are kept, worst-of with the pooled result. `no_data` parts are listed but not scored. `summary.parts[]` lists each part's own band/score and `rescored`.
- **Single-part** (Communication, Aptitude, … not in a float): the row is a **copy** of the part report — verdicts unchanged (backfill: 0 single-part changes on DEV 303 / UAT 6,424).
- Pure logic in `app/helpers/proctoringAssessmentReport.js`; failures are logged (`action=rebuildAssessmentReport`) and never fail the part finalize.

**Readers.** corporate-node roster (`getCandidates`) and drawer (`getCandidateProfile`) read the row for multi-part floats — band **and score** (the drawer now shows a whole-float integrity score; it used to be blank on mix floats). The drawer keeps every part's events/counters as evidence (`mergeProctoringReports` → `withWholeAssessmentVerdict`). With no row the roster falls back to the **worst part** (no longer the latest), matching the drawer. admin-node export uses `assessmentIntegrityBand` (row → worst part). **Resend** deletes the whole row containing the wiped attempt; it is rebuilt when the retake finalizes. institute-node still reads per-part reports.

**Backfill:** `node script/backfillProctoringAssessmentReports.js` in the student container — dry run by default (prints roster-today / drawer-today / whole per candidate and a `singleChanged` count that must be 0), `--apply` to write; idempotent. UAT 2026-10-19: 7,014 rows, 590 multi-part, 25 roster verdicts changed (24 Good→Bad). **PROD: run SQL → deploy student-node → dry run → `--apply` → deploy corporate-node/admin-node** (readers fall back safely in any order).

**UAT test case:** pm corp (`7c9c6628…`) float "Proctoring test (PROD copy)" (group `067f7b2a-5405-4db1-9c29-361056a95707`), candidate `ravi.kotadiya+testin329857kjdsfh983yrsdkfb@pluginlive.com` — a copy of the PROD mistu729@ attempts incl. all 153 events; roster + drawer both read Bad, whole score 0. UAT Knack replica candidates `ravi.kotadiya+tknack40/57/135@` have the same shape but no raw events (legacy fallback path).

## The verdict is the band — and four different rules used to disagree (fixed 2026-09-08, corporate side)

Reported as *"proctoring is shown as bad in the dashboard but Good in admin"*. Both
surfaces were reading the **same report** for the same candidate and reaching
opposite conclusions.

`corporate-node reportDimensions.proctoringGoodBad` and corporate-react-v2's
`CandidateReportDrawer.proctoringVerdict` both required **a clean band AND an empty
timeline**. But the band is already the scorer's conclusion *after* weighing that
timeline, so reading the events again on top of it double-counts the same evidence
and overrules the scorer with its own inputs. The reported attempt scored
`integrity_band = clean`, `integrity_score = 100` and was still labelled **Bad**,
because three of twenty-nine snapshots caught the candidate glancing away — the
same three the admin drawer reports as a 90% face-detection rate and calls Good.

The corporate drawer was also **contradicting itself**: the tab chip said Bad
directly above the "Attempt integrity" panel it opens, which reads `band === "clean"`
and said *No concerns*. Everything in that drawer except `proctoringVerdict` was
already band-only, which is what identified the outlier.

Same rule had a second bug: a **`no_data` band fell through to Bad**. A report that
says it had nothing to judge is absence, exactly like having no report row, and
absence is not a finding against a candidate. It now returns null and renders as a
dash — which is what the surrounding comments in both files always claimed.

Both now read the band alone: `clean → good`, `review`/`high_concern` → `bad`,
anything else (including `no_data` and an unknown band) → `null`. On UAT this
relabelled **946 of 1,993 reports (47%)**: 760 Bad→Good, 186 Bad→absent; 692
review/high_concern stayed Bad and 355 clean stayed Good.

DEV + UAT 2026-09-08 (corporate-node `e8a058b9`, corporate-react-v2 `d5644b3`).
**PROD pending.**

### UI / PDF integrity score parity (DEV + UAT 2026-10-06; PROD pending)

Admin, institute v2 and corporate v2 apply the same stale-report rule as the
student-node PDF: an old clean report with no linked log, timeline or captured
signals is `no_data`, with no numeric score. Available scores are rounded as in
the PDF; an empty report is never displayed as clean 100/100.

Corporate's candidate drawer retains one Proctoring tab across Mix & Match
parts, but displays **each part's own integrity score**, labelled by assessment
type. For Aptitude 100 plus Communication 86, it shows 100/100 and 86/100;
it no longer invents an average of 93 that appears in neither PDF.
`corporate-node` returns `proctoring.parts` with `{ part, band, score }`, and
`proctoring.score` is populated only when one report part is available. The
merged band, counters and timeline continue to cover all available parts.

Institute v2's roster and student report drawer select proctoring from the
latest scored attempt used for its PDF, falling back to the submitted attempt
when no scored attempt exists. The recurring PDF caption reflects this source.

### Institute v2 now follows Admin's rule, not corporate's (DEV + UAT 2026-09-18)

Institute React v2's roster and student-report drawer were trusting the raw
`integrity_band` alone (band-only, like corporate/rule 4 below) — so a
candidate the admin dashboard flagged **Bad** under the 80% face-snapshot rule
still showed **Clean** in Institute v2 for the same attempt. Reported by the
user with a side-by-side screenshot; corrected to follow Admin's reading,
per an explicit "follow the Admin side" instruction — the opposite direction
from the corporate fix above, which *dropped* the 80% rule.

`institute-node app/helpers/proctoringVerdict.js` (new) ports rule 1 —
`legacyProctoringBand()` flags an attempt if *any* of its `proctoring_logs`
has `valid_snapshots / total_snapshots < 0.8` (a log with 0 snapshots is
auto-flagged), gated on at least one log having `is_valid !== null` so a
never-evaluated attempt isn't invented as bad. `combinedProctoringBand()`
then OR-combines it with the stored band: `review`/`high_concern` pass
through untouched, a legacy-bad flips the result to `bad` even over a clean
band, otherwise the stored band wins (falling back to the legacy verdict only
when the band itself is missing/`no_data`). `app/models/AssessmentDetailV2.js
loadProctoring()` (roster) and the single-student report query both run the
combined band per attempt.

DEV + UAT 2026-09-18 (institute-node `5280caa` Development, merged to UAT
`5080d90`). **PROD pending.** No institute-react-v2 frontend change was
needed — its `proctoringStatus()` already trusted whatever `band` the API
returned; the gap was purely on the institute-node API side.

### Still unreconciled — there are still (at least) FOUR proctoring verdicts on this platform

**2026-09-21 — QA on the UAT Swadha replica: expired Role_Based "Associate System Engineer" (`de3c602d…`) showed Bad on the v2 roster but Good in the export.** All 13 attempts hold a `clean` / 100 report; their `proctoring_logs` rows are `is_valid = true` with **zero `proctoring_snapshots` rows** (the replica never copied snapshots — PROD hits the same shape once snapshot rows are purged). Rule 1's `total_snapshots === 0 → flagged` clause, OR-ed in by `5280caa` three days earlier, turned the clean report into `bad` while admin-node/student-node exports read the band only. Fixed by dropping the legacy OR from institute-node entirely (row 5 below); verified on UAT: roster + drawer now `clean`/100 for all 13, export `Good`. The admin v1 badge (rule 3) is now the only surface still applying the 80% rule.

Do not assume any two surfaces agree. Measured on UAT 2026-09-08 (before the institute-v2 fix above):

| # | Rule | Where | Feeds |
|---|---|---|---|
| 1 | `validSnapshots / total < 80%` on any log | admin-node `Assessment.js` `getAssessmentDetails` (two copies, ~L1341 and ~L2031) | admin student list, `flagged`, and the Excel `Poor`/`Good` column |
| 2 | `invalidFaces <= face_limit (5)` AND no phone | student-node `detectFaces` / snapshot cron | writes `proctoring_logs.is_valid` |
| 3 | `band === 'review'` **OR** rule 1 | admin-react `StudentReport/index.js` badge | the admin drawer in the screenshot |
| 4 | the integrity band | corporate-node + corporate-react-v2 | corporate roster column + drawer chip |
| 5 | ~~the integrity band **OR** rule 1~~ **retired 2026-09-21 → the integrity band (rule 4)**; diagnosis row collapses the pair (any Bad wins) | institute-node `helpers/proctoringVerdict.js` + institute-react-v2 | institute roster column, diagnosis row, report drawer. DEV `e539374`, UAT `2bb1d14`; PROD pending |
| 6 | ~~`proctoring_logs.is_valid` all-true → Good, else Bad; completed with no logs → Bad~~ **retired 2026-09-21 → the integrity band (rule 4)** | student-node `TpoDashBoard.js` via `helpers/proctoringVerdict.js` | TPO Excel exports (per-assessment, diagnosis, schedule sheets) + v1 institute candidate list. DEV+UAT; PROD pending |

**Rules 1 and 4 disagree on 72% of clean-band reports** (793 of 1,100 clean reports
are flagged by the 80% face rule). So after this fix admin and corporate still differ on
two populations: **793 rows** where the band is clean but face detection is <80%
(corporate Good, admin Bad), and **56 rows** with a `high_concern` band and ≥80% face
detection (corporate Bad, admin Good — admin's badge only treats `review` as
flagged, so `high_concern` slips through, which looks like a real gap on the admin
side).

Choosing between "the band" and "the 80% face rule" is a **product decision** — it
changes hiring-relevant labels on ~850 UAT attempts — and was deliberately left to
the user rather than settled in code. The recommendation on record is to consolidate
every surface on the band in one shared helper and retire the 80% rule.


## Gotchas
- **v2 (Mix & Match) submit never closes the proctoring session (found 2026-09-30; evidence gap FIXED 2026-10-26 — session still left open).** `submitMixMatchAssessmentPart` does not call `endProctoringSession`, so ~50% of logs keep `session_end` / `is_valid` NULL; `emitServerEventsFromSnapshots` runs only from `finalizeValidation` or the recovery sweep (which requires `session_end`), so snapshot `phone_detected` / `no_face` / `multi_face` never become events for those attempts even though the report is written via the scoring path. UAT, 14 days: 4 of 5 phone attempts, 41 of 59 no-face attempts and 4 of 7 multi-face attempts had no event. **Fixed 2026-10-26** by *Snapshot evidence for unclosed sessions* below.
- **Snapshot evidence for unclosed sessions (DEV + UAT 2026-10-26; PROD pending).** AI Interview (v1 and Complete/v2) finishes outside `submitAssessment`, so `endProctoringSession` never runs and **every** AI Interview log keeps `session_end` NULL (UAT: 150/150 v1, 75/75 v2). The finalize worker (`proctoringWorker.processProctoringFinalization`, took only logs with `sessionEnd not null`) and the recovery sweep (`script/processProctoringCron.js`, `WHERE pl.session_end IS NOT NULL`) therefore never ran `finalizeProctoringValidation` → `emitServerEventsFromSnapshots`, and the AI finalize worker built the report from client events alone. A candidate who **turned the camera off** sent black frames (server CV: 0 faces) while the client collector, with no video, emitted nothing → 22 "No face" frames and band **clean 92** (UAT `714aa695`, Jershini, 2026-10-22). Fix (student-node DEV `0e55df5a`, UAT `ca6dbe93`): a COMPLETED attempt counts as over — worker takes the newest log by `sessionStart`, sweep drops the `session_end` condition; and `processAiInterviewFinalize` calls the new `ProctoringReportService.emitServerEventsForAssignment(id)` (emits for every log, throws on failure so the job retries) before `finalizeProctoringReport`. **Self-backfilling:** the sweep picks up every older COMPLETED attempt with `is_valid` NULL or no report (UAT ≈300: 153 AI_Interview, 76 v2, 42 Aptitude, 31 Communication; DEV `dae500a7` clean 100 → review 55). Follow-up (DEV `97c69558`, UAT `2adbb6c3`) stops two sweep re-queue loops the wider sweep exposed: the worker now validates **every** `is_valid IS NULL` log of an attempt (it only did the newest, so an older NULL log was re-queued each minute — UAT `46636c78`, 3 logs), and the sweep skips attempts whose `ai_interview_sessions.session_metadata.proctoringReadingStatus` is `pending`/`running` (finalize holds that report back; the AI finalize worker rebuilds it). One UAT report (`fb193754`, reading stuck) was dropped by the first deploy and restored by running `processAiInterviewFinalize` once in the container (it re-queues reading recovery). UAT after the run: AI never-finalized 108→0 (v1) / 75→0 (v2); clean-despite-mostly-no-face 25→5 / 3→0 — the 5 left (and 17 Aptitude) hold pre-2026-09-18 zero-length server `no_face` rows and need the scoped repair below, not this sweep. Sessions are still not *closed* (`session_end` stays NULL) — the late-snapshot grace in `proctoringSession.js` is unaffected.
- **"Only one proctoring image" on an OTP-invite attempt = the snapshot interval never started (fixed 2026-08-11, DEV+UAT).** `RoleBasedassmt/assessment.js` and `customassmt/assessment.js` bailed out of the proctoring-setup effect with `if (!assessmentAssignedId || !studentId) { … return }` **before** `setupProctoringInterval()`. Email/OTP-invite candidates have no redux `studentData`, and `assessment_invite_student_id` is only written when `resolveInvite` finds a `student_personal_profile` row — so the guard tripped and the 20s capture loop never ran. The **single** image such attempts do show comes from the camera-guard: with no proctor stream, `useCameraGuard` confirms "camera lost" after 2×1.5s polls, `reacquireCameraSilently()` acquires the camera and uploads **one** frame (its `uploadProctorImage` has the `otpAssignedId || assessmentAssignedId` fallback, so it succeeds), the guard then sees the camera live and stops — nothing ever schedules the interval. Signature: exactly 1 `proctoring_snapshots` row, `captured_at ≈ assessment_started_at + 11s`, and a `proctoring_reports` summary with a **full-length `sessionDurationMs`** and `calibrationQuality: "ok"` (the MediaPipe collector ran fine on the same video — so this is *not* a camera/permission failure), and exactly **one** `POST …/proctoring/uploadImage` in the whole session in `docker logs student`, with `studentId === assessmentAssignedId`. On UAT every recent corporate/invite Role_Based attempt had 1 snapshot while institute (logged-in) attempts on the same build had 9–47. Fix: gate on `assessmentAssignedId` only (mirrors the aptitude module, which was fixed earlier) and give Custom's `uploadProctorImage` the same OTP fallback the other modules have. Aptitude and Communication were already correct.
- **An attempt can hold more than one `proctoring_logs` row.** Sessions are created lazily by the first snapshot (`student-node Assessment.js storeProctoringSnapshot`) and closed by `endProctoringSession` on submit. The webcam capture taken as the candidate submits is still in flight when submit lands, so it used to arrive after `session_end` was stamped, match no open session, and open a **new session holding that single snapshot**. On PROD this hit **89 of 828 attempts in the last 30 days** and, combined with the old `sessions[0]` read, made the proctoring section show one image instead of the real 60–250. Session lookup now goes through `app/helpers/proctoringSession.js` `buildOpenSessionWhere` — still-open **or** closed within a **30s grace window**, newest first. The window is deliberately well under the ~90s a genuine re-attempt takes, so a real second session still gets its own row. Historic attempts keep their stray sessions; the frontend reading across all sessions is what makes them render correctly (no data backfill).
- `student-node Assessment.js detectFaces` still resolves the session with a bare `proctoringLog.findFirst` (no `orderBy`) and computes `is_valid` from that one session — on a multi-session attempt the row it picks is arbitrary. Not a regression and not yet fixed; it only feeds the Good/Bad proctoring flag, not the snapshot gallery.
- `pctEyeContact` is stored 0–100 — do **not** re-multiply when rendering (the old admin `fmtPct` showed `10000%`).
- A missing MediaPipe model asset makes the whole gaze layer silently dead while reports still show a clean 100% — surface landmarker-creation failures, never swallow them.
- Thresholds (WPM 170, disfluency ≤1.5%, gaze angles) are tunable policy in `useProctoringCollector.js` (`THRESH`, `GLANCE`, `READ_ALOUD`) and `ProctoringReport.js` (`PENALTY`); calibrate against real attempts to avoid flagging fast natural speakers.
- A real UAT test attempt with zero "reading detected" isn't necessarily broken — the WPM heuristic requires ≥170 WPM / ≥25 words / ≤1.5% filler rate, which normal conversational answers (~85–110 WPM) never reach. Check `proctoring_events` for `reading_pace_suspected`/`delayed_fluent_answer` rows before assuming the LLM layer is misconfigured; if those rows don't exist, the heuristic itself never fired and there was nothing to verify.
- AI-interview **OTP-invite** scoped-token auth (`AI_INTERVIEW_SCOPED_SECRET`) is a separate concern and is **not configured on UAT** — it only affects OTP-invite AI interviews, not logged-in candidates or the proctoring feature itself.

## Device verification gate (face + audio, before the assessment starts)

Separate from report-only proctoring: this is the blocking check on
`Assessment-React/src/components/BiometricCheck.js`. The candidate records ~5s of
webcam video, and the client fires **two unauthenticated FastAPI calls in
parallel**, letting them through only if **both** pass:

| Check | Endpoint | Payload | Pass condition |
|---|---|---|---|
| Face | `POST /proctoring/verify-frame` | `{ student_id, frame_number, image_data, min_confidence }` — bare base64 JPEG, frame grabbed at 2.5s via `canvas.toDataURL('image/jpeg', 0.8)` | `success && face_detected` |
| Audio | `POST /proctoring/detect-audio` | `{ student_id, audio_data }` — bare base64 Opus/webm | `success && audio_detected` |

The clip is then uploaded fire-and-forget to `students/assessments/uploadVerificationVideo`,
which stores it at `verification/<studentId>.webm` in the assessment bucket. That file
is **deleted after 14 days** (live on DEV+UAT, PROD pending) — see
[Media retention](media-retention.md#verification-recordings--14-days).

**Both endpoints return HTTP 200 with `success:false` on internal errors** — status
code alone is not a health signal; read the body.

FastAPI hosts: DEV `fast-api.dev`, UAT `fast-api.uat`, **PROD `api-fast.pluginlive.com`**
(note the reversed name on PROD — `fast-api.prod.pluginlive.com` does not exist).

### Capacity characteristics (detector swapped 2026-08-10)

`/verify-frame` now uses **MediaPipe BlazeFace** (short-range, `model_selection=0`),
not RetinaFace. It only needs a yes/no "is a face in frame" liveness answer, not
RetinaFace's landmarks.

RetinaFace cost **~3.3s/frame** and ran on `priority_executor`
(`utils/executors.py`, `PRIORITY_WORKERS=16` on PROD) — a bounded thread pool, so a
cohort burst queued behind it no matter how many pods were running. Measured on PROD:
1 student ~3.7s, 10 simultaneous ~15s median / 25s p95, and **50 students ~63s with
the last few hitting the browser's 60s axios timeout**. Under that burst each pod
drew only 0.5-1.4 of its node's 4 cores while nodes sat at 6-12% CPU — the ceiling
was inside the pod, so scaling out could never fix it.

MediaPipe measured **4-11ms/frame**, ~800x cheaper, with no measurable cold start.
Benchmarked against 20 real production clips from
`oci://pl-prod-assessment/verification/`: **20/20 face_detected agreement with
RetinaFace** (RetinaFace itself missed 1 of the 20), single face each at 0.82-0.97
confidence, and zero false positives on blank/noise/gray frames.

After the swap, measured through the full gate (face + audio), all verified,
zero errors:

| cohort | before | after |
|---|---|---|
| 10 students (PROD) | 25.2s p95 | ~1.1s p95 |
| 50 students (PROD) | ~63s, last few timed out | **1.4s total, e2e p95 1.4s** |
| 100 students (PROD) | not survivable | **1.9s total, e2e p95 1.6s** |

DEV and UAT land at ~2.0-2.4s for 50 (single container, no replicas).

Audio (`/detect-audio`, FFT-based VAD) was never the bottleneck at ~0.3s.

`detect_faces()` (RetinaFace) is **deliberately unchanged** for `/detect-faces` —
the async in-exam CV pipeline behind the proctoring report, whose thresholds are
calibrated policy and which is not on any student's blocking path.

**Worker count must stay 1**: each worker holds its own ~2.9GB RetinaFace model
against a 5Gi container limit, so a second worker OOMs.

> **Import-order trap (cost a UAT incident).** `mediapipe` must **never** be
> imported at module scope in `face_detection.py`. Importing it into the process
> *before* RetinaFace builds its model breaks that build with "A KerasTensor cannot
> be used as input to a TensorFlow function" — retina-face constructs a Keras
> functional model using raw `tf` ops on KerasTensors, and importing mediapipe
> perturbs the TF/Keras global state dispatch relies on. (`tf.keras` is Keras 3.15.1
> either way; only the **order** matters.) Verified: mediapipe-first -> build FAILS;
> no mediapipe -> OK; RetinaFace-built-then-mediapipe -> OK.
>
> The failure is **silent**: `detect_faces()`'s callers swallow per-frame/per-key
> exceptions and return `success:true` with `face_detected:false` for a real face,
> so `/detect-faces` quietly reports "no face" for every snapshot. Caught on UAT via
> `/health/ready` reporting `faceModel:"failed"`; PROD was never on that build.
>
> Guard rails now in place: mediapipe is imported lazily inside
> `_build_fast_detector_locked()`, `warm_up_face_model()` builds RetinaFace *then*
> imports mediapipe, and both are serialised behind a reentrant `_model_init_lock`
> so a request racing startup blocks (~12s once, on a cold container) instead of
> inverting the order. Same reason `ultralytics` is imported inside
> `_get_yolo_model()`. **If you add another ML import here, put it after the
> RetinaFace build and behind that lock.**

### Cold-start and readiness (changed 2026-08-10)

The model used to be materialised lazily on a pod's **first request** — ~2GB
resident and several seconds of graph build. With no readiness probe on the
`fast-api` deployment, a freshly scheduled pod joined the Service immediately and
served that cost to a real candidate: **12.7s for the first `/verify-frame` vs
3.6s once warm**. HPA scale-ups therefore *raised* p95 instead of lowering it
(a 10-student PROD burst measured 15.6s p95 on 3 warm pods, 25.2s p95 once 3 cold
pods joined).

Now:
- `warm_up_face_model()` (`Proctoring/ImageProctoring/face_detection.py`) builds the
  graph and runs one throwaway inference at startup, off the event loop.
- **`GET /health`** — liveness, always 200 once bound. Deliberately *not* gated on
  the model, so a slow warm-up cannot get the container restart-looped.
- **`GET /health/ready`** — returns **503** (`{"ready":false,"faceModel":"pending"}`)
  until the model is resident, then 200. A *failed* warm-up reports ready on
  purpose: the lazy path still works, and holding the pod out of the Service
  would turn a latency problem into an outage.
- Warm-up takes **~18s after the HTTP port binds** (~33s from container start).

`uvicorn.run(..., reload=True)` was hardcoded on, **including in production** — the
dev-only file-watching reloader. Now defaults off; opt in with `UVICORN_RELOAD=true`.

### PROD scheduling constraint

`fast-api` requests `cpu: 1000m` per replica. That figure is deliberate and
documented in `pl-oks-cluster/api-ns/fast-api.yaml`: at 250m the scheduler priced a
pod at a quarter of its real cost and packed four onto one 4-core node. Measured
draw (0.5-1.4 cores) confirms 1000m is honest pricing, **so do not lower it to make
more replicas fit.**

The 5-node `VM.Standard.A1.Flex` pool is at 74-87% *requested* CPU (while only
6-12% *used*), which fits exactly **6** `fast-api` replicas. HPA `maxReplicas` was
`8` - unreachable, so two pods sat in `Pending` (`0/5 nodes are available:
5 Insufficient cpu`) indefinitely.

That also **deadlocked the 2026-08-10 rolling update**: with `maxSurge: 50%` the
controller created 6 unschedulable new pods and then refused to retire any old one,
because scale-down requires `available > desired - maxUnavailable` and 6 was not
greater than `8 - 2`. The rollout sat at "6 out of 8 new replicas have been
updated" until unstuck. Both settings were corrected:

- HPA `maxReplicas: 8` -> **6** (honest; raising it again needs cluster capacity).
- Deployment strategy `maxSurge: 50%/maxUnavailable: 25%` -> **`maxSurge: 0`/
  `maxUnavailable: 1`**, so a replacement pod is scheduled into the CPU freed by
  retiring the pod it replaces, instead of waiting for headroom that never comes.

Note also that HPA cannot help an exam-start burst at all: scale-up takes ~110s to
schedule plus ~25s warm-up, against a burst that lasts seconds. **Pre-scale ahead of
scheduled assessments**; `minReplicas: 3` is the real capacity during one.

**`kubectl apply -f fast-api.yaml` used to be dangerous** - the file's `image:` was
pinned at a 2025 tag while `deploy.sh` sets the real one via `kubectl set image`.
It has been re-synced (0-line `kubectl diff`), but it drifts again on every deploy;
check the image line before applying.

### Load testing it

`https://dev.pluginlive.com/load-test` → **Verification (Face + Audio)** tab
simulates 1–200 students against DEV/UAT/PROD. Fixtures are real production
recordings pulled from `oci://pl-prod-assessment/verification/` and split into a
JPEG frame + Opus clip with ffmpeg. See
`load-test-dashboard/VERIFICATION-LOAD-TEST.md` on the DEV box.

## Old "No face 0ms" data — repair (UAT done 2026-09-28, PROD pending)

Before student-node `9dae4466` (2026-09-18) the snapshot cron wrote one **zero-length** server `no_face` event per no-face frame. The rule is timed, so those events never scored: reports read "No face 0ms / Clean" beside dozens of empty-seat frames. The fix coalesces frames into timed absences, but **only for new sessions**. Old data needs a re-emit + re-finalise.

- **Do not run the stock `script/refinalizeProctoringNoFace.js` for this.** It re-finalises *every* finished session since `--since` under the current penalty rules, which also moves verdicts that have nothing to do with `no_face` (UAT: 4,922 sessions vs 383 actually affected).
- Use the **scoped runner** instead: same two calls, only for attempts that still hold zero-length server `no_face` rows. The script, the verification queries and the procedure are in DB-Scripts `Aptitude Proctoring Report/20260928T162908Z__proctoring_no_face_zero_length_repair_verification.sql`.
- **UAT, 2026-09-28:** backup of every affected report and event row taken first. 383 re-finalised, 0 failed.
  - Transitions: 183 clean→review, 134 clean→clean, 57 review→review, 9 high_concern→review. The code now has only two bands.
  - Example `108260fe…`: 52×0 ms / clean 100 became one 12 min 42 s absence, review 55.
  - 153 attempts keep 0 ms rows by design: their session was never closed (102 are AI_Interview), or it closed with no report.
- **PROD** (read-only estimate): 13,514 affected attempts, about 6,940 "Clean" likely to flip. This needs a product decision and customer comms before it runs.
