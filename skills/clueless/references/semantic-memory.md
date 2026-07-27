# Semantic memory: capture at write time, explain later

## Why this exists at all

The obvious reason is cost. If the tricky parts were written down while the code was being written, explaining it later does not mean re-reading the whole codebase.

The real reason is better than that, and it is the reason to get this right.

**At write time the model knows things that are gone forever afterwards.** It knows what it considered and rejected. It knows which line it hesitated over. It knows that the dict was chosen over a list because of a lookup in a hot loop, that the timeout was set to five seconds because the upstream service p99 is three, that the guard clause exists because of an edge case it hit while testing.

None of that is recoverable from the finished file. A later reader, human or model, can only reconstruct a *plausible* rationale. Plausible reconstruction that sounds confident is exactly the failure rule 1 exists to prevent, and it is the worst possible thing to hand someone walking into a viva.

So the memory is not a cache. It is a record of reasoning that would otherwise be lost.

## When to capture

Whenever the user picks **write now, explain later**, and silently. Do not narrate the capture, do not show the file, do not slow down the coding. They chose this path to avoid being taught while they are busy. Respect that completely.

At the end, one line: `Captured 9 notes for later. Run /clueless explain when you want them.`

## Where it lives

```
.clueless/memory/<path>.md      mirrors the source tree, one file per source file
```

So `src/limiter.py` produces `.clueless/memory/src/limiter.py.md`.

**Decide with the user whether `.clueless/` is committed.** Committed, it is genuine onboarding value for a team, and the next person to touch the file gets the reasoning behind it. Uncommitted, it stays private. It is also a written record that a model wrote the code, which for coursework may be exactly the disclosure an institution wants, or may be something the user would rather choose deliberately than by accident. Ask once, do not decide for them.

## Format

````markdown
---
clueless-memory: 1
source: src/limiter.py
language: python
captured: 2026-07-27T09:14:00Z
mode: write-now-explain-later
---

# src/limiter.py

## Orientation

Token bucket rate limiter used by the HTTP layer. Config is read once at import,
each TokenBucket refills lazily on access, and server.py turns a False into a 429.
Three moving parts: module config load, constructor, allow().

## Entries

### E1: module-level config load

- anchor: `_CFG = load_config()`
- symbol: `<module>`
- lines: 4
- sha: `a1b2c3d4`
- kind: decision, question-prone
- confidence: verified

**What it does.** Calls `load_config()` once, at import, and binds the result to a module-level name.

**Considered and rejected.** Loading inside `__init__`, which would pick up config changes per instance but costs a file read per object. Passing config in as a constructor argument, which is cleaner for tests but adds wiring at every call site.

**Why this one.** The limiter is constructed once per process at startup, so per-instance freshness buys nothing and the import-time read is paid once.

**Breaks if changed.** Move it into `__init__` and every `TokenBucket()` hits the disk. Delete it and line 8 raises `NameError` at import, so the server dies at startup rather than at first request.

**Connects.** `config.yaml` to `app/config.py:22` to here, then read at line 8.

**Likely question.** "When is the config read, and what happens if it changes while running?"
**Answer.** "Once, at import. Changes need a restart. That was the trade for a cheap request path."
````

## The fields, and why each one is there

| Field | Purpose |
|---|---|
| `anchor` | The literal line, for finding it again and for showing the user what is being discussed |
| `symbol` | The enclosing function or class. Line numbers move; symbol names mostly do not |
| `lines` | Advisory only, correct at capture time. Never trust it later |
| `sha` | First 8 hex of sha256 over the anchored region with whitespace normalised. This is the staleness check |
| `kind` | `decision`, `tricky`, `question-prone`, `connection`, `consequence`, `gotcha`. Lets `/clueless explain --tricky` filter |
| `confidence` | `verified` when the model wrote the line and knows why. `inferred` when it is reading someone else's code and reconstructing. **Never blur these two.** |
| Considered and rejected | The irrecoverable part. If you write nothing else, write this |
| Breaks if changed | Rule 4, captured while the consequence is still obvious |
| Connects | Rule 3, cheapest to record now while the surrounding files are already in context |
| Likely question and answer | Rule 5, and the seed for mentor mode later |

## What to capture, and what not to

Capture what is **not derivable from the code**:

- every non-obvious choice, and what lost to it
- anything you hesitated over
- anything a reviewer would circle: magic numbers, defaults, ordering, error handling, concurrency, anything with a comment explaining itself
- cross-file relationships that the file itself does not show
- known limitations, corners cut, and the reason
- bugs or smells you noticed but were not asked to fix

Do **not** capture what the code already says. Do not restate what a line does when the line is self-evident. Do not paraphrase the file back. The code is still on disk. Duplicating it doubles the cost and buys nothing, and a bloated memory file defeats the entire purpose.

Rough calibration: one entry per non-obvious decision, typically 5 to 15 entries for a few hundred lines. If you are writing forty entries for one file, you are transcribing rather than capturing.

**Coverage matters more than brevity when the two conflict.** A missed tricky line is a question the user cannot answer in the room. When unsure, capture it.

## Explaining from memory, without lying

This is the part that must not be got wrong. **A stale memory explained confidently is worse than no memory at all**, and the code will have changed, because people keep working after the deadline.

The protocol at `/clueless explain` time:

1. **Read the memory file.** Cheap.
2. **Verify each entry you are about to use.** Find the `symbol`, hash the anchored region, compare to `sha`. Read only those regions, not the whole file. Run `scripts/clueless_memory.py verify` if it is available, since a script does this far more cheaply and reliably than reading and diffing by hand.
3. **On a match**, explain from the memory. This is the fast, cheap path, and the reasoning in it is real rather than reconstructed.
4. **On a mismatch**, say so plainly, then re-read that region and explain it fresh:
   > "This changed since I wrote the note. The note said the bucket was capped at `burst`; the current line caps at `burst * 2`. Let me read it again rather than tell you something out of date."
   Then update the entry.
5. **If a symbol has vanished**, say that too, and drop the entry.
6. **Never present an `inferred` entry as `verified`.** If the note was reconstructed from someone else's code, the explanation says so.

You still read code at explain time. The difference is that you read to **verify** rather than to **derive**, which is a targeted read of a few anchored regions instead of an exhaustive one. That is where the saving actually comes from, and it is an honest saving rather than a shortcut.

## Explain-time flow

`/clueless explain` starts by asking for a depth, exactly like a normal session, since the person asking for the explanation on Wednesday night is in a different state from the person who was shipping on Monday.

Then run the ordinary walkthrough, except that the reasoning is already there. Sections come from entries. Rule 3, 4 and 5 material is prefilled. Mentor mode gets its questions from the `Likely question` fields, which makes the quiz sharper than one invented cold, because these are the questions the model knew were coming while it was writing the code.

## Failure modes to watch

- **A too-thin memory.** The user asks about line 40 and there is no entry. Say so, read the code, explain it fresh. Do not bluff, and add the entry.
- **A memory that drifted entirely.** More than roughly a third of entries stale means the file has been substantially rewritten. Say that, and offer a fresh full pass rather than patching note by note.
- **Capturing under a different task.** If the user later edits the same file in a normal session, the memory silently goes stale. Re-capture on edit where practical.
- **Over-trusting your own note.** The note is evidence, not scripture. If the code contradicts it, the code is right.
