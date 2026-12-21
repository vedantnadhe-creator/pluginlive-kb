# AI Gateway (LiteLLM)

> **2026-12-11:** on DEV and UAT, Gemini runs on Vertex AI and the 2.x / preview models are gone. Current setup: `centralized-llm-routing.md` → "Gemini on Vertex AI".

> **2026-10-09 — DEV/UAT update:** DEV and UAT now route migrated calls by stable `pl/<task>` names. Physical models, reasoning/payload conversion, retries, timeouts and fallbacks are loaded from host policy for each request. A validated policy change needs no service or gateway restart. See [centralized routing](centralized-llm-routing.md) for mappings, onboarding rule and current Google quota blockers. PROD retains the earlier setup until the [PROD rollout runbook](centralized-llm-routing.md#prod-rollout-runbook) is run (prepared and dry-run 2026-10-09); older descriptions below are historical where superseded.

Self-hosted **LiteLLM** proxy that fronts all LLM calls for the platform: one OpenAI-compatible endpoint with a dashboard for **provider-key management, cost/usage tracking, fallbacks, retries, and per-service virtual keys**. One gateway is deployed **per environment** (isolated; no shared cross-env instance).

## Endpoints

| Env | Dashboard | API base | Internal (for services) |
|---|---|---|---|
| DEV | `https://dev.pluginlive.com/ai-gateway` | `…/ai-gateway/v1` | `http://172.17.0.1:4000/v1` |
| UAT | `https://uat.pluginlive.com/ai-gateway` | `…/ai-gateway/v1` | `http://172.17.0.1:4000/v1` |
| PROD | `https://ai-gateway.prod.pluginlive.com/ai-gateway/ui/` | `…/ai-gateway/v1` | `http://litellm/v1` (in-cluster) |

- Dashboard login is the LiteLLM UI (username `pluginlive`; password + master key in `~/litellm/secrets.env` on each box).
- Runtime **DEV/UAT**: `litellm` container (`ghcr.io/berriai/litellm:main-stable`, port 4000, published on `127.0.0.1` for nginx and `172.17.0.1` for sibling containers) + `litellm-db` Postgres. Config `~/litellm/config.yaml`; served under `SERVER_ROOT_PATH=/ai-gateway`; nginx route in `static-website.conf`.
- Runtime **PROD**: K8s namespace `api` — `litellm` + `litellm-postgres` deployments, manifests in `~/pl-oks-cluster/api-ns/litellm/`. Apps connect **in-cluster** at `http://litellm/v1`; the public ingress exists only for the UI. The 2026-10-07 rollout registered funded OpenAI fallbacks and mounted the compatibility hook in a ConfigMap; see the fallback section below. PROD retains that earlier model-name setup during the DEV/UAT centralization pilot. Query gateway spend directly with `kubectl -n api exec -i deploy/litellm-postgres -- psql -U litellm -d litellm`.

## What routes through it

- **LLM / chat calls** — Gemini, OpenAI, Groq. Routing is by **model name**; the calling service authenticates with a **virtual key** (per service: `fastapi-ai-engine`, `form-data-normalization`, …), and the real provider keys live on the gateway.
- **Image generation** — **`gemini-2.5-flash-image`** (registered `gemini/gemini-2.5-flash-image`), **~$0.0387/image**. Called via the OpenAI-schema `/v1/images/generations` endpoint; tracked in `LiteLLM_SpendLogs` as `aimage_generation` and in `ai_usage.ai_usage_ledger` as `modality='image'`. Used by Assessment communication/hinglish "Question Based Response" question generation. **Replaced Imagen on 2026-08-17** — see below.
- **Embeddings — `gemini-embedding-001` is registered on DEV + UAT (2026-08-18), but nothing calls it through the gateway yet.** See *Embeddings* below. The other embedding models (`text-embedding-004`, `text-embedding-3-small`, Chroma) are still native.
- **STT/TTS and media (DEV + UAT 2026-12-21, PROD pending)** — Deepgram, ElevenLabs, Sarvam, Azure Speech, Gemini TTS, Veo and Runway go through the gateway's own relays (`pl_speech.py`, `pl_speech_stream.py`), not LiteLLM's built-in speech routes. See `centralized-llm-routing.md` → *Speech and media providers through the gateway*.

Migrated DEV/UAT services require `LITELLM_PROXY_URL` + `LITELLM_VIRTUAL_KEY`; unset fails explicitly. Earlier default-off native behavior remains only in unmigrated deployments.

### Currently routed
- `fastapi-ai-engine` (Assessment: communication / hinglish / aptitude / role / AI-interview / resume-match LLM calls, **plus image generation** via `gemini-2.5-flash-image` for communication/hinglish Question-Based-Response questions) — DEV + UAT + PROD. Image gen routes through `utils/portkey_gateway.build_image_client()` → `QuestionGeneration/Communication/image_generation_google.py` (gateway-first, native `google.genai` fallback only when `LITELLM_*` env unset).
- `form-data-normalization` (candidate-data normalization LLM disambiguation, **plus the entity matcher** — institute / degree / city / state / country / role / department resolution) — DEV + UAT. **All three UAT containers (`datanormalization`, `-worker`, `-cron`) run the same `datanormalization:api` image and all three carry `LITELLM_*`, so the whole service is on the gateway** (verified 2026-08-18; the earlier note that the siblings ran a separate off-gateway image is no longer true). The deploy caveat still stands: `deploy.sh` recreates only the API container, so recreate the siblings by hand or they keep the old image — see `Infrastructure/form-data-normalization.md`.
- `pg-vector-api-service` (entity-normalizer LLM disambiguation/pincode) — code ready, gated; embeddings excluded.
- `resume-parser` (CV parsing — the `parseResume` / `parseResumeAndUpload` Gemini calls behind `form-data-normalization`'s CV ingest) — UAT (container `resumeparser`, port 5011). Routed via a tiny google-genai-compatible shim (`USING API/gateway_client.py`) using `requests`, not the OpenAI SDK. Gateway env passed at `docker run` (`-e LITELLM_PROXY_URL=http://172.17.0.1:4000/v1 -e LITELLM_VIRTUAL_KEY=…`), not baked into the image. ⚠️ **This bit us:** the container was recreated on 2026-07-18 without those flags and silently reverted to the raw `AQ.` key, so every UAT CV parse returned `500 / 401 UNAUTHENTICATED` for a month before anyone traced it. Re-applied 2026-08-19 — see `Infrastructure/document-parsers.md`. Any recreation of this container MUST re-pass both flags (and `OPENAI_API_KEY`, also not baked). Manual build/run (not in `auto_deploy`): `cd ~/api/Resume_parser/"USING API" && docker build -t resumeparser:api . && docker stop/rm + docker run`.
  ⚠️ **Superseded 2026-08-17** — CV *and* JD parsing now run **inside `fastapi-ai-engine`** (`/cv-parser/*`, `/jd-parser/*`) and therefore bill under the **`fastapi-ai-engine` virtual key**, not the `resume_parser` / `llama_jd_parser` keys. Those two keys still exist because the standalone services are still running, but `student-node` and `corporate-node` no longer call them. Per-parser spend now comes from the engine's usage ledger (`CV_Parser` / `JD_Parser` modules), not from the gateway's per-key view. See `Infrastructure/document-parsers.md`.

**Why this was needed (gotcha):** the consolidated Gemini key is in the `AQ.Ab8RN6K…` format. LiteLLM uses it correctly, but the raw `google.genai` SDK (`genai.Client(api_key="AQ.…")`) mis-sends it as an OAuth token → `401 UNAUTHENTICATED / ACCESS_TOKEN_TYPE_UNSUPPORTED`, which surfaced in the normalization UI as **"CV Parse Error: HTTP 500 … google.genai.errors.ClientError: 401"**. Routing the SDK calls through the gateway fixes it without needing a per-service AI-Studio (`AIza…`) key. Same root cause hit **Imagen image generation**: `image_generation_google.py` called `genai.Client(api_key=GEMINI_API_KEY).models.generate_images(...)` directly with the `AQ.` key → `401 UNAUTHENTICATED` on every attempt → the whole communication/hinglish generation aborted with *"Assessment cannot be generated right now. Image generation failed…"*. Fixed by registering `gemini/imagen-4.0-*` on the gateway and routing image gen through `/v1/images/generations` (2026-07-02, DEV + UAT).

## Managing keys & models

- **Rotate / change a provider API key**, add models, mint virtual keys: LiteLLM dashboard → Models / Keys (live, no redeploy) for DB-managed models. Models defined in `config.yaml` are read-only in the UI; change those by editing `config.yaml` and `docker restart litellm`.
- **Gotcha:** the wildcard `"*"` model entry mis-routes bare `gemini-*` names to **Vertex AI** ("default credentials not found"). Every Gemini model an app uses must be registered explicitly with the `gemini/` prefix in `config.yaml`.

### Embeddings — `gemini-embedding-001` registered on DEV + UAT (2026-08-18)

Embeddings had been deliberately kept off the gateway, on the assumption that routing them would change the vector and corrupt the pgvector store. **That was tested and is not true for this model** — a gateway vector is bit-for-bit comparable to the direct-Google one.

Registered in `~/litellm/config.yaml` on **DEV and UAT** (not the DB / UI — see the key note below), ahead of the `"*"` catch-all:

```yaml
  - model_name: gemini-embedding-001
    litellm_params:
      model: gemini/gemini-embedding-001
      api_key: AQ.Ab8RN6K…          # inline, see below
```

Picked up with `docker restart litellm` (the file is bind-mounted). `config.yaml` is `chmod 600` on both boxes because it now holds a provider key.

**Verified on both envs:** `/v1/models` lists it · `POST /v1/embeddings` with `{"dimensions": 1536}` → 200, 1536 dims, ~0.6s · **cosine 1.000000** against the same text embedded directly at `generativelanguage.googleapis.com` with `taskType: RETRIEVAL_QUERY` · works with `form-data-normalization`'s own virtual key · `gemini-2.5-flash` chat unaffected by the restart.

**Why the key is inline and not `os.environ/GEMINI_API_KEY`:** the `litellm` container's own `GEMINI_API_KEY` is an `AIza…` key that is **dead on both DEV and UAT** — tested directly against Google, it returns `400 API key not valid` for chat *and* embeddings. Chat only works because each DB-managed model row carries its own key, and those are **encrypted**, so the working key cannot be read back out of `LiteLLM_ProxyModelTable`. The working key is the consolidated `AQ.Ab8RN6K…` that `datanormalization` already runs on. Adding it as a container env var would mean recreating the container, so it goes in the config file instead.

**Still open:**
- **PROD has no embeddings model.** Same one-entry addition is needed there before any code switch (PROD is `store_model_in_db: true`, so `POST /model/new` works without a restart).
- **No caller uses it yet.** `form-data-normalization` still embeds directly against Google in `services/semantic_roles.py` (live — role search on the candidate-metrics dashboard) and `scripts/build_role_index.py` (one-off backfill). Switching either before PROD is registered would break role search there.
- The `fastapi-ai-engine` passthrough route `/llm/v1/embeddings` is written but **uncommitted** on `feat/llm-embeddings`.

### Imagen retirement, 2026-08-17 — image generation outage

Google shut down all three Imagen 4 GA models (`imagen-4.0-fast-generate-001`, `imagen-4.0-generate-001`, `imagen-4.0-ultra-generate-001`) on their published retirement date, **2026-08-17**. Every request began returning:

```
404 "This model models/imagen-4.0-fast-generate-001 is no longer available."
```

Question generation treats a failed image as fatal, so communication/hinglish `generate-questions` returned **HTTP 503 "Assessment cannot be generated right now. Image generation failed…"**. Imagen is retired as a product line; the replacement is the Gemini multimodal image family ("Nano Banana").

**Fix:** `gemini-2.5-flash-image` — the cheapest of that family — registered as `gemini/gemini-2.5-flash-image` on **DEV, UAT and PROD**, and `IMAGE_MODEL` in `QuestionGeneration/Communication/image_generation_google.py` pointed at it. LiteLLM maps this Gemini model onto the OpenAI `/v1/images/generations` schema, so **the call path did not change — only the model name**. `IMAGE_MODEL` is now env-overridable so the next forced retirement is a config change, not a redeploy.

**Cost:** ~$0.0387/image vs ~$0.02 for the retired `imagen-4.0-fast` — per-image cost roughly doubles. A measured one-set Communication generation totals **$0.1675** (image $0.0775, TTS $0.0596, LLM $0.0304).

**PROD was already broken, differently.** PROD's gateway had **no imagen model registered at all** (its `config.yaml` lists only the Gemini chat models; the sole DB-managed model was `gpt-5-mini`). Image requests therefore fell through the `'*'` wildcard to **Vertex AI** and failed on missing ADC — so PROD image generation was failing independently of, and for longer than, the retirement. Registered on PROD via `POST /model/new` (PROD has `store_model_in_db: true`), which needs **no restart** and so caused no gateway downtime for other services.

**Alternative tiers** if quality needs raising: `gemini-3.1-flash-image` (~$0.067/image at 1K) or `gemini-3-pro-image` (~$0.134/image). Both are registered nowhere yet.

### Spend tags — `module:` + `service:` on every call (2026-08-19, DEV + UAT)

Before this, **73% of UAT gateway traffic carried no module tag**: 473 of 646 calls in a week. Only `fastapi-ai-engine`'s own OpenAI-SDK calls were tagged. `pg-vector-api-service` (348 calls), `form-data-normalization` (125) and `resume-parser` arrived with nothing but a User-Agent, so cost could not be split by workload.

**Two mechanisms work, both verified against the live gateway.** Body `metadata.tags: [...]` (what `portkey_gateway.params_with_tags` sends via the OpenAI SDK's `extra_body`), and the header **`x-litellm-tags: a,b`**. The header is the cheap one — set it once in `default_headers` where the client is built and every call site inherits it, instead of editing ~22 call sites. Both land in `LiteLLM_SpendLogs.request_tags`.

**Convention: `module:<Name>` + `service:<logical service>`.** `module:` matches what the engine already emitted. `service:` is new and exists because the engine's `/llm` passthrough authenticates with the **engine's own virtual key** — a forwarded call is billed to `fastapi-ai-engine`, so without a service tag the real caller vanishes. Routing through the engine therefore *loses* the per-service attribution a dedicated virtual key gives; the tag puts it back.

| Service | Where the tag is set | Modules emitted |
|---|---|---|
| `form-data-normalization` | `services/posthog_llm.py` `get_openai_client` (LiteLLM tier only) + `services/gemini_client.py` `_gateway_target` | `Normalization`, `Entity_Matcher` |
| `pg-vector-api-service` | `_create_litellm_client(module)` in `src/core/llm_fallback.py` and `query_rewriter.py` (module-level singletons) | `Entity_Disambiguation`, `Query_Rewrite` |
| `resume-parser` | `USING API/gateway_client.py` request headers | `CV_Parser` |
| `fastapi-ai-engine` `/llm` passthrough | `routers/llm_proxy.py` `_tag_headers()` | caller's allowlisted module + owning service |
| `fastapi-ai-engine` image gen | `image_generation_google.py` via `params_with_tags` | whatever the usage context holds |

**The engine tier is deliberately NOT tagged by callers.** When a service routes through `AI_ENGINE_LLM_URL`, the engine tags on its behalf from `X-AI-Module`. Tags are built from `ALLOWED_MODULES`/`MODULE_SERVICES`, **never echoed from the request** — an unknown `X-AI-Module` produces *no* tags rather than caller-chosen ones, because these values land in cost reporting. Verified: `X-AI-Module: bogus:injected` → served, untagged.

**Image generation had been untagged entirely** — 8 calls/week at ~$0.0387 each, the most expensive call the platform makes, so Communication's real cost was understated. It bypassed the completion path; `_params_with_tags` was renamed `params_with_tags` and applied at `client.images.generate`.

**Verified on both envs** by firing one call per service and reading `request_tags` back:

```
form-data-normalization  ["module:Entity_Matcher", "service:ats-normalization", ...]
pg-vector-api-service    ["module:Entity_Disambiguation", "service:ats-vector-search", ...]
resume-parser            ["module:CV_Parser", "service:resume-parser", ...]
fastapi-ai-engine        ["module:Resume_Match", "service:resume-match", ...]   (passthrough)
```

⚠️ **`form-data-normalization` has four containers on UAT** — `datanormalization`, `-worker`, `-cron`, `-export-worker` — all on the same `datanormalization:api` image. `deploy.sh` recreates only the API one; the other three must be recreated by hand or they keep running the old image. This is how the tag change nearly shipped half-applied.

Note `resume-parser` is **not** in `auto_deploy.sh`: pull `master`, `docker build -t resumeparser:api .` from `USING API/`, then `docker run` re-passing `OPENAI_API_KEY` + both `LITELLM_*` flags (none of which are baked).

### Gotcha: a bad key on one model is SILENT — router fallbacks hide it

Each DB-managed model row stores its **own** API key, and the keys can drift apart between model rows and between environments. When a model's key is invalid, the call does **not** surface an error to the app — LiteLLM's router fallback quietly serves the request from a different model, so the caller gets a normal 200 and never learns it was downgraded.

**Live example (UAT, found 2026-08-12).** `gemini-3-flash-preview` and `gemini-2.5-flash` were registered with *different* keys. The `gemini-3-flash-preview` key was invalid, so every request for it failed auth and fell back:

```
x-litellm-model-group:      gemini-2.5-flash          # asked for gemini-3-flash-preview
x-litellm-attempted-fallbacks: 1
```

DEV was healthy at the same moment (`model-group: gemini-3-flash-preview`, `attempted-fallbacks: 0`), so this is **per-environment** and will not show up in DEV testing.

**How to detect it.** A fallback is only visible in the response headers, or by forcing the real error:

```bash
# Does the model actually serve, or is it being substituted?
curl -sD- -o/dev/null -X POST http://127.0.0.1:4000/v1/chat/completions \
  -H "Authorization: Bearer $VKEY" -H 'Content-Type: application/json' \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' \
  | grep -iE 'model-group|attempted-fallbacks'

# Surface the underlying provider error instead of the fallback
... -d '{"model":"<model>", ..., "num_retries":0, "fallbacks":[]}'
```

Health-check every model group after any key rotation — `/v1/models` only proves a model is *registered*, not that its key works, and the ledger's `model` column records what actually answered (the fallback), not what was requested.

Note the stored `api_key` in `LiteLLM_ProxyModelTable` is **encrypted**, and `/model/info` masks it, so keys cannot be compared by reading the DB — compare behaviour, not values.

## Observability

PostHog `$ai_generation` analytics continue in parallel (the gateway integration preserves the PostHog-wrapped clients). The LiteLLM dashboard adds per-key cost/usage and request logs.

## Cost tracking — the `ai_usage` ledger

**The LiteLLM dashboard alone cannot answer "what did this assessment cost".** Three reasons:

1. Spend is keyed by **virtual key = service**, so it reports that `fastapi-ai-engine` spent $X, never that it was AI Interview.
2. `LiteLLM_SpendLogs` retention is short, so historical averages are not retrievable from it.
3. **STT/TTS through the gateway since 2026-12-21 (DEV + UAT; PROD still direct)** — fast-api speech tasks are priced in gateway spend logs; live streams and LMS v2 relay calls are logged but priced only in fast-api's `ai_usage` ledger (or not at all for LMS v2).

Point 3 dominates. On a measured AI Interview turn, speech cost **$0.00631** against **$0.000052** of LLM — a gateway-only report misses roughly **99%** of the real spend.

So `fastapi-ai-engine` writes its own durable ledger, a **superset** of LiteLLM spend.

- **Table:** `ai_usage.ai_usage_ledger`, one row per paid AI call, plus views `ai_usage.v_module_daily_cost` (cost per IST day / module / modality / provider) and `ai_usage.v_module_attempt_cost` (attempts measured, avg / median / max cost per attempt, per module).
- **Live on:** DEV, UAT (`uat_pluginlive`) and PROD (`prod_pluginlive` on the live PG16 host `10.0.6.104`) since **2026-08-12**. Schema is in the `DB-Scripts` repo under `AI Usage Cost Tracking`.
- **Module attribution is derived from the router prefix** (`/ai-interview` → `AI_Interview`), and the names deliberately match `assessment.assessment_type.type_name`, so the ledger joins straight to assessment data. One middleware covers every router — no per-router edits.
- **LLM cost is never computed locally.** It is read from LiteLLM's `x-litellm-response-cost` response header (`cost_source='gateway'`, exact). STT/TTS rows are priced from a published rate card (`cost_source='rate_card'`, list price × measured quantity).
- **Default-OFF.** Tracking writes only when `AI_USAGE_DATABASE_URL` is set (plus optional `AI_USAGE_ENV`). It never blocks a request and never raises into one — rows go through a bounded queue flushed by a background thread. Set on UAT in `.env.uat`; on PROD in the `fast-api-config` ConfigMap.
- Docs live with the code at `fastapi-ai-engine/docs/ai-usage-tracking.md`.
- **Reading the `model` column:** it records the model that *answered*, taken from the response, not the one the code asked for. If a router fallback fired (see the silent-fallback gotcha above), the ledger shows the substitute. That makes the ledger a useful way to spot fallbacks — a module whose rows show an unexpected model is being silently downgraded.
- **Phase split:** `ai_usage.v_module_phase_cost` splits a module's spend into `generation` / `scoring` / `delivery` / `other`, derived from the request path. Question generation is a one-off authoring cost amortised over every candidate who takes the set, and is the **only** phase that spends on image generation; scoring and delivery recur per candidate. Applied DEV + UAT 2026-08-17; **PROD pending** (reporting-only, nothing depends on it).
- **Thread pools drop attribution.** `contextvars` are not inherited by worker threads, so any paid call handed to `run_in_executor` was recorded as `Unattributed` — this included `_gemini_json`, the AI-Interview's main LLM helper (question-gen, score-turn, score-final), plus aptitude and role-based question generation. On UAT `Unattributed` was the single largest cost group before the fix. Fixed with `carry_context()` in `utils/ai_usage/context.py`; **wrap any new executor-offloaded AI call with it** or its cost loses attribution silently.
- **Root-level routes need an explicit mapping.** Module attribution comes from the router prefix, so anything mounted directly on the app has no module segment. `POST /validate-question` (Aptitude question validate-and-repair, ~$0.0025/call) billed as `Unattributed` until it was added to the exact-path table in `utils/ai_usage/context.py`. Add an entry there for any new root-level or legacy-aliased route that calls an LLM.
- **Which assessment types actually use an LLM.** Communication, Hinglish, Role_Based, AI_Interview and Aptitude do (generation, scoring, or both) and are tracked. **Custom_Assessment, Tech_MCQ, Tech_Coding, Behavior and Cognitive have no LLM scoring anywhere** — they are MCQ/auto-scored or handled by `code-runner`, so there is nothing to attribute and deliberately no module entry for them. Communication dictation scoring is likewise pure string comparison and correctly records nothing.
- **`AI_USAGE_DATABASE_URL` must be set per environment or nothing is recorded at all.** DEV ran with the ledger silently disabled until 2026-08-18 — the code was deployed but the variable was missing from its `.env`, so DEV showed zero rows while UAT and PROD recorded normally. If an environment reports no usage, check this variable before looking for a code bug.
- **Failed image generation is recorded as a zero-cost error row.** A retired or unavailable image model spends nothing, so a cost-only report looks healthy while generation is broken — exactly the 2026-08-17 Imagen outage. Watch `error_count` in the phase view, not just cost.

## Assessment scoring model (2026-08-12)

`gemini-2.5-pro` was retired from assessment scoring: Aptitude, Communication (incl. the deepgram/video/score paths), Hinglish, Role_Based and AI-Interview `score-final` now all request the **`gemini-3-flash-preview`** model group (21 call sites across 9 files, commit `8aae021`, on UAT via `555f8f4`, deployed to UAT 2026-08-12). The exact group name matters — plain `gemini-3-flash` is not registered and 404s.

**The `gemini-3-flash-preview` key was invalid on BOTH DEV and UAT** (the silent-fallback gotcha above): the group was registered but its stored key returned `API_KEY_INVALID`, so every request was quietly served by `gemini-2.5-flash`. Fixed on both envs on 2026-08-12 by copying the working encrypted `api_key` from the `gemini-2.5-pro` row within the same LiteLLM DB — the blob is encrypted with the instance's salt, so a same-DB copy decrypts correctly and needs no plaintext key:

```sql
UPDATE "LiteLLM_ProxyModelTable" t
SET litellm_params = jsonb_set(t.litellm_params::jsonb, '{api_key}',
      (SELECT (s.litellm_params::jsonb)->'api_key' FROM "LiteLLM_ProxyModelTable" s
       WHERE s.model_name='gemini-2.5-pro'))
WHERE t.model_name='gemini-3-flash-preview';
```

The router picks the change up within ~60s (DB poll), no restart needed. Both envs verified serving `model-group: gemini-3-flash-preview` with `attempted-fallbacks: 0`. **PROD is untouched and still has the stale key** — fix it there before any PROD rollout, or assessment scoring silently drops to 2.5-flash.

**Gotcha — Gemini 3 Flash spends output budget on thinking.** A scoring call with a tight `max_tokens` can return `content: null` (a 300-token structured-output call came back empty; 800 was fine). The swapped call sites set no `max_output_tokens`, so they are unaffected — but do not add a tight cap to them.

## Cross-provider fallback: Gemini → OpenAI (rewritten 2026-10-06; DEV + UAT 2026-10-06, PROD 2026-10-07)

Every Gemini group falls straight to the OpenAI model that passed the 2026-10-06 quality screen for its tasks. This replaced the 2026-08-12 chains, which ended at `gpt-5.6-luna` and never worked (that key's OpenAI billing is inactive).

```yaml
litellm_settings:
  callbacks: pl_openai_fallback.proxy_handler_instance
router_settings:
  fallbacks:
    - gemini-3-flash-preview: ["gpt-5.4-mini"]
    - gemini-3.8-flash: ["gpt-5.4-mini"]
    - gemini-3.1-flash-lite: ["gpt-6-luna"]
    - gemini-2.5-flash: ["gpt-6-luna"]
    - gemini-2.5-flash-lite: ["gpt-6-luna"]
    - gemini-2.0-flash: ["gpt-6-luna"]
    - gemini-2.5-pro: ["gemini-3.8-flash", "gemini-2.5-flash"]   # AI Interview listener (audio): 3.8 hears audio; no OpenAI hop
```

- **Models:** `gpt-5.4-mini` and `gpt-6-luna` are DB-managed rows on DEV and UAT, using the funded OpenAI key taken from UAT's `gpt-5-mini` row. `gpt-5.6-luna` is still registered but is no longer in any chain.
- **Why OpenAI is the first hop:** it covers a single-model blip and a full Google outage the same way. LiteLLM can follow nested chains, so a Gemini hop in between made it unclear which model a task finally landed on.
- **Historical per-task overrides in code (now PROD only):** these take precedence over the per-model chain. DEV/UAT overrides were removed and replaced with centralized task policies on 2026-10-09.
  - Live AI Interview calls: 12 s per attempt, then `gpt-5.4-mini` / `gpt-6-luna` with reasoning `none`.
  - score-final: `gpt-6-luna` with reasoning `low`. The per-model chain would give `gpt-5.4-mini` with reasoning off, which was lenient and missed the non-engagement cap.
  - See *Assessment/ai-interview.md*.

### Listener fallback and the 2026-10-09 PROD quota outage

**What happened:** from about 04:15 UTC on 2026-10-09, Google answered PROD's `gemini-3-flash-preview`, `gemini-2.5-flash` and `gemini-2.5-pro` with **429 "You exceeded your current quota, please check your plan and billing details"**.
- `gemini-3.8-flash` kept working **on the same API key**, so the limit is **per model**, not per key or project.
- Text calls went to `gpt-5.4-mini` / `gpt-6-luna` through the chains above, with 0 fallback failures and no errors in fast-api or student-node.
- The listener had no working hop.

**The fix (same day, all three environments):** `gemini-2.5-pro` → `gemini-3.8-flash` → `gemini-2.5-flash`.
- On PROD the listener's audio was then answered by 3.8 (verified with a synthetic clip and fastapi's PROD key).
- In the 2026-10-06 listener test, 3.8 matched 2.5 Pro on English but scored strong regional-language speakers about 11–30 points lower. That is still far closer than the no-listener path (+13 Communication, 8/168 Not Fit → Fit).
- **No OpenAI model can be a listener fallback.** `gpt-6-luna` and `gpt-5.4-mini` reject audio input (400 "Content blocks are expected to be either text or image_url"), and `gpt-audio-1.5` failed the 2026-10-06 quality test.

**Root cause still open:** the Gemini quota or billing for those three models on the PROD key has to be raised or topped up.

### `pl_openai_fallback.py`: why a plain OpenAI fallback fails

Every service sends Gemini-shaped parameters, and OpenAI 400s on each of them, so the fallback failed a second time. This was verified on DEV:
- `reasoning_effort: "disable"` and Gemini thinking budgets (`thinking_config` / `thinkingConfig`): unsupported values.
- `max_tokens`: these models require `max_completion_tokens`.
- `temperature` while reasoning is on: only the default is accepted.
- Strict `json_schema` built for Gemini: OpenAI strict mode needs `additionalProperties: false` and every property required.

The hook (`async_pre_call_deployment_hook`) runs only for `gpt-5.4-mini` and `gpt-6-luna` deployments and rewrites those parameters just before the call. Gemini calls are never touched. It handles:
- **No-thinking requests become `reasoning_effort: "none"`.** It is sent inside `extra_body`. **Gotcha:** if a `temperature` is present, LiteLLM loses a top-level `"none"` for the gpt-5 family, and OpenAI then rejects the temperature.
- **`max_tokens` becomes `max_completion_tokens`**, raised to at least 4096 when reasoning is on.
- **Strict schemas stay strict only when they already can be** (changed 2026-10-12, DEV + UAT; PROD hook
  ConfigMap pending). A schema whose every object lists all its properties as `required` is sent with
  `strict: true` and `additionalProperties: false` added to every object, so the fallback returns the same
  shape the primary is held to. Any other schema (an optional property, or a non-object root) is sent
  `strict: false`, as before. Before this, *every* schema was downgraded, so the OpenAI fallback silently
  dropped required fields (seen with the coding-question schema: `examples` missing). Tests:
  `test_pl_openai_fallback.py`. Force a fallback to check it: send `"mock_timeout": true` in the body
  (`mock_testing_fallbacks` does not trigger the task fallback).
- **UAT host gotcha:** `run.sh` runs the hook tests with the host `python3`, which has no `fastapi` on UAT,
  so it refuses to recreate. Run the tests inside the LiteLLM image
  (`docker run --rm -v $PWD:/w -w /w --entrypoint python <litellm image> test_pl_openai_fallback.py`), then
  run `run.sh` minus that line from inside `~/litellm` (it `cd`s to its own dir for `litellm.env`).

Things that did **not** work:
- A deployment-level `reasoning_effort` in `litellm_params`: never forwarded.
- `additional_drop_params`: drops the value we set too.

**Files:** `/home/ubuntu/litellm/pl_openai_fallback.py`, plus `test_pl_openai_fallback.py` (stubbed unit test) and `check_fallbacks.py` (forces each Gemini group to time out via `mock_timeout` and asserts an OpenAI model answered). They are on both the DEV box and the UAT box. **Recreating the gateway: use `~/litellm/run.sh` on each box (DEV + UAT, since 2026-10-06).** It bind-mounts `config.yaml` **and** `pl_openai_fallback.py` (read-only) into `/app/`, so a recreate can no longer drop the hook; it also keeps the network (`litellm-net`), ports (`127.0.0.1:4000`, `172.17.0.1:4000`), restart policy and log rotation. Env comes from `~/litellm/litellm.env` (chmod 600): the 9 variables captured from the running container, including `DATABASE_URL`, `GEMINI_API_KEY`, `OPENAI_API_KEY` and `GROQ_API_KEY`. The older `secrets.env` holds only the master key and UI login, so **do not recreate from it**. `run.sh` refuses to run if `litellm.env` is missing or the hook unit test fails, and it reuses the image the current container runs, so a recreate never upgrades LiteLLM by accident (`LITELLM_IMAGE=... ./run.sh` to upgrade on purpose). Edit the hook in `~/litellm/`, then `docker restart litellm`. After any recreate, run `python3 ~/litellm/check_fallbacks.py <vkey-file>`: it should report 6 PASS.

Verified 2026-10-06 on both environments: all six Gemini groups answered from OpenAI under a forced timeout. Audio input sent to an OpenAI fallback is **rejected** (400), not answered, so a text model can never invent a listener score. Services covered: everything that routes through the gateway (`fastapi-ai-engine`, `form-data-normalization` and its workers, `pg-vector-api-service`, `corporate-node-v2`, `Llama-JD-Parser`, admin Ask Oli). Embeddings are not chained, by decision. **PROD (2026-10-07):**
- **Models and chains:** the two models are registered as DB rows using the funded key from PROD's `gpt-5-mini` row, and the same chains are in ConfigMap `litellm-config`.
- **Hook:** it lives in ConfigMap `litellm-fallback-hook` and is mounted with `subPath` at `/app/pl_openai_fallback.py`.
- **Image pinned:** the deployment image is pinned to digest `litellm@sha256:4d7ced46…` because `imagePullPolicy` is `IfNotPresent`, so a pod on another node would otherwise pull whatever `main-stable` is now.
- **Manifests:** in `~/pl-oks-cluster/api-ns/litellm/` (`litellm.yaml`, `litellm-configmap.yaml`, `litellm-fallback-hook-configmap.yaml`, plus `pl_openai_fallback.py`, `test_pl_openai_fallback.py`, `check_fallbacks.py`). Pre-change backups: `~/cm-backups/litellm-20261007T053201Z/`.
- **To change the hook:** edit `pl_openai_fallback.py`, regenerate the ConfigMap (`kubectl create configmap litellm-fallback-hook -n api --from-file=pl_openai_fallback.py --dry-run=client -o yaml > litellm-fallback-hook-configmap.yaml`), apply it, then `kubectl -n api rollout restart deploy/litellm`.
- **Verified:** 6/6 forced fallbacks inside the pod using fastapi's PROD gateway key; normal traffic still served by Gemini.
- **Data residency:** candidate data now reaches OpenAI (US) whenever Gemini fails. This was flagged and accepted on 2026-10-07; Gemini via AI Studio is itself a global endpoint.

### Joining a cost back to a candidate / corporate / institute

```
ai_usage_ledger.attempt_id (text)
  = assessment.assessment_assigned_students.assessment_assigned_id (uuid)
      -> assessment_corporate_map -> corporate.corporates
      -> assessment_institute_map -> institute.institutes
      -> primary_email -> student.student_personal_profile -> student.students
```

For AI Interview, `attempt_id` may be the interview session id instead — resolve via `assessment.ai_interview_sessions.id -> assessment_assigned_id`. `attempt_id` is text, so always guard the cast with `attempt_id ~ '^[0-9a-fA-F-]{36}$'`.

### Known gaps (state these when reporting a total)

- **No ledger history before 2026-08-12.** For earlier LLM-only spend use `LiteLLM_SpendLogs`, and say that speech is excluded from that number.
- **Not every row carries an `attempt_id`.** Communication and Hinglish scoring endpoints already receive `assessment_assigned_id`; AI Interview and Role_Based do not yet (the fix is frontend-side — append `?assessment_assigned_id=<id>`). Those rows still count toward module totals but cannot be attributed to a candidate or drive.
- **`resume-parser` and `jdparser` bypass both sources** — they call Gemini directly with a raw key, so their cost appears only in Google Cloud billing. **As of 2026-08-17 this no longer applies to production traffic**: both parsers run inside `fastapi-ai-engine`, go through the gateway, and appear in the ledger as the `CV_Parser` / `JD_Parser` modules. Only calls made directly against the still-running standalone containers remain invisible.
- `x-litellm-call-id` is **not** `LiteLLM_SpendLogs.request_id`; use it for tracing, not as a join key.

### Querying it

On PROD, use the read-only helper `/home/ubuntu/scripts/prod-aicost-query.sh` on the builder box (140.245.25.134). It targets the **live PG16 host `10.0.6.104`** and wraps every query in `BEGIN READ ONLY … ROLLBACK`. **Do not use `prod-readonly-query.sh`** for this — it still points at `10.0.2.105`, the frozen pre-cutover PG14 box, which has no `ai_usage` schema.

The **AI Cost Analyst** agent in the OliBot dashboard's Agents tab wraps all of the above conversationally: per-candidate, per-corporate-drive, per-institute and per-module spend, cost per completed candidate, and cost-efficiency comparisons. It is PROD-scoped and read-only (`whatsapp-engineer/agents/ai-cost-analyst/`).
