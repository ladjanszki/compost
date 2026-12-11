#!/usr/bin/env python3
"""
test_manpage.py — the man page cannot drift from the program.

v0.1.4 shipped a test with this name and the rewrite dropped it, leaving the
promise in `src/cli.py` that `docs/man-compost.md` is "kept honest by being
verified against this program". Nothing verified it, and the first thing to rot
was the count: the man page said five subcommands above a list of six, and
`CLAUDE.md` copied the five.

So the ground truth here is the **dispatcher**, not the text of `USAGE`. Every
name is offered to `cli.main` in a scratch directory and has to be routed
somewhere; a name the program rejects is not a subcommand no matter what any
document claims. The man page is then held against that set, in both directions,
down to the number spelled out in prose.
"""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src import cli  # noqa: E402

MAN = Path(__file__).parent.parent / "docs/man-compost.md"
NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
           7: "seven", 8: "eight", 9: "nine", 10: "ten"}

# Aliases the dispatcher answers to that are not subcommands. Listed here rather
# than discovered, because there is no way to tell a flag from a typo by probing.
ALIASES = ["-h", "--help", "help", "-V", "--version"]


def usage_names():
    """The subcommand column of cli.USAGE — one word at the start of a line."""
    body = cli.USAGE.split("\n\n", 1)[1]
    return [m.group(1) for line in body.splitlines()
            if (m := re.match(r"  ([a-z]+)\b", line))]


def routed(name):
    """True if the dispatcher routes `name` somewhere rather than rejecting it.

    Run in a scratch cwd because `init` is real: it would otherwise make a base
    in whatever directory the suite happened to start in.
    """
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        here = Path.cwd()
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    cli.main(["compost", name])
                except SystemExit:
                    raise
                except Exception:
                    pass          # it errored, but the dispatcher did route it
        finally:
            os.chdir(here)
    return "unknown command" not in out.getvalue()


def section_names(man):
    """Subcommand headings under SUBCOMMANDS: `### import FILE...` -> import."""
    body = man.split("## SUBCOMMANDS", 1)[1].split("\n## ", 1)[0]
    return [m.split()[0] for m in re.findall(r"^### (.+)$", body, re.M)]


def synopsis_names(man):
    block = re.search(r"## SYNOPSIS\n+```\n(.*?)```", man, re.S).group(1)
    return [line.split()[1] for line in block.splitlines()
            if line.startswith("compost ")]


def _abstract(text: str) -> str:
    """The whitepaper's abstract: everything between the heading and the note."""
    return text.split("## Abstract\n", 1)[1].split("\n>", 1)[0].strip()


def _readme_opening(text: str) -> str:
    """The README's opening: after the title, before the first fenced block."""
    return text.split("\n", 1)[1].split("\n```", 1)[0].strip()


def main():
    man = MAN.read_text()
    names = usage_names()
    problems = []
    ran = []

    def check(name, ok, detail=""):
        print(f"  {'ok   ' if ok else 'FAIL '} {name:<46} {detail}")
        ran.append(name)
        if not ok:
            problems.append(name)

    unrouted = [n for n in names if not routed(n)]
    check("every name in USAGE is a real subcommand",
          not unrouted, ", ".join(unrouted))

    missing = [n for n in names if n not in synopsis_names(man)]
    check("SYNOPSIS lists every subcommand", not missing, ", ".join(missing))

    documented = section_names(man)
    undocumented = [n for n in names if n not in documented]
    check("every subcommand has a section", not undocumented,
          ", ".join(undocumented))

    invented = [n for n in documented if n not in names]
    check("the man page documents nothing the program lacks",
          not invented, ", ".join(invented))

    word = NUMBERS[len(names)]
    stated = re.search(r"The (\w+) subcommands below", man)
    check(f"STATUS says there are {word}",
          bool(stated) and stated.group(1) == word,
          f"says {stated.group(1)!r}" if stated else "sentence is gone")

    absent = [a for a in ALIASES if f"`{a}`" not in man]
    check("every alias the dispatcher accepts is in the man page",
          not absent, ", ".join(absent))

    root = Path(__file__).parent.parent
    wp = (root / "docs" / "compost.md").read_text(encoding="utf-8")
    rd = (root / "README.md").read_text(encoding="utf-8")
    cl = (root / "CLAUDE.md").read_text(encoding="utf-8")

    # v0.2.11. The whitepaper says its abstract *is* the README's opening.
    # Nothing enforced that, so it was a claim rather than a fact — the
    # failure this project keeps paying for. Sabotage: change one word in
    # either file.
    check("the README's opening is the whitepaper's abstract, verbatim",
          _abstract(wp) == _readme_opening(rd),
          f"{len(_abstract(wp))} vs {len(_readme_opening(rd))} chars")

    # v0.2.11. CLAUDE.md's authoritative table named docs/design-answers.md
    # for two days after it had been moved out of the repository. A path in
    # that table is a promise the file is there.
    named = set(re.findall(r"`((?:docs|tools)/[A-Za-z0-9_.*-]+)`", cl))
    missing = sorted(p for p in named
                     if "*" not in p and not (root / p).exists())
    empty = sorted(p for p in named
                   if "*" in p and not list(root.glob(p)))
    check("every docs/ or tools/ path named in CLAUDE.md exists",
          not missing and not empty,
          f"missing={missing} empty-globs={empty}")

    # 2026-12-11. The sibling of the check above, and the one that makes a
    # planning file safe to move. That one covers `CLAUDE.md` alone, which is
    # where a path had rotted once — but by the time eleven `TODO-*.md` files
    # existed, nine of them were named from elsewhere, `TODO-storage-revamp.md`
    # from eight files including `src/`. A move that missed one of those left a
    # pointer to nothing, and nothing failed.
    #
    # **A reference to a retired document is not the defect.** `CHANGELOG.md`
    # is a historical record and legitimately names files that are gone, and a
    # comment in `src/` saying where a rule was argued is more useful naming a
    # retired file than naming nothing. The defect is a reference that resolves
    # to *nothing at all* — so the rule is "exists, or is listed in
    # `docs/retired.md` with where it went", which also stops that table
    # rotting into a list of files that are really still here.
    #
    # Path-qualified references only. A bare `notes.md` or `note-01.md` is a
    # test fixture, not a repository path, and demanding those exist produced
    # eighty false positives when it was tried.
    tracked = subprocess.run(["git", "ls-files"], cwd=root,
                             capture_output=True, text=True).stdout.split()
    DOCREF = re.compile(r"\b(docs/[A-Za-z0-9_.-]+\.md"
                        r"|TODO[A-Za-z0-9_.-]*\.md|HANDOFF\.md)\b")
    # The first table cell of each row, not every backtick in the file. The
    # "why" column legitimately names documents that are still here —
    # `CHANGELOG.md`, `docs/record-format.md` — and scraping the whole file
    # swept those in as retired, which the reverse check below caught
    # immediately. That is what the reverse check is for.
    retired = set()
    for line in (root / "docs" / "retired.md").read_text(
            encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        first = line.split("|")[1]
        retired.update(re.findall(r"`([A-Za-z0-9_./-]+\.md)`", first))
    named = {}
    for rel in tracked:
        if not rel.endswith((".md", ".py", ".sh", ".json", ".lua", ".toml",
                             ".yml")):
            continue
        # The table is excluded from its own scan, or every row would create
        # the reference that requires the row — self-justifying, and
        # confusing to read. A retired document has to be referenced from
        # somewhere that is not the forwarding table for the row to be
        # earning anything.
        if rel == "docs/retired.md":
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for ref in DOCREF.findall(text):
            named.setdefault(ref, set()).add(rel)
    dangling = sorted(r for r in named
                      if not (root / r).exists() and r not in retired)
    check("every document path named anywhere resolves — the file exists, "
          "or docs/retired.md says where it went",
          not dangling,
          f"{len(named)} referenced; dangling: " + ", ".join(dangling)
          if dangling else f"{len(named)} referenced, {len(retired)} retired")

    # The other direction: a table of forwarding addresses is only useful if
    # every row is actually a document that left. A row naming a file that is
    # still here is a reader sent to the notes repository for nothing.
    present = sorted(r for r in retired if (root / r).exists())
    check("docs/retired.md lists nothing that is still in the repository",
          not present, ", ".join(present))

    print(f"\n{len(ran) - len(problems)}/{len(ran)} man-page guarantees hold")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
