# Centralized LLM routing — live on DEV, UAT and PROD

Deployed to DEV and UAT **2026-10-09**; **PROD live 2026-10-09 ~18:41 UTC** (release `release-v1.41-hotfix-4`, Raj K). PROD gateway: ConfigMap `litellm-task-policy` (= `litellm-central/prod/tasks-prod.json`, 41 tasks) mounted as a directory at `/app/policies`, hook ConfigMap `litellm-fallback-hook` = `litellm-central/pl_openai_fallback.py`, mount mirrored into `~/pl-oks-cluster/api-ns/litellm/litellm.yaml`; `corporate-node-v2-prod` key gained the 10 `pl/corporate-*` tasks. Gateway backups: `~/backups/litellm-hotfix4-20261009T184033Z/` on the PROD builder. Checks: `prod_apply_policy.sh` → 41 valid / 7 models registered; `prod_check_routes.sh` → 36 text tasks OK on primary, 0 failures; unknown task 400; legacy model names 200.

**Migrated on PROD:** fast-api `be2b28b` (`pl-fast-api:2026-10-09-18-45-32-release-v1.41-hotfix-4`) and corporate-node-v2 + worker `ef2b53f` (`pl-corporate-api-v2:2026-10-09-18-47-57-release-v1.41-hotfix-4`). **Not migrated on PROD (deferred by Raj K):** pg-vector-api-service and form-data-normalization stay on `release-v1.38-hotfix-1` and still send physical model names (served unchanged); the runbook's form-data-normalization Secret was NOT created. Audio/image/grounding tasks are not yet exercised on PROD.

## Runtime contract

All migrated chat, audio, grounding and image calls send a stable `pl/<task>` name to the environment's LiteLLM gateway using a service virtual key. Services retain prompts, inputs, output validation and an overall request deadline. Gateway policy owns physical model names, provider credentials, reasoning/thinking settings, per-attempt timeouts, retries and fallback chains. SDK retries are disabled in migrated chat clients to avoid multiplying gateway attempts.

`~/litellm/pl_openai_fallback.py` reads `~/litellm/policies/tasks.json` at the start of **every task request**, replacing caller routing settings. It snapshots that request's permitted models and reasoning settings before trying a deployment. An edit affects the next request; an in-flight request keeps its original chain. Unknown tasks return 400; unreadable/invalid policy returns 503. Missing gateway configuration fails explicitly in migrated clients rather than using a provider key directly.

The LiteLLM callback handles Gemini/OpenAI payload differences on **each attempt**, including a fallback: strips Gemini thinking fields; maps OpenAI thinking off to `reasoning_effort: none`; uses `max_completion_tokens`; removes sampling settings incompatible with reasoning; reserves at least 4096 tokens where reasoning needs them; and keeps a strict JSON schema strict for OpenAI when every property is required (adding `additionalProperties: false`), relaxing only schemas that cannot be strict (see `ai-gateway.md`). Service output validation still applies. Gemini 3.8 uses low reasoning rather than the rejected disable setting. Gemini 2.5 Pro retains its native reasoning default.

For AIVidya's shared simulation gateway, an assistant response may arrive as OpenAI-compatible content parts instead of a single string. Since UAT `69ef4c04` (2026-11-30), `_shared/sim/gateway.ts` accepts only `text` / `output_text` parts and ignores reasoning/non-text parts before local JSON/schema validation. A schema-invalid first response is retried with an explicit JSON-repair instruction. This is response transport normalization, not application-level provider routing or fallback; the caller still owns its schema validation and safe prose fallback.

**JSON output must be requested with a schema from the caller.** The gateway forwards a caller's JSON schema to the provider (fast-api: pass a Pydantic `response_schema` to `_gemini_json` / `_gemini_json_background_contents`; the shim sends it as `response_format: json_schema`). It does not inject one. A prompt-only "return JSON" is not enough on thinking models: `pl/reading-audio` (gemini-3.8-flash, low) answered in prose about 10% of the time (40% on hard clips), and `{"type": "json_object"}` did not fix that. On PROD every reading check failed with `Gemini response not JSON` from 10-09 (139 failures in 72h on 10-15). With a schema: 108/108 clips judged on the DEV eval (`~/reading-tune/model_eval.py`). Both reading calls (`Proctoring/reading_judge.ReadingJudgement`, `VerifyReadingResponse`) send a schema on DEV + UAT from 2026-10-15 (fast-api Development `9da1d6b`, UAT `89d7062`); PROD pending. **The caller also validates locally:** when a `response_schema` is given, `_gemini_json` runs `model_validate` on the parsed JSON and returns **502 `Gemini response off-schema`** on mismatch (missing field, wrong type, out-of-range value), because the gateway can loosen a schema and a partial object such as `{"verdict":"spontaneous"}` used to default `p_read` to 0 and clear the answer as human @ 1.0. `VerifyReadingResponse` is binary (`verdict: read|human`, `confidence` 0–1); `ReadingJudgement` bounds `p_read`/`p_prompted` to 0–1 and event times ≥ 0 (DEV `2a784c4`, UAT `136a553`, 2026-10-15; PROD pending). Other `_gemini_json` callers still rely on the prompt, though none fail today.

Audio policies permit only approved Gemini hops. Input audio on a text task is rejected, and any deployment outside the request's policy is rejected. Luna/Mini are text/image-input models and cannot substitute for an audio listener. GoogleSearch grounding and image-generation tasks retain compatible Gemini-only routes. Adding a different provider/model family needs payload and modality/tool compatibility validation; changing a name does not make capabilities interchangeable.

## Decision tasks — Gemini / OpenAI Decisions APIs through the gateway (DEV + UAT 2026-11-13, audio 2026-11-20; PROD pending)

The Decisions APIs (`generativelanguage.googleapis.com/v1beta/decisions`, model `gemini-decision-1`; `api.openai.com/v1/decisions`, model `gpt-6-luna`) return typed yes/no probabilities, not text, and LiteLLM has no route for them. They are served by a **LiteLLM custom provider**, `~/litellm/pl_decisions.py` (`custom_provider_map: pldecision → pl_decisions.decision_handler` in `config.yaml`, mounted read-only at `/app/pl_decisions.py` by `run.sh`). Services keep the normal contract: a `pl/<task>` chat request with the service virtual key.

- **Caller contract:** system message = the yes/no question; user message = evidence (text + `image_url` data URLs or https URLs, and since 2026-11-20 chat `input_audio` parts `{"data": <base64>, "format": webm|ogg|wav|mp3|mpeg|mp4|m4a|aac|flac}`). Answer content = `{"probability": <0..1>, "model": "<answering deployment>"}`. The response's top-level `model` can echo the task alias, so read the deployment from the content. Audio goes to Gemini Decisions as an `audio` block; **OpenAI Decisions takes no audio** (only `input_text`/`input_image`/`input_json`), so the provider refuses audio for it with a 400 and an audio decision task must not list it as a fallback. Other part types → 400. The policy hook (`pl_openai_fallback.py`) allows `input_audio` on `audio` **and** `decision` tasks.
- **Several questions in one call (DEV + UAT + PROD 2026-12-04; PROD via the `litellm-files` ConfigMap in `pl-ai`):** make the system message the JSON `{"questions": {"<name>": "<question>", ...}}` (1-5 names, `[a-z_]`, not `answer`); the answer content is `{"probabilities": {"<name>": p, ...}, "model": "<deployment>"}`. Both Gemini Decisions (named `questions` map) and OpenAI Decisions (`predicate` list) take it; a missing or invalid answer for any name fails the whole call so the router falls back. The evidence is billed once (3 image questions: ~49% fewer tokens). A plain-text system message keeps the single `{"probability"}` contract. Verified on DEV and UAT: normal call → Gemini, `mock_timeout` → OpenAI. UAT backup `~/litellm/pl_decisions.py.bak-20261204T091520Z`.
- **Deployments** (DB-registered, keys copied from the env's `gemini-2.5-flash` / `gpt-6-luna` rows, cost $0.10/1M input, output free): `gemini-decision-1` → `pldecision/gemini-decision-1` with `extra_body.image_resolution: low` (≈450–570 tokens/frame vs ≈1,300 at default, same accuracy on our test); `openai-decision-gpt-6-luna` → `pldecision/openai-decision-gpt-6-luna`.
- **Policy:** modality `"decision"`. `validate_policy` enforces that a decision task uses only `DECISION_MODELS` and no other task uses them. Errors (timeout, provider 4xx/5xx incl. Google's safety block, refusal, missing probability) raise, so the router falls back.
- **Task:** `pl/proctor-phone` — `gemini-decision-1` → `openai-decision-gpt-6-luna`, 15 s per attempt, 0 retries. Caller: none since 2026-12-04 (the phone question moved into the combined `pl/proctor-faces` call); was fastapi `Proctoring/ImageProctoring/phone_decision.py`. Verified on both hosts with fastapi's key: normal call served by Gemini; `mock_timeout` call served by OpenAI. Note: `mock_testing_fallbacks` does **not** force a fallback here; use `mock_timeout: true, timeout: 1`. See `Assessment/proctoring.md` for the accuracy study.
- **Task:** `pl/proctor-faces` (2026-11-20) — same chain and limits as `pl/proctor-phone`. Caller: fastapi `Proctoring/ImageProctoring/face_decision.py` — since 2026-12-04 **one** multi-question call per snapshot (face visible, 2+ real people, phone) plus a looking-down/away question only when the face answer is below 0.2. Verified on DEV and UAT with fastapi's key: normal call → Gemini, `mock_timeout` → OpenAI.
- **Task:** `pl/proctor-reading` (2026-11-20) — `gemini-decision-1` only (no fallback, OpenAI takes no audio), 30 s per attempt, 1 retry. Caller: fastapi `Proctoring/reading_decision.py` — on DEV + UAT since 2026-12-01 the **only** reading model for AI Interview answers (decision-only, `decide_answer`); PROD still uses it as the second check on reading-judge "read" verdicts. The DEV proctoring simulator calls the same task with its own key alias `proctoring-sim` ($5 budget) through `~/jev-proctor` (`/proctoring/jev/decision-reading`). Verified on DEV and UAT with fastapi's key. Backups 2026-11-20: UAT `~/central-llm/backups/proctor-decisions-20261120T072520Z` (files + policy), policy `tasks-20261120T072527Z.json`; DEV policy `tasks-20261120T060804Z.json` / `…T064439Z.json`. UAT recreated the same way as below (tests inside the container, `run.sh` minus the host test line).
- **UAT gateway recreation gotcha:** the UAT host has no `fastapi` Python package, so `run.sh`'s host-side `test_pl_openai_fallback.py` always fails there ("hook unit test failed; not recreating") — independent of this change. On 2026-11-13 the three test files were run **inside** the running `litellm` container (copied to `/tmp/gwt` with the policy), all passed, and the gateway was recreated with `run.sh` minus that one line. Backups: `~/central-llm/backups/proctor-phone-20261113T121921Z` (DEV), `…T123141Z` (UAT); policy backups `tasks-20261113T122240Z.json` (DEV), `tasks-20261113T123325Z.json` (UAT).
- **PROD (v2, `pl-ai` namespace):** `litellm-files` ConfigMap holds `config.yaml`, `pl_decisions.py` (multi-question since 2026-12-04), `pl_openai_fallback.py` and `tasks.json`. DB models `gemini-decision-1` and `openai-decision-gpt-6-luna` (the latter added 2026-12-04; key copied from PROD's `gpt-6-luna` row by decrypting inside the gateway pod with `LITELLM_SALT_KEY=$LITELLM_MASTER_KEY` and registering via `/model/new`, so the key never left the pod). Tasks: `pl/proctor-faces` Gemini → OpenAI (fallback added 2026-12-04, verified with `mock_timeout`), `pl/proctor-reading` Gemini only; `pl/proctor-phone` not registered (unused). Edit the ConfigMap with a backup (`~/pl-v2-setup/backups/litellm-files-*.yaml`) then `rollout restart deploy/litellm`.

- **Release v2.46 (2026-12-25):** PROD tasks 77 → 85: `pl/corp-ats-search`, `pl/corp-answer-facts-design`, `pl/corp-answer-facts-tag`
  (granted to `corporate-node-prod`) and `pl/course-build/-chat/-draft/-quiz/-task` (granted to `lmsv2-node-prod`), same specs as DEV.
  New DB models `gemini-3.1-flash-lite`, `gemini-3.5-flash`. **Gotcha:** `/model/new` stores `api_key: os.environ/GEMINI_API_KEY`
  literally for DB models (401 "API key not valid") — pass the value from inside the pod (`os.environ["GEMINI_API_KEY"]`).
  Normal + `mock_timeout` fallback verified for all 8. Backups `~/pl-v2-setup/backups/litellm-files-20261225T191848Z.yaml`,
  `litellm-keys-models-20261225T191848Z.json`. `pl/tts-azure` and `pl/corp-sheet-form-map` (granted to `corporate-node-prod`) added later the same day (helm rev 7).

## Gemini on Vertex AI (`pl-vertex-india`) — DEV 2026-12-09, UAT 2026-12-11; PROD not moved

All Gemini models except `gemini-decision-1` run on Vertex AI, so usage bills to the Google Cloud project instead of AI Studio. Services did not change: they still send `pl/<task>`.

| Gateway model | Where (UAT) |
|---|---|
| `gemini-3.8-flash`, `gemini-2.5-flash-image` | Vertex, `global` |
| `gemini-3.5-flash`, `gemini-3.5-flash-lite` | Vertex, `asia-south1` |
| `<model>-studio` (all four, UAT only) | AI Studio copy of the same model, used as the backup |
| `gemini-decision-1` | AI Studio; Vertex has no Decisions API. `pl_decisions.py` takes the address from the model's `api_base`, so a later move is one gateway change |

- **Backups:** on UAT a Vertex-first task falls back to the `-studio` copy, then to GPT where the task had a GPT hop. Never make another Vertex model the only backup: Vertex slows down or throttles both together. `pl/proctor-reading` has no backup (unchanged). The hook ignores the `-studio` suffix when it looks up per-model reasoning settings.
- **Retired and preview models removed:** `gemini-2.5-pro`, `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-2.0-flash`, `gemini-3-flash-preview` and Imagen. Old names still sent by a service are redirected with `model_group_alias` (UAT: 2.5-pro → 3.8-flash; 2.5-flash and 3-flash-preview → 3.5-flash; 2.5-flash-lite and 2.0-flash → 3.5-flash-lite). Fallbacks are looked up by the **requested** name, so each alias needs its own `fallbacks` line in `config.yaml`.
- **Known limits:** `gemini-3.8-flash` on Vertex is sometimes slow (a one-word reply has taken 28–50 s); postpaid billing and more capacity must be in place before PROD moves. `gemini-3.8-flash` rejects reasoning `disable`. `gemini-3.5-flash-lite` with plain `json_object` returned broken JSON in 2 of 20 question-set calls (`gemini-3.5-flash` 0 of 20), so callers must send a schema or validate.
- **`pl/lesson-board`:** its schema is refused by Gemini (too complex) and by OpenAI (invalid for strict mode); Aividya shows its plain board instead. Existing bug, not caused by the move.
- **Credential:** `~/litellm/vertex-sa.json` (mode 600, never in git), mounted by `run.sh`.
- **Roll back UAT:** `~/litellm/policy-backups/vertex-uat-20261212/` holds the old config, hooks, policy and model rows.

## Speech and media providers through the gateway — DEV + UAT 2026-12-21; PROD pending

Deepgram, ElevenLabs, Sarvam, Azure Speech, Gemini TTS, Veo and Runway calls from fast-api, the phone-interview worker and lmsv2-node go through the gateway. LiteLLM's built-in speech routes reshape replies to OpenAI's format (they drop Deepgram word confidence and utterances, Azure pronunciation scores) and do not know Sarvam, and LiteLLM (1.89.3, still 1.114.2) cannot register a websocket pass-through from config. So the gateway runs three relays of its own. Each forwards the provider's own request and returns the provider's reply unchanged, so scores cannot drift; the gateway adds the provider key, which callers no longer send.

| Relay | File | Used by | Contract |
|---|---|---|---|
| `pl/<task>` speech tasks (modality `speech`) | `~/litellm/pl_speech.py` (custom provider `plspeech`) | fast-api REST calls | Chat request: system message = JSON `{query, json\|form\|text, headers, path, file}`, user message = `input_audio` (base64). Answer content = `{status, content_type, json}` or `{..., audio: <base64>}`. Usage `prompt_tokens` = audio ms or characters; the deployment's `input_cost_per_token` is the unit price, so spend logs carry the real cost. |
| Live streams | `~/litellm/pl_speech_stream.py` | fast-api AI Interview captions, phone worker, LMS v2 Robo Play | WS `/speech/stream/{deepgram-listen\|sarvam-stt\|elevenlabs-stt}` and WS `/v1/listen` (Deepgram SDKs always use that path). Caller's query forwarded unchanged. Upstream opened before the caller's handshake is accepted, so a provider refusal still fails the caller's connect (403). |
| HTTP provider relay | same file | lmsv2-node (speech, Gemini TTS, video narration, Sarvam translate, Veo, Runway), phone-interview Azure voice | `GET\|POST /provider/<name>/<path>`: one fixed host per name and only listed paths (`RELAYS`); Gemini is limited to `*-tts` models so chat cannot bypass the task policy. Reply streamed back (gzip decoded). Redirects (Veo downloads) are followed **without** the provider key. `POST /speech/stream/azure-tts` streams Azure audio for phone calls. |

- **Auth:** the caller's service virtual key (`Authorization: Bearer`, or `Token` from Deepgram SDKs), checked by LiteLLM as for a chat call to the deployment of the same name (key valid, within budget, allowed that model). LiteLLM's own route check treats unknown routes as admin-only, hence the synthetic check.
- **Provider keys = gateway deployments** registered as `plspeech/<name>`: `deepgram-listen`, `deepgram-speak`, `elevenlabs-stt/tts`, `sarvam-stt/tts/transliterate`, `azure-tts/stt` (fast-api accounts; Azure region in `api_base`) and `lmsv2-elevenlabs` (LMS env key), `lmsv2-elevenlabs-video` (LMS video narration account), `lmsv2-sarvam`, `lmsv2-gemini-tts`, `lmsv2-veo`, `lmsv2-runway` (LMS accounts; billing unchanged). LMS deployments are priced 0: the relay logs each call (`provider_relay`/`speech_stream` lines: key alias, provider, status, seconds, bytes). Live-stream cost is not priced in spend logs; fast-api's `ai_usage` ledger prices it.
- **Tasks:** `pl/stt-deepgram` (300 s), `pl/stt-scribe`, `pl/stt-sarvam`, `pl/stt-azure-pronunciation`, `pl/tts-deepgram`, `pl/tts-elevenlabs`, `pl/tts-sarvam`, `pl/tts-azure`, `pl/transliterate-sarvam`; no fallbacks and no retries (a different provider would change scores). `pl_openai_fallback.py`: speech models serve only speech tasks; speech tasks accept `input_audio`.
- **Callers and switches (off = direct, as before):**
  - fast-api `utils/speech_gateway.py` (`post()` drop-in for `session.post`, `deepgram_transcribe_file()` returns the SDK's `PrerecordedResponse`, `live_target()`, `deepgram_live_client()`), flag `SPEECH_VIA_GATEWAY` in `.env` (DEV `.env`, UAT `.env.uat`). DEV Development `2fdb089` + `ac532a0`; UAT `1bc481b` + `b90c3a6`.
  - Phone worker `~/call-interview` (systemd `call-interview`, not deployed from git; its copy has local changes): `speech_gateway.py`, Deepgram via pipecat `base_url`, DEV also Azure voice and pipecat's ElevenLabs realtime socket (wrapped connect, ponytail). `.env`: `LITELLM_PROXY_URL`, `LITELLM_VIRTUAL_KEY`, `SPEECH_VIA_GATEWAY`.
  - lmsv2-node `app/lib/provider-gateway.js`, flag `PROVIDERS_VIA_GATEWAY` in `~/releases/lmsv2-node/.env.<env>`. A provider host the gateway does not relay is refused when the request carries a credential (generic video providers custom/Wan/Kling/VEED are therefore off); plain signed download links go direct. DEV `d8fdf99`; UAT release branch `uat-providers-gateway-20261221` (`f19b562`, = running `26ca466` + this commit), also on the `UAT` branch as `e9b4565`.
- **Also fixed:** lmsv2 curriculum generation and the uploaded-video check read the gateway address from LLM Settings `litellm` rows, which on DEV pointed at the **UAT** gateway. They now use `LLM_GATEWAY_URL`/`LLM_GATEWAY_KEY` (the row still supplies the video-check task name).
- **Still direct:** Communication pronunciation via the Azure speech SDK (`routers/communication.py`, `fullpara.py`); LMS v2 LLM Settings "test key" buttons (admin-typed keys). Provider keys are still in the services' env/LLM Settings (removal is the next step once stable).
- **Verified (DEV and UAT):** direct vs gateway on the same audio identical for all fast-api calls (Deepgram word timings, utterances, fillers, pauses; Sarvam; Scribe; Azure pronunciation; transliteration; TTS audio), Deepgram confidence differs only by Deepgram's own 4th-decimal jitter; live streams identical text (incl. Hindi) with +10-20 ms; phone-worker Deepgram via relay; LMS v2 deployed code: Deepgram, ElevenLabs, Gemini TTS, Sarvam TTS/translate, narration, Runway, Robo Play live. Wrong/missing key, non-listed paths and Gemini chat models refused.
- **Known:** the LMS `veo` key (DEV and UAT LLM Settings) is invalid (Google 400 even direct): Veo renders fail until a valid key is put on `lmsv2-veo`.
- **Gateway files:** `pl_speech.py`, `pl_speech_stream.py` (+ `test_pl_speech*.py`), `config.yaml` (`custom_provider_map: plspeech`), `run.sh` mounts them. UAT host has no `fastapi` package, so UAT `run.sh` runs the relay test inside the running container. Backups: DEV `policy-backups/speech-20261221T071034Z`, UAT `policy-backups/speech-20261221T171419Z`; policy backups `tasks-20261221T071205Z.json` (DEV), `tasks-20261221T171555Z.json` (UAT).
- **PROD (2026-12-25, Azure TTS only):** helm `litellm` rev 7 (`deploy/values/litellm.yaml`): `pl_speech.py` + `pl_speech_stream.py`
  mounted, `plspeech` provider in config, hook gained only UAT's speech parts. DB deployment `azure-tts` (`plspeech/azure-tts`,
  `api_base: centralindia`, fast-api's PROD Azure Speech key, $15/1M chars), task `pl/tts-azure` granted to `lmsv2-node-prod`
  (Course Builder narration). Verified: MP3 from the gateway and from lmsv2-node with its key. Other speech providers and
  fast-api/phone callers still direct on PROD. **The litellm ConfigMap is helm-managed** — a `kubectl patch` is lost on the next
  helm upgrade, so edit the values file. **Never run heavy queries (`/spend/logs`) inside the gateway pod**: 2 Gi limit, it was
  OOM-killed 2026-12-25 20:33Z (42 s down).
- **PROD (still pending):** the other speech/media relays: add both relay files to the `litellm-files` ConfigMap and the custom provider to the PROD config, register deployments with PROD keys, add tasks and key grants; fast-api via the v2 release workflow with the flag; LMS v2 PROD after its Supabase exit.

## Provider keys kept in the gateway (stored credentials) - DEV + UAT 2026-12-30, PROD 2026-12-30

Every AI provider key belongs in its environment's gateway, including keys no app uses. Unused keys are LiteLLM **credentials** (`GET /credentials`, encrypted): stored with a status, not attached to any model.

- **UAT (13):** names start with `in-use--`, `switched-off--` (OpenAI, DeepSeek, GLM, NVIDIA, Wan, custom video from LMS settings) or `leftover--` (Gemini x2, Groq, OpenAI resume parser, OpenRouter, Chroma). The description has the result of the 2026-12-30 key check.
- **PROD (first 17, 2026-12-30):** helm `litellm` rev 8 (infra `release-v2` `3bfadb0`: stored-key guard, `typesafe` relay, tasks `pl/stt-deepgram`, `pl/stt-scribe`, `pl/tts-deepgram`, `pl/tts-elevenlabs`; 91 tasks). 10 `in-use--*`, 7 `switched-off--*-lms`. Deployments added: `deepgram-listen/-speak`, `elevenlabs-stt/-tts`, `typesafe-jev`, `lmsv2-elevenlabs/-elevenlabs-video/-sarvam/-veo/-runway`. Apps still hold their own copies. Tested through the gateway: Deepgram both ways, Jev, Sarvam, Runway auth. Veo key invalid (Google 400), ElevenLabs keys accepted but account at 0 credits until 2027-01-12.
- **PROD fast-api switched 2026-12-30 (~13:35 UTC):** helm `fast-api` rev 16, `env.SPEECH_VIA_GATEWAY=true` in `deploy/values/fast-api.yaml` (image unchanged, v2.46). Gateway helm rev 9: 2 pods, tasks `pl/stt-sarvam`, `pl/stt-azure-pronunciation`, `pl/tts-sarvam`; deployments `sarvam-stt/-tts`, `azure-stt`, `lmsv2-gemini-tts`; stored keys now 20 (+ fast-api Sarvam, OpenAI, Groq (rejected)). `/ai-interview/tts` and `/stt` tested in English, Hindi, Tamil. Way back: `helm rollback fast-api 15 -n pl-ai`.
- **Not switched on PROD:** LMS v2 (branch `feat/prod-lmsv2-via-gateway-20261230`; key grants done; its own provider rows not confirmed against the gateway's keys), phone interviews (code `feat/phone-gateway-prod-20261230` on the live on-call version, compose branch `feat/prod-phone-via-gateway-20261230`, key `call-interview-prod` in `config/call-interview/gateway.env` on pl-v2-app), LMS v1 (no gateway code for speech/video).
- A ConfigMap change through helm does not restart the PROD pod: run `rollout restart deploy/litellm` after `helm upgrade`. Way back: `helm rollback litellm 7 -n pl-ai` + restart (rev 7 copy in `/home/oli-shell/gw-backup-20261230` on `pl-v2-app`).
- **DEV (2):** `gemini-oli`, `openai-resume-parser`, in `config.yaml` `credential_list` (DEV has `store_model_in_db: false`), values in `gateway.env`.
- **Guard:** `pl_openai_fallback.py` refuses (403) a request that names a `litellm_credential_name`; without it an unrestricted app key could use a stored key.
- **TypeSafe (Jev):** relay `/provider/typesafe/v1/systemone`, deployment `typesafe-jev`; the UAT phone worker's `jev.py` uses it when `SPEECH_VIA_GATEWAY` is on (about 35 ms slower).
- **Eduspeak (`eduspeak-india-node`, UAT):** task `pl/eduspeak-questions`, own gateway key; the OpenAI SDK reads `OPENAI_BASE_URL`, so only env changed. Its old OpenAI key was already rejected (401), so questions had been coming from the stored bank. `mandate-node` has the same key in env but its code makes no OpenAI call.

## Changing a model without restarting services or LiteLLM

Policy directory is bind-mounted read-only at `/app/policies`, so an atomic host file replacement is visible immediately. Copy the environment's active policy, edit the chosen task, and validate before applying:

```bash
cd ~/litellm
cp policies/tasks.json tasks-candidate.json
# Edit tasks-candidate.json: primary, fallbacks, reasoning, timeout, retries.
python3 apply_policy.py tasks-candidate.json
python3 apply_policy.py tasks-candidate.json --apply
```

The helper checks policy structure and registered models using the running hook, saves `policy-backups/tasks-<UTC timestamp>.json`, then atomically activates the candidate. Registration alone is not a health/quality test: verify an actual call and forced fallback and inspect `x-litellm-model-group` / `x-litellm-model-api-base`. The response body's model can echo the requested alias. Roll back a policy with `python3 apply_policy.py policy-backups/<backup>.json --apply`.

Registered DB-managed model credentials can be changed through LiteLLM's model administration. The JSON task policy is the task-routing source of truth; changing the gateway's legacy per-model fallback list does not change migrated task chains. Virtual-key access to a newly added task must be granted before release. Some legacy keys are unrestricted; existing restrictions were extended only with their own aliases rather than replaced by unrestricted keys.

A policy edit requires **no restart**. A hook-code change requires a gateway restart; a new caller/task name requires service code deployment once. Recreate the gateway via `~/auto_deploy.sh litellm` (dispatches to `~/litellm/run.sh`), which mounts config, hook and policy directory and runs unit checks. Keep `litellm.env` private, mode 600. This rollout preserved LiteLLM **1.89.3**, exact image `sha256:e050b8661eb452f6170bb19332800b64e33b15c8edc7acd2851278eb340a4b27`, instead of pulling a moving tag. A gateway recreation on these single-instance hosts briefly interrupts its endpoint.

## Mandatory rule for every new service

The canonical rule is in `/home/ubuntu/CLAUDE.md` on DEV and UAT, under **Centralized LLM routing — mandatory**. Repository AGENTS.md files reference that single source. Every new service and new LLM call must:

1. Use the environment's gateway and service virtual key; never put physical models, provider keys, reasoning, fallback logic or a direct-provider escape path in application code.
2. Register or reuse a stable `pl/<task>` policy; give its service key access and include service/task attribution.
3. Check capability, tool, payload and scoring compatibility for every hop. Verify a normal call and forced fallback before releasing the caller.
4. Fail explicitly when the gateway/task is missing; retain prompts and output validation in the service.

Existing embeddings retain their model and vector space until a separately validated migration. Speech and media providers go through the gateway's own relays (see *Speech and media providers through the gateway*); only the Azure speech-SDK pronunciation scoring stays direct. This is not authorization to deploy to PROD.

## Deployed callers

| Caller | DEV | UAT | Tasks / notes |
|---|---|---|---|
| fastapi-ai-engine | `3d7f6fd` | `a4a715a` | Assessment generation/scoring, interview, reading audio/gaze, role transcription, resume match, CV/JD, image generation. Removed per-request interview routing/reasoning overrides. Usage ledger records upstream model header. |
| form-data-normalization | `0fff520` | `21d0646` | normalization, entity-match, column-map. Existing APIs and UAT worker/cron updated; export-only worker unchanged. |
| pg-vector-api-service | `f179182` | `557b0c5` | entity-disambiguation, pincode-resolution, query-rewrite. Existing embeddings unchanged. |
| corporate-node-v2 | `efe4f05` | `8599226` | screening/guidance/probe/stage/diagnosis/JD/settings/workflow/web-search; actual upstream model attribution. |
| admin-react-v2 server routes | `6c080e1` | Feature absent on current UAT branch | assistant-guide / assistant-chat for existing DEV Ask Oli/Jev. UAT was not given a new assistant feature. |
| aividya (eduspeak-india) | — (aividya DEV is hosted Supabase) | **Live on UAT** (chat simulations, Robo Teacher, Doubt Desk) | `pl/sim-persona` (gemini-3-flash-preview, thinking off → gpt-5.4-mini, 12 s), `pl/sim-judge` (gemini-3.8-flash low → gpt-6-luna, 60 s), `pl/sim-generate` (gemini-3.8-flash medium → gpt-6-luna low, 120 s), `pl/robo-teacher` (gemini-2.5-flash, thinking off → gemini-3-flash-preview → gpt-5.4-mini, 20 s; primary changed 2026-11-12 to match Banking Robo Play), `pl/robo-quiz` (gemini-3.8-flash medium → gpt-6-luna low, 90 s), `pl/doubt-answer` (gemini-3-flash-preview, thinking off → gpt-5.4-mini, 30 s; added 2026-11-12, caller `doubt-desk` edge function), `pl/robo-stt` (gemini-2.5-flash, thinking off → gemini-3.8-flash low, 20 s, **audio**; added 2026-11-12, caller `robo-speech`), `pl/report-remarks` (gemini-3-flash-preview, thinking off → gpt-5.4-mini, 35 s; added 2026-11-13, caller `school-ai` draft_remarks), `pl/homework-mark` (gemini-2.5-flash, thinking off → gpt-5.4-mini, 25 s, text task with image input; added 2026-11-13, caller `school-ai` suggest_homework_mark), `pl/school-curriculum-extract` (gemini-2.5-flash, thinking off → gpt-6-luna, 45 s, PDF file parts; added 2026-11-16, caller `school-curriculum-agent`), `pl/school-curriculum-verify` (gpt-5.4-mini → gemini-2.5-flash, 40 s; independent check of the extract; added 2026-11-16); all 0 retries. **UAT** key alias `aividya-app` (`~/litellm/aividya_app_vkey.txt` on the UAT host), restricted to these eleven tasks (school-curriculum tasks granted 2026-11-16, policy backup `policy-backups/tasks-20261116T183537Z.json`); the two 2026-11-13 tasks verified with a normal call and a forced fallback (`mock_timeout` → gpt-5.4-mini), policy backup `policy-backups/tasks-20261113T180505Z.json`. Each verified with a normal call and a forced fallback (`mock_timeout` → OpenAI). Latest policy backup: `policy-backups/tasks-20261112T173809Z.json`. `tasks-uat.json` refreshed from the live UAT policy 2026-11-12 (63 tasks). Note: the legacy `ai-doubt-bot` function calls OpenAI directly and has no frontend caller; do not reuse it. |
| banking-app (bankingjobreadiness edge functions) | — (no DEV) | UAT `02abb762` (2026-11-04) / PROD `b7eefe24` (2026-11-02) | `pl/banking-video-check` (UAT, gemini-2.5-flash → gemini-3.8-flash, 120 s, modality audio to keep the chain Gemini-only; PROD pending) · `pl/sim-persona-turn` (gpt-5.4-mini → gpt-6-luna, reasoning none, 12 s, 0 retries on UAT and PROD from 2026-11-22) serves the Robo persona's spoken reply via the `simulation-turn` LLM Settings row (inherits `simulation` where unconfigured; Gemini direct `gemini-2.5-flash` as the provider-level fallback row) — verified on both gateways on 2026-11-22: normal calls served by gpt-5.4-mini and forced fallback by gpt-6-luna; `pl/banking-topic-content` (gemini-3-flash-preview low → gemini-3.8-flash medium, 60 s) used by `ai-content`; `pl/banking-curriculum` (gemini-2.5-flash, reasoning off → gpt-6-luna, 120 s, 0 retries) used by `generate-trainer-curriculum` via `_shared/curriculum-generation-gateway.ts`; **`pl/college-assignment-writing`** (gemini-3.8-flash low → gpt-6-luna, 45 s, 0 retries) is registered on UAT and PROD for the institute-only assignment AI-writing signal. **`pl/college-curriculum`** (gemini-2.5-flash reasoning disabled → gpt-6-luna, 120 s, 0 retries; PDF file parts on the primary) is registered on UAT and PROD (2026-11-16) for the college curriculum agent; normal and forced-fallback calls verified on both. From 2026-12-07 the agent uses its **own key** `college-curriculum-agent` (UAT + PROD, models `pl/college-curriculum` + **`pl/college-curriculum-scan`**: gemini-2.5-flash → gemini-3.8-flash, 120 s, Gemini-only so scanned-PDF requests keep a PDF-capable fallback) via its own `llm_provider_configs` row — see `banking-college-curriculum-agent.md`. **UAT** key alias `banking-app` (`~/litellm/banking_app_vkey.txt` on the UAT host), model-restricted: gemini-2.5-flash, gemini-2.5-flash-lite, gemini-3-flash-preview, `pl/banking-curriculum`, `pl/banking-topic-content`, `pl/sim-persona-turn`, `pl/banking-video-check`, `pl/college-assignment-writing`; normal and `mock_timeout` forced-fallback calls returned 200 on 2026-11-14. **PROD** key alias `banking-app-prod` (created 2026-11-02; `~/pl-oks-cluster/api-ns/litellm/banking_app_prod_vkey.txt` on the PROD builder), model-restricted to the existing six entries plus `pl/college-assignment-writing`; normal and forced-fallback calls returned 200 on 2026-11-14. **Banking PROD used the UAT gateway until 2026-11-02** (`ai-content`, `bulk-export-worker`, `simulation` rows all pointed at `uat.pluginlive.com/ai-gateway`); all four litellm rows now point at `https://ai-gateway.prod.pluginlive.com/ai-gateway/v1` with the PROD key — the public ingress is reachable from the banking VM (200 in ~80 ms). `bulk-export-worker` still names physical `gemini-2.5-flash`; UAT and PROD `simulation` now name `pl/banking-simulation` (2026-11-22 repairs below). |
| standalone Llama-JD-Parser | Source pushed | Source pushed | Shim uses pl/jd-parse; no running standalone parser was found, so none was started. Current live CV/JD parsing is inside fastapi. |

Subsequent instruction-reference commits are also pushed to Development/UAT. Admin-node's stored `aiModel` value is display metadata, not a gateway request. Old physical-model env fields can remain for historical compatibility, but migrated task callsites no longer use them for routing.

## Active task policies (41)

All policies below use **0 retries**. Timeout is per attempt, not total end-to-end time. Most mappings are shared between DEV and UAT. UAT's existing must-ask deployment differs because flash-lite was not registered there.

| Task | Primary | Fallbacks in order | Reasoning by model | Timeout (s) | Capability |
|---|---|---|---|---:|---|
| `pl/interview-probe` | `gemini-3-flash-preview` | `gpt-5.4-mini` | gemini-3-flash-preview: disable; gpt-5.4-mini: none | 6 | text |
| `pl/interview-must-ask` | `gemini-3.1-flash-lite` | `gpt-6-luna` | gemini-3.1-flash-lite: disable; gpt-6-luna: none | 4 | text |
| `pl/interview-final-score` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: low | 120 | text |
| `pl/interview-turn-score` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 30 | text |
| `pl/interview-setup` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/interview-romanize` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 12 | text |
| `pl/interview-phone` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 12 | text |
| `pl/interview-repeat-check` | `gemini-3-flash-preview` | `gpt-5.4-mini` | gemini-3-flash-preview: disable; gpt-5.4-mini: none | 6 | text |
| `pl/interview-listener` | `gemini-2.5-pro` | `gemini-3.8-flash` → `gemini-2.5-flash` | gemini-2.5-pro: native default; gemini-3.8-flash: low; gemini-2.5-flash: disable | 120 | audio |
| `pl/reading-audio` | `gemini-3.8-flash` | `gemini-2.5-flash` | gemini-3.8-flash: low; gemini-2.5-flash: disable | 60 | audio |
| `pl/reading-gaze` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 30 | text |
| `pl/aptitude-generation` | `gemini-3.8-flash` | `gpt-5.4-mini` | gemini-3.8-flash: low; gpt-5.4-mini: low | 120 | text |
| `pl/communication-generation` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/hinglish-generation` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/role-generation` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 120 | text |
| `pl/communication-score` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/role-score` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/resume-match` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/cv-parse` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 120 | text |
| `pl/jd-parse` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 120 | text |
| `pl/normalization` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 120 | text |
| `pl/entity-match` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/column-map` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 120 | text |
| `pl/entity-disambiguation` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/pincode-resolution` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/query-rewrite` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-screening` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-guidance` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-probe` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-stage-decision` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-diagnosis` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-jd-generation` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-jd-parse` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-assessment-settings` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/corporate-workflow` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/assistant-guide` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: none | 60 | text |
| `pl/assistant-chat` | `gemini-3.8-flash` | `gpt-6-luna` | gemini-3.8-flash: low; gpt-6-luna: low | 60 | text |
| `pl/corporate-web-search` | `gemini-3.8-flash` | `gemini-2.5-flash` | gemini-3.8-flash: low; gemini-2.5-flash: disable | 60 | grounding |
| `pl/assessment-image` | `gemini-2.5-flash-image` | None | native default | 120 | image |
| `pl/role-transcription` | `gemini-3.8-flash` | `gemini-2.5-flash` | gemini-3.8-flash: low; gemini-2.5-flash: disable | 60 | audio |
| `pl/aptitude-validation` | `gpt-5.4-mini` | `gpt-6-luna` → `gemini-3.8-flash` | gpt-5.4-mini: low; gpt-6-luna: low; gemini-3.8-flash: low | 120 | text |

**Preview model retired 2026-10-09 (DEV+UAT):** `gemini-3-flash-preview` was replaced by `gemini-3.8-flash` everywhere **except the live interview tasks** (`pl/interview-probe`, `pl/interview-repeat-check`, UAT `pl/interview-must-ask`). Reason: 3.8 rejects thinking-off (`minimal`/`disable` fail and fall back), and with `low` it takes 6.5–8 s per call, which exceeds the 6 s live-turn cap, so every live call would time out and hit `gpt-5.4-mini` 6 s late. Moving those tasks to 3.8 also requires raising their timeout, which is a product decision.

**UAT override:** `pl/interview-must-ask`: `gemini-3-flash-preview` → `gpt-5.4-mini`; reasoning disable → none; 6 seconds per attempt. DEV uses flash-lite → Luna, 4 seconds. Do not copy DEV policy wholesale over UAT without checking registrations and intended differences.

Aptitude validation now uses `gpt-5.4-mini` with low reasoning → Luna low → Gemini 3 Flash. The old DEV `gpt-5-mini` registration failed authentication; leaving it as primary would have hidden an avoidable failed attempt.

## PROD rollout runbook

Prepared and checked 2026-10-09 against the live cluster (read-only). Every step below was dry-run except the cluster writes themselves. Files are in [litellm-central/prod/](litellm-central/prod/). Run everything on the PROD builder `ssh ubuntu@140.245.25.134` with `export PATH=$HOME/bin:$PATH` first (without it `kubectl` fails with `executable oci not found`).

### What PROD has today (2026-10-09)

| Item | PROD state | Needed |
|---|---|---|
| LiteLLM | `deploy/litellm` in ns `api`, 1 replica, **v1.90.1** (DEV/UAT 1.89.3), image `litellm@sha256:4d7ced46…`. RollingUpdate 25%/25% → with 1 replica a new pod is ready before the old one stops, so a rollout has no gap. | — |
| Hook | ConfigMap `litellm-fallback-hook`, mounted by **subPath** at `/app/pl_openai_fallback.py` — the pre-central 10-07 version (no task routing). | Replace with `litellm-central/pl_openai_fallback.py`. subPath ⇒ needs a pod rollout. |
| Task policy | none | New ConfigMap `litellm-task-policy`, mounted as a **directory** at `/app/policies` (never subPath — subPath freezes the file at pod start). |
| Models | `gemini-2.0-flash, 2.5-flash, 2.5-flash-image, 2.5-flash-lite, 2.5-pro, 3-flash-preview, 3.8-flash, gpt-5-mini, gpt-5.4-mini, gpt-6-luna` | All 7 used by the PROD policy are registered. **`gemini-3.1-flash-lite` is not**, so PROD uses the UAT must-ask mapping (preview → gpt-5.4-mini, 6 s). |
| Keys | `fastapi-ai-engine` (unrestricted) is also used by `pg-vector-api-service`, `jdparser`, `resume-parser`. `form-data-normalization` (unrestricted). `corporate-node-v2-prod` **restricted to physical Gemini names**. | Add the 10 `pl/corporate-*` tasks to the corp key (it would 401 on task names). Own keys for pg-vector/parsers are a later attribution clean-up, not a blocker. |
| Service gateway env | fast-api `fast-api-config` `.env` and corp-v2 `corp-v2-api-config` `.env`: `LITELLM_PROXY_URL=http://litellm/v1` + key ✔. pg-vector: deployment env ✔. form-data-normalization ×3: only via baked `/app/.env` + `load_dotenv()`. | Expose the fdn vars as real env too (Secret `form-data-normalization-llm`) — the migrated client fails closed when they are missing from `os.environ`. |
| Images (rollback targets) | fast-api `pl-fast-api:2026-10-09-16-16-38-release-v1.41-hotfix-3-oncall`; corporate-node-v2 (+worker) `pl-corporate-api-v2:2026-09-16-08-21-14-release-v1.40-hotfix-1`; form-data-normalization ×3 `form-data-normalization:2026-09-04-05-31-54-release-v1.38-hotfix-1`; pg-vector `pg-vector-api-service:2026-09-04-08-48-52-release-v1.38-hotfix-1` (all under `bom.ocir.io/bmv2bqg5gpcd/`). Re-read them at rollout time. | — |
| Running code | Verified pod files == branch heads: fast-api `release-v1.41-hotfix-3-oncall`, corp-v2 `release-v1.40-hotfix-1`, fdn `release-v1.38-hotfix-1`, pg-vector `release-v1.38-hotfix-1`. | Cherry-pick plan below. |

**Verified on PROD's exact image (v1.90.1)**, in a scratch container on the builder (not the cluster): hook unit tests + OpenAI conversion tests pass; the PROD policy validates (41 tasks); a `pl/` request ignores caller `timeout`/`fallbacks`/`reasoning_effort`; a forced primary failure falls back; unknown task → 400; a policy edit and a **ConfigMap-style `..data` symlink swap** both take effect on the next request with no restart.

### Service code to ship (cherry-pick the **UAT** commits, not the Development ones)

Cut a new release branch from **whatever PROD runs at rollout time** (fast-api moves often — re-check `kubectl -n api get deploy fast-api -o wide`), then `git cherry-pick -x`:

| Repo | Base on 2026-10-09 | Commits, in order | Dry-run |
|---|---|---|---|
| fastapi-ai-engine | `release-v1.41-hotfix-3-oncall` | `8d96dc1 1018c09 0eee665 a4a715a` | clean |
| corporate-node-v2 | `release-v1.40-hotfix-1` | `0a9ce64 8599226 269ffaa` | clean |
| pg-vector-api-service | `release-v1.38-hotfix-1` | `5d50d0c 557b0c5 63bf2ef` (`5d50d0c` = gateway module tagging, a prerequisite) | clean; does **not** pull the unreleased role-cluster commits |
| form-data-normalization | `release-v1.38-hotfix-1` | `21d0646 eaf3463` | conflict, resolved: `git rm services/column_mapper.py` (bulk-upload file not on PROD) and take **theirs** for `services/gemini_client.py`. Then compiles and `python -m unittest tests.test_llm_transport_routing` passes (3/3). |

admin-react-v2 (Ask Oli) and the standalone Llama-JD-Parser are **not** in scope: Ask Oli is not on PROD, and PROD's `jdparser`/`resume-parser` deployments are legacy (live CV/JD parsing is inside fastapi). Leave them unchanged.

Known gap carried to PROD: corp-v2 `src/lib/pdfVision.ts` still sends `env.JD_PARSER_MODEL` (`gemini-2.5-flash`), so it bypasses task policy. That's why the corp key keeps its physical names. Fix in code later (`pl/corporate-jd-parse`).

### Steps

0. **Preconditions.** Explicit PROD go-ahead. **Gemini quota on the PROD key:** on 2026-10-09 Google 429'd PROD `3-flash-preview`, `2.5-flash` and `2.5-pro`. After cutover `gemini-3.8-flash` becomes primary for ~30 tasks (~3,000 calls/day), so confirm its quota/billing first. Otherwise traffic silently runs on OpenAI: it works, but costs more and final scoring takes ~17 s on Luna. Do not run alongside another PROD release.
1. **Stage files** on the builder in `~/pl-oks-cluster/api-ns/litellm/`: `pl_openai_fallback.py`, `prod/*.sh`, `prod/litellm-deployment-patch.yaml`, `prod/tasks-prod.json` (from this KB).
2. **Gateway** — backward compatible: legacy model-name requests behave exactly as today; only `pl/*` requests read the policy.
   ```bash
   cd ~/pl-oks-cluster/api-ns/litellm
   kubectl -n api create configmap litellm-task-policy --from-file=tasks.json=tasks-prod.json --dry-run=client -o yaml | kubectl apply -f -
   cp litellm-fallback-hook-configmap.yaml litellm-fallback-hook-configmap.yaml.bak-$(date -u +%Y%m%dT%H%M%SZ)   # 10-07 hook = rollback
   kubectl -n api create configmap litellm-fallback-hook --from-file=pl_openai_fallback.py --dry-run=client -o yaml > litellm-fallback-hook-configmap.yaml
   kubectl apply -f litellm-fallback-hook-configmap.yaml
   kubectl -n api patch deploy litellm --type strategic --patch-file litellm-deployment-patch.yaml   # triggers the rollout that loads the new hook
   kubectl -n api rollout status deploy/litellm --timeout=5m
   ```
   Mirror the volume + mount into `litellm.yaml` — the next `kubectl apply -f litellm.yaml` would otherwise drop it, and every task would return 503.
3. **Gateway checks:** `./prod_apply_policy.sh tasks-prod.json` (validate only) → `valid tasks: 41`, `all 7 models registered`. Then `./prod_check_routes.sh` → no `FAIL`; `FALL` means the fallback answered (e.g. Google quota). Confirm legacy traffic still flows: `kubectl -n api logs deploy/fast-api --since=10m | grep -ci error`, and that spend logs keep growing.
4. **Keys:** `./prod_service_keys.sh` (adds `pl/corporate-*` to the corp key; creates Secret `form-data-normalization-llm` from the builder env file). It prints no secrets.
5. **Build** each release branch with its usual builder script, pointed at the new branch: fast-api `~/autodeploy.sh fast-api <branch>`; corp-v2 a copy of `~/build-corp-v2-140hf1.sh` (api only); fdn a copy of `~/fdn_deploy_v138hf1.sh` (keep its ABORT guards; all three deployments get the **same** image); pg-vector a copy of `~/pgvector_deploy_v138hf1.sh`.
6. **Deploy order:** pg-vector → form-data-normalization → corporate-node-v2 (+`-worker`) → fast-api last (live interviews). For fdn, attach the env before or with the image:
   `for d in form-data-normalization form-data-normalization-worker form-data-normalization-cron; do kubectl -n api set env deploy/$d --from=secret/form-data-normalization-llm; done`
7. **Verify each service on PROD:** in `LiteLLM_SpendLogs` (`kubectl -n api exec -i deploy/litellm-postgres -- psql -U litellm -d litellm`), new rows should have `pl/<task>` requests served by the policy primary or fallback. fast-api: an AI Interview must-ask + score-turn call returns 200 and probes take ≤6 s; a real aptitude/communication score completes. corp-v2: `/v2/health` plus one screening. fdn: one normalization job is processed by the worker. pg-vector: one query-rewrite search.
8. **Audio/image/grounding:** the listener, reading audio, role transcription, image generation and web search are Gemini-only. Verify through the real endpoints once quota allows. They cannot fall back to OpenAI.
9. **Run the PROD sanity suite** (the only Jev run allowed on PROD): `~/jev-qa/bin/start.sh sanity --env prod`.
10. **Update this KB:** flip the header to "PROD live", record the PROD commits/images, and copy the live policy back to `litellm-central/prod/tasks-prod.json`.

**2026-10-16 (release-v1.42 prep, Raj K):** PROD policy 41 → **44 tasks**: added the AI_Interview_v2 tasks `pl/interview-skeleton` (120 s), `pl/interview-slot` (120 s) and `pl/interview-v2-score` (60 s), each gemini-3.8-flash (low) → gpt-6-luna, copied from UAT. Applied with `prod_apply_policy.sh` (backup `policy-backups/tasks-20261016T151603Z.json`). Verified from the fast-api pod with its own key (unrestricted, no key change): normal calls served by gemini-3.8-flash, `mock_timeout` calls by gpt-6-luna, all 200.

**2026-11-19 — Roles v2 corp-node on PROD (Kushal's go):** the release-v1.43 corporate-node image calls `pl/corp-*` tasks, but PROD had neither the tasks nor gateway env, so JD generation, JD parse and the apply link's CV parse/autofill all failed ("AI gateway is not configured"). Fixed without a code change:
- Policy 46 → **52 tasks**: added `pl/corp-apply-autofill`, `-assessment-paper`, `-interview-guidance`, `-resume-contact`, `-stage-prefill`, `-workflow-design`, copied from UAT (gemini-3.8-flash low → gpt-6-luna; 60 s, paper 120 s, workflow 90 s). Backup `policy-backups/tasks-20261119T051148Z.json`; copy in `litellm-central/prod/tasks-prod.json`.
- New key alias **`corporate-node-prod`**, restricted to those 6 + `pl/corporate-jd-generation` + `pl/corporate-jd-parse`.
- ConfigMap `corp-api-config` (`/app/.env` of deploy `corporate-node`) gained `LITELLM_PROXY_URL=http://litellm/v1`, `LITELLM_VIRTUAL_KEY`, `OCI_*` (private bucket `pl-prod-assessment`, same as student-node/corp-v2) and `CORPORATE_V2_APPLY_BASE_URL=https://corporate.pluginlive.com/v2/apply`; also appended to the builder's `~/repositories/envs/api/corporate-node.env`. Backups in `~/pl-oks-cluster/api-ns/corp-config-backups/*-20261119T051326Z`. Deploy restarted.
- Verified in PROD: the app's `chatJson` for jd-generation / resume-contact / apply-autofill OK; all 8 tasks OK normally and fall back to gpt-6-luna under `mock_timeout`; OCI bucket reachable from the pod.
- **Still missing on PROD corp-node:** `NORMALIZATION_API_URL` / `NORMALIZATION_API_KEY` (Roles v2 bulk candidate upload returns 503). The ConfigMap has drifted from the builder env file (AWS_*, CLOUDFRONT_URL, ELASTIC_SERVICE_API_KEY, LOGIN_TOKEN_EXPIRES_IN, PIL_WEBSITE_URL, PORT differ; AI_MATCH_*/REDIS_URL only in the ConfigMap): the ConfigMap is the live truth — never regenerate it from the file.

**2026-11-19 (later) — Roles v2 evaluation engine ON for PROD corp-node:** `corp-api-config` gained `ROLES_V2_ENGINE_ENABLED=true` and `ROLES_V2_INTERNAL_TOKEN` (= `std-api-config` `CORPORATE_ATS_TOKEN`). Without the flag, Resume Screening never ran. **Do NOT set `QUEUE_ENV` on PROD corp-node:** it renames the AI match queue `cv-jd-match-default` (which `corporate-node-ai-match-worker` and other producers use) to `cv-jd-match-<env>`. It was set for ~10 min on 11-19 and stranded 3 jobs on `cv-jd-match-prod`; they were re-queued with `triggerAiMatchForCandidates` and removed. With it unset, the engine queue is `corp-roles-eval-dev` on PROD (harmless name, PROD Redis). Still open: student-node `CORPORATE_ATS_URL=http://corporate-node-v2` (should point at `corporate-node` for assessment-scored hooks; needs a student-node restart), `APPLIED_SNAPSHOT_READS` (needs the PROD backfill), `NORMALIZATION_*` (needs a form-data-normalization release with `corporate_bulk`).

### Changing a model on PROD afterwards (no restart)

Edit a copy of `~/pl-oks-cluster/api-ns/litellm/tasks.json`, then run `./prod_apply_policy.sh <copy>` (validate) and `./prod_apply_policy.sh <copy> --apply`. It backs up the live policy to `policy-backups/`, applies the ConfigMap and waits until the pod sees it (kubelet sync is about 1–2 min, not instant like DEV/UAT). Rollback: run it with the backup file.

### Rollback

- **Service:** `kubectl -n api set image deploy/<d> <container>=<previous image>`. Previous tags are in the Images row above; re-check with `kubectl rollout history`. Old code sends physical model names, which the gateway still serves.
- **Gateway:** re-apply the 10-07 hook (`litellm-fallback-hook-configmap.yaml.bak-<ts>` from step 2) and `kubectl -n api rollout undo deploy/litellm`. Only do this **after** services are rolled back: task names would return 400 with the old hook.

## DEV/UAT deployment and rollback (2026-10-09)

This initial migration redeployed services once. Python routing files were built into immutable overlays on the **exact currently running dependency image**, compiled before stopping the previous container, then deployed through the `auto_deploy.sh` central-release dispatch. Containers retained their environment, mounts, ports and networks; API, normalization workers/cron and vector search were checked. Corp and DEV admin used isolated source releases with existing dependencies. No dependency upgrades were introduced. Corp health endpoint is `/v2/health`; an initial wrong `/health` check triggered rollback and was corrected before successful deployment.

`CENTRAL_LLM_RELEASE=1 ~/auto_deploy.sh <service> Development|UAT` uses `/home/ubuntu/scripts/deploy-central-llm.py`. **This is a limited migration helper, not the general deployment default**: Python overlays include the production `.py` files (added/modified/renamed) changed since the revision the running image was built from (its `pluginlive.central-llm.revision` label, or explicit `CENTRAL_LLM_BASE`). An unknown base or a base that is not an ancestor of the target fails explicitly. **Before 2026-10-12 it always used only the target commit's files**, so a push of several commits shipped the last commit only: a UAT fastapi deploy then failed its health check on a missing new module and rolled itself back. For fast-api it also imports `main` inside the new image before swapping containers. On UAT, the 2026-10-30 attempt-integrity deployment extended copying to `Proctoring/models/` assets (Silero `.jit` and license); only Python files are compiled. Verify model loading separately because app import does not load it. Labels and checkouts can lag after overlays, so confirm actual image file hashes. Use only when dependencies are identical. It cannot deploy dependency changes or reconstruct a complete service from arbitrary history. Normal future service changes use the established complete build workflow.

Rollback images are tagged `central-llm-rollback/<container>:<UTC timestamp>`. Release artifacts under `~/releases/<repo>/<env>-<revision>-<timestamp>/` record original container inspection, private env file, overlay and deployed revision. The helper rolls back on startup-health failure. Corp uses a systemd `zz-central-llm.conf` pointing to an isolated release and restores the prior override on health failure. Initial gateway backups are in `~/central-llm/backups/` (DEV) and host-local release artifacts on UAT. Never commit env files, provider credentials, virtual keys or raw container inspection to the KB.

Single-instance DEV/UAT containers/services were restarted for the initial migration, so **zero downtime is not claimed**. Future policy changes do not restart them. PROD was not rolled out.

**Trap: corp-v2 on DEV and UAT is pinned to the migration snapshot.** `/etc/systemd/system/corporate-node-v2.service.d/zz-central-llm.conf` points `ExecStart` at `~/releases/corporate-node-v2/{DEV-efe4f051a043,UAT-859922694937}-20261009T07…/dist/index.js`. A normal deploy (pull + build in `~/api/corporate-node-v2` + restart) is therefore **silently ignored** — the service keeps running the snapshot. Removing the drop-in on its own is also wrong: the DEV checkout is at `7ff3c05` (2026-09-17), older than the snapshot, so DEV would roll back. Correct order for the next corp-v2 deploy on each host: check out and build the branch head in `~/api/corporate-node-v2` (which includes the central commits) → `sudo rm /etc/systemd/system/corporate-node-v2.service.d/zz-central-llm.conf && sudo systemctl daemon-reload && sudo systemctl restart corporate-node-v2` → `curl localhost:4001/v2/health`. PROD (K8s) is not affected.

## DEV/UAT verification and remaining provider limits

- Gateway policy tests and OpenAI conversion tests passed on both hosts. Five fastapi routing/client/attribution checks passed for each branch; normalization transport checks passed; corporate/admin TypeScript checks passed.
- Gateway checks exercised all 36 text policies normally and with forced Gemini/primary failure. The initial old GPT-5-mini authentication failure was fixed centrally and aptitude validation retested successfully on both hosts. Successful response headers identified Luna or Mini; this was not inferred from a configured list.
- Synthetic audio passed DEV's three audio tasks, normally and with a forced primary failure. UAT listener checks initially succeeded; later reading/transcription checks exhausted Google's daily quota across the audio chain. No audio was sent to OpenAI as a substitute.
- Actual fastapi suggest-parameters, must-ask question and score-turn endpoints returned 200 in each environment. After the final routing correction, general live question, phone brief and phone intent endpoints were rechecked.
- On **both** hosts, an isolated test policy switched from Luna to Mini and each actual model answered. LiteLLM container StartedAt did not change. Temporary smoke policy was removed; final manifest contains 41 tasks.
- **Provider blockers, still open:** UAT Google reports `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, **20 calls per model per day**, exhausted across the approved audio chain. Text calls continue via OpenAI. Real image-generation and GoogleSearch-grounding requests returned Google 429 on **DEV and UAT**. Those capability-specific tasks have no validated compatible OpenAI substitute. Existing UAT alternate Google credentials tested were also quota-limited or unauthenticated; no cross-environment key was copied. Enable funded Google billing/raise quota or provide a valid environment credential before claiming these tasks are operational end to end.
- This checks transport, routing and payload compatibility, not a new quality/accuracy benchmark. Previous scoring/listener evaluation remains relevant when choosing alternatives. The broad Jev UAT regression suite has not been run as part of these focused checks.

## LMS v1 text, PDF and video calls moved to the gateway — UAT 2026-12-11, PROD 2026-12-11 (v1.1.126)

Details and rollback: `banking-job-readiness.md` → *AI / LLM routing*. New UAT tasks, granted to the `banking-app` key:

| Task | Models | Per attempt | Used for |
|---|---|---|---|
| `pl/lms-long-form` | gemini-2.5-flash (no thinking) → gpt-6-luna | 100 s | `ai-interview`, `generate-topics` |
| `pl/lms-document-read` | gemini-3.8-flash low → gpt-6-luna low | 130 s | curriculum builds from text and PDFs |
| `pl/lms-media-read` | gemini-3.8-flash low → gemini-2.5-flash (Gemini-only) | 120 s | curriculum builds with video, uploaded-video notes |
| `pl/lms-video-search` | gpt-6-luna (no reasoning) → gemini-3.8-flash low | 20 s | video suggestion: search queries and picks |
| `pl/lms-video-check` | gemini-2.5-pro → gemini-3.8-flash medium | 60 s | video checking, a different vendor from the suggester |

PDFs and videos go through the normal chat route as `file` parts with a data URL; a 14 MB PDF passed. Normal and
forced-fallback calls passed for every task, with real files.

**Gotcha: GPT + function tools needs reasoning `none`.** OpenAI rejects function tools with any `reasoning_effort` on
chat completions ("Function tools with reasoning_effort are not supported"). With `low`, a GPT primary silently always
falls back, and a GPT fallback always fails. `response_format` calls are not affected. Check `x-litellm-model-group` on a
**normal** call that has the caller's real shape, not only on a forced fallback.

## Versioned operational files

Secret-free copies are in [litellm-central/](litellm-central/): hook, DEV/UAT policy manifests (`policies/tasks.json` = DEV, `policies/tasks-uat.json` = UAT), the PROD rollout kit in `prod/` (policy, deployment patch, apply/check/key scripts), unit checks, policy activation tool, route/hot-switch checks, gateway recreation script and limited migration helper. Runtime credentials and full gateway registration config remain only on their respective hosts. The host policy is live; the KB copies document this rollout and must be updated when policy changes.

**2026-11-04 (UAT):** policy 47 → 53 tasks: added the six `pl/corp-*` Roles tasks. New UAT service key alias `corporate-node` (`~/litellm/corporate_node_vkey.txt`), limited to those plus `pl/corporate-jd-generation`. Normal call and forced fallback (served `gpt-6-luna`) verified.

### Banking PROD simulation recovery — 2026-11-22

Candidate end-to-end testing found `pl/sim-persona-turn` absent from the live PROD policy despite its earlier
registration. The legacy direct-provider chain could not recover: Gemini reported depleted prepayment credits.
The repair restores task routing without changing provider keys, billing, unrelated tasks or the held video checker.

| PROD task | Primary → fallback | Per-attempt timeout | Reasoning | Caller |
|---|---|---|---|---|
| `pl/sim-persona-turn` | `gpt-5.4-mini` → `gpt-6-luna` | 12 s, zero retries | none on both | `simulation-turn` LLM config |
| `pl/banking-simulation` | `gpt-6-luna` → `gpt-5.4-mini` | 20 s, zero retries | none on both | `simulation` LLM config, including debrief |

Both are text tasks granted to `banking-app-prod`. Normal probes returned 200 from the primary (1.3 s and 1.2 s);
`mock_timeout` probes returned 200 from the fallback (1.1 s and 0.9 s). The actual candidate's persona reply and scored
debrief passed through the banking application. The gateway hook still owns model policy and fallback conversion;
no application-level provider fallback was added. The same two-task policy was subsequently applied to UAT below.

Applied using the PROD policy validator against registered models, then hot-reloaded via the ConfigMap. Builder
source is `~/pl-oks-cluster/api-ns/litellm/tasks.json` on `140.245.25.134`, now 59 tasks; candidate copy
`tasks-prod-journeys-20261122.json`. Original live policy backup: `policy-backups/tasks-20261122T115305Z.json`;
intermediate backups `tasks-20261122T115453Z.json` and `tasks-20261122T115710Z.json`. Always derive subsequent policy
edits from the live ConfigMap/current `tasks.json`: the legacy `tasks-prod.json` is an obsolete 41-task snapshot.
Banking config baseline (no secrets): `/data/backups/simulation-route-before-journeys-20261122.txt` on `130.210.28.66`.

### Banking UAT simulation backport — 2026-11-22

At the user's request, UAT now uses the two banking task policies shown in the PROD table above, through its own
`banking-app` virtual key and `https://uat.pluginlive.com/ai-gateway/v1`. The live policy went from 76 to 77 tasks:
updated `pl/sim-persona-turn` and added `pl/banking-simulation`; all other task entries and existing key grants were
preserved. Granted the new task and checked that both banking config rows use the expected UAT service key.

Normal and `mock_timeout` probes all returned 200: persona primary gpt-5.4-mini (1.2 s), fallback gpt-6-luna (0.9 s);
non-turn primary gpt-6-luna (0.8 s), fallback gpt-5.4-mini (1.1 s). A candidate completed a real topic simulation with
an AI reply and scored debrief through the application. No gateway restart, credential replacement or billing change.

Applied using `~/litellm/apply_policy.py`; backup `policy-backups/tasks-20261122T121151Z.json`; candidate
`tasks-banking-journeys-20261122.json`. The versioned `litellm-central/policies/tasks-uat.json` now matches the complete
live 77-task policy. Only the banking `simulation` row's model changed from `gemini-2.5-flash` to
`pl/banking-simulation`; baseline `~/banking-sb/snapshots/uat-journeys-config-20261122/simulation-before.txt`.

### AIVidya lesson RoboBoard — UAT only, 2026-11-23

The AIVidya UAT `aividya-app` virtual key now has 13 task aliases. The two additions power the P0–P3 student lesson
Board mode and are called only through `_shared/sim/gateway.ts`; the application has no direct-provider or local-model
fallback:

| Task | Primary → fallback | Timeout / retries | Caller |
|---|---|---:|---|
| `pl/lesson-board` | `gemini-3-flash-preview` (reasoning disabled) → `gpt-5.4-mini` (none) | 25 s / 0 | `topic-lesson`, Board agent |
| `pl/lesson-visual-plan` | `gemini-3-flash-preview` (reasoning disabled) → `gpt-5.4-mini` (none) | 25 s / 0 | `topic-lesson`, Visual agent |

The admin **LLM Config** page exposes matching **Robo Board Agent** and **Robo Board Visual Agent** rows, including a
complete primary/fallback provider-model pair. Those rows document the application configuration; LiteLLM task policy
is the routing source of truth. On UAT both task policies and the virtual-key grants were validated with a normal call
(Gemini 3 Flash Preview) and a forced `mock_timeout` fallback (GPT-5.4 Mini), all HTTP 200. The UAT policy backup is
`~/litellm/policy-backups/tasks-20261123T115841Z.json`. No PROD policy, key or caller was changed.

### Banking lesson diagrams — `pl/banking-lesson-diagrams` (UAT + PROD, 2026-11-25)

gemini-2.5-flash (reasoning disable) → gemini-3-flash-preview → gpt-5.4-mini, 30 s, 0 retries, text. Caller: edge function
`academic-lesson-diagrams` (Academic Curriculum RoboBoard diagrams). Granted to `banking-app` (UAT gateway, backup
`~/litellm/policy-backups/tasks-20261125T132206Z.json`) and `banking-app-prod` (PROD ConfigMap, 61 tasks, backup
`policy-backups/tasks-20261125T143616Z.json`). Normal call and `mock_timeout` forced fallback verified on both. Trainer starter-lesson
diagrams use the existing `pl/banking-starter-lesson` call (no new task).

### Banking API lab drafts — `pl/banking-api-lab-draft` (DEV + UAT + PROD, 2026-12-10)
`gemini-3.8-flash` (low) → `gpt-6-luna` (low), 110 s per attempt, 0 retries, text. Caller: banking `api-lab-agent` (AI-written API labs, see
`banking-api-learning-lab.md`), one call per round, about 6k tokens in and 5k out. Granted to `banking-app` on UAT (policy 90 → 91, backup
`tasks-20261210T024319Z.json`) and to `banking-app-dev-api-lab` on DEV. Normal call and forced fallback (`mock_timeout`) checked on UAT. PROD (v2 gateway, key `banking-app-prod-v2`, 67 → 69 tasks): both checks passed 2026-12-10.

### Banking API lab explanations — `pl/banking-api-lab-explain` (DEV + UAT + PROD, 2026-12-10)
`gemini-3.8-flash` (low) → `gpt-5.4-mini` (low), 30 s per attempt, 0 retries, text. Caller: banking `api-lab` (action `explain`), at most 20 per person per day, usually 4–5 s.
Granted to `banking-app` on UAT (policy 91 → 92, backup `tasks-20261210T040412Z.json`) and to `banking-app-dev-api-lab` on DEV. Normal call and forced fallback checked on UAT. PROD (v2): both checks passed 2026-12-10.

### PROD gateway: LMS v1 tasks (2026-12-11)
The six `pl/lms-*` tasks and `pl/banking-video-check` are on the v2 PROD gateway (policy 69 → 76, same definitions as UAT) and on key
`banking-app-prod-v2` (15 → 22 models). Normal and forced-fallback calls passed for the six tasks with real PDF and video files; the listening
task passed a normal call on three YouTube lessons. ConfigMap backup: `~/pl-v2-setup/backups/litellm-files-*-pre-lms-tasks.yaml`; values in
`pl-oci-v2-infra` `458bd2e`. The app uses them since v1.1.126 (`abd8d271f`), the same day. That release also sends the 60 s video listening call through the gateway, a PROD-only
commit, because UAT's version is part of the video checker work on PROD hold.

### Aividya teacher lesson video on UAT

Aividya release `a5744213` sends new Google teacher clips to `pl/aividya-lesson-video`. The existing `aividya-app` virtual key has the task grant. The media relay at `/provider/aividya-lesson-video` maps an eight-second 720p lesson request to the Google Interactions API with background execution and a single `gemini-omni-1.2-flash` deployment. The task allows zero provider retries and has an empty fallback list. Availability reads the model catalog. Status and content reads use the same interaction ID. Both inline MP4s and Google file references are supported. The gateway records task, service, model, action and HTTP status. Google bills the Aividya project's account.

The source for UAT gateway installation and relay tests is `scripts/litellm/` in eduspeak-india. The adapter resolves the current platform Gemini key on each request using a dedicated PostgREST credential stored in the gateway deployment. Database migration `20261227170234_gemini_lesson_video_credential.sql` restricts the reader to the single global Gemini setting and denies writes. Only the administrator manages the Google key. The gateway's own scoped reader token has a one-year lifetime. To renew it, rerun the existing installer with `--rotate-reader` in the UAT build slot. The production rollout is pending.

## All environments on the gateway - 2026-12-30 (evening)
| App | DEV | UAT | PROD |
|---|---|---|---|
| fast-api speech | on | on | on (helm rev 16) |
| LMS v2 speech/video | on | on | on (helm `lmsv2-node` rev 5, infra `release-v2` `ac4c6d6`) |
| LMS v1 text | on (`banking-app` key, rows in `banking_dev`) | on | on |
| LMS v1 speech/video | code not there yet | on (`83d182037`) | direct, needs its own release |
| Phone interview | not running | on | direct, branches ready, needs an administrator |
| Aividya | - | direct (own release needed) | not checked |

- **LMS v1:** `PROVIDERS_VIA_GATEWAY=true` in `functions-secrets.env`; address + key = the `litellm`/`global` row in LLM Settings. `_shared/provider-gateway.ts`; `providerFetch` and `openDeepgramLive` in `_shared/llm.ts`. Missing row = error, never a direct call. Interview recordings use `pl/role-transcription` (audio is refused on text tasks such as `pl/lms-general`). Its gateway key needs: `pl/role-transcription`, `deepgram-listen`, `lmsv2-elevenlabs`, `lmsv2-elevenlabs-video`, `lmsv2-sarvam`, `lmsv2-gemini-tts`, `lmsv2-veo`, `lmsv2-runway`.
- `uat request banking` only restarts the functions container: after an env change run `docker compose up -d --no-deps functions` in `/home/ubuntu/banking-sb`. On DEV always add `--env-file /etc/pluginlive/banking/stack.env`, else the container starts with blank keys.
- **Live listening:** the gateway also takes its key as Deepgram does (WebSocket sub-protocols `token, <key>`); live on DEV, UAT and PROD (gateway helm rev 10).
- **Gemini hangs:** LiteLLM's default aiohttp transport sometimes hung on Gemini 3.8 with medium thinking. `DISABLE_AIOHTTP_TRANSPORT=True` on DEV + UAT: 0 slow of 36 on UAT. PROD never showed it, not set there.
- **DEV fast-api** holds `via-gateway` placeholders for Sarvam/ElevenLabs/Azure: the app skips a provider whose variable is empty.
- Route test: `route_test.py` (all tasks, speech, relays). Remaining failures are accounts: ElevenLabs 0 credits until 2027-01-12, Veo key invalid, no DEV keys for Veo, Runway, TypeSafe, Gemini API voice.
- **Way back:** LMS v2 PROD `helm rollback lmsv2-node 4 -n pl-api`; LMS v1 UAT: remove the flag, recreate `functions`.
