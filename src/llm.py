#!/usr/bin/env python3
"""
llm.py — the one seam. Everything in this project that reaches a model goes
through here, and nothing else may (`docs/version-decisions.md`, "the first LLM call in
this project" — guarantee 14, a grep test the same shape as `READER`'s).

`ask()` is the only function that performs a network call, and it is always
handed to a caller as an injectable parameter — `tools/loop.py`'s own `ask=`
is the shape this borrows — so the test suites never touch the network
(guarantee 2). `ENDPOINT` and `MODEL` are each defined exactly once, held to
that by a grep test the same way `READER` already is in `markdown.py`.

Stdlib only: `urllib.request` and `json`. `pyproject.toml`'s
`dependencies = []` stays true (decision 5, 2026-09-11) — `requests` would
save a few lines and cost the one property this project has defended even for
`jsonschema`.
"""
import json
import os
import re
import urllib.error
import urllib.request

ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

# Measured 2026-09-17 against 2,207 Wikipedia fragments with ground truth, in
# two arms -- headings kept and headings stripped. The table is in
# docs/decisions.md. The short version: gpt-4o-mini, the first default, was
# the worst of four models tested. It had 12 of 13 batches rejected and scored
# 39.3% page accuracy once headings were removed; gemini-3.8-flash had 0
# rejected and scored 99.4%, matching claude-opus-5 at a sixth of the price.
#
# The release's own working hypothesis -- "semantic categorisation will not
# need the most expensive models" -- is confirmed, but with a floor under it:
# two cheap models were below the bar and this one is at it. Changing this
# constant without re-running that measurement is how the floor gets lost.
MODEL = "google/gemini-3.8-flash"

TIMEOUT_S = 180
MAX_RETRIES = 3

# The models that pass the measurement above are reasoning models: they spend
# output tokens on a reasoning trace before answering. Two consequences, both
# of which broke the sweep that produced the table.
#
# Without a cap, a 100-fragment answer can be truncated -- the response comes
# back with `content: null` and `finish_reason: "length"`, and the old code
# returned that None straight to the caller, which died inside
# `_parse_response` with an opaque AttributeError far from the cause.
#
# `reasoning: {"exclude": True}` asks the provider not to bill or return the
# trace. This layer wants a label, not an argument for it.
MAX_OUTPUT_TOKENS = 8000


class LLMError(RuntimeError):
    """A call that came back, but with nothing usable in it.

    Separate from the transport failures `ask` retries: a refusal, a
    truncation, or a response shaped differently than expected is not worth
    retrying and must name what it saw, so the caller is not left guessing.
    """

def models_url() -> str:
    """The models list, derived from `endpoint()` so the test override moves
    both. Unauthenticated: verified 2026-09-22, HTTP 200 with no
    `Authorization` header, so this spends nothing and needs no key."""
    return endpoint().rsplit("/chat/completions", 1)[0] + "/models"


def fetch_prices(timeout: int = 15) -> dict:
    """`model id -> USD per million input tokens`, live.

    **There is no price table.** A hardcoded one is a number that goes stale
    without saying so: `deepseek/deepseek-chat` moved 0.26 -> 0.32 within five
    days of one being written from this same endpoint. One free, keyless GET
    removes the whole class of problem, and prices every model the operator
    might name rather than the handful somebody remembered to list.
    """
    req = urllib.request.Request(
        models_url(), headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    out = {}
    for m in data.get("data", []):
        try:
            out[m["id"]] = float(m["pricing"]["prompt"]) * 1_000_000
        except (KeyError, TypeError, ValueError):
            continue        # a model that does not price its prompt tokens
    return out


class Connection:
    """One short-lived object that knows how to reach the provider.

    It fetches prices when it is built and multiplies at call time. Because
    it does not outlive the command that made it, "at construction" and
    "live" are the same thing, and there is no cache to go stale, no refresh
    to remember and no state on disk.

    `fetch` is injectable for exactly the reason `ask` is: the suites never
    touch the network (guarantee 2), and that is verified from outside by
    patching `socket.connect` rather than trusted.
    """

    def __init__(self, model: str | None = None, api_key: str | None = None,
                 fetch=None):
        self.model = model or MODEL
        self.api_key = api_key
        self.prices: dict = {}
        self.price_error: str | None = None
        try:
            self.prices = (fetch or fetch_prices)()
        except Exception as e:      # offline is not an error here
            self.price_error = f"{type(e).__name__}: {e}"

    def price_of(self, model: str | None = None):
        """USD per million input tokens, or None if the list did not name it
        (or could not be fetched). None is a reportable answer, never a
        guess."""
        return self.prices.get(model or self.model)

    def ask(self, system: str, user: str) -> str:
        return ask(system, user, self.model, self.api_key)


def endpoint() -> str:
    """`ENDPOINT`, unless `COMPOST_LLM_ENDPOINT` overrides it.

    The override exists for exactly one caller: the verify script's
    guarantee-1 check points this at a closed port to prove
    `--cost-calculation` cannot reach the network even if something upstream
    of it tried. Nothing else should ever set this.
    """
    return os.environ.get("COMPOST_LLM_ENDPOINT", ENDPOINT)


def ask(system: str, user: str, model: str | None = None,
        api_key: str | None = None) -> str:
    """One OpenRouter chat completion. Returns the assistant's text.

    Never called by a suite (guarantee 2) — a suite that needs a model
    response reads a canned fixture and injects a fake `ask=` instead.
    """
    key = api_key or os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set — read it from the environment "
            "at the point of use, never store it (CLAUDE.md)")
    body = json.dumps({
        "model": model or MODEL,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "temperature": 0,
        "max_tokens": MAX_OUTPUT_TOKENS,
        "reasoning": {"exclude": True},
    }).encode("utf-8")
    req = urllib.request.Request(
        endpoint(), data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"})
    last_err: Exception | None = None
    for _ in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
                data = json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            last_err = e                      # transport: worth retrying
            continue
        # Everything below is a response that arrived. Retrying it would just
        # buy the same answer again, so each of these raises instead.
        try:
            choice = data["choices"][0]
        except (KeyError, IndexError, TypeError):
            raise LLMError(
                f"{model or MODEL} returned no choices: {str(data)[:200]}")
        text = (choice.get("message") or {}).get("content")
        if isinstance(text, str) and text.strip():
            return text
        raise LLMError(
            f"{model or MODEL} returned no usable text "
            f"(finish_reason={choice.get('finish_reason')!r}). A reasoning "
            f"model truncated at MAX_OUTPUT_TOKENS={MAX_OUTPUT_TOKENS} "
            f"returns this; a smaller --batch-size is the usual fix.")
    raise LLMError(f"llm call failed after {MAX_RETRIES} attempts: {last_err}")


def key_usage(api_key: str | None = None) -> dict:
    """`GET /api/v1/key` — costs nothing, reports `usage` and
    `limit_remaining`. Not gated behind any injectable seam: it is read-only
    and free, the same standing `--cost-calculation` itself has, but it is
    still routed through this module because it is still a network call.
    """
    key = api_key or os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    # Derived from endpoint(), not hardcoded: the override exists so a test
    # can point every call in this module somewhere closed, and a second
    # literal URL here would quietly escape it.
    base = endpoint().rsplit("/chat/completions", 1)[0]
    req = urllib.request.Request(
        f"{base}/key", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
        return json.loads(r.read().decode("utf-8"))["data"]


# The split a GPT-family BPE performs *before* merging pairs. Counting these
# is not tokenising -- merges only ever reduce the count -- but it tracks the
# real number far more steadily than any character count does, because it
# reacts to word and punctuation structure rather than to length alone.
_PRETOKEN = re.compile(
    r"'s|'t|'re|'ve|'m|'ll|'d| ?[A-Za-z]+| ?\d+| ?[^\sA-Za-z\d]+|\s+",
    re.UNICODE)

# Pre-tokens are fewer than real tokens; measured 2026-09-22 the ratio is
# 1.055. Unlike a characters-per-token divisor this transfers, and the
# difference is the whole point: a scale factor on a *stable* estimator
# generalises, one on an unstable estimator only fits the last thing measured.
_PRETOKEN_TO_TOKEN = 1.055


def estimate_tokens(text: str) -> int:
    """A rough, offline, always-labelled estimate of the token count.

    **This was `len(text) / 4` until 2026-09-22, and that was not merely
    imprecise -- its error changed sign with the material.** Measured against
    real `usage.prompt_tokens` from OpenRouter for the default model, on
    prompts built by the real `--cost-calculation` path: prose-only corpus
    documents imply 3.64 characters per token, so `len/4` undercounts by
    9.0%; mixed prose and code imply 4.20, so it overcounts by 5.0%. There is
    therefore no better divisor to pick -- refitting to 3.64 makes the second
    sample worse, at +15.4%.

    Counting BPE pre-tokens instead and scaling once gives, on **held-out**
    material with the factor carried over unchanged: -0.7% aggregate, -3.2%
    worst batch, 3.5 points of spread, against `len/4`'s +4.7%, +6.7% and
    8.9. That held-out check is what says the constant generalises rather
    than fits.

    **No dependency, deliberately.** `tiktoken` was measured and is no better
    for this: it is an OpenAI BPE while the default model is Gemini, so it
    cannot be exact either, landing at a stable -5.4%. It would cost 4.6 MB
    installed plus a 1.6-3.4 MB vocabulary that it downloads on first use --
    and that download fails offline, which would break guarantee 2 on a clean
    machine. Six lines of `re` get the same stability for nothing.

    Still an estimate, and every caller must label it as one: no offline
    *exact* count is available for the model families this project targets.
    `docs/decisions.md`, "The token estimate counts pre-tokens" and "Prices
    are fetched, not tabled", carry the measurements; `TODO.md`, "The cost
    estimate" carries only the trigger for revisiting them.
    """
    return max(1, round(len(_PRETOKEN.findall(text)) * _PRETOKEN_TO_TOKEN))
