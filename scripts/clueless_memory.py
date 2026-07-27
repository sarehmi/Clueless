#!/usr/bin/env python3
"""Verify a Clueless semantic memory against the code it describes.

Run this inside a user's project at `/clueless explain` time, before explaining
anything from memory. It answers one question cheaply and deterministically:
has the code moved since these notes were written?

Explaining from a stale note is the worst failure this skill has, because it is
confident and wrong at exactly the moment someone is about to repeat it to a
reviewer. A hash comparison costs nothing and removes the guesswork.

    python3 clueless_memory.py verify [--dir .clueless/memory] [--json]
    python3 clueless_memory.py sha <file> <symbol>

Exit codes: 0 all entries fresh, 1 at least one stale or missing, 2 bad usage.
"""

import argparse
import hashlib
import json
import os
import re
import sys

MEMORY_DIR = os.path.join(".clueless", "memory")

FIELD = re.compile(r"^-\s*(anchor|symbol|lines|sha|kind|confidence)\s*:\s*(.+?)\s*$", re.M)
ENTRY_HEAD = re.compile(r"^###\s+(\S+?):?\s+(.*)$", re.M)
FRONT_SOURCE = re.compile(r"^source:\s*(.+?)\s*$", re.M)

FRESH, STALE, MISSING, NO_ANCHOR = "fresh", "stale", "missing", "no-anchor"


def normalise(text):
    """Whitespace-insensitive so reformatting alone never reads as a code change."""
    return "\n".join(" ".join(line.split()) for line in text.splitlines() if line.strip())


def sha_of(text):
    return hashlib.sha256(normalise(text).encode("utf-8")).hexdigest()[:8]


def find_symbol_body(source_text, symbol):
    """Locate a symbol's body without a per-language parser.

    Finds the declaration line by name, then takes lines until the indentation
    returns to the declaration's own level. Works for indentation-scoped languages
    directly and for brace languages well enough to anchor a hash, which is all
    that is needed here. Returns (body_text, start_line) or (None, None).
    """
    if not symbol or symbol in ("<module>", "module"):
        return source_text, 1

    name = symbol.split(".")[-1].strip("`")
    lines = source_text.splitlines()
    pattern = re.compile(r"\b" + re.escape(name) + r"\b\s*[\(:=]")

    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "//", "*")):
            continue
        if not pattern.search(line):
            continue

        indent = len(line) - len(line.lstrip())
        body = [line]
        for follow in lines[i + 1:]:
            if not follow.strip():
                body.append(follow)
                continue
            if len(follow) - len(follow.lstrip()) <= indent:
                break
            body.append(follow)
        return "\n".join(body), i + 1

    return None, None


def parse_entries(text):
    """Split a memory file into entries, keeping each one's declared fields."""
    entries = []
    heads = list(ENTRY_HEAD.finditer(text))
    for n, head in enumerate(heads):
        chunk = text[head.end():heads[n + 1].start() if n + 1 < len(heads) else len(text)]
        fields = {k: v for k, v in FIELD.findall(chunk)}
        entries.append({
            "id": head.group(1),
            "title": head.group(2).strip(),
            "symbol": fields.get("symbol", "").strip("`"),
            "sha": fields.get("sha", "").strip("`"),
            "anchor": fields.get("anchor", "").strip("`"),
            "lines": fields.get("lines", ""),
            "confidence": fields.get("confidence", ""),
        })
    return entries


def check_memory_file(path, root):
    text = open(path, encoding="utf-8").read()
    match = FRONT_SOURCE.search(text)
    if not match:
        return None, [{"id": "-", "state": NO_ANCHOR, "note": "no 'source:' in frontmatter"}]

    source = match.group(1).strip()
    source_path = os.path.join(root, source)
    if not os.path.isfile(source_path):
        return source, [{"id": "-", "state": MISSING, "note": f"source file gone: {source}"}]

    source_text = open(source_path, encoding="utf-8").read()
    results = []
    for entry in parse_entries(text):
        if not entry["sha"]:
            results.append({**entry, "state": NO_ANCHOR, "note": "entry has no sha, cannot verify"})
            continue

        body, start = find_symbol_body(source_text, entry["symbol"])
        if body is None:
            results.append({**entry, "state": MISSING,
                            "note": f"symbol '{entry['symbol']}' not found in {source}"})
            continue

        actual = sha_of(body)
        if actual == entry["sha"]:
            results.append({**entry, "state": FRESH, "line": start})
        else:
            results.append({**entry, "state": STALE, "line": start,
                            "note": f"sha {entry['sha']} -> {actual}, re-read before explaining"})
    return source, results


def cmd_verify(args):
    root = os.path.abspath(args.root)
    directory = os.path.join(root, args.dir)
    if not os.path.isdir(directory):
        print(f"no memory directory at {args.dir}. Nothing captured yet.")
        return 0

    files = [os.path.join(dp, f)
             for dp, _, fns in os.walk(directory)
             for f in sorted(fns) if f.endswith(".md")]
    if not files:
        print(f"no memory files in {args.dir}")
        return 0

    report, counts = [], {FRESH: 0, STALE: 0, MISSING: 0, NO_ANCHOR: 0}
    for path in sorted(files):
        source, results = check_memory_file(path, root)
        report.append({"memory": os.path.relpath(path, root), "source": source, "entries": results})
        for r in results:
            counts[r["state"]] = counts.get(r["state"], 0) + 1

    if args.json:
        print(json.dumps({"counts": counts, "files": report}, indent=2))
    else:
        for f in report:
            print(f"\n{f['source']}  ({f['memory']})")
            for r in f["entries"]:
                mark = {FRESH: "ok  ", STALE: "STALE", MISSING: "GONE", NO_ANCHOR: "?   "}[r["state"]]
                note = f"  {r['note']}" if r.get("note") else ""
                print(f"  {mark} {r['id']:<4} {r.get('title','')[:52]}{note}")

        total = sum(counts.values())
        print(f"\n{counts[FRESH]}/{total} entries fresh", end="")
        if counts[STALE]:
            print(f", {counts[STALE]} stale", end="")
        if counts[MISSING]:
            print(f", {counts[MISSING]} gone", end="")
        print()
        if counts[STALE] or counts[MISSING]:
            print("\nRe-read the stale regions before explaining them. Do not explain from a stale note.")
        if total and counts[STALE] + counts[MISSING] > total / 3:
            print("More than a third has drifted. Offer a fresh pass instead of patching notes.")

    return 1 if counts[STALE] or counts[MISSING] else 0


def cmd_sha(args):
    """Print the sha to record when capturing an entry."""
    text = open(args.file, encoding="utf-8").read()
    body, start = find_symbol_body(text, args.symbol)
    if body is None:
        print(f"symbol '{args.symbol}' not found in {args.file}", file=sys.stderr)
        return 1
    print(f"sha: {sha_of(body)}   lines: {start}-{start + len(body.splitlines()) - 1}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd")

    # --root lives on the subcommand only. A copy on the top-level parser would be
    # silently overwritten by the subparser's default, which is worse than absent.
    verify = sub.add_parser("verify", help="check every memory entry against current code")
    verify.add_argument("--dir", default=MEMORY_DIR)
    verify.add_argument("--json", action="store_true")
    verify.add_argument("--root", default=".", help="project root (default: cwd)")
    verify.set_defaults(func=cmd_verify)

    sha = sub.add_parser("sha", help="compute the sha for one symbol, when capturing")
    sha.add_argument("file")
    sha.add_argument("symbol")
    sha.set_defaults(func=cmd_sha)

    args = parser.parse_args()
    if not args.cmd:
        parser.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
