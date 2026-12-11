#!/usr/bin/env python3
"""
test_digest.py — what `compost digest --as=<route>` promises.

Ingestion used to dispatch on the file extension. The rules below are what
replaced it, and each one is a thing the old importer could not have said:

- **the route is named, never inferred.** The suffix decides nothing, so a
  `.jsonl` digested `--as=notes` is markdown. This is the whole point, and it
  is tested by making the extension lie.
- **nothing is written until everything parses.** Storage names are minted
  now, so a batch that dies halfway cannot simply be re-run — the files it
  already ingested would come in a second time under fresh guids. Validating
  first is what makes a glob safe to pass.
- **the bytes are reachable from the graph.** The path from a document to its
  source is the `derived_from` edge and `blob.params["stored_as"]`, because
  the original name is no longer where the file lives.
- **duplication is reported, not resolved.** The same bytes twice are two
  blobs and a note, since deciding they are one thing is a later layer's job.
"""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src import cli              # noqa: E402
from src import markdown as MD   # noqa: E402
from src import records as R     # noqa: E402
from src import routes as RT     # noqa: E402
from src import store as S       # noqa: E402

HERE = Path(__file__).parent
NOTE = HERE / "fixtures/notes"
SESSION = HERE / "fixtures/sessions/session-smoke.jsonl"
# A hand-built parent/sidechain pair. Written rather than bleached from a real
# one, because the join spans a `.meta.json` sidecar that the bleacher does not
# process — its `toolUseId` would stop matching the parent's remapped
# `tool_use.id` and the fixture would test nothing.
SIDECHAIN = HERE / "fixtures/sessions/sidechain-parent.jsonl"


def run(*args):
    """The CLI, in the current directory. Returns (exit code, output)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = cli.main(["compost", *args])
    return code, out.getvalue()


def main():
    results = []

    def case(name, fn):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"{type(e).__name__}: {e}"
        results.append((ok, name, detail))

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        here = Path.cwd()
        os.chdir(tmp)
        try:
            run("init")
            st = S.Store.find(tmp)
            note = next(NOTE.glob("note-0*.md"))
            # One document through each route, so the cases below are checked
            # against all three rather than against whichever happened to run
            # first. `pandoc-ast` is fed an AST produced the way a person
            # would produce one: outside the tool, with pandoc.
            ast_file = tmp / "manual.json"
            ast_file.write_text(json.dumps(MD.ast_of_file(note)))
            for route, path in (("notes", note),
                                ("claude-code-transcript", SESSION),
                                ("pandoc-ast", ast_file)):
                code, out = run("digest", f"--as={route}", "--mutability=immutable",
                                str(path))
                assert code == 0, f"seeding {route} failed: {out}"

            def every_route_dispatches():
                # A route in the table that the CLI will not accept is a route
                # that does not exist. Probed rather than listed, so adding one
                # to ROUTES without wiring it is caught here.
                bad = []
                for name in RT.ROUTES:
                    _, out = run("digest", f"--as={name}", "definitely-absent")
                    if "unknown route" in out:
                        bad.append(name)
                return not bad, f"{len(RT.ROUTES)} routes, all accepted"
            case("every route in the table is dispatched",
                 every_route_dispatches)

            def route_is_required():
                code, out = run("digest", str(note))
                listed = all(n in out for n in RT.ROUTES)
                return code == 2 and listed, \
                    "no --as: exits 2 and names the routes"
            case("the route is never guessed", route_is_required)

            def suffix_decides_nothing():
                # The extension lies on purpose: markdown named .jsonl. If any
                # routing still consulted the suffix this would be read as a
                # transcript and produce a session, not a document.
                liar = tmp / "actually-markdown.jsonl"
                liar.write_bytes(note.read_bytes())
                code, _ = run("digest", "--as=notes", "--mutability=immutable", str(liar))
                recs, _ = st.load()
                doc = [r for r in recs if r["record"] == "node"
                       and R._p(r, "source") == liar.name]
                return code == 0 and len(doc) == 1 \
                    and doc[0]["type"] == "document", \
                    "a .jsonl read --as=notes is a document"
            case("the extension decides nothing", suffix_decides_nothing)

            def route_is_recorded():
                recs, _ = st.load()
                roots = [r for r in recs if r["record"] == "node"
                         and r["type"] in R.ROOT_TYPES]
                missing = [r for r in roots if not R._p(r, "route")]
                return roots and not missing, \
                    f"{len(roots)} roots, all carrying the route they came by"
            case("the root records how it was read", route_is_recorded)

            def bytes_are_reachable():
                recs, _ = st.load()
                roots = [r for r in recs if r["record"] == "node"
                         and r["type"] in R.ROOT_TYPES]
                bad = []
                for root in roots:
                    blob = R.blob_of(recs, root["guid"])
                    if blob is None:
                        bad.append(root["guid"])
                        continue
                    stored = st.storage / R._p(blob, "stored_as")
                    if not stored.is_file():
                        bad.append(root["guid"])
                    elif hashlib.sha256(stored.read_bytes()).hexdigest() \
                            != R._p(blob, "bytes_sha256"):
                        bad.append(root["guid"])
                return roots and not bad, \
                    f"{len(roots)} documents, each reaching bytes that hash right"
            case("a document reaches its bytes through the graph",
                 bytes_are_reachable)

            def storage_name_is_not_the_original():
                recs, _ = st.load()
                # v0.2.14: a delegated fragment's `original_name` is null —
                # it has no filename of its own to keep an extension from
                # (`docs/version-decisions.md`, "the recursion made explicit") — so
                # this guarantee is only about blobs that had one.
                blobs = [r for r in recs if r["record"] == "node"
                         and r["type"] == "blob"
                         and R._p(r, "original_name") is not None]
                same = [b for b in blobs
                        if R._p(b, "stored_as") == R._p(b, "original_name")]
                kept = [b for b in blobs
                        if Path(R._p(b, "stored_as")).suffix
                        == Path(R._p(b, "original_name")).suffix]
                return blobs and not same and len(kept) == len(blobs), \
                    f"{len(blobs)} blobs stored under a guid, extension kept"
            case("storage names are minted, extensions survive",
                 storage_name_is_not_the_original)

            def nothing_written_on_a_bad_batch():
                # The first file is a real pandoc AST and would ingest fine on
                # its own; the second is markdown, which is not JSON. The
                # promise is that the *first* one does not land either — a
                # batch that half-lands cannot be re-run, because the half
                # that landed would come in again under fresh guids.
                before_g = len(list(st.graph.glob("*.jsonl")))
                before_s = len(list(st.storage.iterdir()))
                code, out = run("digest", "--as=pandoc-ast", "--mutability=immutable",
                                str(ast_file), str(note))
                after_g = len(list(st.graph.glob("*.jsonl")))
                after_s = len(list(st.storage.iterdir()))
                return (code == 1 and before_g == after_g
                        and before_s == after_s), \
                    "a batch with one bad file writes nothing at all"
            case("a batch is all or nothing", nothing_written_on_a_bad_batch)

            def directories_are_refused():
                sub = tmp / "adir"
                sub.mkdir(exist_ok=True)
                (sub / "x.md").write_text("# x\n")
                code, out = run("digest", "--as=notes", "--mutability=immutable", str(sub))
                return code == 1 and "directory" in out and "*" in out, \
                    "a directory is refused, pointing at the shell's glob"
            case("directories are refused, not walked", directories_are_refused)

            def duplication_is_reported():
                run("digest", "--as=notes", "--mutability=immutable", str(note))
                code, out = run("digest", "--as=notes", "--mutability=immutable",
                                str(note))
                recs, _ = st.load()
                sha = hashlib.sha256(note.read_bytes()).hexdigest()
                blobs = [r for r in recs if r["record"] == "node"
                         and r["type"] == "blob"
                         and R._p(r, "bytes_sha256") == sha]
                return code == 0 and len(blobs) >= 2 and "already" in out, \
                    f"{len(blobs)} blobs for one file, and it said so"
            case("the same bytes twice are reported, not merged",
                 duplication_is_reported)

            def names_are_independent():
                # Storage and graph names must not be derivable from each
                # other, or something will eventually derive one from the
                # other — which is suffix routing wearing a different hat.
                recs, _ = st.load()
                stored = {Path(R._p(r, "stored_as")).stem for r in recs
                          if r["record"] == "node" and r["type"] == "blob"}
                graph = {f.stem for f in st.graph.glob("*.jsonl")}
                return stored and graph and not (stored & graph), \
                    f"{len(stored)} blobs, {len(graph)} graph files, no shared name"
            case("storage and graph names never coincide", names_are_independent)

            def ast_route_matches_the_reader():
                # `pandoc-ast` is `notes` with the reading step removed, so
                # feeding it the AST that `notes` would have produced must give
                # the same graph. Guids differ — they are minted — so the
                # comparison is over record hashes, which are the identity of
                # what was recorded rather than of when it was recorded. Both
                # routes go through `ast_to_records`, which stamps
                # `record_hash` unconditionally, so every node contributes —
                # not only the ones with content of their own.
                recs, _ = st.load()

                def hashes(route, name):
                    # The root itself is excluded: its own params carry
                    # `route` and `source`, which differ by construction
                    # between the two routes, so its `record_hash` legitimately
                    # differs too. Everything *beneath* the root — including
                    # container nodes now that the hash is unconditional —
                    # must still match, because both routes end up feeding the
                    # same AST into the same `ast_to_records`.
                    root = next(r for r in recs if r["record"] == "node"
                                and R._p(r, "route") == route
                                and R._p(r, "source") == name)
                    g = R.Graph(recs)
                    out, stack = [], list(g.children(root["guid"]))
                    while stack:
                        n = g.nodes[stack.pop()]
                        out.append(n["record_hash"])
                        stack += g.children(n["guid"])
                    return sorted(out)

                a = hashes("notes", note.name)
                b = hashes("pandoc-ast", ast_file.name)
                return a and a == b, \
                    f"{len(a)} hashed blocks, identical either way"
            case("pandoc-ast is the reader minus the reading",
                 ast_route_matches_the_reader)

            def awkward_names_are_still_files():
                # A name beginning with a dash reached pandoc as a flag:
                # `-dash.md` parsed as `-d ash.md`, and the failure surfaced as
                # a pandoc error about a file nobody had named. Paths are
                # resolved before pandoc sees them, and `--` ends the options.
                dash = tmp / "-dash.md"
                dash.write_text("# t\n\npara\n")
                spaced = tmp / "two words.md"
                spaced.write_text("# t\n\npara\n")
                bare = tmp / "noext"
                bare.write_text("# t\n\npara\n")
                # Relative on purpose: an absolute path already begins with a
                # slash, so it can never be mistaken for a flag and would not
                # exercise the bug. `Path("./-dash.md")` normalises to
                # `-dash.md`, which is exactly what reached pandoc.
                a, _ = run("digest", "--as=notes", "--mutability=immutable",
                           "./-dash.md")
                b, _ = run("digest", "--as=notes", "--mutability=immutable",
                           "--", "-dash.md")
                c, _ = run("digest", "--as=notes", "--mutability=immutable",
                           str(spaced), str(bare))
                recs, _ = st.load()
                stored = {R._p(r, "stored_as") for r in recs
                          if r["record"] == "node" and r["type"] == "blob"}
                # A source with no extension is stored under a bare guid, and
                # that is fine: the extension is decoration, never a fallback.
                bareblob = any("." not in n for n in stored)
                return a == b == c == 0 and bareblob, \
                    "dashes, spaces and no extension at all"
            case("an awkward filename is still just a filename",
                 awkward_names_are_still_files)

            def sidechains_are_followed():
                # The one place digest reads a file it was not handed. Allowed
                # because it is not a guess: the parent's own log names the
                # agent, and the agent's turns are in a file named after it.
                sub = tmp / "sc"
                sub.mkdir(exist_ok=True)
                code, out = run("digest", "--as=claude-code-transcript",
                                "--mutability=append-only", str(SIDECHAIN))
                st2 = S.Store(tmp)
                recs, _ = st2.load()
                roots = [r for r in recs if r["record"] == "node"
                         and r["type"] == "session"
                         and R._p(r, "source", "").startswith(
                             ("sidechain-parent", "agent-"))]
                launched = [r for r in recs if r["record"] == "edge"
                            and r["type"] == "launched"]
                # the parent and its one subagent, joined
                return (code == 0 and len(roots) == 2 and len(launched) == 1
                        and "named by" in out), \
                    f"{len(roots)} transcripts, {len(launched)} launched edge"
            case("a transcript's subagents come with it",
                 sidechains_are_followed)

            def the_join_is_ground_truth():
                # The edge is an equality between two things already in the
                # graph — the sidecar's toolUseId and a stored toolcall id —
                # not an inference from filenames or ordering.
                recs, _ = S.Store(tmp).load()
                nodes = {r["guid"]: r for r in recs if r["record"] == "node"}
                edge = next(r for r in recs if r["record"] == "edge"
                            and r["type"] == "launched")
                call, child = nodes[edge["source"]], nodes[edge["destination"]]
                return (call["type"] == "toolcall"
                        and call["params"]["name"] == "Agent"
                        and child["type"] == "session"
                        and call["params"]["tool_use_id"]
                        == R._p(child, "agent")["toolUseId"]
                        and edge["layer"] == "agent"), \
                    "toolcall id == sidecar toolUseId, in its own layer"
            case("the subagent join is an equality, not a guess",
                 the_join_is_ground_truth)

            def no_follow_stops_it():
                other = tmp / "nf"
                other.mkdir(exist_ok=True)
                here2 = Path.cwd()
                os.chdir(other)
                try:
                    # `--nested`: `tmp` is already a base, and this case
                    # needs an isolated one to count roots in. Checked,
                    # because a refused init here would leave the digest
                    # below writing into `tmp`'s base — which already has
                    # sessions, so `len(roots) == 1` would fail for a reason
                    # that has nothing to do with `--no-follow`.
                    assert run("init", "--nested")[0] == 0, \
                        "nested init refused"
                    code, out = run("digest", "--as=claude-code-transcript",
                                    "--mutability=append-only", "--no-follow",
                                    str(SIDECHAIN))
                    recs, _ = S.Store(other).load()
                finally:
                    os.chdir(here2)
                roots = [r for r in recs if r["record"] == "node"
                         and r["type"] == "session"]
                launched = [r for r in recs if r["record"] == "edge"
                            and r["type"] == "launched"]
                return code == 0 and len(roots) == 1 and not launched, \
                    "--no-follow digests exactly the file it was given"
            case("following references can be turned off", no_follow_stops_it)

            def a_missing_referral_is_not_fatal():
                # A transcript copied out of ~/.claude without its subagents/
                # directory is an ordinary thing to digest. Refusing it would
                # break the common case for the sake of the rare one.
                lone = tmp / "lonely.jsonl"
                lone.write_bytes(SIDECHAIN.read_bytes())
                code, out = run("digest", "--as=claude-code-transcript",
                                "--mutability=append-only", str(lone))
                return code == 0 and "not here" in out, \
                    "a named file that is absent is reported and skipped"
            case("a referenced file that is gone is reported, not fatal",
                 a_missing_referral_is_not_fatal)

            def same_basename_distinguishable():
                # The whole reason `imported_from` exists, stated as the case
                # that defeated the old record: two files named README.md in
                # two directories. `original_name` is a basename and cannot
                # tell them apart, so before v0.3.2 the graph held two blobs
                # that were indistinguishable in everything but their bytes —
                # and two README files with the *same* bytes would have been
                # indistinguishable outright. That was survivable while a base
                # was one project's `.compost/`, because the directory was the
                # context; a central base has no such context.
                for sub, body in (("one", "# One\n\nthe first readme\n"),
                                  ("two", "# Two\n\nthe second readme\n")):
                    dd = tmp / "same" / sub
                    dd.mkdir(parents=True, exist_ok=True)
                    (dd / "README.md").write_text(body)
                paths = sorted((tmp / "same").glob("*/README.md"))
                code, _ = run("digest", "--as=notes",
                              "--mutability=immutable",
                              *[str(p) for p in paths])
                recs, _ = st.load()
                blobs = [r for r in recs if r["record"] == "node"
                         and r["type"] == "blob"
                         and R._p(r, "original_name") == "README.md"]
                froms = {R._p(b, "imported_from") for b in blobs}
                return (code == 0 and len(blobs) == 2
                        and froms == {str(p.resolve()) for p in paths}), \
                    f"one basename, {len(froms)} paths, both recoverable"
            case("two files with one basename stay distinguishable",
                 same_basename_distinguishable)

            def imported_from_was_true_when_written():
                # Absolute always; checked against the bytes only where the
                # path still resolves. This is audit metadata and not a
                # locator — `stored_as` is the locator — so a file that has
                # since moved or gone is **not** a defect and must not fail
                # this. What would be a defect is a path that was never right
                # in the first place, and that is what the sha comparison
                # catches while the file is still there to compare against.
                recs, _ = st.load()
                file_blobs = [r for r in recs if r["record"] == "node"
                              and r["type"] == "blob"
                              and R._p(r, "original_name") is not None]
                bad = []
                for b in file_blobs:
                    pth = R._p(b, "imported_from")
                    if pth is None or not Path(pth).is_absolute():
                        bad.append((b["guid"], "absent or relative"))
                        continue
                    at = Path(pth)
                    if not at.exists():
                        continue
                    sha_now = hashlib.sha256(at.read_bytes()).hexdigest()
                    if sha_now != R._p(b, "bytes_sha256"):
                        bad.append((b["guid"], "bytes there do not match"))
                return bool(file_blobs) and not bad, \
                    f"{len(file_blobs)} file blobs, every path absolute " \
                    f"and agreeing with the bytes it names"
            case("a blob records where its bytes were read from",
                 imported_from_was_true_when_written)

            def a_fragment_claims_no_path():
                # A delegated fragment (v0.2.14) never had a filename —
                # `original_name` is null for exactly that reason — and it is
                # addressed by a JSON Pointer into its parent instead. Giving
                # it its parent's path would be a locator pointing at the
                # wrong bytes, which is worse than no locator at all.
                recs, _ = st.load()
                frags = [r for r in recs if r["record"] == "node"
                         and r["type"] == "blob"
                         and R._p(r, "original_name") is None]
                bad = [f["guid"] for f in frags
                       if "imported_from" in (f.get("params") or {})]
                return bool(frags) and not bad, \
                    f"{len(frags)} delegated fragments, none claiming a path"
            case("a delegated fragment records no path, having none",
                 a_fragment_claims_no_path)

            def base_still_checks():
                code, _ = run("check")
                return code == 0, "everything ingested above checks clean"
            case("a digested base checks clean", base_still_checks)
        finally:
            os.chdir(here)

    for ok, name, detail in results:
        print(f"  {'pass' if ok else 'FAIL'}  {name:<52} {detail}")
    bad = sum(1 for ok, _, _ in results if not ok)
    print(f"\n{len(results) - bad}/{len(results)} ingestion guarantees hold")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
