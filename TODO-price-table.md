# TODO — the hardcoded price table, and the constraint that produced it

**Not urgent, and not to be left in the code either.** `src/llm.py:PRICE_TABLE`
is a hand-maintained dict of USD per million input tokens. It exists because of
one over-tight sentence in the v0.3.0 spec, it is already wrong, and the fix is
small. Written 2026-09-22, after v0.3.0 shipped.

---

## What actually caused it, which is not what it looks like

**It was not the one-seam rule.** The human's requirement was that model calls
not be scattered — that there be a single place that knows how to reach a
model, the way `src/markdown.py` is the one pandoc seam. That requirement is
correct, is what `src/llm.py` implements, and is held by a grep test. Nothing
about it forbids a second endpoint.

**It was guarantee 1.** The spec wrote both of these, four hundred lines apart:

> With the switch, **no API call happens**. Local tokenisation counts what
> would be sent and prints it; with `--model`, the price per million tokens is
> **fetched** and multiplied.

> 1. **`--cost-calculation` makes no network call**, with or without
>    `--model`. Sabotage: point the endpoint at a closed port and confirm it
>    still exits 0.

Both cannot hold: fetching a price is a network call however free it is. The
implementing agent found the contradiction, said so, and sided with the
guarantee — which was the right call, because the guarantee had a test behind
it and the prose did not. `docs/decisions.md`, "`--cost-calculation` prices
from a static table, never a fetch", records that reasoning and the accepted
staleness cost.

So this is not a mistake anyone made. It is a specification that said two
things, resolved in the safe direction, exactly as it should have been. The
resolution is what needs revisiting, not the judgement.

## The cost is no longer hypothetical

Measured 2026-09-22 against the live OpenRouter model list, **five days** after
the table was written from that same source:

| model | table | live |
|---|---|---|
| `deepseek/deepseek-chat` | 0.26 | **0.32** |

One of eight entries moved 23% in five days. The other seven still match. That
is the shape of the problem: it does not fail, it quietly answers a
cost question wrong, and nothing in the tool can tell.

## Two facts that make this easier than it looks

**`GET https://openrouter.ai/api/v1/models` requires no authentication.**
Verified 2026-09-22: HTTP 200 with no `Authorization` header at all. So
fetching prices needs no credential, cannot spend money, and does not depend
on the user having configured a key. That removes most of what would otherwise
make a fetch objectionable.

**It is one GET returning every model's prices**, so a single call prices any
`--model` the user names, including ones no table would have anticipated —
which is the case the table serves worst today.

## What must not change

**Guarantee 2: the suites never make a network call.** This is currently a
real property, not an assertion — it was verified by patching
`socket.connect` to raise on every non-loopback address and confirming all 26
suites and the whole verify script stayed green. Any design here keeps the
call injectable and keeps the suites offline. This is the constraint with
teeth; guarantee 1 is the one worth reopening.

**`--cost-calculation` must still work with no network at all.** Someone on a
plane asking what a run would cost should get an answer, and the answer should
not become an error. Whatever replaces the table falls back to a committed
price rather than failing.

## Three shapes, none chosen

1. **Relax guarantee 1 to "makes no *billable* call."** Fetch live, fall back
   to the committed table when offline, say which was used. Honest and simple; costs the clean
   "points the endpoint at a closed port and exits 0" sabotage, which would
   need rewriting rather than deleting.
2. **Generate the table, commit it, and guard it with a test** — the same
   shape `tools/schema_tables.py` already has for the whitepaper's appendix,
   which is generated, committed between markers, and held by
   `test_grammar.py` against what the generator produces. A
   `tools/refresh_prices.py` fetches `/api/v1/models` and writes the table;
   the output is committed, so it is versioned, diffable and reviewable, and
   **a price move shows up as a line in a commit instead of vanishing into a
   cache**. The `0.26 -> 0.32` above would have been visible. A test can hold
   that the committed table parses and covers the default model; it cannot
   hold that it is *fresh*, because that needs a network call and the suites
   may never make one. Refreshing becomes a step in the release procedure, the
   way freezing the whitepaper already is.
3. **A connection object that fetches at construction** — the human's own
   sketch. Prices are an attribute of the thing that knows how to reach the
   provider, which is where they belong conceptually. Needs care that
   `--cost-calculation` without `--model` never constructs one, or guarantee 1
   dies as a side effect of an import.

**Option 2 keeps every existing guarantee; option 3 is the better runtime
design.** They are not exclusive — the connection object can fall back to the
generated table when offline.

*A runtime disk cache was considered and dropped.* Writing fetched prices to a
cache file under `.compost/` or `~/.cache/` looks like the smallest change and
is not: it would be the **first piece of tool state living outside a base**, in
a project whose stated property is that there is no environment variable and no
config file, so a base cannot be half-configured. Prices under `.compost/`
would also make them part of the knowledge base, which they are not. Option 2
gets the same offline guarantee with no new state at all.

## Measure before designing, as always

- **How often do prices actually move?** One sample of one drift over five days
  is not a rate. Poll the models list daily for a fortnight before deciding how
  often a refresh has to run — otherwise the cadence is a guess wearing a
  number, and under option 2 it is also a question about how often somebody has
  to remember to do it.
- **How wrong is the whole estimate anyway?** The token count is already
  explicitly an estimate — no offline exact tokenizer exists for the model
  families this project targets, which is why `--cost-calculation` labels it.
  A price correct to the cent multiplied by a token count correct to ±20%
  buys nothing. **If the token estimate dominates the error, this whole TODO
  is worth less than it looks**, and that is the first thing to check.

## Related

- `docs/decisions.md`, "`--cost-calculation` prices from a static table, never
  a fetch" — the original reasoning, still valid for what it decided.
- `docs/decisions.md`, "The classifying model" — why the table carries the
  measured models with their accuracy as comments, which is a second job it is
  doing and which a live fetch does **not** replace. Whatever happens to the
  prices, the record of which models were measured and what they scored has to
  survive somewhere.
- `TODO-ai-call-audit.md` — the audit establishing `src/` had never called a
  model before v0.3.0.
