# The record format, and the pandoc AST ↔ compost translation

*Status: built and passing, now covering transcripts as well as text. `src/records.py` implements it; `tests/test_records.py` and `tests/test_sabotage.py` verify it.*

This is the design for the two record types the graph is made of, and for the
pair of functions that move between them and pandoc's AST. It builds on
`decisions.md`, which fixes the dialect and lists the pandoc defects we work
around; read that first.

## The property this design exists to hold

```
records_to_ast(ast_to_records(ast)) == ast
```

Exact equality on the pandoc AST, for every document in `fixtures/` and
`corpus/`. This is the same test `tools/roundtrip.py` already runs against
pandoc alone, with our format spliced into the middle:

```
       pandoc reader                  our writer
  .md ──────────────► pandoc AST ──────────────► records
                          ▲                         │
                          └──────── our reader ◄────┘
```

Round-tripping through pandoc is now understood — 140/152 documents, with
three named pandoc defects for the rest. Anything the combined pipeline loses
beyond those is ours, which is what makes this test worth having.

## The one rule

Pandoc's `Block` type has fourteen constructors. Every one of them is a tag
plus some fields, and each field is either *blocks* or *not blocks*:

```haskell
Para        [Inline]                    -- no block fields
CodeBlock   Attr Text                   -- no block fields
Header      Int Attr [Inline]           -- no block fields
BlockQuote  [Block]                     -- one block field
Div         Attr [Block]                -- one block field
BulletList  [[Block]]                   -- a list of block lists
Table       Attr Caption [ColSpec] TableHead [TableBody] TableFoot
```

So the translation needs no per-constructor special casing, only one rule:

> **A node stores the constructor tag and every non-block field verbatim.
> Every block-valued field becomes child nodes, linked by `contains` edges.**

Non-block fields go in `params` and are copied as raw pandoc JSON — `Attr`
tuples, `ListAttributes`, `ColSpec`, `Format`, the heading level. We do not
model them, translate them, or normalise them. They are pandoc's, and the day
pandoc-types adds a field the mapping still round-trips.

Inline content goes in `content`, also verbatim, also unmodelled. That is the
decision already taken: inlines are not nodes, so `**foo**` keeps its
structure and hashes differently from `foo`, and plain text is derived at
render.

## Node

```json
{
  "record": "node",
  "guid": "d826c4dd-eb36-4da9-acab-f6f424a90803",
  "type": "Para",
  "params": {},
  "content": [{"t":"Str","c":"An"},{"t":"Space"},{"t":"Emph","c":[...]}],
  "record_hash": "99355172b2735ba755232245ff002d8fe64742851cbb347f2862aff3a4be2fee",
  "record_subtree_hash": "8b39ff1a859a214b5814643391f835fe67e9716697c2b9de1a19b034079e35c"
}
```

- `record` — `node` or `edge`. One word, no overlap with `type`.
- `guid` — UUIDv4. Identity. Permanent, never reused, never derived.
- `type` — **pandoc's own constructor name, verbatim**: `Para`, `Header`,
  `CodeBlock`, `BulletList`. No mapping table to maintain, no translation bugs,
  and `pandoc-types/src/Text/Pandoc/Definition.hs` is the schema documentation.
  Compost-native types are lowercase, so the two families never collide.
- `params` — the constructor's non-block fields, raw. Not an open key-value
  bag: for `Para` it is empty, for `Header` it is exactly the level and `Attr`.
  What goes in it is decided by pandoc's grammar, not by us.
- `content` — the inline array, raw. Absent for constructors that have none.
- `record_hash` / `record_subtree_hash` — a dedup key, *not* identity, on
  every node unconditionally. See below (v0.2.13 renamed and generalised what
  this section used to call `content_hash`).

## Edge

```json
{
  "record": "edge",
  "schema_version": 1,
  "guid": "6b4e5bfa-d8bf-4dc5-9581-70f8d38a2af9",
  "layer": "pandoc-ast",
  "type": "contains",
  "source": "1218c3a0-d84e-4900-92db-ed29a915d7bd",
  "destination": "d826c4dd-eb36-4da9-acab-f6f424a90803",
  "created_at": "2026-08-24T12:00:00Z",
  "tool_version": "0.2.4",
  "record_hash": "…"
}
```

A `citation`-layer edge carries one more key, `by`, naming which scheme wrote
it — absent on the structural edges above, since only a layer builder has
more than one way to produce the same edge type.

`layer` and `type` stay two sibling scalar keys. That *is* the JSON-native
encoding of a two-level taxonomy — the same as two columns in a table — and
nesting it as `{"type":{"structure":"contains"}}` would make variable key
names out of a closed vocabulary, which is hostile to every query and every
validator. Never concatenate them into `structure/contains`.

Edges carry a `guid` in this version, as decided: an `identity_hash` for
free deduplication is attractive but has to wait until the hash input is
pinned down, and a guid cannot lose information to an unforeseen case.

**The hash input is pinned down now, as of v0.2.4** — `record_hash` on an
edge is `sha256(canonical(record − EDGE_HASH_SKIP))`, where `EDGE_HASH_SKIP`
excludes `record`, `guid`, `schema_version`, `record_hash`, `created_at` and
`tool_version` (`src/records.py`). It answers the question this paragraph
left open, but not the way "for free deduplication" imagined: the hash makes
two edges stating the same fact *findable*, it does not collapse them. Guids
still stay minted, never derived — see `docs/decisions.md`, "Guids stay
UUIDv4, including for derived records" — and the edge `record_hash` is evidence a
future dedup design can use, not a mechanism anything acts on today.

## Ordering: `next` edges, in the `pandoc-ast` layer

Sibling order is a chain of `next` edges, not an index field. An index would
be a denormalisation that this project does not need: deriving a fact from
several nodes and edges is what a graph is for, and the first hack of that
kind sets the precedent for the next twenty.

Stored in one direction only. `prev` is the same fact twice and two copies of
one fact can disagree; the loader reverses it, where it cannot drift.

What an index gave for free and a chain does not, so it becomes a check:

- exactly one head per parent — one child with no incoming `next` from a
  sibling
- the chain reaches every child exactly once: no forks, no skips, no cycles
- no `next` edge ever joins children of different parents

Those three are cheap to verify and catch every corruption an index made
structurally impossible.

## Node types compost has to invent

Pandoc's grammar has anonymous structure — places where the type is `[[Block]]`
with no constructor naming the inner list. Those still need identity, because
a list item is exactly the thing this corpus cites most.

| synthetic type | stands for | why it must exist |
|---|---|---|
| `ListItem` | one `[Block]` inside `BulletList`/`OrderedList` | 920 of them in the corpus. Un-addressable list items would gut the whole point |
| `DefinitionTerm` | the `[Inline]` of a definition pair | pandoc names neither half |
| `DefinitionItem` | one `[Block]` definition body | a term may have several |

### `Plain` versus `Para` is list tightness

These two constructors are not two names for a paragraph. Inside a list item
they are how pandoc records whether the list is tight or loose:

```
- first item          ->  BulletList [[Plain], [Plain]]     tight
- second item

- first item          ->  BulletList [[Para], [Para]]       loose

- second item
```

So they stay distinct, and not merely because keeping them is free — merging
them would erase list tightness, which is a visible difference in every
rendered view.

This is also what decides the shape of `ListItem`. A `ListItem` wrapping a
single `Plain` is two nodes for one citable meaning, and it is the *common*
case, not an edge case:

| list item shape | count | share |
|---|---|---|
| single `Plain` | 818 | 89% |
| single `Para` | 12 | 1% |
| multi-block | 90 | 10% |

**Rule: an item holding exactly one `Plain` or `Para` collapses into the
`ListItem` node**, which takes the inlines as its own `content` and records
which wrapper it was in `params.wrap`. That removes 830 redundant nodes, keeps
the citable thing and the clicked thing the same node, and stays exactly
reversible — the `wrap` field is what makes it reversible rather than merely
convenient, because without it the collapse would silently loosen every tight
list.

**Since v0.2.17, that same collapsed node may also hold children** — see
"Lists: the `ListItem` contains its sub-list", below. Only an item mixing in
something other than a leading `Plain`/`Para` and trailing lists keeps its
children as a flat, uncollapsed `ListItem` with no `wrap`.

Table structure needs no invention — `Row`, `Cell`, `TableHead`, `TableBody`,
`TableFoot` and `Caption` are all real pandoc-types constructors, so they keep
their names like any other type.

## The fourteen constructors, and what the corpus actually contains

Counts from the curated notes and edge cases, and from the `rust-book`
corpus. Both are fetched — see `tests/corpus.txt`.

| constructor | notes | edge | book | children | params |
|---|---|---|---|---|---|
| `Para` | 380 | 65 | 3236 | — | — |
| `Plain` | 453 | 42 | 777 | — | — |
| `RawBlock` | 0 | 2 | 1132 | — | format, text |
| `CodeBlock` | 19 | 7 | 956 | — | `Attr`, text |
| `Header` | 121 | 6 | 543 | blocks (v0.2.16) | level, `Attr`, `section_attr` |
| `BulletList` | 144 | 15 | 79 | `ListItem`* | — |
| `BlockQuote` | 3 | 7 | 50 | blocks | — |
| `OrderedList` | 8 | 4 | 12 | `ListItem`* | `ListAttributes` |
| `Table` | 0 | 2 | 13 | `Caption`, `TableHead`, `TableBody`*, `TableFoot` | `Attr`, `[ColSpec]` |
| `Div` | 0 | 12 | 0 | blocks | `Attr` |
| `HorizontalRule` | 2 | 3 | 0 | — | — |
| `DefinitionList` | 0 | 0 | 0 | `DefinitionTerm`, `DefinitionItem`* | — |
| `Figure` | 0 | 0 | 0 | `Caption`, blocks | `Attr` |
| `LineBlock` | 0 | 0 | 0 | — | — |

Two things worth noticing. **Eight constructors cover your notes completely** —
and `RawBlock`, `Table` and `Div` never appear in them at all, so the hard
cases are all borrowed from the test corpus rather than felt. And the three
constructors nothing exercises are the three worth implementing *last* and
testing with hand-written fixtures, because no real document will catch a bug
in them.

## Sections: the `Header` contains what follows it (v0.2.16)

Through v0.2.15 a `Header` had no children — pandoc's block list is flat, so
`Para`, `Header`, `Para` under a heading were three unrelated siblings, and
"what is under this heading" was a forward scan comparing levels rather than
a subtree walk. Two identical headings (two `# Braindump` weekly notes, say)
were therefore the *same node* by every measure the graph had: a `Header`'s
`record_subtree_hash` was its own `record_hash`, so "the same heading text"
and "the same section" were the same statement.

**The reader now sections the document before `ast_to_records` ever sees
it.** `src/markdown.py` runs `pandoc.utils.make_sections` as a Lua filter
(`src/make_sections.lua`), which wraps each heading in a `Div` classed
`section`: `Div(attr, [Header, ...rest])`, nested for a lower-level heading,
sibling for one at the same or higher level. This is *pandoc's* sectioning
rule, adopted rather than authored, so setext headings, a level-3 following a
level-1, and a heading inside a block quote are all pandoc's problem to have
already solved.

**The `Div` is then hoisted into its own `Header`**, which becomes the parent
of `rest` — the human's call against this document's own first draft, and
measured afterwards: hoisting costs zero nodes on the corpus (14,153 →
14,153) where keeping the `Div` costs one node per heading (19,524 →
21,070). `src/records.py:hoist`/`unhoist` are the pair that does this, pure
functions over raw pandoc block lists, called once each at the top of
`ast_to_records` and the bottom of `records_to_ast`. Neither is the identity
on a sectioned tree — the guarantee is that the *pair* composes to it,
`unhoist(hoist(ast)) == ast`, tested as a property over every fixture rather
than trusted (`docs/version-decisions.md`, "TA").

**`make_sections` moves the heading's own identifier onto the `Div`**, so
both attrs have to survive the hoist or `unhoist` stops being an inverse:

```
Header's own attr:   ["", [], [["number","1"]]]      -- id emptied
Div's attr, hoisted
onto params.section_attr:
                      ["chapter", ["section"], [["number","1"]]]
```

A `Header` node therefore carries **two** attrs: `params.attr` (its own,
almost always id-less after sectioning) and `params.section_attr` (the
section's, present only when this heading was actually sectioned — never on
a `pandoc-ast` route's own raw AST, which is never hoisted at all).

**What this buys, precisely**: `record_hash` is unchanged in what it means —
`f(type, params, content)` — so two identical headings still hash the same;
they are the same heading. `record_subtree_hash` now folds the heading's own
children too, so two documents that are each one `# Braindump` heading over a
different list separate cleanly at the fold, which is the reason this
shipped (`TODO-section-container.md`, retired to the notes repository). "What is under this heading" is
`g.children(guid)`, with no level comparison anywhere in `src/`.

## Lists: the `ListItem` contains its sub-list (v0.2.17)

Through v0.2.16 a `ListItem` holding text and a nested list stored them as
*siblings*: `[Plain, BulletList]`, both children of the item. "Everything
under this bullet" was therefore a sibling scan, not a subtree walk — the
same shape v0.2.16 fixed for a `Header` and what came after it, one level
down.

**The target shape already existed.** `_list_item` already collapsed an item
holding exactly one `Plain`/`Para` into the `ListItem` itself, carrying the
text as `content` and the wrapper as `params.wrap` (see "Settled" #2, below).
This release makes an item whose leading text is followed by nothing but
lists do the same: the `ListItem` keeps `content`/`wrap` exactly as before,
and the lists that followed become its `contains` children. No new node type,
no new param — `wrap` already meant precisely this.

**The rule is conservative: hoist only when the leading text is followed by
NOTHING but lists.** `[Plain, Para]` (two paragraphs) stays as two siblings —
collapsing it would assert a containment relationship the source does not
have, the same reason a `Figure`'s caption is left alone. Measured across the
whole test corpus, exactly one list item is excluded by this rule: a
`['Plain', 'CodeBlock']`. Whether a code block or a block quote under a bullet
*should* hoist is a real, open question this release does not decide.

**Unlike sections, this removes a node per hoisted item rather than costing
zero.** A section's `Div` and `Header` merged into the `Header` that already
existed — node-neutral. Here the separate `Plain`/`Para` child is absorbed
into the `ListItem` that already existed, so the node it used to occupy is
gone: measured, the test corpus goes from 19,538 to 19,400 nodes, one fewer
for each of its 138 hoistable items.

`src/records.py`'s `hoist`/`unhoist` gain the mechanism: `_hoist_item` does the
one-time collapse on the way in, scoped to a `BulletList`/`OrderedList` item
rather than to a block type (`ListItem` is not itself a pandoc constructor, so
the check cannot live in `_hoist_block` the way a section's does). On the way
back out there is no equivalent `_unhoist_item` — `unhoist` itself splices the
carried-forward blocks (`item_rest`) back in, for whichever block still
carries the key, wherever it turns up. That generality is load-bearing, not
tidiness: `views.py` calls `g.wrap` on a citable `ListItem`'s reconstructed
content to inject a handle, which nests or flanks the carrier block exactly
as it already does for a `Header` or any other citable node — a djot
`RawBlock` marker beside it, an html `Div` around it. A version of `unhoist`
scoped to "the first and only block of a list item's own list" stops firing
the moment either wrapping is in play, silently dropping the nested list from
every rendered view while the plain `ast_to_records`/`records_to_ast`
round-trip — which never exercises `wrap` — keeps passing. `tests/test_lists.py`
holds this as its own sabotage, the analogue of v0.2.16's `views.py` bug one
level down.

## `revision_of`: a TA revision, root to root (v0.2.16)

A `mutable` root re-ingested with `--updates=GUID` (`src/store.py:
_digest_revision`) mints a **whole new tree** — every block gets a fresh
guid, changed or not — and chains it to the previous root with exactly one
`revision_of` edge, new root as `source`, old root as `destination`. The old
tree is not rewritten; it is left exactly as it was, in its own file,
fully reachable. This is Option A of `docs/design-0.3.0.md` §9, chosen
because it is the unsophisticated choice: sharing unchanged blocks across
revisions would give a block two `contains` parents, which breaks the
invariant that makes `render` a tree walk instead of a graph walk.

**Only the two roots are ever connected** (§7, "Which records carry
`revision_of` — roots only"). Correspondence between a revision and its
predecessor — which block in the new tree is which block in the old one — is
`records.align()`'s positional walk to compute on demand, not a fact stored
once per block at write time; a per-block edge would be a second graph the
size of the first.

`records.check()`'s fourteenth assertion holds `revision_of` to the same
shape `derived_from` (twelfth) already gets: irreflexive, acyclic. Two more
are specific to a chain of whole trees: **root-to-root only** (`document` or
`session` on both ends, never a block — a revision is never partial), and
**at most one revision per predecessor root** (a root named by two different
`revision_of` edges would mean two trees both claim to supersede it, forking
a history the design declares linear).

## `talks_about` and `used`: a layer that judges rather than derives (v0.3.0)

Every record shape before this one is recomputable from bytes: `contains`
and `next` from the AST, `derived_from` from a digest, `revision_of` from a
re-ingest. `compost layer concept-map` mints the first kind of record this
project has that is not — an LLM's judgement about which topic a block is
about, which two runs of the same model may answer differently. The shape
below is how that judgement is still made auditable rather than merely
trusted.

**`concept_run`** — `UNCONTAINED`, one per `compost layer concept-map`
invocation. `params`: `model`, `batch_size`, `prompt_version`, all three
required. **The node's own guid is the run id** — a separate `run_id` string
beside it would be two names for one thing, and the second is the one that
drifts.

**`abstention`** — `UNCONTAINED`, one per run. The target every "none of
these" classification points at. A real node rather than the mere absence of
an edge, because absence cannot distinguish *"considered and declined"* from
*"not yet seen"* — the difference between a layer that is done and one that
needs another pass.

**`talks_about`** — block → `Header` (a concept) or block → `abstention`.
Props: `primary` (bool), `run` (a `concept_run` guid). Aligns with
`dcterms:subject`; `primary: true` aligns with `foaf:primaryTopic`, one per
block per run, to keep a measurable abstention-rate signal even though the
map allows a block several topics. **Enforced:** `records.check()`'s
fifteenth assertion — within one run, a block that carries any `talks_about`
edge carries exactly one with `primary: true`, scoped by the edge's own
`run` prop so two runs may each give the same block a primary of their own.
**Not enforced:** whether the classification is correct — it is a judgement,
not a recomputable fact, so nothing here can check it.

**`used`** — `concept_run` → the map's document root, and `concept_run` →
the prompt's document root. Aligns with `prov:used` (an *Activity* used two
*Entities*) rather than reusing `derived_from`, which in this project always
means "document → the blob it was read from" — claiming a run was *made of*
the map would overstate it. **Enforced:** `check()`'s ordinary
dangling-endpoint assertion, same as every edge; deleting a map or prompt
root out from under a run it was used by is caught the same way any other
dangling reference is. **Not enforced:** whether the run succeeded, or any
ordering between the two `used` edges.

**One run classifies against one map**, producing one run id and one
abstention node — this is what keeps "delete a run, and everything it
minted disappears" exact: deleting the one `graph/*.jsonl` file a run wrote
removes its `concept_run`, its `abstention`, and every `talks_about` edge it
minted, and nothing else, because nothing else was ever written to that
file.

**The concept map itself needs no new record shape at all.** It is a
`document` root like any other, `--as=notes --mutability=mutable`; the only
thing that makes it a concept map is `params.meta.concept_map` arriving as a
typed `MetaBool` `true`, already stored since frontmatter parsing shipped
and never read until this layer. A heading is a label, a heading nested one
level inside it is a sublabel, and a `Para`/`Plain` directly inside either is
that concept's grounding description — no mechanism beyond `contains`/`next`
is needed, because a heading has contained its own section since v0.2.16.

**The collection page is not a record shape at all.** It is
`views.render_collection`, a pure function of the `talks_about` edges and
the concept map's current tree — generated at `compost render` time,
disposable, and unable to drift from the classification because it is
derived from nothing else.

## The document node and `meta`

A markdown file becomes a `document` node — compost-native, lowercase — whose
children are the top-level blocks. It also has to carry the AST's `meta`,
which is a sibling of `blocks` and not reachable from any block. An importer
that reads `doc["blocks"]` and stops loses frontmatter silently; `decisions.md`
records this. Proposal: `params.meta`, verbatim, same rule as everywhere else.

## `launched`: which agent ran under which tool call

A subagent's transcript is its own source — its own blob, its own graph file,
its own `session` root — and is joined to the parent by one edge in the `agent`
layer:

```
toolcall  --launched-->  session        layer: agent
```

Not `contains`. The subagent's turns are not *inside* the tool call, and a node
may have exactly one container. The direction is the parent's: the call
launched the agent.

**The edge is an equality, not an inference.** A sidechain's root carries its
`.meta.json` sidecar verbatim under `params["agent"]`:

```json
{"agentType": "general-purpose", "toolUseId": "toolu_…",
 "spawnDepth": 1, "model": "haiku", "parentAgentId": "…"}
```

`toolUseId` names an `Agent` block in the transcript that spawned it, and that
block is already a `toolcall` node keyed by the same id. The edge is minted
when both ends are present in one invocation. When they are not — digest a
sidechain by itself — the **sidecar is still stored**, so the fact survives and
the edge can be derived whenever the other end arrives. Same shape as citations
being derived from stored links rather than asserted once.

`check` requires that a session is launched at most once and that `contains`
and `launched` are acyclic together — a view renders a subagent inside its call,
so for rendering purposes `launched` *is* containment and needs containment's
guarantees.

`spawnDepth` and `parentAgentId` are what make nesting work: a depth-2 agent's
`toolUseId` resolves in its *parent agent's* transcript, not the root session's.

## `params["log"]`: the line as it was, beside what we made of it

A transcript node — `turn` or `logline` — carries the whole original JSON of
its log line under `params["log"]`, unmodified and unpromoted. That is what
makes `records_to_session(session_to_records(lines)) == lines` hold exactly.

Two different things are therefore in the graph, and conflating them is the
mistake to avoid:

| | what it is | may it change? |
|---|---|---|
| `params["log"]` | the line as the file had it | **no** — it is the source |
| the nodes and edges | what compost understood of it | yes, as readings improve |

A reader wanting ground truth reads `log`. A reader wanting structure reads the
nodes. An importer improving its interpretation rewrites the second and must
never touch the first.

This costs holding a message's text twice — raw inside `log`, again as parsed
blocks. That is accepted deliberately. The raw text is the source and the
blocks are a derivation, which is exactly the relationship `storage/` has with
the whole graph, and the alternative is deciding at import which of the two
matters.

`logline` and `contentblock` exist for the same reason. A line type or block
type with no reading yet is still stored, under a type that says so. **Kept**
and **understood** are different claims, and an importer only gets to make the
first.

## The `blob` node, and what a path is

A `document` root also records **which bytes it was read from**, as a `blob`
node joined by a `derived_from` edge in the `ingestion` layer:

```json
{"record": "node", "guid": "8bfcf838-…", "type": "blob",
 "params": {"original_name": "s.jsonl",
            "imported_from": "/Users/x/work/alpha/s.jsonl",
            "stored_as": "8bfcf838-….jsonl",
            "bytes_sha256": "6b9b084b…", "imported_at": "2026-08-21T16:59:44Z",
            "route": "claude-code-transcript"}}
```

### `imported_from`, and why a basename was not enough

**`original_name` is a basename, and a basename cannot tell two `README.md`
files apart.** That was tolerable for as long as a base was a project-local
`.compost/` holding one project's documents, because the *directory was the
context*: the only READMEs in there were that project's. A base used centrally
— one base in `$HOME`, every project's material in it — has no such context,
and the distinction has to be in the record or it is nowhere. Two READMEs with
the same bytes were worse again: identical in every param, so not even their
hashes separated them.

So a file blob also records **where its bytes were read from**, absolute and
symlink-resolved. Three things about it, each deliberate:

- **It is audit metadata, not a locator.** It pairs with `imported_at` — that
  one is *when* the bytes came in, this one is *where from* — and like
  `imported_at` it is a statement about the past that nothing keeps true. The
  file may have moved, gone, or been replaced. **`stored_as` is the only path
  in a `blob` guaranteed to resolve**, and `records.blob_of` says so at
  length. Anything that reads `imported_from` to find bytes is making the
  mistake that docstring exists to prevent.
- **`resolve()`, so two routes to one file agree.** A relative argument, a
  symlinked parent directory and `../` noise all land on the same string, and
  one file digested twice from two working directories is visibly one file
  rather than apparently two. The cost is that a deliberate symlink is
  resolved past; if the path a human *typed* ever matters more than the file
  it reached, that is a second param and not a change to this one.
- **Absolute, which means a base records the home directory of the machine
  that built it.** For a personal central base that is the point rather than a
  leak. It is also why a fragment gets none — see below.

Optional in `tools/record-schema-1.json`, not required, because every base
built before this existed has blobs without it and those records are still
valid. What guarantees a *new* ingest always carries one is
`tests/test_digest.py`, and that all three mint sites do — first digest,
append and revision — is `tests/test_aota.py`. One helper,
`store.imported_from`, so the three sites cannot drift apart.

### A fragment blob, and why it has no name — v0.2.14

Digestion is **delegating**: a digestor meeting content it does not own hands it
to the digestor that does, and the delegated input is stored like any other
digestor input. A turn's markdown goes to the text digestor, and the string it
was handed becomes a blob of its own:

```json
{"record": "node", "guid": "1c0a…", "type": "blob",
 "params": {"original_name": null, "stored_as": "1c0a….json",
            "bytes_sha256": "…", "imported_at": "…", "route": "notes",
            "selector_conforms_to": "RFC 6901",
            "selector_value": "/3/message/content/2"}}
```

**`original_name` is null because a fragment never had a filename, and
`imported_from` is absent for the same reason.** It was lifted out of the
middle of a JSON line. Giving it its parent's path would be a path that
resolves to the wrong bytes, which is worse than no path at all. What it has instead is a *location
inside its parent*, and that is what the two selector params say — the
vocabulary is **W3C Web Annotation**, and `RFC 6901` names the dialect, JSON
Pointer, because the parent is JSON. One convention here is ours and is written
down rather than inferred: **a `.jsonl` blob is addressed as the JSON array of
its lines**, so `/3/…` means line 3.

The derivation is a two-hop chain — the delegated `document` was derived from
the fragment blob, which was derived from the transcript blob — and
`derived_from` is aligned with `prov:wasDerivedFrom` (W3C PROV-O). Borrowing
that name is what puts irreflexivity and acyclicity into `check()` as its
twelfth assertion; PROV's ordering constraint is declined, and the schema says
so beside the claim.

### The document is a root that nobody contains

The delegated `document` is **not** a child of the turn. `document` is in
`ROOT_TYPES` and a root type with a parent is a `check` problem, so the turn
reaches it through a `delegates_to` edge instead:

```
turn ──contains──> toolcall, thinking, contentblock…
  └──delegates_to──> document ──contains──> Para, BulletList…
```

This is the shape a launched subagent session already has — a root nobody
contains, reached from a `toolcall` by `launched` — so it is a second use of an
existing pattern rather than a new one.

**Anything walking a conversation must follow `delegates_to`.** A walk over
`contains` and `next` alone reaches 52.5% of a digest, missing every `Para`,
`Plain` and `Header` — which are the blocks anyone cites. `store.py`'s `where()`
follows it to name the conversation a block belongs to, and the alignment
property is measured over it: **9,217 of 9,217 nodes, 100.0000%**.

## The `blob` node, and what a path is, continued

`stored_as` is a minted guid plus the original extension, so **the original
name is not where the file lives**. Reconstructing a storage path from
`params["source"]` is guessing; `records.blob_of()` is the supported way, and
it follows the edge. The extension is carried only so a file pulled back out
of `storage/` is still usable by hand — nothing reads it to decide anything.

`bytes_sha256` is the hash of the **raw ingested bytes** and is a different
thing from `record_hash`, which hashes the canonical JSON of a single node.
Two hashes, two questions: "are these the same file" and "are these the same
record".

### A root can carry more than one `derived_from` — v0.2.15

An append-only root (`docs/version-decisions.md`, "AoTA") keeps **one root, forever**: a
later, longer re-ingest of the same file adds `contains`/`next` edges to the
existing root rather than minting a second one, and mints nodes only for the
tail. Storage does not deduplicate — the whole grown file is stored again, as
a second blob (`TODO.md`, "The storage revamp" has the measurement and why it
waits) — so the root gains a **second** `derived_from` edge rather than
replacing the first.

`records.blob_of()` is still the supported way to ask "which bytes", and its
answer for an appended root is **the current one** — the blob with the latest
`imported_at`, a domain fact every blob already carries, never `created_at` or
file load order, neither of which this project treats as meaningful.
`records.blobs_of()` is the general form, every blob a root was derived from,
oldest first — the older one stays exactly as reachable as it always was, for
a caller that wants the history rather than the current bytes.

The alignment measurement below — "the whole reason `records.align()` exists
as a function rather than a fact anyone re-derives by hand" — is the same walk
an append's delta-ingest runs before writing anything: `(old_root, new_root) →
(prefix, total)`, comparing `record_hash` pairwise in document order. The old
tree must be a genuine, unmodified prefix of the new one or nothing is
written; `docs/decisions.md` and `docs/version-decisions.md` ("AoTA") have the rest.

**`blob` and `file` are not the same node and are deliberately not merged.**
A `file` is a *path a session touched* — it may not exist, and no bytes are
held. A `blob` is *bytes that are in `storage/`*. Every vocabulary that has
had to make this distinction lands in the same place, and the shared answer is
that **a path is a locator, not a thing**:

| | the bytes | the content |
|---|---|---|
| PROV-O (W3C Rec) | `prov:Entity` + `prov:wasDerivedFrom` | the derived entity |
| NFO (NEPOMUK) | `nfo:FileDataObject`, `nfo:hasHash` | the information it carries |
| FRBR / FaBiO | Manifestation / Item | Work / Expression |
| DCAT | `dcat:Distribution` | `dcat:Dataset` |

The distinctions are borrowed; the namespaces are not. These records are typed
nodes with JSON params, not RDF triples, and importing `prov:` URIs would buy
machinery for a vocabulary that fits in this table. When one path is both a
`file` and a `blob`, a `represents` edge joins them. Nothing mints one yet.

Where PROV would disagree: the ingestion `route` belongs on the *activity*,
not on its output, and it is currently a param on the root node. The day two
imports of one file need comparing, an `ingestion` node is the shape to reach
for.

## Defining `record_hash` and `record_subtree_hash`

**This section is about the node form**, and was rewritten in v0.2.13
(`docs/version-decisions.md`, "v0.2.13 — the fold"; the reasoning is in
`design-total-mapping.md`). An edge also carries a `record_hash`, renamed
alongside this one in v0.2.13 — the same concept, but computed by a
*different* function over a different input, so the two are not comparable.
See the Edge section above and `docs/record-grammar.md` §5.

The hash input is specified exactly, or a different JSON encoder silently
duplicates every record:

```
record_hash = SHA256( canonical_json([type, params, content]) )

canonical_json: sort_keys=True, separators=(',', ':'),
                ensure_ascii=False, encoded UTF-8
```

Children are excluded from `record_hash` — they have their own identity, and
including them makes every ancestor's hash change when a leaf is edited. The
fold is the companion that *does* cover children:

```
record_subtree_hash = SHA256( canonical_json(
    [record_hash, [child.record_subtree_hash, … in `next` order]]))
```

reading `contains` and `next` only — no other edge type may move it. A leaf's
fold is `H([record_hash, []])`.

**Every node carries both, unconditionally — including a container with no
content of its own.** Through v0.2.12 a node with no `content` got no hash at
all, on the reasoning that a constant value on every container is worse than
an absent one. v0.2.13 reversed that: without a hash, a container node's
*own* identity was undecidable from the record alone — `record_hash` alone
never distinguished one `BulletList` from another; only the fold did, and the
fold needs every node in the tree to have stamped its own `record_hash`
first, containers included. All 417 `BulletList`s in the corpus shared one
hash before the fold; the fold alone cuts that to 144.

`record_hash` answers "is this the same record", not "is this the same
value" and not "is this the same subtree" — the fold answers the second, and
"same value" is deliberately not answered by anything built in v0.2.13; see
`docs/design-0.3.0.md` §6c and `TODO.md`, "Equality layers".

**Duplicate imports are expected to sit side by side.** Importing the same
document twice mints fresh guids and produces identical `record_hash`/
`record_subtree_hash` values, and both copies stay. Recognising them as
multiples of one thing is a later layer, not a constraint on the importer, and
nothing here should try to be clever about it in advance.

## Settled

1. **`Plain` and `Para` stay distinct** — they encode list tightness, so
   merging them is a loss, not a simplification.
2. **`ListItem` collapses** when it holds a single `Plain` or `Para`, carrying
   `params.wrap` so the collapse is reversible. 89% of items take this path.
   The goal is a knowledge graph, not a second copy of pandoc's tree: nodes are
   cheap, but a node that is never the thing anyone means is not worth minting.
3. **Order is a `next` chain in the `pandoc-ast` layer**, one direction only,
   with three loader checks replacing what an index made impossible.
4. **`record_hash` and `record_subtree_hash` on every node, unconditionally**
   — v0.2.13 reversed the earlier rule here ("no hash on a node with no
   content"); see "Defining `record_hash` and `record_subtree_hash`" above.
5. **The three pandoc defects are recorded and not worked around.** This costs
   nothing here, and the reason is worth stating: they live in pandoc's
   *writer*, downstream of everything this document describes. Our property is
   `records_to_ast(ast_to_records(ast)) == ast`, which is AST-to-AST, so the
   defects sit outside the boundary being tested. Suppressing them on read
   would have pulled them inside it and broken the round-trip by construction.

## Still open

- **Re-import identity.** Nothing here says how a second import recognises that
  a block is the block it saw last time. Deferred deliberately — it is the
  identity question — but it is the first thing that will hurt, because until
  it is answered every re-import is a fresh set of guids.
- **Where citations attach.** A `{#handle}` lives inside an inline array, and
  inlines are not nodes. The citation edge's `source` is therefore the block,
  not the reference itself, which means two citations in one paragraph are
  indistinguishable as edges. Fine for now; worth knowing before the citation
  layer is built.

## How this gets tested

Extend `tools/roundtrip.py` with a second stage, reusing every fixture:

1. `ast_to_records`, then `records_to_ast`, assert equality with the input AST.
2. Assert every node has exactly one incoming `contains`, except document roots.
3. Assert the `contains` graph is acyclic, and that the `next` chain under each
   parent has exactly one head and reaches every child exactly once.
4. Assert no `guid` appears twice with different content.
5. Assert a collapsed `ListItem` re-expands to the wrapper it came from, and
   that a tight list never comes back loose.
6. Assert a re-import of an unchanged file produces identical `record_hash`/
   `record_subtree_hash` values and *different* `guid`s — the expected
   behaviour, not a defect, until re-import identity is answered.

**Result.** 526/526 documents round-trip to the identity with the corpus
fetched — a curated corpus, 478 documents of `rust-book`, and one hand-built
AST fixture reaching the
constructors the reader cannot produce. 19,567 nodes and 35,308 edges. All
fourteen `Block` constructors are exercised, and all six sabotages are caught.

Item 1 is the whole design in one assertion. If it passes on every fixture and
every document in `corpus/`, the format is faithful to the AST and everything
else is a question of what we choose to build on top.


## Rendering nodes that never came from pandoc

`turn`, `toolcall`, `tooloutput`, `thinking`, `file` and `session` have no
pandoc constructor, so `_to_block` cannot render them and should not learn to:
its value is being exactly reversible, and a transcript node's reverse is
JSONL, not pandoc AST.

So the two concerns are separated, which is the `to_string` analogy made
precise:

- **reconstruction** is a property of a *source pair* — pandoc↔records,
  session↔records. Each importer owns its own round-trip.
- **viewing** is a dispatch on node *type*, in `views.py`, shared by every
  view. A type with no renderer raises rather than vanishing, which is the
  div-swallowing defect caught by construction.

Session containers carry their handle in their own `Attr` rather than in a
wrapper, which is tidier and is what the previous renderer did:

```
{#376c3ce7 .turn author="human" turn="019ff17b-..."}
```

`turn`, `toolcall`, `tooloutput` and `session` all have an `Attr` slot, so they
label themselves. Only pandoc types without one — `Para`, `Plain`, `BulletList`
— need the raw-block or wrapper trick.

Prose inside a turn falls through to the ordinary block translation, so a
paragraph of an answer renders exactly as a paragraph of a markdown file: same
node types, same handles, one code path. That is the whole reason to parse it
rather than store it as a payload.

**Tool output is kept whole and shown differently per view.** Djot shows
everything, because djot has no collapse and an agent that cannot see the
output cannot reason about it. HTML wraps each output in `<details>` with a line
count, because a human is scrolling. Same graph, two readings — which is the
point of generating views from records rather than from a document.

**Empty thinking nodes are kept in the graph and omitted from views.** All 491
in this corpus carry no text, because Claude Code persists only a signature;
other agents do emit text, so the node type stays. Rendering 491 empty markers
would be inventing content the log never had — the same mistake as pandoc's
synthesised callout titles.
