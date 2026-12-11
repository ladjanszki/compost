# Retired documents — what left, and where it went

**This file exists so that a reference to a document that has left the
repository still resolves to something.** `DEVELOPMENT.md` names the risk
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
