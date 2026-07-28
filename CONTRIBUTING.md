# Contributing to Clueless

Thanks for helping. Clueless is a prompt, not a program, which means the review bar is about *teaching quality*, not code style.

## Setup

There is no build. Clone it, edit Markdown, run the validator:

```bash
pip install pyyaml
python3 scripts/validate_skills.py
```

CI runs exactly that on every PR. It checks that each `skills/*/SKILL.md`:

- has frontmatter that is **valid YAML**. The most common way to break a skill is an unquoted `something: something` inside a long `description`, which makes the whole file fail to load
- has a `name` that is lowercase kebab-case and **matches its folder name**
- has a substantial `description` containing quoted trigger phrases
- has a body **under 5000 tokens**
- has relative links that actually resolve

## Testing a change by hand

The validator can't tell you whether an explanation is any good. Before opening a PR, install your branch and use it on real code:

```bash
cp -r skills/clueless ~/.claude/skills/
```

Then run `/clueless` on a file you didn't write and check the output against the seven rules. Specifically: did it open the files it talked about, or did it pattern-match on names? That failure is invisible in a diff and obvious in a session.

## What makes a good PR

**Adding trigger phrases.** The `description` is the only thing that decides whether the skill activates. Real phrases people actually type are worth more than synonyms you invented. Say where you saw it used.

**Editing the method.** Read [docs/design-questions.md](docs/design-questions.md) first, since the question you are about to raise probably has an answer there, including the reasons some things are the way they are. The seven rules are the product. Changes to them need a reason grounded in a session that went wrong, not a preference. Include the transcript, or at least describe it.

**Adding examples.** See [examples/README.md](examples/README.md) for the bar.

**Keep SKILL.md lean.** It loads into context on every activation, so length is a real cost paid by every user on every use. New depth belongs in `skills/clueless/references/`, which loads only when needed. If a change pushes SKILL.md near the budget, move something out in the same PR.

## Two things that will get a PR sent back

**Explanations that assert instead of verify.** Rule 1 outranks everything else. Any wording that lets the model describe code it hasn't opened is a bug, however well it reads.

**Anything that makes the tone condescending.** The name points at the problem, never at the person. If a phrasing could land as "you should already know this", it doesn't ship. This is not a style preference. A learner who feels judged stops asking, and then the skill has failed at the only thing it does.

## Reporting a bad explanation

The most useful issue you can file: paste the code, what Clueless said, and what was actually true. Wrong explanations are the failure mode that matters most, and they're invisible unless someone reports them. Use the [wrong explanation](https://github.com/RandilFdo/Clueless/issues/new?template=wrong-explanation.yml) form.

## Project conventions

### Branches and commits

Work on a branch off `main`, named `type/short-description`, one of `fix/`, `feat/`, `docs/`, `example/`, `chore/`. `main` is protected by CI; everything lands via PR.

Commit subjects are imperative and lowercase after the type prefix: `fix: stop asserting import behavior without reading the module`. Keep the subject under 72 characters and put the reasoning in the body.

### Versioning

Semantic versioning, interpreted for a skill rather than a library, so the "API" is the behaviour a user depends on:

- **major**: the method changes in a way that makes sessions materially different. Dropping or replacing one of the seven rules.
- **minor**: new modes, new trigger phrases, new references or examples, new tooling.
- **patch**: corrections to explanations, typos, tightened wording, CI fixes.

Three files carry the version and must agree: `.claude-plugin/plugin.json`, `CHANGELOG.md`, and the git tag.

### Releasing

1. Move `[Unreleased]` entries into a new version heading in `CHANGELOG.md`.
2. Bump `version` in `.claude-plugin/plugin.json`.
3. `python3 scripts/validate_skills.py`
4. `claude plugin tag`, which creates the `clueless--v{version}` tag and validates that `plugin.json` and the marketplace entry agree on the version.
5. Push the tag. Anyone who ran `/plugin marketplace add RandilFdo/Clueless` picks it up on update.

### Labels

`wrong-explanation` is the priority label, because it means someone was told something untrue about their code. `triggering` covers activation problems, `enhancement` new capability, `good first issue` a scoped starting point, `method` anything touching the seven rules (highest review bar), `tokens` changes that affect what every user pays per session.

## Code of Conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md). Short version: no one here is expected to already know it, and condescension toward people who are learning is the one thing this project cannot tolerate.
