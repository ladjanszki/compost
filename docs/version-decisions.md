# Version decisions

**The reasoning behind each shipped version, version by version.** Renamed
from `roadmap.md` on 2026-12-11, because it had stopped being one: 80% of its
4,226 lines were sections for v0.2.4 through v0.3.0, every one of them tagged
and shipped. That mismatch explains why `src/` cites this file more than any
other — code points at the version section where its rule was argued, which is
the right thing to cite. Only the name was wrong.

**What belongs here:** the measurements a shipped version was decided on, the
alternatives it rejected, and the drafts it overturned. **What does not:** a
plan. Forward-looking work is `TODO.md`; what happened and what it cost is
`CHANGELOG.md`; decisions organised by topic rather than by version are
`docs/decisions.md`. If this file and the changelog disagree, **the changelog
is right and this file is stale.**

**The "What has to be built" and "Guarantees" subsections are gone** — 19 of
them, 957 lines, deleted 2026-12-11. They were briefs for an agent that has
since done the work, so the code and the suites are the answer now. v0.2.7 was
drained entirely into `docs/decisions.md`, "`compost draw` defaults to
`twopi`", which is the worked example of what draining a version looks like.

| release | what it is |
|---|---|
| **v0.2.4** | `schema_version`, edge provenance, and the citation layer with its naming machinery |
| **v0.2.5** | `tools/`, the legacy handle scheme — then the v0.1 migration runs, as a procedure |
| **v0.2.6** | the conversation loop |
| **v0.2.7** | a graph view: DOT always, SVG when graphviz is installed |
| **v0.2.8** | a query layer over the records |
| **v0.2.9** | the view a person can actually read — the v0.1 affordances, restored |
| **v0.2.10** | the index page, and a name you chose |
| **v0.2.11** | the whitepaper — `docs/` revamped into one structured document |
| **v0.2.12** | the grammar, untangled — a JSON Schema replaces the markdown-scraping test |

---

## The governing decision: the tool does not hold your hand

This was decided after a full architecture review of an earlier, much larger
design. That design tried to keep the graph automatically consistent —
declarations, staleness detection, dependency ordering, wholesale rebuilds — and
the review found four states a base could enter and never leave, each escapable
only by hand-editing `.compost/graph/`.

**Two constraints replaced all of it:**

1. **Dependencies are not handled for you.** Nothing infers what must be rebuilt,
   in what order, or whether it is out of date. The person running the tool is
   responsible for running things in the right order.
2. **Deduplication, information preservation across rebuilds and consistency are
   not guaranteed.** Duplicates accumulate. That is the intended behaviour, not a
   defect: *"collect all we can and filter or collapse later"*, and the pattern of
   how duplicates actually accumulate is the input to a dedup design that has not
   been written.

Removing the goal removed every one of the four failure modes with it. What is
left is deliberately bare, and `docs/decisions.md` records the trade in full.

**A consequence to state plainly:** `content_hash` is *evidence for a future
dedup design*, not a mechanism that anything acts on today. Nothing collapses
records automatically. Two things that hash equal both stay.

---

## v0.2.4 — the citation layer, and the naming machinery it needs

### Why this first

`records.citation_edges()` was written, tested in `tests/test_citations.py`, and
**never called by anything in `src/`**. So today a `[-](#guid)` in a digested
document creates no edge and `compost lookup` cannot say what cites a handle.
Everything downstream — the migration, backlinks, concept maps — waits on edges
that are not being minted.

Wiring it is not a one-line call: `_digest` deliberately validates a batch in
isolation (`src/store.py:261`), and a citation points at a guid from an *earlier*
import. Resolution has to run against the whole loaded base, which is a shape
nothing in the codebase has.

### `schema_version`, starting at 1

Every record carries the version of the grammar it conforms to.

```json
{"record": "node", "schema_version": 1, "guid": "…", "type": "Para", …}
```

**On every record**, not per file and not per base: graph filenames carry no
meaning, `load()` moves records between files freely, and a per-record field is
the only form that survives regrouping and lets schema 2 sit beside schema 1
during a migration.

**The field is also read.** `check` asserts that a `schema_version`, when
present, is not greater than the one this tool writes. It cannot fire on any
existing base — absent means 1 — and it fires the first time a newer tool's
records are loaded by an older one, which is the only reason to carry a version
at all. Without it the field would be a comment in JSON.

**Storage cost, measured on the whole change rather than the flattering half:**

| | |
|---|---|
| `schema_version` alone | +5.1% |
| **the whole v0.2.4 record change** | **+27.1% overall, +78.8% on edges** |

An earlier draft published *4.4%*, which measured `schema_version` alone against
a fixture set that has since grown. Edges nearly double, because three fields are
added to a record whose mean size is 213 B. That is accepted — storage is not
being optimised for — but it is accepted with the real number attached.

**Absent means 1**, by definition rather than by guess: schema 1 *is* what
compost has always written, so no existing base needs rewriting. Optional on
read, required on write. That asymmetry is the entire migration.

Everything through v0.2.5 is additive — new node types, new edge types, new
layers, new optional properties — so **the number stays at 1**. A version that
increments every release carries no information.

### Guids stay UUIDv4 — everywhere, always

An earlier design gave *derived* records a UUIDv5 over the relation they state,
so a rebuild would be byte-identical and `Store.load()`'s dedup would collapse it
for free. **That was rejected.** It is a content hash with a uuid-shaped output,
and it resolves duplicates at write time by construction — the thing this project
forbids everywhere else. It would also have made two documents' identical
sentences share machinery they should not share, and it silently discarded
citation multiplicity.

So `docs/record-grammar.md` §2 stands unchanged: *"GUID is a UUIDv4 in every
case. Nothing derives a guid from content, and nothing derives one guid from
another."* And `docs/decisions.md`'s *"A handle is the full UUIDv4"* stays true.

### `content_hash` on edges

Edges gain a `content_hash`, so that two edges stating the same fact are
*findable* later even though neither is collapsed now.

```
content_hash = sha256(canonical(record minus
    {record, guid, schema_version, content_hash, created_at, tool_version}))
```

So it covers `type`, `layer`, `by`, `source`, `destination` — **what the edge
claims**, never when or by what it was written.

That exclusion list is load-bearing and was found the hard way. An earlier
version said "hash all properties"; with `created_at` also a property, the same
citation built twice would hash *differently*, and the entire purpose of the hash
— finding the same fact restated — would have been defeated for exactly the
duplicates being deliberately accumulated. Provenance is framing, not content.

**The node hash and the edge hash are different functions and are not
comparable.** A node's is `sha256(canonical([type, params, content]))` — a
positional array with no exclusion list. An edge's is an object minus six keys.
They share a field name because they answer the same question about different
record shapes, but a query that groups by `content_hash` *across* record kinds is
comparing nothing. `docs/record-grammar.md` §5 states both definitions side by
side for this reason.

**And it does not reach the records that grow fastest.** A `cites` edge into an
`unresolved_citation` placeholder has a fresh placeholder guid every build, so
two builds' edges for the same unresolved citation differ in `destination` and
therefore hash differently. The same fact restated, unfindable. Unresolved
citations are outside the hash's reach, deliberately and permanently.

### `created_at` and `tool_version`

Top-level properties on **every** edge, ingest-time and built alike. Storage is
not being optimised for. On built edges they are the only record of which run
produced what, which is the raw material for the dedup design; on structural
edges they are redundant with the `blob`'s `imported_at` and kept anyway for
uniformity.

### The two new node types

A citation whose target is not in the base cannot become an edge — a dangling
endpoint fails `check` and would take the whole graph down. Previously that fact
had nowhere to live at all: not in the text, not in the graph, only in terminal
output that scrolls away.

```
citing_block            --cites--> placeholder      layer: citation, by: uuid-link
alias("deadbeef-1111…") --names--> placeholder      layer: citation, by: uuid-link
```

```json
{"type":"alias","created_at":"…","tool_version":"0.2.4",
 "params":{"value":"deadbeef-1111-…","scheme":"uuid-link"}}

{"type":"unresolved_citation","created_at":"…","tool_version":"0.2.4"}
```

**Provenance on these two node types is top-level, never inside `params`.** It
would be harmless in `params` for these two, which carry no `content_hash` — and
it would be wrong the first time a hashed type needs provenance, since node
hashing is `canonical([type, params, content])`. Decided once, here, while it is
free.

**These are the only two node types that carry it.** Every edge does,
ingest-time and built alike; every other node does not. That asymmetry is real
and is not settled — see `TODO.md`, *Provenance is on every edge and on only two
node types*. It is deferred to after v0.2.8 on purpose, because widening it
changes every record written from then on and invalidates the storage figures
above, and neither is worth doing mid-plan.

- **`UNCONTAINED` gains both** (`src/records.py:34`). They are entities: pointed
  at, inside nothing, like `file` and `blob`.
- **Neither carries a `content_hash`.** `check`'s ninth assertion requires it to
  be *absent* unless the node has `content` or is in `TEXT_IN_PARAMS`. Adding one
  would fail the board. Group aliases by `params["value"]` instead.
- **One alias and one placeholder per distinct unresolved value per build.** Two
  citations of the same missing handle in one run produce two `cites` edges into
  one placeholder.

**Why the value lives on the alias rather than on the placeholder.** Because
`lookup` resolves a guid, else an alias, and nothing else. Putting a
lookup-worthy string into a node's params would force `lookup` to know what an
`unresolved_citation` is — a type-specific exception in the one mechanism that
should have none. An alias is *any name that leads to a node*, and a placeholder
is a perfectly ordinary thing to name.

**What a placeholder is mostly for, today.** Forensics: which guids the model
hallucinated when writing an answer, which documentation examples parsed as
citations, what was pasted in from another base. Resolution is possible but
uncommon — see below.

### `compost layer`

```
compost layer                        list what can be built
compost layer NAME [--by SCHEME]     build it
```

No verb, because there is only one action — the criterion set when the shape was
chosen: a verb is earned only when the noun does more than one thing. There is no
`drop`, no `list` of what has been built, and no `layer` node declaring anything.
Bare `compost layer` prints the registry, which is static help rather than
bookkeeping.

`compost layer citation` defaults to `--by uuid-link`.

**`layer` is the tool's second writer to `graph/`, and it does not read what it wrote
last time.** Running it twice produces two full sets of citation edges. Neither
is removed. That is the design.

### `layer` reports what it could not resolve

`citation_edges()` returns `(edges, unresolved)` and the second value has never
had a consumer. Since nothing is bookkept, **the build is the only moment the
information exists** — and now it is written into the graph as placeholders as
well as printed:

```
1,204 cites edges  |  3 unresolved -> 3 placeholders
  deadbeef-0000-0000-0000-000000000000
  7f0e91a2-…
```

### `lookup`

- Resolves an **alias** as well as a guid, and says which alias resolved it.
- Returns **all** matches when several aliases share a value, and says how many.
  Choosing one silently is the failure this project keeps finding.
- Reports **incoming citations**. `CLAUDE.md` currently says it "does not say what
  cites it — there is no citation layer yet"; that sentence has to stop being
  true in the release that makes the layer exist.
- **Reports citations that reached a placeholder naming this guid**, labelled
  distinctly. Without this, `lookup <guid>` says *nothing cites this* for a block
  that **is** cited — because the citing edge points at an `unresolved_citation`
  minted before the target existed, and nothing is ever retracted. The reverse
  path is two hops: `alias` nodes whose `value` equals the guid → `names` → the
  `cites` edges into those placeholders.

  This is not the staleness case in the accepted risks below. Staleness is a
  citation nobody built yet; this is one that *was* built, correctly, and is one
  hop away from where a reader will look for it.

### `Graph._rel` keeps the discriminator

`src/records.py:284` indexes edges by **type alone** and `linked()` returns bare
destination guids, so a view calling `linked(g, "cites")` cannot tell a legacy
citation from an exact one — even though `by` is right there on the record. That
is unintentional discarding of information, not a design choice, and it is fixed
here rather than after four layers depend on it.

### No new `check` assertions

Every assertion the earlier design proposed — layer declarations, staleness,
undeclared layers — went with the bookkeeping. `records.check()` gains nothing
except the two `UNCONTAINED` entries, which are a set membership change rather
than an assertion.

### Tests

`tests/test_layer.py`, added to `tests/run.sh`. Properties, sabotage-verified.

1. Building twice produces **two** sets of citation edges, both present — the
   accumulation is the behaviour, and a test asserting it is what stops someone
   "fixing" it later.
2. Those two sets have **equal `content_hash` pairwise** and different guids.
3. `content_hash` ignores `created_at` and `tool_version` — build twice with
   different timestamps, hashes match. *This is the property that caught a real
   contradiction in design; it must exist.*
4. An unresolved citation mints exactly one `alias` and one `unresolved_citation`
   per distinct value, and the `cites` edge points at the placeholder.
5. The graph `check`s clean after a build with unresolved citations — nothing
   dangles.
6. `lookup` by alias value returns the placeholder and names the scheme.
7. `Graph.linked` preserves `by`.

`tests/test_citations.py` gains the case its unit tests cannot reach: a citation
**across documents**, through `digest` then `compost layer citation` — which is
exactly what `_digest`'s batch isolation could never resolve.

---

## v0.2.5 — the legacy handle scheme, and the migration

**No new record types.** The legacy scheme reuses `alias`, `names` and
`unresolved_citation` from v0.2.4 with `by: kg-8hex`. v0.2.4 builds the naming
machinery; this is its second customer.

### The decision this encodes

The v0.1 corpus cites with `{#xxxxxxxx}`. `TODO.md`'s migration plan proposed
rewriting every occurrence to `[-](#<new-guid>)`. **That plan is rejected**, for
three reasons:

1. **It deletes its own evidence.** That plan's own step 1 says the `.dj` files
   are the only record that the old handles ever existed; its step 3 rewrites
   them, leaving the dictionary as the single record of the mapping.
2. **It is the operation CLAUDE.md forbids** — a textual pass deciding which
   `{#x}` occurrences are citations, applied destructively to the one corpus that
   quotes its own syntax constantly.
3. **Lineage.** Conversations in that corpus are *about* eight-character handles
   and *about* the change to link syntax. Rewrite them and those discussions
   reference a format that appears nowhere in the base they live in.

**Nothing is rewritten — not on disk, not at render time.** The old syntax stays
exactly as written; what is added is a way to look it up.

### The ingest route: `pandoc -f djot` → `--as=pandoc-ast`

**Measured against the real corpus**, not a constructed sample. Two earlier drafts
of this section were written from samples that did not match the material, and
both were wrong; the numbers below come from the 23 `.dj` files themselves.

The shape the v0.1 canonization produced:

```
{#376c3ce7 .turn author="human" turn="019ff17b-…"}
:::
{#acd83164}
Now this definitely needs reworking \{#44670084+++\}
```

Two things matter and neither was guessed correctly before:

1. **Every block is wrapped in a div carrying its handle as a djot attribute.**
2. **Inline citations are already escaped** — `\{#…\}`. The canonization did this
   itself, so they are literal text to the djot reader, not attribute syntax.

Through `pandoc -f djot`, the same bytes give:

```
Div  id=376c3ce7  class=turn  author=human  turn=019ff17b-…
  Div  id=acd83164  wrapper=1
    Para: 'Now this definitely needs reworking {#44670084+++}'
```

Turn structure and authorship intact; the old handle is the block's `id`; the
citation survives as text, unescaped.

**Across all 23 files:**

| | |
|---|---|
| files parsed by `-f djot` | **23 / 23** |
| handles assigned in the text, outside code fences | **6,601** |
| of those, surviving `pandoc -f djot` untreated | 5,834 — **767 dropped**, see the dry run |
| distinct ids after `tools/dj_prepare` — the collision check, done | **6,601, zero duplicates** |
| escaped citations surviving as text | 206 |
| bare handles inside fenced code / code spans | 948 / 226 |
| **bare handles in prose — the only loss** | **13** |

**13 occurrences out of ~8,400, about 0.15%**, and several of those sit inside
quoted tool output rather than authored prose. Accepted, with the number
attached. The one-off script can recover them from the `.dj` text if they turn out
to matter.

**Why not `--as=notes`.** A draft switched to the markdown reader on the theory
that it loses nothing. It loses no handles, but it merges the turn attribute line,
the `:::` fence, the first block's handle and the first block's text into a single
paragraph — because none of those four lines has a blank line between them. That
happens at the head of **every** turn, making the dictionary ambiguous for the
first block of each. Djot loses 13 occurrences; markdown mangles ~2,400 turn
heads.

**The dictionary is a direct read of the AST** — 6,601 `(id, block)` pairs, no
text matching, no positional alignment, no folding rule, nothing fuzzy.

### `--by kg-8hex` — shipped in v0.2.5

**Built, and re-measured through the reader rather than the pattern.** Over
`tests/fixtures/notes/` plus the fetched corpus, `records.legacy_handle_refs`
finds **242 occurrences where whole-`Str` equality finds 144** — 98 of them,
40%, lost in silence. The design-time figures below were taken over a smaller
set and reached the same conclusion; both are kept, since the point of the
entry is that the first draft got it wrong by not measuring at all.

`tests/test_layer.py` grew from 8 properties to 16. Two of the new ones passed
their first sabotage and had to be rewritten: one measured the regex instead of
calling the reader, the other ran on a base carrying no legacy handles.


**Match `\{#[0-9a-f]{8}\}` *within* each `Str`, never as whole-`Str` equality.**
Measured over the 18 documents in this repo that carry real v0.1 handles:

```
135 handles are a whole Str exactly     98 are embedded in a larger Str
whole-token recall: 57.9%
missed: '{#aa813aa9}.'  '{#93360c21},'  '{#330f8531}:'  '({#b1c2d3e4}),'
```

An earlier draft specified whole-token equality and would have dropped 42% of
occurrences silently. The surviving citations sit mid-sentence — *"…needs
reworking {#44670084+++}"* — and real prose puts punctuation after them. The
pattern is self-delimiting, so `re.finditer` over a `Str` handles adjacent
punctuation with nothing to assemble.

Every exclusion is **structural**:

| case | excluded because |
|---|---|
| inline code | a `Code` node's text is a bare string at `c[1]`, not a `Str` |
| code block | its text is in `params["text"]`; the walker never reads `TEXT_IN_PARAMS` |
| `{#xxxxxxxx}` | `x` is not in `[0-9a-f]` |

**There is no assignment rule, and there does not need to be one.** Earlier drafts
carried one — *"a block whose whole text is one handle is an assignment"* — to
stop ~6,700 block labels becoming self-citations. Reading the corpus as djot
retires it entirely: **an assignment is an AST `id`, a citation is text.** The
reader separates them, so any handle appearing in a `Str` is a citation, with no
exception to state, test or get wrong. This is the single biggest simplification
the measurement bought.

The `{@x}` era failed because it regexed `plain_text()`, which *does* fold
`params["text"]` in (`records.py:598-599`). Walking `content` for `Str` nodes
instead of flattening is the whole fix, and it mirrors `_links()` exactly.

### The syntax has four forms, not one

Counted in the real v0.1-derived material already in this repo:

| form | count |
|---|---|
| `{#8hex}` | 240 |
| `{#8hex+++}` — the expansion marker | 13 |
| `{#8hex@ver}` — the version pin | 2 |
| metasyntactic: `{#handle}`, `{#uuid:hash}`, `{#xxxxxxxx}`, `{#...}` | 5 |

The last row must **not** become citations.
`tests/corpus/compost-corpus/curated/edge-cases/handles.md` is a curated fixture
enumerating every one of these, including handles inside code spans and fences.
**So this parser is testable today**, against real bleached v0.1 prose, without
the private corpus — the migration is blocked on that material, the parser is not.

The `+++` form is not rare in what actually survives ingest: the first citation
in the first file measured is `{#44670084+++}`. The pattern must cover all four
forms, not just the bare one.

### The resolver must ignore its own placeholders

After one build with no dictionary present, every legacy handle already has an
`alias` node naming an `unresolved_citation`. A second build looking up aliases
by value would find those alongside the real target.

> **Follow only `names` edges whose destination is not an `unresolved_citation`.
> If more than one real target remains, mint nothing and report the ambiguity.**

Without this rule, each pre-dictionary build adds another candidate and growth is
quadratic in build count rather than linear. Sabotage-verify it.

### This is where a placeholder can actually resolve

Unlike `uuid-link`, a `kg-8hex` placeholder is resolvable — because alias nodes
for legacy handles arrive from **outside**, not from digesting.

1. `compost layer citation --by kg-8hex` before the alias file is in place →
   placeholders for every `{#a3f2b1c4}`.
2. The alias file is added.
3. Rebuild → the builder finds the alias and mints a real `cites` edge to the
   real block.

The old placeholder and its edge remain, as a record of a moment when it did not
resolve. Nothing is retracted.

### The dictionary is written by a script, which needs no special permission

**Anything may write records** — valid JSONL, one per line, under `graph/`.
`digest` and `layer` are two writers, not the only two, and `Store.load()` does
not care who wrote a file. `check` is the enforcement, not the identity of the
writer. See `docs/decisions.md`, "Anything may write records; `check` is the
gate", which also states the trust assumption this rests on and names the
grammar validation layer that will eventually replace it.

An earlier version of this section framed that as *relaxing* a rule in
`CLAUDE.md`. It was not a relaxation; the rule had described a habit as though
it were a mechanism.

So the alias dictionary is produced by a purpose-built script into its own
directory and copied under `graph/`. There is no `compost layer alias`
subcommand, and there will not be one.

**Deletion needs saying explicitly.** `layer` writes exactly one file per run
and nothing removes it, so a base's records only ever grow, and the only remedy
the design offers is deleting a graph file. The safe form is narrow: **delete a
whole file that one `layer` run wrote; never edit a line inside one.**
Whole-file deletion is a clean inverse of a whole-file write. Anything finer
edits an immutable record and stays wrong no matter who does it.

**What is lost, and why it does not matter here:** the dictionary's bytes never
enter `storage/`, so the base does not hold that source. But **the alias records
*are* the dictionary in full** — nothing is recoverable from the file that is not
already in the graph. To keep the trail, every record the script writes carries
`created_at`, `tool_version` and the generating script's name.

**What this raises:** `check` becomes the only gate, and it does not validate
that a node's `type` is a known one. A typo'd `"alais"` node passes if it has the
right parent count. This is knowingly not fixed — a central contract mechanism is
planned well after this window and will cover it.

### The migration — a procedure, not a release

**The material is private but measured.** The v0.1 corpus was removed from this
repository's history, not merely deleted, and is kept privately — 23 `.dj` files
holding 6,601 handles. Everything in this section is measured against those files;
nothing here is a guess about their shape any more.

No version number, because it changes no code.

**There is no `--as=djot` route and there will not be one.** Pandoc reads djot,
and `--as=pandoc-ast` takes what it produces:

```bash
pandoc -f djot -t json old.dj > old.json
compost digest --as=pandoc-ast old.json
```

Steps:

1. `python3 -m tools.dj_prepare CORPUS OUTDIR` — without it 767 handles are
   lost silently — then `pandoc -f djot -t json` and `compost digest
   --as=pandoc-ast`. `--verify` asserts every assigned handle survived.
2. `python3 -m tools.v01_dictionary BASE` builds the dictionary from the
   **digested graph** — every block whose `attr` id is 8 hex characters maps
   that handle to the block's guid — and writes `alias` nodes and `names` edges
   straight into `graph/`. `--dry-run` reports the count without writing, which
   is how a dictionary short by 767 is caught before anything is minted. Run it
   from the checkout: `tools/` is importable there and installed nowhere, so
   pass the base as an argument rather than running from inside it. It is not a
   subcommand and will not become one.

   **Only cited handles, by default — 152 rather than 6,601.** The corpus
   assigns 6,601 handles and cites 159 of them, so a full dictionary is 13,202
   records answering about two hundred questions. Measured both ways against
   the real corpus, resolution is *identical* — 206 cites, 7 placeholders — and
   the base is 6,449 nodes and 4 MB smaller.

   Nothing is lost by leaving the rest out, which is why this is the default
   rather than a flag: **the handle is on the block itself**, in
   `params["attr"][0]`, put there by `digest` and never removed. The dictionary
   is an index over data that stays in the base, so `--all` rebuilds it whole
   at any time. What it costs is that the filter is a snapshot of what was
   cited when it ran — import a document later citing a handle nobody had cited
   before and it will not resolve until the dictionary is rebuilt, and nothing
   will tell you. Consistent with everything else here: the tool does not hold
   your hand.
3. `compost check`. This is the gate for a generated graph file, and it is not
   optional — see `docs/decisions.md`, "Anything may write records".
4. `compost layer citation --by kg-8hex`.
5. Commit the dictionary's output; the script is already in `tools/`.

**The collision check is already done.** 6,601 ids, 6,601 distinct — zero
duplicates across the whole corpus. That was listed as a thing to confirm before
minting anything; it is confirmed.

**Provenance.** Every migrated document records `route: "pandoc-ast"`, so the base
will not say these came from djot. Put the exact pandoc invocation, and the
generating script's name, into the `alias` records the script writes.

**Back up the corpus before running any of this.** It is the only copy of 6,601
handles' worth of history, and the migration is the first thing that will read it
in anger.

**Acceptance:** every handle resolvable before the migration resolves after; the
count of prose-quoted example handles recorded rather than silently absorbed; and
the recall of the citation match measured, not assumed — the first draft of this
section assumed it and was 42% wrong.

### The dry run — done before v0.2.5 was tagged

The whole procedure was executed against the real corpus, read-only, into a
scratch base outside the repository. Not the migration: no base was kept. This
is the acceptance test this section asks for, run **before** tagging, because
two earlier drafts of the parser were argued from constructed samples and both
were wrong.

Run twice: once as specified, which is how the reader defect below was found,
and again with `tools/dj_prepare` in front of pandoc. The second column is the
procedure that will actually run.

| step | as specified | with `dj_prepare` |
|---|---|---|
| `pandoc -f djot -t json`, 23 files | **23 parsed, 0 failed** | 23, 0 failed |
| `compost digest --as=pandoc-ast` | 10,973 nodes, **0 problems** | 12,466 nodes, **0 problems** |
| 8-hex ids reaching the AST | 5,834 — **767 short** | **6,601**, zero collisions |
| the dictionary | 5,834 aliases | **6,601 aliases** |
| `compost layer citation --by kg-8hex` | 206 cites, 0 ambiguous | 206 cites, 0 ambiguous |
| — resolving to a real block | 110 — **53%** | **197 — 96%** |
| — into a placeholder | 96, across 74 handles | **9, across 7 handles** |
| `compost check` afterwards | **0 problems** | 19,081 nodes, **0 problems** |
| built three times | identical every run | identical every run |

The record count matching the AST count in both runs is what proves `digest`
loses nothing: the 767 were already gone before compost saw them.

**206 matches this section's predicted count exactly.** So does 159 distinct
cited handles, the figure `docs/migration.md` has carried since v0.1.

**The block count did not, and the first correction was also wrong.** The
recorded figure was 6,741; the dry run emitted 5,834 and this section briefly
said the corpus "holds 5,834". It does not. 5,834 is what *pandoc emits*. The
corpus assigns **6,601** handles outside code fences, and the gap was a defect,
not a counting error — see below. A number relabelled without asking why it
moved is the same failure as a number never measured.

### The reader drops a list item's handle — 767 of them

`pandoc -f djot` **silently drops a block attribute at the start of a list item
when a blank line separates it from the item's content.** The v0.1 canonizer
wrote every handled list item that way:

```
- {#1221ba74}

  Volume. One session in that directory is 2.8 MB, because …
```

The text survives; only the identity is lost, so nothing looks wrong anywhere.
Every one of the 767 lost handles has this single cause — no second pattern
exists in the corpus — and 74 of the 159 distinct cited handles were among them.

`tools/dj_prepare.py` deletes that one blank line on a **copy**. The handle then
becomes a `Div` wrapping the item's content, which is what every other handled
block already is, so the result is more uniform rather than less.
`tests/test_dj_prepare.py` asserts the defect against the live pandoc, so the
day a release fixes it the suite says the repair can be retired.

**This repairs pandoc's input, never its output.** `CLAUDE.md` forbids the
latter because patching an emitted AST breaks the round-trip by construction.
This runs before pandoc reads anything and the round-trip is untouched.

| | before | after |
|---|---|---|
| handles surviving | 5,834 | **6,601** |
| citations resolving | 110 / 206 — 53% | **197 / 206 — 96%** |

**96% is the ceiling, and the remaining 9 are genuinely unresolvable.** Six
handles are cited up to 17 times each and assigned nowhere in the 23 files; one
appears only inside quoted JSON in a code fence. They are what
`unresolved_citation` is for — and the honest count of it is 9, not 96.

### `commonmark_x` was measured, and rejected

It reads `{#id}` too, so it would need no repair at all — worth testing rather
than assuming, since the reader question had already been answered wrongly twice.

| reader | ids | citations resolving | turn divs | `:::` left as text |
|---|---|---|---|---|
| djot | 5,834 | 110/206 — 53% | 1,461 | 2 |
| **djot + `dj_prepare`** | **6,601** | **197/206 — 96%** | **1,461** | **2** |
| commonmark_x | 6,166 | 207/207 | 1,291 | **4,251** |

**Its 100% is inflated.** It mints ids for handles that are assigned nowhere in
the corpus — as empty inline `Span`s — so those citations resolve to nothing
real. All seven of the provably-undefined handles get one. And it leaves 4,251
`:::` fences as literal text while losing 170 turn divs, which is the structural
objection this document raised against the markdown reader, confirmed by a
different mechanism than the one predicted. A 96% that is true beats a 100% that
is partly fabricated.

**The resolver rule holds at scale.** Three consecutive builds each produced
206 cites and 110 resolutions, with 74 placeholders added per run and never
consulted by the next. Accumulation is linear in build count, as designed.

**Whole-`Str` equality would have found 127 of the 206** — 38.3% lost, matching
the 40% measured on the test material.

### The residual risk, which cannot be engineered away

A conversation that says in **prose** — not code — "handles look like
{#a3f2b1c4}", where that hex string is also a real handle, becomes a real edge.
Nothing structural excludes it. It is why the legacy scheme stays opt-in and
never the default. Count the cases once when the dictionary is built: a handful
is a footnote, forty is a finding.

### HTML backlinks — moved out, to after v0.2.8

Deferred into this release from v0.2.4, and deferred out of it again: **nothing
depends on them.** They are a view feature in a release otherwise about naming,
and `Graph.linked` already keeps `by`, so every fact a backlink needs is being
recorded whether or not anything draws it yet. The entry now lives under
*Beyond this window* with its open question intact.

---

## v0.2.6 — the conversation loop

### What this is not

**It is not an alternative to the transcript importer.** That route exists, is
lossless, follows subagents, and stays exactly as it is. This is a *different*
source arriving by a *different* route for a *different* purpose: the
round-by-round exchange read in a browser instead of a TUI. They describe the
same conversation and will one day be joined by a `duplicates` layer. **That join
is not built here.**

### Why the envelope is a legitimate source

An earlier draft of this reasoning called digesting `claude --print
--output-format json` "filtering at import". **That was wrong**, and the
distinction is worth recording. Filtering would be keeping only `result`.
Digesting the *whole* envelope — `result`, `session_id`, `total_cost_usd`,
`modelUsage`, `permission_denials`, `terminal_reason` — keeps everything the file
says. The rule is about not discarding what a source holds, never about a source
having to be the largest available.

### Two consequences that make this shape right

- **Storage is linear.** Each round is one small envelope and one small note.
  Forty rounds is eighty small files. The cumulative-file problem was entirely an
  artefact of re-digesting a growing transcript.
- **Handles never move.** A note digested in round 3 is never digested again, so
  the handle cited stays the handle on the page in round 20.

**So re-import identity leaves the critical path.** It remains a real gap for the
transcript route (`TODO.md`) and blocks nothing.

### The envelope, measured

Written from a remembered shape until 2026-08-26, when one was finally
captured: `echo … | claude --print --output-format json`. **21 top-level keys,
not the six this section named.** All six named are real — nothing here was
wrong — but the design was working against a third of the surface.

```
is_error  duration_api_ms  num_turns  stop_reason  session_id  total_cost_usd
usage  modelUsage  permission_denials  terminal_reason  fast_mode_state
fast_mode_disabled_reason  subtype  api_error_status  result  ttft_ms
ttft_stream_ms  time_to_request_ms  type  duration_ms  uuid
```

Verified against `params` directly: **nested dicts survive** (`usage`,
`modelUsage`), **JSON `null` survives** (`api_error_status`), and all 21 keys
round-trip. So "keep every envelope key" needs no new machinery.

**Two things to decide before writing the route:**

- **The envelope has its own `uuid`**, unrelated to the node's guid. Putting
  every key in `params` verbatim means `params["uuid"]` is the *envelope's*
  identifier while `guid` is the record's — one word, two meanings, in the
  same record. Rename on the way in and the route stops being a faithful copy;
  leave it and something will eventually read the wrong one.
- `result` here was the bare string `pong`. In a real round it is markdown, and
  it is the half that has to go through the reader.

### The loop, end to end

```
f=/tmp/round-$(date +%s).md          # a fresh name every round — see below
nvim "$f"
compost digest --as=notes "$f"       # read the view path AND the root guid back
compost layer citation
compost render
cat .compost/views/default-djot/<stem>.dj | claude --print --output-format json \
  | jq --arg g "<root guid>" '{responds_to: $g, envelope: .}' > round.json
compost digest --as=claude-code-response round.json
compost layer citation
compost render
```

**The filename must be unique per round, and the wrapper must read the view path
from `digest` rather than guessing it.** Reusing one name breaks at round two:
`view_names()` (`src/views.py:372-375`) breaks a stem collision by appending the
root's handle **to both documents**, so `xxx.dj` stops existing and each round's
view is named `xxx-<36-char guid>.dj`. A loop that `cat`s a guessed stem reads a
file that is no longer there — and the failure is a missing file, not a wrong
answer, so at least it is loud.

**The wrapper needs the note's root guid too**, not just the view path. `digest`
already prints it (`root <8 hex>` in its per-file line) but that is a *display*
prefix, not the guid — the loop needs the whole thing, so either `digest` gains a
machine-readable output or the wrapper reads it back out of the written file.
Decide which; the second needs no new surface.

---

## v0.2.8 — a query layer

Last, and it earns the position: by now there are citations, aliases,
placeholders and conversation edges — an actual graph to query.

### First, before any of it: `graph/` becomes flat by rule

**Subdirectories under `graph/` were permitted, read, and used by
nothing.** `Store.files()` globbed with `rglob`, `Store.write()` called
`dest.parent.mkdir(parents=True)`, and four documents wrote
`graph/**/*.jsonl`. Demonstrated: a graph file moved to
`graph/nested/deeper/` still loaded and `check` still passed.

**Forbid it.** The graph is a flat soup of record files, and that flatness is
what lets a read-only replica be screwed on beside it — duckdb here, something
else later — without every reader having to agree about directory semantics.
A directory *is* meaning, and `docs/decisions.md` already says filenames carry
none; a subdirectory quietly contradicts that.

It also lands directly on this release: if the query layer globs one way and
`Store.files()` the other, a file in a subdirectory is visible to Python and
invisible to SQL, and the twin-assertion test fails for a reason that has
nothing to do with the assertion. Same class of divergence as the dedup one,
through a different door — and cheaper to close than to explain.

**Do this first, as its own commit, before the duckdb work.** Every site:

| where | change |
|---|---|
| `src/store.py:161` | `self.graph.rglob("*.jsonl")` → `glob` |
| `src/store.py:106` | `write()` must **reject** a relpath containing a path separator, beside its existing `.jsonl` check — refuse rather than create |
| `CLAUDE.md:64` | `graph/**/*.jsonl` → `graph/*.jsonl` |
| `docs/record-grammar.md:83` | same |
| `docs/decisions.md` | same |
| `docs/version-decisions.md` | same, including the line below |

`src/store.py:137` is the **storage** write and is not affected; leave it.

**The property, sabotage-verified:** `Store.write("nested/x.jsonl", …)` raises,
and a `.jsonl` file placed under `graph/sub/` is not loaded. Restoring `rglob`
must fail the second half — that is the whole point of the change.

**DuckDB, reading `.compost/graph/*.jsonl` in place.** Nothing is
materialised, so nothing can go stale and there is no cache to invalidate.

**It is a view in the same sense `views/` is — derived, disposable, rebuilt from
the records — but it produces a different artifact and the two must not blur.**
`layer` writes derived *records* into the graph. DuckDB writes nothing at all.
Nobody should later "improve" this into a materialised store.

**Why SQL before Cypher.** Not because Cypher is bad at graphs. An embedded graph
database requires a **declared schema** before you have learned what a node is,
and `params` is an open object with 35 distinct keys precisely because compost has
not decided. `read_json` needs no schema and no load step; in-memory mode does not
change that, because in-memory is not the same as no-load. The list of path
questions SQL made painful *is* the requirement document for a graph database.

**The test is the point:** every health assertion expressed twice, in Python and
in SQL, required to agree on every fixture base. Sabotage-verifiable in both
directions.

**The dedup divergence is real, and it was constructed rather than argued.**
Measured on duckdb 1.5.5, by copying one graph file to a second filename inside a
base so a record literally appears twice:

```
base      Store.load() = 5051   SQL count(*) = 5051   agree
dupbase   Store.load() = 5051   SQL count(*) = 5082   DISAGREE  (+31 = the copied file)
```

`Store.load()` deduplicates byte-identical records (`src/store.py:159`); SQL over
the raw files does not. **And `compost check` calls the duplicated base perfectly
healthy** — *1910 nodes, 3141 edges, 0 problems* — so "scope the agreement test to
bases with no cross-file duplicates" has no mechanism to enforce its own
precondition. Either read a `load()`-produced snapshot on the SQL side, or state
the limit and accept that nothing detects when it is violated.

**Answered 2026-08-27: `SELECT DISTINCT` over the whole row.** `Store.load()`
deduplicates on `R.canonical(rec)` — the *whole record*, not the guid — so the
SQL mirror is distinctness over every column, which reproduces it exactly,
leaves a guid conflict as two rows, and materialises nothing.

An earlier note here said this had a wrinkle, that `canonical()` sorts keys
while raw lines might not. **It does not:** `R.to_jsonl` also writes with
`sort_keys=True` (`records.py:454`), and every write goes through it
(`store.py:110`). Identical records are byte-identical lines on disk, always.
The only gap left is a file written by something that bypasses `to_jsonl`, so
a writer must sort its keys — worth stating now that anything may write
records.

> **Reject `count(DISTINCT guid)` as the bridge, in writing, before someone
> reaches for it.** It reconciles the duplicate case and *hides a guid conflict* —
> two different records under one guid, which is the first thing `check` exists to
> catch. Measured: on a base with such a conflict, `check` reports 2 problems
> while `DISTINCT guid` reports agreement.

**The read shape: the predicted failure does not happen, but not for a reason
worth relying on.** `read_json` with no schema works, and nothing is dropped —
`params` infers as `MAP(VARCHAR, JSON)` and all 39 keys are reachable. Node and
edge lines unify with no `union_by_name`. 88k records materialise in **0.25 s**.
So `columns={… 'params': 'JSON'}` is **not** required, and planning as though it
were would be over-fitting.

But the safe MAP is chosen only because `params` is heterogeneous *enough*:
inference flips to `STRUCT` below roughly 30 keys, and compost sits near that
boundary — reading the same records one file at a time infers `STRUCT`. **When it
is a STRUCT, keys past the sample vanish silently**, columns included. The lever
is `map_inference_threshold=0`, which forces the lossless MAP with one argument
and no column list to maintain.

Three things the earlier draft did not anticipate, all of which change how the
queries get written:

- **`content`, not `params`, is the unstable inferred type** — `JSON[]` on one
  base, `STRUCT(c JSON, t VARCHAR)[]` on another. The design attention went to
  the wrong field.
- **`->>` raises inside a `WHERE` that also filters on `record`.** The most
  natural query against this schema fails with a cast error in both read modes.
  Use `json_extract_string(params, '$.x')` in predicates.
- **`guid`, `source` and `destination` infer as `UUID`, `created_at` as
  `TIMESTAMP`** — so the two sides of the twin assertion compare different types
  unless one is cast.

**This is also where the accumulated duplicates finally become legible** — group
by `content_hash`, by `created_at`, by `tool_version`, and the pattern that a
dedup design needs becomes visible instead of theoretical.

### The queries live in `tools/queries/*.sql`, not in the document

`docs/queries.md` says what each query answers and why; the SQL itself sits in
`tools/queries/*.sql` as **executable files**. Embedding them in the document
would be literate programming done by hand, and the copy that runs would drift
from the copy that is read.

The divergence risk that separation creates is accepted, with two cheap guards:
**the twin-assertion test reads those same `.sql` files**, so a query under
test cannot rot silently; and a check that every `.sql` file is *mentioned* in
`queries.md`, so a query cannot exist undocumented. Neither pins the prose to
the SQL, which is the point.

`tools/` because it is not installed — these are development material, not the
tool.

### `extras/` — installed, but not the tool

A third category the project does not have yet, and it needs its own name
because v0.2.5's rule was written as a binary: `src/` is installed and
reachable from `cli.py`, `tools/` is never installed. A **user-facing
convenience wrapper is installed but is not the tool**, and neither bucket
allows it.

`extras/`, exposed through `[project.scripts]` as separate console commands —
`compost-new`, not `compost new`. A distinct command reads as adjacent to the
tool rather than part of it, and the subcommand count stays where it is.

**`compost-new` is its first inhabitant, and the directory must not land
empty.** It mints a filename, opens `$EDITOR`, and digests the file on close —
orchestration of things the tool already does, plus an editor. Nothing is lost
if it does not exist, which is the test for belonging here.

`DEVELOPMENT.md` gets the rule stating what belongs in `extras/`, or it becomes
the drawer everything ambiguous is put in.

### Closing the version — reversed, 2026-08-27

This section said the release should stay open, on the grounds that a query
layer with no subcommand does not clear the bar `TODO.md` sets for a tag: *a
version marks a change in what the tool can do*.

**Reversed once `extras/` was decided.** That judgment was made when the
release was going to be duckdb and `docs/queries.md` alone. What shipped is
larger and does change what the tool can do:

- `graph/` is **flat by rule** — an invariant change, enforced in `write()`
- **`compost-new`** is a new user-facing command, installed via
  `[project.scripts]`
- `extras/` names a category the project did not have: **installed, but not the
  tool**
- the query layer, with the twin-assertion test that expresses `check`'s
  assertions twice and requires them to agree

The original reasoning stands as written — it was right about the release it
was describing. It stopped applying when the release grew.

**Explicitly not in scope:** revamping `check` (the gate must stay
dependency-light, since `render` refuses when it fails), a `query` subcommand
(decide after `docs/queries.md` shows which queries are worth shipping), and the
`check` → `health` rename, which belongs with the severity change that makes the
new name mean something.

Skip cleanly when `duckdb` is absent, using the existing `tests/tier.py` pattern,
so a bare environment still shows a full board.

---

## v0.2.9 — the view a person can actually read

### Why this is a release and not a tidy-up

`TODO.md` sets the bar: *a version marks a change in what the tool can do*.
Today the HTML view **cannot tell you who is speaking**. A transcript renders
as an undifferentiated column with two shades of grey rule down the left, and
the author is in the DOM the whole time. That is a missing capability, not a
matter of taste, and it is the one the human hits every session.

v0.2.8 made the records answer questions. This makes the page answer them.

### The v0.1 view is recoverable — recovered, not reconstructed

```
24d5c18  feat: v0.1 — the mechanical loop, end to end          added it
e9f189c  feat!: v0.2 — the rewrite moves in, v0.1 is deleted   deleted it
```

`git show e9f189c^:src/render/to_html.py` is 407 lines and holds every
behaviour this release restores. `git show e9f189c^:src/render/index.py` is the
old index page and is **not** in scope here — it is v0.2.10.

This matters procedurally: the affordances below were read out of that file,
not rebuilt from a description of them. Where this section quotes a selector or
a constant, it is the v0.1 value.

### The four regressions, each with its cause in the current file

**1. The whole guid is printed over the page.** `src/views.py:309` —
`.block::before { content: attr(id); left: -5.6rem }`. That gutter was sized
when `HANDLE_LEN` was 8. It is 36. A 36-character monospace string needs about
16 rem, so it spills across the text it is meant to annotate. The page did not
get uglier by taste; the handle got 4.5× longer and the gutter did not.

**2. Clicking the block does nothing.** The click handler (`src/views.py:336`)
computes `onHandle` from the cursor position and returns early unless the
window is narrower than 992 px. So block-body clicking already exists and is
switched off for exactly the window size the human works in. v0.1 had no
geometry test at all: `e.target.closest('[data-hash]')`, anywhere.

**3. The copy confirmation is invisible.** `.copied::before` replaces the
gutter text — the one place on screen nobody is looking immediately after
clicking. v0.1 had a toast: fixed, bottom centre, dark pill, showing *the
reference it had just copied*, for 1.8 s.

**4. The author label was deleted.** v0.1:

```css
.turn[author]::before { content: attr(author); display: block; font-size: 11px;
      text-transform: uppercase; letter-spacing: .07em; color: #9aa7bb; }
.turn[author="human"]  { border-left-color: #2b5fd9; }
.turn[author^="claude"], .turn[author^="agent"] { border-left-color: #d99b2b; }
```

v0.2 kept the container and the `author` attribute and shipped only
`.turn[author="human"] { border-left-color: var(--mark) }`
(`src/views.py:321`).

**Corrected during implementation — the regression was total, not partial.**
This paragraph originally said human turns got a blue rule and assistant turns
the default grey. They did not: **pandoc's HTML writer `data-`-prefixes a
Div's non-standard attributes**, so `author="human"` in the AST reaches the
page as `data-author="human"` and the `[author="human"]` selector matched
nothing on any page ever rendered. Every turn got the same grey rule.

The claim was wrong because it was read out of `to_html.py` and `views.py`
side by side without re-rendering either — and v0.1 wrote its HTML through
`djot.js`, which does not prefix, so the selector was correct in the file it
was copied from and dead in the file it was copied to. Verified directly:
`pandoc -f json -t html` on a Div carrying `author="human"` emits
`data-author="human"`.

**Two traps, one shape.** The attribute was right and the value was wrong
too: v0.1's authors were `claude` and `agent`, and this release's closed
vocabulary is `human`, `assistant`, `envelope` (`docs/record-grammar.md` §6).
Porting `^="claude"` / `^="agent"` verbatim produced two more selectors
matching nothing, which is how assistant turns kept the default grey through
a first implementation that passed every guarantee this section had written.
**Guarantee 14 exists because of that**: no `[data-author…]` selector may name
a value outside the closed vocabulary.

So *"port the v0.1 CSS verbatim"* is the wrong instruction wherever the value
or the attribute crosses a renderer boundary. The fix is still four lines of
CSS over data already in the page — but not the same four lines.

### The highlight must be JavaScript, not `:hover`

Stated so that nobody simplifies it away later. **Blocks nest.** A `Para`
inside a `ListItem` inside a `BlockQuote` is three nested `.block` divs, and
CSS `:hover` matches all three at once — you would light up the whole
quotation to point at one sentence. v0.1 used `mousemove` plus
`el.closest('[data-hash]')`, which resolves to the *smallest containing block*,
and that is the entire reason it felt precise rather than approximate.

### Shift highlights the subtree; shift does **not** change what is copied

In v0.1, Shift did two things, and only one of them still means anything:

```js
const sub = e.shiftKey && el.hasAttribute('data-subtree') ? '+++' : '';
const ref = '{#' + el.id + sub + '}';
```

`{#8hex+++}` was the **v0.1 citation syntax** for "this block and everything
under it". v0.2 has no subtree citation: `[-](#guid)` names exactly one block,
and the `+++` form survives only inside the `kg-8hex` resolver so that migrated
v0.1 citations still resolve.

So: **restore the highlight, do not restore the copy.** The clipboard gets
`[-](#guid)` whether or not Shift is down. Shift-copy would mint a citation in
a syntax nothing in this tool resolves — a dead anchor generated by the tool
itself, which is worse than the length problem it was invented to solve.

**And the subtree highlight is the same colour as the block highlight** —
`.hl` and `.hl-sub` share one background, against v0.1, which painted the
subtree amber (`#fff3d6`) and the block blue (`#f2f6ff`).

The second colour was not decoration. It warned that **the clipboard was about
to differ**: amber meant "shift-click here and you get `+++`, not the bare
handle". That distinction is gone with the syntax it signalled, and a colour
that no longer marks a difference in behaviour is worse than no colour — it
invites the reader to look for a meaning the page cannot deliver. One
highlight, one meaning: *this is what you are pointing at*.

### The heading subtree, without touching a pandoc invocation

v0.1 got heading subtrees from pandoc's `<section>` wrappers, and paid for it:
the id landed on the section rather than the heading, so its JS had a whole
block moving ids back onto the `h1..h6` and re-tagging the section as
`data-subtree-for`.

`render_html` calls pandoc without `--section-divs`, so v0.2 headings are bare
and that wrapper does not exist. **Adding the flag is rejected.** Every flag in
the pandoc invocations here is load-bearing and measured, this one would be
added for a view affordance rather than a correctness property, and it
reintroduces exactly the id-placement problem v0.1 had to work around.

Compute it in JS instead, which is self-contained and changes no records and no
invocation:

- **List item, blockquote, any nesting container:** the subtree is
  `el.querySelectorAll('.block')` — the descendants it already contains.
- **Header:** walk forward over following siblings of the header's `.block`,
  stopping at the first one containing an `h1…h6` whose level is less than or
  equal to the hovered header's. Everything passed over is the section.

### Slash commands — measured on the human's base, not estimated

An earlier estimate in conversation said "five paragraphs, roughly thirty".
Measured, it is three paragraphs and twenty-one. The real shape is **three
consecutive `turn` nodes, one `Para` each, always in this order**:

```
turn[author=human]  Para  <local-command-caveat>Caveat: The messages below …</local-command-caveat>
turn[author=human]  Para  <command-name>/exit</command-name>
                          <command-message>exit</command-message>
                          <command-args></command-args>
turn[author=human]  Para  <local-command-stdout>See ya!</local-command-stdout>
```

| | |
|---|---|
| slash commands in the base | **7** (`/exit` ×5, `/model` ×2) |
| sessions containing one | 4 |
| turns spent on them | **21** |
| `Para` nodes leading with one of the three tags | 7 each, 21 total |
| turns with more than one child | **0** |
| the three turns non-adjacent | **0 occurrences** |

The regularity is the licence to act. Every instance is three adjacent turns of
one paragraph each; there is no case where a slash command is mixed into a turn
carrying real prose.

What a reader sees today is three human turns in a row saying *"Caveat: … DO
NOT respond to these messages"*, then *"/exit exit"*, then *"See ya!"* — with
the harness's instruction to the model rendered as though the human had typed
it, because the turn really does carry `author="human"`.

### Recognised structurally, never by matching prose

The test is: **the node's first inline is a `RawInline` whose format is `html`
and whose text is one of the three opening tags.** Not a substring search over
rendered text, not a regex over the source bytes.

This is the same standing as *"never scan raw file text for citations"* — the
property that makes "handles inside code blocks are not citations" true by
construction rather than by rule. A paragraph that merely *mentions*
`<command-name>` mid-sentence does not match, and does not need an exception
written for it.

### Suppressed at view time, never at import

Nothing about this touches ingestion. `--as=claude-code-transcript` is lossless
by property — `records_to_session(session_to_records(lines)) == lines`, exact —
and it stays that way. Every one of these paragraphs remains a node, keeps its
guid, keeps its `params["log"]`, and `compost lookup` keeps resolving it. The
human found `aecc64f0-…` that way and that is how it should stay findable.

The rule this follows, as the human states it: **filter only when disk or
compute requires it; never lose information that costs nothing to keep.**
Rendering is neither — it is a projection, rebuilt on every `compost render`,
and a projection that omits something is reversible by editing the projection.
An importer that omits something is not.

The precedent is already in this file: `logline` returns `None`
(`src/views.py:100`) and a `thinking` node with no text returns `None`. *Being
in the graph and being on the page are different things, and the importer no
longer gets to decide the second one by refusing the first.*

### What renders instead

**The caveat: nothing at all.** It is an instruction addressed to the model,
and rendering it inside an `author="human"` frame puts words in the human's
mouth. There is no compact form worth keeping — its entire content is a
directive about how to read the next message.

**The command: one line, still citable.** Name, then message and args when they
are non-empty and differ from the name:

```
/exit
/model  model
```

It keeps its handle, so it stays clickable and citable — the human may well
want to cite *"here is where I switched models"*, and removing citability is
the kind of silent decision this project dislikes.

**The stdout: folded in HTML, plain in djot.** Exactly the `tooloutput` pattern
at `src/views.py:125` — `_details()` in `html` mode, the bare block in `djot`.
Skipped entirely when empty.

**A turn whose children all render to nothing renders to nothing.** This
generalises the rule already at `src/views.py:164`, which drops an envelope turn
carrying only tool results. Without it, suppressing the caveat leaves seven
empty framed boxes on the page, which is a worse outcome than the paragraph
was.

### Scoped to sessions, by construction

`_session_children` is reached only when the root is a `session` (`_ast`,
`src/views.py:220`). A `document` root — a note, a README, this roadmap — never
passes through it. So a markdown file that opens a paragraph with a literal
`<command-name>` is untouched, and no scoping condition has to be written for
that: it falls out of where the code sits.

**Accepted risk, stated:** inside a *transcript*, a human who genuinely begins
a paragraph with one of those three literal tags loses that paragraph from both
rendered views. It stays in the records, in `graph/`, in `lookup` and in the
SQL view. Judged acceptable — the three tags are harness-reserved, and the
alternative is a heuristic about intent.

### ANSI escapes in the stdout

Measured: `'Set model to \x1b[1mOpus 5\x1b[22m and saved as your default'`. The
terminal's SGR sequences survive ingestion, as they must, and render in HTML as
literal `[1m` / `[22m` noise.

Strip them **in the view only**, with one regex over the text being rendered.
The records are not modified, `lookup` still prints what the log held, and the
stripping is a display decision that can be revisited without a migration.

### Also in this release: `digest` prints whole guids

`src/store.py:442` prints `root fff68312, blob 24030d93` — an 8-character
prefix that `lookup` refuses, because a prefix is not a handle. The tool
currently prints an identifier you cannot paste back into the tool. Print the
whole guids.

This is a one-line change and it closes the same loop as the docstring
correction that opened this release: `docs/version-decisions.md` already flags it above
(*"the loop needs the whole thing"*) as a problem for the conversation-loop
wrapper, which gets it for free.

### Deliberately not in scope

- **`a[href^="#"]::after { content: attr(href) }`** (`src/views.py:328`), which
  prints the full guid after every citation link in prose. Nobody has
  complained about it, and what a citation should *look like* in running text
  is a separate question that deserves its own answer rather than being
  decided in passing here.
- **`<usage>` (16 occurrences), `<task-notification>` (8), `<result>` (8).**
  All mid-paragraph rather than leading, none in a fixed envelope, and no
  reading exists for them. Inventing one is a guess, and a guess that suppresses
  content is the expensive direction.
- **The index page** — sections by kind, per-row metadata, display names,
  filtering. That is a coherent piece of work and it is **v0.2.10**.
- **The three pandoc defects.** Unchanged and still not repaired.

---

### Costs accepted knowingly

- **A transcript paragraph genuinely beginning with one of the three literal
  tags is dropped from both views.** Records unaffected. Named above.
- **The subtree walk is a heuristic about document structure**, not a fact from
  the graph. The graph knows the real containment; the HTML has flattened it
  for headers. If this proves wrong often, the answer is to carry the structure
  into the page, not to add `--section-divs`.
- **Two views now differ in more than collapsing.** djot and html already
  diverge on `<details>`; they now also diverge on the tool-call input. The
  rule stays what it was: djot shows everything, html folds what is long.
- **The light palette is a 2026-08 aesthetic decision** with no measurement
  behind it, unlike most entries in this file. It is restoring something the
  human liked, and that is the whole justification.

---

## v0.2.10 — the index page, and a name you chose

### Why this is a release

v0.2.9 made a *document* readable. The index is still the flat list of filename
stems `render_all` has emitted since v0.2: no dates, no grouping, no counts, and
**nine of twenty-nine rows named by a raw uuid**. Finding anything is the one
daily task the tool still does not help with.

The full question-and-answer record is the v0.2.10 design note, in the notes repository; this section is
what was decided and what to build.

### The sections are generated from `ROOT_TYPES`, never hardcoded

**One section per member of `records.ROOT_TYPES`, derived at render time.**
Today that is `Sessions` and `Documents` — **not** `Conversations`,
`Transcripts` or `Notes`.

**Hardcoding the pair would defeat the whole reason for choosing those words.**
If the code gains a third root type and the page still shows two, the page has
stopped reflecting the internals — which is precisely the failure the labels
exist to make visible. A hardcoded list is a snapshot of the vocabulary that
goes stale silently, and silence is the failure mode this project keeps paying
for.

So: `for t in sorted(R.ROOT_TYPES)`, heading from the type string itself, and
**a guarantee that the number of sections equals `len(R.ROOT_TYPES)`**. Add a
root type in v0.3.0, touch nothing in `views.py`, and the page grows a section
on the next render. Forget to, and a test fails rather than a page quietly
lying.

Sorted, because `ROOT_TYPES` is a set and an unsorted iteration would reorder
the page between runs. Alphabetical puts `Documents` above `Sessions`.

**Known wart, accepted:** the heading pluralises by appending `s`, so a future
type ending in `s` or `y` reads badly. It is a one-line fix the day it happens,
and a pluralisation table today would be inventing vocabulary for types that do
not exist.

Three sections were asked for. The graph can tell apart two, and the three-way
split leaves 23 of 29 rows homeless with one section empty:

| asked-for section | rows today |
|---|---|
| transcripts — `session` roots | 5 |
| notes — `document`, route `notes` | 2 |
| conversations — `responds_to` chains | **0** |
| **no name for these** — `document`, route `pandoc-ast` | **23** |

**The code's words are deliberate, and the point is that they chafe.** A page
reading `Documents: 23` in a word nobody thinks in is a standing reminder the
vocabulary is unfinished. The drift is not one-sided: the v0.2.10 design note, in the notes repository
spent six sections saying *conversations* while `render_all` says `session`, so
neither the human nor the agent was using the code's own words. Putting them on
the page is the cheapest way to keep noticing.

The real fix is v0.3.0's artifact kinds — `docs/design-0.3.0.md` §2 — at which
point the sections become the kinds and this label is relabelled in one line.

### A display name is a record, not something read out of the file

**The heading-derived title is rejected.** Searching a document for its first
`Header` would have named 17 of 24 for free, and it was turned down for a good
reason: a name that changes when the prose changes is a reminder pretending to
be an identifier, and having the *view* reach into a document to invent one is
the kind of implicitness this project refuses everywhere else.

Instead a display name is **its own node**, joined to the root by an edge — the
shape `alias` already uses. Not a field on the root: records are immutable and
the root is not ours to edit. When v0.3.0 makes nodes changeable this may become
a property, and that is a stated transitional position rather than drift.

```json
{"record":"node","schema_version":1,"guid":"…","type":"display_name",
 "params":{"value":"Roadmap — the argument, while it is still an argument"}}
{"record":"edge","schema_version":1,"guid":"…","layer":"display",
 "type":"names","source":"<display_name guid>","destination":"<root guid>"}
```

**Four small vocabulary additions, each with its reason:**

- **`display_name` node type.** Not a reuse of `alias`: an alias answers *"what
  does this string resolve to"* — input to node — and a display name answers
  *"what should be shown for this node"* — node to string. Opposite directions.
  Overloading would put display names into `lookup`'s resolver.
- **`names` edge, reused.** Same shape and same claim as the alias case — *this
  node names that one*. One fewer edge type than inventing `titles`.
- **`display` layer**, new. A display name is not a citation, and `names` today
  lives only in the `citation` layer. Keeping the layer honest is what lets
  either be reasoned about alone.
- **`display_name` joins `records.UNCONTAINED`.** Without it `check` demands
  exactly one `contains` parent and every display name is a reported problem.
  **This is the one line of `src/records.py` this release touches**, and it is a
  constant, not the reconstruction path — the round-trip property is unaffected.

**The view reads them; `extras/` writes them.** The view falls back to the
filename stem when no display name exists.

Writing one by hand is a JSONL file under `graph/`, which `CLAUDE.md` blesses —
*"anything may write records; `check` is the gate"* — but composing it by hand
means knowing the node shape, the edge direction, the layer, and which guid the
edge must point at. That is a paper cut on every rename.

**`compost-name`, in `extras/`.** Installed, but not the tool — the same
standing as `compost-new`, and for the same reason: it orchestrates things the
tool already does rather than adding a capability. It stays out of `compost`'s
dispatch table, so the subcommand count `docs/man-compost.md` asserts and
`tests/test_manpage.py` enforces does not move.

```
compost-name <root-guid | storage-name> "The display name"
```

**This is not the forbidden CLI surface.** `CLAUDE.md` rules out
`compost layer alias` — a *subcommand of the tool* that edits records. A
separate installed script that writes a well-formed file into `graph/` is the
blessed path, exercised.

**Each run writes a new file**, never edits one. Renaming is running it again;
the view takes the newest, and the older names stay as the record of what the
thing was called. The sanctioned inverse is unchanged: delete a whole file.

So the index ships showing filenames and improves for each document named. That
matches *"the file name is good enough right now"* without closing the door.

**Several display names may name one root**, the same way two builds mint two
aliases for one value. Nothing collapses them in the records. **The view takes
the most recent by `created_at`, ties broken by guid** so the page is
deterministic. Collapsing in a view breaks no rule — views are derived,
disposable and never re-ingested — and it touches no record.

### What a row carries

Trimmed to what earns its place; turn and tool-call counts were dropped.

| `Sessions` | `Documents` |
|---|---|
| display name, else source filename | display name, else source filename |
| first turn | words |
| last turn | imported |
| session id | |
| source filename | |

**Two date columns, not a range string**, so both are sortable and neither is
parsed back out of prose.

**Sessions get a real time; documents get an import time, and the word
`imported` is on the page.** A `document` root carries no timestamp at all — its
params are `meta`, `pandoc_api_version`, `route`, `source`, and `meta` is empty
on all 24 — so the only date reachable is the `blob`'s `imported_at`, through
the `derived_from` edge. That is when it was fed in, not when it was written,
and one column called *date* covering both would be a quiet lie.

**The session id stays** because it is what makes the duplicate rows legible.
Dropping the turn counts costs nothing here: the three `cdb16054` copies all
start `2026-08-28 15:45` and end `15:52`, `16:41` and `08-30 15:11`, so the
last-turn column separates them on its own.

### Sorting, and the duplicates

**Both sections newest first** — sessions by last turn, documents by
`imported_at`, both descending.

**All duplicate rows are shown.** Five of the 29 are two actual things,
`2e9cd256` twice and `cdb16054` three times. Collapsing them needs revision
chains, which is v0.3.0; a view that hid them would be asserting something the
graph does not support, and these duplicates are the evidence v0.3.0 is being
designed from. Newest-first means the current one is on top.

### Filtering is postponed, and what was actually wanted is recorded

A filter box over 29 rows was cut. The real want is **full-text search across
documents** — type words, the note surfaces — which is a different feature that
building the small one would not have led to. Recorded in `TODO.md`'s *Known
gaps*, unscheduled.

### The theme is forced to light

v0.2.9 restored v0.1's palette and kept a `prefers-color-scheme: dark` branch,
so the page renders dark on a dark-set machine — which is not the Wikipedia-like
look the restoration was for. **Delete the dark block; keep every `:root`
token**, so flexible theming later is a change of values rather than a rewrite.

### Deliberately not in scope

- **A title layer.** A `layer` builder that *proposes* names from headings, as
  records to keep or delete, is the honest form of the rejected idea and would
  be re-runnable like the citation layer. Not now, and not without asking.
- **Collapsing duplicate rows.** v0.3.0.
- **`a[href^="#"]::after`**, still printing the full guid after every citation
  link in prose. Untouched since v0.2.9 and still its own question.

---

### Costs accepted knowingly

- **The index reads a record type nothing writes.** Until a display name is
  hand-written, the page looks exactly as it does today apart from grouping and
  columns. That is the accepted price of not deriving names from prose.
- **A hand-written naming file has no tool to check it beyond `check`**, which
  does not validate node types — so a typo'd `"display_nmae"` is silently
  ignored rather than reported. The grammar validation layer already named in
  `CLAUDE.md` is where that gets fixed, and it is not scheduled.
- **Sorting documents by import time groups the v0.1 migration into one block**,
  since 23 of them were ingested on the same day. The page will look bulk-loaded
  because it was.

---

## v0.2.11 — the whitepaper, and a `docs/` that means one thing

### Why this is a release, and why it is first

**`CLAUDE.md` contradicts itself about `docs/`.** Its authoritative table says
*"`docs/` — what is true now"*, and four lines later calls `spec.md`
*"historical, superseded by `decisions.md`"*. Both cannot hold. Twelve files sit
there and they are four different kinds of thing:

| kind | files |
|---|---|
| what is true now | `decisions.md`, `record-format.md`, `record-grammar.md`, `man-compost.md`, `queries.md` |
| superseded drafts, kept for intent | `spec.md`, `design-answers.md`, `spec-review.md` |
| describes material not in this repo | `migration.md` |
| live working design | `version-decisions.md`, `design-0.3.0.md` |

One rule covering four categories describes none of them, and a reader who takes
the table literally believes `spec.md` is current.

**It goes before the fold**, and not only because it was asked for first.
v0.2.12's deliverable is *a set of per-type param whitelists with a reason for
each entry* — that is a grammar document, and the grammar has nowhere coherent
to live until this lands. Writing those lists into a `docs/` being restructured
underneath them is how a definition ends up in two places disagreeing.

This supersedes `TODO-docs-revamp.md`, which said *after v0.3.0*. It moved
because it stopped being a tidy-up and became a dependency.

### What a whitepaper means here

**Not a scientific paper.** The model is the article a project publishes to
explain itself: what the thing is, what it assumes, why it is shaped this way.
It is read start to finish by someone who has never seen the tool, and it is
consulted afterwards by someone who has.

**One document, `docs/compost.md`**, with the reference material it needs beside
it. Not twelve peers with ad-hoc names.

### What it has to contain

**The invariants, counted and named.** This is the thing most asked for and it
does not exist anywhere. Rules are quoted at each other across `CLAUDE.md`,
`decisions.md` and `version-decisions.md`, and **nobody can say how many there are.**
Three questions asked directly and still unanswered: *how many are there, where
do I consult them, and is "invariant" even the right word?*

Answer the last one in the document: **they are not invariants.** `check`'s ten
assertions are invariants — machine-checked properties of a graph. What is meant
here is a **principle**: *digest everything, filter at query time*, *never scan
raw text for citations*, *the route is never inferred*. Python calls its own
list *aphorisms* (`import this`). The distinction is worth writing down because
one is enforced by a program and the other by attention, and conflating them
makes the second sound stronger than it is.

So: **principles** in the whitepaper, with the incident that produced each one;
**invariants** in the grammar, with the assertion that enforces each one.

**The shape**, with a diagram: digestors → the records → renderers. The waist.

**Digestors** — how a route works, the list of them, that they call each other
(a transcript pulls in the subagent transcripts it names), and that this is
recursive and would queue if it ever became async.

**Renderers** — that they also depend on each other, with the real example: the
HTML view will embed graphviz output, which is why `graphviz/` is a peer of
`views/` and not inside it.

**The symmetry**, which is the project's actual thesis: *agents and humans read
the same text*. HTML for people, markdown for agents, both in a browser, both
carrying handles. Say it once, properly, in the place someone would look.

**The grammar** — node types, edge types, layers, the closed vocabularies, and
the hash definitions. `record-grammar.md` largely is this already and is
verified against the code by `tests/test_grammar.py`. It keeps that property.

**Decisions, each tied to the principle behind it.** `decisions.md` loses
nothing — this was asked for explicitly. Where it moves, it moves whole.

### The rules this release works under

- **Nothing is deleted for being old.** Superseded drafts move out of `docs/` to
  the private notes, or into a clearly marked appendix. `CHANGELOG.md` stays
  append-only in spirit and is not touched.
- **No history rewriting.** Measured while `design-answers.md` was briefly
  moved: it entered in one commit, `e9f189c`, and erasing it retroactively would
  rewrite **115 commits** and require recreating **ten tags** that
  `clean-room.sh` checks against every `CHANGELOG` heading. On a public remote a
  force-push does not reliably erase anything anyway. **History rewriting is for
  material that should never have been committed** — the standard the v0.1
  corpus met and a design draft does not. `git rm` plus a commit is the honest
  operation.
- **Every existing cross-reference keeps working or is updated in the same
  commit.** `docs/` is cited from `CLAUDE.md`, `DEVELOPMENT.md`, `TODO.md`,
  source docstrings and the suites. A move that leaves a dangling reference is
  the failure this release is meant to remove, not create.
- **`tests/test_grammar.py` and `tests/test_manpage.py` keep passing throughout.**
  They assert documents against the program, which makes them the only automatic
  check that a restructure did not quietly drop a definition.

### Decided, 2026-09-03

**`version-decisions.md` and `design-*.md` stay in `docs/`.** They are documents and their
names say what they are; a second directory would be ceremony. `docs/` holds
*what is true now* plus *what is being decided now*, and nothing that is merely
old.

**Superseded 2026-09-07: a design document is not deleted when its version
ships — it moves to the notes repository.** The deletion rule was a policy
standing in for a system. A design document is a *revision* of the thinking that
became the whitepaper, the whitepaper is a revision of itself release over
release, and both are exactly what `revision_of` is for. Deleting them to keep a
directory tidy destroys the material the tool is being built to hold. They wait
in the notes repository until TA ships and are ingested then.

**`migration.md` stays, and is split along a seam it already has.** It is not
the legacy-citation document — it is the v0.1 corpus migration plan. Part of it
**shipped** (`--by kg-8hex`, `tools/dj_prepare.py`, the v0.1 handle dictionary,
all tested) and part was never built. Its handle-dictionary and
citation-rewriting sections are live input for the v0.3.x export/import work,
so exiling it to notes would lose material that is about to be needed. The
revamp separates what shipped from what is still a proposal.

**`README.md` keeps its own job and shares one paragraph.** The whitepaper does
not replace it: an abstract says what the argument is, a README says what this
is and how to start, and it is the landing page a stranger sees. So the README
keeps the quickstart, the requirements and the pointers — and its opening
**is the whitepaper's abstract, verbatim**, with a test asserting the two match.
Same reasoning as `tools/queries/*.sql` being referenced from `docs/queries.md`
rather than pasted into it: *the copy that runs cannot drift from the copy that
is read.*

### Scope, trimmed 2026-09-03

**The whitepaper plus two small alignments. No file moves.**

`docs/compost.md` is written. What remains here is making the rest of the repo
point at it honestly:

1. **The README's opening becomes the abstract, verbatim**, with a test.
2. **`CLAUDE.md`'s authoritative table stops claiming one status for all of
   `docs/`**, and names the whitepaper.

**Deferred, deliberately:** splitting `migration.md`, and deciding what becomes
of `spec.md`, `spec-review.md` and `design-answers.md`. They stay where they
are, unreviewed, until read. *Leaving them is not free* — the table has to say
something honest about them, so it gains a row naming them as superseded and
not yet reviewed, rather than as *"worth reading for intent"*, which currently
sits four lines from the claim that `docs/` is what is true now.

**Superseded 2026-09-07.** The row and its read-me-first requirement are gone
with the files, which are in the notes repository under
`superseded-v0.2-drafts/`. A requirement that a human read three stale drafts
before they could be moved was a queue nobody was going to clear, and it kept
`docs/` holding what is merely old for the sake of a promise. They are versions
of thinking that became something else, which is what the base is for.

**`record-grammar.md`'s headings must not be renamed in this release.**
`tests/test_grammar.py` discovers the grammar by splitting on the literal
strings `## 3. Node types` and `## 4. Edge types`. Renaming either does not
fail the suite — it silently finds fewer types and asserts less. v0.2.12
removes that coupling; until then it is a tripwire, and it is recorded in
`TODO.md`, "The code review after v0.3.0" as the worked example of the class.

### Tests

The suites already covering `docs/` are the gate: `test_grammar`,
`test_manpage`, and `clean-room.sh`'s *the docs describe only what shipped*
block. Add:

1. **The README's opening and the whitepaper's abstract are byte-identical.**
   The `queries.md` pattern — the copy that runs cannot drift from the copy
   that is read.
2. **Every path named in `CLAUDE.md`'s authoritative table exists.** The
   contradiction that started this release would have been caught by it.

---

## v0.2.12 — the grammar, untangled

### The tangle

`docs/record-grammar.md`, a **markdown document**, is the source of truth for
what a valid record is, and `tests/test_grammar.py` discovers that grammar by
**scraping prose with regexes** — splitting on the literal string
`## 3. Node types`, parsing table pipes, pulling field names out of backticks.

Rename that heading and the suite does not fail. It finds fewer types and
quietly asserts less. **A test that weakens without failing is worse than no
test, because the board stays green** — and the v0.2.11 docs revamp was about to
do exactly that rename.

The records are JSON. There is a standard way to define and validate a JSON
document's shape, and this invented a worse one. `TODO.md`, "The code review after v0.3.0" keeps the
incident as the worked example of a class.

### The fix is three layers, not one

| layer | answers | where |
|---|---|---|
| **JSON Schema** | what may a *record* be | `tools/record-schema-1.json` |
| **`check()`** | what must a *graph* be | `src/records.py`, unchanged |
| **prose** | *why* | `docs/compost.md` |

**A schema cannot express the ten invariants.** No cycle in `contains`, the
`next` chain is a total order, exactly one parent — all cross-record, and a
per-document validator has no view of them. `check()` is not replaced and does
not shrink.

**The five coverage guarantees survive.** They are the valuable half and no
schema expresses them either: *every documented type is exercised by a fixture*
is a claim about a corpus. They keep running — reading `json.load` instead of
`text.split("## 3. Node types")`.

### `jsonschema` is the third dependency

After graphviz and duckdb, and it gets the same treatment: a justification, not
a shrug.

**Valid records are the floor every graph-level check stands on.** `check()` can
only ask whether a graph hangs together if the records in it are well-formed,
and nothing verifies that today — `CLAUDE.md` says so plainly: *"this is a trust
model and the trust is currently unearned."* A schema without a validator leaves
that gap open while looking closed. It is also the mechanism `CLAUDE.md` already
anticipates for *"when this has to run somewhere the writers are not trusted."*

Unlike graphviz, this one is **required**: a validator that might not be there
validates nothing.

### The appendix is generated tables, not pasted JSON

The whitepaper gets the grammar as an appendix — **rendered from the schema**,
not copied by hand and not pasted raw.

Raw JSON Schema was considered and rejected on size: 714 lines against the
paper's 497, so pasting it would more than double the document and drop a wall
of JSON into the middle of a paper. Tables read; JSON validates.

**Generated, so it cannot drift**, and asserted current by a test — the same
discipline that keeps the README's opening identical to the abstract.

## v0.2.13 — the fold

**This is not the release it was specced as.** The plan was: the human annotates
59 params, marking which count as content, and those annotations become per-type
whitelists. That input is no longer needed and the table is not the deliverable.

Three days of measurement replaced it with a mechanical rule. The reasoning is
in `design-total-mapping.md`; the short form is that a per-type whitelist
costs one discretionary decision per param per type per importer, and the next
three importers on the list — cstlib, graphviz, the filesystem — would each
bring dozens of types. A design whose cost grows with every graph the tool
learns to hold is not a design.

### The hash is mechanical

**`record_hash`** = SHA-256 over canonical JSON of `[type, params, content]` —
the record minus `guid`, `created_at`, `tool_version`, and minus its children.

**`record_subtree_hash`** = SHA-256 over `[record_hash, [children's
record_subtree_hash in next order]]`. A leaf's fold is `H([record_hash, []])`.

Both are **top-level record fields**, beside `guid`. A hash stored in `params`
would be inside its own input.

**The fold ships, and the case for it is stronger than §6c made.** On documents,
params-free containers are degenerate without it: all **417 `BulletList`s** in
the corpus share one `record_hash`, all **159 `BlockQuote`s**, all **1,040
`Cell`s**. The fold cuts those to 144, 60 and 988. More than a convenience —
`record_hash` alone does not determine a container's source object, because a
container's whole substance is its children. The fold does. That is what makes
the no-false-positives property in `TODO.md`, "Equality layers" §2 true.

**Scope of the fold: `contains` and `next` only.** Those are written by the
importer in one run, so a node's fold cannot be changed by a later `layer`.

### What it answers, and what it does not

`record_hash` answers *is this the same record*. It does **not** answer *is this
the same value* — that is a projection, it differs per question, and it belongs
in a layer where being wrong is a rebuild rather than a migration.
`TODO.md`, "Equality layers" is the catalogue for that work; nothing in it is
scheduled here.

### Three rules replace the whitelist

1. **Total mapping.** Nothing an incoming object held may be dropped. Without
   it, "hash the record" and "hash the source" are different numbers and the
   difference is invisible. Three violations found: `thinking.signature` (492
   occurrences), `toolcall.caller` (902), and structure inside a list-shaped
   `tool_result.content` (2).
2. **A derived param is a function of the node, never of its subtree.** `empty`
   on `thinking` is `f(text)`: fine. `lines` on `session` is `f(children)`: it
   moves whenever the tree grows. Measured on `session-04.jsonl` truncated to
   70% and re-read — with `lines`, the identical prefix is **0 of 2,306** nodes;
   without it, **2,306 of 2,306, 100.00%**.
3. **The mapping is the whitelist.** To change what counts, change the code.

Consequence, accepted deliberately: the base becomes **more** selective. 491
empty `thinking` nodes become 491 distinct records rather than 1. Every such
error is a false negative, and false negatives are recoverable from data on
disk; a false merge is not recoverable at all.

## v0.2.14 — the recursion made explicit

**The digestion is recursive and the code pretends it is not.** `src/session.py`
does not call the text digestor; it reimplements it. Two `READER` constants
holding one string, two functions turning markdown into blocks
(`routes.py:_ast_of_text`, `session.py:_md_blocks`), and a reach into
`R._block`, a private function, to do what `ast_to_records` does publicly.
`docs/decisions.md` records every flag in those invocations as load-bearing and
measured — so the second copy is a silent divergence waiting for the first edit
to the notes reader.

**A digestor that meets content it does not own delegates to the digestor that
does, and the delegated input is stored like any other digestor input.** That is
the whole release.

**Cost, measured:** 549 delegated inputs across the seven corpus sessions,
**376 KB against 10.8 MB of transcript — 3.5%.** Median input 158 bytes.

### The shape: a delegated document is a root, linked and not contained

The obvious design — hang the produced `document` under the turn — **fails
`check()` by construction**, because `document` is in `ROOT_TYPES` and a root
type with a parent is a reported problem. One per fragment, 549 on the corpus,
against a release that must report zero.

**The codebase already solved this once.** A subagent session is a `session`
root that nobody contains; a `toolcall` reaches it through `launched`. Delegation
is the same shape and takes the same answer:

```
turn ──contains──> toolcall, thinking, contentblock…
  └──delegates_to──> document ──contains──> Para, BulletList, CodeBlock…
                        └──derived_from──> blob(fragment)
                                              └──derived_from──> blob(transcript)
```

Verified: `check` reports **0 problems** on this shape. The `Para` has exactly
one parent, the `document` has none, and `ROOT_TYPES` is untouched. No new node
type, no invariant changed — one new edge type, `delegates_to`, in the `session`
layer.

### Borrowed vocabulary, and exactly what is claimed

Two names are adopted from outside rather than invented, because both already
exist and are precise. **Nothing is claimed that `check` does not enforce.**

**`derived_from` aligns with `prov:wasDerivedFrom`** (W3C PROV-O). It already
meant this and now says so. PROV's binding constraints are that derivation is
**irreflexive** and **acyclic**, and that the source pre-exists the target. The
first two become `check()`'s twelfth assertion. The third is **explicitly not
enforced and must be recorded as such**: `created_at` is audit metadata, not
semantics (`docs/design-0.3.0.md` §7), so there is no semantic clock to order by.

**The fragment's location uses W3C Web Annotation selectors.** A fragment has no
filename — it has a position inside its parent. So `original_name` is **null**,
and the blob carries instead:

| param | value |
|---|---|
| `selector_conforms_to` | `RFC 6901` — JSON Pointer |
| `selector_value` | e.g. `/3/message/content/2` |

A `.jsonl` blob is addressed as the JSON array of its lines; that convention is
ours and is written down here rather than inferred. Web Annotation's `refinedBy`
is the more formal encoding (a line selector refined by a pointer) and is
deliberately not used yet — one selector is enough for what this release
addresses.

**Not adopted:** PREMIS `Bitstream`, PRONOM PUIDs, media types. There is no
problem here yet that they solve.

**Storage does not change.** Fragments land under freshly minted `GUID.json`,
exactly as files land under `GUID.EXT`. Granularity stops at the JSON object —
nothing addresses below a whole value.

### Decided: the base was re-ingested, not migrated

*(2026-09-08.)* Prose blocks move out of a turn's `contains` children, so a
transcript digested before this release and one digested after have different
shapes in the same base. The migration was designed and then not needed: the
human archived the whole v0.2.13 base into the notes repository under
`base-v0.2.13-2026-09-08/`, committed records and storage, and started an empty
one. Nothing is left in the old shape, so there is nothing to migrate.

**What made that affordable** was that a base is a complete, self-describing
artifact — `graph/*.jsonl` is one JSON record per line, `storage/` holds every
source, and `contains`/`next` carry document order — so the archive stays
readable by `tools/export_citations.py`, which imports nothing from `src/`. The
32 citations that pointed into the old base were exported first, keyed on
`(source, document-order index)` rather than content hash, because 13 of the 32
share a `record_hash` with another node.

The original text of this section follows, kept because the reasoning is what
would be needed if a future release moves the tree without an empty base to
start from.

### The migration that was designed and not needed

Prose blocks move from being a turn's children to a delegated document's
children, so a transcript digested before this release and one digested after
have different shapes **in the same base**. Views must walk both, folds differ
for identical content, and v0.2.15's positional alignment meets two tree shapes.

A migration is feasible and would preserve citations, which is the point: the
turn's `params["log"]` is lossless, so the text blocks can be re-read, the
markdown re-parsed, and the resulting blocks **matched positionally against the
turn's existing children** — inserting new `document` roots above them while
every existing block keeps its guid. It is more work than v0.2.13's migration,
which only stamped fields.

Not decided here. The alternative is to accept both shapes and make every reader
tolerate them, which is cheaper now and more expensive forever.

---

## v0.2.15 — AoTA: an artifact that grows

**An append-only artifact keeps one root, forever.** A later ingest of a longer
file adds `contains` and `next` edges to that existing root and mints nodes only
for the tail. No second root, no `revision_of`, no second copy of the head — a
transcript that gained forty turns is not a new transcript
(`docs/design-0.3.0.md` §1).

**What it is worth, measured on the current tree shape:** re-ingesting the six
corpus sessions re-mints **9,217 of 12,987 nodes for nothing — 71%** — and
re-stores **369 of 546 fragment blobs**. Delta ingest is not an optimisation.

### `mutability` is declared, required, and never changes

Three values: **`immutable`**, **`append-only`**, **`mutable`**. Deliberately not
the ImTA/AoTA/TA vocabulary of the design document, which is text-specific, and
this has to survive binary formats later.

```
compost digest --as=notes --mutability=append-only CHANGELOG.md
compost digest --as=notes --updates=0420325f-… CHANGELOG.md
```

**Required at creation**, and an error when absent — the same standing `--as`
has. A route may supply a default, which is a *declared* default and not
inference; none does yet, because no digestor is its own module. Requiring it
first and relaxing later is the order that can be walked back.

**Set once and never changed.** `--mutability` on an `--updates` call is an
error: the contract was made at creation and a record that could relax its own
contract is not a contract.

### `--updates=guid` names the root, for both cases

One flag, and what it *means* differs by the target's mutability — documented,
not renamed:

| target mutability | meaning | edge minted |
|---|---|---|
| `append-only` | appended to | none; new `contains`/`next` on the existing root |
| `mutable` | replaced by | `revision_of`, root to root (v0.2.17) |
| `immutable` | **refused** | — |

**Why the user names it rather than the tool guessing.** *"We ingested fifty
`README.md` files, which one do you mean?"* has no safe automatic answer, and
`record_subtree_hash` is not robust enough to give one: 13 of 32 cited blocks in
the human's own base shared a hash with another node. The route is named with
`--as` for the same reason.

**One default is derivable and worth having.** A Claude Code transcript is
written to `<sessionId>.jsonl`, and the session root already stores
`session_id` — so the lookup is *which session root has this `session_id`*.
Measured against the archived base: **6 of 18** match that rule directly, and the
other 12 are subagent transcripts named `agent-<toolUseId>.jsonl` after the tool
call that launched them. **Both rules together cover 18 of 18.**

**Omitting `--updates` mints a second root, silently.** That is principle 10 and
it stays: duplicates accumulate on purpose, and omitting the flag can be a
decision. An advisory in `check` — *"these two roots look like versions of one
artifact"* — is a different class from every problem `check` reports today, all
of which are violated invariants, and is **not** in this release.

### The fold has to be rewritten, and that is the interesting part

`record_subtree_hash` folds a node's children. Appending changes the root's fold
while the root's own record is, correctly, untouched — so **`check()`'s eleventh
assertion fails on every append.** Verified: build the shape §1 describes and
`check` reports *"session …: record_subtree_hash does not recompute"*.

**Option 1, chosen: rewrite the root's record**, as a whole-file rewrite — the
only honest form of change to immutable records (`CLAUDE.md`).

Two things make it cheap. **Exactly one field on exactly one node moves**: the
root's `record_hash` is stable because its params do not change, and a turn's
only ancestor is the session root, since v0.2.14 made delegated documents roots
that nobody contains. And **`record_subtree_hash` is derived** — recomputable
from the graph at any time. Rewriting it refreshes a cache; it does not change
what any record *claims*. §1's *"the root node itself is untouched"* is amended
to *"the root's assertions are untouched; its fold is refreshed."*

*Rejected: moving the fold to a rebuildable layer.* Architecturally cleaner and
it preserves immutability strictly, but it makes the only content-verifying
assertion conditional — *"if the layer is present, it recomputes"* — and inherits
`docs/version-decisions.md`'s standing hazard that nothing tells you a layer is stale.

### Storage does not change in this release

A re-ingest stores the whole new file as a second blob, and the root gains a
second `derived_from`. That costs **+10.8 MB per re-ingest of the corpus**, of
which ~7.7 MB is bytes already on disk. It is accepted here and measured, not
fixed: `TODO.md`, "The storage revamp" has the numbers, the design as far as it is
settled, and the trigger that pulls it forward.

**One consequence cannot wait**, because this release creates it:
`records.blob_of()` returns `dict | None` and an AoTA root will have several
blobs. It must answer *"which bytes, and as of when"* or return them all.

### What this release does not do, and why each is deliberate

Named so that hitting one is a known cost rather than a discovery.

**No advisory in `check` for "these two roots look like one artifact."** Every
problem `check` reports today is a *violated invariant*; an advisory is a
different class of statement and deserves its own decision, not a smuggled
precedent. `TODO.md`, "The code review after v0.3.0" is where it goes if it turns out to be wanted.

**No storage deduplication.** A re-ingest costs the whole file again.
`TODO.md`, "The storage revamp" has the measurements, the trigger, and the reason it
waits: the waste is disk rather than correctness, and every byte is still there.

**No route defaults for `mutability`.** A route *may* supply one and none does,
because no digestor is its own module yet. Requiring the flag first and relaxing
later is the direction that can be walked back; the reverse is not.

**No `revision_of`.** That is v0.2.17 and TA. `--updates` against a `mutable`
root is accepted by the flag parser and the edge is minted then, not now — but
the flag's contract is settled here so v0.2.17 does not have to re-litigate it.

**No handling of a shrinking or reordered AoTA.** If the head changed, `check`
reports it and the operator decides. Deciding *for* them — merging, forking,
re-minting — is four unescapable states, which is the same reasoning that
declined layer-staleness detection.

### Fixtures an implementer will need

The corpus has no *pair* of files representing one artifact at two lengths, and
this release is entirely about that pair. Build them by truncation rather than
by hand — `tests/verify-0.2.15.sh` already does, and the suites should too:

```python
lines = path.read_text().splitlines()
old   = "\n".join(lines[:int(len(lines)*0.7)])   # the earlier ingest
new   = "\n".join(lines)                          # the same file, grown
```

Truncation is the right generator because it produces a **genuine** prefix — the
property under test — rather than one assembled to pass. For the negative cases,
edit a line inside the truncated half: that is an `append-only` violation and
`check` must say so.

Note the smoke set has no session long enough to truncate meaningfully.
`session-01.jsonl` is 9 lines and is skipped by the existing measurements for
that reason, so **the corpus-gated guarantees here genuinely need the corpus** —
read `run.sh`'s last line before believing a green board.

## v0.2.16 — TA: revisions, and structure that means something

**Two things ship together because they are one question.** A TA revision
compares whole trees by fold, and the unit it compares *should be a section* —
"has this document changed" is almost always yes and tells you nothing. So
sections have to exist before anything folds documents in anger, which is what
`TODO-section-container.md` said when it asked to be decided by this release.

**And the ledger is not here.** It left the line on 2026-09-09 for
`TODO.md`, "The clock"; retraction had no measured customer and replay needs a
decision this project has deferred three times. The section above records that.

### Why sections at all, and it is not about pandoc

Stated by the human on 2026-09-10, and it is the frame the rest of this section
is written under:

> We are building a knowledge graph. The internal nodes should show the
> structure, because `contains` edges *are* semantic information — a heading
> and the other structural parts carry meaning. Our aim is **not** a
> representation as close to pandoc as possible. It is a graph where several
> source types are unified under one node grammar — today a pandoc AST and a
> Claude Code transcript — so that the knowledge in each is exposed the same
> way.

That reframes the round-trip. `records_to_ast(ast_to_records(ast)) == ast` is a
**safety property** — proof that nothing was silently dropped — and not a
statement that the graph should be shaped like pandoc's output. Where the two
pull apart, the graph shape wins and the round-trip proves the conversion is
still lossless.

**The concrete problem it fixes**, from `TODO-section-container.md`: two weekly
braindumps, each one `# Braindump` heading over a nested list. Under the flat
model their headings are one node — a `Header` has no children, so its
`record_subtree_hash` *is* its `record_hash`, and "the same heading text" and
"the same section" are the same statement. The structure a person sees is not
in the graph, and "what is under this heading" is a forward scan with a level
comparison rather than a subtree walk.

### The shape: the heading is the container

**Decided by the human, against this document's first proposal, and measured
afterwards.** `make_sections` wraps each section in a `Div` and makes the
heading the Div's first child. The first sketch here kept that shape. The
chosen shape **hoists**: the `Div` is absorbed into its own `Header`, which
becomes the parent of everything under it.

```
# Chapter                    document
                             └─ Header(level=1) "Chapter"        <- the container
A paragraph.                    ├─ Para "A paragraph."
                                └─ Header(level=2) "Subsection"
## Subsection                      └─ BulletList
                                      ├─ ListItem
- first                               └─ ListItem
- second
```

Three things this buys over the `Div` shape, all measured:

- **It adds no nodes at all.** The `Div` shape costs **+1,576** nodes on the
  corpus — exactly one per section, 19,538 → 21,114. Hoisted: **19,538 →
  19,538, a difference of zero.** The container was already there.

  *These figures were corrected on 2026-09-10, after the release.* The spec
  first said 14,153 and +1,546, both taken with the wrong denominator twice
  over: a `glob.glob("**/*.md")` that silently skips dot-directories and so
  measured 518 of the 520 documents `run.sh` reports, and a hand-rolled block
  count that never descended into list items. 1,546 is headings *at top level*;
  1,576 is headings *anywhere*, and 30 of them sit inside block quotes and
  lists. The **zero** was right in every framing, which is exactly why it
  survived — a difference of nothing is the one number a bad denominator
  cannot distort.
- **The tree does not get deeper.** `Div` takes max depth 8 → 9 and median 1 →
  2. Hoisted keeps a heading where a heading already was.
- **It dissolves the open workflow question.** `TODO-section-container.md`
  asked whether the human wants a *section* handle or whether clicking the
  heading is enough. Under `Div` those are two nodes and two handles. Hoisted
  they are one: you click the heading, and its fold covers the section.

**`record_hash` and `record_subtree_hash` now answer different questions for a
`Header`, and that is the point.** `record_hash` stays `f(type, params,
content)` — two `# Braindump` headings still hash identically, correctly,
because they *are* the same heading. `record_subtree_hash` folds what is under
it, so the two braindumps separate. This was confirmed with the human as the
expected behaviour rather than assumed.

### `make_sections` stays in the reader

The sectioning rule is **pandoc's**, applied by pandoc's own code through a Lua
filter, and only then hoisted. This is not stylistic: it means the rule for
setext headings, a level-3 following a level-1, and headings inside block
quotes is *adopted rather than authored*. Measured — `# One`, `### three`,
`## two` gives:

```
Div id='one'  →  Header(1)
  Header(1)          ├─ Header(3)      <- level 3 nests under level 1
  Div id='three'     └─ Header(2)      <- level 2 is its SIBLING
  Div id='two'
```

Defensible alternatives exist, and none of them is ours to defend.

**Two facts an implementer will otherwise discover the hard way.**
`make_sections` **moves the identifier off the `Header` onto the `Div`** — the
header's own attr becomes `['', [], [['number','1']]]` while the div carries
`['chapter', ['section'], [['number','1']]]`. Both must be kept or the hoist is
not reversible. And it **absorbs author-written `::: section` divs**: a
hand-written one containing a heading comes back with a generated id and a
number, identical in shape to any other section. There is therefore no
ambiguity to disambiguate — the filter normalises first, and the hoist operates
on one shape.

**`--section-divs` does not do this.** It is an HTML writer option and does not
reach the JSON writer; `pandoc -t json --section-divs` returns a flat list.

### The round-trip becomes a transform pair, deliberately

`records_to_ast` stops being the identity and becomes the inverse of the hoist.
The human accepted this explicitly. The guarantee weakens from *the translation
is identity* to *these two transforms compose to the identity* — which is
weaker, must hold across future pandoc versions and any new block type, and is
therefore **tested as a property over every fixture rather than trusted**.

Measured before speccing: `unhoist(hoist(ast)) == ast` holds on **518 of 518**
corpus documents, and the full `records_to_ast(ast_to_records(ast)) == ast`
holds on **518 of 518** against a sectioned AST.

*Rejected: keeping the sections in a separate layer.* It re-introduces the
staleness hazard the roadmap already declines to detect — a layer that must be
rebuilt whenever the document changes, with nothing to say it is out of date.

### TA revisions

**Option A, from `docs/design-0.3.0.md` §9: a revision re-mints the whole
tree**, and the roots chain with one `revision_of` edge. Unchanged blocks get
new guids. Only roots carry revision edges — never individual blocks, because
correspondence is computed by the positional walk `records.align()` already
performs, and one edge per block per revision would be a second graph the size
of the first.

This is the waste v0.2.15 refused for AoTA, and it is acceptable here for the
reason §9 gives: a transcript re-ingested daily grew ~700 nodes while re-minting
5,496; a README saved twice has neither that shape nor that frequency.

**Sharing unchanged blocks across revisions is booked, not chosen.** It gives a
block two `contains` parents and breaks `check`'s third invariant, which is what
makes `render` a tree walk rather than a graph walk. Splitting structure from
content — git's tree/blob model — is probably where this ends up, but it changes
what a document *is* and deserves its own conversation.

### Re-measure before building

- **The fold's cost on document trees**, which the skeleton demands. Taken:
  **0.64 ms/doc flat, 0.67 ms/doc sectioned** across 518 documents — 4% on a
  path that already shells out to pandoc. Not a constraint.
- **How many documents sections actually help.** The corpus says 25.1% have
  more than one heading — but the corpus is **92% rust-book**, one section per
  file, and is the wrong denominator. The human's own 29 documents:
  **75.9% have more than one heading and 65.5% genuinely nest**, 456 headings
  in all, one document with 67. Take this number again on whatever base exists
  when the work starts.

### What this release does not do

**No block sharing across revisions**, per §9 — booked with its measurements.
**No section-level `revision_of`.** Roots only; the section fold is what makes
per-section change *visible*, and an edge per section would be storing what the
walk already computes. **No re-digest tooling for pre-v0.2.16 bases** — every
record's shape changes, and the human's base was replaced on 2026-09-08 and is
empty, which is why this lands now rather than later.

---

## v0.2.17 — the list item is a container too

**The same shape v0.2.16 fixed for headings, one level down.** A `ListItem`
holding text and a nested list puts them side by side: the text and the
sub-list are *siblings*, so "everything under this bullet" is not a subtree
walk — exactly the complaint that produced sections.

```
- another thought              ListItem
    - something extra            ├─ Plain  "another thought"     <- logical parent
    - more on the extra          └─ BulletList                    <- its children, as a sibling
```

**Hoist it the same way**: the `ListItem`'s own text becomes the parent of what
follows it, `hoist`/`unhoist` gain one case each, and `records_to_ast` stays
the inverse it already is.

### Why now, before v0.3.0 and not after

**A tree-shape change after classification has to be paid for twice.**
`talks_about` edges point at block guids; re-digesting mints fresh guids; every
edge dangles and `check` fails on its second assertion. The only repair is to
delete the layer and run it again — and that run costs **money**, at the moment
the base is largest. The window is open now: the human's base holds two
documents.

It is also the cheapest this will ever be. `hoist`/`unhoist` exist as a tested
inverse pair, the sabotage pattern is written, and the expensive decision —
that a non-identity `records_to_ast` is acceptable, in exchange for structure
the graph should hold — was made and argued in v0.2.16.

### The survey: where else is a logical parent stored as a sibling

Asked directly, and answered by reading every branch of `records._block`.
**`ListItem` is the only remaining instance.** The others divide cleanly:

| construct | shape | verdict |
|---|---|---|
| `Header` / section `Div` | was sibling | **fixed in v0.2.16** |
| **`ListItem`** | `[Plain, BulletList]` — text beside its own sub-list | **this release** |
| `DefinitionList` | `DefinitionTerm` already **contains** its `DefinitionItem`s (`records.py`, `b.children(tg, items)`) | **already right** — and precedent that the codebase does this elsewhere |
| `Figure` | caption is a sibling of the content | **not the pattern.** A caption *describes*; it does not contain. The `Figure` is the container and both are its parts |
| `Table` | caption sibling of `TableHead`/`TableBody`/`TableFoot`; those correctly contain their rows | **not the pattern**, same reason |
| `BlockQuote`, `Div` | plain containers | nothing to fix |

**Measured on real material**, and the corpus understates it by more than half:

| | files | `ListItem`s | hoistable |
|---|---|---|---|
| test corpus | 520 | 1,751 | 138 — **7.9%** |
| the human's notes | 49 | **2,530** | 463 — **18.3%** |

Forty-nine notes hold more list items than the whole 520-file corpus. Sized on
the corpus alone this reads marginal, which is the same wrong denominator that
nearly killed sections at 25.1%.

**Most list items are already fine.** 2,066 of 2,530 have no block children at
all — `_list_item` collapses a single `Plain`/`Para` into the `ListItem` itself
with a `wrap` param. Only the multi-block ones carry the defect.

### What this release does not do

**No change to `Figure` or `Table` captions**, per the survey — a caption
describes rather than contains, and treating it as a parent would assert a
relationship the source does not have.

**No re-digest tooling.** Every record's shape changes and the base is empty;
that is the reason this lands now rather than later.

---

## v0.3.0 — the talks-about layer

**Status: specced, reviewed 2026-09-15 against shipped v0.2.17.** Written
2026-09-11 immediately after the design conversation that produced it and
deliberately before v0.2.17 was built, because the *reasoning* is what perishes
and this document is where this project keeps reasoning.

**The post-v0.2.17 review the draft asked for has now happened, and it found
three things.** The tree-shape dependency checks out — re-measured, a concept
map's frontmatter arrives as a typed `MetaBool`, the round-trip holds with it
present, and the body parses to label → grounding prose → sublabel with no new
mechanism, exactly as claimed. The cost table's prose contradicted its own
numbers (see "What it costs"). And the spec named no record shape, no cap
number, and no fixtures, which three new sections below now supply.

### What this is, and what it is not

**The first semantic layer means: connect blocks to topics.** A concept map the
human writes, blocks linked to the concepts they are about, and crude wiki-like
pages assembled from everything gathered under one concept.

**It is not `docs/design-naming.md`.** That document designs an *equivalence*
layer — Skolem terms, "is this the same thing I mean" — and took this slot
because `docs/design-0.3.0.md` names "the first semantic layer" twice without
ever defining it. Checked: `design-naming.md` contains **zero** occurrences of
"topic", "classify", "categor" or "talks_about", and so does
`TODO.md`, "Equality layers". The intended occupant was described in the notes
repository, in `semantic-connections.md`, which this section follows.

**They are not the same mechanism with different parameters.** A Skolem term is
a deterministic function of content, which is what lets `check` recompute it. A
topic assignment is a **judgement** and cannot be recomputed from the bytes.
And this layer must be allowed to **abstain** — the human's stated preference is
false negatives over false positives — where a Skolem function is total by
construction and never declines to name anything. Same storage shape, opposite
semantics. The naming layer is unscheduled, not cancelled.

### The concept map is one markdown file: frontmatter configures, headings are the concepts

**Settled 2026-09-14, after a proposal to use YAML was measured and dropped.**
The map has two jobs and they live in two parts of one file:

```markdown
---
concept_map: true
---

# Time

Anything about clocks, ordering, and replay.

## Replay

The replay capability, and why it kept surviving every cut.
```

- **The frontmatter is configuration.** `concept_map: true` today; run settings
  may join it later.
- **The body is the concepts.** A heading is a label, a nested heading is a
  sublabel, and the prose under each is its **grounding description** — the
  sentence that tells a cheap model what the label is *for*.

**This needs no new mechanism, which is why it won.** Measured 2026-09-14:
`commonmark_x` already parses YAML frontmatter; `ast_to_records` already stores
it verbatim in `document.params["meta"]`; `concept_map: true` arrives **typed**
as a pandoc `MetaBool` rather than the string `"true"`; and the round-trip
holds with frontmatter present. The body parses into exactly the tree wanted,
because v0.2.16 made a heading contain its section and v0.2.17 did the same for
bullets.

**The metadata has been stored since the beginning and never read.** This layer
is its first consumer — the digest-everything rule paying off a release at a
time: nothing had to be added, because nothing had been dropped.

*Rejected: a YAML file for the concepts.* It was the human's own first
proposal, and the objection behind it was correct — a file that is half query
and half result is the mixing this project avoids everywhere else. But that is
fixed by separating **input from output**, not by changing format: the map is
the input, and the collection pages below are a generated view. Markdown also
keeps the topic tree *in the graph* — labels are `Header` nodes, already
citable, already rendered — where a YAML map would need the builder to mint
nodes from a format nothing else reads, and PyYAML would be this project's
first new dependency since `jsonschema`.

**One sharp edge, and it has already cost something.** A description containing
`: ` must be quoted, or pandoc rejects the whole file. That is exactly what
broke `silent-failure-hunter.md` — a vendored plugin definition whose
`description:` held an unquoted `Daisy: "…"` — and because `digest` refuses a
batch on any failure, that one file blocked all 512 of its directory.

**Frontmatter is a guard, never a discovery mechanism.** `compost layer` is
pointed at a root guid explicitly and refuses if that root's `params["meta"]`
does not say `concept_map: true`. The tool never goes looking for concept maps
— that would be inferring a file's role from its content, which principle 2
refuses. It is a check against pointing the classifier at the wrong document.

### Two stages, and only the first is this release

**The classification is a layer. The collection page is a view.** Separating
them is what makes this release finishable.

| stage | what it is | this release |
|---|---|---|
| **1. classify** | one LLM pass: block → concept, `talks_about` edges | **yes** |
| **2. collect** | assemble every block under a label — *a pure function of the edges*, no model | **yes, as a view** |
| **3. rewrite** | an LLM writes readable prose from a collection, citing its blocks | **no — a later release** |

**Stage 2 is deterministic given stage 1**, so it belongs in `views.py` beside
`default-djot`, `default-html` and `default-md`: generated from records and
nothing else, disposable, rebuilt by `compost render`, carrying a handle on
every block. Two consequences fall out for free — a collection page **cannot
drift** from the classification, and deleting a run's edges makes its pages
vanish at the next render with no separate cleanup.

**The human's framing, and it is the reason for the split:** this first pass
produces a *collection* page, not a wiki page. The readable article is a second
rewrite that cites the blocks it drew on. Stopping at the collection still ends
the release with something to open, read and comment on — the whole *aerate the
compost* requirement — without waiting for the harder half.

*This also answers "is this really a layer build?"* The classification is — it
mints nodes and edges. The collection is not; it is a view. The broader
vocabulary review the human wants is booked for after v0.3.0.

### Decisions taken 2026-09-14

**6. Frontmatter configures, headings are the concepts** — above.

**7. The prompt is a text artifact.** A document like any other,
`--mutability=mutable`, so `revision_of` versions it automatically and the run
node carries its root guid. The "where does prompt versioning live" gap closes
on machinery that already shipped.

**8. A bad response is a loud error, and nothing is written.** Three checks,
all cheap: the count returned matches the count sent, every label returned
exists in the map, and every block id returned was one sent. No JSON grammar,
no schema coercion, no repair — *see the severity and frequency first*.

**9. A failed run writes nothing.** Refusal is the project default and it is
affordable while a full pass costs cents. Partial-run resumption is a real
question **at volume** and is deliberately deferred, with the note that it will
need designing rather than patching.

**10. The map is the source of truth for what exists.** A label removed from
the map stops collecting; its old `talks_about` edges stay, pointing at the
heading node they named, which remains true. The *view* simply has nothing to
render them under.

### Vocabulary — SKOS and Dublin Core, honoured explicitly

The project borrows PROV-O for `derived_from` and states the rule: a borrowed
name must declare what it enforces **and** what it does not. Two vocabularies
fit here and are worth borrowing rather than inventing:

| our thing | aligns with |
|---|---|
| a concept | `skos:Concept` |
| nesting in the map | `skos:broader` / `skos:narrower` |
| one whole map | `skos:ConceptScheme`, `skos:inScheme` |
| block → concept | `dcterms:subject` |
| the one primary concept | `foaf:primaryTopic` |
| the classifying model | `prov:SoftwareAgent` |
| one classification run | `prov:Activity` |
| who made this claim | `prov:wasAttributedTo` |

**SKOS settles tree-versus-map with evidence.** `skos:broader` is deliberately
**not transitive** — there is a separate `skos:broaderTransitive` — because real
concept schemes turn out to be poly-hierarchies. The people who standardised
this met the same question and declined to force a tree.

**`foaf:primaryTopic` earns its place.** Multi-label classification quietly
defeats the human's own abstention preference: every individual edge looks
defensible while the aggregate over-assigns. One primary per block gives a
measurable drift signal — count blocks whose primary is "none of these" — while
keeping the concept-map flexibility.

### Abstention is a node, one per map

**"None of these" is a real node, not the absence of an edge**, and there is one
per concept map. Two reasons, both load-bearing:

- Absence cannot distinguish *"considered and declined"* from *"not seen yet"*,
  and on a layer re-run as the map improves that is the difference between
  "done" and "needs another pass".
- Scoped per map because that is the only reading that stays true: *we tried to
  classify this with **this** map and nothing fitted.* Another map, with other
  concepts, may well succeed.

### The first LLM call in this project, and the constraints on it

**`TODO.md`, "Every AI call, audited" establishes that `src/` has never made one.** Every
`subprocess.run` in the tool is pandoc or graphviz. This is therefore the first,
by decision.

- **OpenRouter, not Claude Code.** A layer that only builds inside Claude Code
  means the base can only be built by someone with Claude Code and the result
  cannot be reproduced or audited. `tools/loop.py`'s hardcoded `claude` is the
  anti-pattern, already in the repo, to point at.
- **One seam**, the way `src/markdown.py` is the one pandoc seam and `READER`
  is defined once with a test that greps for it.
- **The suites never make a network call.** `tools/loop.py`'s injectable
  `ask=` is the shape that already works here.
- **No API key in the graph, in `storage/`, or in git.**

**The deeper consequence, and it is architectural.** An LLM judgement is the
first input to this graph that **cannot be recomputed from bytes**. The
round-trip is an acceptance test precisely because it can be re-run and
compared; run a classifier twice and it may produce different edges. That is the
third instance of one shape this project keeps meeting, after the missing
semantic clock (`TODO.md`, "The clock") and `design-naming.md`'s `scheme`. The
answer that worked twice applies again: **if it cannot be recomputed, the record
must carry enough to explain it** — model id, prompt version, the map revision
it ran against, and the run itself as a node.

That is what makes *aerating the compost* possible: open it, read it, point at
the exact place, ask for a fix.

### One run, deletable whole

Every node and edge a run mints is attributed to one `prov:Activity` — a
`run_id`. Delete the run and everything it produced goes with it, in one
predicate, including from the DuckDB view. This is the layer's only inverse and
it is the same one the design already offers elsewhere: delete a whole file one
run wrote.

**One run classifies against one map**, producing one `run_id` and one
abstention node. That keeps delete-together exact.

### `--cost-calculation`, and why it is more than a convenience

```
compost layer concept-map --cost-calculation [--model=<openrouter-model>]
```

With the switch, **no API call happens**. Local tokenisation counts what would
be sent and prints it; with `--model`, the price per million tokens is fetched
and multiplied.

**This is the one deterministic part of an LLM layer**, so unlike the
classification itself it can be a tested property. It also lets the human
compare models on a task nobody has measured — the working hypothesis, stated
by them, is that semantic categorisation will not need the most expensive
models.

### What it costs, measured — and batching is not an optimisation

Taken 2026-09-11, before any API call existed, so the numbers cost nothing to
get. **Context** is the ancestor path, which v0.2.16 and v0.2.17 made a single
walk.

| | files | classifiable blocks | block text | ancestor context | total |
|---|---|---|---|---|---|
| test corpus | 520 | 12,296 | ~514k tokens | ~178k | **~692k** |
| the human's notes | 50 | 4,845 | ~108k | ~75k | **~183k** |

**Corrected 2026-09-15: this table's prose and its numbers disagreed, and the
numbers were right.** The paragraph above used to define a classifiable block
as `Para`, `Plain`, `ListItem`, `Header`, `CodeBlock` and `BlockQuote` with
non-empty text. Re-measured against the current tree — corpus pin confirmed
intact at **19,400 nodes**, exactly what `verify-0.2.17.sh` asserted — that
definition yields **14,298** blocks and **~602,629** estimated tokens, not
12,296 and ~514,343. The difference is **2,002**, which is exactly the corpus's
`CodeBlock` count, and excluding them reproduces both published figures to the
character: **12,296 blocks, 2,057,373 chars, ~514,343 tokens.** So the table
was measured without code blocks while the prose claimed them.

**`BlockQuote` was a no-op in both readings.** It carries its own text **0 of
159** times in the corpus, because a block quote is a container and its prose
lives in the child `Para`s that are already counted. Naming it changed nothing
and hid that fact.

**CLASSIFIABLE is therefore `Para`, `Plain`, `ListItem`, `Header` — one named
constant in `src/layers.py`, one line to change.** Two reasons beyond matching
the measurement. A code block has no prose *about* a topic, so classifying one
invites exactly the false positive the human's stated preference rules against;
and code blocks are the largest blocks in the corpus, so they dominate the size
cap while contributing the least judgement. This is a **query-time** filter,
which the digest-everything rule explicitly permits — the bytes are all in the
graph, and widening the constant reclassifies without re-importing anything.

**If the human wants code blocks classified, this is the line to change and the
cost table moves to 14,298 / ~602,629.** Flagged rather than decided silently,
because it is the only place the spec contradicted itself.

At a cheap model's prices that is **cents**, and the worry that started this —
that re-running on a large corpus gets expensive — does not survive contact with
the material. *But only if the calls are batched*, and that is the finding:

A real concept map — `topic-list-raw.md`, 353 headings — is **~2,809 tokens**,
and **it is re-sent with every call**. Classifying the human's 4,845 blocks:

| | calls | input tokens | the map's share | at $0.10/M |
|---|---|---|---|---|
| one block per call | 4,845 | **13,792,737** | **98.7%** | $1.38 |
| 20 blocks per call | 243 | 865,719 | 78.8% | $0.09 |
| 100 blocks per call | 49 | **320,773** | 42.9% | **$0.03** |

**Forty-six times cheaper, and the content is identical.** One block per call
spends 98.7% of the budget re-sending the same map. This is the same shape as
v0.2.15's delta ingest: *not an optimisation but a requirement*, because the
naive form is dominated by re-transmitting what has not changed.

So **the batch size is a first-class parameter**, not a tuning detail, and
`--cost-calculation` must report it — a number that changes by 46× with one flag
is the number the operator most needs to see before committing.

### Decisions taken 2026-09-11

**1. Every classifiable block gets a topic, sections included.** Not just
leaves. The human's reason is the interesting one: *how well a section's topic
matches its children's is itself a measurement*, and it is only available if
both are classified. Disagreement between a parent's topic and its children's
becomes a quality signal for the classifier rather than a thing to prevent.

**2. Batch 100, and it fits.** Measured against the human's own notes: the
per-block payload is **median 161 chars, p95 417, max 2,129**, so a batch of
100 plus a 353-heading map is **~6,800 tokens typically and ~18,500 worst
case** — comfortable in any current context window, and 200 would also fit.
100 is a starting point to be revised against real runs, not a constant.

**3. One run per concept map, and it changes the CLI.** Confirmed as the
accumulation policy. It also surfaces something no previous layer needed:
**`compost layer` must take a root guid**, because the concept map is an
*ingested document* and the builder has to be told which one. Every existing
builder derives from the base as a whole; this is the first that takes an
argument naming material already in it. `layer NAME [--by SCHEME]` grows a
third form.

**4. Tokenisation is an estimate, and says so.** The deciding fact is that an
**offline exact count is not achievable across the model families named**
(Claude, Gemini, OpenAI): as far as I can establish, Anthropic publishes no
offline tokenizer — counting tokens is itself an API call — which would defeat
`--cost-calculation`'s one hard promise of making no network call. So the
estimate is not a compromise for the sake of one fewer dependency; it is the
only honest offline answer. **Every estimated number must be labelled as an
estimate** where it is printed. The character count and the call count are
exact and must be reported as such.

**5. HTTP: the standard library.** `serve.py` already uses stdlib
`http.server`, so this is precedent rather than novelty, and the whole surface
is one POST with a JSON body. `requests` would add a dependency to save a few
lines and would make `pyproject.toml`'s `dependencies = []` — a property this
project has defended, requiring a written justification even for `jsonschema` —
no longer true. Timeouts and a small retry loop are explicit rather than
inherited, which for a paid endpoint is a feature.

### The records this mints — decided 2026-09-15

**The spec had fourteen guarantees and seven build steps, and no record shape
at all.** Guarantee 8 says `check` reports a second primary; nothing said what
a primary *is*. This section fills that in, and it is the one part of v0.3.0
the human has not reviewed — **overrule it before the implementer starts, not
after.**

The schema forced the question. `tools/record-schema-1.json` sets
`"additionalProperties": false` on both nodes and edges, with a closed `enum`
for node `type`, edge `type` and `layer`. So **every name below is a schema
change**, and an implementer who invents one gets a record that fails
`test_grammar` rather than one that quietly works.

| record | shape |
|---|---|
| node `concept_run` | one per run, `UNCONTAINED`. **Its own guid is the run id.** `params`: `model`, `batch_size`, `prompt_version` |
| node `abstention` | one per run, `UNCONTAINED`. The "none of these" target |
| edge `talks_about` | block → `Header` (a concept), or block → `abstention`. Props: `primary` (bool), `run` (the `concept_run` guid) |
| edge `used` | `concept_run` → the map root, and `concept_run` → the prompt root |
| layer `concept-map` | the `layer` value on every record the run mints |

**`used` is `prov:used`, and that is why it is a separate type rather than
`derived_from`.** PROV says an *Activity* `used` an *Entity* and an *Entity*
`wasDerivedFrom` an Entity. A run is an Activity; the map and the prompt are
Entities it consumed. Reusing `derived_from` — which in this project means
document → blob — would claim the run was *made of* the map. **What it
enforces:** the map and prompt revisions a run consumed are edges, so `check`'s
dangling-endpoint assertion protects them and deleting a map out from under a
run is caught. **What it does not:** it says nothing about whether the run
succeeded, and nothing about order.

**`talks_about` is `dcterms:subject`; `primary: true` is `foaf:primaryTopic`.**
Carrying the primary as a *prop on the same edge type* rather than as a second
edge type is what makes guarantee 8 checkable in one pass, and what keeps a
block's topics a single list to read.

**The run id is the node's guid, not a separate field.** A `run_id` string
beside a `concept_run` guid is two identifiers for one thing, and the second
one is the one that drifts.

**The fifteenth `check` assertion — this is build step 8, and it was missing.**
`records.check()` holds fourteen; guarantee 8 needs a fifteenth:

> Within one run, a block that carries any `talks_about` edge carries exactly
> one with `primary: true`.

Scoped **per run**, because two runs over the same base legitimately give the
same block two primaries — one each. Phrase the problem the way the existing
fourteen do: `block {guid} has {n} primary talks_about edges in run {run},
expected 1`. A block skipped for size carries no edges at all and is not
caught by this — that is guarantee 10's job, and the two must not be conflated.

**`UNCONTAINED` grows by two** in `src/records.py`, beside `file`, `blob`,
`alias`, `unresolved_citation` and `display_name`. Both new node types are
parentless leaves, exactly like the placeholders `_citation` already mints, so
`_entity()` in `src/layers.py` is the function to reuse.

### The per-block size cap is 8,000 characters — measured 2026-09-15

The spec specified a cap and chose no number. Measured over the 520-document
corpus, **14,298** classifiable-including-code blocks:

| median | p90 | p95 | p99 | p99.9 | max |
|---|---|---|---|---|---|
| 102 | 412 | 513 | 738 | 1,072 | 2,120 |

**8,000 skips 0 of 14,298.** It is 7.5× the corpus p99.9, so it never fires on
normal material; it is ~2,000 estimated tokens, so one block can never be more
than about a third of the ~6,800-token typical batch; and it is 0.6% of the
**1,350,840-character** block the notes base really holds, so the pathological
case is caught by a wide margin.

**A consequence for the tests: the corpus cannot exercise this.** Its largest
block is 2,120 characters, so guarantee 10 needs a *synthetic* over-cap block
in a fixture. The 1.35M-character block is field confirmation, not a test
input — it is in the human's private base and no suite may read it.

**A finding, not a mandate: two limits may not be enough.** A hundred blocks at
8,000 characters each is 800,000 characters in one batch. That cannot happen on
any material measured, but nothing prevents it. A third limit — close the batch
on total characters as well as on count — is the obvious guard. It is left to
the implementer to report on rather than specified, because adding it
unmeasured is the tuning-before-measuring this project avoids.

### What is still open — and it is now only the prompt

**The prompt has a draft at `prompts/concept-map.md`, and the implementer is
free to change it.** It is a text artifact with a `version` field for exactly
that reason: decisions about batching, the id format and the answer format may
well want it different, and those are discovered while building. What follows
is what it must keep, not how it must read.
What it needs, from the human's own framing:

- **written for a cheap model**, which is the working hypothesis and which the
  cost measurement says is affordable to test
- **the block arrives with its ancestor path**, rendered as the heading and
  bullet chain above it — which v0.2.16 and v0.2.17 made a single walk, and on
  which **38.7%** of the human's blocks depend completely, carrying seven words
  or fewer of their own text
- **siblings batched together share one path**, so a chain is sent once per
  group rather than once per block
- **abstention invited, not merely permitted** — a model told "classify this"
  will not decline, and the stated preference is false negatives over false
  positives. The map's own "none of these" is named as a valid answer.
  **Without overdoing it**, or the layer returns only a few very strong hits.
- **the answer is a label, optionally a sublabel**, both drawn from the map

**And one measurement stays open.** The none-of-these rate is the quality
signal for the map — but only on material worth classifying. Measured on the
notes repository: **14.1% of blocks are both short and have no ancestor path**,
almost all of it vendored plugin documentation rather than the human's own
writing. On that material a high abstention rate would mean *the material is
unclassifiable*, not *the map is wrong*, and the two are indistinguishable from
outside. Classify the human's own notes separately, at least first.


---

## Where the ledger went, and why TA was renumbered

**The ledger is no longer a release.** What was v0.2.16 — retraction,
provenance, replay — moved to **`TODO.md`, "The clock"** on 2026-09-09, whole and
with its measurements. **TA moves up into this number**, so v0.2.16 is
`revision_of` on roots and full-tree revisions, and the path to v0.3.0 is one
release shorter.

**Anything written before this renumbering calls TA "v0.2.17"** — v0.2.15's
CHANGELOG entry among them, correctly, because that is what it was called when
it shipped. Those are history and are left alone. Current documents and code
say v0.2.16.

### Why the ledger came out

Measured before designing, as the skeleton demanded: *how many records would a
real base retract?* Against `base-v0.2.13-2026-09-08` (42,613 nodes), **11,641
— 27.3%** sit under 10 superseded re-ingest roots, and nothing else the design
expected to retract is present at all: **0** duplicate layer triples across
35,902 layer edges, 7 placeholders.

Then the part that decided it. Aligning each superseded root against its
replacement: **9 of 10 pairs are exact prefixes — 11,433 of 11,641 nodes,
98.21% of the older trees.** Every append-only source aligns exactly; the one
divergence is `compost.md`, an edited document, at node 3 of 211. **So the
27.3% is 98.21% AoTA and 1.79% TA** — v0.2.15 prevents the first accruing and
`revision_of` is the mechanism for the second. Retraction's only measured
customer is already handled by the releases either side of it.

Provenance is largely built already (`tool_version` on every edge since v0.2.8)
and wants queries rather than records. **Replay is the part that is actually
wanted**, and it is blocked on the one thing this project has now declined to
build three times — a semantic clock. `TODO.md`, "The clock" is that thread pulled
together: PROV's ordering constraint, the `immutable` contract, and blob
currency are the same missing thing, and replay is the first instance with no
structural way around it. It deserves its own decision, not a corner of a
release doing two other things.

### Why removing it is safe

`docs/design-0.3.0.md`: v0.3.0 is *"change, the text artifacts, and the first
semantic layer"* — the ledger is not in the sentence, and §12 says each version
is provable alone. The semantic layer's own inputs were checked directly:
`TODO.md`, "Equality layers" mentions retraction, provenance and replay **not at
all**; `docs/design-naming.md` mentions retraction **once**, in "Still open",
as a question that only arises if retraction exists and that already carries
its provisional answer.

### What v0.2.16 now is

**TA — `revision_of` on roots, full-tree revisions.** Unchanged in content from
the v0.2.17 entry it replaces; re-measure the fold's cost on document trees
first, and `TODO-section-container.md` decides by here. `--updates` against a
`mutable` root is refused today with a message naming this version, and that
refusal is what this release lifts.

## v0.2.17 → v0.3.0 — skeleton only

Specced one at a time, each immediately before its agent runs, with the previous
release's measurements in hand. This is deliberate: v0.2.13 alone moved from
*"blocked on a 59-param annotation pass"* to a mechanical rule, nearly cut the
fold and then reinstated it, surfaced a four-version-old data loss, and split
into two releases — none of which was predictable from the design document that
preceded it.

| version | must achieve | re-measure first | must not foreclose |
|---|---|---|---|
| **v0.2.15** AoTA | `mutability` declared and checked, `--updates`, append, delta ingest | done: 9,217/9,217 under the delegation-following walk | non-append-only sources; async alignment; the storage revamp |
| **v0.2.16** TA | **shipped 2026-09-10** — `revision_of` on roots, sections as containers | done: 19,538 of 19,538 nodes, zero added | — |
| **v0.2.17** the list item | hoist `ListItem`, the last place a logical parent is a sibling | done: 463 of 2,530 list items hoistable in the human's notes, 18.3% | — |
| ~~the ledger~~ | **removed from the line 2026-09-09** — retraction has no measured customer, replay needs a decision of its own | done: 11,433 of 11,641 superseded nodes are exact prefixes, 98.21% | `TODO.md`, "The clock" holds it whole |
| **v0.3.0** | **the talks-about layer** — blocks to concepts, drafted above | the none-of-these rate on a lived-in base, and the cost per run | the naming/equivalence layer, which is unscheduled rather than cancelled |
| **after v0.3.0** | the storage revamp — `TODO.md`, "The storage revamp" | duplicate bytes as a fraction of `storage/` | — |

**The storage revamp is deliberately not next**, and the reasoning is in
`TODO.md`, "The storage revamp" with its measurements. Short form: v0.2.15 makes
re-ingestion routine and so makes storage grow by a whole file each time, but
that cost is **disk rather than correctness** — every byte is still there, twice,
and `blob.bytes_sha256` makes the duplicates findable by query rather than by
migration. It is the most recoverable waste in the project. The drops v0.2.13
found were the opposite and that is why they could not wait. The revamp is also
preparation for Skolemization, whose consumer is the semantic layer that ships in
v0.3.0 — designing it first would fix a criterion before the thing that needs it
exists.

---

**What is no longer in this file.** Three forward-looking sections were moved
out on 2026-12-11, because 80% of this file is the record of shipped versions
and the plan was buried in it. *Open questions carried forward* and *Beyond
this window* are in `TODO.md`, under "Carried in from the roadmap". *Risks
accepted without mitigation* is in `docs/decisions.md`, which is where a thing
deliberately not fixed belongs. Nothing was deleted.
