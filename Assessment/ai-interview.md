# AI Interview Assessment

> **2026-10-09 — DEV/UAT update:** DEV and UAT now send stable interview task names; gateway policy owns model selection, thinking settings, attempt timeouts and fallbacks. Final score uses Gemini 3.8 → Luna low; live probes retain Gemini 3 Flash → Mini. Phone/setup/turn-score/romanization have distinct tasks. See [centralized routing](../Infrastructure/centralized-llm-routing.md). UAT listener audio is currently blocked by Google free-tier quota; text fallbacks work. PROD retains its prior in-code overrides.

> AI Interview is a **real-time, adaptive interview** assessment type where an AI interviewer dynamically generates questions based on the candidate's previous answers, resume context, and job description. It supports multiple interview round types (technical, behavioral, situational, case study) and provides automated shortlisting with hire/no-hire recommendations.

---

> **2026-12-03 — DEV + UAT (PROD pending): engine interview endpoints are internal-only.** See
> [Engine endpoints are internal-only](#engine-endpoints-are-internal-only-dev--uat-2026-12-03-prod-pending).

## Engine endpoints are internal-only (DEV + UAT 2026-12-03, PROD pending)

fastapi-ai-engine `POST /ai-interview/generate-question`, `/score-turn` and `/score-final` used to be public (auth was
commented out during the candidate rollout). They now call `_verify_internal`: a PluginLive JWT signed with
`LOGIN_SECRET_KEY` whose `user.role` is `"system"`. No token → 401; a candidate/staff login token → 403.
Commits: fastapi `49abace` (Development), `b7eaba2` (UAT, cherry-pick; the held `[attempt-integrity]` commits were left out).
Test: `tests/test_ai_interview_internal_auth.py`.

| Caller | Token it sends |
|---|---|
| student-node (live interview, scoring queue) | its existing `SYSTEMJWT` (RestClient always sends it, overriding any candidate `Authorization`) |
| call-interview (phone interviews) | `ENGINE_SERVICE_TOKEN` in `~/call-interview/.env` (`_id: call-interview`) |
| LMS v2 practice interviews | `PLUGINLIVE_SERVICE_TOKEN` in `~/lmsv2-sb/functions-secrets.env` (`_id: lmsv2`) — see `Infrastructure/lmsv2.md` |

- Service tokens are minted per environment with that environment's `LOGIN_SECRET_KEY` (role `system`, iss/aud
  `pluginlive.com`) and expire after 5 years (2031-12). Never give a client the signing key itself.
- **Release order:** set the call-interview and LMS tokens **before** deploying the fastapi lock, or phone interviews
  and LMS interviews fail with 401 the moment it lands.
- `/ai-interview/stt` is **still public**: candidate browsers call it directly (Assessment-React `aiInterviewAPI.stt`,
  assessment-react-v2 BFF `/api/assessment/ai-interview/stt` forwarding the candidate or invite token). Locking it needs
  invite (`assessment:run`) tokens accepted too — open.
- Verified on DEV 2026-12-03 with a real candidate interview through student-node (start → 8 turns → complete →
  queued score-final; 0 refused calls) and on UAT with every caller's live token.

## Overview

> **Phone delivery:** an AI Interview can be delivered by an outbound call instead of an emailed link — see [ai-interview-on-call.md](ai-interview-on-call.md) (DEV + UAT; PROD pending).

| Property | Value |
|---|---|
| **Assessment Type** | `AI_Interview` |
| **Domain** | `AI_Interview` (short form: `AI_INT`) |
| **Total Duration** | Configurable (default: 60 minutes) |
| **Question Count** | Configurable (default: 5–15 questions) |
| **Question Types** | Technical, Behavioral, Situational, Case Study |
| **Question Generation** | DEV/UAT use gateway-owned `pl/interview-probe` / `pl/interview-must-ask` policies; see centralized-routing update above. PROD retains earlier deployed routing. |
| **Scoring** | AI-evaluated per-response: Technical Accuracy (40%), Depth (25%), Communication (20%), Problem Solving (15%) |
| **Shortlisting** | Automated: `strong_hire`, `hire`, `maybe`, `no_hire` |
| **Follow-ups** | AI generates probing follow-up questions when responses need deeper exploration |
| **Modality** | **Voice conversation** — AI speaks each question (TTS), candidate replies by voice (STT). Text transcripts are stored alongside. |
| **TTS (interviewer voice)** | **Provider chosen from the interview's configured language set** (rewritten 2026-09-22, DEV + UAT; PROD pending). All of {English, Hindi, Hinglish, Tamil} → **ElevenLabs Flash v2.5** (`eleven_flash_v2_5`), voice **Payal** (default) or **Anika** — both professional *Hindi* voices — then Sarvam as fallback, and Deepgram Aura-2 only when the interview is all-English. Anything else (Telugu, Kannada, Malayalam, Bengali, Gujarati, Marathi, Punjabi, Odia, Urdu, Assamese) → **Sarvam Bulbul v3** (`bulbul:v3`, speaker `ritu`, mp3) first, falling back to **`eleven_v3`** — never to Flash, never to Deepgram. The decision is per **interview**, not per line, so a bilingual English+Kannada interview keeps one voice throughout. Measured quality (Flash / Bulbul, round-trip through Sarvam saaras:v3): English 100/100, Hindi 100/100, Tamil 100/99, Marathi 100/100, Telugu 97/100, Kannada 93/100, Bengali 92/100, Gujarati 91/100, Punjabi 90/100, Odia 80/100, **Malayalam 51/100**. Latency at the 200-char PROD median question: Flash ~0.6 s (English) / ~1.0 s (Kannada) vs Bulbul ~2.0 s / ~3.0 s — Flash is faster *and* perfect on the four languages it declares, and wrong on the rest. `eleven_v3` is accurate on everything except Odia but runs 4–5 s per line, so it is a fallback only. `language_code` is now sent for every language the chosen model declares (previously Hindi only). An ElevenLabs step is **skipped** when the model does not declare the language, and when no provider can speak it the endpoint returns **503** — the candidate app then shows the question text on screen, which is recoverable, unlike audio in the wrong language. An ElevenLabs 401/402/429 still stands it down for 10 min (`ELEVENLABS_COOLDOWN_SECONDS`). Overridable via `ELEVENLABS_VOICE_ID` / `ELEVENLABS_MODEL_ID` / `SARVAM_TTS_SPEAKER`. Sarvam TTS meters as `sarvam_tts` (Rs 15/10K chars ≈ $0.18) vs ElevenLabs $0.50/10K. |
| **STT (candidate voice)** | **ElevenLabs Scribe** since 2026-09-25 (DEV + UAT; PROD still Deepgram/Sarvam). **Live** (`/ai-interview/stt-stream`): one **Scribe v2 Realtime** session pinned to the interview's regional language (English for English-only; Hindi for Hinglish), with question proper nouns sent as keyterms; on single-regional interviews a **Sarvam saaras:v3** live session runs alongside as fallback. **Stored/scored**: every answer clip is re-transcribed by **Scribe v2 batch** at scoring time. Hinglish captions and transcripts are romanised. Kill switch `STT_PRIMARY=legacy` restores the old Deepgram/Sarvam routing. See *Transcription & Communication scoring* below. |
| **VAD** | Browser-side voice-activity detection auto-submits the answer after ~1.8 s of silence (`Assessment-React/.../AIInterview/interview.js`). |

---

## Transcription & Communication scoring (DEV + UAT 2026-09-25; PROD pending)

**Why:** blind listening tests graded Sarvam's stored transcripts 4.5/10 against 7.6–9.4 for Scribe batch; the live text also drives the next question, follow-ups and refusal/confusion detection, so misheard answers steered the conversation.

**Live transcript (fastapi `_bridge_scribe`)**
- One Scribe v2 Realtime session, **pinned to the regional language** (en for English-only, hi for Hinglish). Measured on 36 PROD answers (ta/ml/te/kn): the regional pin transcribes English speech as well as an English pin (26/26 English answers), while an English pin returned nothing, a translation, or another script on regional speech. An earlier dual English+regional selection was removed for that reason.
- **Sarvam fallback:** on single-regional interviews a Sarvam saaras:v3 live session (same regional pin) runs alongside; captions and the text sent to the question generator switch to Sarvam only when Scribe has under 60% of Sarvam's words (Scribe's failure mode is dropping speech). Listening-graded on 19 answers: Scribe live 83, Sarvam live 85, combined 92, Scribe batch 98.
- **Two regional languages** (e.g. Hindi + Bengali) have no single right pin → legacy Sarvam route.
- **Too-short live text:** fewer than 1 word per second of *voiced* audio (RMS above the recording's noise floor; normal speech is 2–4) ends the turn in `upstream_dropped`, so the app re-reads the recording via `/stt` (Scribe batch) before the next question.
- **Keyterms:** proper nouns from the question (e.g. "Bajaj Electricals", "Hindware") are passed to Scribe (≤20 chars each, ≤50 — Scribe rejects the whole session otherwise). The v2 app sends the question on the socket URL (`?question=`).
- **Audio pacing gotcha:** the browser posts ~375 tiny PCM frames/s plus a connect-time burst; Scribe terminates such a session (`queue_overflow`), so the bridge pools audio and forwards every 100 ms.
- **Hinglish:** captions (partials too) and batch transcripts are romanised by a Gemini Flash pass (Devanagari kept on failure). The app still batch-re-reads every Hinglish answer at submit.

**When scoring runs:** `completeSession` queues the scoring job on the calculation queue immediately (no delay); the every-minute score cron is only the recovery sweeper. The last turn's language check (~3 s) and its audio clip (~4–6 s, via delivery-telemetry) land AFTER complete, so `runScoringForAssignment` first calls `loadSettledTurns`: it re-reads answered turns every 2 s until each has `evaluated_at` and an answer clip, for at most 30 s after the session's `completed_at` (never waits on an old sitting), then scores what is there. Before this (DEV + UAT 2026-09-29; PROD pending) the last answer was read too early in 44 of 120 PROD interviews (25–29 Sep): it counted as answered in the asked language, was never re-transcribed, and never reached the listener.

**Stored transcript (student-node `aiInterviewFinalTranscript.js`, run inside `runScoringForAssignment`)**
- Each answered turn's uploaded clip is re-transcribed by Scribe batch (`POST /ai-interview/transcribe-answer`, pre-signed Object Storage URLs only) with the question's keyterms; the result replaces `candidate_response`, and the live text is kept in `ai_evaluation.liveTranscript` (`ai_evaluation.finalTranscript` records provider / kept). A Scribe text under half the live word count (clip cut short) is not trusted. Writes merge into `ai_evaluation` in SQL (`jsonb ||`) — the proctoring finalizer writes the same rows concurrently and used to erase these keys.

**Communication & Language = listening, per required language (`listener_rubric_v2`, DEV + UAT 2026-09-25; PROD pending; primary weighting + deduction DEV + UAT 2026-09-29)**
- `POST /ai-interview/listen-communication` takes `clips: [{url, language}]` (language = the language the question was asked in). Clips are grouped by language and Gemini 2.5 Pro (LiteLLM gateway) listens twice, averaged → pronunciation, fluency, and **proficiency per required language** (null if the candidate never spoke it), plus an overall grammar score and one-line evidence. Bare `audio_urls` (older callers) still work.
- Communication & Language = **0.40 Language Proficiency + 0.25 Pronunciation & Intelligibility + 0.20 Fluency & Pace + 0.15 Clarity & Conciseness** (clarity from the transcript scorer; missing measures renormalised). These are the four sub-competencies of Meesho's report sheet.
- **Listener scale (DEV + UAT 2026-09-29):** nine described support-call levels (10 isolated words … 30 broken sentences, customer would struggle … **40 minimum working level: short but complete sentences, a customer can follow with some effort** … 90+ near-native), any value 0–100 allowed. The old five adjectives (90/70/50/30/10) made it snap to 30 or 50 either side of 40. Dry run on 17 PROD Meesho interviews: 25 of 30 run pairs within 5 points; the 30s were mostly genuine (none moved above 40).
- **Language score per language** (`languageBreakdown[].score`) = proficiency heard × share of that language's questions answered in it (from each turn's `off_language_percent`). A candidate who answers the English questions in Kannada gets little English credit however good their Kannada is.
- **Turn language comes from the FINAL transcript** (DEV + UAT 2026-10-13; PROD pending). score-turn judges `off_language_percent` on the live text, and the live STT pinned to a regional language writes English speech — and pause fillers — in that script, so an English answer to a Tamil question read "Tamil, 30% off" (UAT jershini.y+9tht43). At scoring, `finalTranscriptLanguage` re-checks each turn whose Scribe re-read was kept (`finalTranscript.kept = "final"`): for a native-script language (Tamil, Malayalam, Telugu, Kannada, Bengali, Gujarati, Punjabi) a final transcript with **no word of 4+ letters in that script** (so உம் / ஆஹ் / ஆங் don't count) and 3+ Latin words is **100% off, response language English**. Hindi/Marathi/Urdu are skipped — Hinglish/Hindi come back romanised. Replay over 241 UAT regional turns: 3 flipped, all English answers.
- **Scribe's re-read is refused only for a cut-short clip, judged from the audio** (DEV + UAT 2026-10-13). `acceptedFinalText(scribeText, delivery.wordCount)` keeps the live text only when Scribe returned nothing but tags, or fewer than half the words Deepgram heard in the same answer audio (`aiEvaluation.delivery.wordCount`, ≥ 8). It used to compare against the LIVE text, which loops ("தக" ×70) and invents words — every ratio rejection on UAT (4 of 386) was Scribe being right. No delivery count → Scribe stands. Known gap: interviewer audio bleeding into the answer clip (Scribe then transcribes the question) is not detected.
- **When the language split is enforced** (DEV + UAT 2026-10-13). Explicit percentages always win ("30% Hindi, 70% Bengali"). Recruiters may name the pair by role — "primary/main language" = first configured, "secondary/regional language" = second ("first/second language" is not read: usually the mother tongue). Without percentages the default 70/30 with the secondary last applies, and only a sentence naming a language **and** an asking verb (ask, conduct, switch, start, begin, continue, keep) changes it: "Ask the last questions in Bengali" / "Keep Bengali for the end" keep the default shares in that order; "Ask the customer scenarios in Marathi" hands the order to the model. Role-play (quoted or not), recruiter questions ("Please explain … in Hindi") and scoring notes never do — a Hindi/Bengali config with "Please talk in Hindi, I am getting angry…" had asked all 11 questions in Hindi. Of 64 two-language UAT configs, 2 changed (b3f591d1 Hindi+Bengali, 5442b544 Hindi+Telugu), both now Hindi ×8 → secondary ×4.
- **"Answered N of M in <language>" is a whole count** (`languageBreakdown[].answered` = turns under 40% off; DEV + UAT 2026-10-13). It used to be `round(answeredInLanguage × questions)`, which turned 30% + 95% + 100% + 100% off into "1 of 4". The banner and Communication analysis read `answered` (older rows fall back to the rounded credit); the score still uses the fractional `answeredInLanguage`. No backfill.
- **Language Proficiency follows the recruiter's split** (DEV + UAT 2026-10-12): when the instructions state percentages ("ask 30% of the questions in English and 70% in Tamil", read by `recruiterLanguageShares`), each language weighs its share, renormalised over the languages actually asked. With no stated split: **primary 70% + secondary 30%** (DEV + UAT 2026-09-29; was question share). Meesho 3-day replay: Eng + regional 30/70 interviews +3.3 overall on average (5 verdicts up), Hinglish 70/30 unchanged. Primary = `stage_config.language` (Hinglish → English); if that language was never asked, the most-asked one. A single-language interview weighs it 100%. Stored per language as `primary`, `weight`.
- **Below working level (< 40) deducts from the OVERALL score** (DEV + UAT 2026-09-29; was flag only): points = **25 × (40 − score) / 40 for the primary, 10 × (40 − score) / 40 for a secondary**, summed, floored at 0. With a recruiter split the 35 points are shared by weight instead (30/70 → 10.5 English, 24.5 regional; 2026-10-12). Proportional, never a cap: 39 costs ~0.6, 30 costs 6, 6 costs 21, 0 costs 25 (primary). Stored as `languageBreakdown[].deduction`, `sub_parameters.languageDeduction`; flagged in `sub_parameters.belowWorkingLevel` / `section_scores.languageBelowWorkingLevel`. The verdict stays score-driven; `detailed_feedback` names it: "Scored 35/100 — Not Fit — English below working level (21 points deducted). <scorer's reason>". Applied to new scorings only — existing scores are not recomputed. **Below working level is judged on the rounded score shown to the candidate** (2026-10-08, DEV + UAT): a 39.84 displayed as 40 is not below working level and is not deducted.
- Chosen over 20 and 30 on 54 PROD interviews (29 Sep): 7 verdicts change (Karan Fit 57 → Not Fit 35, English 6; five Borderlines → Not Fit; a test account's Tamil-0 Fit → Borderline); near-misses at 38–39 stay Fit, flagged; Akash (English 28) stays Fit 51 — brief answers are not measured by this.
- **The outer 49 cap is gone** whenever Communication carries weight (any unconfigured Communication blends in at its 20% default, so in practice always). It still applies only if Communication's weight is 0.
- **Listener model = `gemini-3.8-flash` (DEV 2026-12-10, UAT 2026-12-11; was 2.5-pro).** Checked against 2.5-pro: 8 PROD Telugu/Kannada interviews averaged 1.0 point lower, mean gap 2.9, none crossed 40; 16 weaker UAT speakers averaged 1.1 (English) and 1.9 (regional) lower, 3 crossed 40. Repeat runs show those crossings are mostly run-to-run variation, which 2.5-pro has too (one Tamil clip scored 47.5, 36.5 and 42.5). 40 is not a cut-off: points come off gradually below it. Raising `LISTENER_RUNS` from 2 to 4 would steady borderline scores (not done).
- **Spoken notes guard (DEV + UAT 2026-12-11; PROD pending, fastapi `56137bf` / UAT `d25ecdf`).** The live question and probe sometimes came back as the model's own notes, e.g. "The candidate's answer was unfinished and off-topic … Transitioning to the next parameter." or "Candidate ne apni baat beech mein hi chhod di hai…". This happened on PROD with the old model too: 3 of 120 follow-ups. Two changes: (1) the parameter and recruiter-question prompts ask for `reasoning` BEFORE `question` in the JSON. This is the actual fix: on a replay of 234 UAT turns, old code gave 9 bad turns, new code 0. (2) `_question_problem` rejects a turn that is notes about the candidate, a copy of their last answer, under 3 words, or a live Latin-script statement with no question mark and no request word ("tell", "explain", "bataiye" …). Such a turn is written once more with the reason appended. A recruiter question rejected twice is served as the recruiter wrote it. Over 17,330 PROD questions the check flagged only the 3 real leaks and 1 role-play line. Tests: `tests/test_ai_interview_spoken_question.py`.
- No listener result (no clips / too little audio / engine down) → the old telemetry formula.
- **Azure pronunciation is switched off** (`AZURE_PRONUNCIATION_LOCALES = {}` in fastapi); per-answer delivery telemetry falls back to Deepgram word confidence. Restore the locale map to re-enable.
- Dry run on 60 PROD Meesho interviews (24–25 Sep): mean Communication 63.9 → 57.4 (mostly the listener hearing hesitant English as less fluent than the telemetry did), overall 54.9 → 53.2, 3 verdict changes (two capped Borderlines → Fit, one Fit → Borderline), 26 flagged below working level.

**Cost (rate card, per 15-min interview):** English + regional ≈ ₹55, English only ≈ ₹59, Hinglish ≈ ₹66 (vs ≈ ₹36–52 before), less ≈13% now that Azure pronunciation is off.

**PDF report attention bands (`public/aiInterviewReport.html`, DEV + UAT 2026-09-25)** — yellow bands above the Hiring Verdict, in this order:
1. **Interview not completed** — fewer questions answered than planned; headline follows the completion reason.
2. **Language below working level** — plain explanation, e.g. "The candidate answered only 1 of the 8 English questions in English; the rest were answered in Kannada, which they speak well. Please review." (`languageWorkingLevelNote`).
3. **Switched to {language} mid-interview** — replaces the old grey "Language barrier: X → Y" card: "The interview started in Hinglish, but partway through the candidate asked to continue in Hindi, so every remaining question was asked in Hindi. They said: "…" Please review." (no longer claims it changed the score). **Never recorded for the language the question was already in** (2026-10-12, DEV + UAT): 11 of 12 PROD switches 10-05 → 10-10 were "switches" to the language being asked (a candidate refusing a Hindi request inside the Tamil block, or a quoted role-play line). admin-react still shows the old "Language barrier … did not affect their score" wording — pending.

**Recruiter questions & language split (same release)**
- Recruiter lines ending in "." that address the candidate ("Please explain your answer in Malayalam.", "Tell me about…") are now recruiter questions (`isQuestionLine`, identical in student-node and admin-node); interviewer guidance ("Ask about targets.", "Please ask the candidate…") is not. UAT configs remapped (`--remap`, 44 configs) 2026-09-25.
- A recruiter question that names the language did not count as a language instruction before — it silenced the 70/30 default and an English+Malayalam interview asked 12/12 in English. Only interviewer guidance lines can hand the split to the model now.
- A pending recruiter question that asks for the secondary language waits for that language's block (it opens the block) instead of being served in document order in the primary.

**Deployed:** UAT fastapi `d27ca4f`, student-node `da4bfcd3`, admin-node `ac67828`, v2 `89a24a9` (merges of Development). PROD pending — PROD also needs the `question_parameter_map` SQL first.

## Assessment Structure

Unlike static assessments, AI Interview is a **conversation** — questions are generated one-at-a-time based on the candidate's performance in prior turns.

| Phase | Description |
|-------|-------------|
| **Initial Questions** | 3–5 questions generated from job role, skills, seniority, and JD |
| **Adaptive Questions** | Next questions adapt based on evaluation scores — harder if candidate performs well, easier if struggling |
| **Follow-ups** | When a response needs probing, a follow-up question targets the weak area |
| **Completion** | After all questions answered (or time expires), a comprehensive report is generated |

### Scoring per Response

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Technical Accuracy | 40% | Correctness of concepts, methods, facts |
| Depth of Knowledge | 25% | Level of detail, nuance, edge-case awareness |
| Communication Clarity | 20% | Structure, articulation, explanation quality |
| Problem Solving | 15% | Analytical approach, reasoning, alternatives |

### Final Recommendation

Verdict stored in `ai_interview_scores.ai_recommendation` as one of four labels
(not `strong_hire`/`hire`/`maybe`/`no_hire` — that enum was never shipped):

| Verdict | `overall_score` band |
|---|---|
| `Strong Fit` | ≥ 80 |
| `Fit` | 50–79 |
| `Borderline` | 40–49 |
| `Not Fit` | < 40 |

**Bands apply to the rounded score** (student-node `deriveVerdictFromScore`, admin-node export `resolveVerdict`; DEV + UAT 2026-09-25, PROD pending): 49.5 → "50" → Fit, 39.5 → Borderline, 79.5 → Strong Fit, so the verdict always matches the number shown. admin-react's report page still carries its own raw-score copy (35 floor) — pending.

Exception: a **non-engagement** transcript (see below) always forces `Not Fit`
regardless of the numeric band. See the "score-final" section further down for
the full mechanics — as of 2026-07-16 both `overall_score` and `verdict` are
**recomputed deterministically in code** from the LLM's per-parameter ratings,
not taken from the model's own numbers.

### Corporate v2 roster: four fitness bands (DEV + UAT, 2026-10-09; PROD pending)

The corporate v2 assessment detail page (roster, Fitness column + filter, the
fitness doughnut, the Strong Fit KPI) now shows all four verdicts —
**Strong Fit / Fit / Borderline / Not Fit**. Reports, PDFs and Admin exports
also preserve these four labels as of the October 16 correction below.

- corporate-node `aiInterviewFitness` returns `strong | fit | medium | weak`
  (= Strong Fit / Fit / Borderline / Not Fit). The **stored verdict wins** —
  the scorer forces Not Fit on non-engagement whatever the score — and only
  when no recognised verdict is stored does the rounded score band at
  **80 / 50 / 40**. Legacy recommendation strings ("Recommend", …) fall back to
  the score.
- corporate-react-v2 no longer re-bands by score in the browser
  (`interviewVerdict` removed); it renders the API's `fit`. Before this, a
  stored Not Fit at 51 or a Borderline at 68 (both real on DEV) read **Fit** in
  the table next to a report saying otherwise.
- Deploy order: corporate-node before corporate-react-v2 (old API values would
  be mislabelled by the new frontend).
- Commits: corporate-node DEV `c279ff02` / UAT `7b72493c`; corporate-react-v2
  DEV `951e18a` / UAT `37ea8c1`.

### AI Interview fitness display (DEV + UAT, 2026-10-16; PROD pending)

AI Interview reports and exports preserve **Strong Fit / Fit / Borderline /
Not Fit**, matching the corporate v2 roster. A supported stored `Strong Fit`
at a displayed score of 80 stays **Strong Fit** in report-v2 JSON,
corporate/institute embedded reports, downloaded PDFs, Admin report payloads
and Admin Excel exports. This replaces the September 18 presentation rule
that collapsed `Strong Fit` into `Fit`.

| Stored AI verdict | Display label |
|---|---|
| `Strong Fit` | **Strong Fit** |
| `Fit` | **Fit** |
| `Borderline` | **Borderline** |
| `Not Fit` | **Not Fit** |

The roster uses the most recent interview session and its most recent score,
matching the report. The stored AI verdict remains authoritative; the report's
rounded-score fallback applies only when a recognized verdict is absent.
Unscored interviews show no fitness verdict. In Mix & Match, each interview
part displays its own **score · fitness** in that part's column, with no separate
Fitness column. The candidates API supplies `byType[].fit`, so a stored
recommendation is preserved even when it differs from the score band. Role-Based
parts keep their existing 75 / 60 bands; AI Interview keeps 80 / 50 / 40. The
single-type Fitness column and the candidate's overall API `fit` remain available.
See the [corporate dashboard release notes](../ATS/Corporate/assessment-dashboard.md#mix--match-score-and-fitness-compact-transcript-dev--uat-2026-10-16).

Numeric scores, stored verdicts and scoring thresholds are unchanged. Other
assessment types and ATS role-fit categories retain their existing bands. The
report-v2 JSON `overall.verdict` contains the preserved verdict, with the
canonical `verdict_key` (`strong-fit` for `Strong Fit`). The PDF template uses
the same resolved verdict directly, and the corporate report chip renders
`strong-fit` as `Strong Fit`.

Admin reports and Excel retain their defensive score ceiling: a stored verdict
above the rounded score's band is lowered, while a recognized verdict below
that ceiling is retained. Scores of 80 and 79.5 (displayed as 80) support
`Strong Fit`; an explicit lower stored verdict is not promoted. Unscored
reports remain unscored and do not acquire a verdict.

Implementation: corporate-react-v2 DEV `5bbddb0`, UAT `14c3c87`;
student-node DEV `61511ae0`, UAT `f0604c17`;
admin-node DEV `eee626d`, UAT `ae7b97f`.
No database migration, score recalculation or stored-data backfill is required.

Validation: 44 focused checks passed on each current environment branch,
covering rounded score boundaries, lower stored verdicts, unscored reports,
PDF HTML, JSON mapping, the corporate report chip and real Excel cell output.
On DEV and UAT, a browser-only synthetic score-80 report from each deployed
backend's mapper rendered `Strong Fit` in the live corporate frame and in
PDF text from both the frame and the backend template. Page/chunk checks
passed. The UAT frontend was rebuilt on UAT from its `UAT` branch; its
executable client bundles contained no DEV URLs. All three affected services
were running without restarts at verification.

### Why these bands — rationale

**These are not market benchmarks or industry percentiles.** If a client asks
"is 50 the industry threshold?", the honest and stronger answer is: it is a
defined point on our seniority-relative rating scale, and it derives as follows.

**The identity.** `overall_score` is a unit change on the 0–5 parameter ratings,
nothing more:

```
score = Σ(wᵢ · (rᵢ/5) · 100) / Σwᵢ  =  20 · r̄        (r̄ = weight-weighted mean rating)
```

As of 2026-09-09, **Communication** is a canonical evaluation parameter. Its
0–100 delivery score is combined with the role-parameter score using its configured
weight (20% by default). A zero weight keeps Communication calculated and visible,
but removes it from `overall_score` and the verdict.

So every band boundary is really a **mean-rating** threshold, readable in the
rating scale's own vocabulary (`Excellent 5 / Strong 4 / Adequate 3 / Concern 2 /
Weak 1 / No Response 0`):

| Verdict | Score | Mean rating r̄ | Reads as |
|---|---|---|---|
| Strong Fit | ≥ 80 | ≥ 4.00 | `Strong` or better on every weighted dimension |
| Fit | 50–79 | 2.50 – 3.99 | from halfway `Concern`→`Adequate` up to nearly all `Strong` |
| Borderline | 40–49 | 2.00 – 2.49 | `Concern`-and-above, with real gaps to probe |
| Not Fit | < 40 | < 2.00 | `Concern` or worse on average |

Useful anchors: **all-`Adequate` = 60** (mid-Fit), all-`Concern` = 40
(the Borderline **floor**), all-`Weak` = 20 (Not Fit), all-`Strong` = 80 (Strong
Fit floor).

**Floor moved 35 → 40 (2026-09-22, DEV + UAT; PROD pending).** At a 35 floor an
all-`Concern` candidate scored exactly 40 and landed *mid*-Borderline — a "maybe"
for someone the rating scale reserves for "zero effort, cannot communicate at
all, or completely irrelevant answers". 40 puts all-`Concern` on the boundary
instead of inside the review band. PROD impact when promoted: 17 of 326 scored
attempts reclassify Borderline → Not Fit; Borderline drops 49 → 32. No backfill
is required — every display path clamps the stored verdict downward on read.

**Core principle: the bands are absolute; seniority-relativity is injected at the
RATING step, not the band step.** The rating scale is defined relative to the
role — `3 Adequate` is literally *"meets the bar **for the seniority**"*. So
`r̄ = 3.0 → 60` means "meets the bar for this role" whether the role is Fresher
or Lead; the absolute difficulty differs, the score's meaning does not. This is
why there is **one** band table rather than a table per seniority — moving the
bands per seniority would double-count the relaxation that the rating
calibration already applies.

**Fit is deliberately wide, and is the relaxed band for lower-tier roles.** The
`SCORING CALIBRATION (FRESHER / ENTRY-LEVEL)` block (fires for seniority
`Fresher` and `Junior`) instructs that an engaged candidate who articulates
clearly and shows foundational understanding *"should score Adequate (3) or
above"* → 60 → mid-Fit. So for lower-tier roles **Fit ≈ "engaged, coherent,
foundations present"**, which is the correct signal at that tier: for volume
campus / entry hiring the decision needed is *"worth a human conversation?"*,
not a fine-grained ranking. Narrowing Fit would push trainable freshers into
Borderline — a false negative, which is the expensive error when the pool is
large and training is provided. At `Mid` / `Senior` / `Lead` the same band is
**not** relaxed: no leniency block applies and "meets the bar" is a much higher
absolute standard, so identical 60 reflects a far stronger candidate.

**Per-band justification:**
- **≥ 80 Strong Fit** — a fast-track signal that must survive a hiring manager's
  challenge, so it is deliberately strict: `Strong` across the board, and a
  single `Adequate` must be paid for with an `Excellent` elsewhere.
- **50–79 Fit** — proceed to a human round. The floor sits *below* the stated
  bar (r̄ 2.5) on purpose: the AI interview is a **screening** instrument, not
  the hiring decision. Its job is to protect the human interviewer's time, so it
  optimises **recall over precision** at this gate.
- **40–49 Borderline** — `Concern` territory; flagged for a human to overrule
  rather than auto-rejected, because a screening tool should not silently discard
  candidates whose weakness may be an artifact (nerves, audio quality, language).
- **< 40 Not Fit** — reached both via the **non-engagement caps** (10 / 25) and,
  since the floor moved to 40, by an all-`Concern` rating profile. Honest description: Not Fit is predominantly a *non-participation*
  verdict, not a *low-competence* one.

**On the uneven widths** (in rating units: Strong Fit 1.0, Fit 1.5, Borderline
0.75, Not Fit 1.75) — precision is concentrated where the action changes. The top
band needs confidence, so it is narrow and strict. Everyone inside Fit gets the
same action (human interview), so width costs nothing there. The bottom is wide
but rarely reached by degrees because non-engagement dominates it. Fit's width is
only a defect if `Fit` is expected to **rank**; it is correct if `Fit` is a
**gate**, which is what it is. Where senior hiring needs finer discrimination,
use the numeric score and the per-parameter ratings (both already on the report)
rather than adding labels or per-seniority bands.

**Known caveat — not outcome-validated.** No correlation has been measured
against downstream outcomes (shortlisted / progressed / offered / on-job
performance). The bands are internally consistent with the rating scale, which is
a different and weaker claim than being predictive. The cheapest way to upgrade
this is retrospective: join PROD `ai_interview_scores` to whatever downstream
outcome signal exists and check whether the bands actually separate the groups.

**Provenance (for the record).** The four labels shipped 2026-05-18 (`618e2dc`)
with **no numeric bands** — the LLM picked a label freely. The numbers arrived as
a bug fix: `f12c454` (2026-05-30) added `<35` and `<50` as a downward-only clamp
because Gemini was labelling near-zero scores "Borderline"; `8a8af35`
(2026-06-02) added `80+` to complete the bucket table. The rating-scale alignment
documented above was recognised after the fact, not designed up front — it holds,
but it was not the original motivation.

---

### Full Interview recording (DEV + UAT, 2026-10-14; PROD pending)

student-node 4171c570 + d4bf551e (UAT 7e22e69e, e808a947; UAT also needed
the on-call report b61c9164 → 5eabed47). corporate-react-v2 d753b9f (UAT
bfb24af). No schema change.

- **What the recruiter sees:** an inline waveform player for the whole web
  interview above the collapsed **Candidate's Response** accordion. It stays
  visible while scrolling, with Q1…Qn dividers (hover shows the question in an
  unclipped tooltip; click jumps to it). The player only appears when the
  report carries `recording`. This replaced the Full Interview modal action
  in Corporate v2 on 2026-10-16 (DEV `d3fef44`, UAT `6002f76`); the existing
  backend recording pipeline and fields are unchanged.
- **Report fields** (`mapAiInterview`, v1 and AI_Interview_v2; corporate-node
  passes them through unchanged): `recording { src, duration_s, peaks[120] }`
  (signed like answer clips) and `transcript[i].start_s` on spoken turns.
  Omitted for phone interviews (they keep `call_recording`), unbuilt/failed
  builds, and purged answers or session audio.
- **Source:** the candidate app already uploads the whole interview
  (interviewer TTS + mic) as the session-audio answer (`student_answers`,
  question `a55c5db4…`) with chapter offsets `{interactionId, offsetMs}`.
  That file is reused as-is (duration + 120 RMS peaks only). Fallback when it
  is missing: ffmpeg joins question audio + 0.7 s + answer clip per turn
  (`audio/AI_Interview_full_<sessionId>.mp3`); interviewer audio is not stored,
  so questions are silent placeholders unless the backfill runs with `--tts`
  (paid, per question).
- **Build:** queue `ai-interview-full-recording-<env>` (calculation worker,
  needs `CALCULATION_ASYNC=true`), enqueued at the end of a successful
  `processAiInterviewFinalize`; never blocks submit. Result in
  `ai_interview_sessions.session_metadata.fullRecording = {key, durationS,
  peaks, offsets, status, builtAt, source}` (jsonb merge, atomic claim, safe
  across pods). Opening a report whose session has no `fullRecording`
  re-queues the build (other writers read-spread-write `session_metadata` and
  can drop the key). Sunset purge clears the pointer.
- **AI_Interview_v2 task items (2026-10-21, DEV + UAT; PROD pending):** the
  listening paragraph is now in the recording, and each task item gets its own
  marker. Details are in `ai-interview-v2.md` → "Interview audio".
- **Backfill:** `node script/backfillAiInterviewFullRecording.js --from
  YYYY-MM-DD [--to …] [--apply] [--tts]` (dry run by default). DEV: 9c74da01…
  built from the session file (266.7 s) on 2026-10-14; not run on UAT.

### Phone (on-call) interviews in Institute and Admin reports (DEV + UAT, 2026-10-14)

- Institute v2 (institute-react-v2 c984805 / UAT 3780340) reads
  `assessment.delivery`, `call_recording` and `transcript[].reading_flagged`
  from the student-node report-v2: "Full call recording" player, no
  Proctoring tab for phone interviews.
- Admin v1 (admin-react 1150b8ff / UAT cde07ad1) reads admin-node
  `GET /ai-interview/report-by-assignment/:assessmentAssignedId`, which now
  sends `deliveryMode` ('call'|'web', from `stage_config`) and `callRecording
  { url, durationSec, recordedAt } | null` — latest entry of
  `ai_interview_call_slots.recordings`, signed for 1 h (admin-node 442d181 /
  UAT c1f4dba). **That route now requires an admin JWT** (it returns the
  transcript, answer audio and the call recording; ecb7850 / UAT 564c2bf).
  Other `/ai-interview/*` admin routes (`assign`, `definition`, …) are still
  unauthenticated.

### The candidate never sees the live transcript (DEV + UAT, 2026-10-15)

While answering, both candidate apps show only a recording state ("Recording
your answer"), never the words being transcribed: assessment-react-v2 21964aa
(UAT 88a854a, voice-reactive waveform) and the legacy Assessment-React
interview panel 69d06c0 (UAT 756bd73). The transcript is still captured and
sent for scoring exactly as before.

### Role-play scenes (DEV + UAT, 2026-10-29; PROD pending)

**Opt-in, strict.** A recruiter question becomes a role-play scene **only if it starts with `Role-play:`** (also `Roleplay:` / `Role play:`, any case). Everything else — "Imagine I am a shopkeeper…", "5. Roleplay: …", "(Roleplay) …", "A customer says X, how will you respond?" — stays an ordinary question, exactly as before. PROD scan 2026-10-29: 0 of 336 configs used the marker, 14 had role-play-style questions written other ways (unaffected). Plain-line instructions (no `Q:` markers) pick up a `Role-play:` line as a question even though it ends in "." (admin-node + student-node `isQuestionLine`, kept identical).

**Recruiter writes:** `Role-play: Imagine I am a shopkeeper and you have come to my shop to open a savings account. I tell you: "I already have an account and I'm happy with it." Speak to me as the customer.` No character names needed.

**Save time (fastapi `map-questions`, `utils/role_play.py`).** A third pass (alongside the twins pass) runs **only on marked questions** — no model call when there are none — and writes, per scene, `opening` + `character` + `candidate_role`; admin-node stores it as `question_parameter_map.mappings[].rolePlay` (null elsewhere). Opening shape (Kushal's review): three short sentences, the interviewer IS the person, no "I'll play the customer", no quotes — *"Imagine I'm a shopkeeper whose last bank cut five hundred rupees for minimum balance without telling me. I ask you why I should trust your bank. What will you say to me?"* Always ends "What will you say to me?" ("What will you do?" invites describing). Openings never say "another / one more" (question order is shuffled per candidate). `tidy_opening` fixes punctuation in code (no quotes/dashes/markdown, spacing, comma before "but/so", question marks, one apostrophe style). Existing configs get scenes only after their questions are re-saved.

**Interview time (student-node `aiInterviewRolePlay.js` + `aiInterviewHandler.js`).**
- The opening is served **word for word in English** (other languages go through the must-ask translation with a role-play rule) and starts with **`Role-play: `** in text and speech; follow-ups do not.
- After each reply fastapi (`role_play_scene` in `generate-question`) labels it `narrated` (described what they *would* say) / `open` / `closed` / `disengaged`. narrated or open → the customer carries on in character, reacts and raises **one new objection** (no "don't tell me what you would…" — it read as scolding); closed or disengaged → scene ends, the planned question is asked.
- **Up to 3 turns per scene** (`MAX_SCENE_TURNS`, opening + 2), only while `room > pending role-play openings` (a later scene always keeps its opening turn). Scene turns are tagged `questionMetadata.rolePlay {sceneKey, turn, action, replyType}`, are `isFollowUp`, do **not** count toward the generic `MAX_PROBES = 2`, and generic probing is off inside a scene. Nothing is folded into a scene (no companions).
- Scene follow-up lines get the same punctuation clean-up (`tidy_spoken`).

**Scoring (fastapi `score-final`).** Transcript turns carry `role_play`; when any are present the prompt marks them `ROLE-PLAY` and adds rules: a scene is rated once as a conversation; a scene where the candidate never spoke to the customer directly (only described) is capped at 2 for its parameter.

**Gotchas.**
- Do not re-save an assessment's questions while someone is mid-interview: queued question keys change and the next scene can open with live wording (seen on DEV 2026-10-29).
- The interview greets by student-profile name; a candidate with no `student_personal_profile` is greeted by email (`resolveCandidateIdentity`).
- Each scene ending costs one extra model call (~1–2 s).

**Commits.** fastapi `e7ddd50 … e78ecd9` (UAT `7c701cb`), student-node `f1b68034 … 9d9dd02e` (UAT `56f2ad30`), admin-node `545cb00`, `50acf9b` (UAT `c0ca809`). Related candidate-app fix: the device check's network row now recovers on the browser's `online` event instead of staying "You're offline" (assessment-react-v2 `a012f54`, UAT `726d422`).

## End-to-End Flow

1. **Admin assigns AI Interview**: Specifies job role, skills, seniority, industry domain, optional JD, interview duration, follow-up enabled
2. Backend creates `AIInterviewConfig` linked to `AssessmentSet`, assigns students via standard flow
3. Initial questions generated via FastAPI `/ai-interview/generate-questions`
4. **Student starts interview**: Creates `AIInterviewSession`, marks assignment as INPROGRESS
5. Student receives first question, submits text response
6. Response evaluated via FastAPI `/ai-interview/evaluate-response` → scores + feedback stored in `AIInterviewInteraction`
7. If evaluation says `needsFollowUp`, a follow-up question is generated via `/ai-interview/generate-follow-up`
8. Otherwise, next adaptive question generated via `/ai-interview/generate-next-question` based on full conversation history
9. Loop continues until all questions answered or time runs out
10. **Student completes interview**: Final report generated via `/ai-interview/generate-report`
11. `AIInterviewScore` record created with overall + category scores + recommendation
12. Assignment status updated to COMPLETED

---

## Current Orchestration Behavior (authoritative — student-node `aiInterviewHandler.js`)

The live interview is driven by `student-node` (`app/handlers/aiInterviewHandler.js`), not by per-response branching in FastAPI. Key rules as of 2026-06-16:

- **Recruiter-question planner, hard limit/time, second-language reserve and content-based probes (2026-09-29, DEV + UAT; PROD pending).** Replaces "recruiter questions are served in order and block completion" and the word-count depth follow-up below. Real Meesho interviews ran over the admin's limit (12 of 8, 14 of 12), lost the Hindi block to the clock (a talkative candidate got 2 of 4 Hindi questions), re-asked a question because "Please explain your answer in Hindi" was served as its own turn, and asked **2 follow-ups in 1,081 answers**.
  - **Save-time ratings** (fastapi `/ai-interview/map-questions`, stored by admin-node in `ai_interview_config.question_parameter_map`, map v2): per recruiter question `fit` (1-5, to its parameter), `evidence` (5 scenario, 4 knowledge/process, 3 experience, 2 opinion, 1 trivial), `languageCheck` + `languageOnly`, `duplicateOf` (earlier question's key), `estSeconds`. The fingerprint includes a map version and the interview languages, so every config re-maps on its next save. Existing configs: `node script/backfillAIInterviewQuestionMap.js --remap` (inside the admin container) — run on DEV (27) and UAT (52) on 2026-09-29; **PROD must run it after deploy**, and the plain (no `--remap`) mode does NOT refresh configs that already have a map.
  - **Tiers** (student-node `app/helpers/aiInterviewPlanner.js`, deterministic per config): **must** = the recruiter's language checks + each role parameter's best-FITTING question + the strongest rest up to ~⅓ of the slots; **should** = the next ones that fit the limit; **optional** = rapport ("intro") questions, near-duplicates, the rest. A map without ratings keeps the recruiter's order, all must.
  - **Slots follow the parameter weights — AI Interview (v1) only (2026-10-26, DEV `e20981eb` + UAT `6f8a8920`; PROD pending; v2 unchanged).** After the one-per-parameter musts, the remaining slots used to go to one strongest-first ranking whose importance term (weight ÷ the parameter's bank size) let whichever parameter scored a few points higher take nearly all of them: PROD Meesho L1 (Customer Handling 30 / Problem Solving 25) asked **10 and 1** in most full interviews; L4 (PS 30 / Empathy 25 / Judgement 15) asked 9/1/1. Now (`nextByWeight`) each remaining slot goes to the role parameter **furthest below its weighted share** (`apportionByWeight` over the role parameters, the same split as `resolveQuestionBudget`; **Communication & Language takes no slot** — it is scored from every answer), which gets its strongest open question; the musts are mixed the same way. A parameter whose recruiter bank is too small **keeps its share** — those turns are left unplanned and the model writes them for that parameter (`nextParameter`), rather than handing them to another parameter's recruiter questions. At run time `pickRecruiterQuestion` receives `counts` + `allowances` and serves the should/optional of the parameter furthest below its share, never one already at it, so a probe, a model-written turn or a dropped twin does not tip the split. Recruiter questions mapped to Communication (2 v2 test configs on PROD) are therefore not asked while role banks have questions. **AI Interview v2 keeps the old ranking** (`byWeight: false`, no counts) until its voice rows are checked — identical to before on all 332 PROD configs (33,200 plans / 66,400 picks compared). Replay of the 172 PROD sessions since 10-16: **112/113 full interviews exactly on the split (was 10)**, L1 time-up interviews' Problem Solving share 15% → 39% (target 45%); end reason, turn count and language mix unchanged in every case; model-written turns +3–6 points. Replay tools: `~/aiq-audit/replay.js`, `replay2.js` on the DEV box.
  - **Each turn**: turns left = min(limit − answered, time left ÷ this candidate's average turn). Pick a pending must (in-language first), else — only if `room` = turns left − pending musts − second-language reserve > 0 — a should (parameters without a strong answer first), else an optional (rapport only straight after the introduction; others only while their parameter lacks a strong answer), else the model's own question for the least-covered parameter. **The admin's limit and the configured time always end the interview**; recruiter questions that did not fit are saved as `session_metadata.unaskedRecruiterQuestions` (not shown on the report). Intro/rapport questions now fit INSIDE the limit (they used to add turns).
  - **Second language**: `requiredQuestionLanguage(config, total, history, reserve)` stays in the last block once started. **Short on time, the turns that still fit are split in the recruiter's ratio** (2026-10-12, DEV + UAT; was: hold the last block's full quota), with at least one real first-language question after the intro. **Pace excludes the intro** and is blended with two 55 s turns (`averageTurnSeconds`, `PACE_PRIOR_TURNS`): one 91-224 s intro used to set the pace for every turn and start the second block straight after it — 7 of 123 Meesho Eng + regional interviews asked no English (intro does not predict later answers: 150 s+ intros → median 38 s per later answer). A scripted `Q:` line that names a language no longer switches off the 70:30 default (`isScriptedQuestionLine`).
  - **Language check**: a recruiter line that is only "Please explain your answer in Hindi." takes no turn; it rides on the first fresh question asked in that language (`questionMetadata.languageCheck`/`languageCheckKey`; the served recruiter question gets "Please answer in Hindi." appended). The PDF transcript labels that turn **"Recruiter language check (Hindi)"**.
  - **Probes** (replace the < 25-word follow-up): the planner only ALLOWS one (`canProbe`: room > 0, ≤ 2 per interview, never twice in a row, a real attempt — not silence/tags, refusal or confusion — at a must/should **scenario** question (evidence 5), next turn in the same language). The interviewer model (`generate-question` with `allow_probe`, same call, no extra wait) probes only if the answer missed the CORE of the question (`partial` / `vague` / `unfinished`, "when in doubt, do not probe"), asking one short question on the missing piece. The reason is stored as `questionMetadata.probeReason`; the probe is tagged with the previous question's parameter and the planned recruiter question stays pending. Checked on five real short-answer Meesho interviews: 8 probes (all on scenario gaps) vs 36 for the old word-count rule.
  - **DEV note**: the student-node DEV CI job failed because the DEV box disk was full (`No space left on device` installing libreoffice); caches were cleared and the image built by hand from a clean worktree of `origin/Development`.
  - **Per-interview shuffle, backup questions (since removed) and repeat check (2026-10-08, DEV + UAT; PROD 10-09).** PROD 7 days to 10-07: 43 of 159 interviews asked a question twice, nearly all a *live-written* AI question re-asking a recruiter question (often Roman vs Devanagari Hindi); every candidate on an assessment also got the same questions in the same order.
    - **Shuffle** (student-node `aiInterviewPlanner.js`, `seededRandom(session.id)`): order within each tier is random per interview, and comparable-fit questions (±1 fit) for a parameter's must slot are picked at random (jitter `SHUFFLE_POINTS` 10). A weak question never becomes a must. Stable for a given session (a resume replays the same plan). It does **not** read a per-parameter count from the instructions text (e.g. "4-4-2-2"); counts follow the configured parameter weights (v1, since 2026-10-26).
    - **Backup questions — REMOVED 2026-10-12 (DEV + UAT; PROD still has them until the next release).** From 10-08 to 10-12, `map-questions` (`generate_backups`) wrote 1–5 extra questions per parameter at save time (`question_parameter_map.generated`, map v3) and the planner drew them before writing a question live. They were dropped by product decision: they were fixed text that never reacted to the candidate, and a replay on 238 turns of 80 PROD Meesho interviews showed that rewording them with the candidate's earlier answers either hurt (repeats 16.4% → 18.1%, 14% forced, 3% invented) or almost never applied (a strict prompt changed 9% of turns, as most Meesho candidates are freshers). **Now:** fastapi `map-questions` maps, rates and groups twins only (no `generate_backups` / `max_questions` request fields, no `generated` in the response — older callers' extra fields are ignored); admin-node stores no `generated` pool (**map v5**, `max_questions` no longer in the fingerprint); student-node ignores any `generated` pool still stored. Once the recruiter's questions run out — or the config has none, which is most configs (PROD 10-12: 225 of 309 have no recruiter questions) — every turn is written live for the least-covered parameter, with the meaning-based repeat check below. Commits — Development: fastapi `125bab4`, admin-node `bcb8a92`, student-node `1f152d9e`; UAT (cherry-picks): fastapi `45b812b`, admin-node `eb9d57e`, student-node `09cbf1f6`. `--remap` run on DEV (27) and UAT to clear the stored pools. fastapi shipped as a one-file overlay again (`central-llm/fastapi:125bab4-nobackup` DEV, `central-llm/fastapiai:45b812b-nobackup` UAT); DEV student-node is an overlay on the previous image (`student-node:pre-nobackup` kept for rollback) because the shared DEV checkout has diverged and CI stops at `git pull`. **PROD:** ship the three services, then `--remap`.
    - **Repeat check by meaning** on any question still written live: student-node sends `reserved_questions` (planned + asked) and `check_repeat: true`; fastapi judges A/P lists in one LLM call (`_same_as`, 4 s budget `REPEAT_CHECK_BUDGET_SEC`) and regenerates or returns `repeat_of` / `covers_planned`; student-node stores `coversPriorityKey` so a covered planned question is not served again. Embeddings were rejected (domain median cosine 0.8); the LLM judge caught 52/54 strict repeats with 1/40 false positives.
    - **Rollout**: fastapi → admin-node → `node script/backfillAIInterviewQuestionMap.js --remap` → student-node. DEV: 27 configs remapped; UAT: 57 remapped (56 now carry backups, 449 questions). Commits — Development: fastapi `cc72394`, admin-node `7207f69`, student-node `ca40abe7`/`b2dbdca6`; UAT (cherry-picks): fastapi `66317e2`, admin-node `213b101`, student-node `c6fa9155`. fastapi on DEV and UAT was deployed as a one-file overlay (`COPY routers/ai_interview.py`) on the running image.
    - **PROD audit 2026-10-12 (after the 10-09 PROD release):** 52 interviews (50 Meesho), 0 exact or same-bank-question repeats; the bug above (live AI re-asking a recruiter question) fell from 53 of 54 strict-repeat pairs to 1. What still read as a repeat was (a) **twins** — two *different* recruiter questions a candidate answers the same way ("my car delivery was cancelled" / "the test drive car came an hour late"; "abusive words" / "shouting at you"; "the cooler is not good" / "my fan is not working"), 10 pairs; (b) 3–4 "Say this in Tamil: '…'" drills in one 12-question interview (removed from Meesho's banks on 10-10); (c) 24 live turns that copied a bank question nearly word for word without being recorded as covering it (the meaning check only saw 15 of an 88–192 question bank), so that bank question could still be served later.
    - **Twins, drill cap and copy tracking (2026-10-12, DEV + UAT; PROD pending).** fastapi `map-questions` makes one extra call, `_twin_groups` (`pl/interview-setup`, temperature 0), that groups twins; each member after the first carries `twin_of` (index), and a backup that is a twin of anything before it is dropped like a duplicate. A failed call means no twins, never a failed save. (Asking for twins inside the main rating call was tried and rejected: on the 192-question Meesho L4 bank it merged 173 questions into 46 groups, and a stricter wording found none on L1.) admin-node stores `twinOf` (the group's first question key) — **map v4**. student-node `aiInterviewPlanner.js` `keepOnePerTwinGroup`: per interview keeps one twin per group (the recruiter's language check first, then a recruiter question over a backup, then the per-session draw — so every twin still reaches some candidates) and marks the rest `duplicateOf` the kept one; **at most `MAX_DRILLS` = 2** language drills (`isLanguageDrill`: a quoted line plus say/speak/read/repeat/translate/tell "in <language>" outside the quote). `pendingItems` is now group-based (a question and everything `duplicateOf` it drop once any one is asked; before, the third of a three-question group stayed askable). **Copy tracking:** after a live question is written, `copiedItem` matches it against every pending recruiter/backup question by shared words (≥ 0.85 of the shorter question's words and Jaccard ≥ 0.6, ≥ 3 content words) and stamps `coversPriorityKey`; on PROD data it caught 19/19 English copies with 0 wrong matches over 151 served turns. Translated copies rely on fastapi's `_same_as`, which now receives up to **40** planned questions (`reservedForLiveTurn`: the target parameter's first; was 15) — ~1 s per check, inside the 4 s budget. Measured on 5 PROD Meesho banks: 4–11 twin groups per bank (L2 88 Qs → 6 groups/15 Qs; L4 192 Qs → 11 groups/22 Qs).
    - **Rollout (twins):** fastapi → admin-node → `--remap` → student-node. DEV: fastapi `dfecbb7`+`483dc6d`, admin-node `1464df7`, student-node `a4e0f3a5`+`a17f4350`; 27 configs remapped (9 twin tags / 219 questions). UAT (cherry-picks): fastapi `a921bf5`, admin-node `4ccfa3d`, student-node `ca791e6b`; 61 configs remapped (all with backups, 34 twin tags / 532 questions). fastapi again shipped as a one-file overlay on both (`central-llm/fastapi:483dc6d-twin` DEV, `central-llm/fastapiai:a921bf5-twin` UAT; the previous images are tagged `:pre-twin` for rollback). DEV student-node was built from a clean worktree because the shared `~/api/student-node` checkout had diverged from `origin/Development` (local unpushed commits), which makes the DEV CI `git pull` stop without deploying. **PROD:** ship the three services and run `--remap` (PROD still has backups on only 23 of 309 configs).

- **Parameter-driven progression (rewritten 2026-09-22).** Each role parameter is apportioned its own share of the question budget from the admin's **weights**, and `nextParameter` rotates on how far each one is through *its own* allowance — not on raw counts. The interview ends on: all parameters covered, time up, the question cap, or trailing refusals (disengagement). See *Question apportionment* below for why the old least-covered rotation systematically short-changed whichever parameters the admin listed last.
- **Communication & Language is a locked, weighted parameter (updated 2026-09-10).** Every AI Interview config contains the canonical `communication` parameter, shown to recruiters as **Communication & Language**, at 20% by default. Corporate v2 keeps its delete icon visible but disabled, allows its weight from 0–100, and prevents changes to its name/description. The configuration supports at most six evaluation parameters total: this locked row plus up to five role parameters. AI suggestions preserve the existing locked row, discard every suggested parameter whose name contains `communication` (including `Communication and Influence` or `Technical Communication`), and take only the first four remaining role parameters; a recruiter may add the sixth parameter manually. This broad name filter is intentionally temporary: influence and technical communication may later return as independently weighted competencies once they use names that clearly distinguish them from the platform's communication score. Manual Add Custom Parameter disables at six. Communication is excluded from question rotation — reliably so only from 2026-09-22; before that the exclusion keyed on an `id` of `communication` alone, so legacy configs carrying the name without that id were interviewed like a role parameter (see *Question apportionment* below). Its score is the mean of the available Pronunciation & Intelligibility, Fluency & Pace, Language Proficiency, and Clarity & Conciseness scores; missing measurements are omitted rather than scored as zero. Its `/5` star rating is `round(score / 20)`. The PDF uses three plain-language outcome bands: below 40 — “Communication skills were below average across the interview.”; 40–69 — “Communication skills were average across the interview.”; 70+ — “Communication skills were above average across the interview.” The old “Measured across all spoken answers.” supporting line and qualitative labels such as Weak/Strong are not shown. The final score applies the configured Communication weight exactly once. At 0%, all Communication metrics remain calculated and reported while the role score supplies the full overall score. No schema migration was required because config and score detail are JSONB. DEV + UAT live; PROD pending.
- **One recruiter instruction field and one canonical DB column (updated 2026-09-10).** Admin v2 and Corporate v2 expose one **Instructions for this interview** textarea and send one `interviewConfig.instructions` value. Admin-node stores it in `assessment.ai_interview_config.interview_instructions`; student-node reads that value once and supplies it to both `generate-question` and `score-final`. FastAPI's stage filters still apply: question generation uses topics, sample questions, order, tone, and wording while final scoring uses evaluation, weighting, pass/fail, verdict, and report directives. Core scoring integrity/anti-cheating rules remain non-overridable. Migration `20260910041550_ai_interview_unified_instructions` backfilled legacy configs, preserving distinct old question/scoring guidance by combining both values. The old `question_guidance` and `scoring_guidance` columns remain read fallbacks only; all new writes use the unified column. Both v2 creation flows store the primary and optional second language in the existing `stage_config` JSON, force Hinglish to primary-only, and preserve the locked Communication parameter at its configured weight (20% by default). DEV + UAT live; PROD pending.
  - **The warm-up (opening) question gets the instructions too (2026-09-28).** `startSession` builds the warm-up `generate-question` request separately, and it never sent the recruiter's instructions, so directives aimed at the opening turn (e.g. "brief the role first") were ignored on turn 1 only. It now sends `question_guidance: config.interviewInstructions` with `is_warmup: true`. FastAPI already accepts that field and applies only the opening-turn parts; the rest of the interview is unchanged. student-node `87bf4f94` (Development); UAT cherry-pick `a1da0d18`, deployed 2026-09-28. DEV + UAT live, PROD pending.
- **Hinglish is primary-only, with language-isolated turns (updated 2026-09-11).** In Admin v2, choosing Hinglish clears and disables the secondary-language control, and the payload adapter forces `secondaryLanguage=null`. Each generated question must now be wholly English or wholly conversational Hindi rather than mixing both languages inside one question. The recruiter specifies the desired English/Hindi distribution in the open-ended Instructions field; when no percentage is supplied (and the instructions name neither language), student-node enforces the platform default of **70% English turns first, then a 30% Roman-Hindi block last** (updated 2026-09-16 — previously the model was asked to "balance" turns, which UAT data showed drifted anywhere from strict alternation to 12-turn all-English interviews once any free-text instruction was present). Hindi is displayed as easy-to-read Roman Hindi for the candidate, while a separate hidden Devanagari `speech_text` for the same question is sent to TTS to avoid Roman-Hindi pronunciation ambiguity. Candidate v2 consumes that separate `speechText`, forwards `questionLanguage`, and FastAPI sends `language_code=hi` only for Hindi turns. If the model returns Roman Hindi in both fields, FastAPI now repairs the hidden speech text through Sarvam's `/transliterate` API (`en-IN` → `hi-IN`, spoken form) before validation and TTS; for example, `badlav` becomes `बदलाव`. The Roman display is never changed. Questions start directly even when their language changes: scheduled and hesitation-driven language-switch bridges, generic acknowledgements, and final-question wrap-up preambles are suppressed. Proper nouns, role titles, brand names, and necessary technical terms may remain English inside a Hindi turn. Candidate responses may mix Hindi and English naturally: the frontend preserves `hinglish` as a distinct STT signal, FastAPI routes it to Sarvam `language_code=unknown` with `mode=translit`, and pure Hindi remains pinned to `hi-IN`. Live captions remain immediate, but on submit every Hinglish answer is transcribed again from the complete local recording and the non-empty batch result becomes the stored answer; this gives the recognizer full-answer context instead of relying on phrase-final live segments. Deepgram/Azure delivery telemetry maps the distinct Hinglish signal back to Hindi-compatible provider codes. Other languages keep their existing recovery-only batch behavior and routing. This display/TTS split applies only to Hinglish; all other configured languages retain their existing behavior. DEV + UAT live; PROD pending.
- **Two-language STT cannot leak a third Indic script (2026-09-09).** Pairs outside Deepgram's multilingual set (for example English + Tamil) use Sarvam `language-code=unknown`, whose auto-detector considers every supported Indic language and occasionally emitted words in an unconfigured script. FastAPI now filters both Sarvam live segments and batch-recovery transcripts before they reach the browser or database: Latin is retained for English/technical terms, while Indic characters survive only when their Unicode script belongs to the configured primary or secondary language. For English + Tamil, Tamil survives and Telugu/Kannada/etc. are removed; the same boundary is generic across Hindi/Marathi (Devanagari), Bengali, Punjabi, Gujarati, Odia, Tamil, Telugu, Kannada, and Malayalam. This prevents third-script contamination but cannot distinguish romanized third-language speech from English because both use Latin characters. DEV + UAT live; PROD pending.
- **Per-question language state hardens dynamic generation (updated 2026-09-11).** Each generated interaction stores `questionMetadata.questionLanguage`. Student-node sends the ordered language history and current per-language counts on every subsequent generation call, including priority/must-ask questions, so the model can follow unified instructions such as alternating languages or placing one language later without relying on a stateless prompt. An explicit two-language percentage instruction is converted into whole-question targets against the complete configured question budget, including the introduction (for example, 80/20 over eight questions becomes six/two), with simple `last` ordering respected. **Default split (added 2026-09-16):** when a two-language interview (primary + secondary, or Hinglish) has no percentage in its instructions and the instructions name neither language, student-node applies `DEFAULT_LANGUAGE_SPLIT = [70, 30]` with the secondary (Hindi for Hinglish) asked as the final block — eight questions become six primary then two secondary, and the introduction is always in the primary. Free-form instructions that do name a language (e.g. "ask the scenarios in Marathi") are still left to the model. Precedence: explicit `NN%` → free-form naming a language → default 70/30-last. FastAPI's `RETRY OVERRIDE` now states that the forced per-turn language overrides the base LANGUAGE INSTRUCTION for that turn, and the Hinglish rule defers to the QUESTION LANGUAGE STATE block instead of asking the model to balance turns. FastAPI returns an explicit `question_language`, validates the generated display/speech text against the required or selected configured language, and regenerates a mismatch once. If the constrained retry still fails validation, FastAPI logs the exact failed rule names and serves the sanitized non-empty retry with transition metadata removed rather than returning a mid-interview 502. Every question starts directly without a language transition sentence, acknowledgement, recap, or scene-setting preamble. **Superseded 2026-09-22:** the hesitation flow no longer records a language-adherence mismatch, and an answer in the other configured language no longer triggers a re-ask or a switch — see the answer-language bullet below. The explicit "I can't follow English" hesitation path still exists and still switches once per session; it simply carries no penalty. No switch can leave the configured primary/secondary boundary. A Hinglish-to-Hindi hesitation switch remains in Hinglish generation mode so the candidate sees conversational Roman Hindi while TTS receives the separate Devanagari speech text. Candidate UI changes must deploy through the v2 target `assessment-react-v2` / `candidate-assessment-journey-v2`; the legacy `assessment-react` target does not serve this journey. DEV + UAT live; PROD pending.
- **A recruiter's required question keeps its facts (2026-09-23, DEV + UAT; PROD pending).** `QUESTION_STYLE_RULES` caps every turn at 25 words and says *"cut context and preamble until it fits"* — right for questions the model writes itself, wrong for one a recruiter wrote. The must-ask prompt told the model to preserve every product, brand and scenario, then appended that rule, and the rule won. Real case on UAT: the recruiter's 55-word scenario (*"A customer bought a Bajaj mixer grinder from Amazon eight months ago. It has been making a loud noise for three days when using the second jar … lives in Lucknow and has the invoice. What information do you already have, and what will you ask next?"*) was asked as *"In this Bajaj mixie case, what do we know now? What will you ask next?"* — about a case the candidate was never told. All 11 UAT renderings of that question had been compressed since 2026-09-10; that one kept only the tail. (The same rule once ate the role title out of greetings — see `_role_title_rule`.) **Fix:** `RECRUITER_QUESTION_OVERRIDE`, injected into the must-ask prompt only and as its **last** instruction before the JSON spec (in these prompts the nearest rule to the end wins, and the Hinglish final check repeats the 25-word limit). It lifts the 25-word cap and the one-thing-at-a-time rule for a required question: keep every fact and both asks, two short sentences allowed (situation, then question), shorten only filler, never say "this case"/"the jar" without saying what it is, keep the SIMPLE WORDS rule. AI-generated questions keep the 25-word cap. **Measured** on the identical payload, 7 facts in the scenario: before — English median 3/7, Malayalam median 1/7, 0/8 complete in either (the old prompt's worst Malayalam output was the reported bug verbatim); after — 7/7 in both, and on the live services after deploy **16/16 runs kept all 7 facts** (DEV 8/8, UAT 8/8). A 17-word recruiter question stayed 17 words, so short questions are not padded. Trade-off: scenario questions are now spoken at roughly the recruiter's own length (English median ~46 words vs ~21), split into two sentences. **UAT landed via cherry-pick branch `uat/recruiter-question-context`** (`af1f00d`), because `Development` also carried the DEV-only on-call interview commits (`0fe7b3a`, `7ce8d51`, `447702b`); the UAT image was verified to contain none of them. Expect this change to arrive again from `Development` at the next full promotion — identical content, so it should merge cleanly. DEV `4505022`.
- **A required recruiter question is asked on its own unless its pair is on the same subject (2026-10-13, DEV + UAT; PROD pending).** UAT e35fffe6 (Jershini): served "trading platforms (NEST)?", the model asked "…NEST, and do you have NISM VIII?", only NEST was marked asked, so NISM came again and the candidate said "I already answered". Causes: the 09-23 length override also switched off "ask ONE thing at a time" and said "keep both asks", and the turn's instructions listed every recruiter question. Now: (1) the override keeps two asks only if the recruiter's own question has two; (2) student-node `guidanceForRequiredQuestion` sends only the required question (+ any offered companion) in that turn's instructions (145 → 6 lines on a Meesho config); (3) `combinableWith` offers ≤ 2 companions — same parameter + language, both save-time `evidence` 1 (quick factual checks; 2 = opinion is never combined), not twins — as `combine_with`; (4) fastapi `_same_subject_companion` (temperature 0, `pl/interview-repeat-check`, 4 s budget; any failure = ask alone) approves at most one; the prompt then joins it with "and" and keeps its facts; otherwise "Ask ONLY this question"; (5) the folded-in question is marked asked: `combined_question` (model report, else checked against the asked text) + `mergedItems` word match → `questionMetadata.mergedPriorityKeys`. Dry run (real model, 5 runs each): NEST+NISM and two-wheeler+licence combine 5/5; two-wheeler vs night shifts and location vs years/field travel stay separate 5/5; scenario turns 0/5 merges. Commits: student-node Development `ccd24509`+`5cea9f38` / UAT `40c0f6f4`; fastapi Development `bed677b` / UAT `91109fa`.
- **The per-turn question language is now ENFORCED, not suggested (2026-09-23, DEV + UAT; PROD pending).** student-node computes the 70/30 primary/secondary split and sends the language each turn must be asked in as `required_question_language`. It was advisory in practice: **five UAT interviews on a byte-identical config** (English + Malayalam, 12 questions, same 9-question recruiter bank, same `interview_instructions`) produced secondary shares of **4, 0, 1, 1 and 1 out of 12 where 4 was due** — same inputs, different outcomes, i.e. model nondeterminism against a prompt that argued with itself. Two independent faults: (1) **every prompt built its language instruction from `req.language` — the interview's PRIMARY — even on a turn required in the secondary**, so the model read "write in English" in `_language_rules`, again in `_language_reminder` (which sits immediately before the JSON spec, the strongest position), and a third time in the must-ask RULES block ("Render the ENTIRE question faithfully in {req.language}"), against a single mention of the requirement in the QUESTION LANGUAGE STATE block; (2) **validation checked self-consistency, never compliance** — `_question_language_violations` compared the text against the language the model *declared*, so an English question declared English passed cleanly on a Malayalam turn, and the retry then did `required = declared if declared in options`, re-forcing the model's own choice so a retry *triggered by* ignoring the requirement went on to cement the language it had ignored it for. **Fix:** `_effective_question_language(req)` resolves the per-turn language once (`required_question_language` when it is one of the configured options, else `req.language`) and every prompt path uses it — reframe, must-ask, greeting, main probing, the `Language:` summary lines and the must-ask render rules. Validation gains a `required_language` violation when the declaration differs from the requirement, and the retry forces the orchestrator's language. **Hinglish is deliberately exempt** — its rule set describes the code-mixing mode itself and its per-turn English/Hindi choice already rides the language-state block; redirecting it to the plain Hindi rules would discard the Roman-Hindi spelling and script work. **Why this interview was hit hardest:** with 9 admin questions the priority drain covers turns 2-10 and the secondary block falls at 9-12, so most secondary turns went through the must-ask path — the one that hardcoded the primary an extra time. In all three bad runs Malayalam appears exactly once, at turn 12, the first turn after the priority questions ran out. **Residual limit:** enforcement is still generate → validate → retry once → serve whatever came back, because terminating a live interview is worse; a stubborn model can still slip through and the `Serving generated question after language retry failed validation` warning is how to spot it. Test `tests/test_required_question_language.py` also asserts `_language_rules(req.language)` / `_language_reminder(req.language)` appear nowhere, so the contradiction cannot creep back. `fastapi-ai-engine` only — DEV `1b569e6`, UAT `e90a232`. **Verified 2026-09-23 on UAT** by replaying turn 9 of the failing interview directly against `/ai-interview/generate-question` (same 9-question recruiter bank, 8 English turns in history, `required_question_language: Malayalam`, served via `must_ask_question`): **10/10 came back in Malayalam script** with brand names intact, where the same slot had come back English in every bad run; control turns requiring English 5/5 English; zero `language retry failed validation` warnings. A real bilingual sitting is still the final check.
- **Candidate journey v2: TTS routed per interview, and the progress rail fixed (2026-09-23, UAT live; DEV blocked — see below).** Three defects in `assessment-react-v2`, which IS the app real candidates use (`assessment.uat.pluginlive.com` proxies `/candidate-assessment-journey/v2/` → :3015, `/` → :3006 legacy). (1) **TTS routed per line, not per interview.** `interviewSpeech()` and the BFF `app/api/assessment/ai-interview/tts/route.ts` sent only `language`, never `languages`, so an English+Malayalam interview took ElevenLabs for its English turns and Sarvam for its Malayalam ones — **the interviewer's voice changed between questions**. `startSession` already returns `interviewLanguages`; the panel now holds it and both hops forward it. (2) **The progress rail trailed a full turn.** It reads `assessmentProgress().visited`, and `visited` is only set by `commitCurrent`, dispatched from `onTurnComplete` — i.e. *after* the answer. So it read **0 while question one was being answered** and 11 of 12 on the last, then snapped to full at module close, which reads as the interview ending with questions to spare. A new `onQuestionAsked` fires as each question is PUT to the candidate and the host commits then; an interview question the candidate is *hearing* has happened, unlike a navigable module where the question in front of you genuinely is not done. (3) **A reframe spent a question slot.** `onTurnComplete()` fired before the response was inspected, so a reworded question advanced the cursor; over 12 questions one reframe exhausted the rail early. Now gated on `!data.question?.isReframe`, matching what the legacy app always did. **What counts, definitively:** a new question creates a row and counts; a **reframe** does not (student-node UPDATEs the interaction in place, leaves `candidateResponse` null and returns the SAME `interactionId` with `isReframe: true`, so `totalAnswered` never moves) and is deduped client-side on that id; a **silent re-ask** never reaches the server at all (the panel re-asks locally via `askTicket` and returns before submitting). There are exactly **two** `aIInterviewInteraction.create` calls in student-node — the warm-up and the next question — everything else is an UPDATE. Verified by replaying the panel's real callback order through the real reducer: rail reads 1/12 → 12/12, unchanged by a reframe at Q5 and a silent re-ask at Q8, 12 interactions for 12 questions.
- **v2 top-bar number now counts the question being asked too (2026-10-08, DEV + UAT; PROD pending).** The 2026-09-23 fix covered the sidebar count and the header *bar*, but the number beside the header bar (`take/page.tsx`, `.exam-hdr-progress .track-count`, and the Mix & Match module list in the top bar) still read `counts.attempted`, so on PROD it showed **0/12 while question one was asked and 11/12 on the last** (confirmed from a PostHog replay of a 12-question PROD interview, 2026-10-07). It now uses `trackCount(assessment, counts)` like the sidebar: the AI Interview counts asked questions, every other module still counts answers. Guard test `src/app/assessment/take/page.test.ts`. Development `eb7a63f`, UAT `da9cf64` (built on the UAT box, no DEV URLs in the bundle).
- **⚠ One open v2 issue (2026-09-23): the DEV build of `candidate-assessment-journey-v2` is blocked by untracked work-in-progress in the shared checkout.** `.dockerignore` excludes `node_modules`/`.next`/`.git`/env files but **not untracked sources**, and Next type-checks the whole `src` tree, so `src/lib/proctoringEnvironment.ts` (untracked, emits `"split_screen"` which is absent from the committed `ProctoringEventType` union) fails the build: *Type error: Argument of type '"split_screen"' is not assignable*. Nothing imports it; it fails anyway. `auto_deploy.sh` left the old container running, so DEV serves fine — it is simply stuck on the previous build until that file is committed or removed. UAT's checkout is clean, which is why UAT deployed normally. **Correction (same day):** an earlier revision of this entry also claimed a reframed question is never spoken in v2, on the reasoning that the speak effect is keyed on `[camera, askTicket, liveQuestion?.interactionId]` and a reframe reuses the interactionId. That is **wrong** — the turn handler bumps `setAskTicket((t) => t + 1)` unconditionally after `setLiveQuestion`, on every non-complete response including a reframe, so the effect re-runs and the reworded question IS spoken. No such bug exists.
- **v2 progress NUMBER also counts the asked question (2026-09-24, DEV + UAT; PROD pending).** The 2026-09-23 fix above corrected the rail's **bar** (`counts.visited`), but the number beside it in `AssessmentTrack.tsx` read `counts.attempted` — answers, which for an interview only move when a turn ends — so it still showed **0/12 while question one was being asked**. `trackCount(assessment, counts)` in `src/app/_mock/exam.ts` returns `visited` for the AI Interview and `attempted` for every other module (answers are still the right count there, and the Finish/Submit dialogs' "X of Y answered" stay on answers). v2 `b973f99`, UAT merge `a8396d3`. **DEV build note:** the shared DEV checkout still carries another session's untracked proctoring sources, and `deploy.sh`'s `git stash` would also sweep its tracked WIP, so this DEV deploy was built from a clean worktree of `origin/Development` using `deploy.sh`'s exact steps (`.env.dev`→`.env.prod`, `docker buildx build`, static-chunk retention, restart). The same UAT merge carried the pending submit/mic work (`537a550`, `753641a`, `603dd80`, `35cb69a`; student-node `7f14bb96` deployed to UAT first, as that work requires).
- **Language switch applies to any two-language interview.** `canSwitchLanguage` allows any configured primary/secondary pair (Hinglish, English + Malayalam, English + Tamil…), not just Hinglish; a comment in `applyLanguageSwitch` claiming otherwise was corrected 2026-09-24 (student-node `b15eb3c7`, comment only). Trigger is an explicit statement of language difficulty quoted verbatim by the model, twice for the same target (first = same-language re-ask); pauses, silence, short answers or answering in the other language do NOT switch. **The quote must be the candidate's own words** (fastapi `_sanitize_language_change`, 2026-10-12, DEV + UAT): ≥ 60% of its words in the last answer, and not the question read back (whitespace tokens, so Indic words are not split). On 10-10, 12 of 13 PROD events quoted the recruiter's role-play line `A customer says, "Mujhe English samajh nahi aati"` — also an example in the detection prompt.
- **"Hindi or the required regional language" means the second configured language** (`resolveRegionalLanguage`, 2026-10-12, DEV + UAT): resolved in the guidance, the must-ask question and the planner's language binding. Read literally, an English + Tamil interview asked a Tamil-only candidate to answer in Hindi (PROD 2026-10-07).
- **TTS provider is routed by language, not vendor preference (2026-09-22, DEV + UAT backends; the candidate app is NOT on UAT — see below).** A real regional interview came back unintelligible. The cause was not the generated text: `/tts` tried ElevenLabs first for *every* language, and ElevenLabs answers **200 with phonetically-approximated audio** rather than erroring — so Sarvam Bulbul, added on 2026-09-12 precisely to speak Indic, **never ran** while the ElevenLabs key was healthy. It is healthy again (tier raised `payg` → **`creator`**, 83,230/121,000 chars), so that September fix had been silently inert ever since; it only ever helped because the quota was exhausted at the time. Three faults compounded in the ElevenLabs step: (1) `eleven_flash_v2_5` declares only **hi, ta, en** of the Indic set — not te, kn, ml, mr, bn, gu, pa, or (verify with `GET /v1/models`); (2) every config's voice is a **Hindi** voice — `CpLFIATEbkaZdJr01erZ` "Payal" (141 PROD / 253 UAT configs) and `RABOvaPec1ymXz02oDQi` "Anika" (47/43), both `verified_languages: ['hi']`; (3) `language_code` was sent only when the language was literally `"hindi"`. **On top of that the candidate app never sent a language at all** — `tts()` posted only `{text, voice}`, so the backend fell back to sniffing the text for Devanagari and labelled every Kannada/Tamil/Malayalam question "English". That second bug meant even a working Sarvam fallback would have been asked for the wrong voice. **Measured** (same 200-char question per provider, transcribed back with Sarvam `saaras:v3`, scored against source — Flash / Bulbul): English 100/100, Hindi 100/100, Tamil 100/99, Marathi 100/100, Telugu 97/100, Kannada 93/100, Bengali 92/100, Gujarati 91/100, Punjabi 90/100, Odia 80/100, **Malayalam 51/100**. Latency: Flash ~0.6 s English / ~1.0 s Kannada vs Bulbul ~2.0 s / ~3.0 s; both handled 10 concurrent requests with zero errors, so the gap is per-request throughput, not load. `eleven_v3` scores 100% on everything except Odia (not supported) but takes **4–5 s per line**, ruling it out as a primary. **The routing:** `_tts_plan(language, languages)` decides from the interview's whole configured language set — all of {english, hindi, hinglish, tamil} → `eleven_flash → sarvam` (+ `deepgram` only if all-English); anything else → `sarvam → eleven_v3`. Per interview, not per line: a bilingual English+Kannada interview routed per line would open in one provider's voice and switch to another's partway through (PROD has English+Telugu and English+Malayalam configs; UAT has English+Marathi, English+Malayalam and Kannada+English). **Marathi sits on the Sarvam side despite measuring 100% on Flash** — it is not a declared Flash language and only scores well because it shares Devanagari with the Hindi voice; that is script luck, not support. Fallbacks are language-aware: `eleven_flash` is deliberately absent from the regional plan (fast-and-wrong is the defect), Deepgram is unreachable outside an all-English interview (Aura has no Indic at all), an ElevenLabs step is skipped when the model does not declare the language, and when nothing can speak it the endpoint returns **503** — `speak()` in the candidate app catches a TTS error and renders the question text on screen, which is recoverable. Files: `fastapi-ai-engine/routers/ai_interview.py` (`_tts_plan`, `_tts_elevenlabs`, `_tts_sarvam`, `_tts_deepgram`), `student-node` `startSession` (new `interviewLanguages` from `configuredLanguages(config)`), `Assessment-React` `aiInterviewAPI.tts()` + `interview.js`. **Verify a TTS change by transcribing the mp3 back, never by timings or byte counts alone.** PROD exposure before the fix was modest — 50 Hinglish + 5 Hindi + 4 Marathi configs were fine; ~9 Tamil were degraded and 2 (Telugu, Malayalam) were broken.
- **UAT landed in two steps; the candidate app went via a cherry-pick branch (2026-09-22).** `fastapi-ai-engine` (`7b1e5e8`) and `student-node` (`851f9ec8`) promoted by ordinary merge. `Assessment-React` could **not** be merged: its `Development` carried five unrelated commits UAT lacked, including `18bb2ec feat(auth): keep the session alive with the new refresh-token flow` — one half of an 11-repo feature that is DEV-only and whose UMS counterpart (`POST /user/token/refresh`, `user_management.refresh_tokens`, `LOGIN_TOKEN_EXPIRES_IN=2d`) is not on UAT; merging would have installed refresh interceptors pointing at an endpoint UAT does not serve. Instead the two candidate-app commits were cherry-picked onto branch **`uat/ai-interview-tts-routing`** (from `origin/UAT`) and fast-forwarded into UAT as `4ccf1f7`. **This is a deliberate exception to the no-cherry-picks promotion rule**, taken because the alternative shipped an unsafe auth change; the branch is pushed as the record. Expect the same changes to arrive again from two lineages when `Development` is next merged into UAT — the content is identical, so it should resolve cleanly, but check. Verified on UAT: bundle contains `interviewLanguages`, **zero** `*.dev.pluginlive.com` URLs, **zero** `sessionRefresh`/`token/refresh` symbols, and a headless load of `/assessment/start/<bogus>` returns HTTP 200 with `#root` = "Invite link invalid" and **0 pageerrors**. **Which app serves the candidate journey — measured, not assumed:** `assessment.uat.pluginlive.com` proxies `/candidate-assessment-journey/v2/` → :3015 (`candidate-assessment-journey-v2`) and `/` → :3006 (legacy `assessmentreact`). The AI Interview sessions run on UAT on 2026-09-22 went through the **legacy** app: the v2 container logged no traffic at all that day, and the `/ai-interview/tts` calls reached FastAPI from `172.17.0.1` (browser-direct through nginx) rather than from the v2 container's own IP, which is what its server-side BFF would produce. So for AI Interview the earlier blanket note that "the legacy `assessment-react` target does not serve this journey" does **not** hold on UAT — the legacy SPA is the one under test. `assessment-react-v2` has its own TTS path (`src/lib/liveExam.ts` → `src/app/api/assessment/ai-interview/tts/route.ts`) which has **not** been updated for language routing and will need the same change before that journey is used for regional interviews.
- **Question apportionment: per-parameter allowances by weight (2026-09-22, DEV + UAT; PROD pending).** The per-parameter plan could not fit the question budget, in **every one of the 271 production configs**. `questionsPerParam` was `max(2, ceil((maxQuestions - 1) / paramCount))`: `ceil` rounds each parameter's share **up** (7 questions over 5 parameters asked for 2 each, i.e. 10), and the floor of 2 raised it again regardless of what was affordable. Overflow ran **+1 to +7**; the default shape — 8 questions, 5 parameters — planned **11 turns against a cap of 8**. `Math.min(maxQuestions, plan)` inside `totalExpected` hid it, so the candidate-facing "Question X of 8" was always right and nothing ever looked broken. Three consequences, all quiet: (1) `isInterviewComplete` needed a number the budget could not fund, so it **never fired** — **2 sessions out of 227** ended `all_parameters_covered`, the other **225** ran out of questions; (2) the truncation landed on whichever parameters the admin typed **last**, because the rotation broke count ties by list order — **184 of 195** complete PROD interviews share the shape **2,2,1,1,1**, the first two parameters carrying twice the evidence of the last three with nothing in the report saying so; (3) per-section progress totals were the unaffordable number, summing to 10 or 11 against a real budget of 7. **What replaced it:** `student-node/app/helpers/aiInterviewQuestionBudget.js` (new) apportions the budget across parameters by the admin's **weights**, largest-remainder (Hamilton), with a **floor of one question each** while there are enough to go round — a 5%-weight parameter apportions to 0.35 and would otherwise reach the recruiter's report having never been asked about. `Σ allowances === maxQuestions - 1` exactly, so `totalExpected` is simply `maxQuestions` and coverage is reachable. `nextParameter` rotates on `asked / allowance`, so a parameter owed 3 is picked ahead of one owed 1. Real PROD config (8 questions; 29/23/14/14 after Communication is filtered) went from **2,2,2,1 ending `question_cap_reached`** to **3,2,1,1 ending `all_parameters_covered`**, still 8 turns. **Depth follow-ups were also unbounded** — the `wantFollowup` branch returned `lastParam` unconditionally, skipping the allowance test `nextParameter` applies, so a parameter at quota could take one more question while another was still short (shapes `3,2,1,1` / `3,1,1,1,1`: 3 sessions on PROD, 9 on UAT, **10 of 12 with a follow-up on the overflowing parameter**). A follow-up is a question *about the same parameter*, so it now spends one of that parameter's own apportioned questions (`lastParamHasAllowanceLeft`), and the fairness guard counts parameters **still owed a question** rather than only untouched ones. **Practical limit worth knowing:** with 8 questions and 5 parameters the floor of one consumes 5 of the 7 available, leaving weight only **2 questions** to allocate — `50/20/10/10/10` and `80/5/5/5/5` both collapse to `3,1,1,1,1`. Weight only becomes expressive when `max_questions` comfortably exceeds the parameter count (at 15 questions, `50/20/10/10/10` gives `7/3/2/1/1`). Median PROD interview is 511s over 8 turns (~64s/turn, p90 865s), so a 12-question interview fits the common 900s cap at the median but would start hitting `time_up` at p90 — raise `interview_duration` alongside `max_questions`. Files: `aiInterviewQuestionBudget.js` (new), `aiInterviewHandler.js`, `aiInterviewLanguage.js`.
- **The locked Communication parameter is now recognised by name as well as id (2026-09-22, DEV + UAT; PROD pending).** Communication is derived from delivery telemetry across every spoken answer, so it must not spend a question in the rotation. `isCommunicationParameter` recognised only an `id` of `communication` — but the wizard has also written the locked parameter as an ordinary `param-N` id carrying the display name the report renders it under, **"Communication & Language"**: **15 such configs on PROD, 5 on UAT**, all created between 2026-07-01 and 2026-09-08. In that shape it behaved as a role parameter twice over — it **consumed interview questions**, and because `communicationParameter()` found no match it fell back to the **20% default**, so the delivery-derived Communication was blended in *on top of* the admin's own 30–35%-weighted LLM rating of the same competency. No stored report is wrong: the telemetry Communication row only began appearing on 2026-09-10 (24 of 326 reports carry it) and the 10 scored reports on those configs all predate it — but the next attempt on any of them would have double-counted. The matcher now tests an **exact-name set** (`communication`, `communication & language`), deliberately **not** a substring: "Collaboration & Communication", "Stakeholder Communication", "Communication & Clarity", "Written Communication Clarity" and ~20 other communication-flavoured names in production are genuine role parameters that keep their questions. "Communication & Language" is the only name the locked parameter is stored under, in every environment. Going forward the name is not load-bearing — **every config created from 2026-09-10 onward carries `id: "communication"`** (21 PROD, 40 UAT) and none before that date did; the name match exists solely to rescue the legacy window. Real PROD config (12 questions; 30/30/25/15) now interviews three parameters at **5/4/2** instead of four at 4/4/3/1, and blends Communication at the configured **30%** rather than the 20% fallback. File: `student-node/app/helpers/aiInterviewCommunication.js`.
- **Answer language: measured across the sitting, capped once (rewritten 2026-09-22, DEV + UAT; PROD pending).** The per-turn reject-and-retry check was **removed entirely**, along with its multiplier. It asked a yes/no question ("was THIS turn in the expected language?") and on PROD was wrong **4 times in 10**: it flagged an English answer as English-*and*-mismatched, flagged another English answer as `"Other"`, flagged a five-word "I'm not understand your question", and flagged a candidate for answering in the exact language a generated question had just instructed him to use. Each false positive cost the candidate a forced retake (~60s of a timed interview), a permanent score penalty, and the audio of the flagged attempt — the retake overwrote it on the same object key. One candidate was bounced twice and never got an answer accepted at all. **What replaced it:** (1) *Nothing happens live.* The answer is always accepted as spoken — no rejection, no retry, and the interview no longer changes language in response to an answer; the configured primary/secondary distribution is followed as planned. (2) *score-turn returns a concentration, not a verdict* — `off_language_percent` (0–100), the share of an answer's **substantive** content not in the language that turn was asked in. Proper nouns, brands, technical terms and single borrowed words are 0–5%, so a mistranscribed token is two percent rather than a breach; unlike counting characters it also sees **romanised** regional language, which wears the Latin alphabet. It is stored per turn under `aiEvaluation.scoring`, so aggregating costs no extra LLM call. (3) *One number decides the penalty* — `sessionLanguageProfile` computes a **word-weighted off-language concentration** across every judged answer, and **≥ 40% caps `overall_score` at 49** (top of Borderline). A **ceiling, never a multiplier**: it cannot compound, cannot stack with itself, and leaves score and verdict agreeing. This replaced an interim two-gate rule (binarise each answer at 40%, then require half the answers to cross it) which ruled on the wrong quantity — five answers at 90% (41% of all content off-language) went free while six answers at exactly 40% (22% of content) were capped, punishing the milder candidate. A long off-language answer now outweighs a short one. (4) *The expectation is the question's own language, for every interview* — a secondary-language question answered in the secondary is **compliance**, which is precisely what the old check got backwards. **Hinglish is not special:** English and Hindi are separate languages there too, so a Hindi turn expects Hindi and an English turn expects English, and answering an English turn in Hindi is off-language like any other mismatch. `classifyAnswer` survives only as a fallback for turns carrying no scorer signal (sessions predating this, or a failed score-turn call); it proves a non-Latin script by counting Unicode blocks and declines to guess on Latin, so it can only ever under-report. The report states the number the penalty used — e.g. *"About 100% of what the candidate said was in a language other than the one asked (11 of 11 answers). Languages used instead: Tamil (11)."* — and never names the expected language as the one used instead. **Known limitation:** a non-Latin-script requirement cannot be enforced against a Latin answer; that reads as unknown, never as a breach. Files: `student-node` `aiInterviewLanguageProfile.js` (new), `aiInterviewCommunication.js`, `aiInterviewHandler.js`; `fastapi-ai-engine/routers/ai_interview.py`. **The two services must deploy together** — student-node reads a field fastapi must be returning. Thresholds are reasoned, **not yet calibrated against live model output**; a UAT run of real transcripts is the intended calibration step.
- **Initial loading copy (2026-09-10).** Candidate journey v2 displays “Your interviewer is preparing your interview.” while the first question is being generated; the existing “preparing the next question” wording remains reserved for transitions after an answered turn. DEV + UAT live; PROD pending.
- **Admin-configurable question count (2026-07-17).** `ai_interview_config.max_questions` (integer, default 8, DB migration `Assessment OTP Invite/20260717T142616Z__ai_interview_max_questions.sql`) — admin sets the total question budget (incl. intro) on the create form, range **8–15**, default 8. Fixes: previously the total was hardcoded at `MAX_TOTAL_QUESTIONS = 8` AND further gated by `paramCount * QUESTIONS_PER_PARAM(2) + 1`, so e.g. a 3-param config capped at 7 regardless, and admins who listed several questions in "Question guidance" saw only ~5 actually asked (intro + follow-ups ate the rest of the 8-slot budget). `resolveQuestionBudget(config, paramList)` in `student-node`/`student-node-calcq`'s `aiInterviewHandler.js` now: clamps `maxQuestions` to `[8,15]`; scales `questionsPerParam = max(2, ceil((maxQuestions-1)/paramCount))` so the round-robin has enough slots to actually reach the cap before `isInterviewComplete` fires early; sets `totalExpected = maxQuestions`. **`questionsPerParam` was removed on 2026-09-22 — that formula could not add up and is superseded by weight apportionment; see *Question apportionment* below.** Threaded through `nextParameter`/`isInterviewComplete`/`sectionProgress` (now take `questionsPerParam`/`totalExpected` params) and every call site: `startSession`, the reframe path, `submitTurn`, `completeSession`, the scoring cron (`runScoringForAssignment`). `admin-node` persists `maxQuestions` (clamped) on all 3 config-insert paths (sync/async assign, `saveDefinition`) + `getDefinition`. `admin-react`'s `CreateAIInterview.js` has a new "Number of questions" field (8–15, default 8) beside Max duration, plus a hint on the Question-guidance box ("up to 12 questions — extras may not all be asked", since intro+follow-ups also consume the budget). `Assessment-React`'s "Question X of Y" top-bar pill now reads `progress.totalExpected` (falls back to the section sum, then 8) instead of a hardcoded `min(8, …)`. **Old configs** (no `max_questions` row, or NULL) default to 8 — identical behavior to before this change. **`student-node-calcq`** is a **git worktree of the `student-node` repo** on the divergent `feat/calculation-queue` branch (same remote, same UAT branch) — not a separate deployed service; mirrored the fix there for whenever that branch lands, but nothing to redeploy for it today.

**Follow-up (2026-07-17): follow-ups were still crowding out admin questions.** Real UAT case — `max_questions=12`, 10 explicit questions in `question_guidance`, only 8 got asked. Cause: `resolveQuestionBudget` sized the total correctly, but the depth-follow-up decision (`wantFollowup` in `submitTurn`) had no awareness of how many admin questions needed a slot — 3 of the 12 turns went to follow-up drill-ins (+1 intro), leaving only 8 for the 10 questions. Fix: `countGuidanceQuestions(question_guidance)` (lines ending in "?") + a follow-up budget — `followupBudget = max(0, totalExpected - 1 - adminQuestionCount)`; `wantFollowup` now also requires `followupsSoFar < followupBudget`. With 10 questions in a 12 budget that's 1 follow-up max, so all 10 fit. Also strengthened the FastAPI `question_guidance_block`: when any admin question is still unasked, the model should ask the next unasked one instead of inventing a new question (only invent once all are covered). Applied to `student-node` + the `student-node-calcq` worktree + `fastapi-ai-engine`. **Still probabilistic** (LLM picks *which* unasked question, not code) but the slot math now guarantees the room exists. DEV+UAT live.

**Follow-up (2026-07-18): question_guidance questions now served DETERMINISTICALLY (the prompt-only approach was abandoned).** Real UAT case that forced this — Customer Support / Junior, `max_questions=12`, admin wrote a **structured question bank** in `question_guidance` (6 sections, each `#N — title` / `Q: <primary>` / `Adjacent: <variants>`), and the LLM asked **0 of the 6** primary questions — it invented its own scenarios and self-tagged 7 turns as follow-ups (`isFollowUp: wantFollowup || !!nextQ.is_followup` — the LLM's own `is_followup`, which the follow-up-budget doesn't control). Root lesson: **no amount of prompt tuning reliably makes the LLM ask the admin's questions, especially for non-flat guidance.** New approach in `student-node/submitTurn`: `extractPriorityQuestions(question_guidance)` parses the primaries out of the box — `Q:`-marked lines (multi-line joins until a blank/marker; drops `#` headers, `Adjacent:` labels + sub-bullets, `If experienced/fresher` branches, parentheticals) when `Q:` markers exist, else every question-shaped line (flat-list case). These merge with the explicit `sample_questions` column into one `priorityQuestions` list, and each is **served deterministically before any AI question** — routed through FastAPI's new **`must_ask_question` generate-question mode** so it's faithfully translated to the interview language + lightly smoothed for spoken flow (verbatim would drop an English question into a Hindi interview), preserving the exact concept/term (rotational shifts stays shifts, named brands/scenarios stay), never merged/generalised/turned into a follow-up. Coverage is tracked by a stable `priorityKey` (normalised original) stamped in each served turn's `questionMetadata` — needed because the *asked* text is adapted and can't string-match the original. Drain-before-complete and follow-up suppression both key off `nextPriority` (a pending admin question always beats a drill-in). Files: `student-node`/`student-node-calcq` `aiInterviewHandler.js` (`extractPriorityQuestions`, priority serving, `priorityKey`), `fastapi-ai-engine/routers/ai_interview.py` (`must_ask_question` request field + branch). **`student-node-calcq` NOT updated** for this one (older divergent branch without the priority-serving path; not deployed) — noted for whenever that branch lands. This finally makes admin questions a *guarantee* (they will be asked, in order, all of them) rather than an LLM request. DEV+UAT live.

**Follow-up (2026-07-18): two duplication bugs on top of the deterministic serving.** UAT test runs surfaced: (1) an admin priority question that is itself a plain "tell me about yourself" got asked **twice in a row** — the mandatory warmup already asks for a self-intro, then priority Q1 repeated it. Fix: `extractPriorityQuestions` drops a **bare** self-intro via `isPlainSelfIntro` (short, self-intro-shaped, no extra topic — a self-intro carrying extra content like "…and your last project" is kept). (2) An AI-generated **fill/wrap-up** question re-asked an already-asked one (e.g. earbuds/smartwatch as the *final* question) — the LLM's own anti-repeat slipped on the wrap-up turn. Fix: a code-level near-duplicate guard in `submitTurn` — `questionSimilarity` (Jaccard of stop-word-filtered content words) `>= 0.6` vs every asked question; on a hit for a **fresh** (non-follow-up, non-priority) turn, regenerate ONCE with FastAPI's new **`avoid_question`** field set (steers the model hard off the repeated question). Follow-ups and served priority questions are exempt (they legitimately share wording). Also strengthened the FastAPI FINAL-QUESTION wrap-up directive to forbid re-asking an earlier question. Files: `student-node/aiInterviewHandler.js` (`isPlainSelfIntro`, `questionSimilarity`/`isNearDuplicate`, retry), `fastapi-ai-engine/routers/ai_interview.py` (`avoid_question` field + `avoid_block` + wrap-up anti-repeat). Threshold 0.6 catches near-verbatim repeats (the actual bug) without false-positiving distinct questions (validated: earbuds-repeat = 1.00, unrelated pairs ≤ 0.14). DEV+UAT live.

**Follow-up (2026-07-17): "Question X of Y" flashed a wrong count on load.** `Assessment-React`'s progress state starts as `DEFAULT_PROGRESS` (3 placeholder sections × `total:2` = 6) until `startSession`'s real response replaces it — the pill briefly showed e.g. "1 of 6" for ~1-2s regardless of the actual `max_questions`, before snapping to the correct total. Fixed by hiding the pill entirely (`return null`) while `progress === DEFAULT_PROGRESS` (referential check — `setProgress` always replaces it with a new object, never reuses the placeholder), and again if `totalQuestions` still resolves to 0/falsy. `interview.js`. DEV+UAT live.

- **(Superseded 2026-09-29 by content-based probes — see the planner entry above.) Depth follow-ups (one per parameter).** After each answer, `submitTurn` decides whether to probe the **same** parameter again instead of moving on. It asks a single follow-up when the answer **lacks depth** — a cheap deterministic word-count heuristic (`lacksDepth`, `< 25` words, refusals excluded — no extra LLM call). Guard rails: only on a real parameter (not the intro), **never chains** (the previous turn must not itself be a follow-up → at most one follow-up per parameter), and it is skipped if spending the turn would stop an as-yet-untouched parameter from getting at least one question within the 8-question budget. When triggered, it sends `force_followup: true` to `/ai-interview/generate-question`, which mandates a follow-up that drills into the candidate's previous answer and tags the response `is_followup`.

- **Steering acknowledgement on bad / off-topic answers (human flow).** When the candidate's last answer did NOT engage with the question (off-topic, irrelevant, a non-answer, or a refusal), the interviewer opens the next turn with ONE short, warm steering sentence ("Got it — let's bring it back to your experience with…") *then* asks the next question — instead of barreling straight into it. When the answer engaged normally, no acknowledgement is added. Implemented (2026-06-25) by: (a) student-node `submitTurn` computing `lastAnswerSignal` from the existing `isRefusal`/`lacksDepth` heuristics (`"refusal"` | `"shallow"` | `null`) and passing it as `last_answer_signal` to `/ai-interview/generate-question`; (b) FastAPI adding an `ACKNOWLEDGEMENT` directive to the generate-question prompt that, when `force_followup` is false, tells the model to add the steering acknowledgement for a disengaged last answer (off-topic relevance itself is judged by the LLM from history — no extra call). The two behaviours are mutually exclusive: a refusal already disables `wantFollowup` (so `force_followup` is false and the acknowledgement fires), while a shallow-but-on-topic answer sets `force_followup: true` (drill-in follow-up, no steering acknowledgement — it would double up with the follow-up that already references their answer). The whole spoken turn (acknowledgement + question) is the `question` field returned and TTS'd to the candidate.

- **Interview language — Hinglish is a code-mixed MODE, not a language name (fixed 2026-07-30).** The admin picks "AI speaks in" / "Candidate responds in" on the create form (`admin-react` `CreateAIInterview.js` + `AssessmentSelect.js`), stored as `ai_interview_config.stage_config.{language,responderLanguage}` and passed verbatim by student-node (`config.stageConfig?.language || "English"`) into FastAPI's `generate-question` as `language`. **Bug:** the string "Hinglish" was interpolated into the same single-language template every other language uses — *"Generate the ENTIRE thing in {language}. If {language} is not English, do not switch to English"* — and the **greeting** prompt was worse: *"do not mix in English words except the role title"*. Read literally ("Hinglish is not English → suppress English"), Gemini answered in **pure Devanagari Hindi**. Worse, it **locked in for the whole interview**: `prior_turns` + `asked_questions` are fed back into every later prompt, so whatever script turn 1 landed in became the style anchor. UAT evidence — every sampled Hinglish opening greeting was Devanagari; where turn 1 came out Devanagari **54%** of later turns stayed Devanagari vs **26%** where it came out Roman; session `…122862` ran start-to-finish in pure Hindi (`ठीक है, Vedant, आपने बताया कि…`), even translating work vocabulary (`कस्टमर`, `प्रोडक्ट`, `पॉलिसी`). **This was never a config/TTS problem** — `stage_config` stored `Hinglish` correctly, Sarvam STT was on `translit`, and ElevenLabs `eleven_flash_v2_5` is multilingual; it was purely the prompt, and Devanagari text is what made the TTS voice *sound* pure Hindi. **Fix (`ai_interview.py`, prompt-only — no extra LLM call, no latency cost):** `_language_rules(language)` gives Hinglish its own block — explicit ~50/50 mix with **Hindi carrying sentence structure/connectives and English keeping work/technical/product vocabulary as-is** (never `ग्राहक`/`grahak` for "customer"), plus a hard **Latin/Roman-script-only, never Devanagari** rule with good/bad examples; every other language keeps the original instruction (+ a proper-noun/role-title exception). Applied at **all four** generation sites — greeting (`is_warmup`), main probing, `is_reframe`, `must_ask_question`. Two supporting pieces: a line in the probing prompt stating the language instruction **overrides the conversation history** ("if earlier turns drifted into a different script, correct back — do NOT copy their style"), which breaks the turn-1 lock-in mid-interview; and `_language_reminder(language)`, a one-line restatement injected **immediately before the JSON spec** — the language block sits far from the end of these prompts (style rules, history and the 9 critical rules all follow it) and single Devanagari words still slipped through without it. Verified: greeting 5/5 Devanagari → 0/5; a deliberately pure-Devanagari history 5/5 pure Hindi → 0/5 (recovers mid-interview); 3 full 6-turn simulations = zero Devanagari; Hindi/Tamil/English output unchanged. A regenerate-on-Devanagari retry was **deliberately rejected** — it would double latency on a miss and the prompt fix alone was clean. DEV+UAT live 2026-07-30 (`0eb9f5a`); PROD pending. **Known gotcha unrelated to this fix:** the newer create path writes `stage_config = {}` on some rows (DEV's 8 most recent configs) — language selection lost, so those interviews silently fall back to English.
**Follow-up (2026-08-03): the mix was Hindi GRAMMAR with English nouns dropped in — fixed by switching at clause level.** Client feedback after the above shipped: *"1 English phrase then almost everything is in pure Hindi"*. Correct, and the MIX rule from that fix caused it — *"Hindi carries the sentence structure and connectives; English keeps the work, technical and product vocabulary as-is"* literally instructs a Hindi sentence with English nouns embedded (`"Aap customer ko product features kaise explain karte hain?"` — every verb, connective and clause Hindi). That is Hindi with loanwords, **not** code-mixing: real Hinglish alternates WHOLE CLAUSES between the two languages. Three prompt-only changes (`ai_interview.py`, same single Gemini Flash call, no retry, latency unchanged at 1.87s → 1.68s over 8 runs): (1) the **MIX rule now demands clause-level switching** — at least one run of 4+ consecutive English words forming a real clause AND a real Hindi clause, switched at a natural boundary (comma, dash, sentence break); examples replaced with clause-alternating ones (`"Tell me about a time when a customer was really upset — aapne us situation ko kaise handle kiya?"`) and the noun-embedding pattern added as an explicit BAD example. (2) The **warmup greeting gets `_greeting_language_example()`** — the opener ran markedly more Hindi than the body and anchors every later turn, and the cause was the STYLE block's "warm and welcoming", which reliably produced a pure-Hindi warmth phrase (`"Bahut achha laga aapse milkar"`) before the question even began. **Three** worked examples, not one: a single example fixed the blend but collapsed the phrasing (11 of 12 sampled greetings opened with the identical clause). (3) **`_language_reminder()` now restates the clause rule** alongside the script rule — these prompts put style rules, conversation history and the 9 critical rules AFTER the language block, so its rules lose to whatever sits nearer the end (the same reason stray Devanagari needed a trailing reminder). With the clause rule stated only at the top the body ignored it (real English clause in 2 of 8 turns) while the greeting, whose example sits close to the end of its own prompt, hit 10 of 10. **Measured by English RUN LENGTH, not a word ratio** — a ratio counts grammatical glue and cannot distinguish "Hindi sentence with English nouns" from "alternating clauses", which is exactly the defect reported. Greeting: real English clause **5/10 → 10/10**, median longest English run **4 → 7** words. Body: **4/24 → 15/24**, median run **3 → 4-5**. **The body number OVERSTATES the gain** — the measure counts `"product features explain"` as an English run, but that `explain` is an English verb inside Hindi grammar, not a clause switch; reading the samples, the greeting is properly fixed and visibly alternates clauses while the body is only partially there (~2 in 3 live samples switch properly, the rest revert to noun-embedding). The banned pure-Hindi warmth line also still surfaces occasionally (0/10 pre-deploy, 1/3 in a live UAT sample) — prompt-adherence limits, not bugs. Non-Hinglish prompts are **byte-identical** (all three helpers return `""` for every other language; verified English/Hindi/Tamil). DEV+UAT live 2026-08-03 (`cfad015`); PROD pending. **Do not attempt the remaining body work with another prompt pass** — see the failed attempt below.

**Follow-up (2026-08-03): Romanized Hindi collides with English words and the TTS reads them as English — fixed by spelling, NOT by script.** Reported from a real UAT interview (session `4fdfa175`, backend role, Hinglish): the voice mispronounces Hindi words. Turn 4 asked *"toh aap **use** kaise approach karenge aur kya steps lenge **use** master karne ke liye"* — both are Hindi **उसे** (it/that), but the TTS reads Latin script, so the candidate hears *"aap YOOZ kaise approach karenge"*. **Root cause is the Latin-script-only rule from `0eb9f5a`**: Romanized Hindi is spelled identically to English homographs (`use`/उसे, `us`/उस, `bare`/बारे, `rat`/रात) and the voice has no way to tell them apart. **ElevenLabs `language_code` is IGNORED by `eleven_flash_v2_5`** — byte-identical audio with and without it — so there is no API-level fix; spelling/script is the only lever. *(Still true for Flash as of 2026-09-22; the language-routing change sends `language_code` on every declared language anyway because it is not a no-op for `eleven_v3`, which is now the regional fallback.)* Devanagari for the Hindi spans WOULD fix pronunciation (`"use"` → 10075 bytes vs `"उसे"` → 10911 bytes, i.e. genuinely different audio) but is **explicitly ruled out by the client — Hinglish output must stay English/Latin script only**. **Spellings were chosen by ROUND-TRIP, not by guessing** — synthesize with ElevenLabs, transcribe the audio back with a Hindi STT, keep the spelling that returns the intended word. This is essential because plausible guesses are wrong: `wrote "use" → heard "तो आप use कैसे approach करेंगे"` (0/3 correct), `wrote "usse" → heard "तो आप उसे कैसे approach करेंगे"` (**3/3 correct**), `wrote "usey" → heard "तो आप music कैसे approach करेंगे"` (unintelligible). **The rule is deliberately NARROW.** Most Romanized Hindi is already read correctly from context (`is`, `me`, `par`, `main`, `bat`, `bare`, `char`, `man` all verified fine), and "correcting" them makes it worse — `uss` for उस came back as *"assus"*. So the prompt fixes only **usse / raat / baat / baare / kaam** and explicitly forbids touching the rest. It also keeps the two senses apart: `"tool use karte hain"` is the English verb and stays `use` — only the model knows which it meant, so this is a **prompt rule, not a Python substitution**. Added to `_HINGLISH_RULES` and to the trailing `_language_reminder()` FINAL CHECK. Result: `usse` appears 6 times across 15 sampled turns where it appeared 0 times before. Prompt-only, same single Gemini Flash call; latency n=12 per cell — greeting 1.68 → 1.67s median (p90 1.79 → 1.77), body 1.77 → 1.69s median (p90 1.89 → 1.89). DEV+UAT live 2026-08-03 (`8e83d79`); PROD pending. **Reusable tool:** the round-trip harness (TTS → STT → compare against the intended Devanagari) is the only way to validate a pronunciation change without listening, and should be re-run whenever a new spelling is added.

**Two other findings from that same interview, NOT yet fixed.** (1) **The STT is destroying English technical vocabulary and is probably the bigger quality problem.** Sarvam `hi-IN` translit on a backend-developer interview produced: *Redis* → `radius` / `Rennies` / `Red is` / `Reddy's` (four manglings of one word), *codebase* → `core base` / `WordPress`, *clean code* → `Incoding` / `Plane Pincode`, *DevOps* → `Devout`, *cache it* → `cassette`, *presigned S3 URL* → `just please sign S3 URL`. The candidate noticed and corrected it aloud (`"...in your current WordPress. Code base not WordPress."`). That garbage is what `generate-question` and `score-final` consume. This comes from `47d6425` (Hindi/Hinglish → Sarvam `translit`), which predates all the Hinglish prompt work — Sarvam was benchmarked on conversational Hinglish, not English-heavy technical speech. Candidate fixes: route English-heavy technical roles to Deepgram `nova-3` (which `communication.md` documents as handling Hindi/English code-switching natively, and which AI Interview used before `e64e74c`), or feed the JD's technical terms to Sarvam as a vocabulary hint. (2) That interview was configured for **8 questions and ended at 5**, last one unanswered, 355s total, no language-switch requested. **Smoothness ideas not yet actioned:** cache the greeting TTS (near-identical per role — removes the first-turn wait and saves quota), cap switches per sentence (ElevenLabs applies ONE language to the whole string, so every extra English↔Hindi boundary is a mispronunciation chance — the clause rule sets a floor but no ceiling), and stream the TTS instead of generating the full clip first.

**Follow-up (2026-08-04): "the AI feels disconnected" — filler openers and over-long questions.** Two causes measured on 99 real UAT Hinglish turns rather than guessed: **59% of turns opened with "Achha"** (27% with "Achha theek hai" alone), and the **median turn ran 33 words, p90 46, max 72** where a real interviewer asks in 10-15. Scoped by evidence: question length is a **global** problem (English interviews measured median 33 / p90 46, *worse* than Hinglish's 25) so the length rule went into the shared `QUESTION_STYLE_RULES`; the "Achha" tic is **Hinglish-only** (English's most common opener is just 8%) so that rule lives in the Hinglish block and other languages keep their prompt. Length is now a **countable ceiling** ("under 25 words, target 12-18, count them") — "keep it short and spoken" was already in the prompt and being ignored. **Three lessons worth keeping, each cost a round-trip to learn.** (1) **A straight ban makes it worse.** "Do NOT begin with Achha" moved it from 9/12 to **11/12**; what worked was supplying a rotation of concrete alternatives to choose from — same as the mix ratio, where worked examples bound and prohibitions did not. (2) **Varying a filler is not reducing it.** The rotation eliminated "Achha" but left **13 of 14** turns opening with *some* acknowledgement ("Got it,", "Theek hai,", "Okay so —") plus generic scene-setting ("customer support mein bahut zaroori hai ki..."). The fix was to invert the default: no preamble is now the stated norm, an acknowledgement is the explicit exception capped at one turn in three and only counts when it names something the candidate actually said — *"if your acknowledgement would work after ANY answer, it is filler, drop it"*. (3) **Adding a prompt rule is not free — it competes with what is already there, and the rules nearest the END win.** Adding the word-count and opener checks grew the trailing FINAL CHECK from 3 items to 5 and **crowded out the script rule sitting at item 1**: the Devanagari leak went from 1/14 to **5/14**, caught on UAT within minutes of deploying. Moving the script check from first to **last** (with an explicit override over the rules above it) restored it to 1/16. Net measured effect, n=18 against the same branch without this work: opens with "Achha" 16/18 → **0/18**, opens with any filler 16/18 → **9/18**, median words **32 → 23**, Devanagari 0/18 → 0/18. Prompt-only, same single Gemini Flash call; latency n=12 greeting 1.72 → 1.63s median, body 1.94 → 1.84s. **Honest limits:** filler rate is noisy across runs (3/14, 9/18, 5/12 live — true rate roughly a quarter to a half, deliberately NOT zero since an interviewer who never acknowledges reads as cold); "Achha" still slipped into 2 of 12 live samples despite scoring 0/18 in test; and roughly a third of turns still exceed the 25-word ceiling. Commits `de8b413`, `dc84a17`, `980f605`. **DEV + UAT live 2026-08-04; PROD pending.**

**Follow-up (2026-08-10): the opening question sometimes never named the role — the 25-word ceiling above is what cut it.** Reported by QA (Jershini): "role name is missing some times" on the AI Interview's first question. Confirmed on PROD data, not guessed — of **326 opening greetings, 18 (5.5%) never mentioned the role**: **6/203 English (3%)**, **12/112 Hinglish (11%)**, 0 across Hindi/Marathi/Tamil (small n). Query: `ai_interview_interactions` where `question_type='introduction'`, joined to `ai_interview_config` via `sessions.session_metadata->>'configId'`, matched with `question_text ILIKE '%'||job_role||'%'`. **Three distinct failure modes, all prompt mechanics.** (1) **Recency decay** — the role was named exactly once, in a subordinate clause at the very top of the `is_warmup` prompt (*"welcomes them to the interview for the {job_role} role"*), then never restated in the STYLE bullets, the JSON field description or any final check. Everything nearer the end of the prompt talks about the candidate's name and the intro ask, so the role is what drops — the identical decay `_language_reminder()` was already created to fix. (2) **The word ceiling actively instructed the model to cut it.** `QUESTION_STYLE_RULES` (added 2026-08-04, see above) caps a turn at *"UNDER 25 words, target 12-18"* and says *"cut context and preamble until it fits"* — and a role title reads exactly like preamble. Greeting + name + role + intro ask does not fit in 12-18 words, so the rule and the role were in direct conflict; symptom `"Hi Sailesh, it's great to connect with you today! To get us started, could you tell me a bit about yourself…"`. **This is the 2026-08-04 lesson (3) recurring — a new prompt rule crowds out an old one — but in the opposite direction: the new rule was global and evicted an instruction nobody re-checked.** (3) **Non-English lost it by translating it**, not by omitting it: `"नमस्ते प्रशांत! बिजनेस डेवलपमेंट मैनेजर की इस इंटरव्यू के लिए…"`. `_language_rules` already exempted "the role title" from translation, but only in a clause the model reads far from the end. One PROD greeting also **invented a different role from the JD** (a `Customer Support` config opened with *"AI Services fresher role"*). A fourth leak sat in the **reframe / language-switch** path: `"Of course — let's continue in English. So, Ijaz, could you tell us a bit about yourself?"` — the REPHRASE RULES say "make it simpler" with nothing telling the model to preserve named entities, so a candidate switching language on turn 1 lost the role entirely. **Fix (`ai_interview.py`, prompt-only, same single Gemini Flash call, no retry):** new **`_role_title_rule(job_role)`** helper emitting a MANDATORY block — say the exact title out loud in the opening sentence; it is *not* preamble and *no word-limit rule authorises cutting it*; no vague substitutes ("this role", "this position", "yeh role"); and **use it verbatim in the same script and language it is written in — never translate, transliterate, abbreviate, expand, or swap in a title inferred from the JD**. **Deliberately applies to EVERY language, not just Hinglish** — the Devanagari/Tamil interviews were failing by translation, which the candidate does not hear as the role they applied for, so a Hinglish-only note would have missed the worse half of the problem. Injected **immediately before the JSON spec** (last position = highest weight, same placement as `_language_reminder`), paired with an explicit **LENGTH OVERRIDE for the opening turn only** (*"the 25-word ceiling does NOT apply here … aim for under 35 words"*) — without it the two rules simply contradict each other and the model keeps picking the ceiling. Also: the JSON `question` field description now restates the requirement; the reframe prompt gained a **named-entity preservation rule** (role title, brands, scenarios kept verbatim in every language, including on a language switch); and the legacy no-`target_parameter` warmup fallback — previously a hardcoded English string with no role at all that asked freshers about their non-existent *"current role"* — now interpolates `job_role` and asks for background. **Verified live on UAT** across four languages: English/Hinglish name the role in Latin script inline, and **Hindi and Tamil now keep `Business Development Manager` in English inside an otherwise Devanagari/Tamil sentence** (`"नमस्ते जर्शिनी! Business Development Manager की इंटरव्यू में आपका स्वागत है…"`), which is the intended behavior. Reframe path re-tested: `"Of course — let's continue in English. Could you tell me about your academic background for this Business Development Manager role?"` — role retained. Commit `943bdf0`. **DEV + UAT live 2026-08-10; PROD pending.** **Watch for:** this adds ~5 role mentions to the warmup prompt and one more competing rule to a block that has already demonstrated eviction behavior twice — if a future opening-turn rule lands, re-measure the PROD role-mention rate with the query above before assuming it still holds.

**Not done — the biggest remaining "disconnected" factor is dead air, not wording.** Measured on real sessions, the gap from the candidate's answer landing to the next question being asked is **1.4-2.8s** of Gemini generation, and TTS synthesis happens *after* that — so there are roughly **3-5 seconds of silence every turn** before the AI starts speaking. The fix is to **stream the TTS** instead of generating the whole clip first (ElevenLabs supports it, first audio in ~75ms), which *reduces* latency rather than adding any. Two cheaper wins alongside it: **cache the greeting TTS** (near-identical per role — removes the first-turn wait and saves quota) and **cap switches per sentence** (ElevenLabs applies ONE language to the whole string, so every extra English↔Hindi boundary is a mispronunciation chance; the clause rule sets a floor but no ceiling). Deferred to the next sprint.

**ROLLBACK PLAN for the Hinglish work (tested 2026-08-03, exercised in full 2026-08-03/04).** Commit chain: `0eb9f5a` (2026-07-30, pure-Hindi fix) → `cfad015` (clause-level mix) → `8e83d79` (TTS spelling) → `de8b413`/`dc84a17`/`980f605` (naturalness). **All of it is preserved on the branch `feature/hinglish-code-mixing`**, which is kept tree-identical to UAT — that branch, not a revert commit, is the canonical home for this work. **Reverting the prompt commits is clean;** it was done and re-applied once already, so the mechanics are proven. **Reverting `0eb9f5a` CONFLICTS** and must not be attempted casually: the language-switch feature (`ec27902`, 2026-07-31) was built on top of it and calls `_language_rules()`, so removing it breaks that feature too. **Beware the revert-on-release-branch trap:** because a revert lands on UAT as a *later* commit, merging Development into UAT afterwards will **not** bring the changes back — git sees them as already merged. Restoring requires an explicit revert-of-the-revert (`git revert --no-edit <revert-sha>...`), which is exactly what was needed on 2026-08-04. Back-merging UAT into Development after such a cycle **will conflict** on `ai_interview.py` (revert vs re-revert of the same lines); resolve with `git checkout origin/UAT -- routers/ai_interview.py`, which is what makes the trees match again. **Note:** reverting restores the *previous* defects — Hindi-grammar-with-English-nouns, the `use`/उसे mispronunciation, and the "Achha" tic all come back together.

**Failed attempt, recorded so it is not repeated: candidate-adaptive mix banding (2026-08-03, NOT shipped).** Before the clause-level fix, the balance problem was attacked by adapting the interviewer's blend to the candidate's — a `_hinglish_band()` reading the last 3 answers out of `prior_turns` (already in the payload, so no contract change and no extra call), banding them English-leaning / balanced / Hindi-leaning against cut-offs calibrated on 91 real Romanized UAT answers, and injecting a per-band worked example. It was **reverted**: with an LLM judge at n=10 per cell the interviewer scored 54.5% / 45.0% / 50.0% Hindi across the three candidate registers — **not monotonic**, i.e. no adaptation. An earlier n=6 run had shown a clean 50 → 65 → 67 gradient that did not replicate, and the same BEFORE cell scored 55.5 in one batch and 70.0 in the next, so batch noise exceeded the effect. Reading the output confirmed it: English-leaning and Hindi-leaning candidates got near-identical questions. **Two measurement lessons worth keeping.** First, the Hindi *function-word* share used to find the original Devanagari bug is fine for gross discrimination (pure-Devanagari vs Roman) but **invalid for measuring balance** — it cannot see Hindi content words (`gusse`, `mushkil`, `samjhana`), so it partly measures grammatical glue and can invert the reading; two instruments disagreed on the same outputs. Second, a Latin-only tokenizer scores a Devanagari answer 0.00 and would band a Hindi-speaking candidate as English-leaning, the exact inverse of the truth (Devanagari must count as Hindi outright). The patch and its 15 unit tests are on the DEV box at `/tmp/hinglish-balance-attempt.patch`. **Prerequisite for any further balance work: a real eval harness** — a human-labelled set of turns, a judge validated against those labels, and enough samples per condition to clear the noise. Without it a prompt change can be made *different* but not demonstrably *better*, which is how this round was lost.

- **Question wording was using hard/formal words candidates struggled to hear correctly (fixed 2026-09-07).** Candidate report: a Hinglish turn asked *"...toh aap apne response mein kya **badlav** layenge?"* — `badlav` is textbook/literary Hindi a fresher call-centre candidate doesn't use in speech, and on top of that the ElevenLabs `eleven_flash_v2_5` voice (no `language_code` passed, so it language-detects per request) read the Romanized word as English and it came out **"kya BAD LOVE layenge"**. Two prompt fixes in `fastapi-ai-engine/routers/ai_interview.py`, both applying to every question-generation call (rephrase, greeting, next-question, wrap-up): (1) `QUESTION_STYLE_RULES` gained a SIMPLE WORDS rule — a concrete swap list (`change` not `modification`, `use` not `utilise`, `handle` not `navigate`, `about` not `regarding`, etc.), a ban on business buzzwords/Latin abbreviations/unintroduced acronyms, applying in every language, not just English. (2) `_HINGLISH_RULES` gained a NO SHUDDH / LITERARY HINDI rule with an explicit swap table (`badlav`→`change`, `pratikriya`→`feedback`, `anubhav`→`experience`, `samasya`→`problem`, `prashn`→`question`, `sudhaar`→`improve`, `vichaar`→`idea`, `sthiti`→`situation`, `vivaran`→`details`, `nirnay`→`decision`) — rule of thumb: if the Hindi word belongs to a news bulletin rather than an office conversation, use the English word instead. Verified with `scripts/check_question_simplicity.py` (new — samples `generate-question` and flags hard-word turns): 3/12 flagged before the fix (old build), 0/12 after, including the exact PROD repro case (`must_ask_question: "If your trainer says your answer is too long, what will you change?"` reliably produced `badlav` before, `change` after, across DEV and UAT). This is a prompt-only change, no schema/API/config change, and only affects wording — not the language-mix or script rules above, which are unchanged. DEV + UAT live 2026-09-07; PROD pending.
- **Candidate can switch OFF Hinglish mid-interview (added 2026-07-31).** A Hinglish interview assumes the candidate follows both halves of the code-mix; some don't. Previously the interview just carried on in a language they couldn't follow — and worse, "I don't understand Hindi" **matches `isConfusion()`**, so it triggered a reframe that re-asked the SAME question in the SAME Hinglish. Now, when the candidate says they can't follow one half, the interview switches to the other (**English or Hindi only** — the two halves of Hinglish; a request for Tamil/Marathi/etc. is ignored) for every remaining question, and the request is recorded on the report. **Hinglish-only** — `canSwitchLanguage()` gates on `stage_config.language === "Hinglish"`, so every other interview type is untouched. **Detection is an LLM verdict, deliberately NOT a regex** — candidates ask for this in far too many ways, across two languages and both scripts ("mujhe English samajh nahi aati", "can we do this in English?", "I'd be more comfortable in Hindi"), for a phrase list to cover. It is **folded into the `generate-question` call the orchestrator already makes every turn** (new request field `detect_language_change`, response fields `language_change_request` / `language_change_target` / `language_change_evidence`) rather than a separate classifier pass: a dedicated call would add a round-trip to EVERY turn to catch something that happens on roughly one turn in a hundred, and the live turn is deliberately a single Gemini call. Only the turn where a switch actually fires pays for an extra call (the re-ask). The block is injected **only** when `detect_language_change` is set, so every non-Hinglish interview's prompt and output are byte-identical to before. **The evidence quote is load-bearing, not decorative:** `_sanitize_language_change()` (FastAPI) drops any verdict lacking a verbatim quote or naming a target outside English/Hindi — requiring the model to quote the candidate before the flag counts is what suppresses hallucinated positives, and it is what the recruiter sees on the report. The prompt also draws a hard line against the adjacent failure mode: "I didn't get the question" / "can you repeat?" is **content** confusion (→ existing reframe path), not a language request. **Mechanics** (`student-node/app/helpers/aiInterviewLanguage.js`, new): the switch is stored as `ai_interview_sessions.session_metadata.languageSwitch = {from, to, evidence, at}` — **no DB migration**, the column is already jsonb. `effectiveLanguage(session, config)` is now the single read point for interview language, replacing the 5 direct `config.stageConfig?.language` reads in `submitTurn`, so the switch holds for the rest of the interview; the pre-existing "LANGUAGE INSTRUCTION overrides the conversation history" line makes it actually stick despite a Hinglish transcript. The switch **re-asks the current question** in the new language via the `is_reframe` path (+ new `language_switched` flag so the opener acknowledges the language instead of apologising for being unclear), and **releases the interaction** (`candidate_response = NULL`) so the request is never scored as an answer — nobody is marked down for not speaking Hindi. **One switch per session** (a second request is treated as an ordinary answer, so a candidate can't ping-pong the interview into a stall), and it is handled in **both** entry points — the `isConfusion` reframe branch and the normal turn — plus carried across the admin-priority branch, which rebuilds `nextQ` by hand. **Deliberately kept OUT of scoring** (never passed to `score-final`): it's a fact the recruiter should see, not a mark against the candidate. **Frontend:** `submitTurn` returns `languageSwitch` alongside the re-asked question; `Assessment-React` writes **`sttLanguageCodeRef`** (not just state — the STT websocket opens fresh per answer off the ref, and the state→ref effect hasn't run by the time the candidate starts speaking) so the next recording routes to the right provider, plus a "Continuing in English." toast. **TTS needs no change** — ElevenLabs `eleven_flash_v2_5` with voice `CpLFIATEbkaZdJr01erZ` ("Payal", a *native Hindi* conversational voice), multilingual and keyed by voice id, not language. **Reported on all four surfaces**, each reading `session_metadata`. **Heading is "Language barrier"** (renamed from "Language changed mid-interview" on 2026-07-31) on the two admin views and the PDF; the PDF keeps a `: <from> → <to>` suffix so the direction reads at a glance, matching the sibling proctoring banner's `Proctoring: <band>` idiom, and a test pins that exact string so it cannot drift from the admin views. The **candidate-facing** card is deliberately left as **"Interview language"** — it is the candidate's own report, and labelling them with a "barrier" cuts against the design intent that this is a neutral record of an honoured request, never a penalty. Surfaces: `admin-react` `AIInterviewReport.js`, `admin-react` `StudentReport` modal (both the scored AND not-completed branches — a candidate who switched then dropped out is exactly the case needing context), the candidate's own `AIInterviewReportCard.js`, and — since 2026-07-31 — the **downloadable report PDF**, which is the artefact a recruiter actually forwards and was the one place the context was missing. In the PDF it is `_renderLanguageSwitchHtml()` (`student-node/app/models/Assessment.js`, sibling of `_renderIntegritySummaryHtml`) injected as `{{{languageSwitchHtml}}}` in `public/aiInterviewReport.html` **directly after the proctoring banner on page 1** — same class of fact (how the interview was *conducted*, not how it scored), and it must sit above the transcript because it explains why the transcript changes language partway through. Deliberately a muted indigo, **not** a proctoring-style risk band, and it carries an explicit "not scored" line so it never reads as a mark against the candidate. The verbatim quote is reproduced (it is what lets a recruiter judge the request) and goes through `_escHtml` first — it is candidate-supplied text landing in a Puppeteer-rendered page. Returns `""` when no switch happened, so the ~99% of reports that never switched are byte-identical. `session_metadata` needed no query change: `generateAIInterviewReport` already loads the session with `findFirst` + `include` (no `select`). Corporate ATS v2 has no AI-Interview report view (`ai_interview` is only a stage label there), so nothing to change. **Known edge:** the completion gate runs *before* question generation, so a request on the very last turn ends the interview without switching and that utterance stays as an answer — accepted, since switching has no value once nothing is left to ask (and confusion-shaped phrasings are caught earlier, before the gate). Tests: `student-node/test/aiInterviewLanguageSwitch.spec.js` (**25** — 18 for the switch itself, 7 for the PDF banner covering the renders-nothing default, the quote escaping and the exact heading), `fastapi-ai-engine/tests/test_language_change_guard.py` (12). Files: `fastapi-ai-engine/routers/ai_interview.py`, `student-node` `aiInterviewLanguage.js` + `aiInterviewHandler.js` + `Assessment.js` + `public/aiInterviewReport.html`, `admin-node/app/handlers/aiInterviewHandler.js`, `admin-react` (2 report views), `Assessment-React` (`interview.js`, `AIInterviewReportCard.js`). Switch itself and the PDF banner are both **DEV+UAT live 2026-07-31**; PROD pending. The PDF banner was verified by rendering a real report on DEV against a session temporarily given a `languageSwitch` (reverted straight after): 173 KB PDF, banner on **page 1** between the proctoring block and the Executive Summary, arrow and smart-quotes rendering correctly.

- **Per-turn scoring is off the critical path.** `score-turn` is fire-and-forget from `submitTurn` (its signals are a soft hint only) and, in FastAPI, now runs on the **background executor** (`_gemini_json_background`, behind the scoring semaphore) instead of the priority pool — so it can never contend with the live `generate-question` call. This removed a visible slowdown on the turn after the first substantive answer (the candidate's "3rd question"). Each live turn is a single Gemini call.

- **AI-only verdict (changed 2026-07-03, REVERTED 2026-07-16 — superseded, kept for history).** Briefly the LLM was the sole decision-maker for the fit verdict — FastAPI `score-final` didn't clamp/override a valid verdict the model returned, relying only on prompt discipline (an explicit VERDICT RUBRIC + `temperature=0.5`). Python only filled in a verdict when the model's field was missing or unrecognized. **This did not hold up**: the model's own arithmetic on weighted-average `overall_score` frequently disagreed with the correct computation (e.g. a `4,3,3,4,4` / `10,10,15,10,55`-weighted config computes to 75 but the model sometimes returned 60) — enough to shift a candidate across a verdict band boundary (Fit vs Strong Fit, Fit vs Borderline) on identical transcript content.
  **Current behaviour (`e31ead3`, 2026-07-16, DEV+UAT+release-v1.36):** `score-final` still asks Gemini for per-parameter `rating`s (0–5) and prose (strengths/concerns/analysis/quotes), but `overall_score` is **recomputed in Python** as the weighted average of `(rating/5)*100` across the admin's configured parameters (iterating the *config*, not the LLM's output list, so a parameter the model skipped can't skew the total) — the model's own `overall_score` number is discarded. A **non-engagement cap** then applies to the recomputed score using a word-count proxy (not an LLM judgement): average answer length `< 8` words, or `≥ 25%` of answers `≤ 3` words, caps the score at 25; `≥ 50%` of answers `≤ 3` words caps it at 10 (intro turns excluded from the count). The **verdict is then derived mechanically** from that final score against the same four bands, and forced to `Not Fit` whenever the non-engagement condition fires — the model's own `verdict` field is never read. `score-final` still runs Gemini at `temperature=0.5` (lower prose variance is still worth having even though the verdict itself is no longer model-decided). student-node's `deriveVerdictFromScore` (`aiInterviewHandler.js`) and `verdictFromScore` (`Assessment.js`) are unchanged and remain fallback-only (fire when no `aiRecommendation` is stored at all — e.g. a pre-existing row — never overriding a stored verdict). Test coverage: `fastapi-ai-engine/tests/test_score_final_recompute.py`.

- **Scoring stopped entirely on 2026-08-12, and nobody noticed until 2026-08-20 (fixed 2026-08-20).** Every interview completed after 12 Aug came back **"Not scored"** — full transcript, 8-of-8 answered, no fit score. `score-final` was answering **422**: FastAPI requires a `description` on every `evaluation_parameters` entry, and **141 of the bank's 330 stored parameters have none** because the admin wizard did not always keep it. `runScoringForAssignment` sent `config.evaluationParameters` verbatim, the score cron retried three times, set `calculation_error = true` and gave up permanently — and because the cron's own selector is `{attempted, submitted, scoresCalculated: false, isProcessing: false, calculationError: false}`, an errored row is excluded **forever**, so it never self-heals. On DEV that was **0 of 29** completed interviews scored, latest score row 12 Aug. Fix: `scorerParameters(config)` shapes the list before it is sent — a missing `description` **falls back to the parameter's own name**, a nameless entry is dropped, a non-numeric `weight` becomes 0. A parameter called "Technical Communication" described as "Technical Communication" scores fine; a 422 scores nothing, ever. **Recovering stuck rows is a manual step**: clear `calculation_error`/`calculation_attempts` on the affected assignments and the cron re-scores them on its next pass (verified — three DEV assignments scored 47/100 Borderline, 5.5/100 Not Fit, 0/100 Not Fit within one cycle; DEV coverage went to 21 of 29, the remaining 8 being interviews that ended below the answered-turn minimum and are deliberately not scorable). `student-node/app/handlers/aiInterviewHandler.js`. DEV+UAT live 2026-08-20; PROD pending — **the same regression is live there, and its already-failed interviews will need the same reset before the cron will retry them.**

- **The proctoring report was never shown on an AI Interview report (fixed 2026-08-20).** `admin-react`'s `StudentReport` gated `<ProctoringReportPanel>` on `isAptitudeAssessment`, so an interview's integrity report — collected during the sitting and finalized by `completeSession` — was written and then shown to nobody. The data was always there: every completed interview on DEV carries a `proctoring_reports` row with a real band and score (`review/38`, `clean/92`, `review/58`), which is why the **PDF** renders proctoring correctly (it reads the report directly) while the admin drawer showed nothing. The gate is now `isAptitudeAssessment || isAIInterviewType`; the panel already has an honest empty state for an attempt that captured nothing ("No proctoring data was captured … this is not a clean verdict"), so widening it cannot put a broken card on a report. `admin-react/src/modules/Assessment/Partials/StudentReport/index.js`. DEV+UAT live 2026-08-20; PROD pending.

- **Parameter name is authoritative from config, not the LLM (fixed 2026-07-03).** The report's per-parameter label comes from `parameter_scores[].name`. The score-final prompt asks Gemini to echo each parameter's `name`, but the model intermittently returned it **blank** (or echoed the id). Nothing re-filled it, so the PDF renderer's fallback `name: p.name || p.id` surfaced the raw admin id (e.g. **"PARAM_XYRD"**) instead of the human label. Two-part fix: (1) **FastAPI `score-final`** now backfills each `parameter_scores[].name` from the input `evaluation_parameters` by matching `id` (`name_by_id = {p.id: p.name ...}`), right before `return ScoreFinalResponse(...)` — the admin config name is the source of truth, the LLM's `name` is ignored whenever the id matches (the prompt guarantees every input param appears carrying its id). This fixes **all future reports**, both the PDF and the JSON report UI, since the DB row is then stored with the correct name. (2) **student-node PDF path** (`Assessment.js` `generateAIInterviewReport`) loads the config's `evaluation_parameters` (raw query joining `ai_interview_config` on `assessment_set_id`) into an id→name map and resolves the label as `paramNameById[p.id] || p.name || p.id` — this repairs **already-scored historical rows** whose stored name is blank (the FastAPI fix alone only helps rows scored from then on). DEV+UAT live; PROD pending.

- **Per-Parameter Detail table — page 2, weight-sorted (2026-07-24).** Client wanted this key table seen early, so in `public/aiInterviewReport.html` the "Per-Parameter Detail" `<div class="section">` was **moved up to directly after the Executive Summary** (above Strengths/Concerns) and given a `params-section` class with `page-break-before: always`, so it always starts at the **top of page 2** of the Puppeteer-rendered PDF (light content — header, verdict/score strip, proctoring summary, exec summary — stays on page 1). Added `table.params tr { page-break-inside: avoid }` (row-level only — never the whole table, which could leave a large empty page) so a single parameter row doesn't split across a page boundary. Rows are now **sorted by config weight descending, ties broken by parameter name ascending** (case-insensitive). Weight is **not** stored on the score's `parameter_scores` JSON — it lives on `ai_interview_config.evaluation_parameters[].weight`; `Assessment.js` `generateAIInterviewReport` builds a `paramWeightById` map in the same raw-query loop that already builds `paramNameById` (join `ai_interview_config` on `assessment_set_id`), attaches `weight` to each mapped param, and sorts. Params whose id isn't in the config (no weight) sort to the bottom (`-Infinity`). DEV+UAT live 2026-07-24; PROD pending.

- **Admin guidance fields (free-text, optional).** Columns on `ai_interview_config`, threaded through admin-node → student-node → FastAPI:
  - `question_guidance` — set by the admin on the create form; injected into the **generate-question** prompt as an "ADMIN QUESTION GUIDANCE" block (sample questions, topics, how to ask). The model adapts samples rather than asking them verbatim; still respects role/JD/seniority. **Fixed (2026-07-03):** when the guidance text listed multiple sample questions, the model would sometimes merge two of them into one spoken turn. The block now explicitly frames the guidance as a POOL to draw ONE topic from per turn — never merge (`fastapi-ai-engine/routers/ai_interview.py`, `question_guidance_block`). **Bigger fix (2026-07-10):** admin questions in this field could be silently skipped ENTIRELY across the whole interview — this is the *only* guidance box the admin UI currently exposes (the dedicated `sample_questions`/"Priority questions" field was removed from the UI 2026-06-30 — see below), so it was a soft prompt hint competing against the much stronger per-turn "probe THIS parameter" instruction. Real incident: 2 questions in `question_guidance`, 0 asked across all 8 turns (Abhimanyu Sharma / Product Designer, UAT). Fix stayed prompt-only (no student-node/API changes, LLM keeps full control of *when*, per explicit product decision to not force a deterministic queue here): `question_guidance_block` now marks literal questions (ending in "?") as HIGH PRIORITY / must-cover with self-tracking against `QUESTIONS ALREADY ASKED`; `wrapup_directive` adds a last-turn catch-up clause forcing an unused priority question in if any remain unasked going into the final turn; new `CRITICAL RULES` #9 as a standing per-turn reminder. Known limit: still probabilistic, not guaranteed — an interview that ends early (time-up / candidate disengagement) before reaching the "last question" turn can still skip them. DEV+UAT live.
  - `scoring_guidance` — injected into the **score-final** prompt as an "ADMIN SCORING GUIDANCE" block (how to weight/interpret answers). Bounded: it cannot override the non-engagement / anti-cheat rules. Removed from the admin-react create form on 2026-06-30, then **re-added (2026-07-02)**: a single optional "Scoring guidance (optional)" textarea in the Evaluation Parameters step of `CreateAIInterview.js`, wired to the existing `scoringGuidance` state key and `AssessmentSelect.js` payload (`interviewConfig.scoringGuidance`) — no backend changes needed since the column/wire field/prompt-injection were never removed. DEV+UAT live; PROD admin-react not touched.

- **Narration voice (admin-selectable).** The admin picks the AI interviewer's spoken voice from a curated set on the create form, with inline ▶ sample preview (MP3 clips on OCI at `pl-uat-public-docs/ai-interview/voice-samples/`). **As of 2026-06-30 the picker is trimmed to 2 voices — Payal and Anika** (both Hindi female; Payal is the default, `CpLFIATEbkaZdJr01erZ`). The list previously had 10 (Payal, Anika, Monika, Alisha — Hindi female; Raj, Tarun, Aman — Hindi male; Sarah, Eric, Daniel — English); the other 8 were removed from `VOICES` per client request. Their MP3 samples still exist on OCI and the `voice_id` values still resolve in `/tts`, so any of them can be re-added to the array later without other changes. The `voice_id` values are ElevenLabs IDs (account voices + shared-library voices, which work directly in `/tts` without adding them to the account). The curated list lives in `admin-react/src/modules/AIInterview/CreateAIInterview.js` (`VOICES`). The chosen `voice_id` is stored on `ai_interview_config` and threaded admin-node → student-node (`startSession`/`getConfigInfo` return it as `voiceId`) → Assessment-React → FastAPI `/ai-interview/tts`, which uses it as the ElevenLabs `voice_id`. When null, `/tts` falls back to its env default (`ELEVENLABS_VOICE_ID`). **Gotcha (fixed 2026-06-25):** the candidate-side `tts()` previously sent a hardcoded `voice: 'aura-2-thalia-en'` (Deepgram) on every call, which silently overrode the admin's voice choice and forced the Deepgram fallback path — so ElevenLabs voice selection never reached the candidate. Now `tts(text, voiceIdRef.current)` passes the admin voice; null falls back to the backend default. **Second gotcha (fixed 2026-06-25):** admin-node's `app/models/Assessment.js` has **two** `INSERT INTO assessment.ai_interview_config` paths — the sync path (`assignAIInterviewAssessment`) and the async/queue path (`assignAIInterviewAssessmentAsync`, used when `AI_Interview` async assignment is enabled — the corporate OTP flow). The async INSERT had drifted out of parity and was missing `voice_id` (also `scoring_guidance`, `question_guidance`), so on the async path `voice_id` was silently lost → `startSession` returned `voiceId: null` → candidate heard the FastAPI env default (Payal) regardless of the admin's selection. Both INSERTs now carry the full column set — keep them in parity when adding any new `ai_interview_config` column. **OPERATIONAL GOTCHA — ElevenLabs billing (2026-06-29):** the voice picker, persistence and threading are all correct, but if the ElevenLabs subscription has a **failed/incomplete payment**, every `/tts` ElevenLabs call returns **401 `payment_required`** (or `quota_exceeded` when the monthly character cap is hit — one key is shared by DEV/UAT/PROD, so it is one pool) and FastAPI falls back to **Sarvam Bulbul `ritu`** (since 2026-09-12; before that Deepgram `aura-2-thalia-en`, which cannot speak Hindi) — a single fixed voice that ignores the admin's selection entirely. Symptom: "I picked Tarun but the candidate hears the same default voice." This is NOT a code bug — resolve the ElevenLabs invoice. Verify with: `curl -X POST https://api.elevenlabs.io/v1/text-to-speech/<voice_id> -H "xi-api-key: $KEY" -d '{"text":"hi","model_id":"eleven_flash_v2_5"}'` → a 401 payment_required body confirms it.

- **Admin priority/sample questions (2026-06-29).** `ai_interview_config.sample_questions` (jsonb, default `[]`) holds questions the recruiter wants asked **verbatim, in order, before any AI-generated question** — distinct from `question_guidance` (style hints the AI adapts). admin-react splits the value into an array on `interviewConfig.sampleQuestions`; admin-node persists it on all three config INSERT paths; student-node `loadConfig` reads it and, on each fresh-question turn (never a depth follow-up), serves the next unused sample verbatim (case-insensitive de-dup vs already-asked) with **no LLM call**, then falls back to AI generation once samples are exhausted. DB migration: `Assessment OTP Invite/006_ai_interview_sample_questions.sql`. **Fixed (2026-07-09):** samples were sometimes silently dropped — the completion gate (parameter coverage / 8-question cap / time-up) could fire before all samples were asked. The gate now yields to `samplesRemaining` (candidate-unwilling / trailing refusals still ends the interview absolutely), and a sample's dimension falls back to the last param the candidate was probed on (or the first param) when round-robin is exhausted, so the sample still counts toward `counts[]` / scoring. `student-node/app/handlers/aiInterviewHandler.js` (`submitTurn`). DEV+UAT live. **The admin-react "Priority questions" input was removed (2026-06-30)** — the create form no longer exposes it, so new interviews send `sampleQuestions: []`. The column, the wire field, and the full student-node verbatim-serving path all remain in place (empty array = no priority questions), so it can be re-surfaced later without backend changes.

- **Recruiter question → parameter map (DEV + UAT 2026-09-24; PROD pending).** Recruiter questions (`sample_questions` + questions parsed from the instructions) used to be tagged with whatever parameter the round-robin was on — right only 24% of the time on PROD, which mislabelled the report badge and the scorer's per-question dimension. Now each question is mapped **once, at save time**, never during an interview:
  - **Where:** admin-node `AIInterviewQuestionMapService.scheduleQuestionParameterMap` fires in the background after every AI Interview write (definition save, sync + queued assign, config edit) → fastapi `POST /ai-interview/map-questions` → stored in `ai_interview_config.question_parameter_map` jsonb `{fingerprint, mappings:[{key, question, status, parameterId, source}]}`. A fingerprint of questions + role parameters skips unchanged configs; a failure is logged and never fails the save.
  - **Mapper:** a recruiter's own `Label: question` prefix wins with no LLM call (`source: label`); the rest go in one batched Gemini call listed as `[Q1]`, `[Q2]`… (bare numbers collided with recruiters' own "1. …" numbering and shifted every tag by one — fixed same day). Statuses: `mapped` (closest parameter — a question that partly fits is never dropped), `intro` (family / hometown / free time only), `not_a_question` (pasted formatting or topic headings, e.g. a ChatGPT reply pasted into sample questions), `unresolved` (model returned nothing usable). Communication & Language is never a target.
  - **student-node (`aiInterviewQuestionMap.js`):** a `mapped` question is tagged with its parameter; `intro` questions are served first, right after the warm-up, phrased by the must-ask prompt as a follow-up to the introduction (reacts to the last answer, greets once, skips what the intro already answered), tagged `introduction` so no parameter's count moves, and each adds one turn on top of `maxQuestions`/`totalExpected`; `not_a_question` lines are never served; no entry / `unresolved` → old round-robin tag (logged). The column is read as `to_jsonb(c)->'question_parameter_map'` so an env without it keeps working.
  - **Scoring effect of intro turns:** they feed Communication & Language (delivery profile covers every answered turn) and the scorer sees them in the transcript, but they are excluded from the non-engagement cap and credit no role parameter.
  - **Backfill:** `node script/backfillAIInterviewQuestionMap.js` inside the admin-node container (`--dry-run`, `--remap` to redo mapped configs after a mapper fix). DEV 112 configs / UAT 402 configs done 2026-09-24. SQL: DB-Scripts `AI Interview Question Parameter Map/20260924T035846Z__ai_interview_question_parameter_map.sql` (PROD pending — apply before deploying).
  - Commits: fastapi `a17c513`, `cdd636f`; admin-node `6570fce`, `3dd13ae`; student-node `f332c753`, `e689eb61`.
- **`candidate_unwilling` early stop disabled (DEV + UAT 2026-09-24; PROD pending).** Two trailing refusals no longer end the interview (`ENDS_ON_REFUSALS = false` in `submitTurn`, student-node `826b5e94`). `isRefusal` has no length gate, so real answers containing "I don't know"/"pass" ended interviews early (2 of 12 PROD unwilling endings in 60 days). Refusal detection still steers the next question's tone, and the scorer's non-engagement cap still applies. Decision on a corrected rule deferred until transcript data is reviewed; `candidate_unwilling` stays in the completion-reason vocabulary for old sessions.

- **`/assessment/exportStudentData` — AI Interview columns (DEV + UAT, 2026-10-01; PROD pending).** AI Interview exports retain **Overall Score + Verdict + Interview Ending** alongside the existing candidate/assessment/proctoring columns. No per-parameter Rating or Label columns are exported, regardless of configuration, candidate selection, or historical score parameters. Parameter detail remains in the recruiter report/PDF. Score, verdict and ending still use `app/helpers/aiInterviewVerdict.js` to match the report, including partial/unscorable attempts. Implementation: admin-node `app/models/Assessment.js`.

- **Resume in question generation.** The candidate's resume is sent on every `generate-question` turn and is now **used** to personalise questions (a `CANDIDATE RESUME` block, capped ~6000 chars) — anchored to role/JD. (Earlier the prompt explicitly ignored the resume; that instruction was removed.) `score-final` still does not receive the resume.

- **Off-topic acknowledgement (human-like steering).** `generate-question` makes the interviewer behave like a real human when a candidate drifts: before writing the next question, the model judges whether the previous answer engaged with the question (returned as `last_answer_engaged` in the JSON / `GenerateQuestionResponse`). If it did NOT (off-topic, irrelevant, a joke/song, a non-answer, a refusal), the `question` field MUST open with one short, warm steering sentence ("No worries — let's bring it back to the role: …") then ask the next question; if it did engage, no acknowledgement is added (so it never feels robotic). Still a single Gemini-Flash call — no extra latency. **Why this was needed (2026-06-26):** the steer-back previously only fired strongly for regex-detectable `refusal`/`shallow` signals from student-node (`isRefusal`/`lacksDepth`, `last_answer_signal`); a long off-topic answer (>25 words, no refusal phrase) got `last_answer_signal=null` and the soft "judge from history" hint was often skipped, so the interviewer asked the next question as if nothing was wrong. Making `last_answer_engaged` an explicit required field forces the judgement. The cheap deterministic `refusal`/`shallow` signals still short-circuit and set the hint; true off-topic detection is semantic and left to the model (score-turn's `relevance` is fire-and-forget and not available in time for the live turn).

- **Final-question wrap-up cue (2026-06-26).** student-node computes `is_last_question` for the upcoming turn (true when the `MAX_TOTAL_QUESTIONS` cap leaves no room after it, or asking it completes coverage of every parameter) and passes it to `generate-question`. When set, the interviewer opens with a short warm wrap-up cue ("Alright, last question before we wrap up — …") so the candidate isn't caught off guard when the interview ends right after their answer. Composes with the off-topic acknowledgement: steer-back first, then the wrap-up cue, then the question.

- **Candidate "evaluating" status after Done answering (2026-06-26, Assessment-React `interview.js`).** When the candidate clicks **Done answering**, the rotating status loader (`QLoader`) now shows for both the between-question pause (`thinkingPhase === 'next'`) and the final wrap-up (`'finalise'`), each with its own rotating copy ("Evaluating your response…", "Putting together your summary…"). Previously the loader only rendered when there was no question text, so the *previous* question stayed on screen during the few-second wait and it read as a frozen screen. The `finalise` phase is excluded from the secondary `HintRow` spinner to avoid a duplicate.

- **Active answer is saved before an automatic/manual interview end (fixed 2026-08-13, DEV + UAT).** Previously the countdown, **End Interview**, and proctoring-violation paths called `finalize()` directly. `finalize()` stopped/closed the active `MediaRecorder` and STT WebSocket without running the **Done answering** turn-save flow, then completed/scored the session. The full-session audio could therefore contain question 7 while `AIInterviewInteraction.candidateResponse` remained null, so the report said only 6 questions were attempted and showed no transcript for question 7. `Assessment-React/.../AIInterview/interview.js` now makes every ending path await the same `stopRecordAndSubmit({ endingInterview: true })` pipeline first: flush the recorder, finish streaming STT, fall back to batch STT when needed, persist the answer through idempotent `submitTurn(interactionId)`, and only then call `completeSession`. While ending, a successful turn save does not display/speak the generated next question. `turnSubmitInFlightRef` joins a simultaneous **Done answering** save, and `finalizeInFlightRef` joins concurrent timer/button/proctor finalization calls, preventing duplicate recorder stops, turn submissions, and session completion. A final-answer save failure prevents session completion rather than silently dropping the answer. UAT commit: `7ae4f61`.

- **Per-question context window + anti-repeat.** `generate-question` is sent the **last 4 turns** of full Q&A (`RECENT_TURNS_FOR_LLM = 4`) for follow-up context — a deliberate latency/cost tradeoff (full Q&A history pushes Flash latency to 5s+ by Q8). Separately it receives **`asked_questions`** — the text of *every* question asked this interview (no answers, so cheap) — and a prompt block forbidding repeats/rewordings. **Why (fixed 2026-06-27):** with only the recent turns in context, by Q8 the model no longer saw Q1-Q4 and re-asked them (commonly Q3 and Q8 repeated). The full asked-questions list is the authoritative anti-repeat signal. `score-final` receives the **full** transcript.

- **Live captions (streaming STT) — keep audio actually flowing (fixed 2026-06-27).** Candidate answers stream to FastAPI `/ai-interview/stt-stream` (Deepgram nova-3, `interim_results=True`) over a WS; each interim/final carries a `running` field the client renders live (`interview.js` `setTranscriptLine`). Symptom seen: captions box stayed empty during the answer and only filled at "Done answering" — that's the **batch-STT fallback** (MediaRecorder → `POST /ai-interview/stt`) firing because the live WS never delivered transcripts. Root causes hardened: (1) the WS-open timeout was **3s**, too tight for a cold WSS handshake on mobile, so `openSttSocket()` rejected and the turn went batch-only → raised to **8s**; (2) a **suspended AudioContext** never runs the capture worklet's `process()`, so no PCM is sent and Deepgram returns nothing → now `resume()` is retried and re-applied on `onstatechange` if the context is auto-suspended mid-turn (mobile backgrounding). The server/nginx WSS path itself is fine (verified end-to-end) — nginx `/ai-interview/` already does `proxy_http_version 1.1` + Upgrade/Connection headers on DEV and UAT.

- **Turn latency — Gemini "thinking" was silently ON (root-caused & fixed 2026-06-30).** Candidates reported an ~8s lag between answering and the next question on `POST /ai-interview/session/turn` (→ FastAPI `/ai-interview/generate-question`). Root cause was **not** load, proctoring contention, or the scoring semaphore (`/ai-interview/` is a `PRIORITY_PATH` and bypasses `MAX_CONCURRENT_SCORING`). The code calls `_no_think_config()` to disable Gemini 2.5 thinking (`thinking_budget=0`, its own comment: "saves 3-7s per call"), but the **`PortkeyGeminiClient` shim** in `utils/portkey_gateway.py` that translates google-genai config → LiteLLM's OpenAI schema **never forwarded `thinking_config`** — so it was dropped and Flash kept thinking on *every* question-gen and score-turn call. Measured on UAT: isolated Gemini call = 0.96s, but `generate-question` = 6-8s; with `reasoning_effort="disable"` = ~1.5s; 8 concurrent turns went from ~7s each → 2.2s total. **Fix:** `_ShimModels.generate_content` now reads `thinking_config.thinking_budget` and emits `reasoning_effort="disable"` (LiteLLM maps that back to Gemini `thinking_budget=0`); a positive budget forwards as `thinking={type:enabled,budget_tokens}`. Also added a **startup pre-warm** (`@app.on_event("startup")` in `main.py`) that fires one cheap Gemini call on boot so the SDK + TLS handshake to the gateway is warm before the first real turn (removes the ~1.5-2.5s cold-start the first candidate after a deploy hit). Net: live turn dropped **~8s → ~1.5s**. Same fix automatically speeds up `score-turn` (also a no-think priority call); `score-final` is unaffected (it deliberately uses `no_think=False` for quality). **General rule:** any latency win from `_no_think_config()` only takes effect if the gateway path forwards the thinking config — don't assume the google-genai `thinking_config` survives the LiteLLM hop.

- **Full-session mixed audio recording (added 2026-07-01, Q1-silent gotcha fixed 2026-07-02).** The admin Student Report's existing "Audio" button (already worked for Communication/Paragraph Reading via `student_answers.object_key`) never had anything to play for AI Interview. `Assessment-React/.../AIInterview/sessionRecorder.js` now records the **entire interview** — interviewer TTS + candidate mic — mixed into one continuous track via Web Audio API (`MediaStreamAudioDestinationNode` fed by both a `createMediaStreamSource(micStream)` and a `createMediaElementSource(ttsAudioEl)`, captured by one `MediaRecorder`) and uploads it through the same existing upload endpoint (filename containing "audio" so admin's pattern-matcher picks it up) — no admin-side UI change needed. `createMediaElementSource` only works because `interview.js` reuses one module-level TTS `<audio>` element (`ttsAudio.js`, gesture-unlocked in `instruction.js` via `primeTtsAudio` for iOS) for the whole session, never a fresh `new Audio()`. **Gotcha:** question 1's audio was silent — `startSessionRecording()`/`attachTtsToSessionRecording()` were only ever called inside `startRecord()`, which fires when the candidate's mic opens, and that happens *after* `speak()` finishes playing the AI's question (`autoStartMicIfReady` runs post-playback). So the very first question had already finished playing before the recording tap got wired up; every later question worked because the tap was already wired from the prior turn. Fix: `speak()` now calls `startSessionRecording({ ttsAudioEl: getTtsAudio(), mimeCandidate })` itself, before playback starts, on every call (idempotent — only wires branches not already connected); `micStream` is attached later via `attachMicToSessionRecording` once `startRecord()` acquires it. Admin reads recordings via `GET /assessment/getAudioVideoProctoring?assessmentAssignedId=...` (admin-node). Interviews given before this fix (or before the Q1 fix) have no/partial audio — the recorder can't retroactively capture a session that already ran.

- **Durable, reload-surviving upload (fixed 2026-07-17).** Diagnosed why ~10% of *completed* interviews (both UAT and PROD, consistent rate) had **no audio object in the bucket at all** — not a DB-write failure like the earlier gotchas, the upload never reached the server. Root cause: `finalize()` fired the upload as an **unawaited in-memory POST** (fire-and-forget), while `completeSession` + `fetchReport` land in ~1-3s and drop the candidate on the "Thank you" screen with no indication a multi-MB upload is still in flight. Any reload / tab-close / OS-backgrounding at that moment aborts the plain `fetch` (no `keepalive`, no `sendBeacon`, no `beforeunload` guard) and the blob — which only ever existed in that tab's memory — is lost forever. Confirmed via session_metadata: e.g. `completionReason: "admin_forced"` (candidate tab already gone when an admin ended it server-side) produces exactly this. Fix: **`sessionUploadQueue.js`** — a durable IndexedDB store (`ai_interview_uploads`/`pending`, keyed by `assessmentAssignedId`). On recording stop, `finalize()` now `enqueueRecording()`s the blob + chapters + a **snapshot of the scoped invite JWT** (sessionStorage is cleared on tab-close, so the token is stored alongside so a later drain can still auth via an explicit `Authorization` header — `uploadSessionAudio` gained an `extraConfig` param for this), then `drainPendingUploads()` attempts it; success deletes the record, failure leaves it queued. `initUploadQueueResumption()` (called from both `interview.js` and `instruction.js` mounts — the latter is the reload-landing page for already-completed OTP candidates) registers resume triggers: an immediate drain, a `window 'online'` listener, and a 30s tick. Net: the recording survives any number of reloads / a tab-close-and-reopen (within the ~12h token life) and keeps retrying until it lands, as long as the browser reopens the app with a connection. The only unrecoverable case left is a candidate who closes the tab and *never* returns (true fix for that would be chunked upload *during* the interview — **now built, see the periodic-flush entry below, 2026-08-12**). Verified the enqueue → failed-drain-stays-queued → retry-drain-succeeds flow + blob/auth/chapters integrity end-to-end in a headless browser before deploy.

- **"Time's up" audio silently lost — stopSessionRecording could hang (fixed 2026-07-17).** Even with the durable queue above, interviews that ended via the **client countdown timer** ("time's up") still lost audio. Root cause is a distinct bug from the upload issue: the client timer (`interview.js` `startElapsedTimer`, at `remaining <= 1`) calls `finalize()` **while the candidate is still mid-answer** — mic actively recording, STT socket open, audio graph under load — whereas normal completion (`submitTurn` → `dat.complete`) only finalizes *after* the answer was submitted and the graph is idle. `finalize()` starts with `stopSessionRecording()`, whose promise resolved **exclusively inside the MediaRecorder's `onstop`**. Under that mid-answer load some browsers are slow to, or never, fire `onstop`, so the promise **hung forever** → the `.then()` that persists+uploads the blob never ran → no audio, even though `completeSession`/`fetchReport`/the "Thank you" screen (all independent of that promise) proceeded normally, so the interview looked fine. Note there is *also* a server-side time-up (`aiInterviewHandler.js` ~L861 `isTimeUp`, `completionReason:"time_up"`, returned from `submitTurn` when `elapsedSec >= interview_duration`) — that path finalizes cleanly because it goes through the submit handler with the graph idle; the hang was specific to the *client* timer firing mid-answer. **(2026-08-06: that server-side `time_up` stamp turned out to be near-unreachable for exactly the reason described here — the client timer fires first, so `submitTurn` never runs again. See the `completionReason` entry below.)** Fix (`sessionRecorder.js` `stopSessionRecording`): call `recorder.requestData()` to force-flush the tail as a `dataavailable` **before** `stop()`, add a **3s timeout** that resolves with whatever chunks exist if `onstop` is late/absent, and salvage buffered chunks even when the recorder is already `inactive` (return them instead of `null`). The promise can no longer hang, so the recording is always enqueued. Verified hang / normal / already-inactive-salvage / truly-empty cases in isolation before deploy.

- **Drop-off audio — recording now flushed to storage every 20s during the interview (added 2026-08-12).** Closes the "only unrecoverable case left" called out in the durable-queue entry above: a candidate who closed the tab / lost power / walked out **mid-interview** lost the **entire** recording. Root cause is structural, not a bug — audio reached the server **only from `finalize()`**, which is reachable solely via the three `COMPLETION_REASON` paths (End button, client time-up, proctoring kill) or a server-signalled completion. Until then the whole recording lived only in that tab's in-memory `chunks[]`, and the component-unmount cleanup calls `teardownSessionRecording()`, which **discards** them (it never calls `stop()` and never enqueues). There was **no `beforeunload`/`pagehide`/`sendBeacon` handler anywhere** in the AIInterview folder, so an abandoned interview never even reached the IndexedDB durable queue — that queue only protects audio *after* `finalize()` has run. Net effect: transcript + scores completed server-side (they go through `completeSession`, fully decoupled from the audio) while the recording simply never existed — which is why dropped-off attempts showed as scored-but-audio-less. **Fix is a periodic cumulative flush, not true chunk streaming.** MediaRecorder puts the container header in **chunk 0 only**, so the per-second chunks are **not independently playable** and cannot be shipped individually and stitched naively. Instead `sessionRecorder.snapshotSessionRecording()` (new) returns the **cumulative** blob of everything recorded so far **without stopping the recorder**; `interview.js` uploads that snapshot every **20s** (`SESSION_AUDIO_FLUSH_MS`). A prefix of `chunks[]` is a well-formed streamable WebM missing only the trailing duration/cues, which the backend's existing `transcodeToMp3` ffmpeg step decodes fine (and if ffmpeg does choke, `uploadAudio` already falls back to storing the original container rather than losing the recording). Net: **stored audio is never more than ~20s behind the live interview**, regardless of how the interview ends — or doesn't. **The object key had to become stable for this to work.** `aiInterviewAPI.uploadSessionAudio` previously named the file `AI_Interview_audio_<assignedId>-<Date.now()>.<ext>`; with a flush every 20s that would strand a partial object per flush in the bucket. The timestamp is **removed** — the key is now `AI_Interview_audio_<assignedId>.<ext>`, so each flush **overwrites** the previous one. This is consistent with the DB side, which already upserts `student_answers` on `{assessmentAssignedId, questionId}`, so key and row now match 1:1 and the last (longest) write wins. Note `resolveAudioObjectName` swaps the extension to `.mp3` on successful transcode, so a transcode failure mid-run can leave one stray `.webm` alongside the `.mp3` — harmless, because the row always points at the newest/longest write. **Ordering guards are load-bearing**, since every flush and the final upload share one key and the partials are *shorter*: `interviewEndedRef` is set **synchronously** at the top of `finalize()` so no further flush is issued once finalize owns the recording, and `finalize()` **awaits any in-flight flush** (`flushInFlightRef`) before writing the complete recording — without that, a partial PUT started just before finalize could land *after* the final one and silently **truncate** the stored audio. Flushes also never overlap each other for the same reason. A failed flush needs no retry logic: the next tick sends a strictly longer recording to the same key, so it is self-healing, and failures are swallowed (a flush must never surface to or block the candidate). **Secondary safety net:** a `pagehide` handler enqueues the final sub-20s tail into the existing IndexedDB queue (`enqueueRecording`, with a scoped-JWT snapshot) for the next drain. Best-effort **only** — the page is being discarded, so an async upload would be killed in flight, and `sendBeacon` is not an option (audio far exceeds its practical size limit); the periodic flush is what actually provides the guarantee. It is guarded by the same `interviewEndedRef` so a partial can never overwrite a complete queued recording. **Segment rotation + server-side concat** (each segment a standalone file, minimal bandwidth) was considered and **deliberately deferred** — it needs recorder rotation on the mixed mic+TTS graph, segment ordering, and an ffmpeg concat step in the report path, whereas the cumulative flush needed **no backend change at all**. The cost is re-uploading a growing blob, which is acceptable at ~3-4 MB for a 20-minute interview. Files: `Assessment-React/.../AIInterview/` `sessionRecorder.js`, `interview.js`, `aiInterviewAPI.js`. Tests: `__tests__/sessionSnapshot.test.js` (5, `node --test`) pinning that a snapshot does **not** stop the recorder, that snapshots grow monotonically, that a drop-off snapshot holds the same audio a normal stop would, and that snapshot returns `null` after teardown so no partial can overwrite a final upload. **DEV + UAT live 2026-08-12; PROD pending.** Interviews given before this ships to an env still lose their audio on drop-off — nothing to backfill, the recording never left the browser.

  **(2026-09-04: the "PROD pending" above is stale — PROD got this with `release-v1.38-hotfix-1`, rolled out 2026-08-24 12:06 UTC. It works there: 2 of 3 abandoned v1-route interviews since then kept their audio, which was impossible before. See the v2 entry below for where audio is still being lost.)**

- **v2 recorded no session audio at all — ported the whole arrangement (fixed 2026-09-04, DEV + UAT).** Everything above lives in **v1 `Assessment-React`**. `assessment-react-v2` — which serves **every Mix & Match float invite and every signed-in institute student**, i.e. roughly half of PROD's AI-interview traffic — had a `MediaRecorder` in `AIInterviewPanel.tsx` and threw its output away: the per-turn blob fed `transcribeInterviewRecording` (batch-STT fallback) and `fetchDeliveryTelemetry` (non-English pacing numbers), both of which are pass-throughs to FastAPI that persist nothing, and then the closure exited. No `sessionRecorder`, no `uploadSessionAudio`, no `a55c5db4` questionId, and it never fed v2's own durable `lib/uploadQueue.ts`. The recording was mic-only too — the interviewer's voice was never captured. **Measured on 2026-09-04, counting only from 2026-08-24 12:06 UTC when the v1 flush actually reached PROD with `release-v1.38-hotfix-1`: v1 route 13/17 sessions have audio (11/14 completed, 2/3 abandoned); v2 route 0/16 (11 completed, 5 abandoned). UAT since 2026-08-13: v1 2/2, v2 1/82.** The split is exact session-by-session, and `assessment_corporate_map.mix_match_group_id IS NOT NULL OR assessment_institute_map_id IS NOT NULL` is a reliable "was served by v2" proxy in SQL. **Fix ports v1's arrangement onto v2's own plumbing.** New `src/lib/sessionRecorder.ts` mixes the candidate mic and the interviewer TTS into one `MediaStreamAudioDestinationNode` on the **shared** `getAssessmentAudioContext()`; `ttsPlayback.prepareTtsPlayback` connects its buffer source to `sessionMixNode()` alongside `context.destination`. **The `<audio>` element fallback in `elementTtsPlayback` is deliberately NOT tapped** — `createMediaElementSource` re-routes the element through the graph, and that path exists precisely for the cases where the graph is what is broken (`decodeAudioData` rejected, context won't resume), so tapping it risks silencing the interviewer for the candidate to improve a recording. On that fallback the recording holds the candidate only. New `src/lib/sessionAudio.ts` holds the policy: `SESSION_AUDIO_FLUSH_MS = 20_000`, the seeded placeholder `SESSION_AUDIO_QUESTION_ID`, and the **stable** key `AI_Interview_audio_<assignedId>.<ext>` (same name v1 writes, so the two apps' recordings are indistinguishable to admin and a re-attempt overwrites rather than orphans). `uploadQueue.ts` gained `uploadRecordingNow()` (a direct send that skips IndexedDB — queueing a cumulative blob every 20s would pile up dozens of records of one interview and hold the queue against the takes behind them, and retrying is pointless when the next flush carries strictly more audio), `putSessionAudio()` and `queueSessionAudio()`, plus an optional `filename` on `enqueueRecording`. **No backend change was needed**: v2 posts to `students/mix-match/assessment/:id/upload-audio`, whose handler `uploadMixMatchAudio` does a membership assert and then calls **the same `exports.uploadAudio`** v1 has always used — so the MP3 transcode, the stable-key overwrite and the `student_answers` upsert all already worked. (`assertMember`'s `OR (o.group_id IS NULL AND aas.assessment_assigned_id = o.owner_id)` branch is what lets a non-Mix-&-Match single assignment through that route.) Wiring in the panel: `startSessionRecording` fires the moment the shared stream goes live — **before** the first question is spoken, not when the mic opens to answer it, which is v1's Q1-silent lesson; a 20s interval flushes `snapshotSessionRecording()`; `pagehide` **and component unmount** hand the tail to the durable queue (unmount matters because `pagehide` does not fire for a Back out, a module switch, or a page-level proctoring end); and `finalizeSessionAudio()` runs from the single `phase === "complete"` effect, which every ending route reaches. Ordering guards are load-bearing exactly as in v1 — `sessionAudioEndedRef` set synchronously, one flush at a time, and the final write awaits any flush in flight — because every write shares one key and the partials are shorter. A completed-but-unstored recording falls back to the durable queue (worth retrying, unlike a flush). **Deliberately not ported: chapters.** v2 has no jump-to-question markers, so a v2 recording gets the plain admin player. Tests: `sessionRecorder.test.ts` + `sessionAudio.test.ts`, 18 cases via `node --test` (mix graph wiring, snapshot does not stop the recorder, monotonic growth, a drop-off snapshot equals what a completed stop would store, the `onstop`-never-fires timeout salvage, already-inactive salvage, teardown leaving nothing that could overwrite a stored interview, and the object-key rules). Commit `f9f5f29`. Interviews taken on v2 before this ships to an env have nothing to backfill — the audio never left the browser.

- **v2 answer submit never waits on an upload; every recording is resolved under "Submitting…" (2026-09-24, DEV + UAT; PROD pending).** The trigger was Kashish Katare (PROD, 2026-09-23, ~0.3 Mbps uplink). She spent about 3 of her 12 minutes on the "thinking" screen and hit `time_up` after 5 of 12 questions, because Submit awaited the answer-clip upload (16–59 s each) while the 20 s cumulative session flush competed with it for the same uplink. Sakshi's flushes re-sent 206 MB for a 12.5 MB interview. How it works now in `assessment-react-v2` and student-node:
  - **Turn:** the turn carries the transcript only. The next question is generated from `answerText`, and the audio was never read on that path. The **Submit click switches to "thinking" at once**. What remains before the request goes out is `stt.finish()` (the live STT's last words, capped at 2.5 s, so the end of the answer is not clipped); the next question then takes about 2.2 s server-side in fastapi `generate-question`.
  - **Answer clip:** it goes into the durable IndexedDB queue (`queueInterviewAnswer`, `persistAnswer:false`). The queue retries with backoff until the clip lands and survives a reload or a closed tab. When the upload lands, student-node's `uploadAudio` links it to its interaction: it sets `responseObjectKey` from the name `AI_Interview_answer_<assignmentId>_<interactionId>.<ext>`, validated against the route's assignment (`linkAiInterviewAnswerClip`). The reading pass falls back to that key (`interactionAnswerClip`).
  - **Lost turns:** a turn that gets no response (network error, 502/503/504) is re-sent after 2/4/8/12/16/16/16/16 s (~90 s in total; `src/lib/turnRetry.ts`, updated 2026-10-22, DEV + UAT, PROD pending), and the thinking line reads "Reconnecting to the interviewer…" while it waits. `submitTurn` replays an already-answered interaction (`helpers/aiInterviewTurnReplay.js`): it returns the next question already asked, or the wrap-up, instead of generating a second one. 4xx and 500 responses are final. This was seen on DEV when a student-node redeploy returned 502 on a live turn. The old 26 s window was too short: on UAT 2026-10-22 (attempt `714aa695`) a student-node + fastapi redeploy returned 502 for ~28 s. The last retry landed 1 s before fastapi was up, so the candidate was left on "Failed to generate question" with the manual **Record answer** button. That button is only the error fallback; a normal turn starts listening on its own.
  - **One pass of a turn at a time (2026-10-22, DEV + UAT; PROD pending).** A retry that arrived while the first pass was still writing the next question used to find the answer saved and no next question, and run the turn again: two different next questions and two LLM calls. `submitTurn` now claims the interaction first (`acquireTurn` in `helpers/aiInterviewTurnReplay.js`). The claim is an atomic conditional UPDATE that writes `question_metadata.turnClaimToken` / `turnClaimedAt`, so it holds across pods. The holder refreshes it every 10 s and removes it when the pass ends, whether it succeeded or failed. A second copy waits up to 20 s and then does one of three things: replays the holder's next question; takes the turn over if the holder let go without asking anything, or left a claim more than 30 s old (a process killed mid-turn); or answers **503** "Your previous answer is still being processed", which the app retries. There is no schema change. Development `9aa6d054`, UAT `dc464772`.
  - **Retry bounds (v2 `src/lib/turnRetry.ts`, same date).** The whole turn, every attempt and wait included, is capped at **150 s**. The sleeps alone add up to ~90 s, but a hung request is not bounded by them. An `AbortSignal` cancels the request in flight and the sleep when the panel unmounts or the interview ends, and a late response is then ignored. Only status 0 (set by `jsonRequest` when `fetch` got nothing back), 502, 503 and 504 are retried. An error with no status, such as "Assessment session required", is final. "Reconnecting to the interviewer…" is its own state, so the rotating thinking lines no longer overwrite it. Development `6668d1a`, UAT `98ab9ec`. **PROD order:** student-node first, then v2.
  - **Session flush:** every **60 s** (was 20 s), and skipped while anything is queued. The final cut goes through the same queue. The queue's `send` waits for any in-flight flush first, because both write one object key and a shorter partial landing last would truncate the stored interview.
  - **End:** "Submitting…" appears **the moment the interview ends**. It used to hold about 10 s on "Interview complete" behind an in-flight flush. `awaitBeforeDrain` makes the submit's drain wait until the final cut is queued, then `drainSittingUploads(SUBMIT_UPLOAD_WAIT_MS = 10 min)` waits for the sitting's queue to empty. Meanwhile the overlay shows "Uploading your recordings. Please keep this tab open." After 10 min the submit proceeds anyway, so a candidate is never trapped.
  - **Deploy order:** student-node first (clip linking and turn replay), then v2. Commits: student-node `84871d17`, `7f14bb96`; v2 `537a550`, `753641a`, `603dd80`, `9e94cbe`, `092e7ed`. UAT v2 `4eb8fe9`.

- **Jump-to-question chapters in the admin audio player (added 2026-07-06).** Extends the full-session recording above: `interview.js`'s `speak()` now also drops a chapter marker `{n, offsetMs, text}` on every genuine question (skips the "couldn't hear you" retry apology) using `sessionRecorder.getRecordingElapsedMs()` — the SAME clock that drives the recording, so there's no client/server clock-skew risk. The accumulated array is sent once at `finalize()` as a `chapters` multipart field alongside the session-audio upload (`uploadSessionAudio`). student-node's `uploadAudio` handler stashes it (as-is, already a JSON string) into `student_answers.answer_text` — unused for this row otherwise, so **no schema change**. admin-node's `getAudioVideoProctoring` now also selects `answer_text` and best-effort `JSON.parse`s it into a `chapters` field per row (silently `null` if it's not valid chapters JSON — e.g. a real text answer from another assessment type). admin-react's chain (`StudentReport.getMediaKeys` → `actions.js` `fetchMediaUrls` → `AudioVideoModal`) carries `chapters` through to the modal, which now renders a clickable "Jump to question" list under the `<audio>` element — clicking a row sets `audioEl.currentTime` and plays from there. Recordings made before this fix (or any non-AI-Interview audio/video row) simply have no `chapters` → plain player, unchanged. Two class-body-duplicate `getAudioVideoProctoring` methods exist in `admin-node/app/models/Assessment.js` (~12742 and ~13411) — only the **second** one is live (JS re-declares the method); the first is dead code, intentionally left untouched.

- **Chapters shipped but never worked — `@fastify/multipart` `fieldSize: 100` (fixed 2026-07-07).** The chapters feature above deployed clean but every candidate's chapter list still came back empty. Root cause: student-node's `index.js` registers `@fastify/multipart` with `limits.fieldSize: 100` (bytes) — a global cap on every multipart **text field**, not just files. `assessmentAssignedId`/`questionId` are UUIDs (~36 chars) so this ceiling was invisible for years; the `chapters` JSON field is the first field ever to exceed it, and `@fastify/multipart` **silently truncates** rather than erroring, so `answer_text` got cut off mid-question-1-text with no closing brackets — malformed JSON, `JSON.parse` in admin-node's `getAudioVideoProctoring` throws internally and is caught, returning `chapters: null`, indistinguishable from "no chapters stored." No error anywhere in the request path on either side. Fix: raised `fieldSize` to `1 * 1024 * 1024` (1MB, matching the library's own default). Verified live end-to-end post-deploy: minted a scoped JWT + posted a 346-byte `chapters` field through `POST /students/assessments/uploadAudio` on UAT, confirmed the full untruncated JSON round-tripped into `student_answers.answer_text`. **Interviews given between the chapters feature's deploy and this fix have permanently-truncated/lost chapter data** (the original full offsets only ever existed transiently in the candidate's browser) — no backfill possible, only the plain player works for those; new interviews are unaffected going forward.

- **Session-audio upload silently failed the DB write (fixed 2026-07-02).** The `questionId` sent with the full-session audio upload (see above) was the literal string `'ai_interview_full_session'` — not a UUID. `student_answers.question_id` is `uuid NOT NULL` with an FK into `assessment.questions`, so the Prisma insert threw; the handler's surrounding try/catch (`app/handlers/assessmentHandler.js` `uploadAudio`, intentionally non-fatal — audio upload must never block interview completion) swallowed it and still returned 200. Net effect: Oracle Object Storage upload genuinely succeeded (`audio/AI_Interview_audio_<assessmentAssignedId>-<ts>.webm` in the bucket) but **no row ever appeared in `student_answers`**, so admin's `getAudioVideoProctoring` (which just does `SELECT ... WHERE assessment_assigned_id = $1`) returned 404 and the Student Report's mic icon stayed empty — even though the recording existed. Fix: seeded a permanent placeholder row in `assessment.questions` (fixed id `a55c5db4-a546-41a4-b103-c17401e82b4e`, domain+type = existing `AI_Interview`/`AI_INT`, `is_active=false`) in every env, and `aiInterviewAPI.js` now sends that real UUID as `questionId`. `object_key` stored is the bare filename (no `audio/` folder prefix — matches the Communication/Paragraph-Reading convention already in the table). **4 UAT candidates backfilled** (2026-07-02) by cross-referencing `assessment_assigned_id`-prefixed objects already sitting in the `pl-uat-assessment` bucket under `audio/` against missing `student_answers` rows: `37c02d71-9b57-426a-bddd-7bcb1f67951d`, `51ede23f-2a12-4255-9869-b4ad3e8bf7c0`, `3d66bb04-203f-4603-a82c-e20264d90069`, `f89e30a3-bc64-4de4-bedc-40002793b4d6`. Earlier candidates (before the recording feature existed, or before this fix's UAT deploy) have nothing in the bucket to backfill — 404 for those is correct, not a bug.

- **Session recording was forward-only, no scrubbing/speed control — transcoded to MP3 (2026-07-03).** The uploaded full-session recording (see above) is raw `MediaRecorder` output — webm/opus on Chrome, mp4/aac on Safari — which `MediaRecorder` writes as a live stream with no duration header or seek index. Any player (including the admin Student Report's audio widget and a plain download) can only play it forward: no scrub-back, no playback-rate change. Fix: `student-node`'s `uploadAudio` handler (`app/handlers/assessmentHandler.js`) now detects this specific upload by its fixed placeholder `questionId` (`a55c5db4-a546-41a4-b103-c17401e82b4e`, same id used for the DB-write fix above) and re-encodes the buffer to a proper MP3 via a new `app/helpers/audioTranscode.js` (shells out to the system `ffmpeg` binary — `libmp3lame`, 128k — no new npm dependency) before it reaches Oracle Object Storage. `filename`/`mimetype`/`Content-Type`/`student_answers.object_key` all switch to `.mp3`/`audio/mpeg`. Best-effort: if ffmpeg fails, the original container is uploaded unchanged rather than losing the recording. Scoped to only this upload — Communication/Paragraph-Reading audio (different `questionId`s) are untouched and still store their native container. Requires `ffmpeg` in the `student-node` Docker image (`RUN apt-get install ... ffmpeg`, added to the Dockerfile alongside the existing chromium/libreoffice deps) — deployed DEV + UAT 2026-07-03. Recordings uploaded **before** this fix remain in their original webm/mp4 container (not retroactively transcoded).

- **Report PDF rendered non-English answers as tofu boxes — missing Indic fonts in the image (fixed 2026-07-06).** AI-Interview report PDFs (and the other Puppeteer-rendered report types) showed □□□ boxes for Tamil/Hindi/etc. answer + question text. The report is rendered by **Puppeteer/headless-Chromium** printing `public/aiInterviewReport.html` (`student-node` `Assessment.js` `generateAIInterviewReport`), and glyph coverage depends entirely on the fonts installed in the Docker image. Root cause: the image only ever got Indic **Noto** fonts *incidentally* via `libreoffice`'s recommended deps, and the report templates declared only `Inter`/`Arial` with **no Indic fallback** — so any image built slimmer / without those recommends lost every Indic + Nastaliq script and rendered tofu. AI Interview supports **14 response languages / 10 scripts** (enum source of truth: `admin-node/app/schemas/assessment.js` `responseLanguage`): English, Hindi, Hinglish, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Assamese, Urdu. Two-part fix in `student-node`: (1) **Dockerfile** now explicitly installs `fonts-noto-core fonts-noto-ui-core fonts-noto-extra fonts-noto-color-emoji fonts-indic` (note: `fonts-noto-extra` carries **Noto Nastaliq Urdu** on bullseye — the standalone `fonts-noto-nastaliq-urdu` package does **not** exist there), guaranteeing all 10 scripts independent of libreoffice; (2) the 4 report templates (`aiInterviewReport.html`, `communicationReport.html`, `hinglishReport.html`, `roleBasedReport.html`) append a Noto Indic + Nastaliq fallback chain to the `body` font stack (additive — English still resolves to Inter/Arial first). **Because the real fix is fonts baked into the image, it only takes effect on an image rebuild** — a template-only change won't rescue an image lacking the fonts. Verified end-to-end: the rendered PDF embeds `NotoSans{Tamil,Devanagari,Telugu,Kannada,Malayalam,Bengali,Gujarati,Gurmukhi,Oriya}` + `NotoNastaliqUrdu` as subsetted fonts and shows clean glyphs for all scripts. Deployed **DEV + UAT 2026-07-06**; **PROD pending** (needs the student-node image rebuilt there — `~/autodeploy.sh` / no-cache build).

- **Scorer rejected the platform's own config — every interview "Not scored" since 12 Aug (fixed 2026-08-20).** FastAPI's `score-final` requires a `description` on every entry of `evaluation_parameters` and answers **422** when one is missing. **141 of the bank's 330 stored parameters have none** — the admin wizard did not always keep it (see the v2 wizard's dropped-description bug, fixed the same week). `runScoringForAssignment` forwarded `config.evaluationParameters` verbatim, so a complete 8-of-8 interview with a full transcript failed validation, was retried three times by the cron, and then gave up for good with `calculation_error=true` and a report reading **"Not scored"**. `scorerParameters(config)` in `student-node/app/handlers/aiInterviewHandler.js` now normalises before sending: a missing `description` falls back to the parameter's own **name**, a nameless entry is dropped, a non-numeric `weight` becomes 0. A parameter called "Technical Communication" described as "Technical Communication" scores perfectly well; a 422 scores nothing, ever. Verified against a stuck session — the same assignment that had failed three times scored 28/100 across all five parameters. DEV + UAT live 2026-08-20 (`9b62cf31`); PROD pending. To recover already-stuck rows, reset `calculation_error=false, calculation_attempts=0, scores_calculated=false` and let the cron retry.

- **Historical in-code live-turn OpenAI fallback — superseded on DEV/UAT by central task policies; still applies to PROD (DEV + UAT 2026-10-06; PROD 2026-10-07).** Every `_gemini_json_priority` call — generate-question (probes, must-ask, language-switch reframe), Hinglish → Roman, phone-interview turns, suggest-params/map-questions — sends per-request LiteLLM routing (`_live_gateway()` in `routers/ai_interview.py`): `timeout: 12` s per attempt, `num_retries: 0`, then `fallbacks: [{model: <openai>, reasoning_effort: "none"}]`. Map `LIVE_OPENAI_FALLBACK` is keyed by gateway model name: `gemini-3-flash-preview` → `gpt-5.4-mini`, `gemini-3.1-flash-lite` → `gpt-6-luna`, `gemini-3.8-flash` → `gpt-6-luna`. Before this a hung Gemini call held the turn for the router default (600 s × 3 retries); PROD `gemini-3-flash-preview` latency is p50 1.9 s / p95 8.3 s / p99 19 s / max 82 s. The shim (`utils/portkey_gateway.py`) forwards the options in `extra_body` and sets the SDK timeout to `12 × (fallbacks + 1) + 5` s. Background scoring keeps router defaults and the gateway's per-model OpenAI chain (see *Infrastructure/ai-gateway.md*), except **score-final**, which carries `FINAL_SCORE_GATEWAY` → `gpt-6-luna` at reasoning `low` (DEV + UAT 2026-10-06; Development `fdf7198`, UAT `6a927b3`); the listener (`gemini-2.5-pro`) has no OpenAI hop. **Gotchas:** (1) a plain string fallback fails — OpenAI rejects Gemini's `reasoning_effort` `"disable"`/`"low"`, so the fallback entry must override it to `"none"`; (2) `gpt-5.4-mini` and `gpt-6-luna` must be registered in that env's LiteLLM (DB models, funded OpenAI key — DEV + UAT 2026-10-06, PROD 2026-10-07). An unregistered fallback does not break the primary Gemini call, it just has no fallback; (3) the in-code Gemini→Gemini retry is skipped for live calls, the gateway chain already ran. Fallback calls send candidate answers to OpenAI (US); accepted for PROD on 2026-10-07. Verified with LiteLLM `mock_timeout`: probe served by `gpt-5.4-mini` in ~4–6 s, must-ask in ~1–3 s. STT (Scribe ↔ Sarvam/Deepgram) and TTS (ElevenLabs → Sarvam) already had their own provider fallbacks; score-turn failures were already non-fatal. **Deploy note:** DEV + UAT run this as a two-file overlay on the previous image (rollback tag `:api-pre-live-fallback`) because a full fastapi rebuild pulls unpinned torch/CUDA (and DEV's disk was full). Code: Development `34b0a6a`, UAT `19b6dfc`, PROD `release-v1.41-hotfix-1` `bd27d9c` + `57396ee` (score-final), image `pl-fast-api:2026-10-07-05-36-47-release-v1.41-hotfix-1`; rollback image `2026-10-06-16-46-46-release-v1.41-hotfix-1`.

- **Historical scoring model configuration (superseded on DEV/UAT) — must exist in the LiteLLM gateway (gotcha, fixed 2026-06-27).** `routers/ai_interview.py` defines `GEMINI_MODEL = "gemini-2.5-pro"` (score-final, quality) and `GEMINI_FAST_MODEL` (generate-question, score-turn, suggest-params — speed), **now `"gemini-3-flash-preview"` as of 2026-07-18** (was `gemini-2.5-flash`). **Exact group name matters:** plain `gemini-3-flash` and `gemini-3.0-flash` are NOT registered groups and 400 with `litellm.BadRequestError: LLM Provider NOT provided` — only `gemini-3-flash-preview` resolves. Verified on the gateway before switching: honours `thinking_budget=0` (Gemini 3 still accepts the no-think config) and returns clean JSON at ~1.5s vs ~1.0s on 2.5-flash. Note `GET /v1/models` on the gateway returns an empty list, so you cannot enumerate valid groups — you must probe candidate names with a real `generate_content` call. Every `/ai-interview/*` LLM call must use one of these constants. **Do not hardcode a model string** — `score-final` had `model="gemini-3.5-flash"` hardcoded, a model group that does **not exist** in the LiteLLM gateway and has **no fallback group**, so litellm fell through to a direct Vertex AI attempt and 500'd on missing Google ADC creds. Symptom: AI interviews **completed but were never scored** — `assessment_assigned_students.calculation_error=true`, `calculation_attempts` maxed at 10, no `ai_interview_scores` row, blank report. question-gen/score-turn were fine because `gemini-2.5-flash` exists. Fix = use `GEMINI_MODEL`. If adding a new model, confirm it's a configured group in the gateway first. To recover a stuck row: reset `calculation_error=false, calculation_attempts=0, scores_calculated=false` and let the score cron retry (or call `aiInterviewHandler.runScoringForAssignment({assessmentAssignedId})` directly).

- **Confusion handling — reword at most once, then move on (changed 2026-07-10).** When a candidate answers with a confusion-shaped reply ("I don't understand", etc., `isConfusion()`), the interviewer rewords the current question **at most once** — `MAX_REFRAMES_PER_QUESTION` was reduced **2 → 1** (`student-node/app/handlers/aiInterviewHandler.js`). If the candidate is *still* confused by the reworded version, the code no longer reframes again; instead it advances to a **genuinely new parameter** and never issues a same-parameter depth follow-up (a `stillConfused` answer now suppresses `wantFollowup` — drilling into "I still don't get it" makes no sense). A new `last_answer_signal = "confused"` is emitted (alongside the existing `refusal`/`shallow`) so `generate-question` steers appropriately. Rationale: a perpetually-"confused" candidate could previously stall a single question through repeated rewordings; one reframe is enough before moving the interview forward. (Trailing-refusal / candidate-unwilling termination is unchanged and still ends the interview absolutely.) **Since 2026-07-31 this branch is also the first entry point for the Hinglish mid-interview language switch** — "I don't understand Hindi" matches `isConfusion()`, so the reframe call now carries `detect_language_change` + the candidate's utterance in `prior_turns`, and an honoured language switch pre-empts the reword (and does NOT consume the one reframe). See the language-switch entry above.

---

## File Reference

### 1. AI Engine (FastAPI)

#### Router — `ai_interview.py`
**Path:** `fastapi-ai-engine/routers/ai_interview.py`

**Endpoints:**

| Endpoint | Purpose |
|----------|--------|
| `POST /ai-interview/suggest-parameters` | Suggest skills / topics / seniority defaults from a job role |
| `POST /ai-interview/generate-question` | Generate next adaptive question (initial + follow-ups handled in one path, based on conversation history) |
| `POST /ai-interview/score-turn` | Score a single candidate turn (used during the interview for adaptive routing) |
| `POST /ai-interview/score-final` | Generate the final report — overall + category scores + recommendation |
| `POST /ai-interview/parse-resume` | Extract structured data from resume text |
| `POST /ai-interview/tts` | **Text-to-speech** — ElevenLabs Payal/Anika (Flash v2.5); auto-falls-back to Sarvam Bulbul v3 (`ritu`), then Deepgram Aura-2 (`aura-2-thalia-en`, English-only). Body: `{ text, voice?, language? }`; `language` is the question-language name (`Hindi`, `English`, `Tamil`…): ElevenLabs gets `language_code=hi` for Hindi, Sarvam gets the matching `xx-IN` code; absent → Devanagari in the text selects Hindi. Returns audio bytes (mp3). |
| `POST /ai-interview/stt` | **Speech-to-text (REST)** — upload an audio file, Deepgram `nova-3` returns the transcript. |
| `WS   /ai-interview/stt-stream` | **Live STT bridge** — proxies browser mic frames to Deepgram `nova-3` live transcription, forwards interim + final transcripts back over the socket. |

**Key payloads:**

`GenerateQuestionsRequest`:
```python
jobRole: str
skills: List[str]
seniority: str
jobDescription: Optional[str]
domain: Optional[str]
numberOfQuestions: Optional[int] = 5
questionTypes: Optional[List[str]]  # technical, behavioral, situational, case_study
```

`EvaluateResponseRequest`:
```python
question: str
answer: str
questionType: Optional[str] = "technical"
jobRole: Optional[str]
skills: Optional[List[str]]
seniority: Optional[str]
domain: Optional[str]
expectedTopics: Optional[List[str]]
```

`GenerateReportRequest`:
```python
jobRole: str
skills: List[str]
seniority: str
domain: Optional[str]
jobDescription: Optional[str]
conversationHistory: List[Dict]  # [{question, answer, evaluation}, ...]
candidateName: Optional[str]
```

**AI Model Strategy:**
- Primary: Gemini 2.5 Pro via `genai.Client`
- Fast path: **Gemini 3 Flash** — `GEMINI_FAST_MODEL = "gemini-3-flash-preview"` (switched from 2.5-flash 2026-07-18) for question gen + score-turn (latency-sensitive paths)
- DEV/UAT live calls use gateway task policies; PROD retains the in-code routing documented in *Live-turn OpenAI fallback*.
- Temperature: 0.3 (for consistency)
- PostHog tracking on all endpoints

**Voice Stack (TTS + STT):**

| Concern | Provider | Model / Voice | Env Var |
|---|---|---|---|
| TTS primary | ElevenLabs | `eleven_flash_v2_5` + voice **Payal** (`CpLFIATEbkaZdJr01erZ`, Indian female, hi/Indian-English, conversational) | `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODEL_ID` |
| TTS fallback | Deepgram | `aura-2-thalia-en` (US English female) — used if `ELEVENLABS_API_KEY` is missing or the ElevenLabs call errors | `DEEPGRAM_API_KEY` |
| STT (file + live) | Deepgram | `nova-3` (REST `/stt` + WebSocket `/stt-stream`) | `DEEPGRAM_API_KEY` |

The `/tts` endpoint also accepts an optional `voice` body param — values starting with `aura` route to Deepgram; anything else is treated as an ElevenLabs voice ID. The Assessment-React frontend sends the admin-chosen `voice_id` from the session config (falls back to backend default when null). **Don't** hardcode an `aura-*` voice in the frontend `tts()` call — that forces the Deepgram path and silently overrides the admin's ElevenLabs voice selection (this was a bug, fixed 2026-06-25).

Source-code defaults in `routers/ai_interview.py` are `EXAVITQu4vr4xnSDxMaL` (Sarah / US English) for the voice ID and `eleven_flash_v2_5` for the model — these are only effective when the env vars are not set. All deployed environments (DEV today) override the voice to Payal via `.env`.

---

### 2. Admin Backend

#### Model — `AIInterview.js`
**Path:** `admin-node/app/models/AIInterview.js`

**`assignAIInterviewAssessment()`**
Parameters: `entityId, entityType, name, startTime, endTime, bulkUploadData, interviewConfig, allowProctoring`

In a transaction:
1. Finds `AI_Interview` assessment type (must exist — run migration first)
2. Finds or creates `AI_Interview` assessment domain
3. Calls FastAPI to generate initial questions
4. Creates `AssessmentSet` with `roleName` and `seniority`
5. Creates `AIInterviewConfig` with job role, skills, seniority, domain, JD, duration, follow-up settings
6. Creates assessment sections and stores generated questions
7. Creates `AssessmentInstituteMap` or `AssessmentCorporateMap`
8. Assigns each student via `AssessmentAssignedStudent`

**`startInterviewSession(assessmentAssignedId)`**
- Gets assignment with config
- Creates `AIInterviewSession` (status: IN_PROGRESS)
- Updates assignment status to INPROGRESS
- Returns session ID and initial screening questions

**`submitInterviewAnswer({ sessionId, questionId, candidateResponse, responseObjectKey })`**
- Creates `AIInterviewInteraction` record
- Sends to FastAPI for evaluation with conversation context
- Updates interaction with scores
- Generates follow-up if `needsFollowUp` is true

**`completeInterview(sessionId)`**
- Gets all interactions
- Calls FastAPI `/ai-interview/generate-report`
- Creates `AIInterviewScore` record
- Updates session to COMPLETED, assignment to COMPLETED

**`getInterviewProgress(assessmentAssignedId)`**
- Returns session status, question count, answered count, scores

#### FastAPIService methods
**Path:** `admin-node/app/service/FastAPIService.js`

| Method | FastAPI Endpoint |
|--------|------------------|
| `generateAIInterviewQuestions()` | `POST /ai-interview/generate-questions` |
| `evaluateAIInterviewResponse()` | `POST /ai-interview/evaluate-response` |
| `generateFollowUpQuestion()` | `POST /ai-interview/generate-follow-up` |
| `generateInterviewReport()` | `POST /ai-interview/generate-report` |

#### Routes
**Path:** `admin-node/app/routes/aiInterview.js`

| Method | Path | Handler |
|--------|------|--------|
| `POST` | `/ai-interview/assign` | `assignAIInterview` |
| `GET` | `/ai-interview/progress/:assessmentAssignedId` | `getAIInterviewProgress` |
| `GET` | `/ai-interview/results/:assessmentAssignedId` | `getAIInterviewResults` |
| `GET` | `/ai-interview/analytics/:assessmentMapId` | `getAIInterviewAnalytics` |
| `GET` | `/ai-interview/config/:assessmentSetId` | `getAIInterviewConfig` |

---

### 3. Student Backend

#### Model — `AIInterview.js`
**Path:** `student-node/app/models/AIInterview.js`

| Method | Purpose |
|--------|--------|
| `startInterview({ assessmentAssignedId })` | Create session, get initial questions from FastAPI, create interaction records |
| `submitAnswer({ sessionId, interactionId, candidateResponse, responseObjectKey })` | Evaluate response, generate follow-up if needed |
| `getNextQuestion({ sessionId })` | Get adaptive next question based on conversation history |
| `completeInterview({ sessionId })` | Generate final report, create score record, mark complete |
| `getInterviewStatus({ assessmentAssignedId })` | Get session progress |
| `getInterviewResult({ assessmentAssignedId })` | Get full completed interview data |

#### Routes
**Path:** `student-node/app/routes/aiInterview.js`

| Method | Path | Handler |
|--------|------|--------|
| `POST` | `/ai-interview/start` | `startInterview` |
| `POST` | `/ai-interview/submit-answer` | `submitAnswer` |
| `POST` | `/ai-interview/next-question` | `getNextQuestion` |
| `POST` | `/ai-interview/complete` | `completeInterview` |
| `GET` | `/ai-interview/status/:assessmentAssignedId` | `getInterviewStatus` |
| `GET` | `/ai-interview/result/:assessmentAssignedId` | `getInterviewResult` |

#### Final Scoring Pipeline (production truth)

Final scoring does **not** run on the candidate's request path. It is driven by the
generic assessment-scoring cron, the same one used for aptitude/communication:

1. `aiInterviewHandler.completeSession()` (`student-node/app/handlers/aiInterviewHandler.js`)
   marks the session `COMPLETED`, sets the assignment `submitted=true`, and flips
   `scores_calculated=false` whenever **at least one turn was answered** (see
   thresholds below).
2. `script/calculatePendingAssessmentCron.js` runs **every minute**, picks **one** pending
   assignment (`attempted=true, submitted=true, scores_calculated=false, is_processing=false`),
   atomically locks it (`is_processing=true`), and calls
   `Assessment.calculateAssessmentScore({ assessment_assigned_id })`.
3. For `assessmentType === "ai_interview"`, that delegates to
   `aiInterviewHandler.runScoringForAssignment()`, which calls FastAPI
   `POST /ai-interview/score-final` (Gemini `gemini-2.5-pro`) and persists one
   `ai_interview_scores` row (`overall_score`, `ai_recommendation`, `parameter_scores`,
   `strengths`, `weaknesses`, `executive_summary`, `recommendation_text`).
4. On success the cron sets `scores_calculated=true`. On error it increments
   `calculation_attempts`; after the max it sets `calculation_error=true` and **stops
   retrying** (so the row silently disappears from the cron's pickup query).

**Scoring threshold: 2 answered turns for an early exit, 1 for a drop-off, no coverage
percentage (2026-08-04).** The answered-turn count (the intro counts) is the **only** scoring
gate, and the two endings deliberately differ:

| Ending | Handled by | Minimum | Constant |
|---|---|---|---|
| Early exit — End pressed, time up, question cap, `candidate_unwilling`, `admin_forced` | `completeSession` | **2** | `MIN_ANSWERS_FOR_REPORT` |
| Drop-off — abandoned, timed out by the cron | `finalizeAbandonedSession` | **1** | `MIN_ANSWERS_FOR_REPORT_DROPOUT` |

Rationale for the split: an early exit is a choice made with the interview still available, so
a one-answer transcript is treated as noise; walking away is itself the signal a recruiter
wants recorded, so anything captured is worth showing. **Zero answers scores on neither path.**

`classifyInterviewOutcome(totalAnswered, totalExpected, { isDropout })` takes the ending as an
explicit opt that **defaults to false** (the stricter bar), so a new ending added later cannot
silently inherit the drop-off minimum. Only `finalizeAbandonedSession` passes it — in the main
path and in its retry-resume branch, which is already gated on `completionReason='dropout'`.

Below the applicable minimum the assignment is marked `scores_calculated=true` with **no score
row** — legitimately skipped, not an error — and the
report shows the incomplete marker plus the attempted questions. At or above it the interview
is scored even when partial, and `score-final` receives `completion_ratio` / `total_answered`
/ `total_expected` / `completion_reason` so it grades what it actually got.

> **The 50% coverage rule was REMOVED, not merely lowered alongside the minimum.** Keeping it
> would have made this constant dead: on an 8-question interview `ceil(8 * 0.5) = 4` demanded
> 4 answers by itself, so any minimum below 4 had no observable effect. If you are ever asked
> to change "the minimum questions for a report", changing `MIN_ANSWERS_FOR_REPORT` alone is
> only sufficient because that percentage is gone — do not reintroduce it.

Same-day history, so the intent is not re-litigated: the gate started at 4 answers + 50%
coverage (early exits only, drop-offs skipped entirely), briefly went to 1 answer, was put
back to 4 + 50% applied to **both** endings, then to **2 answers with no percentage** for
both, and finally to **2 for an early exit / 1 for a drop-off**.

The rules live in `student-node/app/helpers/aiInterviewOutcome.js` —
`classifyInterviewOutcome(totalAnswered, totalExpected)` returns `{isPartial, canScore}` and is
the single source of truth shared by `completeSession` and `finalizeAbandonedSession`. Pure,
no I/O; unit tests in `student-node/test/aiInterviewOutcome.spec.js` (12), including ones that
pin both constants, assert 1-of-8 scores on a drop-off but not on an early exit, and assert
2-of-12 is scorable (the old coverage rule required 6).

- `canScore` is the scoring gate.
- `isPartial` (`totalAnswered < totalExpected`) is **independent** — an interview can be
  partial *and* scorable, which is the whole point of the recruiter marker.
- `session_metadata.interviewIncomplete` is stored as the exact **inverse of `canScore`**, so
  that flag now means precisely **"no score exists"** on every surface. Both the admin banner
  and the PDF's `notScoredReason` key off it to distinguish "too little to grade" from "not
  scored yet"; that only stays correct because of this identity. It is also still the flag the
  candidate's own `AIInterviewReportCard.js` gates on.

- **Drop-offs are now finalized and scored (2026-08-04).** A candidate who closes the tab
  never reaches `completeSession`, so the session row kept **no terminal metadata** (status
  stuck at `INPROGRESS`) and the assignment stayed `submitted=false` — which the score
  sweeper's `submitted: true` filter excludes. Net effect: an abandoned interview produced
  **no report at all**, even one where the candidate had answered 7 of 8 questions, and the
  Download button stayed greyed (`checkReportAvailability` needs a score row). Fixed by
  `aiInterviewHandler.finalizeAbandonedSession(assessmentAssignedId)`, called from
  `script/updateDropoutStatusCron.js` right after the `DROPOUT` flip. It writes the same
  terminal metadata `completeSession` writes (`status='ABANDONED'`, `completedAt`,
  `totalDuration`, `interviewIncomplete`, `partialInterview`, `totalAnswered`,
  `totalExpected`, `completionReason:'dropout'`), so **a drop-off and an early exit render
  identically**. Idempotent — a session already carrying a `completionReason` is left alone.
  - **Superseded 2026-09-29 (DEV+UAT):** the timeout is now the stamped `expires_at`
    (interview length + 5 min, shared across a float) and the cron runs every minute — see
    [attempt-expiry.md](attempt-expiry.md). History below.
  - **When the flip happens (2026-09-16, DEV+UAT):** `updateDropoutStatusCron` runs every 2
    minutes (`script/scheduler.js`) and times an abandoned interview out at the set's own
    `ai_interview_config.interview_duration` (seconds; 900 on most sets) **+ 5 min grace**
    (`helpers/mixMatchDropout.aiInterviewTimeoutMinutes`), so a 15-minute interview the
    candidate walked out of reads Dropped ~20 min after start. The flat **60-minute** runway it
    used before remains only for a set with no config. The interview part of a Mix & Match
    float is timed by the same rule inside `splitMixMatchParts`. Aptitude (60 min) and other
    types (22 min) are unchanged. Re-entering the assessment still flips it immediately.
  - The `DROPOUT` flip also stamps `assessment_assigned_students.dropped_at` (August 2026) —
    both here in the cron and in `aiInterviewHandler`'s restart guard — so the admin
    dashboard shows when the candidate actually dropped instead of the assessment deadline.
    See [Drop-off timestamp](admin.md#drop-off-timestamp-dropped_at-august-2026).
  - The assignment deliberately **stays `status='DROPOUT'`, `submitted=false`**. Flipping
    `submitted` would have let the change reuse the existing score queue, but it would also
    have silently moved every dropout into the completion-rate dashboards. So the cron calls
    `runScoringForAssignment()` **directly**, serially (concurrent `$queryRaw` panics on
    ARM64 — see the Prisma gotcha), each row in its own try/catch.
  - **Retry sweep.** Once flipped to `DROPOUT` a row no longer matches the cron's
    `INPROGRESS` selection, so a single transient scoring failure would strand the report
    permanently. `retryAiInterviewDropoutScoring()` runs at the **top** of each cron pass
    (before anything new is flipped, so a retry isn't immediately re-attempted in the same
    run) over `status='DROPOUT' AND scores_calculated=false AND
    session_metadata->>'completionReason' = 'dropout'`, capped at 50.
  - That `completionReason='dropout'` predicate is also what scopes this to **new drop-offs
    only** — historical dropouts carry no such metadata and are intentionally never picked
    up. **No backfill was run** (deliberate: one `gemini-2.5-pro` call per row).
  - **Drop-offs are gated too, on their own (lower) minimum** — a drop-off under
    `MIN_ANSWERS_FOR_REPORT_DROPOUT` is finalized and marked, but **never sent to the
    scorer**. `finalizeAbandonedSession` returns `canScore` and the cron `continue`s on
    false, so no LLM call is made. The retry sweep re-derives the same verdict from the stored
    counters via `classifyInterviewOutcome`, so it can't resurrect a below-bar row either.
  - `runScoringForAssignment` no longer short-circuits on the `interviewIncomplete` flag —
    the bar is enforced by its callers through `scores_calculated`, so anything reaching it is
    meant to be scored (its own `noAnswers` guard remains as a backstop).
  - `submitAnswer` now rejects `ABANDONED` as well as `COMPLETED`, so a client that wakes up
    after the cron finalized a session cannot append a turn to an already-graded transcript.
  - Live **DEV + UAT 2026-08-04**; PROD pending.
  - **One score per drop-off, not one per pod (fixed 2026-09-25, DEV + UAT).** Every
    student-node pod runs the dropout cron on the same `*/2` tick (no leader election), and
    both guards were check-then-act. So each pod finalized and scored the same drop-off.
    On PROD 2026-09-25, 5 pods wrote 5 `ai_interview_scores` rows for one session within
    4 s; PROD had 15 sessions with duplicates (29 extra rows) going back to 2026-08-05,
    all of them drop-offs. Completed interviews were never affected: the calculation worker
    already takes an atomic `isProcessing` claim. Now:
    - `finalizeAbandonedSession` finalizes the session with a conditional UPDATE
      (`… AND session_metadata->>'completionReason' IS NULL`). Only one caller wins; the
      others re-read and take the `alreadyFinalized` branch. It **no longer resets
      `is_processing`**, because that column is the scoring claim.
    - Before scoring, the cron claims the row with `updateMany({ id, isProcessing:false,
      scoresCalculated:false } → isProcessing:true, processingStartedAt)`, the same claim the
      calc worker takes. A pod that loses the claim skips the row. The claim is released on
      failure, and the score cron's `resetStaleLocks` clears it if a pod dies mid-scoring.
    - DB backstop: unique index `ux_ai_interview_scores_session_id` (DB-Scripts
      `AI Interview dropout duplicate scores/`). The insert treats a P2002 as `alreadyScored`.
      The index is not mirrored in Prisma, because a unique FK would force the
      session↔scores relation to 1:1 and break the `scores` list reads.
    - Readers were already tolerant of duplicates: corporate-node takes the AVG,
      corporate-node-v2 keys a Map, and admin-node takes the latest row.
    - student-node DEV `84791b72`, UAT `7d225b4d`. **PROD pending.** Run the DB-Scripts
      migration after the code ships; its DELETE keeps the earliest row per session.

- **Recruiter report: partial-interview marker + attempted questions (2026-08-04).** The
  "Interview Not Completed" banner used to **replace** the score card entirely, so an
  unfinished interview showed a recruiter nothing actionable. It now sits **above** the score
  rather than instead of it, because a partial interview that meets the answered-turn
  minimum IS scored. Below the minimum there is no score and the banner plus the attempted questions are the
  whole report — which is still far more than the nothing a drop-off used to produce.
  - **New flag `session_metadata.partialInterview`** = `totalAnswered < totalExpected`,
    surfaced by `admin-node` `getReportByAssignment` (falls back to `interviewIncomplete`
    for sessions finalized before the flag existed). Distinct from `interviewIncomplete`:
    `partialInterview` does **not** imply the absence of a score. No DB migration —
    `session_metadata` is already jsonb.
  - **Admin UI** (`admin-react` `StudentReport/index.js`): banner wording now distinguishes a
    drop-off ("did not return to finish this interview — it was closed automatically") from a
    deliberate early exit, and states "X of Y questions were answered". Three new render
    helpers — `renderAIInterviewCandidateCard` (extracted so the scored and unscored branches
    share it), `renderAIInterviewIncompleteBanner`, `renderAIInterviewTranscript`.
  - **New "Questions attempted" section.** The admin modal **never rendered a transcript at
    all**, despite the old banner copy literally saying "the transcript below shows what was
    captured". `getReportByAssignment` had always returned `transcript`; nothing consumed it.
    Now rendered on both branches (keyed on the stable `interactionId`).
  - **PDF** (`student-node/app/models/Assessment.js` `generateAIInterviewReport` +
    `public/aiInterviewReport.html`): amber `.incomplete-note` block above the score strip,
    header reads "Questions answered: **3 of 8**", and the score strip is now wrapped in
    `{{#if hasScore}}`. **That last one was an active bug** — `const score = session.scores?.[0] || {}`
    meant an unscored session rendered a confident **`0` / "Not Fit"** hero, a wrong number on
    the artefact a recruiter forwards, not merely a missing one. The `{{else}}` branch shows a
    "Not scored" note instead.
  - **Candidate side is deliberately untouched.** `AIInterviewReportCard.js` still gates on
    `interviewIncomplete`, whose meaning was preserved exactly, so candidates see what they
    always saw and are never shown a partial score. Partial scores are recruiter-only.
  - **Three distinct "no score" messages**, on both the admin banner and the PDF's `Not
    scored` block, driven by `notScoredReason`: nothing answered / below the minimum (no
    score will *ever* come) / scorable but not yet landed. Conflating the last two is the easy
    mistake — a recruiter told to "check back shortly" for a below-bar interview waits forever.
  - **GOTCHA — the Excel export blanked Score/Verdict for drop-offs while the report showed
    both (fixed 2026-08-04).** Two independent gates in `admin-node/app/models/Assessment.js`,
    both keyed on the wrong signal, and each sufficient on its own to blank the cells:
    1. The score enrichment inside `getAssessmentDetails` runs under `if (is_submitted)`. A
       drop-off deliberately keeps `submitted=false` / `status=DROPOUT`, so
       `aiInterviewScores` came back **`undefined`** — the row was never enriched at all.
    2. `exportStudentData` fills score cells only when the status label is `"Completed"`; a
       drop-off is labelled `"Dropped Off"`, so even an enriched row would have been blanked.
    Fix: the export keys the AI Interview cells off **a score actually existing**
    (`typeof aiInterviewScores?.overallScore === "number"`) rather than off the status label,
    and **AI Interview is enriched unconditionally** — see the rule below. Applied to **both**
    the college and corporate paths (they are separate ~1000-line blocks that drift; always
    check both). No other assessment type changes behaviour. Same change also fixes the blank
    Score column for drop-offs in the on-screen CandidateList, which reads the same enrichment.
    **Note the `typeof === "number"` test is load-bearing**: a legitimately-scored drop-off can
    have `overall_score = 0`, and a truthiness check would blank it.
    **Superseded 2026-08-07** — that `typeof === "number"` gate was itself still too narrow;
    see the entry below.

  - **GOTCHA — the Excel Verdict was blank for an unscorable early exit, and could disagree
    with the report even when scored (fixed 2026-08-07).** Reported as *"score and verdict are
    missing in Excel if the candidate ended the interview manually"*. Two independent causes,
    both in `admin-node/app/models/Assessment.js`:
    1. **The enrichment query was scores-first.** It read
       `FROM ai_interview_scores ais JOIN ai_interview_sessions s ON s.id = ais.session_id`,
       so an interview that ended **below the scoring bar** — which has an
       `ai_interview_sessions` row but deliberately **no `ai_interview_scores` row**, see
       `classifyInterviewOutcome` — matched **zero rows**. The export had nothing to render
       and wrote an empty cell, which reads as *missing data* rather than as *not scorable*.
       The `typeof overallScore === "number"` fill gate then blanked the row a second time.
    2. **The Verdict was written raw.** The report **never** renders
       `ai_recommendation` as stored — `effectiveVerdict` in `admin-react`
       `Partials/StudentReport/index.js` clamps it to the band the score supports, so a stale
       row could show `Borderline` in Excel and `Not Fit` in the report for the same
       interview.
    Fix: one shared helper, **`admin-node/app/helpers/aiInterviewVerdict.js`** (new), that
    ports the report's own logic and is called from **both** the college and corporate
    `getAssessmentDetails` paths (replacing ~71 lines of duplicated query + flatten):
    - `fetchAIInterviewOutcome()` — driven **from `ai_interview_sessions` with the score
      `LEFT JOIN`ed**, `ORDER BY ais.created_at DESC NULLS LAST, s.created_at DESC LIMIT 1`
      (prefers the latest **scored** session, falls back to the latest session of any kind).
    - `resolveVerdict()` — the score-anchored ceiling, a port of `effectiveVerdict`.
    - `describeInterviewEndingLabel()` — a port of the `ENDINGS` labels in `admin-react`
      `Partials/StudentReport/aiInterviewEnding.js`.
    The Verdict cell now **always says what the report says**: the clamped verdict when
    scored; `Interview Not Completed` / `Time Limit Reached` / `Interview Ended By
    Proctoring` / `Interview Ended Early` when unscorable (the report's own banner label,
    keyed off `session_metadata.completionReason`); `Not Yet Scored` when complete but
    still queued; and **blank only** for a candidate with no session at all (Pending/Sent).
    **The system-ended vs candidate-ended distinction is deliberate** — flattening every
    ending to "Interview Not Completed" holds the missing questions against a candidate who
    never chose to stop, which is the same mistake the `completionReason` fix below undid on
    the report.
    Also added: a **new `Interview Ending` column**, carrying the same banner label for a
    partial interview that *did* get scored (the report shows the banner **above** the score;
    without the column a recruiter can't tell a low score came from a three-answer
    transcript). Overall Score is now **rounded to a whole number** to match the report's
    `56 / 100` — Excel was writing `55.67` for the same interview. The fill gate keys off
    `overallScore` being a number **OR** `aiRecommendation` being non-empty, so an unscorable
    row labelled `Dropped Off` is no longer blanked.
    **`aiInterviewScores` has no frontend consumer** — nothing in `admin-react` reads it off
    `getAssessmentDetails`; it exists solely to feed the export, so the blast radius is the
    Excel file. Tests: `admin-node/test/aiInterviewVerdict.spec.js` (15). Live **DEV + UAT
    2026-08-07** (`a9b764a`); **PROD pending**.
    **Three ports now share the verdict/ending vocabulary** — `admin-react` (report),
    `student-node` `aiInterviewCompletionReason.js` (source of truth for the reason strings),
    and `admin-node` `aiInterviewVerdict.js` (export). Change one, change all three.

- **RULE — never gate AI Interview score enrichment on the assignment flags (2026-08-04).**
  Gating on `is_submitted` was first patched to `is_submitted || is_attempted` to cover
  drop-offs; that was still wrong. Rows exist with a **finalized `ai_interview_scores` row**
  whose assignment has `submitted=false` **AND** `attempted=false` (seen on DEV:
  `vedantmnadhe+demob1/2/3/7@gmail.com`, `status=COMPLETED`, scores 84/76/64/49). The report
  (`getReportByAssignment`) and the PDF (`generateAIInterviewReport`) both read the session +
  score row **directly and never consult these flags**, so every such row renders marks on
  screen and in the PDF while the Excel cells come out empty — the exact "report shows it,
  Excel doesn't" bug, reported repeatedly and mis-diagnosed twice as a drop-off-only issue.
  The flags simply cannot be made to agree; `is_submitted || isAIInterviewAssessment` is the
  guard, i.e. always enrich for this type. Costs one indexed lookup per candidate and yields
  the pre-existing empty shape when there is no score.
  **Diagnostic that finds these instantly** — any row where the export and the report can
  disagree:
  ```sql
  SELECT aas.primary_email, aas.status, aas.submitted, aas.attempted, sc.overall_score
  FROM assessment.assessment_assigned_students aas
  JOIN assessment.ai_interview_sessions s ON s.assessment_assigned_id = aas.assessment_assigned_id
  JOIN assessment.ai_interview_scores sc ON sc.session_id = s.id
  WHERE aas.submitted = false;
  ```
  - **Download button needs no change** — `checkReportAvailability`'s AI_Interview branch
    already requires `(submitted || attempted)` + a score row, and the dropout cron sets
    `attempted=true`. It ungreys by itself once scoring lands. A below-bar interview never gets
    a score row, so its Download stays greyed — same as a below-bar early exit always has.

- **How an interview ended is recorded, and it decides who the report blames (`completionReason`, fixed 2026-08-06).** Reported as *"if interview time is up it shows the candidate ended it"* — the recruiter report's **"What's Worth Probing"** section carried a concern against candidates who had merely run out of clock. Two independent causes, both live:
  1. **`time_up` was effectively dead code.** The only writer was the orchestrator (`student-node` `aiInterviewHandler.js` `submitTurn`), which stamps `time_up` when `elapsedSec >= config.interview_duration` — but that check only runs when the candidate submits **one more answer after** the clock expired. Assessment-React auto-finalises the instant its own countdown hits 0 (`interview.js` `startElapsedTimer`), and its countdown starts when `startSession` *returns*, i.e. strictly **after** `session.startedAt` — so the client always fires first and that extra turn never happens. Every timed-out interview fell through `completeSession`'s `|| "candidate_initiated"` default. Confirmed on DEV: **0 sessions had ever been recorded `time_up`** (23 null, 9 `candidate_initiated`, 5 `question_cap_reached`, 1 `candidate_unwilling`).
  2. **Even a correct `time_up` was overwritten by prose.** `fastapi-ai-engine` `routers/ai_interview.py` interpolated the real reason on one line of its INCOMPLETE INTERVIEW block and then hardcoded candidate-ended language for everything else — including the instruction **"Add a concern about the candidate ending the interview prematurely"**. `concerns[]` renders verbatim as "What's Worth Probing" on all three surfaces (`student-node/public/aiInterviewReport.html`, `admin-react` `AIInterviewReport.js`, `Assessment-React` `AIInterviewReportCard.js`), so fixing (1) alone would have changed nothing.
  - **Vocabulary (keep the two sides in sync):** `student-node/app/helpers/aiInterviewCompletionReason.js` is the source of truth — `all_parameters_covered`, `candidate_initiated`, `candidate_unwilling`, `dropout`, `proctoring_violation` (new), `question_cap_reached`, `time_up`. `SYSTEM_ENDED_REASONS` in `routers/ai_interview.py` mirrors the subset that is *not* the candidate's doing.
  - **Trust boundary.** The client now POSTs `completionReason` to `/ai-interview/session/complete`, but it is **not believed as-is**. A reason the server already stamped wins outright; `candidate_initiated` / `proctoring_violation` are taken at face value (only the client can witness them); **`time_up` is re-derived from `startedAt + interview_duration` server-side**, so a client cannot claim the clock ran out when it did not. A client sending no reason at all (older bundle) is still classified from the clock — so this fix works without the frontend.
  - **Scoring consequence, not just wording.** A system-ended interview no longer gets the completion-ratio penalty (`apply_completion_penalty`, applied in the deterministic recompute — the prompt-level multiplier is advisory since code overrides it), and its uncovered parameters follow the normal `not_assessed` rules instead of being forced to `rating=1 (Weak)`. Candidates were being docked for questions they were never offered.
  - **PDF headline too.** `generateAIInterviewReport` hardcoded *"The candidate ended this interview before answering every question"* for every non-dropout ending; it now calls `partialInterviewHeadline(reason)`. **Unknown/legacy reasons keep the old candidate-ended wording**, so every session recorded before this fix reports exactly as it did — no backfill was performed and none is needed for correctness of historical rows (they genuinely cannot be distinguished after the fact).
  - **Also fixed:** a fullscreen-violation termination (`MAX_FULLSCREEN_VIOLATIONS`) was recorded as the candidate choosing to stop — now `proctoring_violation`. And `interview.js`'s pre-`startSession` duration placeholder was **15 min** against student-node's **1200s (20 min)** fallback; aligned, so the two clocks cannot disagree about when time is up if a config ever lacks a duration.
  - **The UI banners were a separate, equally visible half of the bug (same day).** Fixing the data and the scorer left `admin-react`'s recruiter banner still hardcoding *"The candidate ended this interview before answering every question"* for every non-dropout ending, sitting in **amber warning styling directly above** a now-correct executive summary saying the time limit was reached. Reported from Jershini Yesudhas' UAT report (6 of 8 questions, scored 71/100, `time_up`). Copy AND colour are now reason-driven via `admin-react/src/modules/Assessment/Partials/StudentReport/aiInterviewEnding.js`:
    - **Candidate stopped it** (`candidate_initiated`, `candidate_unwilling`, `dropout`, `proctoring_violation`) → **amber** (`#fffbeb`/`#fde68a`). It is a signal a recruiter should weigh.
    - **System stopped it** (`time_up`, `question_cap_reached`) → **neutral slate** (`#f8fafc`/`#e2e8f0`). Amber here tells a recruiter "be wary of this candidate" about something the candidate never chose. Label becomes "Time Limit Reached" / "Question Limit Reached" rather than "Interview Not Completed".
    - The sub-line now states outright that a **system-ended score carries no penalty** for the unreached questions (true since the completion multiplier was gated) — a recruiter reading "6 of 8" otherwise assumes the 71 was scaled down.
    - Candidate-facing `Assessment-React` `AIInterviewReportCard.js` (the below-scoring-bar card) got the same treatment: a timed-out candidate is no longer told they "ended" the interview and asked to contact their recruiter "if this was a mistake".
    - **`completionReason` was already returned by both endpoints** (`admin-node getReportByAssignment`, `student-node getReport`) — the banners simply never read it beyond the `=== 'dropout'` check. No backend change was needed for this half.
    - **Rule:** the ending vocabulary now lives in FOUR places across service boundaries — `student-node/app/helpers/aiInterviewCompletionReason.js` (source of truth + PDF), `fastapi-ai-engine` `SYSTEM_ENDED_REASONS`/`ENDING_PHRASES` (scorer), `admin-react` `aiInterviewEnding.js` (recruiter UI), `Assessment-React` `AIInterviewReportCard.js` (candidate UI). Adding a reason means touching all four; each falls back to the candidate-ended wording for anything it does not recognise, so a miss degrades to the old copy rather than breaking.
  - Live **DEV + UAT 2026-08-06** — student-node `2984fbd1`, fastapi-ai-engine `9d65bf2`, Assessment-React `e677aa6`, admin-react `bf585d92`; **PROD pending**. Tests: `student-node/test/aiInterviewCompletionReason.spec.js`, `fastapi-ai-engine/tests/test_completion_reason_blame.py`, `Assessment-React/.../AIInterview/__tests__/completionReason.test.js`, `admin-react/.../StudentReport/aiInterviewEnding.test.js`.
  - **v2 candidate app was never wired (re-reported 2026-09-21, fixed same day).** The 2026-08-06 fix covered v1 `Assessment-React` only. In `assessment-react-v2` the module clock (`take/page.tsx` `expireCurrentAssessment` → `ExamTimer`) and the violation-limit auto-submit both route through `AIInterviewPanel.tsx` `endInterview()`, which was written for the End button and **hardcoded `completionReason: "candidate_initiated"`** — so every timed-out v2 interview was stored as the candidate walking out, and the scorer wrote *"chose to end the session"* / a persistence red flag into the report (PROD example: session `f5e4cbff…`, `interview_duration` 900 s, `started_at → completed_at` exactly 900 s, last question never answered, stored `candidate_initiated`). `endInterview(reason)` now takes `InterviewEndReason` (`candidate_initiated` | `proctoring_violation` | `time_up`, exported from the panel): the clock passes `time_up`, `finish()` passes `proctoring_violation` when `tabViolations >= MAX_TAB_VIOLATIONS`, the End button keeps the default.
    - **Server grace for an honest `time_up`.** The v2 countdown starts at module hand-over (`START_ASSESSMENT_TIMER`, `ceil(interview_duration/60)` min) *before* the panel mounts and `/start` creates the session row, so the browser's `time_up` reaches `completeSession` with `startedAt + interview_duration` a second or two short and the strict clock check downgraded it to `candidate_initiated`. `resolveCompletionReason` now allows **`TIME_UP_CLAIM_GRACE_SEC = 30`** for an explicit `time_up` claim only; a missing/unknown reason is still decided strictly by the clock, `candidate_initiated`/`proctoring_violation` are still taken at face value.
    - Live **DEV + UAT 2026-09-21** — assessment-react-v2 `7729090`, student-node `cc18cf2d`; **PROD pending** (v2 on PROD still mislabels every time-out). No backfill: historical `candidate_initiated` rows whose `total_duration >= interview_duration` are the clock, but the scorer prose already written cannot be regenerated without re-scoring. Test: `assessment-react-v2/src/app/_components/exam/AIInterviewPanel.test.ts` ("the module clock and the violation limit end the interview as themselves").

- **GOTCHA — a missing model field in `score-final` 500s ALL scoring → silent queue backlog (regression seen + fixed 2026-06-30).** `ScoreFinalResponse` had several **required** fields (`executive_summary`, `recommendation_text`, `strengths`, `concerns`, `parameter_scores`). When the score-final **prompt JSON template** stopped listing one of them (a `score_rationale` edit accidentally *replaced* the `executive_summary` line instead of inserting alongside it), Gemini stopped emitting that field and **every** score-final call raised `pydantic ValidationError … executive_summary Field required [missing]` → HTTP 500. Effect: interviews **completed but never scored** — in async mode the calc worker logged `[CALC WORKER] NON-TRANSIENT fail … Failed to score interview` and rows piled up `scores_calculated=false`. Two-part fix: (1) keep every field in the prompt template, AND (2) **defensive defaults** after the verdict/score guardrails fill any missing `executive_summary` / `recommendation_text` (from `score_rationale`) and coerce `strengths`/`concerns`/`parameter_scores` to `[]`, so a single absent model field can never again 500 the whole call. **Rule:** when editing the score-final response shape, change the Pydantic model, the prompt JSON template, AND the defensive defaults together.

- **GOTCHA — BullMQ stable-jobId dedup blocks the sweeper from retrying a "completed-but-failed" row (2026-06-30).** Async scoring uses `jobId = calc__<assessment_assigned_id>` (stable, so duplicate submits/sweeper re-enqueues collapse onto one job). The calc worker does **not throw** on a scoring failure — it releases via DB flags so BullMQ marks the job **completed** (retained by `removeOnComplete: {count: 500}`). The per-minute sweeper then re-`add`s the same jobId, but **BullMQ treats an `add` with an existing jobId as a no-op** — so a row that failed scoring (e.g. the 500 above) but whose BullMQ job "completed" is **never re-run**, even though `scores_calculated=false`. Symptom: `[SCORE SWEEPER] enqueued N` every minute yet the queue shows `wait=0 active=0` and N rows stay pending forever. (Harmless in normal operation — successful scoring sets `scores_calculated=true`, so the sweeper never re-enqueues; it only bites when a job completes while scoring failed.) **Recovery:** fix the underlying scoring error, then either `calculationQueue.clean(0, 1000, 'completed')` so the sweeper can re-enqueue, or — most reliable — score each stuck row directly, bypassing BullMQ:
  ```
  docker exec student node -e 'require("/app/app/handlers/aiInterviewHandler").runScoringForAssignment({assessmentAssignedId:"<id>"}).then(r=>console.log(r)).then(()=>process.exit(0))'
  ```
  (UAT calc queue env: `CALCULATION_ASYNC=true`, `REDIS_URL=redis://172.17.0.1:6379`; `QUEUE_ENV` is unset → defaults to `dev` → queue name `assessment-calculation-dev`. Inspect with `docker exec redis redis-cli ZCARD bull:assessment-calculation-dev:completed`.)

- **Queued completion barrier for scoring + reading + proctoring (2026-09-09, DEV + UAT; PROD pending).** `completeSession` commits the session/answers and then creates the ordinary scoring job plus an AI finalization job. The final mixed-audio upload creates a separate reading-analysis job, so scoring and reading run in parallel. The finalization worker retries until scoring is complete (or terminally failed), reading is complete (or exhausted to terminal `failed`), and every captured snapshot has finished CV (`face_detected != -1`); it then derives the final integrity score/report from the completed events, reading verdicts and snapshots. Successful scoring and audio completion also re-enqueue finalization for recovery. Reading now sends every non-empty answer—including answers under 25 words—with its transcript, telemetry and stored candidate-only raw clip; the mixed recording remains the legacy fallback. This fixes the race where immediate fire-and-forget finalization saw pending evidence, removed the partial row, and never ran again, causing proctoring to disappear from both the recruiter view and PDF.

- **Durable candidate-only AI Interview audio (2026-09-11, DEV + UAT; PROD pending).** Some mixed session recordings contained the AI voice but a silent or extremely quiet candidate track even though the browser had successfully uploaded usable per-answer recordings. Student-node now persists each validated raw answer object's key in `assessment.ai_interview_interactions.response_object_key` and no longer deletes those objects when reading analysis completes; the normal retention policy owns their expiry. Reading detection is unchanged and continues to consume the exact candidate-only raw objects first, with the mixed session recording only as the legacy fallback. Admin-node's report-media query now returns both the mixed recording and these raw answer recordings, and admin-react classifies `ai_interview_answer` objects as audio for recruiter playback. This is entirely backend/recruiter-side: no new candidate-facing errors, warnings, blocking overlays, or mid-interview recovery prompts were introduced. Development commits: student-node `3c76b167`, admin-node `e06b6f5`, admin-react `66ed8cae`; UAT commits: `4e650cef`, `f6832bf`, `3cc482ee`.

- **"Why this score" rationale line under the report (2026-06-30).** Every report now includes
  a one-or-two-line plain-English statement below the per-parameter reasons that explains
  the numeric score and the verdict in human terms — e.g. *"Scored 57/100 — Not Fit: answers
  were scripted and lacked real depth."* or *"Scored 82/100 — Strong Fit: clear, example-backed
  answers across all areas."* Built into the FastAPI `score-final` schema as a mandatory
  `score_rationale` field, with a deterministic `Scored X/100 — <verdict>.` fallback after the
  post-guardrail logic so the report always has something to show. Storage uses the existing
  `ai_interview_scores.detailed_feedback` column (previously an unused duplicate of
  `executive_summary` — returned to no frontend). Rendered as a highlighted **"Why this
  score"** card in both `admin-react` (`AIInterviewReport.js`) and `Assessment-React`
  (`AIInterviewReportCard.js`), positioned directly under the per-parameter reasons and above
  the recommendation block. Always populated for new interviews; pre-existing scored rows
  retain their old text until re-scored.

#### Communication — weighted delivery parameter (updated 2026-09-09, DEV + UAT)

The former standalone **Speech Delivery** report block has been removed. The same speech-quality
signals now produce the locked **Communication** parameter alongside all other evaluation
parameters, including its star rating, analysis, internal numeric score, and sub-parameters. It contributes
20% by default to `overall_score`; an admin may set its weight to zero without disabling collection
or reporting.

**Where the numbers come from.** Speech measurements are derived server-side from the per-turn delivery telemetry already stored on
`ai_interview_interactions.ai_evaluation.delivery` (`wpm`, `wordCount`, `pauseRatePer100`,
`fillerCount`, `avgWordConfidence`, `pacingCv`). FastAPI's `_low_confidence_profile`
(`routers/ai_interview.py`) adds `lowConfidenceCount` / `lowConfidenceRatio` / `lowConfidenceWords`
(worst 10, confidence < 0.75) on both the live Deepgram stream and the batch
`POST /ai-interview/delivery-telemetry` pass, so both STT paths emit an identical payload.

**Pause and filler counts (DEV + UAT, 2026-10-16; PROD pending).** Live and batch telemetry use the
same word-timing calculation. `pauseCount` counts inter-word gaps **≥ 0.8 seconds**;
`shortPauseCount` counts gaps **≥ 0.3 and < 0.8 seconds**. Gaps are rounded to six decimals before
threshold comparisons. Leading/trailing silence is not an inter-word pause. The existing long-pause
threshold used for fluency scoring is unchanged; short pauses add reporting detail without a new
score penalty. Native English filler spellings, including `mhmm`, `mm-mm`, `uh-uh`, `uh-huh` and
`nuh-uh`, are included. Provider filler detection is English-only: unsupported languages or missing
recognition return `null`, never a fabricated zero.

Session totals retain counts from answers under 15 words even though those answers are not scored
for fluency. Reports recompute from stored conversational telemetry and recorded v2 task evidence,
falling back to the saved profile when no raw evidence is available. The profile exposes
`totalPauseCount`, `totalShortPauseCount` and `hasPartialCounts`; missing counts keep the partial
indicator even when every spoken answer has timing measurements. The corporate report-v2 payload
keeps `speech.pause_count` (long count), `short_pause_count`, and `pause_rate_per_100` (long pauses
per 100 measured words) separate. The UI labels short and long counts explicitly, shows the rate
separately and explains that vocal fillers are measured in English answers. See
[AI Interview v2 recorded-answer measurements](ai-interview-v2.md#speech-measurements) for task coverage.

The four recruiter-facing sub-competencies are:

| Sub-competency | Source / formula |
|---|---|---|
| Pronunciation & Intelligibility | Word-count-weighted provider score: where Azure supports the question language, **70% Azure pronunciation accuracy + 30% calibrated Deepgram intelligibility**; otherwise the calibrated Deepgram intelligibility proxy |
| Fluency & Pace | Communication-assessment pause-rate / speech-rate / filler-rate tiers, weighted **0.40 / 0.35 / 0.25** |
| Language Proficiency | Final-transcript LLM assessment of grammar, vocabulary, and control of the configured interview language |
| Clarity & Conciseness | Final-transcript LLM assessment of structure, directness, and ease of understanding |

The overall Communication score is the arithmetic mean of these four values. If neither provider
returns usable speech evidence, Pronunciation & Intelligibility receives a conservative **20/100
(one-star) floor** rather than disappearing from the report. The final scorer
receives Communication as a synthetic **zero-weight** parameter so it can produce the two
transcript-based sub-scores and narrative without adding Communication to its role-only weighted
score. `student-node` then applies the admin's real Communication weight exactly once; this avoids
double weighting.

**Two deliberate deviations from the standalone Communication assessment**, both intentional:
1. The standalone assessment blends Deepgram confidence 50/50 with an LLM accuracy score judged
   against a known reference text. An interview answer is open-ended and has no reference, so the
   exact average confidence is used for Pronunciation & Intelligibility.
2. The standalone assessment gives 15% of fluency to answer **length** (≥100 words = full marks). Its prompt is
   fixed so length is comparable; interview questions vary wildly in expected answer length, so the
   length component is dropped and the remaining three weights are renormalised.

**Implementation** — `student-node/app/helpers/speechQuality.js` and
`app/helpers/aiInterviewCommunication.js` (pure, unit-tested). Session roll-up is **word-count weighted**, so a
12-word turn does not move the average as much as a 150-word one. Persisted to
`ai_interview_scores.section_scores`, while the canonical Communication result is persisted in
`parameter_scores`; both columns are JSONB, so **no migration was needed**. Surfaced per-turn
(`transcript[].speechQuality`) and per-session (`speechProfile`) on
`GET /ai-interview/report/:sessionId`. Admin analytics and the PDF render Communication through the
ordinary parameter UI rather than duplicating it in a standalone speech section. The recruiter-facing
PDF calls it **Communication & Language** and shows one concise, humanised description followed by
the overall star rating. Its four sub-parameters appear directly underneath in the same star format.
The PDF deliberately omits adjective badges such as "Weak" and the redundant numeric `/100` printed
under parameter names; the numeric values remain in the analytics payload for calculation and other
analytics consumers.

**Provider pronunciation assessment (updated 2026-09-10).** A primary + secondary interview asks each question
entirely in one configured language (Hinglish is the only code-mixed mode). When live STT does not
provide complete delivery data, both candidate frontends submit every recorded answer to the
`/delivery-telemetry` pass using the stored language of that question. For English, Hindi/Hinglish,
and Tamil, FastAPI requests Azure's unscripted pronunciation assessment and combines its phoneme-level
`AccuracyScore` at 70% with the calibrated Deepgram transcription-confidence proxy at 30%. If
Deepgram is unavailable but Azure succeeds, the fallback is 85% Azure accuracy + 15% Azure fluency.
Languages not supported by the Azure pronunciation route use the calibrated Deepgram proxy alone.
Provider source and component scores are retained internally; the recruiter report displays only
the resulting star rating.

**Honesty rules baked in** (these matter when reading a report):
- Missing raw telemetry remains **`null`, not `0`**. Pronunciation & Intelligibility is the deliberate
  exception: when both provider routes lack usable speech evidence it receives the documented
  20/100 floor, so the report never presents missing evidence as a strong score.
- `coverage` is `full` / `partial` / `unavailable` and the report states when it measured only some
  turns. Turns under 15 words are not scored for fluency (a 6-word answer with one "um" is a 16%
  filler rate, which means nothing).
- `isCalibratedLanguage` is **true only for English**. Deepgram confidence is calibrated per acoustic
  model — Hindi and Tamil run structurally lower — so a non-English clarity number is indicative and
  is printed with a caveat rather than hidden.
- Deepgram confidence remains an intelligibility proxy: microphone quality, background noise and
  uncommon technical words affect it. Azure supplies the pronunciation-specific phoneme accuracy
  component where supported; neither component is intended to penalise accent by itself.
- Delivery telemetry is posted by the candidate's own browser, so every value is clamped and
  truncated server-side before it reaches a score or the PDF (a crafted `avgWordConfidence: 50` would
  otherwise print 5000/100).

**Language coverage.** Azure pronunciation accuracy is currently enabled for English, Hindi/Hinglish,
and Tamil. Other configured languages use Deepgram's calibrated intelligibility proxy when supported.
If neither route yields usable evidence, the one-star floor applies and the report does not show an
"unavailable" label.

#### Delivery telemetry was gated behind the camera collector (fixed 2026-08-25, DEV + UAT)

**The whole speech-telemetry capture silently depended on camera proctoring succeeding.** In
`Assessment-React` `interview.js`, the per-turn delivery analysis was wrapped in
`if (collectorStartedRef.current && answer && …)` — `collectorStartedRef` is only set once the
MediaPipe **gaze** collector starts, which requires the proctor camera stream and `<video>` to be
live. If the camera was denied, unavailable, or slow to initialise, **no delivery telemetry was
stored at all**: no WPM, no confidence, no filler counts, and therefore no read-aloud baseline and an
empty Speech Delivery block.

Evidence on DEV: session `d2f11921-3250-4e44-aebc-606a2d19eb96` (25 Aug, 8 answered turns) had
`ai_evaluation->'delivery' = null` on **every** turn and **zero** rows in `proctoring_events`.

These signals come from the **speech** stats, not the camera. The analysis now runs for every real
answer; only the calls that actually push events *into* the gaze collector
(`recordEvent`/`recordAnswer`/`flush`) remain gated on `collectorStartedRef`.

**Second half of the same fix:** the submit path was sending only a subset of the signals —
`fillerCount`, `pauseRate` and `pauseCount` were omitted and were supplied *only* by the Deepgram
batch backfill. English is the one language that streams via Deepgram and therefore **never runs that
backfill**, so English interviews reached the server with no filler or pause data at all and fluency
could only ever score its speech-rate component. The submit payload now carries them plus the
low-confidence breakdown.

**The v2 (Next.js) candidate app never captured any of this — the bigger half of the same bug
(fixed 2026-08-25, DEV + UAT).** There are two candidate apps, and the AI Interview journey now runs
through **`assessment-react-v2`** (Next.js, container `candidate-assessment-journey-v2`, nginx
`/candidate-assessment-journey/v2/` on `assessment.<env>.pluginlive.com`), **not** the v1
`Assessment-React` SPA. Tell them apart from the turn route in student-node's logs:
`/students/mix-match/ai-interview/turn` is **v2**; `/ai-interview/session/turn` is v1. v2 submitted a
turn as `{sessionId, interactionId, answerText}` with **no `deliverySignals` field at all**, and
`src/lib/sttStream.ts` parsed the engine's per-turn `speech` payload off the wire and **discarded
it** — it kept only `message.running`. So every v2 interview reached the server with no delivery data
whatsoever, no matter what v1 did. The backend was always ready: `submitMixMatchTurn` delegates
straight to `submitTurn`, which stores `deliverySignals` and builds the speech profile.

Fixed by porting the v1 capture into v2: `sttStream.ts` retains the `speech` stats and the
first-word timestamp and exposes them as `speechStats()` / `firstWordAt()`; `src/lib/answerDelivery.ts`
is a TypeScript port of v1's analyzer with **identical thresholds**, so a candidate is judged the same
whichever app served the interview (`src/lib/answerDelivery.test.ts`, 10 cases); `AIInterviewPanel.tsx`
sends `deliverySignals` on every answered turn. Two new BFF route handlers —
`api/assessment/ai-interview/delivery-telemetry` (audio → FastAPI) and `…/delivery-backfill`
(JSON → student-node) — carry the non-English Deepgram pass, since a browser cannot call the engine
directly through a Next Route Handler. **When touching AI Interview candidate behaviour, change v2 —
v1 is not what candidates are using.**

**Telemetry cannot be backfilled after the fact** unless the session audio was stored — it is
captured while the candidate speaks. A past interview with `delivery: null` and no
`AI_Interview_audio_*` object in `student_answers` can never show a Speech Delivery block, no matter
how many times the report is regenerated.

#### Gotcha — corporate candidates with no student profile (fixed 2026-06-12)

`Assessment.calculateAssessmentScore()` called `getFullName(primaryEmail)`
**unconditionally before** the assessment-type branch. `getFullName()` reads the student
micro-service profile and **throws `"Student not found"`** when none exists. AI-interview
candidates are **corporate applicants invited by email** (e.g. `name+alias@…`) who often have
no student profile in that DB — so scoring threw before ever reaching the `ai_interview`
branch (which never uses `full_name`). The cron classified it as non-transient, retried 3×,
then set `calculation_error=true` — leaving completed interviews permanently unscored.

**Fix:** compute `assessmentType` first, then make `getFullName()` non-fatal for
`ai_interview`/`ai-interview` (the original throw is preserved for every other type). Also
added an `ai_interview` case to `resetForRecalculation` (it previously fell through to the
communication-scores fallback and timed out the Prisma transaction), so manual recalc now
deletes `ai_interview_scores` cleanly.

**To re-score a stuck interview:** clear the flags on `assessment_assigned_students`
(`scores_calculated=false, is_processing=false, calculation_error=false,
calculation_attempts=0`) — the cron re-picks it within ~1 minute.

#### Gotcha — report/UI showed the email instead of the candidate name (fixed 2026-06-12)

Root cause of the **same** missing-profile problem: `assignAIInterviewAssessment()`
(`admin-node/app/models/Assessment.js`) **skipped student-account creation** — by design it
was "OTP-invite-only, no portal accounts". But every name lookup (the report header in both
`getReport` / `getReportByAssignment`, and the admin StudentReport modal + client-side PDF)
joins `student_personal_profile → students` by `primary_email`. With no profile row, the name
resolved to empty and the UI fell back to the **raw email** — so the report showed
`email — email` where `name — email` belongs.

**Fix (the right one, not a display patch):** AI-interview assignment now creates a student
profile for each **new** candidate exactly like the other corporate/college assessment types
(Aptitude / Communication / Role-Based all call `studentService.createPublicStudent`), using
the `first_name`/`last_name` already present in `bulkUploadData`. `skipActivationEmail` follows
the entity (see the invite-delivery split below). Payload lives in the pure, unit-tested helper
`admin-node/app/helpers/aiInterviewStudentPayload.js`. No change to the report code — the name
now resolves naturally from the profile.

#### Gotcha — closing-screen greeting showed the assessment name, not the candidate (fixed 2026-07-01)

The `STEP_DONE` closing screen in `Assessment-React` `AIInterview/interview.js` built its
greeting name from `sessionStorage.getItem('assessment_invite_name')`. But that key
legitimately holds the **assessment title** — `InviteStart.js` stores `assessmentName` there
on purpose, and `Invite/InviteAssessmentRunner.js` reads it as "the real assessment name."
So the farewell rendered **"Thanks for your time, &lt;Assessment Name&gt;."** (e.g. "…, Google
Software Engineer Assessment.") instead of the candidate's first name.

**Fix:** the greeting now derives from the candidate identity the backend already returns —
`getReport` (`student-node/app/handlers/aiInterviewHandler.js`) sends `candidateName` +
`candidateEmail` in the report payload, which `interview.js` already holds in `report`. The
new fallback chain is: `report.candidateName` → `report.candidateEmail` → legacy
`ai_interview_candidate_email` session key → clean nameless greeting ("Thanks for your
time."). The backend's `"Candidate"` default is filtered out so a nameless record shows the
no-name greeting rather than "Thanks for your time, Candidate." No backend change was needed
— `getReport` already resolves the real name from `student_personal_profile → students`.

**Rule:** `assessment_invite_name` / `INVITE_SESSION_KEYS.name` is the assessment title, never
a person's name — don't reuse it for candidate-facing greetings.

#### Quick Summary line removed — unsubstantiated claim (fixed 2026-07-16)

The `STEP_DONE` closing screen's "Quick Summary" showed 4 bullet lines. 3 are backed by real
data (questions answered, transcription status, duration); the 2nd — "Examples and detail
came through in your answers." — was a hardcoded string with no signal behind it, shown to
every candidate regardless of actual answer quality. Removed from the `summaryLines` array in
`Assessment-React/src/modules/Assessments/Partials/AIInterview/interview.js`. DEV+UAT live.

**Deploy gotcha hit while shipping this:** Assessment-React's GitHub Actions self-hosted
runner fires a `notify.sh "Deployment Started"` on every push to `Development`, but on the
DEV box that hook does **not** reliably rebuild/restart the actual serving container
(`assesment`, port 3006) — the bundle stayed stale after the notify fired and the process
exited. Don't trust the notify hook alone; verify the live bundle (`docker exec assesment
grep -rl "<changed string>" /app/build`) and manually `docker build --no-cache --build-arg
ENVIRONMENT=dev -t assesment:frontend .` + swap if stale, same as the documented UAT
`auto_deploy.sh` recipe.

#### Next.js interview transcription parity restored (2026-08-21, DEV + UAT)

The initial `assessment-react-v2` AI Interview port kept the live PCM WebSocket but omitted
several load-bearing parts of V1. It ignored `responderLanguage` from the start response, never
passed a language to `stt-url` (therefore every interview defaulted to `en`), and displayed a
`languageSwitch` notice without changing the next STT socket. Hinglish/Hindi consequently went
to the English provider even though student-node still returned both the initial language and
the mid-interview switch. The port also created a `MediaRecorder` without collecting its chunks,
so it had no batch-STT recovery when the live provider opened slowly or dropped. Finally, its
10-second "silence" watchdog inspected transcript text rather than microphone energy, causing a
spoken answer with delayed captions to be stopped and reported as "couldn't hear you."

Fix in `assessment-react-v2` commit `a0ac95d` (UAT merge `f85fb34`): map the backend responder
language to the engine's STT codes (`Hinglish`/`Hindi` -> `hi`), update a ref synchronously on
`languageSwitch`, and include that code in every `stt-url` request. Local MediaRecorder capture
now starts immediately while live STT connects in parallel, uses a browser-supported WebM/MP4
container, and forwards the complete take through a new same-origin `/ai-interview/stt` BFF route
when live text is empty or the provider reports `upstream_dropped`. The no-speech watchdog is
armed only when an independent Web Audio RMS monitor is running and checks actual microphone
energy, never caption arrival (**both watchdogs were later removed entirely — see the 2026-08-21 reversal below; v2 submits only on candidate action**). Question state enters `speaking` and clears the displayed prompt
in the same update that installs each question, preventing the full question from flashing before
TTS begins. Verified with 201 unit tests, lint, production Next build, authenticated-route guards,
live bundle inspection, and HTTP 200 candidate pages on both estates. Deployed through
`auto_deploy.sh candidate-assessment-journey-v2` on DEV and the same target with `UAT` on UAT.

#### Stalled TTS and third-warning terminal recovery (2026-08-21, DEV + UAT)

Two terminal states could leave the Next.js candidate sitting behind a permanent overlay. First,
the AI Interview cleared its 12-second network fallback as soon as the TTS blob downloaded, then
waited only for the browser audio element's `ended`/`error` events. Chrome can fully reveal the
question and leave blob-backed audio in `waiting`/`stalled` without emitting either event, so the
screen remained on "Speaking to you" forever even though FastAPI and the BFF both returned 200.
The player now has a metadata-derived absolute deadline (duration + 5s, bounded 10–60s; 45s when
metadata is absent), a 5-second stalled-buffer guard, and `abort` recovery. Every path converges on
the same idempotent transition that opens the microphone.

Second, warning three correctly raised `tabViolations` to the auto-submit threshold, but final
submission was a single asynchronous attempt. Any rejection in AI completion, upload draining, or
a part submit left `FINAL_SUBMIT` undispatched; the modal continued saying "Submitting" with no
retry path and the trigger was not reliably re-armed. Commit `6cf026e` (UAT merge `f9d5837`) makes
whole-assessment finalization single-flight, automatically retries transient failures up to three
times with backoff, preserves the saved attempt throughout, and then exposes a manual Retry
submission action with the actual error if service recovery takes longer. The third fullscreen/tab
violation still triggers without confirmation. Verified with 203 tests, lint, production build,
live-bundle inspection and HTTP 200 on DEV + UAT candidate routes.

#### Invite delivery splits by entity type — OTP for corporate, portal for institute (2026-06-17)

`assignAIInterviewAssessment()` (`admin-node/app/models/Assessment.js`) was OTP-invite-only for
**every** AI Interview, regardless of who it was assigned to. It now branches on `isCollege`
(derived from `entityType` ∈ `college`/`institute`/`university`):

- **Corporate** (`!isCollege`) — unchanged passwordless flow. Fires the
  `sendAssessmentInviteEmail(..., assessmentType: "AI_Interview")` OTP invite per candidate, and
  the student account is created **silently** (`skipActivationEmail: true`) so the OTP invite is
  the candidate's only email. Candidate authenticates with the 6-digit OTP and runs the
  interview straight from the invite link — see [otp-invite.md](otp-invite.md).
- **Institute** (`isCollege`) — **no OTP invite**. Uses the normal student-portal flow like
  Aptitude / Communication institute assignments, and splits emails **by new-vs-existing**
  exactly like `assignCommunicationAssessment`:
  - **New** candidates → only the **account-creation/activation email**, sent by
    `createPublicStudent` (`skipActivationEmail: false`, now `!isCollege` in
    `aiInterviewStudentPayload.js`). They do **not** also get a reminder. **Gotcha
    (fixed 2026-06-17):** student-node `createPublicStudent` **requires `degreeStreamMap`
    (`degreeId` + `streamId`) for non-corporate students** — without it `POST /students`
    returns `400 "degreeId and departmentId is required"`, the account is never created,
    and **no activation email is ever sent** (corporate skips this — the check is gated on
    `!isCorporate`). `aiInterviewStudentPayload.js` therefore populates `currentCourse` +
    `degreeStreamMap` from the upload's `degree`/`department` objects
    (`cand.degree?.degreeId || cand.degree_id`, `cand.department?.streamId || cand.stream_id`),
    exactly like the customAssessment / communication institute flows. **Second gotcha
    (fixed 2026-06-17):** the institute payload must **not** set `student.currentState = 1`.
    `current_state >= 1` marks a student as already-onboarded, so the activation email's
    `/onboarding/activate/:studentId` link **bounced to login instead of the account-setup
    flow**. Institute now omits `currentState` (student-node defaults `current_state` to 0 →
    onboarding runs), matching communication/customAssessment; only the corporate OTP path
    keeps `currentState: 1` (it never uses portal onboarding).
  - **Existing** candidates (already have a portal account) → only the standard
    **assessment-reminder email** via `this.sendRemindersToStudents(assessment.id, "college",
    existingUsers, …)`. No activation email (they're already activated).

#### Corporate OTP invite email — role name, dynamic duration, layout (fixed 2026-07-11)

The shared OTP invite template (`admin-node/app/helpers/assessmentInviteEmail.js`, used for
every `assessmentType`, not just `AI_Interview`) had three bugs specific to the AI Interview
copy:
1. **Role missing when adding/resending on an EXISTING assessment.** The create-new-assessment
   path (`assignAIInterviewAssessment`) always passed `role: roleName` correctly, but the two
   flows that operate on an assessment that already exists —
   `_addStudentsToOneTimeAssessment` (admin's "add student to existing assessment") and
   `resendInvitesToStudents` — hardcoded `role: null` because neither has `interviewConfig` in
   scope. Fixed with a new `Assessment._getAiInterviewEmailMeta(assessmentAssignedId)` (raw join
   `assessment_assigned_students → assessment_sets → ai_interview_config`, best-effort/never
   throws) called from both, gated on `assessmentType(Name) === "AI_Interview"`.
2. **Duration was hardcoded "about 25 minutes"** in the email tip regardless of the admin's
   configured `interviewDuration`. `buildHtml`/`sendAssessmentInviteEmail` now take
   `durationMinutes` and render "This interview takes about N minutes." dynamically (omitted if
   unavailable — no more false 25-min fallback). Threaded through all 4 AI Interview send paths:
   sync create (`assignAIInterviewAssessment`, from `interviewConfig.interviewDuration`), async
   create (`assignAIInterviewAssessmentAsync` stores `configSnapshot.interviewDurationSec`,
   `assignmentWorker.js` reads it back), add-to-existing and resend (via the new
   `_getAiInterviewEmailMeta` lookup — `interview_duration` is stored in seconds, converted to
   minutes with `Math.round(.../60)`).
3. **Duration + end-date now render ABOVE the CTA button** (`buildHtml`'s `durationLine` /
   `deadlineLine`, moved from below the "copy link" text to above the "Start AI Interview"
   button) — candidate sees the commitment (how long, by when) before clicking through, not
   after. This reorder applies to the shared template for every `assessmentType`, not just
   AI_Interview (only the duration line itself is AI_Interview-gated).

Scope note: this only covers the **corporate OTP invite** path (`isCorporateOtpInvite`).
Institute/college AI Interview assignments don't use this template at all (see the
entity-type split above) — they get the normal student-portal activation/reminder emails,
untouched by this fix. DEV+UAT live.

**Follow-up (2026-07-14): end time in IST on the deadline line.** The "Please complete the
interview by" line now shows date **+ time (AM/PM), labelled IST**, not date-only. Critical
detail: AI Interview `end_time` (and the corporate map `end_time`) is stored as **IST
wall-clock digits in a UTC `:00Z` field** (the `combine()`/`combineDateTime()` convention —
6 PM IST is persisted as `18:00:00Z`). So every send path formats it with
`moment.utc(...).format("DD MMM YYYY, hh:mm A [IST]")` — `moment.utc` reads the stored digits
back as-is and the `[IST]` literal labels them; a plain `moment()` would re-convert and break
on any non-UTC host (UAT/PROD app containers happen to be UTC today, so plain moment looked
fine, but it was fragile). Four paths: sync create (`endDateTime`), add-to-existing (AI-only
override from `assessmentMap.endTime`), resend (`_getAiInterviewEmailMeta` now also returns
`acm.end_time` since `assessmentInfo.endDate` was date-only), async worker
(`configSnapshot.endDateLabel` pre-formatted, worker prefers it over date-only `cfg.endDate`).
Non-AI corporate-OTP emails keep their existing date label (the IST reformat is AI-gated).
Note: on UAT `ASSIGNMENT_ASYNC_TYPES`/`ASSIGNMENT_ASYNC_ENABLED` are empty → AI Interview
assign runs the **sync** path, not the queue worker.

  New-vs-existing is determined by a `student_personal_profile`/`students` lookup on the
  candidate emails (`newUsers` / `existingUsers`). The reminder links to the student portal
  (`/onboarding/activate/:studentId` or `/login`); the candidate logs in and takes the AI
  Interview from inside the authenticated portal. The reminder send is wrapped in try/catch so a
  reminder failure never aborts the assignment.

  - **Gotcha — blank "From" (was "Sender") in the institute reminder, async path (fixed 2026-06-30):**
    when `ASSIGNMENT_ASYNC_ENABLED=1`, AI_Interview assignment runs through the queue
    (`assignAIInterviewAssessmentAsync`), not the sync `sendRemindersToStudents`. The async job's
    `configSnapshot` carried `companyName` but **no `entityName`**, and for a college it only
    resolved the campus **id** (`instituteCampusId`), never the campus **name**. The reminder
    worker (`admin-node/app/queues/assignmentWorker.js`) reads `college_name: cfg.entityName`, so
    the invite email's entity row rendered **blank**. Fix: `assignAIInterviewAssessmentAsync`
    (`Assessment.js`) now also selects `campus_name` for college / corporate `name`, sets
    `entityName` in the snapshot, and the worker falls back to `cfg.entityName || cfg.companyName`.
    Same change renamed the template label `Sender:` → `From:` and dropped the dangling colon on
    the `Assessment Details` heading (`user-management-node/src/utils/emailTemplates/assessmentRemainder.js`).

Net: corporate candidates get **one** email (OTP invite); institute candidates get **one**
portal email each — activation for new students, reminder for existing — and never see the OTP
screen. (Earlier the institute branch wrongly sent the reminder to *all* candidates, so new
students got a reminder instead of their activation email — fixed 2026-06-17 to match
Communication.)

Forward-looking only: candidates assigned **before** this fix still lack a profile (no upload
names are stored to backfill from). If names are missing from the upload, the profile is
created without them (same as other types) and the report shows the email until a name exists.

---

#### Resend invite must NOT re-roll the assessment set (fixed 2026-08-04)

**The assessment_set IS the AI Interview configuration.** `ai_interview_config` is 1:1 with
`assessment_set_id` and holds `job_role`, `job_description`, `skills[]`, `seniority`,
`interview_duration`, `max_questions` and `stage_config.language` (the Hinglish / Hindi /
Marathi / Tamil selector read by `student-node/app/helpers/aiInterviewLanguage.js`). There is
no per-candidate copy of any of it.

`Assessment.resendInvitesToStudents` ("Resend invite" on dropped-off candidates) used to hand
each candidate a **random different set**, filtered only on `assessment_type_id +
assessment_domain_id + is_active` (plus `cefr_level` / `difficulty` / `accent` when non-null).
That filter was written for **Aptitude**, where ~10k sets in one domain really are
interchangeable question banks. For AI Interview it is catastrophic: on PROD **all 192 active
AI_Interview sets sit in one domain and 191 share `accent='en-IN'` with NULL cefr/difficulty**,
so the candidate pool was "every AI Interview ever created, for every company" — 87 distinct
job roles, 5 languages. A resend therefore moved candidates onto another company's interview:
**different job role AND different spoken language** (e.g. a "Business Development Manager /
Hinglish" campaign resent as "Investment Banking Analyst / English").

Nothing surfaced the swap: the invite email is built **after** the re-roll, and
`_getAiInterviewEmailMeta` joins through the *new* `assessment_set_id`, so the email
confidently advertised the wrong role instead of erroring.

Fix (`admin-node/app/models/Assessment.js`):
- `CONFIG_BOUND_SET_TYPES = { AI_Interview, Role_Based, Custom_Assessment }` — types whose set
  carries campaign configuration (`Role_Based` → `role_name`/`seniority` on the set;
  `Custom_Assessment` → `custom_config_set_map`). A resend for these **keeps the assigned set**
  and only resets the attempt. Question-bank types (Aptitude, Communication, Hinglish,
  Behavior) keep the fresh-set behaviour, which is the point of the feature.
- The attempt-state reset moved out of the per-assignment set loop into a single `updateMany`,
  so an assignment whose set has since been deactivated still gets reset instead of being
  silently skipped by the loop's `continue`.
- An AI_Interview resend now also deletes the abandoned `ai_interview_interactions`,
  `ai_interview_scores` and `ai_interview_sessions` rows. **These three tables carry no foreign
  keys, so nothing cascades** — they must be deleted explicitly, children first, and admin-node
  reaches them by raw SQL (it has no Prisma models for them; same as `_getAiInterviewEmailMeta`).
  Previously the reset flipped the row to PENDING while the old session survived, and the
  report / TPO dashboard kept reading it.

Regression cover: `admin-node/test/resendInvitesSetPreservation.spec.js`.

**Follow-up (2026-08-04): wrong Prisma client on first UAT deploy — `42883 uuid = jsonb`.**
`admin-node` has **two generated Prisma clients** — `helpers/util.js` exports `Prisma` from
`prisma/generated-admin` and `PrismaAssessment` from `prisma/generated-assessment` — but
`Assessment.js`'s module-level `prisma` (what `resendInvitesToStudents`'s transaction actually
runs on) is the **assessment** client. The `ai_interview_*` cleanup above originally built its
`IN (...)` list with `Prisma.join(assessmentAssignedIds.map(id => Prisma.sql`...`))` — the
**admin** client's tagged-template helpers. A `Sql` object built by one generated client isn't
recognised by another client's `$executeRaw`, so instead of erroring at build time it silently
serialized the whole thing as **one jsonb parameter**, and Postgres rejected the resulting
`assessment_assigned_id IN ($1)` comparison with `42883: operator does not exist: uuid = jsonb`
— reproduced live on UAT on the very first resend after deploy. Fix: use
`PrismaAssessment.join`/`PrismaAssessment.sql` for any raw SQL that runs on the assessment
client. Confirmed against a real Postgres connection (not just the log message) that
`Prisma.join` reproduces the exact error and `PrismaAssessment.join` runs clean. **Any new raw
SQL in `Assessment.js` must use `PrismaAssessment`, not `Prisma`** — grep for which one a
helper imports before copying a `$queryRaw`/`$executeRaw` pattern from elsewhere in the file.

**Not backfilled.** Candidates already mis-assigned by a pre-fix resend keep the wrong set until
someone repoints `assessment_assigned_students.assessment_set_id` back to the campaign's set.
To find them, group a campaign's assignments by `assessment_set_id` — a single campaign should
only ever have one for AI Interview.

---

## Database Tables

| Table | Purpose |
|---|---|
| `ai_interview_config` | Per-assessment-set interview configuration: job role, skills, seniority, duration, AI model, evaluation criteria. **1:1 with the set — the set IS the campaign config, never swap it on a resend** |
| `ai_interview_sessions` | Per-student session: status (PENDING/IN_PROGRESS/COMPLETED), start/end times, duration, metadata |
| `ai_interview_interactions` | Per-question interaction log: question text, response, score, AI evaluation, follow-up tracking |
| `ai_interview_scores` | Final scores: overall, technical, behavioral, communication, problem-solving, recommendation, strengths, weaknesses |

### Schema Relationships

```
AssessmentSet
  └─ AIInterviewConfig (1:1)

AssessmentAssignedStudent
  └─ AIInterviewSession (1:many)
       ├─ AIInterviewInteraction (1:many)
       └─ AIInterviewScore (1:many)
```

### Key Fields

**AIInterviewConfig:**
- `job_role`, `seniority`, `skills[]`, `industry_domain`
- `job_description` (full JD text for context)
- `interview_duration` (seconds; admin-react create-form default 900s/15min, admin-node INSERT fallback 1500s/25min if omitted). admin-react range was 15–30 min (946e9a19, 2026-06-30), **loosened back to 10–30 min (2026-07-07)** — default still 15. No backend clamp on the value; `interview_duration` is stored as-sent.
  - **`ai_interview_config` is 1:1 with a SET, not with the assessment map** — so one
    assessment can hold several rows with **different durations**, and they do diverge in
    practice. The admin edit drawer used to read the **oldest** of them, which on PROD's
    Meesho "Business Development Manager -  F&E (Self Pick Up)" meant reporting **3 min**
    (a 180s set holding 1 stray assignment) for the **15 min** interview 142 of 147
    candidates were actually taking. Since 2026-08-24 the drawer reads the
    **most-assigned** set — see `Assessment/admin-frontend.md`, "Published-assessment
    configuration in the edit drawer". The candidate-facing runtime was never affected: it
    resolves `interview_duration` through the candidate's **own** assignment row
    (`_getAiInterviewEmailMeta`, `startSession`), so each candidate always gets their own
    set's clock — which is exactly why the stray 180s assignment is a real 3-minute
    interview rather than just a display bug.
- `enable_follow_up` (boolean, default true)
- `ai_model` (e.g., "gemini-2.5-pro")
- `evaluation_criteria` (JSONB for custom weight overrides)
- `scoring_guidance`, `question_guidance` (free-text admin guidance injected into score-final / generate-question prompts — see Orchestration)
- `voice_id` (ElevenLabs voice_id the AI narrator speaks in; admin-selectable, null → backend default)

**AIInterviewInteraction:**
- `question_type`: TECHNICAL, BEHAVIORAL, SITUATIONAL, CASE_STUDY
- `score`: 0–100 overall weighted score per response
- `ai_evaluation`: JSONB containing `{ technicalAccuracy, depthOfKnowledge, communicationClarity, problemSolving, strengths, areasForImprovement, needsFollowUp }`
- `is_follow_up`: boolean, true if this was a follow-up question
- `parent_interaction_id`: links follow-up to original question

**AIInterviewScore (`ai_interview_scores`):**
- `overall_score`: 0–100 weighted final score, recomputed in code from `parameter_scores` ratings + config weights (see verdict section above) — not trusted as-returned from the LLM
- `ai_recommendation`: `Strong Fit` | `Fit` | `Borderline` | `Not Fit` (not `strong_hire`/`hire`/`maybe`/`no_hire`)
- `parameter_scores`: JSONB array, one entry per evaluation parameter — `{ id, name, rating (0-5), rating_label, analysis, supporting_quote, not_assessed }`. The canonical Communication entry additionally contains `score` (0–100) and `sub_parameters` for pronunciation confidence, average word confidence, fluency, words per minute, pauses, and fillers. `rating_label` ∈ `Excellent`(5) / `Strong`(4) / `Adequate`(3) / `Concern`(2) / `Weak`(1) / `No Response`(0) / `Not Assessed` (uncovered parameter — rating backfilled to the rounded average of covered parameters, never a hard 1/5)
- `strengths`, `weaknesses`: JSONB arrays of `{ claim, quote }`
- `executive_summary`, `recommendation_text`: prose fields from score-final
- `detailed_feedback`: "why this score" one-liner (`score_rationale`), e.g. *"Scored 57/100 — Not Fit: answers were scripted and lacked real depth."* — repurposed column, previously an unused duplicate of `executive_summary`

There is no separate `technical_score`/`behavioral_score`/`communication_score`/
`problem_solving_score` — per-category scoring lives entirely in `parameter_scores`,
keyed by the admin's configured evaluation parameters (which vary per assessment).

---

## Data Export (Excel)

The institute-admin panel supports **exporting AI Interview assessment results to Excel** via `POST /assessment/exportStudentListForAssessment/:instituteId` (handled by student-node `TpoDashBoard.exportExcelOfStudentListForAssessment`). The export **now correctly identifies AI Interview assessments** (as of 2026-06-19) and produces interview-specific columns:

| Column | Type | Source |
|---|---|---|
| Candidate Name | String | Student name from profile |
| Email | String | Candidate email |
| Degree | String | Course degree |
| Department | String | Course department |
| Assmt. Taken On | Date | Assessment submission date (DD/MM/YYYY) |
| Taken / Sent | String | X/Y count |
| **Overall Score** | Integer | `ai_interview_scores.overall_score` (0–100) |
| Proctoring | String | Good / Bad |

**Key points:**
- **Type detection:** The export resolves the assessment type from the returned data (prefers `assessmentType` on each student record) rather than relying on the request parameter, so an empty/wrong `assessmentType` input does not fallback to a Communication-style report.
- **Summary only (DEV + UAT, 2026-10-01; PROD pending):** Overall Score is the only AI score column. Per-parameter ratings and analysis/recommendation text are excluded; existing candidate/assessment/proctoring columns remain. Detailed parameter results stay in the report view.
- **Stable columns:** Neither the configured parameter set nor the union of candidate score keys adds columns to an AI Interview workbook.
- **Gotcha fixed (2026-06-19):** Previously, the export was missing the `aiInterviewSessions → scores` include in the assignment query, so the scoreMap never saw AI Interview data. The export would silently fall through to the Communication branch, producing Reading/Listening/Speaking/Writing columns and a `-` score. This is now fixed — assignments are queried with the session + score includes, and the scoreMap builds correctly for AI interviews.

---

## Migration

**SQL migration file:** `admin-node/migrations/add_ai_interview_tables.sql`

Creates:
1. Seeds `AI_Interview` assessment type and domain
2. `ai_interview_config` table (FK → `assessment_sets`)
3. `ai_interview_sessions` table (FK → `assessment_assigned_students`)
4. `ai_interview_interactions` table (FK → `ai_interview_sessions`)
5. `ai_interview_scores` table (FK → `ai_interview_sessions`)
6. All indexes on foreign keys and frequently queried columns

Run against the assessment database:
```bash
psql -h <host> -U <user> -d <assessment_db> -f migrations/add_ai_interview_tables.sql
```

---

## Frontend (Assessment-React)

The candidate-facing AI Interview UI lives in `Assessment-React/src/modules/Assessments/Partials/AIInterview/`:

- **`InviteStart.js`** — OTP-based invite start screen. A candidate opening an AI Interview invite link enters the OTP to authenticate and start the session (the invite API in `aiInterviewInviteAPI.js` calls auth + student services). Since 2026-06-11 this same screen also handles **all other corporate assessment types** under the generalized OTP-invite flow — see [otp-invite.md](otp-invite.md).
- **`interview.js`** — the live voice interview surface (TTS playback, mic capture, browser VAD auto-submit after ~1.8 s of silence).
- **`instruction.js`** — welcome / readiness / **resume** pre-start screens shown before the live interview.
- **`resumeUpload.js`** — shared, unit-tested handler for the pre-start resume upload (see gotcha below).
- **Completion behaviour is now flow-aware (since 2026-06-17)** — the Thank-You screen branches on whether the candidate is a logged-in student or an OTP invite candidate (`isInvite = !!readInviteScopedJwt()`):
  - **Logged-in student** — the completion screen shows a **"Back to Assessments"** primary button. `goHome()` exits fullscreen, marks the assignment completed locally (see below), calls `setAssessment(null)` (re-renders the inline dashboard list) **and** `navigate('/assessment')`. Returning to the dashboard re-fetches active + completed, so the just-finished interview drops out of **Active** and appears under **Completed** (the server already set `status=COMPLETED, submitted=true` in `completeSession`; the active-list query filters `submitted:false` in `student-node` `Assessment.js`). The standalone `/ai-interview/:id` exit fallback in `index.js` now `navigate('/assessment')` instead of `window.history.back()`.
  - **OTP invite candidate** — completion stays **terminal** ("You can now close this window"), no portal button. The earlier removal (2026-06-15) was because a blanket "Back to Home" cleared the scoped JWT and bounced invite candidates into `AuthPage` (which auto-fires `window.open(AUTH_URL)`); that hazard only applies to invite candidates, so the button is now gated to logged-in students only.
- **Completion reload guard (since 2026-06-17)** — on `completeSession` success, `interview.js` persists `localStorage['ai_interview_completed_<assignedId>'] = '1'` (helpers `markAiInterviewCompleted` / `isAiInterviewCompleted` in `aiInterviewInviteAPI.js`). On mount, `instruction.js` reads this flag so a **page reload no longer restarts the instructions/welcome flow**: a logged-in student is redirected to `/assessment` (renders nothing meanwhile to avoid a welcome-screen flash); an OTP candidate gets a terminal **"Your interview is already complete"** notice. This complements the server-side no-retake gate (409 from `startSession` once `status=COMPLETED`/`submitted=true`) and the `InviteStart` "already submitted" gate (see [otp-invite.md](otp-invite.md)).

  **The flag is a CACHE, not a source of truth (fixed 2026-08-04).** It was originally
  write-only — `markAiInterviewCompleted` existed, nothing ever cleared it — and an admin
  **"resend invite" reuses the SAME `assessment_assigned_id`** (the backend resets that row to
  `PENDING`; it does not create a new assignment). So the key never changes and the stale flag
  outlived the reset **forever**: a resent candidate was permanently locked out of their retake
  with no way to clear it short of manually wiping localStorage in their own browser. Worse,
  `alreadyCompleted` was read **synchronously during render**, so the redirect to `/assessment`
  fired before `getConfigInfo` could return the corrected `PENDING` — the server never got a
  chance to win.

  `getConfigInfo` is now the only source of truth:
  - New `clearAiInterviewCompleted()` in `aiInterviewInviteAPI.js`. The status effect clears the
    flag when the server reports status **`PENDING`**. Only `PENDING` counts — `getConfigInfo`
    returns `status: null` when its own status lookup throws, and null must **not** be read as
    "takeable".
  - `alreadyCompleted` is React state seeded from the cache, plus a `statusResolved` gate.
    Neither the redirect effect nor the terminal "already complete" screen acts until the server
    answers. Cached-but-unresolved renders a neutral **"Checking your interview status…"**, which
    keeps the anti-flash property the cache was added for.
  - Fetch failure **fails closed** (cached verdict stands), so a flaky API can't open a retake.
  - The status effect now keys off `guardAssignedId` (`assessment?.assessment_assigned_id ||
    otpAssignedId`) instead of only the former. **OTP invite candidates often don't have
    `assessment.assessment_assigned_id` populated and were silently skipping the server gate
    entirely.** It also resolves immediately when there is no id at all, so the guards can never
    hang on the checking screen.

  Net: the lockout self-heals on the candidate's next page load — no manual localStorage
  clearing and no per-candidate intervention. Regression cover:
  `Assessment-React/src/modules/Assessments/Partials/AIInterview/__tests__/aiInterviewCompletedFlag.test.js`.

### Candidate resume upload (pre-start)

On the instructions screen the candidate optionally attaches a resume (PDF/DOCX/TXT, ≤6 MB). The file is **POSTed directly to FastAPI** `${REACT_APP_FASTAPI_URL}/ai-interview/parse-resume` as multipart (`file` field) — it does **not** go through student-node and is **not** stored in S3. FastAPI extracts plain text (PyMuPDF for PDF, python-docx for DOCX) and returns `{ text, chars, truncated, filename }`. The text is held in component state and passed as `resumeText` to `POST /ai-interview/session/start` (and on each `session/turn`), giving the interviewer resume context. **This paragraph describes V1 (`Assessment-React`); the Next.js v2 journey did not do any of it until 2026-08-21 — see the fix below.** The endpoint requires **no auth** (`_verify` is disabled), so a missing invite JWT does not block it. Field config (`resume_policy`: `mandatory` / `optional` / `not_required`) comes from `ai_interview_config` and is surfaced via `config-info`.

### Frontend Gotcha — resume upload silently did nothing (Fixed 2026-06-12)

The pre-start upload stacked **two upload mechanisms**: an antd `<Upload.Dragger beforeUpload>` *wrapping* a nested `<label htmlFor>` + hidden `<input>` whose `onClick` did `e.preventDefault()` then a manual `input.click()`. The two fought each other — the label's default activation was cancelled and the programmatic click was swallowed inside the Dragger — so the **file dialog often never opened and the `parse-resume` request was never sent**. Symptom: "users can't upload a resume" while the FastAPI endpoint, CORS, and the baked-in URL are all healthy (the tell: **zero** `parse-resume` requests in the server logs).

**Fix:** collapse to a single path — antd's `Upload.Dragger` opens the dialog on click **and** handles drag-and-drop, both feeding one shared `handleResumeFile()` in `resumeUpload.js`; `beforeUpload` returns `false` so antd never auto-uploads. `ResumeDrop` changed from `<label>` to `<div>` (no input to pair with). Diagnose recurrences by checking whether any `parse-resume` request reaches FastAPI at all — if not, it's the client, not the server.

### Frontend Build Gotcha — `process.env` must use member access (Fixed)

Assessment-React is **webpack 5** and inlines env vars via `EnvironmentPlugin`. Env vars are only inlined for **explicit member-access** expressions like `process.env.API_URL`. Writing whole-object destructuring — `const { API_URL, STD_API_URL } = process.env` — combined with `X || fallback` usage can leave a **dangling bare `process.env`** statement in the production bundle. Webpack 5 does not polyfill `process`, so at module-eval the app throws **`ReferenceError: process is not defined`**, the SPA never mounts, and you get a **blank white screen on every route** (the build still succeeds — it's a runtime crash).

This bit `aiInterviewInviteAPI.js` and blanked the whole app on DEV and again on UAT (2026-06-10). **Rule:** in this repo, read env vars as `const API_URL = process.env.API_URL` (member access), never destructure `process.env`. Diagnose by grepping the built bundle for a non-member `process.env` token; the runtime `pageerror` is `process is not defined`.

---

## Key Concepts

### Next.js admin language-payload contract (fixed 2026-08-21)

AI Interview language and style settings must be sent under `interviewConfig.stageConfig`. The admin-node creation paths persist only that nested object. The Next.js admin migration initially sent flat `aiLanguage`, `responseLanguage`, `probingStyle`, and `difficultyCurve` fields, causing new assignments to store `stage_config: {}` and silently default to English even when Hinglish was selected.

`admin-react-v2` now maps the wizard values to `stageConfig.language`, `stageConfig.responderLanguage`, `stageConfig.probingStyle`, and `stageConfig.difficultyCurve`, matching V1 and the backend contract. Development commit: `b995e8d`; UAT merge: `46c6688`. Deployed to DEV and UAT on 2026-08-21. Existing assignments retain their stored empty configuration and must be recreated to test the corrected language behavior.

### Next.js answer never advanced after speech (fixed 2026-08-21)

The migrated candidate monitor originally handled only the no-speech case: it retried after 10 seconds if it heard nothing, but after hearing any speech it never stopped the recorder on subsequent silence. The turn therefore stayed on the same question until the candidate manually clicked Submit response. It now restores V1 behavior by stopping and submitting after 1.8 seconds of continuous silence following detected speech. Live-STT initialization also closes its browser socket and audio context when AudioWorklet setup fails, preventing zero-audio orphan streams (observed on UAT as Sarvam `Cannot flush: no audio input has been received`). Candidate Development commit: `277dc0f`; UAT merge: `d0f13e7`. Deployed to both environments.

A follow-up recorder fault was found in the same handoff: v2 passed its combined camera+microphone stream to `MediaRecorder` while requesting an audio-only MIME. Some Chrome/device combinations throw `NotSupportedError`, leaving the phase as Speaking and preventing live captions; V1 uses an audio-only stream. V2 now derives a stream containing only live, enabled microphone tracks for MediaRecorder, AudioWorklet STT, and VAD, while retaining the original camera stream for preview/proctoring. Recorder startup failure now exits Speaking and exposes a microphone retry. Development commit: `7458dcc`; UAT merge: `66c7d86`. Deployed to both environments.

**Reversed 2026-08-21 — v2 never auto-submits a turn; only the candidate's "Submit response" ends it.** Restoring V1's 1.8s VAD auto-submit (above) made the defect it was meant to fix worse in practice: candidates pause mid-answer to think, and the recorder stopped and submitted a half-finished response. Both automatic stop paths are removed from `AIInterviewPanel.tsx` — the 1.8s end-of-speech stop AND the 10s no-speech stop — along with the Web Audio RMS monitor and `src/lib/speechEndDetector.ts` that drove them. **A v2 turn now ends only when the candidate presses "Submit response"** (or ends the interview from the top bar), so silence of any length is safe. Everything downstream of the recorder is unchanged: Deepgram/Sarvam is still finalized before the answer is read, batch-STT recovery still runs when live text is empty or dropped, and submitting with no detected speech still triggers the one silent-retry re-ask before `[No response]`. **This is a deliberate divergence from V1** (`Assessment-React/.../AIInterview/interview.js` keeps its VAD) — do not "restore parity" here without the client asking for it. Development commit: `cafbd27`; UAT merge: `50f8d73`. Deployed DEV + UAT 2026-08-21; verified with 204 tests, lint, production Next build, HTTP 200 on both candidate routes, and `getFloatTimeDomainData` absent from both deployed bundles.

**Silent-submit re-ask restored for Scribe (2026-10-12).** Since Scribe became the primary STT (fast-api `f11d8a6`, 2026-09-25) a silent turn is no longer transcribed as `""`: Scribe labels non-speech instead (`[background noise]`, `[pause]`, `[silence]`). The v2 check was `!answerText`, so the label was saved as the candidate's answer and the "Sorry, I couldn't hear you. Could you please answer the question again?" re-ask never ran (~110 PROD answers saved as labels 09-29..10-08; Jershini's report 10-12). v2 now judges a turn with `hasRecognizedSpeech()` (`src/lib/voicePhrase.ts`: strips `[…]`/`(…)` event tags, then requires at least one Unicode letter or digit, so Hindi/Tamil answers count). It gates (1) the one-time re-ask, (2) the `[No response]` fallback after the second silent attempt, and (3) `shouldRecoverInterviewTranscript` in `src/lib/aiInterviewLanguage.ts`, so a label-only live transcript also triggers batch recovery from the recording. Flow for a silent Submit: notice "We could not hear you. The question will be asked once more." → spoken apology + same question → if still silent, `[No response]` is submitted (student-node counts it as a dodge). Still no VAD in v2. Development `bf34070`; UAT cherry-pick `10e2a5d`; deployed DEV + UAT 2026-10-12 (new chunks verified to call `hasRecognizedSpeech`; UAT bundle has no DEV URLs). PROD pending. Kill switch alternative was `STT_PRIMARY=legacy` on fast-api (rejected: also reverts Scribe's Roman Hinglish/Communication changes).

### Mobile: silent first question, and speech the live transcriber never heard (fixed 2026-09-01, DEV + UAT — PROD pending)

Two independent v2 defects, both mobile-only in practice, both in the audio layer rather than in anything the engine does.

**1. The first question rendered in full and the interviewer never spoke.** `AIInterviewPanel` treats a failed `interviewSpeech(...)` chain as "carry on without narration" — it reveals the question and opens the microphone. `prepareTtsPlayback` sat *inside* that chain, so a **decode** failure was indistinguishable from a network failure: no error, no retry, just a silent turn. Safari rejects `decodeAudioData` outright once the audio session has been interrupted, and **acquiring the interview microphone is exactly what interrupts it on iOS** — which is why the *first* question is the one that loses its voice (the mic is taken while the opener is being fetched). `prepareTtsPlayback` now falls back to a plain `<audio>` element on a decode failure, and again inside `start()` when the session refuses to wake; only a rejection from **both** paths puts the "Resume assessment" affordance on screen. Element preparation is timeout-safe (metadata only sharpens the subtitle clock — playback does not wait on it).

Related, same commit: **`getAssessmentAudioContext()` cached a CLOSED context forever.** Mobile browsers close the audio session on their own (incoming call, another app taking the route, a long background stretch) and every call on a closed context rejects permanently — `decodeAudioData` throws, `resume()` never runs, `createMediaStreamSource` throws. One interruption therefore killed **both** the interviewer's voice and live transcription for the rest of the interview, with nothing on screen to say so. A closed context is now discarded and replaced. Note this context is **shared** by narration and capture (that sharing is deliberate — it is what keeps later questions audible on iOS), so anything that breaks it breaks both features at once.

**2. Everything said before the transcription socket opened was dropped.** `startSttStream` ran the `stt-url` fetch **and** the WebSocket handshake to completion *before* taking a single sample. Under a second on a desk; several seconds on mobile data — and since the recorder starts immediately and the phase reads "Recording your response", the candidate speaks into an empty caption box and concludes, correctly, that it is not hearing them. The opening of the answer was simply never sent. Capture now starts with the microphone and **buffers PCM until the socket reports `open`, then flushes it in order**. The buffer is bounded at 4,000 chunks — the worklet posts one per 128-frame render quantum, ~375/s at 48 kHz and ~84 bytes each once resampled to 16 kHz mono, so that covers the full 8s `OPEN_TIMEOUT_MS` window in ~340 kB.

Two smaller fixes rode along, both consequences of the shared context: `startSttStream` now **refuses** when the context cannot be made `running` instead of handing back a stream that transcribes silence (a rejection routes the turn through batch transcription of the local recording, which does not use Web Audio at all — `MediaRecorder` is independent of it); and `teardown` clears `context.onstatechange` only when the handler is still its own, since the context has one slot and a finished turn's wake-up handler was fighting the next turn's pause. `pauseInterviewMedia` also pauses **transcription before narration** — suspending the session for the voice while STT still believed it was live tripped STT's own wake-up handler, which resumed the session right back.

**Not the cause, ruled out by measurement:** the TTS endpoint (0.6–0.9s, ~170 kB for a full opener against DEV, well inside the 12s network fallback), and the batch-STT container handling (`/ai-interview/stt` decodes both iOS `audio/mp4` and desktop `audio/webm` — both return `raw_duration` correctly).

Verified with 275 tests (new coverage for closed-context replacement, element fallback on decode failure and on a session that will not wake, and the capture-before-socket ordering), lint, production build, and a headless **iOS-Safari-UA mobile** load of the deployed UAT candidate routes with zero `pageerror`/console errors. Development `297a904`; UAT merge `cf28ed8`. **The UAT merge had conflicts in `sttStream.ts` and `ttsPlayback.ts`** — UAT had been committed to directly, and its only unique change to either file was the shared-AudioContext refactor Development already carried, so both resolved to Development.


### Next.js resume step collected a file and threw it away (fixed 2026-08-21)

Two independent defects made the resume setting meaningless in the v2 stack. Both are frontend-only; student-node, FastAPI and `ai_interview_config` were correct throughout.

**1. The admin's choice never reached the database — `admin-react-v2` had two resume-policy controls and the wrong one was wired.** The float payload sends `draft.cfgs["ai-mock"].resumePolicy`, set in the AI Interview config panel, whose default is `optional`. The send step's "Resume upload" radio and the review summary read and wrote a *second* copy, `draft.resumePolicy` (default `not_required`), which **no code path ever put on a request**. So an admin who picked "Not required" saw it confirmed on the review screen while `optional` was written — and `optional` shows the candidate a resume step *with* a Skip button. Every `ai_interview_config` row created on DEV up to this date is `optional`; exactly one is `not_required`. Fix: the dead `draft.resumePolicy` field, its control and `lib/assessments/resumePolicy.ts` are deleted, and the review summary reports the AI Interview config value that is actually persisted. **The candidate-side policy handling was never broken** — `resumeStep()` in `_mock/preAssessment.ts` already hid the step on `not_required` and hid Skip on `mandatory` — so "the skip button still shows when mandatory" was this same bug, not a second one. Development `2365035`; UAT merge `b98c1eb`.

**2. The candidate's resume never left the browser, so questions were never based on it.** `assessment-react-v2` collected the file into React state and kept only its name and size (`ResumeDropzone.tsx` carried a `ponytail:` comment saying so). Nothing parsed it and no request carried it, so a **mandatory** resume changed nothing about the interview. V1's contract, now restored in v2: `POST /ai-interview/parse-resume` (multipart) → `{ text, chars, truncated, filename }`, then `resumeText` on session **start and every turn** — student-node keeps no copy of it and passes the request's value straight through to `generate-question` as `resume_text`, so omitting it on a turn silently drops the resume from every question after the opener. v2 adds a same-origin `/api/assessment/ai-interview/parse-resume` BFF route (FastAPI base URL and token stay server-side; static segment wins over the sibling `[action]` route), extracts the text when the file is attached, and holds it on the invite session (`assessment_invite_resume_text`) — **not** on the pre-assessment form draft, which is cleared on the way into the test, and cleared on entering the pre-assessment route so a refresh or another assignment cannot leak a stale resume. An unreadable file (scanned PDF, wrong type, >6 MB) surfaces FastAPI's own message on the resume step and clears the attachment rather than starting a generic interview. Development `5015809`; UAT merge `38f53b2`.

Measured effect of the payload, same role/history against DEV FastAPI — without `resume_text`: *"How do you ensure data consistency across multiple microservices during a complex fintech transaction?"*; with it: *"At Zeta, why did you choose Redis over a sliding window in PostgreSQL for that rate limiter?"* The **warmup/opening** question still does not receive the resume (student-node's `startSession` omits it from the greeting generation) — same as V1, and deliberate: the opener is a greeting.

Deployed DEV + UAT 2026-08-21; 204 tests, lint and production builds pass on both apps, UAT bundle clean of DEV URLs, and the parse-resume route verified end-to-end on both estates (401 unauthenticated, 400 with no file, upstream message on an unsupported type, extracted text on a real PDF).

- **Adaptive Questioning** — Each question adapts to the candidate's prior performance. Strong answers → harder questions. Weak answers → adjusted difficulty or deeper probing.
- **Follow-up Intelligence** — When a response is evaluated as needing deeper exploration (`needsFollowUp: true`), a targeted follow-up is generated probing the specific weak area.
- **Weighted Scoring** — Every response is scored on 4 dimensions (Technical 40%, Depth 25%, Communication 20%, Problem Solving 15%), not just right/wrong.
- **Automated Shortlisting** — Final report includes a `recommendation` field (`strong_hire`/`hire`/`maybe`/`no_hire`) based on overall performance, enabling automated candidate filtering.
- **Resume + JD Context** — Optional endpoints to parse resume and JD text into structured data for more personalized question generation.
- **Multi-Round Types** — Questions can be of type `technical`, `behavioral`, `situational`, or `case_study`, configured per assessment.
- **LLM Fallback** — Gemini 2.5 Pro is primary. If it fails, Groq Llama 3.3 70B is used as fallback. If both fail, 503 is returned.
- **Voice (Payal — Indian female, conversational)** — The AI interviewer speaks via ElevenLabs Flash v2.5 with the **Payal** voice (Hindi/Indian-English, casual tone), matched to the Indian candidate base. Deepgram Aura-2 Thalia (US English) is the failover. STT is Deepgram `nova-3` for both REST and live WebSocket modes. Browser VAD auto-submits the answer after ~1.8 s of silence.
- **PostHog Analytics** — All question generation, evaluation, and report events are tracked in PostHog for monitoring and analytics.
- **Standard Assignment Flow** — Uses the existing `AssessmentSet` → `AssessmentInstituteMap`/`AssessmentCorporateMap` → `AssessmentAssignedStudent` pipeline, same as Communication, Aptitude, and Role-Based assessments.

---

## Admin Corporate Assessment Dashboard — Total Score (fixed 2026-08-11)

Separate surface from the corp-ATS drive list below: the admin-react **Corporate Assessment Dashboard** candidate table (`POST /students/assessments/corporate/student-list/:corporateId` → `TpoDashBoard.getStudentListForCorporateAssessment`).

That endpoint scores per assessment type and had **no `AI_Interview` branch**, so every AI interview candidate returned `totalScore: null` and the Total Score column showed `-`, even for interviews with a finalized `ai_interview_scores` row.

- Because `ai_interview_scores` has **no Prisma relation back to the assignment** (the graph is `assessment_assigned_students` → `ai_interview_sessions` → `ai_interview_scores`), the rows are fetched in one batched query by `assessment_assigned_id` and indexed by `student-node` `app/helpers/aiInterviewDashboardScore.js` (`indexAiInterviewScores`, latest row wins).
- `totalScore` = `overall_score` (already 0–100), rounded to 2 dp; sorting by score works because the sort pass now also selects the assignment `id`.
- A finalized score row counts as **calculated** even when `scores_calculated` is still false — same rule as the report-availability check in `common.js`, since that flag can lag the scoring pipeline.
- `sectionScores` stays **null** here: `parameter_scores` is 0–5 qualitative ratings, not percentages.
- A candidate who answered **0 questions** still shows `-` — those sessions are flagged `interviewIncomplete` and never get a score row. Correct behavior, not a bug.

See [admin-frontend.md](admin-frontend.md) § Corporate Assessment Dashboard for the frontend side.

## Corporate ATS Candidate List Surfacing

When an `AI_Interview` assessment is mapped to a (drive, role, round) cell via the cell-assessment mapping (`assessment_corporate_map.mapped_to`), the corp-ATS candidate list (`POST /corporates/drive/:driveId/role/:roleId/candidate/list`) renders **one column per round**: **Overall Score** (a single 0–100 number).

This is unlike Communication or Role-Based rounds which expand into multiple sub-topic columns (Verbal/Reading/Listening/Writing/Total/CEFR for Communication; MCQ/Subjective/Video/Coding/Overall for Role-Based).

### Score Path

- `admin-node` `Assessment.getStudentAssessmentScores()` dispatches on `assessment_type.type_name`. The AI Interview branch reads the latest `assessment.ai_interview_scores.overall_score` (joined via `ai_interview_sessions.assessment_assigned_id`) and returns `aiInterviewScores: { overallScore }`.
- `corporate-node` `helpers/evaluationAssessmentOverlay.js` overlays that value into `parameters_score[round].overallScore` and seeds `topics[round].subTopic = ["overallScore"]` so the corp-ATS FE renders exactly one column titled "Overall Score" under the round.
- The FE (`corporate-react` `IndividualDriveTable`) treats `overallScore` as the round's overall sub-topic and suppresses the duplicate round-average column.

### Gotcha (Fixed)

Prior to this dispatch branch, `AI_Interview` matched none of the dispatcher's type checks (`behavi`/`aptitude`/`role`/`custom`) and fell through to the Communication else-branch — so AI Interview rounds rendered the 6 Communication sub-topic headers (Verbal/Reading/Listening/Writing/Total/CEFR) sourced from an empty `communication_scores` table. The dispatcher now has an explicit `AI_Interview` branch and the corp-ATS overlay's `STATIC_SUB_TOPIC_SCHEMA` includes `aiInterview: ["overallScore"]`.

### Round Score Filter

The Drive Role's Round Score / Passing Score filter (`GET /corporates/drive/:driveId/role/:roleId/score/list?stage=<round>`) is built from `job_role_student_map.parameters_score` joined against the role's interview workflow. Because AI Interview scores live in `assessment.ai_interview_scores` (not in `job_role_student_map`), the old behavior left `parameters_score` empty for AI Interview rounds and the filter panel rendered "No Data Found". The handler now seeds a topic entry from `getCellSubTopicSchema` whenever the round is mapped to an assessment but has no sheet-derived sub-topics — so the filter row always reflects `["overallScore"]` for AI Interview cells.

The corp-react Drive Role page also fetches `score/list` in a dedicated `useEffect` (separate from the long `fetchOptions` chain) so a transient failure in one of the other ~11 filter endpoints can't keep the Round Score panel empty.

### Applying the Round Score Filter

Applying the filter (e.g. `Assessment >= 50`) flows through `POST /corporates/drive/:driveId/role/:roleId/candidate/list` with `body.scores = [{ topic: { name: "Assessment", score: 50 } }]`. The default SQL filter compares against `jrsm.average_rounds_score` / `jrsm.parameters_score`, which are NULL for assessment-mapped rounds (AI Interview is the canonical case), so the query returned zero rows.

`interviewHandler.getCandidateListForHR` now pre-resolves each assessment-mapped score entry via `resolveAssessmentScoreFilter` (in `helpers/evaluationAssessmentOverlay.js`):

1. For each entry whose round is mapped to an assessment, call admin-node `getCellAssessments` + `getCellScoresBundle` for every candidate email on the role.
2. Apply the threshold (`selection: >= score`, `rejection: <= score`) using the bucket's headline key (`overallScore` → `overallPercentage` → `totalScore`).
3. Intersect the matched-email sets across every assessment-mapped score entry.
4. Translate the surviving emails to `corporate.job_role_student_map.student_id` via `student.student_personal_profile`.
5. Strip those entries from `body.scores` and pass `assessmentScoreStudentIds` to `DriveRoleCandidateMap.getCandForHR`, which adds `AND jrsm.student_id IN (...)` to both the count and data queries (`AND FALSE` when the intersection is empty so count + data agree).

## Admin/Corporate report fixes — DEV and UAT, 2026-09-11

This section describes admin-node `Assessment.exportStudentData`, not the separate student-node TPO Excel exporter above.

- **Superseded for Excel on 2026-10-01 (DEV + UAT):** the configuration-driven per-parameter columns described by this historical fix are now removed entirely. Current admin exports contain Overall Score, Verdict and Interview Ending; candidate and proctoring columns remain. Parameter ordering still applies to detailed reports.
- This corrects the reported 23-versus-47-column case when the assessment configuration contains the five intended BDM parameters. The attached bulk export had 12 additional QA/Gen AI parameter pairs in score records. Historical scores/assignments are not rewritten by this fix; the specific PROD map/configuration was not inspected.
- Admin report parameters and Corporate report breakdowns order parameters by configured weight. Unknown weights follow known weights.
- AI Interview Excel includes Proctoring Status for corporate and college exports, including partial/dropped-off attempts. It uses finalized integrity verdicts; disabled checks show Disabled and missing finalized reports show Not available.
- Corporate duration metadata falls back to the served AI configuration's `interview_duration` in seconds, rounded up to minutes, when general configuration duration is absent. A blank start time still uses the existing midnight default; changing that behavior remains open.

Backend revisions: admin-node DEV `a78b31c`, UAT `1582f3a`; corporate-node DEV `f99bf193`, UAT `16e90c5d`. Deployed through auto_deploy.sh to both environments. XLSX regressions cover single/147 candidates, missing scores, empty selection, college, configured ordering and proctoring. Read-only checks against real DEV and UAT assignments generated matching single/bulk 23-column exports with Proctoring Status. No database migration or production deployment.

## Large selected-candidate export transport — DEV/UAT follow-up, 2026-09-11

The Corporate Export Sheet button sends `POST /v2/api/assessments/:id/candidates/export` with `{selectedEmails: string[]}` in JSON. The BFF forwards POST to corporate-node, which checks signed corporate scope and assessment ownership before POSTing to admin-node `/assessment/exportStudentData`. Email selections are not placed in URLs at any hop. Existing GET routes remain compatible; their selections are converted to request bodies upstream. Invalid selection input is rejected rather than silently broadening to all candidates. Binary XLSX content, filename, search and selected-roster intersection are retained.

This follows a reported browser `net::ERR_CONNECTION_CLOSED` for a 148-candidate URL. A server-side signed test GET did succeed (7,602-byte URL), so the exact browser closure was not conclusively reproduced. The new POST path removes the URL/header-size interaction and successfully downloads all 148 candidates over the public UAT BFF with a short-lived scoped test credential: HTTP 200, 110-byte URL, approximately 30 KB XLSX, about 2.5 seconds.

**Correction to the earlier completion claim for extra columns:** the actual UAT map `b0cfc516-1d35-465e-aec6-a591621b09dd` has 143 BDM assignments plus one each for Customer Support, Gen AI, Investment Banking Analyst, Key Accountant Manager, and Testing Manager configurations. Its current export has 75 columns. The configuration-based header fix correctly retains these assigned configurations; it does not repair mixed assignment data. The original extra-column issue therefore remains open for this map. No assignment or score records were altered.

Revisions: admin-node DEV `be8569c`, UAT `ae26c6f`; corporate-node DEV `9f47917d`, UAT `2c21bed6`; corporate-react-v2 DEV `e3cfe76`, UAT `1a65e48`. Six transport regression tests cover 148 selections, binary response/filename, malformed and unauthenticated inputs, legacy GET, and corporate ownership checks. Seven existing export regressions also pass. Deployment uses each environment's auto_deploy.sh; PROD is unchanged.

Live browser verification on UAT also passed: using a five-minute signed corporate-scoped test credential, the real assessment page loaded its full roster, selected all 148 candidates, and downloaded the workbook through Export Sheet. Playwright observed POST with a 110-byte URL, no page errors, and the saved XLSX contained 148 candidate rows, 75 columns, and Proctoring Status. No API mocks were used for this browser check. The 75-column mixed-configuration issue remains separate and open.

## Recruiter audio playback — root cause and fix chain (DEV + UAT, 2026-09-11 to 2026-09-15; PROD pending)

Reported symptom: two PROD candidates' recruiter-side AI Interview audio played only the AI/TTS voice, not the candidate.

**Root cause (browser-side, not storage):** the candidate frontend starts its full-session `MediaRecorder` on the TTS/AI audio graph first and attaches the candidate's microphone to it afterward via a best-effort Web Audio connection. If that attachment fails, or the mixed signal is far quieter than the TTS channel (observed roughly 40 dB gap; candidate segments as low as ‑91 dB vs. AI's ‑21 dB), the merged/full-session recording ends up effectively silent on the candidate side. This is a candidate-side recording-graph defect — the object key and the stored MP3 were both present in S3/PROD; the file itself just lacked audible candidate speech. It is unrelated to reading-detection, which consumes the raw **per-answer** microphone recording directly (`recorderBlob`), not the mixed session file, and was unaffected throughout.

**Fix implemented and deployed to DEV/UAT (admin-node + student-node):**
1. Raw per-answer candidate microphone recordings (already captured for STT/reading-detection) are now durably retained with their object key against the `ai_interview_interactions` row, instead of being discarded after transcription.
2. The full-session mixed recording is still produced and stored as before (unchanged candidate-side capture logic in this pass) — this fix addresses **server-side exposure**, not the browser-side mic-gain root cause, which remains a follow-up.
3. Admin-node's recruiter media endpoint (`Assessment.getAudioVideoProctoring`, used by the admin-react/admin-react-v2 AI Interview audio player) went through three revisions:
   - `fix(ai-interview): expose raw candidate recordings` (admin-node DEV `9c22c7a`/`e06b6f5`/`f6832bf`, UAT `f6832bf`) — first added the per-question raw clips via a `UNION ALL` with the merged `student_answers` recording, ranked so a per-question clip could sort ahead of the merged file.
   - `fix(ai-interview): show merged recording first` (admin-node DEV `5ba1457`, UAT via merge) — reordered results so the merged/full-interview recording is always first and per-question clips follow, since admin-react's "Audio 1 of N" picker was opening a question clip by default and making the merged recording appear unavailable.
   - `fix(ai-interview): keep raw answer audio analysis-only` (admin-node DEV `194fdfb`, UAT merge commit `651229e`, 2026-09-15) — **final state**: the recruiter endpoint now returns **only** the combined recording from `assessment.student_answers`, dropping the `ai_interview_interactions` union entirely. Per-question raw audio stays private to the analysis/reading-detection pipeline and is no longer exposed to admin-react in any order. Decision: recruiters should only ever see the single combined interview recording; per-question clips are for internal use only.
4. No candidate-facing error, warning, or interruption was introduced for any of this — a design constraint carried through the whole chain, since surfacing mic/recording problems mid-interview was explicitly rejected as something that could panic a candidate. Any future validation/fallback work must stay backend-only (log/flag for recruiter ops, never show the candidate an error).

Deployment: all three admin-node revisions above are on `Development` and `UAT` branches, deployed via `auto_deploy.sh` to both DEV and UAT boxes. PROD is unchanged and pending separate approval — the two originally reported PROD interviews (Kushal, Jershini) still have merged-only audio with inaudible candidate segments; their raw per-answer audio exists and was used to confirm reading detection succeeded for both, but is not retroactively backfillable into the new retention path without a PROD deploy + backfill.

**Follow-up not yet built:** the actual browser-side root cause (mic attached after recorder start, no gain balancing, no energy validation) is still open. Recommended fix: attach mic before `MediaRecorder.start()`, add separate `GainNode`s for mic/TTS, and validate mic RMS energy during candidate-answer windows, falling back to per-answer raw audio server-side when the mixed recording is silent — all without any candidate-visible error state.

## AI Interview summary-only Excel release — DEV + UAT, 2026-10-01

Admin-node DEV `f7f1be1`, UAT `e534418`; student-node DEV `4457e009`, UAT `5e12a461`. Both Excel exporters omit per-parameter columns. This covers the backend export paths consumed by Admin, Institute v2 and Corporate v2. No frontend or database migration is required. PROD deployment remains pending.
