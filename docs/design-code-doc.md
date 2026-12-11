# Design — the code–doc connection, and retiring the scaffolding

**Status: working document, jointly edited.** Same rules as
`design-0.3.0.md`: a section is either **SETTLED** — reason attached, ready to
be lifted into `docs/version-decisions.md` as a version — or **OPEN**, with
the options named and what each one blocks. Nothing sits here unmarked.

**As of 2026-12-11, six sections are open** (§7 entity identity, §8 the anchor
syntax, §9 where `check` may read the filesystem, §11 what a code comment
cites on the document side, §12 the committed base, §14 the retirement
boundary). Everything else is settled, and every measurement below was taken
on 2026-12-11 against this repository rather than recalled.

**No version number is assigned.** A version gets attached when something
ships.

The work is done when a code comment and the documentation it refers to are
joined by a **record in the graph** rather than by a string a test greps for,
and when the guarantees in §14 marked *retires* have been deleted.

---

## Why this exists — the scaffolding, measured

`tests/test_manpage.py` holds eleven guarantees. Five are about the program
(the man page's subcommands, aliases and count, checked against the
dispatcher) and are not in question. **Six exist only to stop the prose and
the code drifting apart**, and three of those were written on 2026-12-11:

| # | guarantee | what it does |
|---|---|---|
| 7 | the README's opening is the whitepaper's abstract, verbatim | prose vs prose |
| 8 | every document named anywhere, and every path `CLAUDE.md` promises, resolves | path integrity |
| 9 | every tracked markdown file closes every code fence it opens | **only exists so §10 can parse** |
| 10 | every cited section names an addressable unit in the document it names | reference integrity |
| 11 | `docs/retired.md` lists nothing still in the repository | forwarding-table integrity |

**Guarantee 10 parses markdown headings with a regular expression to validate
cross-references, and guarantee 9 exists because that parse cannot be trusted
otherwise.** That is a citation resolver over an addressable document store,
written in regex, inside a test file, for one repository. It is a worse
version of `compost lookup`.

The evidence that it is the wrong tool was produced by building it. Three
errors in one day, each structurally impossible under compost's own model:

- a `^## ` grep read `## Replay` **inside a fenced example** as a top-level
  heading, and 520 lines of a shipped version were moved out of the file under
  the name of a capability that does not exist;
- a string replace across `.py` files put a quoted section name inside a
  double-quoted f-string and broke `src/session.py`;
- draining one version section repointed the citations in `src/draw.py` and
  silently missed five others, which guarantee 10 then caught within the hour.

**The scale of what is being held together by hand:** 191 document citations
from 54 files under `src/`, `tools/`, `tests/` and `extras/`.

| citations | document |
|---:|---|
| 82 | `docs/version-decisions.md` |
| 27 | `CLAUDE.md` |
| 26 | `docs/decisions.md` |
| 11 | `docs/design-0.3.0.md` |
| 9 | `docs/record-grammar.md` |
| 7 | `TODO.md` |
| 6 | `docs/compost.md`, `docs/queries.md` |
| 5 | `DEVELOPMENT.md`, `docs/man-compost.md` |
| 2 | `docs/record-format.md` |

Every one of those is an edge the graph should hold.

---

## 0. Vocabulary, fixed

- **entity** — a named Python object with a source span: a module, class,
  function or method. Nothing smaller.
- **anchor** — a comment in a source file that names a documentation block.
  Invisible to `ast`, which discards comments; found with `tokenize`.
- **term** — the canonical AST of an entity, serialised. Inspectable, and the
  thing a different interpreter can read back. The *expression*.
- **index** — a hash of the term. Cheap equality. Never the term itself.
- **`explains`** — the edge from a documentation block to the entity it
  describes. Direction fixed in §1.

The *term*/*index* distinction is the human's own, from the Skolemization
notes: *"the actual skolem term is the expression and the hash is an index."*
It is load-bearing here, not decoration — §4 is the measurement that proves
storing only the index is wrong.

---

## 1. SETTLED — code cites; code is not cited, yet

**Two directions, and only one of them needs a parser.**

| direction | needs | status |
|---|---|---|
| **code → doc** — "this flag is justified there" | documents addressable; code holds a pointer | **documents are already ingestable. No new digestor.** |
| doc → code — "which function implements this decision?" | code addressable as a tree | needs the full `cstlib` route |

**Every one of the six scaffolding guarantees is in the first row.** So this
design builds the first row only, and `cstlib` stays the long game. That is
what reduces the work from a language digestor with a round-trip property to
an anchor convention plus three hashes.

**Consequence, stated so nobody re-opens it later:** an entity node is a
*citable target*, not a document. It carries no content, mints no tree, has no
`contains` children, and is `UNCONTAINED` like `file` and `blob`. Reconstructing
source from the graph is explicitly **not** a goal of this design, which is
precisely why it needs no round-trip property and no CST.

---

## 2. SETTLED — the mechanism is the standard library, and it is measured

Three stdlib pieces, no new dependency, so `pyproject.toml`'s
`dependencies = []` survives:

- **`ast.parse`** yields every `FunctionDef`, `AsyncFunctionDef` and
  `ClassDef` with its line span and a qualified name, **without importing the
  module** — so no side effects, no `sys.path` games, and code that does not
  even run can be ingested.
- **`tokenize`** finds the anchors. Required because **`ast` discards comments
  entirely**: the anchor is invisible to the parser that finds the entity.
- **innermost-span resolution** joins them: the anchor's line number against
  entity spans, smallest span wins.

Measured:

```
222 entities across src/*.py        182 ms      (python 3.12.14)
anchor at src/draw.py:161       ->  _graphviz_version (lines 153-167)
```

182 ms for the whole of `src/` is the number that makes §5's mechanical check
cheap enough to run on every `check`.

---

## 3. SETTLED — three layers per entity, and the question each answers

An entity node stores three things, because three different questions get
asked and one hash cannot answer them all.

| layer | what it is | the question it answers |
|---|---|---|
| **text hash** | SHA-256 of the exact source segment | did the bytes change *at all*? |
| **canonical AST hash** | SHA-256 of the canonical form (§4) | did it change *meaningfully*, or did someone reformat? |
| **term** | the canonical form itself, serialised | *what* was explained — readable, diffable, and comparable by an interpreter that never saw the original |

The mutation matrix, measured on a real function:

| mutation | AST hash | text hash |
|---|---|---|
| a comment is edited | same | CHANGED |
| a comment is deleted | same | CHANGED |
| reformatted, blank lines added | same | CHANGED |
| whitespace around an operator | same | CHANGED |
| the docstring is rewritten | **CHANGED** | CHANGED |
| a local is renamed | **CHANGED** | CHANGED |
| the logic changes | CHANGED | CHANGED |

Rows 5 and 6 are a judgement, recorded as one: a docstring rewrite or a pure
rename **does** invalidate an `explains` edge. The reasoning is that an
explanation written against one vocabulary is usually stale when the
vocabulary moves, and a false positive here costs a model call while a false
negative costs a wrong explanation nobody notices. Stripping docstrings before
hashing is four lines if this turns out to be wrong in practice.

---

## 4. SETTLED — `ast.dump` is a presentation; canonicalise before comparing

**This section exists because the obvious implementation is wrong, and the
measurement is the only thing that shows it.**

The first attempt hashed `ast.dump(node)`. Across interpreters:

| | 3.12.14 | 3.14.3 | |
|---|---|---|---|
| `ast.dump` hash | `22589a9c…` | `a66c7577…` | **differs** |
| text hash | `e3c4228e…` | `e3c4228e…` | identical |
| **canonical-form hash** | **`46da6d30…`** | **`46da6d30…`** | **identical** |

Storing the term and re-reading it under another interpreter fails in one
direction too:

```
3.12 stored -> re-dumped under 3.14 == fresh 3.14 parse   True
3.14 stored -> re-dumped under 3.12 == fresh 3.12 parse   False

  stored/translated:  arguments(args=[arg(arg='a'), arg(arg='b')])
  fresh 3.12 parse :  arguments(posonlyargs=[], args=[arg(arg='a'), ...])
```

**Nothing semantic changed.** 3.14's `ast.dump` *omits empty fields* that 3.12
prints. `ast.dump` is a human-readable presentation and its format moves
between releases; comparing dumps across versions compares presentations.

**The canonical form fixes it.** Walk `node._fields` — which both versions
agree on — and treat an absent field and an empty one as the same fact:

```python
def canon(node):
    if isinstance(node, ast.AST):
        out = {"_": type(node).__name__}
        for f in node._fields:
            v = getattr(node, f, None)
            if v is None or (isinstance(v, list) and not v):
                continue            # absent == empty, in either direction
            out[f] = canon(v)
        return out
    if isinstance(node, list):
        return [canon(x) for x in node]
    return node
```

Serialised with `json.dumps(..., sort_keys=True, separators=(",", ":"))`.
Measured against both interpreters, both directions:

```
3.12 stored -> structural compare under 3.14     True
3.14 stored -> structural compare under 3.12     True
logic edited (a + b -> a - b)                    detected, both directions
comment-only edit                                ignored, both directions
```

**Two consequences worth stating out loud.**

The earlier conclusion that *"an AST hash is version-fragile, so it must record
its producing Python version, and `environment.yml`'s `python=3.12` becomes
load-bearing"* is **withdrawn**. It was an artefact of hashing the
presentation. `docs/decisions.md`'s claim — *"Python's patch releases do not
change what this program outputs… for CPython it cannot"* — stands, and there
is no third instance of the pandoc/graphviz version trap here.

And the **term must be stored, not only the index.** The index alone cannot be
re-derived on an interpreter whose `ast` differs; the term can be read back,
canonicalised locally, and compared. That is exactly the Skolemization
conclusion, arrived at by measurement rather than by argument.

**The boundary of the scheme, so it is known before it is hit.** Re-import
survives fields being *added* between versions — a stored term lacking
`type_params` against a fresh parse that has it empty, which the canonicaliser
treats as equal. It breaks when a node type or field is *removed*: `ast.Num`
and `ast.Str` went away in 3.12 after deprecation, so a 3.8-era term would
fail to construct. That failure is **loud**, which is the right side to fail
on, and the answer when it happens is a migration pass in the shape of
`tools/migrate_0_2_13.py`.

---

## 5. SETTLED — the check/fix split

**Two different questions, and only one of them is mechanical.**

| question | how | where |
|---|---|---|
| does the stored hash still match the file? | SHA-256 comparison, offline, 182 ms | **`check`** |
| does this text still explain this code? | a model call | **`compost layer explains`** |

**The semantic check must not live in `check`, and the reason is already
written down.** `render` refuses when `check` fails, which puts `check` in the
inner loop, and `docs/version-decisions.md` protects it on exactly these
grounds: *"the gate must stay dependency-light."* A model call there would make
the innermost loop require a network and an API key. v0.3.0 deliberately put
every model call in `src/layers.py` behind an injectable `ask=` so the suites
never reach the network; a call in `check` would undo that.

So:

- **`check`** gains one mechanical assertion: for every `explains` edge, the
  entity's stored hash matches the entity on disk. No key, no network, and the
  failure names the file, the qualified name and which hash moved.
- **`compost layer explains`** is where an edge is *promoted* after a change —
  the model call, the abstention, the `run` node, and the `used` edges, all
  reusing the machinery `concept-map` established in v0.3.0. An edge that
  cannot be revalidated is not quietly dropped: it gets an `abstention`
  pointing at it, exactly as a "none of these" classification does.

**Loud, clear and specific** is the requirement on the `check` half. A
mismatch reports *which* of the two hashes moved, because "text changed but
AST did not" means someone reformatted and the edge is probably still good,
while "AST changed" means it needs the model.

---

## 6. SETTLED — the `eval` hazard, and the deserialiser that replaces it

Reading a stored term back is naturally written
`eval(term, {"__builtins__": {}}, vars(ast))`. **That executes a string out of
the graph**, and it collides with a weakness `CLAUDE.md` already names:

> *"This is a trust model, and right now the trust is unearned."* `check`
> verifies structure but does **not** validate that a node's `type` is a known
> one, so a typo'd `"alais"` passes.

A record that gets `eval`'d is a far sharper version of that, and "anything
may write records" is a stated property of this project, not an edge case.

**So the term is read by a restricted constructor, never by `eval`.**
`ast.parse(term, mode="eval")`, then walk the resulting expression tree and
construct only whitelisted `ast.*` classes, refusing anything else — about
thirty lines. It turns "evaluate a string from the graph" into "parse a
restricted grammar", and a malformed term becomes a clear refusal rather than
arbitrary execution.

A cheaper alternative exists and is **rejected**: storing the canonical form
as JSON rather than as a dump-string, so reading it back is `json.loads`. It
is tempting and it is safe, but it throws away the property that makes the term
useful — a JSON blob is not a thing a person reads, and `ast.dump` output is.
The thirty lines buy a readable term; the JSON saves them and loses it.

---

## 7. OPEN — entity identity when code moves

**The one question a prototype cannot answer, and the only part of this design
that needs a conversation rather than a measurement.**

`(path, qualname)` is the natural key for an entity node. **Both halves are
mutable.** Move a function to another module, or rename it, and the node's
identity changes while the code did not.

| option | what it does | what it costs |
|---|---|---|
| **A — identity is `(path, qualname)`; a move mints a new node** | a move is a new entity plus a `revision_of`-shaped edge, promoted by the same semantic check as any other change | every refactor produces graph churn and a model call, even when the body is byte-identical |
| **B — identity is the canonical AST hash** | a function that moves unchanged *is the same node*, and `(path, qualname)` become params that a re-ingest updates | two identical functions in different modules collapse to one node — and `records.py` already knows this problem: equal hashes mean *equality*, never *identity* |
| **C — `(path, qualname)` for identity, with a move detected by hash** | ingest notices "new entity, hash matches a known one at another path" and proposes the link | needs a heuristic, and `digest` has never guessed anything |

**The precedent in this repo points at A.** `docs/record-format.md` is explicit
that `blob` and `file` are not the same node because *"a path is a locator,
not a thing"*, and `imported_from` was added two days earlier with exactly the
same honesty — it records where something was at import time and nothing keeps
it true. B contradicts the hash/identity separation the fold rests on
(`record_hash` answers equality; the guid answers identity), and that
separation is load-bearing in `docs/decisions.md`.

**What this blocks:** nothing can be ingested until it is decided, because it
decides what a `python_entity` node *is*.

---

## 8. OPEN — the anchor syntax

The prototype resolved an anchor by enclosing span and it worked on the first
try. The open question is whether that is enough.

| option | example | trade |
|---|---|---|
| **A — position only** | `# compost:explains <handle>` above the entity | nothing to keep in sync; but moving the comment silently re-targets it, and a comment at module level is ambiguous between the module and the first entity after it |
| **B — position plus an explicit name** | `# compost:explains <handle> entity=_graphviz_version` | survives the comment being moved and makes the intent readable; the name can go stale, so ingest must refuse a mismatch rather than prefer one side |
| **C — name only, no position** | an anchor anywhere in the file naming its target | robust to movement; loses the "the explanation sits next to the thing" property that makes an anchor readable in the first place |

**B is the leading option** on one argument: a mismatch between the named
entity and the enclosing one is a *detectable* error, where A's failure is
silent re-targeting — and the whole point of this design is converting silent
drift into loud failure. The cost is a second thing to keep in sync, which
ingest can check mechanically.

Also open within B: whether one anchor may name several handles, and whether
an entity may be explained by several documents. The graph permits both; the
question is whether `check` should.

---

## 9. OPEN — where `check` may read the filesystem

**Today `check` is a pure function of records**: load the JSONL, assert
fifteen things, return problems. §5 breaks that — comparing a stored hash to a
file on disk means reaching outside the base.

The consequence is concrete, not theoretical: **a base cloned to another
machine, or any base whose code is not where `path` says, would fail `check`.**
That turns a portable gate into a machine-specific one.

| option | shape | cost |
|---|---|---|
| **A — a separate verb** | `compost verify-code` | `render` no longer refuses on stale code, so the staleness can be ignored |
| **B — a flag on `check`** | `compost check --with-code` | opt-in, so CI can have it and a clone need not; one more flag, and the default is the weaker answer |
| **C — inside `check`, skipping absent files** | silent skip when `path` does not resolve | the "evidence absent rather than wrong" failure this project refuses on sight |

C is rejected on the project's own standing rule. The live choice is A or B,
and it turns on whether a stale `explains` edge should be able to block
`render`. **The human's stated preference — `check` should be mechanically
loud, clear and specific — argues for B**, with the flag on in the suites and
the clean-room gate.

---

## 10. SETTLED — three schema-closed names

`tools/record-schema-1.json` is `additionalProperties: false`, so the grammar
grows deliberately. v0.3.0 needed five new names and that was a release's
worth of care; this needs three:

- node type **`python_entity`** — `UNCONTAINED`, carries no content. Params:
  `path`, `qualname`, `kind` (`module`/`class`/`function`), `text_sha256`,
  `ast_sha256`, `term`, `lineno`, `end_lineno`, `language` (`python`, so a
  second language is a param value and not a second node type).
- edge type **`explains`** — document block to entity, in a layer of its own.
- layer name **`explains`**.

`tests/test_grammar.py` validates every record against the schema in both
directions, so these must be added there before anything writes one.

**`language` as a param, not a node type per language**, because the three
layers in §3 are not Python-specific — only the extractor is. A future
`cstlib` route produces the same node shape with a different `language`.

---

## 11. OPEN — what a code comment cites on the document side

An anchor names a documentation block. **By what?**

`digest` mints fresh guids on every run, and re-digesting an edited document
as `mutable` mints a `revision_of` with **a whole new tree — every block gets
a new guid**, including blocks whose text never changed (Option A,
`design-0.3.0.md` §9). So:

| what happened | guid citation | `record_hash` citation |
|---|---|---|
| the repository is cloned | resolves | resolves |
| an unrelated edit elsewhere in the file | resolves, **to a superseded revision** | resolves, to the current block |
| the cited text itself is edited | resolves, silently wrong | **fails loudly** |

Row 2 is the trap: `lookup` *succeeds*, because the old tree is immutable and
still present, and points at a revision nobody reads. Evidence stale rather
than absent.

**`record_hash` is the leading option**, and it is available: it is SHA-256
over canonical `[type, params, content]` and is explicitly *"the record minus
`guid`, `created_at`, `tool_version`"*, so it is unchanged across re-digests
of unchanged text. Row 3 then becomes the desired behaviour rather than a
defect — a comment saying "this flag is justified there" *should* break when
the justification is rewritten, which is something guarantee 10 cannot do
today, since a heading can stay while the prose under it is reversed.

What it costs: `lookup --by-hash` (small — `lookup` already resolves by guid),
and collision handling for genuinely identical blocks, where
`record_subtree_hash` is the documented tiebreak. Guids stay the identity;
this is a second way to *address*, not a change to what a node is.

**Open, because it has a cost nobody has paid yet:** a hash in a comment is as
unreadable as a guid, and the human's established workflow is clicking a block
to copy `[-](#guid)`. A hash-addressed citation needs the HTML view to offer
it, or the convention will not be used.

---

## 12. OPEN — the committed base, and the publish filter it needs

The human's proposal: a **real** `.compost/` in this repository, not the
symlink it is today, committed and distributed with the code. Then a clone
resolves every handle with no generated side-table, and compost is tested on
its own documentation.

**It works, and it removes the need for a committed handle index.** Four
problems, none fatal:

- **Base shadowing.** `Store.find` takes the *nearest* base walking up, so
  inside the repository everything resolves against the repository's base —
  correct for code citations, wrong the moment the global base is wanted from
  the same directory. **`--base=DIR` is the answer and it shipped on
  2026-12-11**, separately from this design: a flag parsed once in `cli.py`,
  a module-level override in `store.py`, and all nine existing
  `Store.find()` call sites unchanged. So this problem is solved before the
  design that needed it. An environment variable is **refused**: `docs/man-compost.md`
  promises *"There is no environment variable and no config file, so a base
  cannot be half-configured"*, and an exported variable is exactly that
  half-configured state. A flag is explicit per invocation and keeps the
  promise; an alias in the human's shell is where that configuration belongs.
- **The publish filter does not exist.** A base is all-or-nothing; there is no
  export subcommand. And a naive filter breaks `check` — drop a document's
  nodes while keeping an edge into them and the endpoints dangle, so `render`
  refuses. The filter must be **closure-aware**. Philosophically this is
  consistent with the project's rule, since filtering at export is "filter at
  query time, never at import".
- **`imported_from` publishes the home directory.** Every blob carries an
  absolute path. Committing the graph publishes all of them and the project
  layout with them. Either a relative-to-base form is added for a publishable
  base, or the leak is accepted knowingly.
- **Irreversibility.** A committed graph puts every block of every ingested
  document into git history, and **this repository has had material purged
  from its history twice**. The publishable base must be built from an
  explicit allow-list of paths, never a glob.

**What this buys that nothing else does**, and the reason it is worth the
four: with the base in the repository, *every tracked document has a blob
whose `bytes_sha256` matches the file on disk* becomes a cheap board
guarantee. That turns "the base is stale relative to the docs" from invisible
into a failure, and it is the property that makes the whole scheme
trustworthy.

---

## 13. SETTLED — what gets built, in order

1. **The extractor.** `ast` + `tokenize`, the canonicaliser from §4, the
   restricted term reader from §6. Pure functions, no base, no CLI. The
   prototypes in `scratchpad/` cover all of it and none of them is production
   code.
2. **The route.** `compost digest --as=python-source FILE...` mints
   `python_entity` nodes. No `contains`, no content, `UNCONTAINED`. Named with
   `--as` like every other route, because nothing is inferred from a suffix.
3. **The schema**, §10, plus `tests/test_grammar.py` in both directions.
4. **`check`'s assertion**, §5 and §9.
5. **`compost layer explains`** — the model call, abstention, `run` and `used`
   edges, on the `concept-map` pattern.
6. **The retirement**, §14.

Steps 1–3 depend on §7 being decided. Step 4 depends on §9. Step 5 depends on
nothing new. Step 6 depends on all of it.

---

## 14. OPEN — the retirement boundary, guarantee by guarantee

**This is the section that says whether the design achieved its purpose**, and
it is open because two of the eleven are genuinely undecided.

| # | guarantee | after this ships |
|---|---|---|
| 1–6 | the man page against the dispatcher | **stays.** Nothing here touches it; it compares prose to the *program*, which is the one comparison that has always been sound. |
| 7 | README opening == whitepaper abstract | **stays.** Two files claiming to be identical, and duplication is the only failure mode. Cheap, and unrelated. |
| 8 | every document path resolves | **retires**, if §12 ships. A document is a root in the graph; a reference to one either resolves or does not, and `check` says so. |
| 9 | fences balance | **retires.** It exists only so guarantee 10 can parse markdown. Delete 10 and it has no purpose. |
| 10 | every cited section names an addressable unit | **retires.** This is the one the design is for: an `explains` edge replaces it, and the `record_hash` of §11 makes it stricter than the regex ever was. |
| 11 | `docs/retired.md` lists nothing still present | **open.** A forwarding table for documents that left the repository is not obviously expressible as a graph assertion, since the thing it points at is *outside* the base. Possibly it stays forever, and that is fine — it is twelve lines of table and one comparison. |

**And the honest caveat.** Guarantee 10 validates `code → doc-section`
references. The `explains` edge validates `doc-block ↔ code-entity`. **Those
overlap but are not the same relation**: a comment citing a *decision* for
context is not the same as a document *explaining* a function. A citation like
`docs/decisions.md, "Prices are fetched, not tabled"` in `src/llm.py` is the
first kind, and there are 191 of them.

So the open question is whether the 191 become `explains` edges, or whether a
second, weaker edge type — `refers_to`, with no semantic revalidation — is
needed for "this code was written with that decision in mind". **If the second
type is needed, guarantee 10 retires only for the subset that converts**, and
the regex survives for the rest. That is the single largest unknown in this
document and it should be settled before step 2, not discovered at step 6.
