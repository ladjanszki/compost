# TODO — what `--cost-calculation` gets wrong, and which half is worth fixing

**Two numbers feed a cost estimate: a token count and a price. Both are wrong,
and measured 2026-09-22 the token count is the one that matters.** This file
started out arguing for fetching prices. Measuring reversed it.

---

## Decided: the price table stays hand-maintained

**No fetching machinery.** The human's call, 2026-09-22, and the measurement
below supports it — chasing price precision while the token count carries a
larger and less predictable error is polishing the wrong number.

`src/llm.py:PRICE_TABLE` goes stale: `deepseek/deepseek-chat` moved 0.26 →
0.32 within five days of the table being written from the live list, one entry
of eight, 23%. **Refresh it by hand when a price matters.** `GET
https://openrouter.ai/api/v1/models` needs no authentication — verified, HTTP
200 with no `Authorization` header — so checking is one `curl` and no
credential.

The table's second job must survive any change: it carries the four measured
models with their accuracy as comments, and no live fetch reproduces that. See
`docs/decisions.md`, "The classifying model".

*Considered and dropped:* a live fetch (breaks guarantee 1); a runtime disk
cache (would be the first tool state living outside a base, in a project whose
stated property is that there is no config file); a generated-and-committed
table on the `tools/schema_tables.py` pattern (sound, but machinery for the
smaller error).

## The token count is the larger error, and no constant fixes it

`estimate_tokens` is `len(text) / 4`. Measured against real
`usage.prompt_tokens` returned by OpenRouter for `google/gemini-3.8-flash`, on
prompts built by the real `--cost-calculation` code path:

| material | implied chars/token | `chars/4` error |
|---|---|---|
| prose-only corpus documents | **3.64** | **−9.0%** |
| mixed prose and code-heavy documents | **4.20** | **+5.0%** |

**The sign flips with the material.** A 14-point swing between two samples of
the same corpus means this is not a bias to correct but a dependence on what is
being counted.

**Refitting the constant makes it worse.** A divisor of 3.64, fitted to the
first sample, gives **+15.4%** on the second against `chars/4`'s +5.0%. Any
single constant is overfitted to whatever was measured last, which is why no
new one is recommended here.

## A real tokenizer fixes the stability, not the accuracy

Seven samples, 154,611 characters, 36,817 real tokens:

| estimator | aggregate error | worst batch | spread across batches |
|---|---|---|---|
| `chars/4` (shipped) | +5.0% | −11.6% | **20.4 pp** |
| `chars/3.64` (refitted) | +15.4% | +19.6% | 22.5 pp |
| `tiktoken` `o200k_base` | −5.4% | −7.7% | **3.0 pp** |
| `tiktoken` `cl100k_base` | −5.6% | −7.6% | 2.7 pp |

**tiktoken is not more accurate at the mean.** It is an OpenAI BPE and the
default model is Gemini, so it cannot be exact. It is **consistent**: a stable
−5.4% across material that swings `chars/4` by twenty points. A stable bias is
correctable by one multiplier; an unstable one is not. With a ×1.057 correction
the aggregate goes to roughly zero and the worst batch to about ±2%.

That is the argument for a dependency, and for a number whose whole job is to
be trusted before spending money it is a good one. It is not the argument that
was expected, so: **the win is predictability, not precision.**

## The obstacle is packaging, not principle

**`tiktoken` downloads its vocabulary on first use and fails without a
network.** Verified 2026-09-22 against a `socket.connect` block proven live:

- cold cache, network blocked → `RuntimeError: BLOCKED`, from
  `openaipublic.blob.core.windows.net`
- warm cache, network blocked → works

So a bare `pip install tiktoken` breaks **guarantee 1** (`--cost-calculation`
makes no network call) and **guarantee 2** (the suites never make one) on any
clean machine — and guarantee 2 is currently a real property, verified by
patching `socket.connect` and watching the whole board stay green.

Fixable; every option is about where the vocabulary lives.

1. **Vendor the BPE file** and load it via `tiktoken.Encoding` rather than
   `get_encoding`. Costs a few MB in the repository and a provenance note; buys
   a hard offline guarantee.
2. **HuggingFace `tokenizers`** with a tokenizer JSON committed beside it —
   same trade, and it can carry a tokenizer matching the model family rather
   than an OpenAI one.
3. **Ship nothing; degrade explicitly.** Use a tokenizer if it is importable
   *and* loads offline, else `chars/4`, and have `--cost-calculation` say which
   it used. Keeps `dependencies = []` true and makes the better number
   available to anyone who installs the extra.

**Option 3 costs nothing and is honest**, and is the recommended start: the
flag already labels its output an estimate, so labelling *which* estimate is a
small extension of what exists.

## Tokenizer endpoints exist, and do not help here

Anthropic publishes `POST /v1/messages/count_tokens`; Google publishes
`countTokens`. Both are exact and free — and both are **network calls**, which
is the one thing `--cost-calculation` promises never to make, and both are
**provider-specific**, so honouring them means an integration per model family
inside a seam whose whole point is to be one. A cost estimate does not justify
that. Written down so the question is not reopened without this paragraph.

## What to do, in order

1. **Nothing, while nobody acts on the estimate.** The flag answers "what would
   this cost before I run it", and a pass over the human's whole base is about
   $0.50. At that scale a 10% error changes no decision. **This is worth doing
   when the numbers get big enough to act on**, and that trigger has not fired.
2. When it does: option 3, with the correction factor **re-measured** rather
   than copied from this file. Seven samples on one model shows the shape; it
   does not pin a multiplier.
3. Leave the price table alone unless a specific price is known to be wrong.

## Related

- `docs/decisions.md`, "`--cost-calculation` prices from a static table, never
  a fetch" — the original reasoning, still standing.
- `docs/decisions.md`, "The classifying model" — the accuracy record the table
  carries as comments, which outlives any change to how prices are obtained.
- `TODO-ai-call-audit.md` — the audit establishing `src/` had never called a
  model before v0.3.0.
