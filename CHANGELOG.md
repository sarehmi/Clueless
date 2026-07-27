# Changelog

All notable changes to Clueless are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) as interpreted in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

## [Unreleased]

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
