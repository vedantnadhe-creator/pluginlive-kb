"""LiteLLM custom provider for typed yes/no decisions (Gemini + OpenAI Decisions APIs).

Services call a `pl/<task>` whose modality is "decision" with an ordinary chat
request: the system message is the yes/no question, the user message is the
evidence (text, images, and for Gemini audio). This provider sends it to the deployment's
Decisions API and answers with chat content `{"probability": <0..1>, "model": <deployment>}`, so the
task policy, virtual keys, fallbacks and spend logging stay in the gateway.

Deployments (registered as `pldecision/<model_name>`):
  gemini-decision-1          -> Gemini Decisions API. Served by AI Studio until Vertex AI offers it (Vertex
                                answered 404 on 2026-12-10); see "Moving gemini-decision-1 to Vertex" below.
  openai-decision-<model>    -> POST api.openai.com/v1/decisions, model <model>
  vertex-decision-<model>    -> Vertex AI chat model <model> (structured JSON, thinking off). Vertex has
                                no Decisions API, so a chat model states each probability itself; its
                                numbers are less finely graded than the Decisions API's (re-check the
                                callers' thresholds before making it a primary). Project, location and
                                credentials file come from the deployment's extra_body
                                (vertex_project / vertex_location / vertex_credentials, optional
                                reasoning_effort, default "minimal"); no api_key.
                                Evaluated 2026-12-09 and rejected for proctoring; eval use only.

Moving gemini-decision-1 to Vertex = one edit to its deployment record in the gateway (no code, task or
service change, no restart). The host of the deployment's api_base picks the provider and the login:
  unset / generativelanguage.googleapis.com -> AI Studio, deployment api_key
  [<region>-]aiplatform.googleapis.com      -> Vertex AI, service account from extra_body
  PATCH /model/<id>/update {"litellm_params": {"api_base": "<full Vertex decisions URL>",
    "extra_body": {"image_resolution": "low", "vertex_project": "...", "vertex_credentials": "/app/vertex-sa.json"}}}
Roll back by setting api_base to GEMINI_URL. This assumes Vertex takes the AI Studio request and answer
format; if it differs, only gemini_body / parse_gemini here change.

Several questions about the same evidence in one call (the evidence is billed once, ~49% fewer
tokens for 3 questions about one image): make the system message the JSON
`{"questions": {"<name>": "<question>", ...}}` (1-5 names, [a-z_]); the content then answers
`{"probabilities": {"<name>": p, ...}, "model": <deployment>}`.
Provider keys come from the deployment's api_key. Image detail for Gemini comes
from the deployment's `extra_body.image_resolution` (low|medium|high|ultra_high).

Loaded via `custom_provider_map` in config.yaml and mounted read-only at
/app/pl_decisions.py by ~/litellm/run.sh. Edit here, then restart the gateway.
"""
import json
import time
from urllib.parse import urlsplit

import httpx
import litellm
from litellm.llms.custom_llm import CustomLLM, CustomLLMError

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
GEMINI_HOST = urlsplit(GEMINI_URL).hostname
VERTEX_HOST = "aiplatform.googleapis.com"
OPENAI_URL = "https://api.openai.com/v1/decisions"
OPENAI_PREFIX = "openai-decision-"
VERTEX_PREFIX = "vertex-decision-"
VERTEX_PARAMS = ("vertex_project", "vertex_location", "vertex_credentials")
VERTEX_INSTRUCTIONS = (
    "You answer yes/no questions about the evidence in the user's message (text, images or audio). "
    "For each question give the probability, from 0 to 1, that the true answer is yes: close to 0 when the "
    "evidence clearly says no, close to 1 when it clearly says yes, and in between only as far as the evidence "
    "is genuinely unclear. Reply with JSON only, one number per question key.\n\nQuestions (key: question):\n")
RESOLUTIONS = ("low", "medium", "high", "ultra_high")
# Chat `input_audio` formats Gemini Decisions accepts as audio/<format>; OpenAI Decisions takes no audio.
AUDIO_FORMATS = ("webm", "ogg", "wav", "mp3", "mpeg", "mp4", "m4a", "aac", "flac")
DEFAULT_TIMEOUT = 30.0
MAX_QUESTIONS = 5
NAME_CHARS = set("abcdefghijklmnopqrstuvwxyz_")


def parse_questions(question):
    """{name: question} from a system message: the JSON `{"questions": {...}}` form, or
    {"answer": question} for a plain question (the single-answer contract)."""
    if not question.startswith("{"):
        return {"answer": question}
    try:
        questions = json.loads(question).get("questions")
    except (ValueError, AttributeError) as error:
        raise CustomLLMError(status_code=400, message="Decision questions must be JSON {\"questions\": {...}}") from error
    if (not isinstance(questions, dict) or not 1 <= len(questions) <= MAX_QUESTIONS
            or not all(isinstance(n, str) and n and set(n) <= NAME_CHARS and n != "answer" for n in questions)
            or not all(isinstance(q, str) and q.strip() for q in questions.values())):
        raise CustomLLMError(status_code=400, message="Decision questions need 1-%d [a-z_] names with text" % MAX_QUESTIONS)
    return questions


def split_messages(messages):
    """(question, parts) from a chat request: system text is the question,
    user content parts (text + image data URLs / https URLs) are the evidence."""
    question = " ".join(m["content"] for m in messages
                        if m.get("role") in ("system", "developer") and isinstance(m.get("content"), str)).strip()
    parts = []
    for message in messages:
        if message.get("role") != "user":
            continue
        content = message.get("content")
        if isinstance(content, str):
            parts.append({"type": "text", "text": content})
            continue
        for part in content or []:
            if part.get("type") == "text" and part.get("text"):
                parts.append({"type": "text", "text": part["text"]})
            elif part.get("type") == "image_url":
                url = part["image_url"]["url"] if isinstance(part.get("image_url"), dict) else part.get("image_url")
                parts.append({"type": "image", "url": url})
            elif part.get("type") == "input_audio":
                audio = part.get("input_audio") if isinstance(part.get("input_audio"), dict) else {}
                if not audio.get("data") or audio.get("format") not in AUDIO_FORMATS:
                    raise CustomLLMError(status_code=400, message="input_audio needs base64 data and a supported format")
                parts.append({"type": "audio", "data": audio["data"], "mime_type": "audio/" + audio["format"]})
            else:
                raise CustomLLMError(status_code=400, message="Decision tasks accept only text, image and audio input")
    if not question:
        raise CustomLLMError(status_code=400, message="Decision task needs the question as a system message")
    if not parts:
        raise CustomLLMError(status_code=400, message="Decision task needs user input")
    return question, parts


def _data_url(url):
    """(mime_type, base64) for a data URL, else None."""
    if not url.startswith("data:") or ";base64," not in url:
        return None
    header, data = url.split(",", 1)
    return header[5:].split(";")[0], data


def gemini_body(model, questions, parts, resolution):
    blocks = []
    for part in parts:
        if part["type"] == "text":
            blocks.append({"type": "text", "text": part["text"]})
            continue
        if part["type"] == "audio":
            blocks.append({"type": "audio", "data": part["data"], "mime_type": part["mime_type"]})
            continue
        inline = _data_url(part["url"])
        block = ({"type": "image", "data": inline[1], "mime_type": inline[0]} if inline
                 else {"type": "image", "uri": part["url"]})
        if resolution:
            block["resolution"] = resolution
        blocks.append(block)
    return {"model": model, "input": blocks,
            "questions": {name: {"type": "noul", "instructions": q} for name, q in questions.items()}}


def openai_body(model, questions, parts):
    if any(p["type"] == "audio" for p in parts):
        raise CustomLLMError(status_code=400, message="OpenAI Decisions accepts no audio input")
    content = [{"type": "input_text", "text": p["text"]} if p["type"] == "text"
               else {"type": "input_image", "image_url": p["url"]} for p in parts]
    return {"model": model, "input": [{"role": "user", "content": content}],
            "questions": [{"type": "predicate", "name": name, "instructions": q} for name, q in questions.items()]}


def parse_gemini(payload):
    answers = payload.get("answers") or {}
    tokens = (payload.get("usage") or {}).get("total_input_tokens") or 0
    return {name: (a or {}).get("noul") for name, a in answers.items()}, tokens


def parse_openai(payload):
    answers = payload.get("answers") or []
    if any(a.get("type") == "refusal" for a in answers):
        raise CustomLLMError(status_code=502, message="Decision refused by provider")
    tokens = (payload.get("usage") or {}).get("input_tokens") or 0
    return {a.get("name"): a.get("probability") for a in answers}, tokens


def is_vertex_url(url):
    """True for Vertex AI, False for AI Studio. Any other address is refused, so a mistyped
    api_base can never receive candidate evidence or a provider credential."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme == "https" and (host == VERTEX_HOST or host.endswith("-" + VERTEX_HOST)):
        return True
    if parts.scheme == "https" and host == GEMINI_HOST:
        return False
    raise CustomLLMError(status_code=500, message="Decision deployment api_base is not a Google Gemini endpoint")


async def vertex_token(extra):
    """Access token for the deployment's service account (LiteLLM caches and refreshes it)."""
    if not extra.get("vertex_project") or not extra.get("vertex_credentials"):
        raise CustomLLMError(status_code=500, message="Vertex decision endpoint needs vertex_project/vertex_credentials in extra_body")
    from litellm.llms.vertex_ai.vertex_llm_base import VertexBase
    global _vertex_auth
    _vertex_auth = _vertex_auth or VertexBase()
    try:
        token, _ = await _vertex_auth._ensure_access_token_async(
            credentials=extra["vertex_credentials"], project_id=extra["vertex_project"], custom_llm_provider="vertex_ai")
    except Exception as error:  # unreadable key file, revoked key, Google auth down: let the router fall back
        raise CustomLLMError(status_code=502, message="Vertex login failed: %s" % type(error).__name__) from error
    return token


_vertex_auth = None


def provider_request(model_name, api_key, questions, parts, resolution, url=GEMINI_URL, token=None):
    """(url, headers, body, parser) for one deployment. url/token apply to Gemini only:
    a token means the Vertex endpoint, otherwise AI Studio with the deployment's key."""
    if model_name.startswith("gemini-"):
        return (url, {"Authorization": "Bearer " + token} if token else {"x-goog-api-key": api_key},
                gemini_body(model_name, questions, parts, resolution), parse_gemini)
    if model_name.startswith(OPENAI_PREFIX):
        return (OPENAI_URL, {"Authorization": "Bearer " + api_key},
                openai_body(model_name[len(OPENAI_PREFIX):], questions, parts), parse_openai)
    raise CustomLLMError(status_code=400, message="Unknown decision deployment")


def vertex_request(questions, messages):
    """(messages, response_format) asking a Vertex chat model for one probability per question.
    The user messages (the evidence) pass through unchanged; LiteLLM converts images and audio."""
    listing = "\n".join("%s: %s" % (name, question) for name, question in questions.items())
    schema = {"type": "object", "properties": {name: {"type": "number"} for name in questions},
              "required": list(questions), "additionalProperties": False}
    return ([{"role": "system", "content": VERTEX_INSTRUCTIONS + listing},
             *[m for m in messages if m.get("role") == "user"]],
            {"type": "json_schema", "json_schema": {"name": "decision", "strict": True, "schema": schema}})


def parse_vertex(response):
    """({name: probability}, prompt tokens, completion tokens) from a Vertex chat response."""
    try:
        answers = json.loads(response.choices[0].message.content or "")
    except (ValueError, AttributeError, IndexError, TypeError) as error:
        raise CustomLLMError(status_code=502, message="Vertex decision returned no JSON") from error
    if not isinstance(answers, dict):
        raise CustomLLMError(status_code=502, message="Vertex decision returned no JSON object")
    usage = getattr(response, "usage", None)
    return answers, getattr(usage, "prompt_tokens", 0) or 0, getattr(usage, "completion_tokens", 0) or 0


async def vertex_decide(model_name, messages, questions, extra, seconds):
    if any(not extra.get(name) for name in VERTEX_PARAMS):
        raise CustomLLMError(status_code=500, message="Vertex decision deployment needs %s in extra_body" % "/".join(VERTEX_PARAMS))
    chat, response_format = vertex_request(questions, messages)
    try:
        response = await litellm.acompletion(
            model="vertex_ai/" + model_name[len(VERTEX_PREFIX):], messages=chat, response_format=response_format,
            temperature=0, reasoning_effort=extra.get("reasoning_effort", "minimal"), max_tokens=1024,
            timeout=seconds, num_retries=0,
            **{name: extra[name] for name in VERTEX_PARAMS})
    except litellm.Timeout as error:
        raise CustomLLMError(status_code=408, message="Vertex decision timed out") from error
    except Exception as error:  # provider/auth/quota: surface the status so the router falls back
        status = getattr(error, "status_code", None)
        # Like the Decisions path: a provider 4xx is our 502 so the router still tries the fallback.
        raise CustomLLMError(status_code=status if isinstance(status, int) and status >= 500 else 502,
                             message="Vertex decision error: %s" % str(error)[:300]) from error
    return parse_vertex(response)


def _valid(p):
    return isinstance(p, (int, float)) and not isinstance(p, bool) and 0 <= p <= 1


def to_response(model_response, model_name, questions, answers, tokens, completion_tokens=0):
    """answers = {name: probability}; every asked question must have a valid one."""
    if not all(_valid(answers.get(name)) for name in questions):
        raise CustomLLMError(status_code=502, message="Decision provider returned no probability")
    # The response model can echo the task alias, so the answering deployment travels in the content.
    content = ({"probability": float(answers["answer"])} if list(questions) == ["answer"]
               else {"probabilities": {name: float(answers[name]) for name in questions}})
    model_response.choices[0].message.content = json.dumps({**content, "model": model_name})
    model_response.choices[0].finish_reason = "stop"
    model_response.model = model_name
    model_response.created = int(time.time())
    usage = litellm.Usage(prompt_tokens=int(tokens), completion_tokens=int(completion_tokens),
                          total_tokens=int(tokens) + int(completion_tokens))
    setattr(model_response, "usage", usage)
    return model_response


class DecisionProvider(CustomLLM):
    async def acompletion(self, model, messages, api_base, custom_prompt_dict, model_response, print_verbose,
                          encoding, api_key, logging_obj, optional_params, acompletion=None, litellm_params=None,
                          logger_fn=None, headers={}, timeout=None, client=None):
        model_name = model.split("/")[-1]
        extra = (optional_params or {}).get("extra_body") or {}
        seconds = float(timeout) if isinstance(timeout, (int, float)) else DEFAULT_TIMEOUT
        if model_name.startswith(VERTEX_PREFIX):
            questions = parse_questions(split_messages(messages)[0])
            answers, tokens, completion_tokens = await vertex_decide(model_name, messages, questions, extra, seconds)
            return to_response(model_response, model_name, questions, answers, tokens, completion_tokens)
        gemini_url = (model_name.startswith("gemini-") and api_base) or GEMINI_URL
        on_vertex = is_vertex_url(gemini_url)
        if not api_key and not on_vertex:
            raise CustomLLMError(status_code=500, message="Decision deployment has no provider key")
        resolution = extra.get("image_resolution")
        if resolution is not None and resolution not in RESOLUTIONS:
            raise CustomLLMError(status_code=500, message="Invalid image_resolution on decision deployment")
        question, parts = split_messages(messages)
        questions = parse_questions(question)
        token = await vertex_token(extra) if on_vertex else None
        url, auth, body, parse = provider_request(model_name, api_key, questions, parts, resolution, gemini_url, token)
        try:
            async with httpx.AsyncClient(timeout=seconds) as http:
                reply = await http.post(url, headers={**auth, "Content-Type": "application/json"}, json=body)
        except httpx.TimeoutException as error:
            raise CustomLLMError(status_code=408, message="Decision provider timed out") from error
        except httpx.HTTPError as error:
            raise CustomLLMError(status_code=503, message="Decision provider unreachable") from error
        if reply.status_code != 200:
            # Provider text can name the policy that blocked an image; never the key.
            raise CustomLLMError(status_code=502 if reply.status_code < 500 else reply.status_code,
                                 message="Decision provider error %s: %s" % (reply.status_code, reply.text[:300]))
        answers, tokens = parse(reply.json())
        return to_response(model_response, model_name, questions, answers, tokens)

    def completion(self, *args, **kwargs):
        raise CustomLLMError(status_code=400, message="Decision tasks are served asynchronously only")


decision_handler = DecisionProvider()
