# Retired and moved documents — where each one went

**This file exists so that a reference to a document that has moved or left
the repository still resolves to something.** Some rows below point into the
notes repository; others point at a section of a file still here, because a
document folded into another has moved just as surely as one that left. `DEVELOPMENT.md` names the risk
directly: a design document that has served its purpose moves to the notes
repository rather than being deleted, but "anything in it worth keeping has to
reach the whitepaper *first*, or it leaves `docs/` with the file and nobody
looks in the notes repo for it." A forwarding address is the cheap half of
that problem.

**It is machine-read.** `tests/test_manpage.py` scans every tracked text file
for path-qualified references — `docs/*.md`, root `TODO*.md`, `HANDOFF.md` —
and requires each one to either exist or be listed below. So a document cannot
be moved out without being recorded here, and this table cannot rot into a
list of files that are actually still present.

**A reference to a retired document is not a defect.** `CHANGELOG.md` is a
historical record and legitimately names documents that are gone; a comment in
`src/` that says where a rule was argued is more useful naming a retired file
than naming nothing. What would be a defect is the reference pointing nowhere
at all, which is what this table prevents.

The notes repository is `compost-stuff-i-removed`, a sibling of this one. It is
local-only and deliberately not shared — see `CLAUDE.md`.

| document | retired | where it went | why |
|---|---|---|---|
| `HANDOFF.md` | before v0.3.0 | notes repository | A per-session handover file in a repository that has `CLAUDE.md`, `DEVELOPMENT.md` and a roadmap. Retired once, then resurrected by the history rewrite and removed a second time (v0.3.1). |
| `TODO-section-container.md` | v0.2.16 | notes repository | Its question — whether a section gets a container of its own — was settled and shipped as the `section` node. The reasoning is in `docs/record-format.md` and `docs/roadmap.md`, "v0.2.16". |
| `TODO-docs-revamp.md` | before v0.3.0 | notes repository | Superseded by the four-status table in `CLAUDE.md`, which is the revamp it proposed. |
| `docs/design-answers.md` | v0.2.11 | notes repository | Folded into `docs/compost.md` when the whitepaper was first assembled. It is the reason `tests/test_manpage.py` checks `CLAUDE.md`'s paths at all: the authoritative table named this file for two days after it had gone. |
| `TODO-v0.3.0-readiness.md` | 2026-12-11 | notes repository | Superseded in its conclusion by its own first paragraph: it assessed `design-naming.md`'s readiness and never asked whether that was the design the human wanted. v0.3.0 shipped a different layer. Its one durable lesson is in `DEVELOPMENT.md`, "Assess the question before the answer"; its measurement warning is in `docs/roadmap.md`. |
| `TODO-ai-call-audit.md` | 2026-12-11 | `TODO.md`, "Every AI call, audited" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-citations-in-transcripts.md` | 2026-12-11 | `TODO.md`, "Citations in tool output" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-code-review.md` | 2026-12-11 | `TODO.md`, "The code review after v0.3.0" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-equality-layers.md` | 2026-12-11 | `TODO.md`, "Equality layers" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-multiple-text-blocks.md` | 2026-12-11 | `TODO.md`, "More than one delegated fragment" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-pandoc-ast-for-notes.md` | 2026-12-11 | `TODO.md`, "One document digestor" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-price-table.md` | 2026-12-11 | `TODO.md`, "The cost estimate" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-storage-revamp.md` | 2026-12-11 | `TODO.md`, "The storage revamp" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-the-clock.md` | 2026-12-11 | `TODO.md`, "The clock" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `TODO-tool-output-as-context.md` | 2026-12-11 | `TODO.md`, "Tool output through compost" | Folded in with the other nine. `TODO-` in a filename is status, and status in a name means renaming on every status change — which breaks every reference that pointed at it. |
| `docs/roadmap.md` | 2026-12-11 | `docs/version-decisions.md` | Renamed, not moved: it held only the record of shipped versions, so the name promised a plan the file had not contained for a long time. `CHANGELOG.md` and `tests/prompt-*.md` still name it, being records of what was true at the time. |
| `scratch.md` | 2026-12-11 | notes repository, `working-notes/` | The human's own working notes — a thinking surface, not a document about the tool. Cited by nothing, in or out of code. |
| `docs/design-blob-currency.md` | 2026-12-11 | notes repository, `designs/design-blob-currency-OPEN.md` | Status OPEN, and cited from no code — the blob-currency proxy shipped in v0.2.15 and the general question is still undecided. The status is in the filename there, which is safe precisely because nothing references it. |
| `docs/design-installed-ontologies.md` | 2026-12-11 | notes repository, `designs/design-installed-ontologies-OPEN.md` | Three sections still OPEN as of 2026-12-08, cited from no code. The most recently active of the three moved out, so look here first when ontologies come back. |
| `docs/design-naming.md` | 2026-12-11 | notes repository, `designs/design-naming-UNSCHEDULED.md` | Status UNSCHEDULED since 2026-09-11 — the equivalence layer, which v0.3.0 did not build. Cited from no code. |
