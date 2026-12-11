# Design — installed ontologies, and a gate that starts closed

**Status: working document, jointly edited.** Same rules as
`design-0.3.0.md`: a section is either **SETTLED** — reason attached, ready to
be lifted into `version-decisions.md` as a version — or **OPEN**, with the options named
and what each one blocks. Nothing sits here unmarked.

**As of 2026-12-08 three sections are open** (§5 which ontology goes first, §6
the meta-ontology, §8 the `layer` arity ambiguity found while writing this).
Everything else is settled.

**No version number is assigned here.** This document describes steps and what
each one depends on; a version gets attached when something ships, not while it
is being designed. On present reading this is 0.3.x work for a while.

The work is done when an ontology can be installed, the write gate refuses what
no installed ontology permits, and the fifteen assertions in `records.check`
have each been placed — gate, audit, or neither.

### Steps, and what each depends on

| step | what | depends on |
|---|---|---|
| 1 | the RDF projection, with its round-trip property (§2) | — |
| 2 | decide the `layer` arity question (§8) | — |
| 3 | the meta-ontology: SHACL's shape-of-shapes, plus compost's own meta-shape (§6) | 1 |
| 4 | `compost ontology install`, and a gate that refuses by default (§1) | 1, 3 |
| 5 | the first ontology installed — filesystem or PROV-O, still open (§5) | 4 |
| 6 | migrate the fifteen assertions to gate and audit (§7) | 4, 5, and 2 for row 3 |
| 7 | the read-side batch audits, in DuckDB and LadybugDB (§4) | 6 |

Steps 1 and 2 are independent of everything and can start in either order.
Step 2 is small and blocks only one row of step 6, but it is the only item in
this document that blocks another, so it is cheapest done early.

**One correction up front.** This document was drafted around the rule *"edge
properties are provenance only, so the RDF projection never needs
reification."* That rule is **false for this base** and was caught by checking
rather than by remembering. `layer` is carried by every `contains`, `next` and
`cites` edge, and `talks_about` carries `run` and `primary`, which assertion 15
constrains. Reification is a day-one requirement, not an edge case. §2 is
written from the corrected position, and it is a better design than the one the
false rule would have produced.

---

## 0. Vocabulary, fixed

| term | meaning |
|---|---|
| **the gate** | the check that runs **before** a write and can refuse it. Local, per-transaction. |
| **the audit** | a check that runs **after** writes, over the base or a modified subset. Detects; never prevents. |
| **a shape** | one SHACL constraint, targeting a class of nodes or edges. The unit an ontology installs. |
| **the projection** | the RDF graph derived from the JSONL LPG for validation. Derived, never stored, never a source of truth. |
| **installing an ontology** | adding its shapes to the gate's active set, as records in the base, so the gate begins accepting a vocabulary it previously refused. |
| **semantic edge property** | an edge property the *meaning* of the edge depends on — `layer`, `primary`, `run`. As opposed to provenance: `record_hash`, `created_at`, `tool_version`, `schema_version`. |

**"Ontology" here means a shape set plus its vocabulary, not a reasoner.**
Nothing here infers new facts. The gate only ever refuses.

---

## 1. SETTLED — the gate starts closed

**Before any ontology is installed, the gate accepts nothing.** This inverts
the current posture, where anything well-formed enters and `check` complains
afterwards.

Install the filesystem ontology and the gate begins accepting facts about
files and directories: it knows a file has exactly one type, and that a file
may appear under more than one directory because a link is a legitimate thing.
A file with two types is refused at the gate, with the shape that refused it
named in the error.

**Why closed-by-default is the right default here, when "the tool does not
hold your hand" is the governing decision elsewhere.** Those are not in
tension. Not holding your hand means not silently repairing, not inferring,
not reordering — the tool never acts on your behalf. A closed gate does the
opposite of acting on your behalf: it refuses and names the reason, leaving the
decision with you. The thing being avoided in both cases is the tool having an
opinion you did not ask for and cannot see.

**Installation is a runtime operation, not a recompile.** `compost ontology
install <source>` writes the shapes into the base as records, with the same
provenance every other record carries. This is the whole answer to the
"recompile the gate" question: in Python with pySHACL there is nothing to
recompile, and that is correct *now*, while the shapes are still being
discovered. A recompile-per-ontology model only becomes attractive once the
shape set has stopped changing — see §9.

**An installed ontology is itself a record.** It has a guid, a
`record_hash`, and a `derived_from` edge to the blob it was read from. So
"which ontology refused this write, and where did that ontology come from" is
answerable by the same lookup as everything else, and uninstalling is a
recorded act rather than a deleted file.

---

## 2. SETTLED — the LPG is the source of truth; SHACL validates a projection

**JSONL stays the source of truth. The RDF projection is derived, used for
validation, and thrown away.** No triple store is introduced. This preserves
every property the format already has — portable saves, shuffle-invariant
load, content-addressed records — and it is the only arrangement in which
standard ontologies become usable without a migration.

### Why there is no contradiction between an LPG and RDF ontologies

The homology holds, with one constraint: an RDF triple has no room for
properties on the edge itself. An LPG edge with properties therefore has two
possible projections, and **compost needs both**.

| edge carries | projects to | example |
|---|---|---|
| provenance properties only | a direct triple | `cites` with only hashes and timestamps |
| **semantic** properties | a direct triple **and** a qualified resource | `contains` with `layer`, `talks_about` with `primary` |

**The qualified form is not a workaround — it is PROV-O's own pattern.**
PROV-O already faced exactly this problem and solved it twice over: it offers
`prov:wasDerivedFrom` as a direct property *and* `prov:Derivation` as a
qualified class for when the relation itself needs attributes. compost's
propertied edges map onto the qualified form; its bare edges map onto the
direct form. Borrowing the pattern rather than inventing one is the whole
reason to be in RDF's neighbourhood at all.

The qualified projection is cheap because **compost edges are already
first-class records**: every edge has a guid and a `record_hash`. There is no
identifier to invent — the reified resource *is* the edge's guid.

### The rule, corrected and verifiable

> **The set of edge types carrying semantic properties is a closed, declared
> list.** Today it is `contains` and `next` (`layer`), `cites`
> (`CITATION_LAYER`), and `talks_about` (`run`, `primary`). An edge type
> entering that list is a design decision that changes the projection, so it
> is recorded here and nowhere else.

This is checkable, which is the point of stating it this way: project the base
and assert that no edge carries a property outside `{record_hash, created_at,
tool_version, schema_version}` unless its type is on the declared list. That
assertion belongs in `test_grammar`, which already counts node types and edge
pairs and is the natural home for it.

**What the projection must not be allowed to become.** A lossy projection is
worse than no projection, because a shape that passes against a projection
which dropped `layer` has validated something other than the base. The
projection therefore gets the same treatment `records_to_ast(ast_to_records(ast))
== ast` gets: a round-trip property. Projecting the base to RDF and reading it
back must reproduce the records exactly. If that cannot be made to hold, the
projection is wrong and the shapes built on it are decorative.

---

## 3. SETTLED — pySHACL is the gate, and only the gate

**pySHACL runs before every write, and never on the read side.** It is not a
rule engine, not a query layer, and not a reasoner. It answers one question —
*may this write enter* — and the answer is yes or a named refusal.

This corrects a drift that appeared in earlier discussion, where SHACL was
proposed for read-side rule checking as well. Read-side belongs to §4. Keeping
SHACL on one side of the line is what keeps the architecture explicable in a
sentence, and the `design-gate.drawio` zones — ontozone, gatezone, auditzone —
already draw it that way.

### What the gate can see, and what follows from that

The gate validates the **batch plus whatever of the base the batch references**.
It cannot afford to validate the whole base on every write, so the shapes that
belong to it are the ones whose truth is decided locally: class membership,
required properties, cardinality, datatype, disjointness, domain and range,
and the arity of an edge at one endpoint.

Anything needing transitive closure — acyclicity, reachability, "every handle
in the base is unique" — is **not** a gate shape, however expressible it is in
SHACL-SPARQL. Expressibility is not the criterion; cost per write is.

### The tradeoff, stated once

This is the classical write-gate-versus-read-replica tradeoff from database
schema design: index and constrain on write and writes slow down; don't, and
the state can be corrupt between checks. The project is not going to solve it
in general — no write-ahead log, no shards, no replicas. It takes the cheap
position: **local constraints at the gate, global properties on the read
side, and the division written down** so it is a decision rather than an
accident. §7 is that division.

---

## 4. SETTLED — the read side is DuckDB and LadybugDB, and neither writes

Two projections of `graph/*.jsonl`, both in-memory, both read-only:

- **DuckDB** for SQL, extending what `docs/queries.md` already does.
- **LadybugDB** for Cypher — the DuckDB of Cypher, which buys an in-memory
  queryable graph over the JSONL for the cost of loading it.

Together they give after-the-fact audit for any question that can be asked,
which is the honest reason both exist: not that two engines are needed, but
that the base should be answerable in both idioms without exporting it to a
server. Neither is a writer. Neither is in the gate path. Removing either
breaks no guarantee.

**The global assertions in §7 run here**, as batch checks over the modified
set rather than the whole base where the modified set is enough. `compost
check` keeps its current contract and remains the thing that validates
everything.

---

## 5. OPEN — which ontology is installed first

**Reopened 2026-12-08, same day it was settled.** The section below argues for
PROV-O and that argument still holds on its merits. What changed is that the
**filesystem ontology turned out to block a use case**, which outranks
elegance.

### The finding

A single base can serve every project at once: `Store.find` walks up from the
working directory to the nearest `.compost/`, so `compost init ~/PROJECTS`
gives one graph for everything beneath it. Verified end to end — `digest`,
`check` and `ls` run from nested subdirectories all resolve to the root base
and see each other's records, and every subcommand goes through the same
`Store.find`, so none behaves differently.

**But only the basename is recorded.** `routes.py:168` is `params["source"] =
path.name`, and the blob's `original_name` is set the same way. Two different
`README.md` files from two different projects both record:

```
root c88b9651 source= 'README.md'
root f283bb73 source= 'README.md'
```

Nothing anywhere records which project a file came from. Content dedup is
unaffected — different bytes, different blob, `bytes_sha256` does its job —
but **provenance by path is gone**, and `lookup`'s `where()` answers
`README.md` with no way to tell the two apart.

This is invisible in a per-project base, where a basename is unambiguous within
its own tree. It becomes the central problem the moment one base spans many
projects.

### Why that changes the ordering

A file, a directory, a path, and "this document came from that path in that
project" are exactly what a filesystem ontology is *for*. The blocked use case
is not hypothetical: running one graph across all projects is the thing that
makes compost usable day to day rather than per-repo, and it is a prerequisite
for serving compost rather than running it locally.

So the two options:

- **PROV-O first.** Best *demonstration* of the installation mechanism,
  because compost is already partly conformant and the partial conformance is
  already documented as partial (see below). *Blocks: the single all-projects
  base stays blocked for another release.*
- **Filesystem ontology first.** Unblocks the use case. *Blocks: nothing,
  except that the installation mechanism gets exercised first by an ontology
  compost has no prior art for, so mechanism bugs and modelling questions
  arrive together rather than one at a time.*

**Not decided here.** The path-provenance problem needs a proposal of its own
and one is being written separately. Recorded so that the decision is made
deliberately rather than by whichever section was drafted first.

### The PROV-O argument, unchanged

PROV-O, not Dublin Core, and not the filesystem ontology, because compost is
already partly conformant and the partial conformance is already *documented
as partial*. Assertion 12 holds two of PROV-O's three `wasDerivedFrom` binding
constraints — irreflexive and acyclic — and explicitly declines the third, that
the source pre-exists the target, because `created_at` is audit metadata rather
than a semantic clock and there is nothing to order by.

**That declining is the template for the whole of ontology installation.**
Install a subset, state which constraints are held, state which are declined
and why. An ontology installed with its gaps named is a stronger claim than one
installed silently, and it is the only kind of claim this project makes
elsewhere.

### What installing PROV-O means concretely

| PROV-O term | compost record | held? |
|---|---|---|
| `prov:Entity` | `document`, `session`, `blob`, block nodes | yes |
| `prov:Activity` | a digest or layer run | yes — `concept_run` already is one |
| `prov:Agent` | the tool version; later, the named user | partly — see note |
| `prov:wasDerivedFrom` | `derived_from` | irreflexive ✓ acyclic ✓ temporal ✗ |
| `prov:Derivation` (qualified) | the `derived_from` edge record itself | yes, via §2's qualified projection |
| `prov:wasGeneratedBy` | missing — minted records do not point at the run that minted them | **gap, named** |

The `prov:Agent` row is where the deferred name-based authentication note
lands: PROV-O wants an agent per activity, compost currently has
`tool_version`. That is a legitimate agent for a tool, and it becomes a real
one when users exist.

**The `wasGeneratedBy` gap is the most useful thing this exercise surfaced.**
`talks_about` edges carry `run`, so the layer *does* record which activity
produced them — but as an edge property rather than as an edge to the activity.
Installing PROV-O makes that asymmetry visible, which is what installing a
real ontology is for.

---

## 6. OPEN — the meta-ontology

The shape that validates shapes. Three options, and what each blocks:

1. **SHACL's own shape-of-shapes.** The SHACL spec defines SHACL in SHACL,
   so pySHACL can validate an installed shape set against it for free.
   *Blocks nothing. Buys only well-formedness* — it cannot say whether a shape
   is meaningful for compost.
2. **A compost-specific meta-shape** on top of (1): every installed shape must
   declare which record types it targets, must not target a type the grammar
   does not know, and must name whether it is a gate or audit shape.
   *Blocks: needs §7's gate/audit distinction to be a declared property of a
   shape, not a comment in this file.*
3. **Full self-description** — the grammar itself expressed as shapes, so
   `test_grammar`'s 35 node types and 12 edge pairs stop being Python
   constants. *Blocks: a later step. It would make the grammar
   installable, which is elegant and is also a rewrite of the grammar test.*

**Recommendation: (1) and (2) in step 3, (3) parked.** (2) is the one that
earns its cost, because without it an ontology can install a shape targeting a
type that does not exist and the gate will simply never fire it — a silent
no-op, which is the failure mode this project dislikes most.

---

## 7. SETTLED — where each of the fifteen assertions goes

The artifact this document exists to produce. Every assertion in
`records.check` placed, with the reason. **This table is what a prover
consumes later** — see §9.

| # | assertion | placed | why |
|---|---|---|---|
| 1 | no guid carries two different records | **audit** | whole-base identity; nothing local decides it |
| 2 | no edge has a dangling `source` or `destination` | **gate** | resolvable against base ∪ batch; `sh:class` on both endpoints |
| 3 | containment arity — `UNCONTAINED` 0 parents, roots 0, everything else exactly 1 | **gate** | `sh:inversePath contains` with min/maxCount. But see §8 |
| 4 | a session is `launched` by at most one tool call | **gate** | inverse-path `sh:maxCount 1` |
| 5 | no cycle through `contains` ∪ `launched` | **audit** | transitive; expressible in SHACL-SPARQL, unaffordable per write |
| 6 | no cycle in `contains` | **audit** | same |
| 7 | the `next` chain per parent resolves (`Graph.children`) | **gate, with care** | gate-able during `digest`, where the batch holds the complete sibling set. A write adding one sibling to an existing parent does not — flag in §8 |
| 8 | handle-prefix uniqueness | **audit (latent)** | whole-base. `HANDLE_LEN` is 36, so today this is implied by #1; it becomes a real check only if handles are ever shortened |
| 9 | every node carries `record_hash` and `record_subtree_hash` | **gate** | `sh:minCount 1`, two properties |
| 10 | `schema_version` ≤ `SCHEMA_VERSION` | **gate** | `sh:maxInclusive` |
| 11 | both hashes recompute | **neither** | **a computation, not a constraint.** SHACL cannot hash. Stays Python, in the gate path but beside pySHACL, not inside it |
| 12 | `derived_from` irreflexive and acyclic | **split** | irreflexive → gate (SHACL-SPARQL); acyclic → audit. The declined third constraint stays inexpressible: no clock |
| 13 | an `immutable` root has at most one `derived_from` | **gate** | conditional inverse-path count. Keeps its named gap: a hand-spliced `contains` onto an immutable root's children is still not caught |
| 14 | `revision_of` root-to-root, irreflexive, acyclic, ≤1 revision per root | **split** | domain/range + irreflexive + destination in-degree → gate; acyclic → audit |
| 15 | exactly one `primary` `talks_about` per (block, run) | **gate, SHACL-SPARQL** | needs §2's qualified projection *and* a `GROUP BY` over `run`. The most expensive gate shape, and the reason the qualified projection is not optional |

**Three assertions are not shapes and will never be:** #11 is arithmetic,
#8 is currently vacuous, and PROV-O's temporal constraint has nothing to
compute over. Naming them is the point — a migration that quietly dropped
them would have looked complete.

**Count check:** 11 at the gate (2, 3, 4, 7, 9, 10, 13, 15, plus the gate half
of 12 and 14), 6 at audit (1, 5, 6, 8, plus the audit half of 12 and 14), 1
neither (11). Nothing in `records.check` is unaccounted for.

---

## 8. OPEN — is containment arity per-layer or global?

**Found while writing §7, and it is a real ambiguity, not a documentation
gap.** `records.check` counts *all* `contains` edges into a node and requires
exactly one. Every `contains` edge also carries a `layer`. Measured on the
working base: 624 `contains` edges, all `layer: pandoc-ast`, and no node has
more than one parent — so the question has never had to be answered.

It has to be answered now, because a shape must say which:

- **Global (today's behaviour).** A node has exactly one parent across all
  layers. *Blocks: a second containment layer can never exist. `cites` is
  fine — it is not `contains` — but a future layer that re-parents blocks into
  a different tree is prohibited.*
- **Per-layer.** A node has exactly one parent *within each layer*. *Blocks:
  nothing immediately, and it is what "contains and next **per layer**" in
  the README already implies. Costs a change to `check` and one more property
  in the shape's scope.*

**Recommendation: per-layer**, because the README already describes the format
that way and the current global check is an artefact of there being one layer.
Writing the shape as global would freeze an accident into the ontology, which
is the one thing an installed ontology must not do.

This needs deciding before §7's row 3 can be implemented. It is the only item
in this document that blocks another.

---

## 9. Where this meets `wuwei`, and when

`wuwei` — the zero-player world simulator, `~/PROJECTS/wuwei` — is written in
OCaml and shares **no code and no schedule** with compost. The connection is
real and is deliberately kept at the level of a correspondence rather than an
artifact.

### The correspondence

An ontology and an algebraic data type are the same declaration in two
serialisations:

| ontology / SHACL | ADT |
|---|---|
| disjoint classes | a sum type's constructors |
| required properties of a class | a product type's fields |
| `sh:maxCount 1` optional property | `option` |
| `sh:maxCount 1` required property | a plain field |
| no max count | a list |
| `sh:class` on a property's object | the field's type |
| `sh:datatype` | a primitive type |
| closed shape (`sh:closed`) | the record is the whole record |
| **a shape graph** | **a set of type declarations** |

What each side gets that the other does not: SHACL validates data that already
exists and can be installed at runtime; a type refuses to let the invalid value
be constructed at all, and requires a recompile. **That is the same gate, moved
from runtime to compile time** — which is why "recompile to install an
ontology" stopped sounding like a defect somewhere in the middle of this.

### What does *not* follow

**The correspondence does not require compost to be ported.** It is a statement
about two formalisms, and it is publishable with compost in Python forever.
Making the paper wait on a port would make the cheap half hostage to the
expensive half.

**No generator is built.** One schema source emitting both SHACL shapes and
OCaml types is the obvious next thought and is declined for now: building it
couples the two projects' schedules, which is the specific mechanism by which
work here stalls. The correspondence is written down instead. Nothing is lost
by implementing it in year two.

### Entry conditions for a port

All three, or it does not start:

1. §7's table has gone one release cycle without a new shape **kind** — not
   without a new shape, without a new *kind* of shape.
2. `wuwei`'s first seam has shipped, so the OCaml build system, layout and
   `.mli` discipline are known rather than imagined.
3. The port is wanted for a reason beyond elegance — a second user, a
   reliability claim, or a proof obligation Python genuinely cannot carry.

### Entry condition for Lean4 or F*

**§7's table, stabilised.** Proofs need the invariants as one declared list,
and §7 is the first time they have ever been in one place. Before this document
they were spread across `records.check`, ~30 test suites, `docs/decisions.md`
and the prose in `design-0.3.0.md`. Installing ontologies is therefore not a
detour from formal verification — it is step one of it, and doing it in Python
costs the eventual proof nothing.

---

## 10. Not doing in this work

- **Root signing.** Deferred deliberately, to be done with the existing body
  of skolemization notes rather than started now and reverted later.
  *Consequence to honour:* until it lands, tamper-evidence is content-addressing
  and nothing more, and no document or paper may claim otherwise.
- **Any rewrite.** compost stays Python by decision, recorded here, not by
  inertia.
- **A reasoner.** The gate refuses; it never infers.
- **A triple store.** The projection is derived and discarded.
- **Name-based authentication.** Noted in §5's `prov:Agent` row, built later.
- **The grammar as shapes** (§6 option 3). A later step.
