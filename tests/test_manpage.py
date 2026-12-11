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
ALIASES = ["-h", "--help", "help", "-V", "--version", "--base"]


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


def _norm(s: str) -> str:
    """One citation or heading, with markup and wrapping removed."""
    return re.sub(r"[`*]", "", re.sub(r"\s+", " ", s)).strip()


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

    # **One check, where two overlapping ones were.** v0.2.11 added "every
    # docs/ or tools/ path named in CLAUDE.md exists", because that
    # authoritative table named `docs/design-answers.md` for two days after it
    # had been moved out. 2026-12-11 added a second, wider one for the planning
    # files — and the two overlapped without either subsuming the other: the
    # first covered `tools/` paths and globs but only `CLAUDE.md`, the second
    # covered every tracked file but only `.md`. That is the accretion this
    # suite exists to catch, committed inside this suite, so they are one
    # check now: **every path-qualified document reference, anywhere,
    # resolves.**
    #
    # "Resolves" means the file exists, a glob matches at least one file, or
    # `docs/retired.md` says where it went. **A reference to a retired
    # document is not the defect.** `CHANGELOG.md` is a historical record and
    # legitimately names files that are gone, and a comment in `src/` saying
    # where a rule was argued is more useful naming a retired file than naming
    # nothing. The defect is a reference resolving to nothing at all.
    #
    # Path-qualified only. A bare `notes.md` or `note-01.md` is a test
    # fixture, not a repository path; requiring those to exist produced eighty
    # false positives when it was tried.
    tracked = subprocess.run(["git", "ls-files"], cwd=root,
                             capture_output=True, text=True).stdout.split()
    # **Documents, not every path.** The wider form caught a URL
    # (`claude-dev.tools/docs/jsonl-format`) and the CHANGELOG's own history
    # of deleted scripts — "`tools/kgb.sh`, now deleted" is a true sentence
    # that needs no forwarding address, because a deleted shell script is not
    # a document anyone goes looking for. It also found one real defect, which
    # is why the scan was kept rather than reverted: `tests/test_records.py`
    # told the reader to run `python3 tools/test_records.py`, a path that has
    # never existed.
    DOCREF = re.compile(r"\b(docs/[A-Za-z0-9_.*-]*\.md"
                        r"|TODO[A-Za-z0-9_.-]*\.md|HANDOFF\.md)\b")
    # CLAUDE.md's authoritative table is the other half of the same rule, and
    # the only place a non-document path is a *promise* rather than a
    # mention: it names `tools/record-schema-1.json` as the machine-read
    # grammar. Backticked only, and globs allowed, exactly as v0.2.11 had it.
    CLAUDEREF = re.compile(r"`((?:docs|tools)/[A-Za-z0-9_.*-]+)`")
    # The first table cell of each row, never every backtick in the file: the
    # "why" column legitimately names documents that are still here, and
    # scraping the whole file swept those in as retired — caught at once by
    # the reverse check below, which is exactly what it is for.
    retired = set()
    for line in (root / "docs" / "retired.md").read_text(
            encoding="utf-8").splitlines():
        if line.startswith("|"):
            retired.update(re.findall(r"`([A-Za-z0-9_./-]+\.md)`",
                                      line.split("|")[1]))
    named = {}
    for rel in tracked:
        if not rel.endswith((".md", ".py", ".sh", ".json", ".lua", ".toml",
                             ".yml")):
            continue
        # The table is excluded from its own scan, or every row would create
        # the reference that requires the row. A retired document has to be
        # named from somewhere that is not the forwarding table for its row to
        # be earning anything.
        if rel == "docs/retired.md":
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for ref in DOCREF.findall(text):
            named.setdefault(ref, set()).add(rel)
    for ref in CLAUDEREF.findall(cl):
        named.setdefault(ref, set()).add("CLAUDE.md")

    def resolves(ref: str) -> bool:
        if ref in retired:
            return True
        if "*" in ref:
            return bool(list(root.glob(ref)))
        return (root / ref).exists()

    dangling = sorted(r for r in named if not resolves(r))
    check("every document named anywhere, and every path CLAUDE.md "
          "promises, resolves — exists, globs, or is listed as retired",
          not dangling,
          ", ".join(dangling) if dangling
          else f"{len(named)} referenced across {len(tracked)} tracked files, "
               f"{len(retired)} retired")

    # 2026-12-11, added because of a mistake made that day. A `^## ` grep is
    # **not a heading parser**: the roadmap's v0.3.0 section contains a fenced
    # example concept map whose sample labels are `# Time` and `## Replay`, and
    # a grep read `## Replay` as a top-level section. 520 lines of a shipped
    # version were moved out of the file under that name before anyone asked
    # what "Replay" was — it is illustrative text, not a capability.
    #
    # The property that makes a fence-aware parse trustworthy is that fences
    # **balance**: an odd number of ``` markers means everything after the last
    # one is inside a code block that never closes, so headings silently stop
    # being headings and any tool reading the file disagrees with any reader.
    # Cheap to state, and it holds across all tracked markdown today.
    unbalanced = []
    for rel in tracked:
        if not rel.endswith(".md"):
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        n = sum(1 for ln in text.splitlines() if ln.lstrip().startswith("```"))
        if n % 2:
            unbalanced.append(f"{rel} ({n})")
    check("every tracked markdown file closes every code fence it opens",
          not unbalanced,
          ", ".join(unbalanced) if unbalanced
          else f"{sum(1 for r in tracked if r.endswith('.md'))} files, "
               f"all balanced")

    # 2026-12-11. The path check above asks whether the *document* exists.
    # It never asked whether the **section** does — so a citation could name
    # anything and still pass, which is most of the value of a citation
    # gone. Found by asking: four were already stale before today, and five
    # more were broken within the hour by draining v0.2.7 into
    # `decisions.md` and repointing only the citations in `src/draw.py`.
    #
    # **An "addressable unit" is a heading or a bold lead-in**, because those
    # are the two things this project's documents actually cite. `CLAUDE.md`
    # states its rules as bold sentences and `DEVELOPMENT.md` states its
    # conventions as bold bullets; requiring a heading would have failed five
    # correct citations and taught everyone to stop writing them.
    #
    # Substring, not equality: `"v0.2.10"` legitimately cites the section
    # "v0.2.10 — the index page, and a name you chose". Backticks and
    # emphasis are stripped from both sides, so a citation need not reproduce
    # the markup of the heading it names.
    def _units(rel: str):
        p = root / rel
        if not p.exists():
            return None
        out, inf = [], False
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.lstrip().startswith("```"):
                inf = not inf
                continue
            if inf:
                continue
            if re.match(r"#{1,6} ", ln):
                out.append(ln.split(" ", 1)[1])
            m = re.match(r"\s*(?:[-*]\s+)?\*\*(.+?)\*\*", ln)
            if m:
                out.append(m.group(1))
        return [_norm(u) for u in out]

    CITED_DOC = (r"(docs/[A-Za-z0-9_.-]+\.md|TODO\.md|CLAUDE\.md"
                 r"|DEVELOPMENT\.md)")
    # The quoted name may wrap onto the next line of a comment, so one
    # optional newline plus a comment marker is allowed inside the pattern.
    # It must open with a word character or a backtick: without that, the
    # regex happily matched `").read_text(encoding="` out of this file.
    CITE = re.compile(CITED_DOC + r"`?\s*,?\s*(?:\(|—|-)?\s*"
                      r"(?:\n\s*(?:#|\*|//)?\s*)?"
                      r"[\"“]([A-Za-z0-9`$§][^\"”\n]{2,80})[\"”]")
    stale = []
    for rel in tracked:
        if (not rel.endswith((".md", ".py", ".sh"))
                or rel.startswith("tests/prompt-")
                # Both are records of what was true when written: the
                # changelog of each release, the prompts of what an agent was
                # actually told. A stale citation in either is a fact.
                or rel in ("CHANGELOG.md", "docs/retired.md")):
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for m in CITE.finditer(text):
            units = _units(m.group(1))
            if units is None:
                continue
            want = _norm(m.group(2))
            if not any(want in u for u in units):
                stale.append(f'{rel} -> {m.group(1)} "{want[:44]}"')
    check("every cited section names an addressable unit — a heading or a "
          "bold lead-in — in the document it names",
          not stale,
          "; ".join(stale[:4]) if stale
          else f"{len(tracked)} files scanned, every citation resolves")

    # The other direction: a forwarding table is only useful if every row is a
    # document that really left. A row naming a file still present sends a
    # reader to the notes repository for nothing.
    present = sorted(r for r in retired if (root / r).exists())
    check("docs/retired.md lists nothing that is still in the repository",
          not present, ", ".join(present))

    print(f"\n{len(ran) - len(problems)}/{len(ran)} man-page guarantees hold")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
