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
| `docs/roadmap.md` | 1 | 4,226 |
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
TODO-storage-revamp.md        8 referring files
TODO-code-review.md           6
TODO-multiple-text-blocks.md  6
TODO-the-clock.md             6
TODO-equality-layers.md       5
TODO-price-table.md           3
TODO-ai-call-audit.md         2
TODO-pandoc-ast-for-notes.md  1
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
  `TODO-citations-in-transcripts.md` opens "Not scheduled. A decision, not a
  task… it gets worse every week", and `TODO-tool-output-as-context.md` opens
  "Not scheduled… before anyone builds it". Both are live and unbuilt, and
  both stay. `TODO-v0.3.0-readiness.md` was the spent one — its own first
  paragraph says "SUPERSEDED IN ITS CONCLUSION" — and it is retired as of
  2026-12-11, with its durable lesson carried into `DEVELOPMENT.md`
  ("Assess the question before the answer") and its measurement warning
  already in `docs/roadmap.md`.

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

**Superseded — see `docs/roadmap.md`, v0.2.4–v0.2.6.** The plan below rewrites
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

Cut from v0.2.10's index page (`docs/roadmap.md`): a filter box over the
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
deliberately rather than by omission. See `docs/roadmap.md`.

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
  either** — and `docs/roadmap.md` says those are kept "for uniformity", which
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

**Moved here on 2026-12-11, unedited.** `docs/roadmap.md` was 4,226
lines of which 80% was the record of shipped versions, so these three
forward-looking sections were buried in a file that reads as history.
They are plans, and this is where plans live. Each keeps its original
heading, one level down.

### Replay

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

#### Two stages, and only the first is this release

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

#### Decisions taken 2026-09-14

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

#### Vocabulary — SKOS and Dublin Core, honoured explicitly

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

#### Abstention is a node, one per map

**"None of these" is a real node, not the absence of an edge**, and there is one
per concept map. Two reasons, both load-bearing:

- Absence cannot distinguish *"considered and declined"* from *"not seen yet"*,
  and on a layer re-run as the map improves that is the difference between
  "done" and "needs another pass".
- Scoped per map because that is the only reading that stays true: *we tried to
  classify this with **this** map and nothing fitted.* Another map, with other
  concepts, may well succeed.

#### The first LLM call in this project, and the constraints on it

**`TODO-ai-call-audit.md` establishes that `src/` has never made one.** Every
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
semantic clock (`TODO-the-clock.md`) and `design-naming.md`'s `scheme`. The
answer that worked twice applies again: **if it cannot be recomputed, the record
must carry enough to explain it** — model id, prompt version, the map revision
it ran against, and the run itself as a node.

That is what makes *aerating the compost* possible: open it, read it, point at
the exact place, ask for a fix.

#### One run, deletable whole

Every node and edge a run mints is attributed to one `prov:Activity` — a
`run_id`. Delete the run and everything it produced goes with it, in one
predicate, including from the DuckDB view. This is the layer's only inverse and
it is the same one the design already offers elsewhere: delete a whole file one
run wrote.

**One run classifies against one map**, producing one `run_id` and one
abstention node. That keeps delete-together exact.

#### `--cost-calculation`, and why it is more than a convenience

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

#### What it costs, measured — and batching is not an optimisation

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

#### Decisions taken 2026-09-11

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

#### The records this mints — decided 2026-09-15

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

#### The per-block size cap is 8,000 characters — measured 2026-09-15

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

#### What has to be built

**1. `src/llm.py` — the one seam, stdlib only.** `urllib.request` and `json`
are enough for OpenRouter's OpenAI-compatible endpoint, so **no new
dependency** and `pyproject.toml`'s `dependencies = []` stays true. Model id
and endpoint each defined exactly once, with a grep test the way `test_extras`
already greps for `READER`. The call is an **injectable parameter** so the
suites never touch the network — `tools/loop.py`'s `ask=` is the shape that
already works. Explicit timeout and a small retry; no key in the graph, in
`storage/`, or in git.

**2. `src/layers.py` — a `concept-map` builder**, registered in `BUILDERS`
beside `_citation` and `_kg8hex`, and **the first that takes an argument**:
`compost layer concept-map --map=GUID`. It refuses a root whose
`params["meta"]` lacks `concept_map: true`. One run: one `prov:Activity`, one
graph file, one abstention node, one map.

**3. The batcher, with two limits and not one.** A per-batch count (default
100 — measured at ~6,800 tokens typical, ~18,500 worst case) **and a per-block
size cap**. The full notes base holds one block of **1,350,840 characters**,
which would exhaust any context window alone; over-sized blocks are skipped and
reported, never silently truncated.

**4. `--cost-calculation`.** No network, with or without `--model`. Reports
`x of y` blocks, the batch size, the call count and the character count —
those are **exact** — and the token count and price **labelled as estimates**.
An offline exact count is not achievable across the model families named
(Claude publishes no offline tokenizer; counting is itself an API call), so the
estimate is the only honest offline answer rather than a shortcut.

**5. `src/views.py` — the collection view.** A fourth family beside
`default-{djot,html,md}`: one page per label, every block that `talks_about`
it, a handle on each. Generated from records and nothing else.

**6. Nothing for the concept map's ingest.** It is `--as=notes
--mutability=mutable` like any document. That is what v0.2.16 and v0.2.17 were
for.

**7. Schema and docs.** `tools/record-schema-1.json` is **closed** —
`additionalProperties: false`, with enums for node `type`, edge `type` and
`layer` — so all five names in "The records this mints" are schema edits and
none of them is optional: node types `concept_run` and `abstention`, edge types
`talks_about` and `used`, layer `concept-map`, and the two new edge properties
`primary` and `run`. Then the tables in `docs/record-format.md`, each borrowed
name declaring what it honours and what it does not, and `compost layer`'s new
argument in `docs/man-compost.md` — which `tests/test_manpage.py` holds against
the program, so the man page is not documentation you may defer.

**8. The fifteenth `check` assertion**, in `records.check()` — exactly one
primary per block per run. See "The records this mints". Guarantee 8 has no
other home: `check` is where every graph-level invariant lives, and the schema
provably cannot express this one.

**9. Fixtures, because none of this exists yet.** `tests/fixtures/` has ast,
edge-cases, grammar, notes and sessions, and nothing with frontmatter. Five are
needed and each is named by a guarantee:

| fixture | for |
|---|---|
| `concept-map/map.md` | frontmatter + labels + sublabels + grounding prose. The input to almost every NEW check |
| `concept-map/no-frontmatter.md` | the same body with the frontmatter stripped — guarantee 3's refusal |
| `concept-map/over-cap.md` | a synthetic block past 8,000 characters — guarantee 10. The corpus maxes at 2,120 and cannot exercise it |
| `concept-map/response-good.txt` | a canned well-formed batch answer, so the whole pipeline runs with the caller injected and the network untouched |
| `concept-map/response-bad-*.txt` | three malformed answers, one per check in guarantee 5: short count, unknown label, unsent id |

The canned responses are what make guarantees 5, 6, 9, 11 and 12 testable at
all without a network call, and they are why guarantee 2 can stay true.

#### Guarantees

1. **`--cost-calculation` makes no network call**, with or without `--model`.
   Sabotage: point the endpoint at a closed port and confirm it still exits 0.
2. **The suites never make a network call.** Sabotage: inject a caller that
   raises on use; the whole board stays green.
3. **A root without `concept_map: true` is refused**, and the refusal names the
   key. Sabotage: strip the frontmatter and re-run.
4. **Every estimated number is labelled as an estimate** where it is printed,
   and the character and call counts are not.
5. **A batch whose response is short, or names a label absent from the map, or
   names a block that was not sent, fails loudly and writes nothing.** Three
   sabotages, one per check.
6. **A failed run writes nothing at all** — not a partial graph file. Sabotage:
   fail the thirtieth of forty-nine calls and assert the base is untouched.
7. **One run is one `prov:Activity`, and deleting it removes everything it
   minted** and nothing else. Sabotage: delete one run with two present, and
   assert `check` is clean and the other is intact.
8. **A block may carry several `talks_about` edges but exactly one primary,
   per run.** The fifteenth `check` assertion — build step 8. Sabotage: mint
   two primaries in one run; `check` reports it. Mint one in each of two runs;
   `check` stays clean.
9. **Abstention is a node, one per map**, and an unclassified block points at
   it — so *considered and declined* is distinguishable from *not yet seen*.
10. **A block over the 8,000-character cap is skipped and reported**, never
    truncated. Sabotage: `concept-map/over-cap.md`, a synthetic fixture — the
    corpus maxes at 2,120 characters and cannot exercise this. The
    1,350,840-character block in the human's base is the field confirmation
    that the case is real, and is **not** a test input: no suite reads it.
11. **A label removed from the map stops collecting, and its old edges stay
    valid.** The view renders nothing for it; `check` stays clean.
12. **The collection view carries a handle on every block** and is rebuilt by
    `render` from records alone, so it cannot drift from the classification.
13. **`check` reports 0 problems** on a base carrying a classified map, and
    every record validates against the schema.
14. **Nothing in `src/` calls a model except through `llm.py`.** A grep test,
    the same shape as `READER`'s.

#### What is still open — and it is now only the prompt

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
