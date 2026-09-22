# TODO — the token count in `--cost-calculation`

**The price half is done; this is what is left.** A cost estimate is a token
count times a price. Prices are now fetched live (`src/llm.py:Connection`), so
what remains is the token count — and measured 2026-09-22 it is the larger and
far less predictable error of the two.

---

## What the token count does now

`estimate_tokens` is `len(text) / 4`. Measured against real
`usage.prompt_tokens` returned by OpenRouter for `google/gemini-3.8-flash`, on
prompts built by the actual `--cost-calculation` code path:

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

**The win would be predictability, not precision.** For a number whose whole
job is to be trusted before spending money, that is the right kind of win — but
see the trigger below.

## The obstacle is packaging, not principle

**`tiktoken` downloads its vocabulary on first use and fails without a
network.** Verified 2026-09-22 against a `socket.connect` block proven live:

- cold cache, network blocked → `RuntimeError: BLOCKED`, from
  `openaipublic.blob.core.windows.net`
- warm cache, network blocked → works

A bare `pip install tiktoken` would therefore break **guarantee 2** — the
suites never make a network call — on any clean machine, and guarantee 2 is a
real property here, verified by patching `socket.connect` and watching the
whole board stay green. It would *not* break guarantee 1 any more, since that
now forbids a completion rather than all traffic.

Every option is about where the vocabulary lives:

1. **Vendor the BPE file** and load it via `tiktoken.Encoding` rather than
   `get_encoding`. Costs a few MB in the repository and a provenance note; buys
   a hard offline guarantee.
2. **HuggingFace `tokenizers`** with a tokenizer JSON committed beside it —
   same trade, and it can carry a tokenizer matching the model family rather
   than an OpenAI one.
3. **Ship nothing; degrade explicitly.** Use a tokenizer if it is importable
   *and* loads offline, else `chars/4`, and have `--cost-calculation` say which
   it used. Keeps `dependencies = []` true.

**Option 3 costs nothing and is honest**, and is the recommended start — the
flag already labels its output an estimate, so labelling *which* estimate is a
small extension of what exists.

## Tokenizer endpoints exist, and do not help

Anthropic publishes `POST /v1/messages/count_tokens`; Google publishes
`countTokens`. Both are exact and free. Both are also **provider-specific**, so
honouring them means an integration per model family inside a seam whose whole
point is to be one — and unlike the price list, there is no single endpoint
that answers for every model. A cost estimate does not justify that. Written
down so the question is not reopened without this paragraph.

## The trigger, which has not fired

**Do nothing while nobody acts on the estimate.** The flag answers "what would
this cost before I run it", and a pass over the human's whole base is about
$0.50. At that scale a 10% error changes no decision. Do this when the numbers
get big enough to act on — and **re-measure the correction factor** rather than
copying the one above: seven samples on one model shows the shape, it does not
pin a multiplier.

## Related

- `docs/decisions.md`, "Prices are fetched, not tabled" — why the price half
  went the other way, and what guarantee 1 now means.
- `docs/decisions.md`, "The classifying model" — the ground-truth sweep behind
  the default.
