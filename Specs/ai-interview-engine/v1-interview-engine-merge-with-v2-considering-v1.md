---
id: "v1-interview-engine-merge-with-v2-considering-v1"
title: "v1 interview engine merge with v2, considering v1 is ahead i believe, read well"
area: "ai interview engine"
stage: "Idea"
design_required: true
bypass_reason: ""
owners: {"pm":"d7f9490f-1c46-48f0-a0df-25ca5de6cf25","design":null,"dev":null,"qa":null}
created_by: "d7f9490f-1c46-48f0-a0df-25ca5de6cf25"
source: null
version: 2
updated_at: "2026-12-18T21:48:15.950Z"
---

# v1 interview engine merge with v2, considering v1 is ahead i believe, read well

## Why

`AI_Interview` (v1) and `AI_Interview_v2` "Complete AI Interview" run on two separate engines — separate fastapi routers (`/ai-interview/*` vs `/ai-interview-v2/*`), separate gateway tasks (`pl/interview-probe`/`pl/interview-must-ask` vs `pl/interview-skeleton`/`pl/interview-slot`/`pl/interview-v2-score`), and separate student-node orchestration. v2 reuses some v1 modules for bank-sourced questions, but several v1 refinements have not been ported: the KB explicitly documents "Slots follow the parameter weights — AI Interview (v1) only... v2 unchanged", and other fixes are inconsistently tagged "v1 / no note" vs "v1 + v2". Every new conversational-engine fix (language-split handling, role-play scenes, recruiter-question planner tiers/twins/drills/probes, listener-based Communication scoring, full recording, verdict bands) currently has to be hand-ported from v1 to v2, or it silently doesn't apply to v2's voice blocks at all. The longer this continues, the more the two engines diverge and the more expensive (and bug-prone) it gets to keep them in sync.

## Outcome

A single shared conversational-interview engine that both `AI_Interview` (v1) and `AI_Interview_v2` voice/conversational blocks call, so a fix or feature lands once and applies to both — with zero change to either type's current live candidate-facing behavior, verdicts, or non-voice row types (choice/coding/custom) during this pass.

## What

1. **Audit** the current fastapi (`routers/ai_interview.py` vs `QuestionGeneration/AIInterviewV2/skeleton.py` + `slot_content.py`) and student-node (`aiInterviewHandler.js`/`aiInterviewPlanner.js` vs the v2 runner) code paths to produce a definitive list of where v1 and v2 behavior diverges — not just the gaps already known from the KB (byWeight slot ordering, opening-note handling), but any others found in code.
2. **Extract** the common conversational-engine logic (question planning/tiers, language-split handling, role-play scenes, recruiter-question planner incl. twins/drills/probes, listener-based Communication & Language scoring, verdict-band derivation, full-recording build) into shared module(s) that both the v1 router/handler and the v2 voice-block runner call, rather than each maintaining its own copy.
3. **Close known gaps** found in the audit so v2's voice blocks get the same engine behavior v1 already has (e.g. weight-proportional slot ordering), without changing v1's existing behavior.
4. **Leave untouched**: v2's non-voice row types (subjective/choice/coding/custom), the Interview Flow planner/skeleton that decides *what kind* of row runs, both types' reports/UI, and both assessment types' existence as distinct, separately floatable products (see open question 1).

## Acceptance criteria

1. **AC-1** Given the code audit is complete, when it is reported, then it lists every point of divergence between v1's `ai_interview.py`/`aiInterviewHandler.js` path and v2's voice-block path for: question planning/tiers, language-split handling, role-play scenes, recruiter-question planner (twins/drills/probes), Communication & Language listener scoring, verdict-band derivation, and full-recording build — not just the gaps already named in the KB.
2. **AC-2** Given a v1 `AI_Interview` interview floated and run before this work, when it is run again after the shared engine ships, then its generated questions, scores, and verdict for a fixed seed/replay are unchanged (regression replay, same approach as prior v1 changes — e.g. the KB's `~/aiq-audit/replay.js` style comparison).
3. **AC-3** Given a v2 `AI_Interview_v2` config whose Interview Flow includes non-voice rows (subjective/choice/coding/custom), when it is run after the shared engine ships, then those rows' content, scoring, and UI are unaffected — only voice/conversational blocks are touched.
4. **AC-4** Given the audit identifies a v1 feature absent from v2's voice blocks (e.g. weight-proportional slot ordering, role-play scenes, recruiter planner probes/twins/drills, listener-based Communication scoring), when that feature is ported into the shared engine, then a v2 voice block exercising the same scenario produces the same behavior v1 already documents for it.
5. **AC-5** Given the shared engine module exists, when a future bug fix or behavior change is made to it, then it is implemented in exactly one place and takes effect in both v1 and v2 runtime behavior — no second, duplicate edit to a parallel v1-only or v2-only copy of the same logic.
6. **AC-6** Given the merge is deployed to an environment, when existing live v1 and v2 interviews on that environment are replayed/sampled, then no scoring or verdict discrepancy is found versus their pre-merge results.

## Out of scope

- Not merging the two assessment **types** on the roster/report/data-model level (`AI_Interview` and `AI_Interview_v2` stay distinct, separately floatable products) unless open question 1 decides otherwise.
- Not touching v2's non-voice row types (subjective, single/multiple choice, coding, custom task) or the Interview Flow skeleton planner that decides row types.
- Not a UI or report redesign — any visual/report differences between v1 and v2 stay as they are unless open question 5 says otherwise.
- Not a PROD rollout plan — both v1 and v2 already carry a long list of DEV/UAT-only, PROD-pending items; this work does not itself promote any of them to PROD.
- Not retiring or sunsetting `AI_Interview` (v1) as a type in this pass.

## Design



## Build notes

**Likely touched (assumed from current file/route layout):**
- `fastapi-ai-engine`: `routers/ai_interview.py` (v1: generate-question, score-turn, score-final, tts, stt, stt-stream), `QuestionGeneration/AIInterviewV2/skeleton.py` + `slot_content.py` (v2: skeleton planner, generate-slots), plus `utils/role_play.py`, `interviewer_guidance.py` — extract shared helpers used by both.
- `student-node`: `app/handlers/aiInterviewHandler.js` (v1 live orchestration), `app/helpers/aiInterviewPlanner.js`, `aiInterviewLanguage.js`, `aiInterviewRolePlay.js`, `aiInterviewFinalTranscript.js` (already partly shared with v2's bank-sourced questions per the KB) — generalize for v2's voice blocks.
- `admin-node`: `AIInterview.js` model/routes (v1), `AIInterviewV2AssignmentService` (v2 float/plan validation) — likely no behavior change, but may need to pass through newly-shared config.
- Gateway task registrations in `~/litellm/policies/tasks.json` if shared logic consolidates onto fewer `pl/interview-*` tasks (per centralized-LLM-routing rule, needs separate validation before release).
- No DB schema change assumed (assumed) — this is a code/engine consolidation, not a data-model change; flag if the audit finds otherwise.

## Rollout



## Open questions

1. What does "merge" mean for the two assessment types going forward — keep `AI_Interview` and `AI_Interview_v2` as separate products that happen to share engine code, or use this as the path to eventually retire v1 once parity is reached?
   - Options: Share engine code only, both types stay | Fully retire v1 after parity, migrate existing v1 data into v2 | Ship shared engine first, decide retirement separately later
2. The known v1-ahead gaps are numerous (weight-proportional slot ordering, role-play scenes, recruiter planner twins/drills/probes, listener-based Communication scoring parity, full recording, verdict-band mechanics). Is this one pass covering all of them, or a prioritized subset?
   - Options: All of them in this pass | Prioritize the highest-impact gap(s) first (e.g. slot ordering + listener scoring), rest later | Let the audit findings decide the order
3. Should already-floated / in-progress `AI_Interview_v2` interviews pick up the merged engine's behavior, or only interviews floated after this ships (matching the "new floats only" pattern used for most prior v2 changes per the KB)?
   - Options: New floats only (consistent with precedent) | Re-float existing open assessments to pick it up | Backward-compatible shim so in-flight sessions also benefit
4. Both v1 and v2 already carry a long backlog of DEV/UAT-only, PROD-pending items. Should this merge work stay DEV-only until proven, go to UAT in parallel, or wait behind clearing the existing PROD-pending backlog?
   - Options: DEV only until feature-complete | DEV + UAT in parallel, same cadence as other recent AI Interview work | Gate on clearing the existing PROD-pending backlog first
5. Is visual/report parity between v1 and v2 in scope for this pass, or purely an engine-level change with no UI/report impact?
   - Options: Engine-only, no UI/report changes | Also unify report/roster presentation differences between v1 and v2 | Decide after the audit shows what actually differs
