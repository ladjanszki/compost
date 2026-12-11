# TODO

Everything discussed. See `DEVELOPMENT.md` for how. The reasoning lives in the
v0.1 corpus rather than in a spec that can drift — and that corpus is no longer
in this repository, so entries below that cite it are pointing outside.

**Released versions and planning milestones are different things**, and this
file used to blur them. Versions are git tags on `main`. The headings that used
to read "v1" and "v2+" were never versions, only buckets meaning "the next big
milestone" and "later"; they are named now, so nothing implies a release that
does not exist.

**Development happens on `main`, with a tag per version.** No feature branches:
one developer, no remote, no CI, nothing to isolate from. Branch only for a
change that is genuinely a one-way door. The em-dash entry below was the
standing candidate and turned out not to be one at all: it was render-time, and
v0.1.2 shipped it on `main` in an afternoon.

Tags so far: `v0-graph-architecture`, `v0.1`, `v0.1.1`, `v0.1.2`, `v0.1.3`,
`v0.1.4`.

Before adding anything here, decide whether it is a **render-time** change
(backward compatible, works on old notes for free) or a **canonization-time**
change (baked into immutable `.dj` files, recoverable only via an explicit
migration). See DEVELOPMENT.md — it decides urgency more than anything else.

---

## v0 — cleanup and carry-over ✓

- [x] Tag the LadybugDB architecture as `v0-graph-architecture` before cleanup
- [x] Delete 47 superseded files; carry ~360 LOC of parsing and rendering
- [x] Audit carried-over code against real behaviour, not the design docs
- [x] Fix walker: `task_list` / `task_list_item` were silently dropped
- [x] Fix walker: nested items emitted before their parent, depth discarded
- [x] Strengthen roundtrip test with an AST-tag coverage check — a dropped
      element type passed by being absent from both sides of the comparison

## v0.1 — the mechanical loop ✓

- [x] Canonization: Markdown → Djot via pandoc, no hand-written normalizer
- [x] Establish pandoc flags by testing (`-smart`, `-auto_identifiers`,
      `--wrap=preserve`, checkbox restore)
- [x] Inject ids as text via `--sourcepos`, not an AST round-trip
- [x] Verifier that refuses to emit a note with unaddressable blocks
- [x] `loosen()` — list item ids are dropped in HTML unless the list is loose
- [x] Reference syntax: `{#uuid:hash}` / `{#uuid:hash+++}`, always pinned
- [x] `raw/` and `notes/` split, sharing a uuid
- [x] `kg` on PATH via `pip install -e .`
- [x] `kg init` — defers the tool/data split to a runtime choice
- [x] `kg new` / `submit` / `render` / `serve`
- [x] Base resolution: `--root`, `$KG_HOME`, or a `.kg` marker in any parent
- [x] Static site: click for a block, shift-click for its subtree
- [x] Shift-hover highlights the subtree before you commit to copying it
- [x] Backlinks — "Referenced by" on the target note
- [x] Reverse-chronological index, dated from the UUIDv7 timestamp
- [x] `README.md`, `DEVELOPMENT.md`, `CHANGELOG.md`
- [x] Sabotage-verify every guarantee

---

## v0.1.1 — conversations, and an agent in the loop ✓

- [x] **Fix the walker's div handling** — a div swallowed its children, so every
      block of every folded turn would have been unaddressable
- [x] **8-hex handles** replacing UUIDv7 block ids; id overhead 26.8% → 10.2%
- [x] Optional version pin: `{#handle}` immutable, `{#handle@ver}` artifacts
- [x] `conversations/` and `artifacts/` — the split is mutability, not authorship
- [x] Turns as `{.turn author=...}` divs; authorship in the djot, so in git
- [x] Append verification — earlier blocks must survive unchanged, structure
      included, since the seam failure changes no text
- [x] Thread inferred from the blocks a draft cites; no second handle to copy
- [x] `blocks.json` — the corpus an agent can actually cite from
- [x] `kg check` — dangling references and handle collisions
- [x] `kg import` — a closed Claude Code session becomes a conversation
- [x] Folded tool traffic; per-turn author labels
- [x] `AGENTS.md` — an agent needs the base and this file, not the repo
- [x] Migrate the test base: 248 blocks remapped, zero dangling
- [x] **Importer attribution** — a `user` line is not "the human typed this".
      Tool results, harness injections and slash-command echoes all appeared
      under the user's name; in one session only 1 turn of 18 was real
- [x] **`kg artifact`** with handle-preserving update, so a living document can
      be commented on more than once. This is the delta algorithm, and it is
      what makes commenting on a README survive the next edit
- [x] **A reference inside code is not a citation** — importing this project's
      own sessions took `kg check` from 6 dangling to 48, every one a shell
      command or a documented example. Now zero
- [x] **Honest index links** — the document's own heading, the artifact's
      filename so "where is the README?" has an answer, the real date,
      participants and size
- [x] **Conversations titled by what the human opened with** — the first
      heading is usually the agent's, and the first block can be harness output
- [x] Guard `_when()` against non-UUIDv7 ids — an imported session's id is a
      UUIDv4 and decoded to the year 4527
- [x] Import all four sessions for this project
- [x] **Re-importing a live session preserves handles** — a session is imported
      again and again as it grows, and a blind overwrite renumbered every block
      each time, which would orphan any comment made on it. Same content-hash
      mechanism as an artifact. Refuses when the conversation holds turns the
      log does not know about, since those were submitted by hand
- [x] **The repo is its own knowledge base** — base at the root, docs published
      as artifacts, all 3311 handles preserved through the move
- [x] Separate released versions from planning milestones; record that
      development happens on `main` with tags
- [x] **Cut the documentation surface in half.** `mvp-design.md`,
      `mvp-interview.md`, `my-workflow.md`, `human-log.md` and `architecture/`
      move to `archive/` — 1141 of 2195 root doc lines, and the contradictory
      half. `mvp-design.md` was the worst offender: it declared itself
      authoritative while describing `notes/`, `wiki/` and UUID block ids
- [x] `CLAUDE.md` — the bootstrap a fresh agent loads automatically, routing it
      to `blocks.json` and the base rather than to markdown
- [x] `artifacts/state-of-play.dj` — the handoff: what exists, what does not,
      the traps that already cost something, and what to do next

## v0.1.2 — punctuation, and a bug class closed ✓

Small and self-contained. It ships before the `graph/` work rather than inside
it, because phase 6 of that plan migrates block text into nodes that carry an
immutability invariant: migrate first and 1,567 holes become permanent, and
repairing them afterwards is a content change on nodes that already have an
identity, which the spec forbids. Fix first and the migration copies correct
text.

The defect: djot has smart punctuation **in the spec**, so `---` is how djot
spells an em dash and pandoc is right to write it that way — the `.dj` files on
disk are correct and the round trip is lossless. But `inline_reconstruct.py`
has no branch for djot's `smart_punctuation` node, so every em dash, en dash,
ellipsis and curly quote the author typed is **deleted** from the parsed text.
`readme.dj`'s own title reads `kg  conversations to an addressable wiki`. This
is render-time, not canonization-time, and it corrects the whole corpus with no
file rewritten: both sides of the `kg artifact` hash comparison change
symmetrically, so no handle moves and no citation breaks.

- [x] `smart_punctuation` branch, all types — 789 occurrences in the corpus
- [x] `url` branch — a bare autolink is dropped the same way. 1 occurrence
- [x] `double_quoted` and `single_quoted`, defensively. Unhandled *containers*
      drop their children, which is the catastrophic form of the same bug.
      Unreachable today only because pandoc escapes quotes as `\"`
- [x] **An unknown tag raises instead of emitting nothing.** This is the point
      of the release. The bug is never the missing branch, it is that a missing
      branch is silent: `task_list` dropped silently, a div swallowed its
      children silently, and now this. Three times, one cause. Same treatment
      for the block walker
- [x] Parse the whole corpus as the test, so an unhandled tag announces itself.
      Sabotage-verified by deleting a branch and confirming failure
- [x] Republish the artifacts so the served text is correct
- [x] `CHANGELOG.md`, tag `v0.1.2`

## v0.1.3 — the base keeps its own sources ✓

Found by trying to see where this conversation had been branched, and failing.
The `/branch` event is in the log as two `type: "system"` lines naming the
parent session; `SKIP_TYPES` drops every one of those. So does it drop
`turn_duration` and `away_summary`. And `sessionId` is on every line and was
never stored, so nothing in the base recorded that one conversation was a
branch of another.

The importer dropping things is fine. The importer dropping things from a file
the base does not keep is not: it made the loss permanent, since the source
lived only in `~/.claude/projects/`, outside git and owned by another tool's
layout.

Not fixed here, deliberately: modelling those fields is graph work. Fixed here:
the evidence is inside the base, so a later version can go back for it.

- [x] `kg import` copies the log to `raw/<conv>/<session>.jsonl` before
      deriving anything from it. 10 MB for seven sessions
- [x] **A refresh may only grow the copy.** A log is append-only upstream, so
      content that is not a continuation means it was rewritten underneath us,
      and the import refuses rather than overwriting the record of what was
      actually ingested
- [x] An unchanged log is a no-op, so the refresh loop stays cheap
- [x] `tests/test_preserve/` — storage, growth, idempotence, the rewrite
      refusal, and that the dropped fields are recoverable from the copy
- [x] Rejected: redirecting Claude Code's log output into the repo. There is no
      setting for it, `CLAUDE_CONFIG_DIR` moves credentials and plugins too,
      and it would tie the base's durability to another tool's layout while
      solving nothing for any other kind of source

## v0.1.4 — kgb, and a man page that cannot drift ✓

Everything here is cheaper now than after v0.2, and the rename is cheaper now
than after a remote exists, so it goes first.

- [x] **The tool is `kgb`.** `kg` stays as an alias that prints a notice.
      Renamed only in the docs where a wrong command breaks someone; the
      changelog, the completed sections here, and 501 immutable conversation
      blocks keep saying `kg`, correctly. Cost four handles, measured first
- [x] `kgb lookup HANDLE` — the block, and everything citing it. Absorbs
      `tools/kgb.sh`, now deleted
- [x] `kgb last` — recent turns as `{#handle}` plus text, so a turn can be
      pasted into an agent and cited back exactly
- [x] `kgb --version`
- [x] **One source for the version, and it is the code.** `__version__` in the
      package, `pyproject.toml` reads it with `dynamic`. The reverse is normal
      and failed here: editable installs only refresh metadata on reinstall, so
      `pip show` said 0.1.0 for three releases
- [x] **A man page**, `artifacts/man-kgb.dj`, in the index as *man kgb*. One
      long searchable document, not help by level
- [x] **Fix the behavioural expectation in every place it is stated.** An agent
      with its own interface answers there; it does not also submit a turn. The
      human imports the round, which is where the handles come from anyway.
      Corrected in `CLAUDE.md`, `AGENTS.md`, `README.md`, `man kgb` and
      `state-of-play`; `kgb submit --author` stays correct for an agent with
      nowhere else to write. The specification for *how a submitted note
      reaches the agent* is still open and still lands after v0.2
- [x] **A test that the man page cannot drift** — every subcommand and long
      option must appear in it, and anything deprecated must be marked.
      Sabotage-verified

Deferred out of this release on purpose:

- The rescan subcommand (`kgb import --all` or similar). The general shape is a
  *source*: a directory plus a matcher plus an importer, so the next kind of
  input is configuration rather than code. Written up in the field notes
- Hiding the scaffolding under `.kgb/`, superseding `.kg`. Its own patch
  release, after this one
- Crediting pandoc and djot properly somewhere visible. They do the heavy
  lifting — pandoc untangles whatever markdown was actually typed, djot
  supplies a real linear-time parser with native block attributes — and the
  man page's SEE ALSO says so in one paragraph, which is not enough

## Known gaps — found and named, not scheduled

**Nothing below has shipped.** This heading used to read `v0.2.1`, which was a
planning bucket wearing a version number — so when v0.2.1 was tagged it read as
a list of what that release contained, which was the opposite of the truth.
Buckets get names here; releases get numbers, and `CHANGELOG.md` says what is
in them.

As of v0.2.2 the tool digests by named route, checks, renders three views,
resolves a handle and serves the HTML. Everything below is a real gap, listed
because it was found and named rather than discovered later.

### The planning files are the sprawl they were meant to prevent

**Recorded 2026-12-11, and deliberately not as a twelfth `TODO-*.md`.** Adding
a file to fix the file problem is the joke that named this entry, and it is
also exactly how the current state was reached — each of the eleven was a
reasonable thing to write on the day it was written.

Measured rather than estimated:

| | files | lines |
|---|---|---|
| `TODO-*.md` at the repository root | 11 | 1,556 |
| `TODO.md` (this file) | 1 | 1,076 |
| `docs/version-decisions.md` | 1 | 4,226 |
| | **13** | **6,900** |

**The target shape is the human's own, stated on 2026-12-11:** one roadmap of
**named steps with their dependencies**, and a **version number only on what
is currently being built**. That is already the convention this repository
states twice — "buckets get names here; releases get numbers" at the top of
this file, and the steps-and-depends-on table in
`docs/design-installed-ontologies.md` — so this is applying a rule that
exists, not inventing one.

**The ordering constraint is the cross-references, and they are why this is
not a morning's work.** Most of the remaining files are named from elsewhere in
the repository, several from `CLAUDE.md`, `DEVELOPMENT.md`, `docs/` and the
suites:

```
TODO.md, "The storage revamp"        8 referring files
TODO.md, "The code review after v0.3.0"           6
TODO.md, "More than one delegated fragment"  6
TODO.md, "The clock"             6
TODO.md, "Equality layers"       5
TODO.md, "The cost estimate"           3
TODO.md, "Every AI call, audited"         2
TODO.md, "One document digestor"  1
```

**Step 1 is done (2026-12-11).** `tests/test_manpage.py` now scans every
tracked text file for path-qualified document references — `docs/*.md`, root
`TODO*.md`, `HANDOFF.md` — and requires each to either exist or be listed in
`docs/retired.md` with where it went. A second check holds the table the other
way, so it cannot rot into a list of files that are really still present. Four
references were already dangling when the check was written, all of them to
documents retired long ago; they resolve through the table now. The moves below
are therefore gated rather than gated-on-care.

**Two claims in the first version of this entry were wrong, and are corrected
here rather than quietly dropped.**

- **`docs/design-0.3.0.md` is *not* overdue for retirement.** It was listed
  here on the reasoning that v0.3.0 has shipped. Checked properly, it is cited
  **44 times across 20 files** — twelve of those from `src/store.py` and
  `src/records.py`, as the stated justification for shipped code, and three
  from the whitepaper, which *cites* it rather than containing it. Its §10 and
  §11 are still marked **PARKED**. So it has not served its purpose, and
  `DEVELOPMENT.md`'s precondition — anything worth keeping reaches the
  whitepaper first — is not met. It stays. The lesson is that "its version
  shipped" is not the test; **"nothing live depends on it" is.**
- **Only one of the three unreferenced files was spent.** Being referenced by
  nothing is not the same as being finished.
  `TODO.md`, "Citations in tool output" opens "Not scheduled. A decision, not a
  task… it gets worse every week", and `TODO.md`, "Tool output through compost" opens
  "Not scheduled… before anyone builds it". Both are live and unbuilt, and
  both stay. `TODO-v0.3.0-readiness.md` was the spent one — its own first
  paragraph says "SUPERSEDED IN ITS CONCLUSION" — and it is retired as of
  2026-12-11, with its durable lesson carried into `DEVELOPMENT.md`
  ("Assess the question before the answer") and its measurement warning
  already in `docs/version-decisions.md`.

| step | what | depends on |
|---|---|---|
| ~~1~~ | ~~the reference check~~ — **done 2026-12-11** | — |
| 2 | one roadmap of named steps and dependencies; fold the remaining eight `TODO-*.md` in | 1 |
| 3 | rewrite each reference to point at the roadmap section instead of a file | 2 |
| 4 | re-check `design-*.md` retirement against "nothing live depends on it", not against a shipped version number | 2 |

**And the reason this is worth doing by hand exactly once.** This is the
problem compost exists to solve — a pile of notes nobody can see the shape of
— and the human's notes outside this repository are in the same condition.
Doing it by hand here is not the plan; doing it by hand *once*, on material
small enough to hold in view, is how the tool that does it everywhere else
gets specified. The wiki half of that is the same job pointed at
`compost-stuff-i-removed`, and the concept-map layer shipped in v0.3.0 is the
first piece of it.

### The migration

The one thing that makes v0.2 replace v0.1 rather than sit beside it.

**Superseded — see `docs/version-decisions.md`, v0.2.4–v0.2.6.** The plan below rewrites
the old `.dj` files, and that was rejected on two grounds: it deletes the only
record that the old handles ever existed, and step 3 is a *textual* pass
deciding which `{#x}` occurrences are citations, which is the operation
CLAUDE.md forbids. The replacement rewrites nothing and adds an opt-in alias
layer instead. The numbered steps stay because their measurements still hold
and the replacement reuses most of them.

1. **Build the handle dictionary first.** Parse `conversations/*.dj` and
   `artifacts/*.dj` textually: a line that is exactly `{#xxxxxxxx}` assigns the
   following block. 5839 assignments, recovered with certainty. This must happen
   before anything is rewritten, since the `.dj` files are the only record that
   the old handles ever existed.
   - Re-deriving them from `raw/` instead does **not** work: text matching
     recovers 103 of 217, because the old canonization normalised text on the way
     to `.dj`. Zero were wrong, half simply do not match.
2. **Ingest the `.dj` files**, not `raw/`, for the same reason.
3. **Rewrite citations in one pass**: `{#x}` alone on a line stays an
   assignment; every other occurrence becomes `[-](#<new-uuid>)`. This does the
   syntax change and the target change together, so no runtime side table is
   needed afterwards.
4. **Commit the dictionary.** Old handle to new uuid, no prose, so it survives
   any purge of the corpus and outlives any single backup.
5. **Verify:** every handle resolvable before the migration resolves after; zero
   dangling; the rendered corpus is equivalent.
6. Optionally update the archived copies so the readable backup stays internally
   consistent. The pristine bytes stay in `compost-full-history.bundle`.

### `ls` and `lookup` — discuss, then maybe move to `extras/`

Same category as the build-system entry below: not a big refactor, not small
enough to do without deciding. **Discuss before moving anything.**

The argument for moving them is that once v0.2.8 puts SQL over the records,
`ls` is a `count(*)` and `lookup` is a select plus a join, so both become thin
wrappers rather than functionality — and `extras/` is where a convenience
wrapper belongs.

Two arguments against, both concrete:

- **`lookup` is in the working agreement.** `CLAUDE.md` instructs every agent
  to run `compost lookup <guid>` before answering a pasted citation. Moving it
  breaks that line, the man page's subcommand-count sentence (enforced by
  `tests/test_manpage.py`), and every recorded instruction naming it.
- **It would make the innermost loop depend on an optional tool.** The roadmap
  already protects `check` on these grounds — *"the gate must stay
  dependency-light, since `render` refuses when it fails"* — and resolving a
  citation is run more often than `check` is. `ls` has the same shape: it is
  the only thing that answers "what is actually in this base" with nothing
  optional installed, which is exactly when the question matters.

`ls` is the weaker case and might genuinely go. Decide **after** the query
layer exists and it is clear what SQL actually replaces, rather than on the
prediction that it will.

### `extras/`: `compost-cite` and `compost-why`

The additive direction for `extras/` — wrappers that compose the subcommands
rather than replacing them, so the CLI keeps the primitives.

- **`compost-cite HANDLE`** — resolve a handle and print the citation ready to
  paste, `[-](#<guid>)`, instead of printing the block and leaving the human to
  assemble it. The daily loop is: click a block, copy a handle, write a
  citation; this is the step in the middle that is done by hand today.
- **`compost-why HANDLE`** — walk the citation chain rather than reporting one
  hop. `lookup` answers "what cites this"; this answers "how did this get
  here", following `cites` backwards until it stops. The first thing that
  treats the citation layer as a graph rather than a lookup table.

Both are strictly additive: no subcommand changes, nothing is removed, and
neither needs the query layer. Wanted soon.

### Full-text search across documents

Cut from v0.2.10's index page (`docs/version-decisions.md`): a filter box over the
index's rows was proposed and rejected, because the thing actually wanted —
type words, the note surfaces — is a different feature that building the
small one would not have led to. 29 rows do not need filtering; not being
able to find a sentence inside them does. Unscheduled: no design yet for
where it runs (`duckdb`'s full-text extension over `graph/*.jsonl`'s node
content is the obvious first candidate, given v0.2.8's read-only SQL view
already sits beside the same files) or what it should look like as a
subcommand versus another `extras/` wrapper.

### The clean-room installs everything, and that is getting expensive

`tests/clean-room.sh` builds a **fresh conda environment from
`environment.yml`** on every run — that is the point of it, since the thing it
tests is whether somebody else could start. As of v0.2.7 that file pins
`graphviz=14.1.2`, which is **231 MB and 51 packages**, and v0.2.8 adds duckdb
on top (a pip wheel, roughly an order of magnitude smaller, but not free).

**The gate is now paying a large download to test features most runs do not
touch**, and it will grow with every optional tool the project adopts.

**The shape of the fix is a tiered install, mirroring the tiered *tests* that
already exist.** `tests/tier.py` distinguishes the smoke set from the fetched
corpus and reports which guarantees were skipped; the environment wants the
same split:

- a **quick clean room** — pandoc and python only, exercising everything that
  does not need an optional binary, and *saying* which checks it skipped
- a **full clean room** — everything installed, run before a release

Two ways to get there, and the choice is not made:

1. **Two conda files.** `environment.yml` minimal, `environment-full.yml`
   adding the heavy tools. Smallest change; conda has no notion of optional
   dependencies, so the split has to be by file.
2. **Move to pip and venv**, where this is a solved problem:
   `[project.optional-dependencies]` and `pip install compost[query,draw]` are
   standard and universally understood. Larger change, and pandoc and graphviz
   are *system* binaries that pip cannot install — so conda or the OS packager
   is still needed for those, and the split would be partial.

**Interim, and it is a real cost either way:** either the clean room stays slow,
or it stops covering `draw` and the query layer. Nothing measures which is
worse yet — **how long a clean-room run actually takes now, with graphviz, is
not recorded**, and that number should decide it rather than intuition.

**Not scheduled.** Candidate for v0.2.8, after duckdb lands and the problem is
concrete rather than anticipated.

### Sidechains ✓ — followed, joined, and shipped in v0.2.3

The corpus contains **zero** sidechain lines, so log order and reply order are
indistinguishable in every fixture and subagent nesting has never been
exercised. That much was already known. What was assumed with it, and is wrong,
is *where the lines are*: a subagent's turns are **not** interleaved into the
parent transcript. Claude Code writes them to their own file.

```
<session-id>.jsonl                                  the parent, isSidechain:false
<session-id>/subagents/agent-<agentId>.jsonl        the subagent, isSidechain:true
```

Measured 2026-08-19 on a session with one `Agent` call, 618 parent lines and 22
sidechain lines:

| | |
|---|---|
| uuid overlap between the two files | **0** |
| sidechain `parentUuid` resolving inside its own file | 28 of 29 — the 29th is `null`, its root |
| sidechain `parentUuid` resolving into the parent file | **0** |
| `sessionId` | identical in both |
| keys the sidechain file carries and the parent does not | `agentId`, `attributionAgent` |

So the reply chain does not cross the file boundary, and importing the parent
alone yields what it always did: no sidechain, and log order equal to reply
order. **The importer has to be told to go and get the second file.**

This entry used to say the join was the `agentId` inside the parent's `Agent`
`tool_use`. **That was a guess and it is wrong** — see the measurements below.

#### Measured 2026-08-21 on purpose-made data — the join is settled

The earlier entries here were built on one session with one `Agent` call, and
guessed. Four subagents were launched deliberately to answer the rest: two of
the **same** `agentType`, one of a different type, and one instructed to spawn
its own. Five sidechain files resulted.

**A sidechain file is per *call*, not per agent type.** Three of the four
direct launches were `general-purpose` and each got its own file. Any design
keying on agent type is wrong.

**Every sidechain has a `.meta.json` sidecar, and that is the join.** Nothing
in this repo knew these existed:

```
<session-id>/subagents/agent-<agentId>.jsonl        the turns
<session-id>/subagents/agent-<agentId>.meta.json    the join
```

```json
{"agentType": "general-purpose", "description": "…",
 "toolUseId": "toolu_…", "spawnDepth": 1, "model": "haiku"}
```

`toolUseId` names the parent's `tool_use` **block** directly, and it resolved
for all four direct launches. **`session.py` already stores exactly that key**
as `tool_use_id` on every `toolcall` and `tooloutput` node.

**So nothing has been lost, and the previous entry saying otherwise was wrong.**
It concluded that dropping `toolUseResult` cost the link in every transcript
ingested so far. It does not: the sidecar carries the join, the target is
already in the graph, and no transcript needs re-reading. There is still a
reason to capture `toolUseResult` — it holds a second, independent join
(`agentId`, which matched a file for all four) plus `outputFile`,
`resolvedModel` and `status` — but it is corroboration, not the mechanism, and
it is not urgent.

**Nesting is real, flat on disk, and makes the join recursive.** The depth-2
agent got its own file in the *same* directory, with `spawnDepth: 2` and a
`parentAgentId`. Its `toolUseId` does **not** resolve in the root transcript —
it resolves in its parent *agent's* transcript. So resolution is: look up
`toolUseId` in the log named by `parentAgentId`, or in the root session when
`parentAgentId` is absent. "Hang the sidechain off the toolcall node" is
therefore correct and recursive, and `spawnDepth` says how deep before you
start.

**`isSidechain` is a reliable discriminator.** 0 of 756 parent lines carry it
true; 5 of 5 lines in each sidechain do.

**The subagent's answer comes back into the parent, so ingesting both
duplicates it.** The `tool_result`
at launch is *not* the answer — it is 1067 bytes of launch boilerplate, because
every launch is async (`status: "async_launched"`, `isAsync: true`). The answer
arrives later, in the completion notification, and each subagent's final message
appears on **six** parent lines. So the same prose lands in the base twice: once
as the subagent's own turn, once as notification text in the parent. Decide
which one is citable before building the import, because after it there will be
two handles for one sentence and no rule saying which to use.

Note all of this is measured with `isAsync: true`. Whether a synchronous launch
puts the answer in the `tool_result` itself was not exercised and may not be
reachable any more.

**This does not block the import, and it was wrong to say it did.** Two copies
of one answer is a *semantic* question, and it belongs with the `duplicates`
edge work rather than in front of it — digest both, assert the relationship
later. The same reasoning as everywhere else here: do not resolve at import
what can be described afterwards.

One thing the `duplicates` work needs to know: **these copies are not
byte-identical and `content_hash` will not find them.** The subagent's turn is
its own prose; the parent's copies sit nested inside notification wrappers, on
`user`, `assistant`, `attachment` and `queue-operation` lines. Hash equality
catches re-imports of the same file, not this. A `duplicates` edge here has to
be asserted, or derived by something cleverer than a hash.

#### Built 2026-08-21 — what shipped, and what is still open

A transcript now brings its subagents with it, recursively, and each is joined
to the `Agent` call that launched it by a `launched` edge in an `agent` layer.

**Discovery follows references; it does not glob.** The earlier plan said to
glob `<session-id>/subagents/`, which would have been an assumption about
layout. Every transcript names its own children in `toolUseResult.agentId` —
verified at depth 2, where a subagent names *its* child — so this reads only
what the file said, which is the same contract as digesting the file itself.
That distinction is what makes it acceptable as the one exception to "digest
reads exactly the file it was given". `--no-follow` turns it off.

**The join is an equality between two things already in the graph:** the
sidecar's `toolUseId` and a stored `toolcall.params.tool_use_id`. The sidecar
is stored on the sidechain's root either way, so digesting a sidechain alone
keeps the fact and leaves the edge derivable.

A referenced file that is absent is reported and skipped, not fatal — a
transcript copied away from its `subagents/` directory is ordinary.

Still open:

1. ~~No view joins them.~~ **Done.** A launched transcript gets no page; it
   renders inside its `Agent` call, folded in HTML. One conversation is one
   page. This is the first time a view has consulted an edge to decide what to
   draw — `Graph.linked()` exists for it, generically, so the next relation a
   view wants needs no change there.
2. **`next` versus `replies_to` is still undecided** — `docs/decisions.md:136`.
   Sidechains did not settle it: within either file the two agree, and across
   files there is no shared chain to disagree about.
3. **Whether a *synchronous* launch puts the answer in the `tool_result`
   itself.** Every launch observed is `isAsync: true`; a sync one may not be
   reachable any more.
4. **The duplicated answer** — see *Duplicates are described, not resolved*.
   Not a blocker, and deliberately not solved here.

### Duplicates are described, not resolved

Nothing here collapses two records into one. The base records that two things
exist and, later, that they are related — because merging is a judgement, and a
judgement made at import is made once and silently. This entry is the home for
the cases as they turn up; the edge type does not exist yet.

Known cases, in the order they were found:

1. **Re-digesting an unchanged file.** Fresh guids, identical `content_hash`
   values sitting beside the first set, plus a second `blob` with the same
   `bytes_sha256`. `digest` reports it and stops there. Hash equality *does*
   find this one.
2. **A subagent's answer, once in its own transcript and once in the parent's
   completion notification.** Six parent lines per agent. **Hash equality does
   not find this one** — the subagent's turn is bare prose while the parent's
   copies are nested inside notification wrappers on `user`, `assistant`,
   `attachment` and `queue-operation` lines. So `duplicates` here must be
   asserted, or derived by something cleverer than a hash, and the two
   mechanisms should not be confused.
3. **The same path as both a `file` and a `blob`** — a path a session touched
   that is later digested. That one has its own edge already named,
   `represents`, and is arguably a different relation: same *referent*, not
   same *content*. Worth deciding whether `represents` and `duplicates` are one
   idea or two before either is built.

The open design question is what a view does with a `duplicates` edge, and what
`lookup` says when a handle names one of a pair. Answer that before minting any.

**One dedup rule already ships, and it is load-bearing.** `Store.load()` drops
byte-identical records (`src/store.py:163-169`) — *"two writers asserting the
same fact is agreement, not conflict"*. It reads like a convenience and it is
not; **removing it breaks the base.** Measured on a base holding one duplicated
graph file:

```
with dedup     : 3 nodes, 2 edges, 0 problems
without dedup  : PROBLEM Para … has 2 parents, expected 1
                 PROBLEM … expected one head, found 2
                 render refuses; one suite fails
```

A duplicated `contains` edge counts twice against the one-parent invariant, so
an innocent copy of a graph file would take every view down. "Load everything
and collapse later" therefore cannot simply be applied here: getting it would
mean teaching `check` to count *distinct* parent edges, which is the same dedup
logic relocated rather than removed.

So this is **rule zero of the dedup design, already implemented**, and the
design when written should account for it rather than discover it. The
question it leaves open is whether a byte-identical duplicate is a non-event
(today's answer) or a reportable condition — today nothing can tell you a base
contains one.

**A squash rule for the migrated v0.1 corpus — wanted soon.** Now that the old
corpus is in a base (v0.2.5), the same material will eventually be re-imported
in a newer shape, and the collapse should not carry the old form forward.

> **Keep the alias only for handles that were actually cited. Do not keep the
> old record formats or the old record names.**

152 aliases out of 6,601 assigned handles, because the other 6,449 name blocks
nothing refers to and a v0.1 name is only worth preserving where something
still points at it. `tools/v01_dictionary.py` already builds the dictionary
this way, so the filtered set exists; what does not exist is the rule for what
happens to the *rest* of an old record when its newer twin arrives.

Two things make this narrower than it sounds, and both should be checked before
designing it:

- **The set of cited old handles is closed.** New writing cites with
  `[-](#guid)`; the only source of `{#8hex}` citations was the v0.1 corpus,
  which is now fully imported and will not grow. So 159 is final, not a moving
  target, and the 152 aliases will never need extending.
- **Nothing is lost by dropping the rest.** `digest` keeps every old handle on
  the block itself, in `params["attr"][0]`. The aliases are an index over data
  that stays in the base, so a squash that discards uncited aliases discards
  a lookup shortcut, not a fact.

**Blocked on content matching**, which is the hard half of this whole section:
there is no way to know which new record is the twin of which old one until
that is answered, and it is worse than it looks — only 1,054 of the 6,601
handle-carrying blocks have a `content_hash` at all, because `Builder.node()`
hashes only nodes with inline content and the handle sits on a contentless
`Div`. `aliases-and-citation-parsers.md` in the notes repo has the two
candidate approaches and why both were deferred past v0.2.8.

### The transcript importer filtered at import ✓ — fixed, and held by property

*Audited and fixed 2026-08-21.* The importer discarded 369 of 796 lines (46.4%)
by handling only `user` and `assistant`, seventeen log-line keys including
`toolUseResult`, `cwd` and `gitBranch`, and 140 whole `user` lines via the
envelope rule. Every one of those was a filtering decision taken silently at
read time.

It is now lossless, and the guarantee is a property rather than a promise:

```
records_to_session(session_to_records(lines)) == lines
```

Exact, on 8 fixture sessions and 4204 lines across 13 line types. Two things
now live in the graph, deliberately:

- **`params["log"]`** on every line node — the line exactly as it was.
- **the nodes and edges** — what compost understood of it, which may improve.

A line type with no reading becomes a `logline`, because *kept* and
*understood* are different claims. An unrecognised message block becomes a
`contentblock` and is **shown**, since the point of storing it is to notice it.
Envelope lines are nodes now — recognising an envelope is about what to call
it, never about whether to keep it — and stay off the page, like empty
`thinking` nodes.

The accepted cost: a message's text is held twice, raw inside `log` and again
as parsed blocks. Raw is the source, parsed is the derivation, which is the
relationship `storage/` already has with the graph.

### Every route must say what it drops — audit the other two, and each new one

The transcript importer filtered for months and nobody could see it, because
nothing ever asked the question. Asking it once is not the fix; asking it of
every route is. **A route is not finished until it states what it discards and
proves the statement.**

`--as=claude-code-transcript` now answers with an exact round-trip. The others
have never been asked:

- **`--as=notes`.** `records_to_ast(ast_to_records(ast)) == ast` covers
  records-versus-AST and says nothing about text-versus-AST. The question is
  what **pandoc's reader** drops between the file and the AST, which is a
  different boundary and an unmeasured one. Frontmatter is the known case
  (`docs/decisions.md`) — `-s` keeps it, we do not pass `-s`. Measure the rest:
  read a corpus document, write it back, diff against the source, and count
  what never survived the *reader*. Anything found is either recorded as a
  known limit with a number or fixed.
- **`--as=pandoc-ast`.** Should be exactly lossless — it does no reading at all
  — but "should be" is what was said about transcripts. Assert it: every
  top-level key of the input JSON is represented, not just `blocks` and `meta`.

**And for every route added after these.** The check belongs beside the route,
in `tests/test_digest.py`, phrased the same way each time: everything the
source said comes back. A route that cannot make that claim ships with the
exception written down and measured, not with silence.

Note the two boundaries are genuinely different and both matter:

| boundary | question | covered by |
|---|---|---|
| bytes → parsed | did the *reader* drop anything? | **nothing, for `notes`** |
| parsed → records | did *we* drop anything? | the round-trip properties |


### Output portability — accepted at *crawl*, with walk and run written down

`docs/decisions.md` has the measurements and the reasoning; this is the
schedule. **Nothing here is scheduled**, and that is the point: the limit was
accepted knowingly, so it must not quietly become an assumption.

**The limit.** Eight node types are compost's own invention and have no pandoc
equivalent, so `views.py` chooses how to represent them — currently as `Div`
attributes and `RawBlock`. Both are format-bound. A transcript reaches djot,
html and the markdown family with its handles, authorship and tool names
intact, and reaches **latex, plain, man, typst, rst, docx and odt as
unattributed prose**. PDF goes through LaTeX, so PDF is prose too.

- **Crawl (today).** Accept it. Every real reader is in the surviving column:
  agents read djot, the human reads HTML, markdown is committed to GitHub. A
  prose-soup PDF is expectation management, not a missing feature — which is
  why the man page says so out loud.
- **Walk.** A per-node-type fallback using *visible text* rather than
  attributes, so any writer carries the meaning. Legal: views are read and
  never re-ingested. Build it when a format is actually wanted.
- **Run.** Give the out-mapping the same modularity the in-mapping already
  has — a node type registering its own rendering beside its reader, instead
  of an `if t == …` chain plus two module-level sets. Do not start here; it is
  architecture for its own sake without a second format to serve.

**If there is capacity for work of this shape, spend it on input instead.**
Getting more *input* formats understood — *What pandoc actually gets us*, above
— returns more than making a transcript survive to LaTeX. Reading many kinds of
document into one addressable graph is the point; emitting many kinds is not.

### `file` and `blob` nodes have no view

Both are uncontained, so they appear in no document tree. Either the session
view grows a "files touched" section assembled from `touches` edges, or
entities get an index of their own — a blob index would also be the natural
place to show "these four documents came from the same bytes".

The two node types are settled and are **not** to be merged: a `file` is a
path a session touched, a `blob` is bytes in `storage/`. The prior art and the
reasoning are in `docs/record-format.md`. When one path is both, a `represents`
edge joins them; nothing mints one yet, and doing so means matching an
`original_name` against a `path`, which is a guess worth designing rather than
writing in passing.

### Provenance is on every edge and on only two node types

**Deferred until the planned work through v0.2.8 is finished**, then decided
deliberately rather than by omission. See `docs/version-decisions.md`.

As of v0.2.4, `created_at` and `tool_version` are top-level on **every edge**,
ingest-time and built alike, and on exactly **two node types** — `alias` and
`unresolved_citation`. Every other node has neither.

| | `created_at` / `tool_version` |
|---|---|
| every edge | yes |
| `alias`, `unresolved_citation` | yes |
| `Para`, `document`, `blob`, every other node | no |

**Two defensible rules are in tension, and the shipped state follows neither
cleanly.**

- *Provenance belongs where nothing else records it.* Records written by
  `compost layer` have no other trace of when they were made; ingested nodes
  are reachable from a `blob` carrying `imported_at` and `route`. Under this
  rule the two node types are right and **ingest-time edges should not have it
  either** — and `docs/version-decisions.md` says those are kept "for uniformity", which
  is the other rule wearing this one's clothes.
- *Uniformity: every record says when and by what it was written.* Simple to
  state, simple to query, nothing to remember. Under this rule **every node
  should carry it too**.

**Why it was not settled in v0.2.4.** The plan's text said `Builder.node()`
should set provenance on every node; the storage measurement published beside
it — `+27.1%` overall, `+78.8%` on edges — was computed with provenance on
edges only. The two contradicted, and the narrow reading is what shipped and
what the published number describes.

**What deciding it costs.** Widening to every node changes every record written
from then on, so a base spans both shapes — which `schema_version` exists to
make survivable, and which is a good first exercise of it. It does **not** move
any `content_hash`: node hashing is `canonical([type, params, content])` and
provenance is top-level, which is the whole reason it was put there. Re-measure
the storage figures either way, because the published ones stop being true.

Note the reverse direction is also open: dropping provenance from ingest-time
edges would shrink the largest category of record in any base.

### `check` does not verify `storage/`

It reads records and stops there, so a blob whose bytes were altered on disk
is not detected — even though `bytes_sha256` is precisely what would detect
it. Storage is meant to be verifiable and currently is only verifiable by
hand. Hashing every source on every `check` is the obvious objection; a
`--deep` flag, or folding it into the `query` work, is the obvious answer.

### Short handles

The measured cost of full uuids is 21.7% of a djot view, and 60–75% on small
structurally dense files. Collision is the trigger to watch: 0.5% at today's
~6,700 blocks, 17% at 40,000, 68% at 100,000, and `check` already rejects a
base where two nodes share a handle.

**This entry used to call the optimisation non-breaking**, because a resolver
already accepted any unambiguous length and had a test. That resolver has been
removed — see `docs/decisions.md`. It resolved prefixes in the graph while the
HTML view emitted the href verbatim, so a short citation was a dead anchor for
anyone clicking it, and uniqueness was recomputed per query, so a prefix could
stop resolving as the base grew with nothing to report it.

So this is **not** a free size win, and it is not a change to start from the
resolver. It needs a design that answers what a view does with an abbreviated
href and what `check` does when one stops resolving, and it should start from
someone actually finding long handles painful rather than from the 21.7%.

Note that shortening what is **stored** is a different question from shortening
what is **typed**, and the second is the one with obvious value. See *Handle
resolution as a separate tool* under Later: expanding a prefix before the
citation is written gets the convenience without putting an abbreviation
anywhere near the base.

### What pandoc actually gets us — a research programme, not a feature

The `pandoc-ast` route exists as of v0.2.2 and is the instrument for this; the
experiment itself has not been run. The north star: **if we push all kinds of
documents through pandoc, how reliable is the graph we get?**

That is not yet a question with an answer, and sharpening it is part of the
work. What is decided is the method, because the value is entirely in the
record-keeping:

- a curated set of documents pandoc claims to read — html, djot, man, LaTeX,
  org, rst, docx — chosen for variety rather than volume
- for each one, the **exact invocation**, recorded next to it, not remembered
- for each one, an **expert review** of where the AST diverged from what the
  document meant: not "did it parse" but "did it parse into the right thing"

These are curated and reviewed, so they cannot be fetched: they belong in
`tests/fixtures/` as a tracked set, alongside the notes that justify them —
one directory per case holding the source, the invocation, and the review.

The output is knowledge, not a feature. It may well conclude that no single
mechanical route can cover this class, which was the going assumption when the
route was built. `route` is recorded on every root node so the question stays
answerable after the fact.

### Subcommands v0.1 had and v0.2 does not

`submit`, `new`, `last`, `artifact`. Both daily-loop gaps are closed: `lookup`
resolves a pasted handle without grepping, and `serve` reads the HTML view
without a file manager. Nothing here is missed yet — `new`, `submit` and `last`
belonged to a submit path that v0.2 replaced, and `artifact` is its own
milestone below.

`serve` runs in the foreground. Detaching it — a `--daemon` flag, or a pid file
with `--stop` and `--status` — is deliberately not built: it is state living
outside the base, and a terminal tab has covered it so far. Build it when
leaving a tab open actually becomes the annoyance.

### Smaller, but named

- **Empty `thinking` nodes** are stored and not rendered. All 491 carry no text
  because Claude Code persists only a signature; other agents do emit text. The
  view will need to show them the day one does.
- **Re-import identity.** A second digest of an unchanged file mints fresh
  guids and produces matching `content_hash` values that sit beside the first
  set, plus a second `blob` with the same `bytes_sha256`. `digest` now says so
  rather than resolving it. Expected, tested, and still the unanswered
  identity question — the duplication is at least visible now, which is a
  precondition for answering it.
- **Immutable notes are a promise nothing enforces.** `--as=notes` is meant
  for the note that is added and never edited, but no mechanism distinguishes
  it from anything else: nodes are immutable in practice because guids are
  minted per import, not because anything refuses a change. Either it stays
  documentation or it becomes a param `check` acts on. Do not let the route
  name imply the second.
- **Citations attach to blocks, not to references.** A `{@}`-era limitation that
  survives the move to links: two citations in one paragraph are two edges from
  the same source node, and nothing distinguishes which reference is which.
- **`tests/corpus/` is fetched, not tracked.** A fresh checkout runs 6 of the
  526 round-trip documents until `./tests/fetch-corpus.sh` runs; the pins are
  in `tests/corpus.txt`. `vendor/pandoc-types` is a separate optional clone
  that no test reads — it is the AST grammar, kept for a human to consult.
- **One pandoc call per text block** on session import — 19s for 7 sessions.
  Batching is available if it ever matters.

### Three pandoc defects, recorded and not worked around

They live in pandoc's *writer*, downstream of an AST-to-AST property, so they
sit outside the boundary the tests check. Repairing them would pull them inside
it and break the round-trip by construction.

- a code block inside a **tight** list item is destroyed; a loose list survives
- `<!-- -->` injected between adjacent lists re-reads as a `RawBlock`
- inline code adjacent to raw inline HTML is merged into it

## Next — inherited from v0.1, mostly superseded

- [ ] **Are the root markdown files views, and should they be tracked?** If
      `artifacts/*.dj` is the source and the `.md` is generated, then
      `README.md` is a view and views are not tracked — but an untracked README
      is a strange thing for a repository, and GitHub renders the `.md`. Worth
      a conversation rather than a decision. One measured input: `graph.dj`
      through pandoc to markdown and back keeps only **79 of 99** block hashes,
      so "regenerate the markdown whenever we need it" is fine for reading and
      is *not* free for republishing — 20 blocks would take new handles

- [ ] **Decide the id scheme before node types land.** Handles are
      `secrets.token_hex(4)` — random, never derived from content, so identity
      is recorded only in the `.dj`. Random ids carry birthday risk (14% chance
      of a collision per render at 10x, certain at 100x) and cost more
      characters than they need to. A base36 counter over a single ingestion
      queue removes collisions outright and needs no fixed width: 3 characters
      today, 4 at 100x. Open: one check character or two, since a dense id
      space turns a mistyped handle from a dangling reference into a silent
      citation of the wrong block. Canonization-time, so it is one-way
- [ ] **Docs are still published twice** — `README.md` and `artifacts/readme.dj`
      hold the same words, and only `kg artifact` keeps them in step. The
      obvious end state is that the `.dj` is the source and any `.md` is
      generated for GitHub, but that inverts the pipeline and was not worth
      doing in a hurry. Until then: **republish after editing**
- [ ] **Em dashes become `---` on disk.** Pandoc's djot writer applies smart
      punctuation and `-t djot-smart` is rejected, so an em dash the author
      typed is stored as three hyphens and the README's title reads "kg ---
      conversations". A restore is possible because pandoc *escapes* a literal
      `--` as `\--` while writing a converted dash unescaped, so the two are
      distinguishable — but a naive substitution would also rewrite code
      blocks, so it needs fence tracking. Canonization-time, so it changes
      handles for any block containing one
- [ ] *Superseded by v0.1.2 above, and kept because it is cited.* The entry
      above is wrong on every count: the `.dj` is correct, `---` is djot's
      spelling of an em dash, the round trip is lossless, nothing needs fence
      tracking, and it is render-time rather than canonization-time. The damage
      is in `inline_reconstruct.py`, which drops the character entirely
- [ ] **Reply affordance in the HTML** — a button that puts you in a draft for
      the block you clicked. The handle is already copied; the missing half is
      not having to switch to a terminal
- [ ] **Open todos view** — "what was I in the middle of". Block type is already
      in `blocks.json`; render-time, so it works retroactively
- [ ] **Backlinks are per-note, not per-block** — a target citing eleven blocks
      shows the same link eleven times with no indication of which block each
      points at. Noise at exactly the moment it should be useful
- [ ] `pytest` wiring and one runner for all five suites; no CI yet
- [ ] Persistent djot worker — `npx` costs ~1 s per spawn and `kg render` parses
      every file twice. One-file-per-conversation keeps this tolerable, but it
      dominates render time
- [ ] Remove `src/ingest/block_schema.py` (legacy; canonize does its own)
- [ ] Restore a copy-confirmation flash outside the repaint cycle
- [ ] Decide whether `+++` should be the *default* on headings, with a
      modifier for the single block

## Milestone: artifact generation

The next release after v0.1.1. Previously labelled "v1", which suggested a
maturity nothing here has yet.

The point where an LLM writes rather than converses. Nothing below is
deterministic.

- [ ] Explicit generation: hand `blocks.json` to an agent, take an artifact
      back. No embeddings — a project corpus fits in context
- [ ] **README and TODO as generated artifacts**, in djot, read from the served
      pages. The bootstrap has to sit *outside* the base, since a guide living
      inside it is only findable after you know the base exists
- [ ] Record lineage on every generated block (`DERIVED_FROM` → source block)
- [ ] **Lineage validation** — a block that cites nothing is invalid. Open:
      reject at write time, or flag visibly at render time (§13 Q3b)
- [ ] **Id-preserving regeneration** — unchanged blocks must keep their ids or
      every note referring to them is orphaned. This is the delta algorithm in
      `archive/architecture/delta_ingestion_and_block_versioning.md`
- [ ] Render agent-written general knowledge differently from note-grounded
      blocks; they carry different trust
- [ ] Curated index pages (agent-written entry points, distinct from views)
- [ ] Cost control: which model, and what stops a large note cascading

## Later — agreed in principle, not scheduled

Previously labelled "v2+".

- [ ] **Semantic linking** (§13 Q1) — which page a note affects beyond the
      blocks it cites. Needs embeddings or LLM reading; its own initiative.
      Keep inferred edges in a distinct type from reference/lineage edges
- [ ] **Context assembly** — "everything about topic T", by walking the wiki
      hierarchy and pruning. Pruning strategy undesigned
- [ ] Import foreign markdown: chat exports (`.md` from a plugin, `.json` from
      captured API traffic). ~10–20 conversations for one publication topic.
      Needs file-level provenance — a different tier from hand-written notes
- [ ] Todo state store — flipping a checkbox must not regenerate the wiki.
      Note that a todo written in an immutable note cannot be marked done
      there; the state needs a mutable home
- [ ] "UI notes" — UI actions submitting notes on your behalf, as an event log
- [ ] Archiving source content (page, video, image), not just the URL
- [ ] Browser extension for capture
- [ ] nvim plugin — tag pickers, metadata. Premature until the plain workflow
      has been run for a while
- [ ] Sources view per topic — ships with context assembly
- [ ] Mobile / remote serving
- [ ] Tags — may never be needed; hierarchy plus agent-written index pages may
      cover it

### Handle resolution as a separate tool, not a feature of this one

The idea is good and is being kept. What was removed in v0.2.1 was one *place*
to put it, not the idea itself: typing a few characters instead of 36 and
getting the block you meant is worth having.

The thing to notice about the failure is where the resolution happened. A
resolver inside `compost` meant abbreviated handles reached stored text and
rendered views, and both inherited the ambiguity — an abbreviated href is a
dead anchor to anyone clicking it, and a prefix that stops being unique as the
base grows has no moment at which anyone is told. **Resolving at the keyboard
inverts all of that.** A separate tool that expands a prefix to a full guid
*before* the citation is written leaves the base entirely canonical: the view
gets a whole guid, `check` gets a whole guid, and a collision surfaces
immediately to a person who can simply type more characters, instead of
silently years later to nobody.

So the shape wanted is a small independent thing — `lookup`-adjacent, a shell
function, an nvim mapping, a separate binary — that reads a base and prints a
guid. Something a person or an editor calls; nothing the format knows about.

It is not scheduled, because prefixes are only the easiest case of a general
problem: a human-friendly name standing in for a canonical id. Aliases for
documents and sessions want the same machinery, and a frequently cited block
deserves a name rather than a shorter number. Designing it properly means
answering things that have not been thought through — where aliases live, given
that a base is immutable and an alias is by nature mutable and renameable;
whether they are records or a side table; who resolves them and at what moment;
what happens to an alias whose target is re-imported under a new guid; and what
the tool does with an ambiguous one. Those answers should come from an alias
system designed on purpose, not be back-derived from a prefix matcher.

---

## Dangling references

*Case 1 and case 3 are now reported by `kg check` (v0.1.1).* The rest stands.

Found by submitting this repo's own docs into a knowledge base: `kg render`
reported *"1 referenced"* for the example reference in `README.md`, whose
target uuid exists in no note. The backlink index happily created an entry for
a block that was never submitted. Nothing warned, nothing rendered, nothing
broke — the reference simply pointed nowhere, silently.

**Why it matters.** Notes are immutable, so a bad reference can never be
corrected in place; it stays in the corpus forever. Without detection you only
discover a typo by going to look for one, and the count can only grow.

### The four ways a reference can dangle

1. **Target never existed** — a typo, or a reference pasted from somewhere
   else. The uuid appears nowhere in the corpus. *Possible today.*
2. **Hash mismatch** — the uuid resolves but the content hash does not. Cannot
   happen while every block lives in an immutable note. *Becomes real in v1,
   when wiki pages are mutable.*
3. **Target file removed** — notes are immutable but a file can still be
   deleted from the repo. *Possible today.*
4. **Regeneration orphaned it** — a wiki page was rewritten and unchanged
   blocks were not given their old ids back. *v1; prevented by the
   id-preserving regeneration item above, and the reason it is not optional.*

### Options

- **`kg check`** — scan every note's references and report each dangling one
  with its kind, source note, and target. Render-time, so it works
  retroactively on the whole corpus. Report-only by default; an exit code for
  scripting. This is the cheap first move.
- **Show them while reading** — style dangling references distinctly in the
  HTML. Better than a separate command for the common case, because you notice
  without having to think to look. Both are worth having; they catch different
  moments.
- **Warn at submit** — check a note's references as it is canonized and print a
  warning. Must *not* block: notes are immutable, and refusing a submission
  over a typo would lose the writing. Warning only.
- **Resolve case 2 from history (v1)** — a hash that no longer matches the
  current block is not an error, it is a reference to an *earlier version*.
  Resolve it from git rather than reporting it broken. This is the annotation
  durability guarantee in
  `archive/architecture/delta_ingestion_and_block_versioning.md` §4.6, and the reason
  references are pinned in the first place.

Case 2 is the one to keep in mind: once the wiki is mutable, the *majority* of
"dangling" references will be perfectly good references to superseded content.
A checker that cannot tell the difference will be noise, and noise gets muted.

---

## Open questions

Carried from the archived v0.1 spec.

- [ ] **Q1** How does an agent know which wiki page a note affects?
      *Deferred as its own initiative — see v2+ semantic linking.*
- [ ] **Q2** What is the unit of regeneration — one page, a page and its index,
      a transitive neighbourhood? Interacts with Q1
- [ ] **Q3b** Lineage: reject at write, or flag at render?
- [x] **Q9** Where do agent replies live? *Resolved 2026-08-06: in conversations,
      which either party writes. The boundary moved from authorship to
      mutability.*
- [x] **Q10** Are chat logs citable sources? *Resolved 2026-08-06: yes,
      deliberately. Decided against the recommendation; reversible at render
      time because authorship is recorded, so no migration if it goes wrong.*
- [ ] **Q4** Is the paragraph the right block unit? Agreed as default, but
      prose sometimes packs several thoughts into one
- [ ] **Q5** Which model generates the wiki, and what caps the cost?
- [ ] **Q7** Link capture detail — assumed a source is a line inside a note,
      promotable to its own page
- [ ] **Q8** Where is this design over-engineered? *(never answered)*
- [x] **Q3** Reference syntax — resolved: `{#uuid:hash}`, always pinned
- [x] **Q6** Directory naming — resolved: `raw/`, `notes/`, `site/`

---

## Before artifact generation: use it for a week

Write real notes, react to them, see whether the loop holds. Everything after
this point is expensive to change and cheap to postpone, and the corpus you
build now is what tells us whether generation should work the way we assumed.

## Carried in from the roadmap

**Moved here on 2026-12-11, unedited.** `docs/version-decisions.md` was 4,226
lines of which 80% was the record of shipped versions, so these two
forward-looking sections were buried in a file that reads as history.
They are plans, and this is where plans live. Each keeps its original
heading, one level down.

### Open questions carried forward

- **Backlink placement in the HTML view** — per block or per document. Moved
  out of v0.2.5 to after v0.2.8; the question is unchanged, only unscheduled.
- ~~**The route name for the envelope.**~~ Settled 2026-08-26:
  **`claude-code-response`**, parallel to `claude-code-transcript` — same
  producer, different output mode.
- ~~**The conversation edge type name.**~~ Settled 2026-08-26. `includes` is
  **not** used: it implied a container, and a container of roots fails `check`.
  Two edges instead, **`responds_to`** and **`next`**, neither of which `check`
  counts as parenthood.
- **`params["uuid"]` on the response envelope** — the envelope's own identifier
  sits beside the record's `guid`, one word for two things. Rename on import and
  the route stops being a faithful copy; leave it and something reads the wrong
  one eventually.
- **How `represents` and `duplicates` relate to `alias`** — three ways of saying
  two records are about one thing.

**Nothing in this document is now waiting on a measurement.** That is deliberate:
three separate claims here had already been wrong because they were argued from
constructed samples rather than measured against real material — the djot reader's
treatment of handles, the citation match's recall, and the storage cost. Each was
labelled *Verified* or *Measured*, and the label is what stopped anyone looking
again. Every remaining number was taken from a real base or a real corpus.

*Closed by measuring the v0.1 corpus:* the `.dj` files' shape, the ingest route,
the handle-collision check (6,601 distinct, zero duplicates), and the assignment
rule, which turned out not to be needed at all.

*Closed by spiking graphviz and duckdb:* the SVG `id` question — it survives, and
hyphens are escaped in the bytes; `dot`'s usable ceiling — between 250 and 500
nodes, so `sfdp` is the default and not an option; the `read_json` shape — no
schema needed, `MAP` not `STRUCT`, and `columns=` unnecessary; and the SQL-versus
-`load()` dedup divergence, constructed and confirmed at 5,051 against 5,082.

### Beyond this window

- **HTML backlinks.** v0.1 had *Referenced by* and v0.2 lost it. Scheduled into
  v0.2.5 and moved out again, because nothing depends on them and they are a
  view feature in a naming release. Three things are already settled and can be
  picked straight back up:
  - **Open design question:** per block, or once per document. Per block is what
    the citation means; per document is what fits the page.
  - The view must distinguish an exact citation from a recovered one, which is
    why `Graph.linked` keeps `by` — shipped in v0.2.4 and now carrying a second
    scheme's edges as of v0.2.5.
  - **Dedup in the view**, by `(source, destination, by)`. Two builds of the
    citation layer put every citer in the base twice, and a page listing one
    citer twice is noise. Deduping in a view breaks no rule — views are derived,
    disposable and never re-ingested — and it touches no records, so the
    accumulation the dedup design needs to study stays intact underneath.
- **A dedup design**, written from the accumulation patterns v0.2.8 makes visible.
  Aliases are one mechanism it can use: collapse two nodes by giving the survivor
  the loser's name, so no citing text ever has to change.
- **A `duplicates` layer** between transcript turn text and conversation round
  records. Hash equality will not find these — the same prose sits bare in one and
  wrapped in notification envelopes in the other.
- **Filters for the graph view**, argued from a real hairball rather than in
  advance.
- **Promises and placeholders for async multi-agent work.** The
  `unresolved_citation` node is the first instance of "something will be here";
  the general form needs a real async use case to design against.

## Folded in from the `TODO-*.md` files

**2026-12-11.** Ten files at the repository root became the ten sections
below, unedited apart from heading depth. They were eleven files and 1,556
lines of planning material that nothing indexed, and nine of them were
referenced from elsewhere — one from eight different files — so the sprawl was
load-bearing as well as untidy.

**The old names are gone on purpose.** `TODO-` in a filename is *status*, and
status in a name means renaming on every status change, which breaks every
reference that ever pointed at it — the same reason `graph/` filenames carry
no meaning and storage names are minted guids. Each section is named for its
**subject** instead. `docs/retired.md` maps every old filename to its section,
so a reference written before today still resolves.

## Every AI call, audited

*Was `TODO.md`, "Every AI call, audited", folded in 2026-12-11. Originally titled "TODO — every AI call in this project, audited".*

**Written 2026-09-11, at the human's request, before v0.3.0 adds the first
deliberate one.** Their standing position: LLM API calls were declined on more
than one occasion, and an unplanned one added for convenience is exactly the
kind of thing that stops this tool being minimal. This file is the audit so
that the v0.3.0 call is *the first*, by decision rather than by accident, and
so the rest can be deleted or kept on purpose.

---

### The headline: `src/` makes no AI calls at all

**Every `subprocess.run` in `src/` is pandoc or graphviz. There are four, and
that is the complete list:**

| file | call |
|---|---|
| `src/markdown.py:56` | pandoc, the reader |
| `src/views.py:347` | pandoc, the writer |
| `src/draw.py:163` | graphviz `-V` |
| `src/draw.py:228` | graphviz `-Tsvg` |

No network call, no API key, no model name, nowhere in the tool. **The ten
subcommands cannot reach an LLM.** `compost digest`, `check`, `layer`,
`render`, `lookup`, `serve`, `draw`, `ls`, `init` and `version` are all pandoc,
graphviz and the standard library.

### The three places AI appears anyway

#### 1. `tools/loop.py` — a real `claude --print` call

```python
r = subprocess.run(["claude", "--print", "--output-format", "json"], ...)   # :107
```

**What it is.** One round of the `nvim → compost → claude → compost` loop,
turned into an importable function. Its own docstring is explicit that it is
*"Not a subcommand and will not become one"*.

**How exposed it is.** `run_round(st, note_text, ask=_ask_claude, …)` takes the
call as an **injectable parameter**, and `tests/test_loop.py` supplies a canned
envelope instead — *"digesting a round should not cost an API call every run"*.
So the suites never call it, and a caller can substitute anything.

**Status: not part of `compost`.** It is in `tools/`, which
`pyproject.toml` deliberately excludes from the package — *"tools/ stays out of
this list on purpose; it is dev material, reachable from a checkout, and never
shipped"*. It cannot be invoked through the CLI: `loop` is not in `src/cli.py`.

**Decision needed:** keep as dev material, or delete. It is the closest thing
to a precedent for the v0.3.0 seam and the injectable shape is worth copying —
but it hardcodes `claude`, which is precisely what v0.3.0 must not do.

#### 2. `tests/clean-room.sh` — asks a fresh Claude what it can work out

```bash
step "a fresh Claude, given only CLAUDE.md"                  # :221
if ! command -v claude >/dev/null; then …                    # :223
```

**What it is.** The gate's last step gives a clean clone to a fresh Claude with
only `CLAUDE.md` and checks whether the document alone explains how to fetch
the corpus and read the tier line. Its comment: *"the one failure this script
cannot otherwise catch"* — documentation drift that every local reader is
immune to because they already know.

**How exposed it is.** Opt-in behind `--with-agent`, skipped when `claude` is
not on PATH, and it **tests the documentation, not the tool**. It writes
nothing into any base.

**Status: a test of prose, not a feature.** Recommend keeping, and it is worth
noting it is the only AI call in the project with a stated reason nothing else
can serve.

#### 3. `src/routes.py` — `claude-code-response` **reads** output, never calls

`grep subprocess src/routes.py` finds **one comment and no call.** The route
ingests a `{responds_to, follows?, envelope}` wrapper around what `claude
--print --output-format json` produced *somewhere else*, by someone else, into
a file. That is ingestion of an artifact, the same as digesting a transcript.

**Status: not an AI call.** It parses bytes. Listed here only because grepping
for "claude" finds it and a future audit should not have to re-derive that.

### What this means for v0.3.0

**The claim "this is the first LLM API call in compost" is true**, and now
checkable: `src/` contains none, and the two that exist are a dev script
outside the package and a documentation test. Nothing in the shipped tool has
ever called a model.

So v0.3.0 is genuinely the first, and the constraints the human set apply
cleanly:

- **Not Claude Code.** A layer that only builds inside Claude Code means the
  base can only be built by someone with Claude Code, and the result cannot be
  reproduced or audited later. `tools/loop.py`'s hardcoded `claude` is the
  anti-pattern, in the repo, to point at.
- **One seam**, the way `src/markdown.py` is the one pandoc seam and `READER`
  is defined exactly once. A test should assert the model name and endpoint are
  defined once, the same way `test_extras` greps for `READER`.
- **The suites must never make a network call.** `tools/loop.py`'s injectable
  `ask=` is the shape that already works here.
- **No API key in the graph, in `storage/`, or in git.**

### The deeper reason this matters, beyond minimalism

**An LLM judgement is the first input to this graph that cannot be recomputed
from bytes.** Everything until now is deterministic: the round-trip is an
acceptance test *because* `records_to_ast(ast_to_records(ast))` can be re-run
and compared. Run a classifier twice and it may produce different edges.

That is the third instance of one shape this project keeps meeting — a fact the
records cannot recompute — after the missing semantic clock
(`TODO.md`, "The clock") and `design-naming.md`'s `scheme`. The answer that worked
both times applies again: **if it cannot be recomputed, the record must carry
enough to explain it.** Model id, prompt version, the concept-map revision it
ran against, and the run itself as a node.

That is not bureaucracy — it is what makes *aerating the compost* possible:
open it, read it, point at the exact place, ask for a fix.

## Citations in tool output

*Was `TODO.md`, "Citations in tool output", folded in 2026-12-11. Originally titled "TODO — do we parse tool output for citations?".*

**Not scheduled. A decision, not a task.** Measured 2026-09-08 against the real
base. Nothing here is urgent while the base is small; it gets worse every week.

---

### The situation

The human writes their replies in nvim. Often they do not paste the reply into
the conversation — they save it to a file and give the agent the filename. The
agent reads it with `Read`, and the file's text comes back as a `tool_result`.

`src/session.py` keeps tool output **verbatim and unparsed**, on purpose: it is
terminal text, not prose, and parsing it invents structure that was never there
— 60 real tool outputs produce a `Header`, a `BulletList` and a `Div`, and a
table of numbers splits into three blocks on indentation alone.

`compost layer citation` reads **`Link` nodes**. `CLAUDE.md`: *"Never scan raw
file text for citations. A citation is a `Link` node, and reading the parsed
content is what makes 'handles inside code blocks are not citations' true by
construction."* That rule was violated three times under the old text-based
syntax and cost something every time.

So a citation that arrives as tool output is never parsed, never becomes a
`Link`, and is invisible to the citation layer. **Both rules are right and the
result is wrong.**

### What it costs, measured

Across the whole base, 35 distinct citations exist and **one** of them is a
parsed `Link`:

| where the citation actually arrives | distinct guids |
|---|---|
| `tool_result` on an **envelope** turn — an agent read the file | **33** |
| `text` on a **human** turn — pasted directly | **1** |
| `tool_use` input (`Bash`, `Write`) | 2 |

`cites` edges in the base: **206, every one of them from the v0.1 `kg-8hex`
migration.** Not one edge from a citation the human wrote.

### The answer that looks right and is not

*"Digest the notes file with `--as=notes` and the citations become real
`Link`s."* No: **those citations are about the conversation, not about the
note.** The file is a workflow prop standing in for a turn — it exists only
because the helper that pipes a rendered answer back into the conversation has
not been written. Digesting it as a document would attach every citation to the
wrong thing and record a relationship that never existed.

Worth stating because it was proposed and it is plausible.

### The decision

**Do we parse some of a transcript's verbatim text for citations, and if so
which parts?** Candidates, narrowest first:

1. `tool_result` from a **`Read` of a markdown file** — the exact shape the
   human's workflow produces.
2. Any `tool_result` whose content parses as markdown.
3. `tool_use` **input** as well — `Write` and `Bash` heredocs carry citations
   too, measured at 2.
4. Everything verbatim in a transcript.

#### For

- **It is where the citations are.** 33 of 35. Any answer that does not reach
  tool output recovers almost nothing.
- **The information is already stored.** Nothing needs re-ingesting; this is a
  layer over records that exist. It can be built, run, and deleted, and
  rerunning it is free.
- **It need not touch the importer.** A *layer* can parse what a view would
  parse, mint `cites` edges, and leave the `tooloutput` node exactly as it is.
  That keeps *digest everything, filter at query time* intact — the parsing is
  a query-time decision, which is the side of the line this project already
  says is free and reversible.

#### Against

- **It reintroduces text scanning.** The rule exists because handles inside
  code fences became citations three times. Tool output is *full* of code
  fences — it is mostly `cat`, `grep` and diff output.
- **A citation quoted is not a citation made.** An agent that `cat`s a file
  containing citations would mint edges asserting *the agent* cited them. The
  same text can appear in a diff, a backup, a `grep -n` hit, and a heredoc that
  writes it somewhere else — potentially four edges for one act of citing.
- **Attribution is already known to be subtle here.** A `user` line carrying
  only a tool result is an *envelope*, not a person. All 33 arrive on envelope
  turns, so the naive reading attributes the human's citation to the harness.

#### Risks

- **Duplicates that accumulate.** Principle 10 says duplicates accumulate on
  purpose and nothing is deduplicated. A layer that mints an edge per textual
  occurrence would multiply one citation into many, and there is no inverse
  except deleting the file the run wrote.
- **Silent wrongness.** A wrong `cites` edge looks exactly like a right one.
  `check` cannot tell them apart; it verifies structure, not intent.

### The alternative that removes the question

**Build the turn-piping helper.** If the human's reply reaches the conversation
as a real turn — the thing `docs/version-decisions.md`'s conversation loop already
describes — the citation is parsed as prose, becomes a `Link`, and every rule
stays as it is. That is the *cause*; parsing tool output is treating the
symptom.

It is also not built, and the workaround has been running for months.

### What would decide it

- Count, in the base, how many of the 61 `tool_result` occurrences are the
  human's own answer versus a quote, a diff, or a re-read of the same file. If
  most are duplicates of one act, option 1 is worth little and the helper is the
  answer.
- Ask whether an edge minted from tool output should carry a different `by`
  value — `--by=tool-output-scan` rather than `uuid-link` — so the weaker
  provenance is visible in the record rather than assumed away.
- Decide whether this is a **layer** (rebuildable, deletable, no importer
  change) or an **importer** change. The first is reversible and the second is
  not; there is no reason yet for the second.

## The code review after v0.3.0

*Was `TODO.md`, "The code review after v0.3.0", folded in 2026-12-11. Originally titled "TODO — a code review, after v0.3.0".*

**Not scheduled inside the current window.** After v0.3.0 ships, run one or more
Opus agents over this codebase looking for weaknesses of the kind recorded
below. This file is the **blueprint**: not a list of bugs, but a worked example
of the *class* of mistake to hunt for.

---

### The incident this exists to generalise

**Found 2026-09-03.** `docs/record-grammar.md` — a **markdown document** — is the
source of truth for what a valid record is. `tests/test_grammar.py` discovers
that grammar by **scraping prose with regexes**:

```python
body = text.split("## 3. Node types", 1)[1].split("\n## 4.", 1)[0]
for line in body.splitlines():
    if not line.startswith("|"): continue
    ...re.findall(r"`([^`]+)`", cells[1])
```

It splits on a **literal heading string**, parses **markdown table pipes**, and
extracts field names from **backtick spans**.

#### Why it is bad

**The records are JSON.** There is a standard, mature way to define and validate
a JSON document's shape, and this invented a worse one — a hand-rolled parser
over a prose format that was never designed to be parsed. *This would earn an F
in a first software-engineering course, and it shipped here because each step
looked reasonable on its own.*

**It fails silently, in the most dangerous direction.** Rename `## 3. Node
types` and the test does not error — it finds fewer types and quietly asserts
less. A test that weakens without failing is worse than no test, because the
board stays green.

**It was about to be broken by unrelated work.** The v0.2.11 docs revamp
restructures `docs/`. Renaming that heading is exactly what a revamp does.

**The gap was invisible from both ends.** The document looked authoritative
because a test checked it. The test looked rigorous because it checked a
document. Neither was wrong on its own.

#### Why it survived so long

Because the *other* half was genuinely good. The suite checks coverage **in both
directions** — the grammar may not name a type the base never produces, and the
base may not produce one the grammar does not name. That is a real and unusual
property, and it made the whole suite look sound. **A strong idea can carry a
weak implementation past review.**

#### The fix, scheduled as v0.2.12

A JSON Schema becomes the source of truth for record shape; `check()` keeps the
graph-level invariants no schema can express; the coverage tests survive and
read structured data instead of scraping tables; the prose keeps the reasons.

---

### The blueprint: what to hunt for

Each of these is generalised from the incident above.

1. **Where is a standard solved problem solved by hand?** Parsing, validating,
   serialising, diffing, hashing, sorting. Ask of every hand-rolled parser: what
   is the format, and does it have a standard tool?

2. **Which tests can weaken without failing?** Anything that discovers what to
   assert by searching, globbing, splitting on a literal, or matching a regex
   over content it does not own. A test whose assertion count is derived from
   data can quietly assert nothing. **Ask every test: what makes it fail if it
   stops testing anything?**

   **Confirmed twice, in consecutive releases — this is a pattern, not an
   accident.** Two suites hardcoded their own denominator:

   | suite | said | actually ran | found |
   |---|---|---|---|
   | `tests/test_manpage.py` | `total = 6` | 6, then 8 after two were added | v0.2.11 |
   | `tests/test_grammar.py` | `total = 7` | **8** | v0.2.12 |

   The second was already wrong when it was found: eight checks ran and the
   board reported seven. **A hardcoded denominator cannot notice a check being
   skipped, deleted, or never reached** — it reports the number the author
   believed, forever. `test_grammar`'s was wrong for at least one release and
   nothing said so, because the only thing that would say so is the number
   itself.

   **A third instance, found 2026-09-07 and outside the suites entirely.**
   `CLAUDE.md` said *"twenty-one suites"* while `tests/run.sh` ran twenty-two;
   v0.2.13 added `test_mapping_totality.py` and the sentence describing the
   board did not move. The clean-room gate reads that very line — it asserts
   `CLAUDE.md` still names the runner — and printed the wrong number in its own
   passing output without noticing, because it checks that the command is named
   and never that the count is right. So the pattern is not confined to test
   summaries: **any number in prose that describes something countable in the
   repository is the same defect**, and the gate quoting it is not the same as
   the gate checking it.

   Both suites now compute from the checks that actually ran. **Grep every suite
   for a literal total, a hardcoded count in a summary line, or an assertion
   count written as a number rather than derived — then grep the prose for
   counts of files, suites, subcommands, invariants and principles.** Then ask the harder version: which
   suites *silently skip* under some condition — a missing corpus, an absent
   binary, an import guard — and does the board say so?

2b. **Which checks silently test something other than what they name?**
   *Found 2026-09-08.* `tests/clean-room.sh` starts `compost serve`, sleeps 2,
   and curls `127.0.0.1:7373`. If anything is already on that port — a
   week-old `compost serve` the human forgot, in the instance that found this —
   the gate's own server never binds, and the curl tests **the squatter**. It
   reported `FAIL serve answers` for a release that had not touched `serve`,
   while `responses are not cacheable` passed against the same stranger.

   This is item 2's shape at the level of a *harness* rather than a count: the
   check ran, produced a verdict, and the verdict was about the wrong thing.
   Ask of every check that reaches outside the process — a port, a temp dir, a
   PATH lookup, an env var — **what happens when it is already occupied?**
   Failing loudly with "port 7373 is in use" is the cheap fix; binding to an
   ephemeral port is the real one.

3. **Which documents are load-bearing for code?** A prose file a program parses
   is a schema without a schema's guarantees. Find every `open(...md)` and every
   split on a heading.

4. **Where is a good idea protecting a bad implementation?** The two-direction
   coverage check hid the scraping for months. Look for genuinely clever
   properties and check the machinery underneath them separately.

5. **Which invariants are enforced by attention rather than by a program?**
   `docs/compost.md` lists fifteen principles and twelve invariants — only the
   twelve are checked. For each of the fifteen, ask whether it *could* be
   checked cheaply, and why it is not. (The count in this very item was stale
   for two releases, which is item 2 again.)

6. **What is asserted by a comment?** Claims in docstrings and comments that no
   test holds. Several have already been found false: `views.py` claiming
   handles were 8 characters, `CLAUDE.md` claiming the repo has no `.compost/`,
   the roadmap claiming human turns had a coloured border when the selector
   matched nothing.

7. **Which numbers in documentation were measured, and when?** This project
   labels measurements. Re-run them. The `version-decisions.md` note that three claims
   *"had already been wrong because they were argued from constructed samples"*
   is the standing warning.

8. **Where does a silent failure look like a success?** A dead CSS selector, a
   grep that matches a comment, a `--sort` that is lexical when it should be
   version-ordered, an empty result treated as a clean result.

### How to run it

Independent agents that know nothing of each other's findings, so agreement
between them means something. Triage into three buckets: **fix now**, **record
as a known cost**, **wrong, and here is why**. The third bucket matters most —
a review that is never wrong was not looking hard enough.

### When this is done

Delete this file, or replace it with what the review found.

## Equality layers

*Was `TODO.md`, "Equality layers", folded in 2026-12-11. Originally titled "TODO — equality layers: which sameness, and for whom".*

**Not scheduled. Input for v0.3.0 and after.** `record_hash` and
`record_subtree_hash` answer *is this the same record*. They deliberately do not
answer *is this the same thing I mean*. This file is the catalogue of the second
question — where the record hash is too selective, by how much, and what a layer
that fixes it would have to ignore.

Nothing here is a decision. It is the material for designing a layer builder.

**As of 2026-09-06 the design that reads this file is `docs/design-naming.md`**,
and it settles §4's emit question and three of §5's five. Where the two disagree
about a measurement, that document is later and measured on two bases rather than
one — §3.2 and §3.6 below are annotated with what it found.

**A `§` here is this file. A `DN:§` is `docs/design-naming.md`**, which numbers
its own §3, §4 and §5 on the same subject, so an untagged number would be
ambiguous rather than merely terse.

---

### 1. The picture, and it is a physics picture

A node is a particle and its params are its **observables**. Two particles are
the same when every observable you chose to measure agrees; distinguishability
is not a property of the particles alone but of the measurement.

That framing is exact enough to be useful, and it carries three things over:

**Species first.** A `Header` and a `Para` are never the same, however their
params compare, the way an electron and a muon are never the same however you
measure them. `type` is in every hash for that reason.

**Intrinsic and extrinsic.** Physics distinguishes what a particle *is* — mass,
charge, spin — from where it happens to be. Our params mix both, and every
design mistake in this project's hashing has been an extrinsic quantity smuggled
into an intrinsic hash:

| smuggled | extrinsic to | cost, measured |
|---|---|---|
| `lines` on `session` | the tree, not the conversation | alignment prefix 0 of 2,306 |
| `attr[0]` on `Header` | position among siblings (`notes-1`, `notes-2`) | 6 of 1,546 headings |
| `signature` on `thinking` | the generation event, not the text | 491 blocks, 1 distinct text |
| `tool_use_id` | the join, not the command | 900 blocks, 897 distinct commands |

**The guid is a label, and labels are classical.** In physics, attaching a name
to each of N identical particles is what Maxwell–Boltzmann statistics does, and
for genuinely identical particles it is *wrong* — it overcounts microstates by
N!. Bose–Einstein and Fermi–Dirac get it right by refusing the labels.

compost is deliberately classical. Every node keeps its label, always. That is
not a claim that the nodes are distinguishable in any deeper sense — it is a
refusal to decide at storage time. **Because the labels are never discarded, any
statistics can be computed later; if we had merged at write time, no statistics
could be recovered.** That is the same argument as *filter at query time, never
at import*, arriving from another direction.

### 2. You were right: only false negatives — and here is why

The guess was *"since we have a guid we can only have false negatives."* True,
but the guid is not the reason. Two other things are.

**Total mapping is what buys it.** If the mapping drops nothing, then two
records being equal implies their source objects were equal. So for any notion
of sameness *coarser* than byte-identity of the source — every notion anyone
actually wants — record equality implies true equality. The hash can fail to
notice a sameness; it can never invent one.

Note what that means historically: before totality, this was **false**. The 491
empty `thinking` nodes had equal records and *unequal* sources, because
`signature` was discarded. That was a real false positive, sitting in the base
for four minor versions.

**The fold is what makes it true for containers.** A `BulletList` has no params:
its whole substance is its children, which live in other nodes. So
`record_hash` alone does *not* determine a container's source object — all 417
`BulletList`s in the corpus share one hash. `record_subtree_hash` does, because
it folds the children in. The precise statement is:

> Given total mapping, **`record_subtree_hash` equality implies the source
> subtrees were identical.** Hence, for any coarser notion of sameness, the fold
> yields false negatives only.

That is the third independent reason the fold ships in v0.2.13, and the
strongest one.

**And every false negative is recoverable**, because the records are immutable
and the labels are kept. A layer that got it wrong is re-run; nothing was lost.
This is the asymmetry the whole design leans on: a merge is irreversible, a
split is not.

### 3. The catalogue

Each case: what is over-selective, the measurement, and who wants it coarsened.

#### 3.1 The generation nonce — `thinking.signature`
491 blocks, 491 distinct signatures, **1 distinct text** (all empty). A layer
ignoring `signature` collapses them to one class. Wanted by: *"show me the
distinct reasoning in this base"*. Not wanted by: anything that cites, because
each marker sits at a different point in a different conversation.

#### 3.2 The join key — `tool_use_id` on `toolcall` and `tooloutput`
900 calls → **897 distinct commands (3 repeat groups)**. 900 results → **808
distinct outputs (42 repeat groups)**. Ignoring the id and, for the call,
keeping `{name, input}`, answers *"how many times have I run this exact
command"* and *"which commands always produce the same output"*. This is the
most obviously useful layer in the catalogue and the cheapest to build.

**Right conclusion, wrong denominator — and the correction is large.** Those
counts are the *corpus*, where the layer merges **0.7%** of `toolcall` nodes. On
a lived-in base of 42,072 nodes it merges **85.3%**, 2,370 calls into 1,288
classes, largest class 11; `tooloutput` goes from 14.9% to 86.6%. A command
vocabulary is small and fixed, so repetition grows with how much history a base
holds and barely shows in seven transcripts. **The corpus is a sample of
documents, not a sample of a working life**, and every merge rate in this file is
a lower bound because of it. DN:§4.1.

#### 3.3 The positional identifier — `Header.attr[0]`
Pandoc generates a heading's id from its text and disambiguates repeats
positionally: `notes`, `notes-1`, `notes-2`. **6 of 1,546 headings, in 2 of 518
documents (0.4%).** Note the scope: pandoc numbers *within* one document, so two
`# Braindump` headings in two different files already agree. The layer only
matters for repeats inside one document, and it is a 0.4% effect — catalogued
for completeness rather than urgency.

#### 3.4 The storage event — `blob.imported_at`, `blob.stored_as`
Both change on every import, so the same bytes imported twice give two blobs
with different hashes. This is correct — they *are* two storage events — and the
intrinsic quantity is already named and stored: `bytes_sha256`. The "same bytes"
layer needs no design, only a query. Listed so nobody designs it twice.

#### 3.5 The turn — everything except the subtree
`record_hash` on a `turn` is unique for all 2,839 in the corpus, via `uuid`,
`timestamp` and `log`. A turn's *value*, though, is essentially its children. The
layer projects `{author}` plus `record_subtree_hash` and ignores the rest.
Worth noting this is the one type where a careful hand-written whitelist gave a
catastrophic answer — `{author}` alone merges all 2,839 into **three** classes,
largest 1,779, one per author value — which is why it is a layer and not a param
rule. (This said *two* until it was re-measured; `envelope` is an author too.)

**And the projection as written merges nothing at all on the corpus** — 2,839
turns, 2,839 classes. It needs a base with re-ingested history to have any
effect, where it merges 83.9%. DN:§4.2.

#### 3.6 Normalisation — measured, and it is nothing ✗ retired
Two `Para` nodes differing only in trailing whitespace, or in a smart quote that
one reader produced and another did not. This was called the classic equality
layer and had **no measurement**. It has one now, over `Para` and `Plain`:
whitespace collapsing merges **3 nodes in 12,841**, and Unicode NFC merges
**exactly zero**, on both bases. pandoc's AST tokenises runs of whitespace and
normalises the text before we ever see it, so the case was closed before it was
written. **Delete this rather than schedule it.**

**What the measurement found one rung up is worth building.** Going from the
inline JSON to the *plain text* — dropping the markup, keeping the words —
collapses **1,093 classes of 7,469** on the corpus and 354 of 5,571 on a working
base, two orders of magnitude more than the case catalogued here. The projection
is `records.plain_text()`, which already exists and is already used by `lookup`
and the views, so this is the cheapest layer in the catalogue and it was not in
it. **Hazard:** `plain_text` erases `Link`s, so a paragraph that cites and one
that does not become equal under it; that layer must never be used to reason
about citations. DN:§4.5.

#### 3.7 The non-case — the same value in two documents
Two `# Braindump` headings, two identical `Para`s in different notes: same
`record_hash`, different guid. **This already works and needs no layer.** The
hash says "same value", the guid says "different block", and both are true.
Included to calibrate the others: not every collision is a problem.

### 4. What a layer builder needs

From the cases above, a layer is fully specified by four things:

1. **A scope** — which node types it applies to. Sameness is per-species.
2. **A projection** — the observables it keeps. Everything else is ignored.
   Expressed over the record, not over the source, so it is recomputable.
3. **Whether it folds** — does the projection include the children's classes?
   §3.5 needs this; §3.2 does not.
4. **What it emits** — an `equivalent_to` edge between members of a class, or a
   class node each member points at. The second is O(n), the first O(n²) within
   a class, and §3.1's class has 491 members.

The last one is the only real design question, and it should be settled by
measuring the largest class a plausible layer produces before choosing.

**Settled: a class node, and it is an `alias`.** Measured — §3.1's class is 491
members on the corpus and **1,382** on a working base, so the pairwise form is
954,271 edges for that one class against 1,382 `names` edges. The class node
needs no new type either: `alias {value, scheme}` is already a name that leads to
a node, `names` is already the edge, and `lookup` already resolves it.
DN:§5.1 and DN:§5.3.

### 5. Open

1. **Is a layer's projection declared in the schema, or passed on the command
   line?** `compost layer citation --by=uuid-link` already has the shape of an
   answer.

   **Sharpened, not closed.** It is no longer a convenience question: a class
   alias stores the *name* of its projection and not the projected value — the
   value is recoverable from any member — so `scheme` has to resolve to something
   **executable**, or a class can be neither explained nor checked. Code first
   (a `BUILDERS` entry), with the scheme name recorded in every alias from the
   first release so a declarative form can be attached later. DN:§5.2 and
   DN:§6.

2. **Does a layer accumulate like `cites` does?** Re-running `layer citation`
   accumulates on purpose. For equivalence classes that is probably wrong, and
   "delete the file the run wrote" is the only inverse the design offers.

   **It is fine, and needs no new mechanism.** Two runs mint two aliases with the
   same `value`, which is exactly what two builds of the citation layer already
   do, and `lookup` already prints every one rather than picking silently —
   tested, `tests/test_lookup.py`, *"two aliases with one value both appear"*.

3. **Can a layer be wrong in a way `check` catches?** Today `check` verifies
   structure and would not notice an equivalence class containing two obviously
   different things.

   **Yes, and cheaply.** A class alias's `value` must equal
   `scheme + ":" + sha256(canonical(projection(m)))` for *every* member `m` it
   names. That recomputes from records alone — no source file, no importer
   version — which is the same shape as `check()`'s eleventh assertion, and it
   catches the one failure that matters, since a wrong merge is the irreversible
   direction. DN:§5.4.

4. **Does the physics parallel earn a place in the whitepaper**, or is it a
   thinking aid that should stay in this file? It is genuinely load-bearing for
   §2, which is a real theorem about the design. **Still open, still the human's
   call.**

## More than one delegated fragment

*Was `TODO.md`, "More than one delegated fragment", folded in 2026-12-11. Originally titled "TODO — a turn with more than one delegated fragment".*

**Postponed in v0.2.14, with a loud error in its place.** Measured: this occurs
**0 times in 2,839 corpus turns**, so the error cannot fire on any material this
project has. When it does fire, that is the signal to build what is below.

---

### The context

v0.2.14 makes the digestion delegating: a turn's markdown prose is handed to the
markdown digestor, which produces a `document` root that the turn reaches by a
`delegates_to` edge, with the input stored as a blob.

That works cleanly when a turn has **exactly one** text block, because there is
one fragment, one blob, one document, one edge. Two facts make that the only
case that has ever occurred:

| across 2,839 corpus turns | count |
|---|---|
| turns mixing prose with non-prose children | **0** (0.0%) |
| turns carrying more than one text block | **0** (0.0%) |

### What is missing

The Claude Code transcript format permits `message.content` to hold several
`text` blocks, interleaved with `tool_use`, `thinking` and `tool_result`. A turn
like that has **several** delegated fragments, and v0.2.14 has no way to say
which produced blocks came from which input:

- several `delegates_to` edges from one turn, and nothing ordering them against
  the turn's other children;
- reconstruction — `records_to_session` is safe, since it reads
  `params["log"]`, but any view rebuilding a turn in reading order needs to
  interleave two delegated documents with the toolcalls between them;
- and the migration case: an existing base's turn with mixed children cannot be
  partitioned without re-parsing, which is the one thing the migration is
  designed to avoid.

### Why it was postponed

**v0.2.14 is already a detour.** It exists to stop `session.py` reimplementing
the text digestor; the tree-shape change is a consequence, not the goal. Adding
ordered multi-fragment delegation would roughly double it, to serve a case with
**no instances**.

The measurement is what makes this a defensible postponement rather than a
guess. Zero in 2,839 is not zero forever — the format allows it, and a future
harness version may well produce it — but building for it now would be
designing from imagination, which this project has decided against repeatedly.

### What is there instead

`src/session.py` raises immediately, naming this file, when it sees a turn with
more than one text block or with prose and non-prose children mixed. It does not
skip, warn, or guess: a silent partial import is the failure mode
`digest everything` exists to prevent, and a base built from a guess would be
wrong in a way nothing could detect afterwards.

**The cost of the guard is that `digest` refuses a transcript it would have
accepted before v0.2.14** — accepted by splicing every prose block flatly into
the turn, which is the very structure this release replaces. Refusing is the
honest option, and softening it to a warning is one line if the error turns out
to fire on real material.

### What would decide it

- The error firing. That is the whole point of it being an error.
- Or a count: re-run the two measurements above over a fresh corpus fetch and
  over the human's own base. If either number leaves zero, this stops being
  hypothetical.

## One document digestor

*Was `TODO.md`, "One document digestor", folded in 2026-12-11. Originally titled "TODO — one document digestor, and the pandoc AST as a stored artifact".*

**Postponed until after v0.3.0, by the human's own sequencing.** Two changes that
look separate and are not: storing the pandoc AST beside the text, and deleting
the `notes` route in favour of a document digestor that always produces AST.

---

### The observation

`notes` and `pandoc-ast` are almost the same route. One reads markdown and hands
pandoc's JSON to `ast_to_records`; the other is handed the JSON directly. The
only real difference is a `subprocess` call:

```
notes:       file → pandoc → AST → ast_to_records → records
pandoc-ast:  file →           AST → ast_to_records → records
```

`notes` is `pandoc-ast` with a conversion step in front. The human has wanted to
collapse them "for a long time": **one document digestor that always produces a
pandoc AST**, with the input format — markdown, LaTeX, HTML, a webpage —
becoming an argument to the conversion rather than a separate route.

### What would be stored

Both, and this is the part that matters:

- **the original text**, exactly as it arrived, which is what `storage/` holds
  today;
- **the pandoc AST it produced**, as its own stored artifact.

The AST is stored because it is *the deterministic function's output*, and
keeping it is what lets a later pass answer *"have we seen this semantically
distinct byte-stream before"* without re-running the conversion — and without
trusting that the conversion is still the same function it was. That is the
human's Skolemization argument, and it is the same reason `derived_from` is
asserted rather than recomputed.

### The factual correction this file exists to record

> *"Also lets save the pandoc ast — this is a jsonl file just as the claude code
> transcript so we can save each json one by one"*

**It is not.** `pandoc -t json` emits **one JSON object** with a `blocks` array,
not JSON Lines. There are no lines to slice.

This matters because the transcript plan and the document plan look parallel and
are not. Slicing a transcript means storing one JSON per line, which the file
already has. Slicing a document means **walking the `blocks` array** — which is
exactly what `ast_to_records` already does into the graph. So the question for
documents is not *"how do we slice it"* but *"is a stored AST anything more than
the graph already is?"*, and that has not been answered.

A defensible answer: the stored AST is the **input to the graph**, and the graph
is an interpretation that may improve — the same relationship `storage/` already
has with everything else. Under that reading it should be stored whole, one
artifact per conversion, not sliced at all.

### Why it waits

- **It is a storage change**, and `TODO.md`, "The storage revamp" argues storage waits
  until after v0.3.0 because its consumer is the semantic layer. Same reasoning,
  same slot.
- **It is entangled with route deletion.** Storing the AST for `notes` while
  `notes` still exists as a separate route builds the thing twice.
- **v0.2.15 is not the place.** Doing it inside the AoTA release would mean two
  structural changes measured against each other, which is how a regression
  hides.

### What would decide the shape

- **Does anything actually read a stored AST?** If the graph is always the
  answer, storing the AST is insurance rather than a feature — worth having, but
  it should be called that.
- **Measure the inflation.** 629 documents produced 19.2 MB of stored text. What
  do their ASTs weigh? A pandoc AST is typically several times its source. That
  number decides whether "store both" is cheap or doubles the base.
- **Which conversions are deterministic enough to be worth storing as
  functions?** The pandoc pin exists because they are not, quite:
  `environment.yml` pins `pandoc=3.11` exactly *because* a floor let the
  toolchain move under a measurement. A stored AST is only evidence if the
  version that produced it is recorded beside it.
- **What happens to `--as=notes` in the man page and every fixture?** The route
  names are in `tests/`, `docs/man-compost.md`, the schema's `route` params and
  every existing base. Deleting a route is a vocabulary change with a migration
  behind it.

## The cost estimate

*Was `TODO.md`, "The cost estimate", folded in 2026-12-11. Originally titled "TODO — the cost estimate, and what is left of it".*

**Mostly done.** A cost estimate is a token count times a price. Both were
wrong when v0.3.0 shipped; both were measured and fixed on 2026-09-22. What is
left is a trigger, not a task.

---

### What was wrong, and what it is now

| | v0.3.0 | now |
|---|---|---|
| price | hardcoded `PRICE_TABLE`, stale within five days (deepseek 0.26 → 0.32, 23%) | fetched live by `llm.Connection` at construction |
| token count | `len(text) / 4`, error changing **sign** with the material | BPE pre-token count × 1.055 |

Both are in `docs/decisions.md`: "Prices are fetched, not tabled" and the
tokeniser measurements below.

### The token estimator, measured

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

### Why there is no dependency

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

### Tokenizer endpoints: rejected, and for a different reason than prices

Anthropic publishes `POST /v1/messages/count_tokens`; Google publishes
`countTokens`. Both are exact and free. But unlike the price list there is **no
single endpoint that answers for every model**, so honouring them means one
integration per provider family inside a seam whose whole point is to be one.
That is why prices could be fetched and token counts cannot.

### The trigger

**Revisit when an exact count starts mattering**, which it does not yet: a pass
over the human's whole base is about $0.50, and ±4% of that is two cents. If
runs ever get large enough that the estimate drives a decision, the options in
order are (1) re-measure 1.055 on current material, (2) vendor a tokenizer
vocabulary, (3) accept a provider count endpoint and the per-family
integration it brings.

**Re-measure before changing the constant.** Thirteen batches across two
material types is enough to show the shape and not enough to pin a multiplier
for all time.

### Related

- `docs/decisions.md`, "Prices are fetched, not tabled" — the price half, and
  what guarantee 1 now means.
- `docs/decisions.md`, "The classifying model" — the ground-truth sweep behind
  the default model.

## The storage revamp

*Was `TODO.md`, "The storage revamp", folded in 2026-12-11. Originally titled "TODO — the storage revamp, and why it is not next".*

**Postponed after v0.3.0, deliberately, with a trigger that can pull it
forward.** Everything here was measured on 2026-09-09 against real material —
629 of the human's own documents and the seven-transcript corpus — so the next
person does not have to rediscover the size of the problem.

---

### The context

`storage/` holds every digestor input under a freshly minted `GUID.EXT`, and
never overwrites. That is principle 3 and it is not in question. What is in
question is **what counts as an input** when the same artifact is ingested more
than once.

**v0.2.15 is the release that makes re-ingestion routine.** Before it, a
re-ingest re-minted 71% of a transcript's nodes for nothing, which was
discouragement enough. Delta ingest removes that cost from the *graph* — and
removes the disincentive with it. Storage then grows by the whole file on every
ingest, while the graph grows only by the delta.

### What it costs, measured

| | |
|---|---|
| duplication already sitting in a 629-document base | **100 files, 1.76 MB of 19.2 MB — 9.1%** |
| whole documents that are byte-identical twins | 153 files in 54 groups |
| one re-ingest of the 7-transcript corpus | **+10.8 MB**, of which ~7.7 MB is bytes already on disk |
| ten re-ingests | +108 MB, graph growing only by the delta |

**9.1% is not an emergency and the transcript number is not correctness.**
Nothing is lost, nothing is wrong, and no answer the tool gives is affected. It
is disk.

### Why this one waits, when the mapping drops did not

The drops v0.2.13 found were **unrecoverable**: a field not read at import is
gone from every base built since, and no later pass can invent it. The citation
guids were the same shape — once a base is discarded, what its citations pointed
at cannot be reconstructed.

**Storage duplication is the opposite.** Every byte is still there, twice.
Collapsing duplicates later needs no information that is not on disk today, and
`blob.bytes_sha256` is already on every blob node, so the duplicates are
*findable* with a query rather than a migration. This is the most recoverable
kind of waste this project has.

And the design it serves does not exist yet. The slicing plan is explicitly
**preparation for Skolemization** — for being able to say *"we have seen this
semantically distinct byte-stream before"* — and the machinery that would use
that answer is the semantic layer, which ships in v0.3.0. Designing the servant
before the master is how a wrong criterion gets baked in. Every release in the
v0.2.13–v0.2.14 window redrew the one after it; specifying storage three
releases early would be designing from imagination, which this project has
decided against repeatedly.

### The trigger that pulls it forward

Do not wait for a slot; watch a number. The duplication is measurable from any
base with the standard library alone, because every blob carries its own hash:

```python
# duplicate bytes as a fraction of storage
import json, glob, collections
h = collections.Counter()
for f in glob.glob("BASE/graph/*.jsonl"):
    for l in open(f):
        r = json.loads(l)
        if r.get("type") == "blob":
            h[r["params"]["bytes_sha256"]] += 1
```

**Bring it forward when duplicate bytes pass a quarter of `storage/`**, or when
a single artifact has been re-ingested enough times that its blobs dominate. Ten
re-ingests of the current transcripts would do it. Until then the cost is disk
and the knowledge is written down here.

### What the design would be, as far as it is settled

Recorded so it is not re-derived from nothing:

- **Use format knowledge rather than pretending to have none.** The rule *filter
  only when disk or compute requires it* has the escape clause, and disk is what
  requires it. A digestor author knows their format; Claude Code publishes a
  JSON Schema for the transcript. **Get that schema before writing this.**
- **Slice a `.jsonl` transcript into one stored JSON per line.** The graph
  already knows the original filename, the order and the metadata, so the file
  is reconstructible. A re-ingest then stores only the lines it has not seen.
- **Measure the inflation first.** A 1,196-line transcript becomes 1,196 files.
  Whether that is better than one 10 MB blob is an empirical question about the
  filesystem, not an obvious win, and it has not been measured.
- **A pandoc AST is not JSONL.** `pandoc -t json` emits **one** JSON object with
  a `blocks` array. There are no lines to slice, so the transcript approach does
  not transfer to documents — slicing a document means walking `blocks`, which
  is what `ast_to_records` already does into the graph.
- **Content-addressed lookup does not conflict with minted names.**
  `docs/decisions.md` rejected deriving a *filename* from content. Using
  `bytes_sha256` as an *index* to find what is already stored leaves names
  minted and is compatible as written.

### The questions a digestor author should have to answer

The human's framing, worth keeping because it generalises past this problem:
*"it can be expected that if somebody wants to import a new format they know
enough about it to answer some structural questions."* Collecting those
questions is itself a deliverable, and the list so far — drawn from what the
three existing routes had to decide, usually late and under pressure:

1. **What is one input?** A file, a line, an object inside a line? The transcript
   answered "a line" only in v0.2.14, when delegation forced it.
2. **What is the unit of change?** Whole-file replacement, an append at the tail,
   or an edit anywhere. This is `mutability`, and v0.2.15 makes it explicit.
3. **Can two ingests of this format be recognised as the same artifact, and
   how?** A transcript can — `<sessionId>.jsonl` plus the `agent-` rule covers
   18 of 18. A markdown file cannot, which is why `--updates` is a flag.
4. **Which fields are per-instance rather than per-value?** `signature`, `id`,
   `tool_use_id`, `uuid`, `timestamp`. Getting this wrong is what made 491 empty
   `thinking` blocks hash identically for four minor versions.
5. **What does the format's own spec guarantee?** Claude Code publishes a JSON
   Schema for the transcript. **Get it before writing this release** — real-world
   knowledge is not a violation of *digest everything*, it is what makes the
   filtering decision an informed one rather than a guess.
6. **What is deterministic, and can its output be stored as evidence?** See
   `TODO.md`, "One document digestor": a stored artifact is only evidence if the
   version of the function that produced it is recorded beside it, which is why
   `environment.yml` pins `pandoc` exactly.

### Also parked, and where

- **`TODO.md`, "One document digestor"** — storing the AST beside the text, and
  collapsing `notes` into a single document digestor. Same slot, same reasoning,
  and it carries one correction this file depends on: **a pandoc AST is not
  JSONL**, so the transcript slicing plan does not transfer to documents.
- **`records.blob_of()` returns one blob** and an AoTA root will have several.
  That one is *not* postponed — v0.2.15 has to answer it, because the append
  creates it.

### One thing this must not break

`tools/export_citations.py` reads a base **with the standard library alone** — no
compost, nothing imported from `src/` — and that is a deliberate proof that a
base outlives the tool that wrote it. Any storage change has to keep that true.
If the revamp makes a base unreadable without the program that wrote it, the
revamp is wrong, however much disk it saves. Frozen bases in the notes repository
are the test: `base-v0.2.13-2026-09-08/` must stay readable forever.

## The clock

*Was `TODO.md`, "The clock", folded in 2026-12-11. Originally titled "TODO — the clock, and the ledger that needs one".*

**Not scheduled, and deliberately lifted out of the path to v0.3.0.** This is
the former **v0.2.16, "the ledger"** — retraction, provenance, replay — taken
out of the release line on 2026-09-09 and parked here whole. TA moves up into
its number. Nothing in v0.3.0 depends on anything below; §"Why this is safe to
remove" shows the check.

**Why it is worth doing anyway, in the human's words: they want *time*.** Not
retraction, which is what the planning agent kept weighting, and not
provenance, which is nearly built already. **Replay** — being able to ask what
the base looked like at some past moment, and get an answer. That is the
feature. Everything else here is scaffolding around it, and the reason this
file exists rather than a roadmap entry is that the scaffolding turns out to be
one unsolved problem.

---

### The one problem: this project has no semantic clock

Every record carries `created_at`, and the project has decided — repeatedly,
deliberately, and in writing — that it **means nothing**. It is audit metadata:
a note about when a byte was written, never a fact you may order two records
by. `docs/design-0.3.0.md` §7 settles it, and `check()` enforces the
consequence rather than the field.

That decision has now been made **three separate times, each time under
pressure, each time by declining to build the clock**:

**1. PROV's ordering constraint — `derived_from`, v0.2.14.** Borrowing
`prov:wasDerivedFrom` means honouring what PROV binds to it. Two of the three
are enforced by `check()`'s twelfth assertion: derivation is irreflexive and
acyclic. The third — *the source pre-exists the target* — is **explicitly not
enforced**, and the comment in `src/records.py` says why in one line:
`created_at` is audit metadata, not a semantic clock, so there is nothing to
order by. The schema records both halves, and a test asserts every borrowed
name declares what it does and does not honour.

**2. The `immutable` contract — v0.2.15.** `docs/design-0.3.0.md` §2 specified
`check` asserting that an `immutable` root gained **no edges after the ingest
that created it**. It could not be built. Nodes carry no creation time at all;
`created_at` on an edge is the field above; and load order cannot stand in,
because `Store.load()` guarantees file order carries no meaning. It shipped as
`check()`'s thirteenth assertion, an openly named **proxy** — at most one
`derived_from` per `immutable` root — with the gap it does not cover written
down beside it.

**3. Blob currency — v0.2.15.** An appended root has several blobs, and
`blob_of()` has to say which bytes are current. It orders by `imported_at`,
which `_now()` records to **whole seconds**, so two ingests inside one second
tie — and the winner fell out of record order, which the same `Store.load()`
guarantee forbids. Fixed by breaking the tie on guid: stable, and **arbitrary**,
documented as arbitrary. It cannot be better, because nothing in the records
says which ingest came last. `docs/design-blob-currency.md` is that question at
its smallest scale, and argues a `supersedes` edge as the real answer.

**And once before all three, in the other direction.** `tools/loop.py`'s
`round_name()` (v0.2.6) needed to name each round of the nvim→compost→claude
loop. Its docstring: *"`date +%s` is one-second resolution and this loop can run
faster than that; `round_name()` mints a uuid instead, which cannot repeat in
any way that matters."* Same clock, same second, same conclusion — and note the
answer was **not a finer clock**. It was to stop deriving identity from time.

#### Replay is the fourth instance, and the first that cannot dodge

The three above were all dodged, correctly, because each had a structural
answer available: enforce the two constraints you can, assert a proxy, break
the tie on a stable label. **Replay has no such dodge.** "What did this base
look like on 2026-08-14" is a question *about time*, and answering it means
promoting something to a semantic clock — which is precisely the decision
deferred three times.

So the honest framing is not "build the ledger". It is:

> **Decide the clock. Replay is what you get once you have.**

Doing it inside a release that is also shipping retraction and provenance would
bury the one decision that matters under two that do not.

---

### The three parts, and what each is actually worth

#### Provenance — mostly built, needs queries not records

`tool_version` on every edge since v0.2.8; `created_at` on every edge;
`derived_from` aligned to PROV-O with its honoured and unhonoured constraints
both declared; `blob.bytes_sha256` making duplicate bytes findable by query.

What is missing is a way to *ask*. This is closer to `docs/queries.md` work than
to a new record type, and it is the cheapest part of the three.

#### Retraction — measured, and it has almost no customer

Measured 2026-09-09 against `base-v0.2.13-2026-09-08` (42,613 nodes):

| candidate for retraction | found |
|---|---|
| nodes under superseded re-ingest roots | **11,641 — 27.3%** |
| duplicate `layer` output | **0** of 35,902 layer edges |
| `unresolved_citation` placeholders | **7** |

And that 27.3% splits along the axis v0.2.15 introduced. Aligning each
superseded root against its replacement: **9 of 10 pairs are exact prefixes —
11,433 of 11,641 nodes, 98.21% of the older trees.** Every append-only source
aligns exactly. The single divergence is `compost.md`, a document that was
edited, at node 3 of 211.

**So 98.21% of it is AoTA, which v0.2.15 now prevents from ever accruing again,
and 1.79% is TA, which `revision_of` handles.** Neither wants a tombstone.

The one thing retraction would still buy: **a migration for bases built before
v0.2.15**, which carry their 27.3% with no way to say "this root was
superseded" short of deleting the whole file that holds it. That is a migration
release, not a capability — a different shape of work, and it should be
recognised as one before anyone starts.

#### Replay — the actual want, blocked on the clock

Order can live **in the data** rather than in the file layout
(`docs/design-0.3.0.md` §5): a sequence or commit field per record, with
`Store.load()` still returning a set and the fold sorting by that field. Replay
to a point in time then becomes a **filter over records**, not a property of how
bytes are read — which is a genuinely good design and survives everything this
project believes about file order.

The catch is §5's own conclusion, reached two paragraphs later:

> **The ledger question and the mutation question are the same question.**
> Whether `seq` is semantics or audit metadata is decided entirely by §7 — and
> §7 settled on new-node, so `seq` is audit metadata.

Which is to say: **the design already contains the field replay needs, and
already ruled it meaningless.** Reversing that is the decision. It is not
obviously wrong to reverse it — §7's reasoning was about *upsert*, and replay is
not upsert — but it is exactly the kind of thing this project insists on
deciding out loud rather than discovering.

---

### Why this is safe to remove from the path to v0.3.0

`docs/design-0.3.0.md`: *"v0.3.0 is reached when change, the text artifacts, and
the first semantic layer exist."* Change is AoTA (shipped) and §7's new-node
rule (settled). Text artifacts are TA. The ledger is not in the sentence, and
§12 states the versions are independent: *"Each version is provable alone, and
nothing waits on a decision still open."*

Checked directly against the semantic layer's own design inputs:

| document | mentions of provenance / replay / retraction |
|---|---|
| `TODO.md`, "Equality layers" | **none** |
| `docs/design-naming.md` | **one** — §8, "Still open", item 3 |

That one reads: *"What happens when a member is retracted? A class that named it
still does. Probably correct — the class was true when minted — but it should be
decided rather than discovered."* It is a question that only **arises** if
retraction exists, and it already carries its provisional answer. With no
retraction there is nothing to retract, and it dissolves rather than blocking.

---

### What to decide, when this comes back

1. **Is `seq` (or `created_at`, or a commit id) promoted to semantics?** This is
   the whole thing. §7 said no, for upsert reasons that do not obviously apply
   to replay.
2. **If yes, what is the unit?** Per record, per ingest, per "commit"? An ingest
   is the natural boundary — it is already the thing that mints a blob and a
   `derived_from` — and would answer the `immutable` contract and blob currency
   at the same time, which is an argument for it being the right unit.
3. **Does `supersedes` (`docs/design-blob-currency.md`) fall out of the same
   decision?** It probably does: "which bytes came last" and "what did this look
   like then" are the same question at different scales.
4. **Is the pre-v0.2.15 migration wanted at all**, given the human's base was
   replaced on 2026-09-08 and the current one is empty? The 27.3% is in an
   archive nobody has to migrate.
5. **What happens to a class alias whose member is retracted** —
   `design-naming.md` §8.3, if and only if retraction gets built.

**Nothing here blocks TA or the semantic layer.** If replay never gets built,
the project loses a feature the human wants and nothing else.

## Tool output through compost

*Was `TODO.md`, "Tool output through compost", folded in 2026-12-11. Originally titled "TODO — tool output through compost, instead of into the context".*

**Not scheduled. An idea from the human, 2026-09-14, with the argument for it,
the conflict I think it contains, and the three-stage split that resolves
it.** Written because the idea is good and the failure mode is subtle
enough to be worth recording before anyone builds it.

---

### Where it came from

Late in a long session I noted my own context usage: **197k of 578k tokens —
about a fifth of everything — was Bash tool output**, and the harness's own
advice was *"pipe output through head, tail, or grep to reduce result size."*

The human's observation:

> The problem is most of the time you write one liners where you have to decide
> beforehand what the argument for tail and/or head should be in the bash
> command. Of course you can't do this too optimally. If the tool use is not
> directly injected into your context but into compost first then with a cheap
> and stupid model we would be able to check where is the relevant part which
> you can review. Of course because the tool output is there you can come back
> for more context later.

---

### Why this is the project's own rule, applied one level up

**It is exactly principle 1, and I was breaking it all session.**

> **Digest everything the file holds; filter at query time, never at import.**
> Deciding a field is noise while reading it is a decision made once, silently,
> and unrecoverably.

Writing `| tail -3` is *filtering at import*. I have to guess what matters
**before seeing the output**, the discarded part is gone, and nobody — me
included — knows what was in it. That is the same decision the project forbids
a digestor from making, made a hundred times a session by the agent that wrote
the rule.

It cost something twice in one session, both recorded:

- `clean-room.sh`'s own `tail -2` of `run.sh` **discarded the suite line naming
  a failure**, twice, and both times the cause had to be rediscovered by
  cloning to a temp directory and running the suites by hand.
- My first gate run went through `| tail -30`, which threw away the env-setup
  lines. When the human's `compost` command broke hours later, the evidence
  that would have explained it immediately had already been dropped.

**And the records are already shaped for this.** `toolcall` and `tooloutput`
are first-class node types with `tool_use_id`, `name`, `input`, `text` and
`is_error`; the man page already says tool output is *"stored whole, because it
is terminal text"*. A transcript digest is already lossless by property. The
store does not need inventing — only a different producer.

---

### The conflict I think it contains

**A cheap model choosing what I see is a filter whose mistakes are invisible.**
If it drops the one line that mattered, I do not get a worse answer with a
warning — I get a confident answer built on a gap I cannot detect, because I
never saw what was removed. That is precisely the defect this project keeps
finding under a different name: **a check reporting on something other than
what it names**, which surfaced six times in one session.

It is worse than a human filtering, because at least `tail -3` is *honest about
being arbitrary*. A summary reads as complete.

**The human's own sentence contains the mitigation**, and it is the right one:
*"because the tool output is there you can come back for more context later."*
That converts an unrecoverable filter into a recoverable one, which is the
project's actual criterion — *filtering later is free and reversible; filtering
at import is neither.*

**But recoverable is only worth something if the reader knows to go back.** An
agent handed a confident summary has no signal that it is missing anything.
So the design has to make the gap *visible*, not merely *reachable*. Minimum:
the summary states what it left out, by size and shape — *"showed 12 of 340
lines; 328 lines matching `PASS` omitted"* — so absence is a fact in the
context rather than a silence.

**A second, smaller conflict:** the summariser cannot know what I am looking
for. Summarising `git diff` is not a well-posed task; *"which files changed
outside `src/`"* is. So the **query has to travel with the call** — this is not
"summarise this output", it is "answer this from this output, and say what you
did not use". A generic summariser will underperform a well-chosen `grep`.

---

### The split I would propose, and why stage 1 first

**The idea is three ideas.** Only the first needs no model at all, and — as
stage 3 argues — the obvious middle one is the weakest of the three.

#### Stage 1 — store it, hand back a handle. No LLM at all.

Every tool call's output goes to compost. The agent receives a mechanical,
honest slice — first N and last N lines, plus the total — and **a handle**.
Anything else it wants, it queries: `compost lookup`, `grep`, a `--range`.

This alone fixes most of what the human observed:

- no guess before seeing the output
- nothing discarded — the full text is in `storage/` and the graph
- what was omitted is *stated*, not hidden
- **no extra model call, no latency, no cost, no new trust boundary**
- and it makes an agent's session **auditable after the fact** — the tool
  output is in a base, addressable, citable, queryable, which is what this
  project exists for

#### Stage 2 — a cheap model pre-selects, carrying the query.

Only worth building **if stage 1 is measured and the agent still cannot find
things**. It adds a model call per tool use, a new writer to the base, and the
invisible-filter problem above.

**This ordering is the project's standing one**: ship the reversible half,
measure, and let evidence decide whether the ambitious half is needed. It is
the same shape as *code first, record the scheme name from day one*, and as
*require the flag first and relax later*.

#### Stage 3 — the query travels down, and **handles** come back

**The human's refinement, 2026-09-14, and it resolves the conflict above
rather than merely mitigating it.**

The request goes down with the output — a one-liner, *"find where the abcd
service is having problems in this log"* — and what comes back is **a list of
handles**, often consecutive ranges, not prose. The agent then reads exactly
those from the graph, verbatim.

**Why this is better than stage 2, and it is not a small difference.** My
objection to a summariser was that *a summary reads as complete*, so its
omissions are invisible and unfalsifiable. **A list of handles cannot do
that.** It selects rather than paraphrases:

- every returned handle resolves to the real text, one `lookup` away, in the
  delegate's own words nowhere
- *how many* were returned against how many exist is a visible number
- a wrong selection is **checkable** — widen the range and look — where a wrong
  paraphrase is not
- the delegate never puts words in the reader's mouth

That is the project's own move, applied to context: **address, never copy.**
It is what a citation is (`[-](#guid)` points, it does not quote), what
`blob.stored_as` is (a route to the bytes, not the bytes), and what §5.2 of
the naming design concluded — *store the question and the answer, and leave the
value where it already is.*

**And it is the delegation rule, one level up.** v0.2.14 settled that *a
digestor which meets content it does not own delegates to the digestor that
does*. Here: an agent that meets output it does not need in full delegates the
**reading** to an agent that will. The same composition, with attention as the
resource instead of format knowledge.

#### The economics are inverted, and that is the point

**This is not about saving dollars. It is about saving context in a
semantically coherent conversation.**

The delegate may be expensive — the human's own framing is that it might be
*another Opus*, not a cheap model, precisely because a capable reader selects
better. It pays full price to read the whole log. But it pays in **its own,
disposable context**, and returns a handful of pointers.

The scarce resource is not tokens. It is **the continuity of one conversation
that holds a design in its head.** This session is the case in point: **197k of
578k tokens — about a fifth — was Bash output**, and with that back, v0.3.0
could have been specced, built, verified and released *inside the conversation
that designed it*, instead of being handed to a fresh agent who must reconstruct
the reasoning from documents.

**A handover is not free**, and this is the cost it is paying: not money, not
even time, but the difference between an agent that argued a design and one
that inherited it. Six subagents ran in this session and every one was cheaper
in dollars than the context it would have cost to do the work inline — and each
one still needed its findings verified by the agent that held the thread.

So the right measure for this feature is not cost per call. It is **how much
further one conversation gets before it has to hand over.**

#### Three stages, and the order is deliberate

| stage | what it does | needs a model | resolves the invisible-filter problem |
|---|---|---|---|
| **1** | store it; hand back a handle and an honest slice | **no** | yes — nothing is dropped, and the omission is stated |
| **2** | a cheap model summarises | yes | **no** — a summary reads as complete |
| **3** | the query travels down; **handles** come back | yes, possibly a capable one | **yes** — selection is checkable, paraphrase is not |

**Stage 2 may be skippable entirely.** It is the obvious idea and the weakest
one: it is the only stage that puts a model's prose between the reader and the
text. If stage 1 is built and measured, the next thing to try is **stage 3, not
stage 2.**

---

### What would have to be decided

1. **Whose base?** An agent's tool output is voluminous and mostly disposable;
   the human's base is their reading material. Almost certainly a **separate
   base per session**, which raises the first real question of *many small bases
   rather than one*.
2. **Who writes it?** Nothing in `src/` is currently invoked by a harness on
   every tool call. `digest --as=…` per call is likely too slow; this may want
   an append-only writer, which v0.2.15 now supports.
3. **What does the agent get back by default?** Head+tail+count is the obvious
   start. The exact numbers should come from measuring real sessions.
4. **How is the omission made visible?** The single most important detail, per
   the conflict above.
5. **Is this compost, or a tool that uses compost?** `tools/loop.py` is the
   precedent for the second, and `pyproject.toml` deliberately does not ship
   `tools/`.
6. **Does it need an LLM at all?** Stage 1 says no. That should be *tested*
   before either of the others is designed.
7. **What is a handle *of*, in a log?** Stage 3 needs the output to be
   addressable in pieces, and today a `tooloutput` node stores the whole text
   in one `text` param — there is nothing per-line to point at. Line ranges are
   the natural unit and consecutive ones the common case, but this is genuinely
   new: it is the first time the project would address *inside* a stored blob
   rather than at block boundaries pandoc gave it.

---

### The measurement to take first

**Against a real transcript, already digestible today, with no new code:**
of an agent session's total context, what fraction is tool output; what the
distribution of output sizes is; and — the one that decides everything — **how
often the agent later needed something it had already truncated away.** The
last is answerable by looking for repeated calls that widen a previous
`head`/`tail`, which is a mechanical pattern in the transcript.

And one more, which stage 3 makes the real figure: **how much further one
conversation gets before it has to hand over.** That is the quantity being
bought, and it is measurable — tokens of tool output against tokens of
everything else, per session, against whether the session ended in a release or
a handover.

This project has never once regretted measuring first, and has reversed three
designs in a single session by doing it.
