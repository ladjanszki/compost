#!/usr/bin/env python3
"""
cli.py — the `compost` command.

A thin dispatcher and nothing more. Each subcommand lives with the code it
drives, so this file has no logic to get wrong: `store` owns the base,
`views` owns rendering. Adding a subcommand here should never mean adding
behaviour here.

    compost init [DIR]      create a base
    compost digest --as=R FILE...  ingest, by a named route
    compost ls              list what is loaded
    compost check           verify the graph
    compost layer NAME      derive records from the base itself, e.g. citations
    compost lookup HANDLE   print the node a handle names, and what cites it
    compost render          generate the three views
    compost draw [ROOT]     generate a Graphviz picture of the base, or ROOT
    compost serve [-p N]    hand the HTML view to a browser
    compost version         print the version

`--base=DIR` names the base explicitly, for any subcommand but `init`. It is
a flag and not an environment variable on purpose: the man page promises a
base cannot be half-configured, and an exported variable is exactly that.

`docs/man-compost.md` is the full description and is kept honest by being
verified against this program rather than written from memory.
"""
import sys

from . import __version__

USAGE = """usage: compost <command> [args]

  init [DIR]      create a base in DIR, or here
  digest FILE...  ingest via --as=<route>; --as alone lists the routes
  ls              list loaded graph files and counts
  check           verify the graph, non-zero if it fails
  layer NAME      derive records from the base, e.g. `layer citation`;
                  bare `layer` lists what can be built
  lookup HANDLE   print the node a handle names, and what cites it
  render          generate views/default-{djot,html,md}
  draw [ROOT]     generate graphviz/graph.{dot,svg} for the whole base, or
                  the subgraph under ROOT; --engine picks dot|twopi|sfdp
  serve [-p N]    serve the HTML view on 127.0.0.1:7373
  version         print the version

A base is found by walking up to the nearest .compost/ directory;
--base=DIR names one explicitly instead, for every subcommand but init.
The route a source is read by is always named, never inferred from its
suffix: `compost digest --as` lists what is available."""


def _take_base(argv: list) -> tuple[list, str | None, str | None]:
    """Strip `--base=DIR` from argv. Returns (argv, base, error).

    **`--base=DIR` only; a bare `--base DIR` is refused.** The two-token form
    would consume the next argument, and the one subcommand that takes a glob
    of filenames is `digest` — so `--base notes.md other.md` would silently
    eat a file nobody meant to lose. The `=` form cannot, which puts this flag
    in the same family as `--as=`, `--mutability=` and `--updates=`, the other
    flags that share a command line with filenames.
    """
    out, base, err = [], None, None
    for a in argv:
        if a.startswith("--base="):
            base = a.split("=", 1)[1]
            if not base:
                err = "--base= needs a directory"
        elif a == "--base":
            err = "--base needs its value attached: --base=DIR"
        else:
            out.append(a)
    return out, base, err


def main(argv=None) -> int:
    argv = list(sys.argv if argv is None else argv)
    argv, base, err = _take_base(argv)
    if err:
        print(f"  {err}")
        return 2
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(USAGE)
        return 0 if len(argv) > 1 else 2

    cmd = argv[1]

    # Always set, never only when present: this module is imported once per
    # process and `cli.main` is called hundreds of times by the suites, so a
    # named base left behind would point the next call somewhere else.
    from . import store as _store
    _store.name_base(None if cmd == "init" else base)
    if base is not None and cmd == "init":
        # Two different directories named in one command, and no reading of
        # it is better than refusing: `init DIR` already says where.
        print("  --base cannot be given to init: it names an existing base, "
              "and `init [DIR]` says where to make a new one")
        return 2

    if cmd in ("version", "-V", "--version"):
        print(f"compost {__version__}")
        return 0

    if cmd == "render":
        from . import views
        return views.main(argv[1:])

    if cmd == "layer":
        from . import layers
        return layers.main(argv[1:])

    if cmd == "draw":
        from . import draw
        return draw.main(argv[1:])

    if cmd == "serve":
        from . import serve
        return serve.main(argv[1:])

    if cmd in ("init", "digest", "ls", "check", "lookup"):
        from . import store
        return store.main(argv)

    print(f"unknown command {cmd!r}\n")
    print(USAGE)
    return 2


if __name__ == "__main__":
    sys.exit(main())
