# Changelog

All notable changes to Clueless are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) as interpreted in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

## [Unreleased]

## [0.1.0] - 2026-07-27

First release.

### Added

- `skills/clueless/SKILL.md` — the seven-rule teaching method: ground before explaining, tune the
  altitude, explain connections, explain consequences, frame for defense, stay digestible, be
  honest and kind. User-invocable as `/clueless`.
- `skills/clueless/references/worked-example.md` — a full before/after transcript on a Python
  token-bucket limiter, loaded on demand rather than on every activation.
- Claude Code plugin packaging via `.claude-plugin/plugin.json` and `marketplace.json`.
- `AGENTS.md` — condensed always-on ruleset for agents that read `AGENTS.md`.
- `scripts/validate_skills.py` and a CI workflow that fail on invalid frontmatter YAML,
  name/folder drift, an over-budget `SKILL.md`, or dead relative links.
- `CONTRIBUTING.md`, issue forms, and a PR template.

[Unreleased]: https://github.com/RandilFdo/Clueless/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/RandilFdo/Clueless/releases/tag/v0.1.0
