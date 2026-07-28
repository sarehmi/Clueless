# Changelog

All notable changes to Clueless are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) as interpreted in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

## [Unreleased]

### Added

- `docs/design-questions.md`, recording every hard question raised while building this with the
  answer underneath, marked Resolved, Accepted limitation or Open. Includes the two limitations
  knowingly lived with (a skill cannot be default behavior without a hook, and capture cannot be
  literally silent because the write is a visible tool call), and the questions still unanswered
  (who pays for capture, whether this beats the alternative at all, and the benchmark).
- The validator now link-checks all root, `docs/`, `examples/` and `.github/` markdown, so a doc
  nothing imports still cannot rot unnoticed.

## [0.2.0] - 2026-07-27

### Changed

- **Capture is now the default, not a choice.** On any code writing or editing task the skill
  writes at full speed and captures the semantic memory silently, then teaches only when asked.
  Nobody wants a lecture mid-deadline.
- **Rewrote how explanations are shaped**, which was the real quality problem. The old section
  template prescribed a paragraph per line followed by a block of ritual headings, and produced
  exactly that. Now: never narrate the skill or the method, one bullet per symbol rather than a
  paragraph per line, a one-sentence plain-English synthesis after decomposing, tables for
  repeated constructs instead of explaining the same thing eight times, connections and
  consequences woven in where they land, and a recap plus specific handoff closing each chunk.
- Documented two honest constraints: the memory write is a visible tool call, so "silent" means
  undiscussed rather than invisible; and the skill asks once whether `.clueless/` should be
  committed rather than deciding for the user.

## [0.1.0 additions carried forward]

### Added

- Three explicit depths, chosen at the start of every session and changeable mid-session:
  Simple (word by word), Standard (real terminology, taught as it comes up), and Deep
  (alternatives, trade-offs, and where the approach stops working).
- Mentor mode: a mock code review that quizzes the user with multiple-choice questions,
  escalating from what the code does to why it is built that way to what breaks if it changes.
  Explains why a wrong choice was tempting rather than only naming the right one, and ends with
  an honest readout of what to revise.
- `skills/clueless/references/mentor-mode.md`, covering question design, how to write
  distractors a real person would believe, and how to grade without discouraging anyone.
- Write-now-explain-later mode. Step 0 now asks *when* before *how deep*. Choosing "later"
  writes code at full speed while silently capturing a semantic memory of every non-obvious
  decision, cashed in afterwards with `/clueless explain`. The reason to capture at write time
  is fidelity rather than cost: what was considered and rejected is irrecoverable once the
  session ends, and reconstructing it later is exactly the confabulation rule 1 forbids.
- `skills/clueless/references/semantic-memory.md`, the memory format, what to capture, and the
  protocol that stops a stale note being explained as fact.
- `scripts/clueless_memory.py`, which anchors entries by symbol and hash so staleness is
  detected deterministically rather than promised. Whitespace-normalised, so reformatting does
  not trigger a false stale.
- `tests/test_memory.py`, run in CI, covering fresh, semantically changed, reformatted,
  deleted-symbol, deleted-file, absent-memory and JSON-output cases.
- Transparent wordmark in `assets/`, in a black variant for light backgrounds and a white one
  for dark, selected automatically in the README via `prefers-color-scheme`. Generated from
  `Design/Clueless.png` by `scripts/make_logo.py`, which uses the source luminance as the alpha
  channel so the antialiased curves and the question mark inside the C stay smooth.

### Changed

- Rule 2 is now "hold the chosen depth" rather than "tune the altitude", since the depth is
  chosen explicitly at Step 0 instead of being inferred.

## [0.1.0] - 2026-07-27

First release.

### Added

- `skills/clueless/SKILL.md`, the seven-rule teaching method: ground before explaining, hold the
  chosen depth, explain connections, explain consequences, frame for defense, stay digestible,
  be honest and kind. User-invocable as `/clueless`.
- `skills/clueless/references/worked-example.md`, a full before/after transcript on a Python
  token-bucket limiter, loaded on demand rather than on every activation.
- Claude Code plugin packaging via `.claude-plugin/plugin.json` and `marketplace.json`.
- `AGENTS.md`, a condensed always-on ruleset for agents that read `AGENTS.md`.
- `scripts/validate_skills.py` and a CI workflow that fail on invalid frontmatter YAML,
  name/folder drift, an over-budget `SKILL.md`, or dead relative links.
- `CONTRIBUTING.md`, issue forms, and a PR template.

[Unreleased]: https://github.com/RandilFdo/Clueless/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/RandilFdo/Clueless/releases/tag/v0.1.0
