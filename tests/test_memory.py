#!/usr/bin/env python3
"""Regression tests for scripts/clueless_memory.py.

The behaviour under test is the one the whole write-now-explain-later mode rests on:
a note whose code has changed must be reported stale, and a note whose code has only
been reformatted must not be. A false "fresh" means explaining something untrue to
someone about to walk into a viva. A false "stale" means paying to re-read the file
every time anyone touches whitespace.

Run: python3 tests/test_memory.py
"""

import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "clueless_memory.py")

SOURCE = '''import time


class TokenBucket:
    def __init__(self, rate=None, burst=None):
        self.rate = rate
        self.burst = burst or self.rate

    def allow(self, cost=1.0):
        now = time.monotonic()
        self._tokens = min(self.burst, self._tokens + (now - self._last) * self.rate)
        self._last = now
        return self._tokens >= cost
'''

MEMORY = """---
clueless-memory: 1
source: src/limiter.py
language: python
captured: 2026-07-27T09:14:00Z
mode: write-now-explain-later
---

# src/limiter.py

## Entries

### E1: lazy refill

- anchor: `self._tokens = min(...)`
- symbol: `allow`
- lines: 9-13
- sha: `{sha_allow}`
- kind: tricky
- confidence: verified

### E2: constructor defaults

- anchor: `self.burst = burst or self.rate`
- symbol: `__init__`
- lines: 5-7
- sha: `{sha_init}`
- kind: gotcha
- confidence: verified
"""

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok    {name}")
    else:
        print(f"  FAIL  {name} {detail}")
        failures.append(name)


def run(*args, cwd=None):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd,
                          capture_output=True, text=True)


def sha_for(path, symbol):
    out = run("sha", path, symbol)
    assert out.returncode == 0, out.stderr
    return out.stdout.split("sha:")[1].split()[0]


def build(tmp, source=SOURCE):
    src = os.path.join(tmp, "src")
    mem = os.path.join(tmp, ".clueless", "memory", "src")
    os.makedirs(src, exist_ok=True)
    os.makedirs(mem, exist_ok=True)
    source_path = os.path.join(src, "limiter.py")
    with open(source_path, "w") as fh:
        fh.write(source)
    with open(os.path.join(mem, "limiter.py.md"), "w") as fh:
        fh.write(MEMORY.format(sha_allow=sha_for(source_path, "allow"),
                               sha_init=sha_for(source_path, "__init__")))
    return source_path


def main():
    print("clueless_memory tests")

    # 1. Untouched code: every entry fresh, exit 0.
    with tempfile.TemporaryDirectory() as tmp:
        build(tmp)
        out = run("verify", "--root", tmp)
        check("unchanged code verifies clean", out.returncode == 0, out.stdout)
        check("both entries reported fresh", "2/2 entries fresh" in out.stdout, out.stdout)

    # 2. Semantic change: that entry stale, the untouched one still fresh.
    with tempfile.TemporaryDirectory() as tmp:
        path = build(tmp)
        text = open(path).read().replace("min(self.burst,", "min(self.burst * 2,")
        open(path, "w").write(text)
        out = run("verify", "--root", tmp)
        check("changed code exits non-zero", out.returncode == 1, out.stdout)
        check("changed entry marked STALE", "STALE E1" in out.stdout, out.stdout)
        check("untouched entry stays fresh", "ok   E2" in out.stdout, out.stdout)

    # 3. Reformat only: nothing may go stale, or every reformat costs a full re-read.
    with tempfile.TemporaryDirectory() as tmp:
        path = build(tmp)
        text = open(path).read()
        text = text.replace("    def allow(self, cost=1.0):", "    def allow(self, cost=1.0):    ")
        text = text.replace("        now = time.monotonic()", "\n        now = time.monotonic()")
        open(path, "w").write(text)
        out = run("verify", "--root", tmp)
        check("whitespace-only change stays fresh", out.returncode == 0, out.stdout)

    # 4. Deleted symbol: reported gone rather than silently passing.
    with tempfile.TemporaryDirectory() as tmp:
        path = build(tmp)
        text = open(path).read()
        open(path, "w").write(text[:text.index("    def allow")])
        out = run("verify", "--root", tmp)
        check("deleted symbol reported GONE", "GONE E1" in out.stdout, out.stdout)

    # 5. Deleted source file: reported, not crashed on.
    with tempfile.TemporaryDirectory() as tmp:
        path = build(tmp)
        os.remove(path)
        out = run("verify", "--root", tmp)
        check("missing source file handled", out.returncode == 1 and "gone" in out.stdout.lower(),
              out.stdout)

    # 6. No memory yet: exit 0 with a plain message, since this is the normal first state.
    with tempfile.TemporaryDirectory() as tmp:
        out = run("verify", "--root", tmp)
        check("absent memory dir is not an error", out.returncode == 0, out.stdout)

    # 7. JSON output stays parseable, since the skill may read it back.
    with tempfile.TemporaryDirectory() as tmp:
        build(tmp)
        out = run("verify", "--root", tmp, "--json")
        import json
        try:
            data = json.loads(out.stdout)
            check("json output parses", data["counts"]["fresh"] == 2, out.stdout)
        except (ValueError, KeyError) as exc:
            check("json output parses", False, str(exc))

    print(f"\n{len(failures)} failure(s)" if failures else "\nall memory tests passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
