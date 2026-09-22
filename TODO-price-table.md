# TODO — the cost estimate, and what is left of it

**Mostly done.** A cost estimate is a token count times a price. Both were
wrong when v0.3.0 shipped; both were measured and fixed on 2026-09-22. What is
left is a trigger, not a task.

---

## What was wrong, and what it is now

| | v0.3.0 | now |
|---|---|---|
| price | hardcoded `PRICE_TABLE`, stale within five days (deepseek 0.26 → 0.32, 23%) | fetched live by `llm.Connection` at construction |
| token count | `len(text) / 4`, error changing **sign** with the material | BPE pre-token count × 1.055 |

Both are in `docs/decisions.md`: "Prices are fetched, not tabled" and the
tokeniser measurements below.

## The token estimator, measured

`len/4` was not merely imprecise — its error changed sign with the material,
which is why no divisor fixes it:

| material | implied chars/token | `len/4` error |
|---|---|---|
| prose-only corpus documents | 3.64 | **−9.0%** |
| mixed prose and code | 4.20 | **+5.0%** |

Refitting the divisor to 3.64 made the second sample **worse**, at +15.4% — a
clean demonstration of fitting to the last thing measured.

Counting BPE **pre-tokens** — the split a GPT-family tokeniser performs before
merging — and scaling once by 1.055 instead, on **held-out** material with the
factor carried over unchanged:

| estimator | aggregate | worst batch | spread |
|---|---|---|---|
| `len/4` | +4.7% | +6.7% | 8.9 pp |
| pre-tokens ×1.055 | **−0.7%** | **−3.2%** | **3.5 pp** |

The held-out check is the part that matters: it says the constant
*generalises* rather than fits. A scale factor on a **stable** estimator
transfers; one on an unstable estimator only describes the last sample.

## Why there is no dependency

`tiktoken` was measured and is **not better for this purpose**. It is an
OpenAI BPE while the default model is Gemini, so it cannot be exact either —
it sits at a stable −5.4%, with a 2.7 pp spread against the regex's 3.5.

What it would cost:

- **4.6 MB** installed (`tiktoken` 2.9 MB + `regex` 1.7 MB)
- a vocabulary it **downloads on first use**: `cl100k_base` 1.6 MB raw / 0.7 MB
  gzipped, `o200k_base` 3.4 MB / 1.6 MB
- and that download **fails offline** — verified against a `socket.connect`
  block proven live, a cold cache raises from
  `openaipublic.blob.core.windows.net` — so a bare `pip install` would break
  guarantee 2 on any clean machine

Six lines of `re` get the same stability for none of that. `dependencies = []`
stays true, and it stays true on the merits rather than by stubbornness.

## Tokenizer endpoints: rejected, and for a different reason than prices

Anthropic publishes `POST /v1/messages/count_tokens`; Google publishes
`countTokens`. Both are exact and free. But unlike the price list there is **no
single endpoint that answers for every model**, so honouring them means one
integration per provider family inside a seam whose whole point is to be one.
That is why prices could be fetched and token counts cannot.

## The trigger

**Revisit when an exact count starts mattering**, which it does not yet: a pass
over the human's whole base is about $0.50, and ±4% of that is two cents. If
runs ever get large enough that the estimate drives a decision, the options in
order are (1) re-measure 1.055 on current material, (2) vendor a tokenizer
vocabulary, (3) accept a provider count endpoint and the per-family
integration it brings.

**Re-measure before changing the constant.** Thirteen batches across two
material types is enough to show the shape and not enough to pin a multiplier
for all time.

## Related

- `docs/decisions.md`, "Prices are fetched, not tabled" — the price half, and
  what guarantee 1 now means.
- `docs/decisions.md`, "The classifying model" — the ground-truth sweep behind
  the default model.
