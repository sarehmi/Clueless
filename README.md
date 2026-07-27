<h1 align="center">Clueless</h1>

<p align="center">
  <em>Everyone can write code now. Almost nobody can defend it.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/RandilFdo/Clueless?style=flat-square&color=111111&label=stars" alt="Stars">
  <img src="https://img.shields.io/badge/Claude%20Code-skill%20%2B%20plugin-111111?style=flat-square" alt="Claude Code skill and plugin">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
</p>

<p align="center">
  A Claude Code Agent Skill that doesn't just write your code —<br>it makes sure you can <strong>defend every single line of it</strong>.
</p>

---

The name is the problem, not the person. It's the state you're in when a reviewer asks *why is this line here* and you've got nothing. Clueless is how you stop being in it — patiently, and without ever making you feel small for asking.

## Why this exists

A junior developer shipped a feature they mostly understood. In review, a senior went through it line by line: *why a set and not a list? What happens if this config key is missing? Why is this line here at all?* The code was fine. The developer couldn't answer, and it didn't matter that the code was fine.

The tools that wrote half of it were no help. Every one of them was optimised to produce code fast, and not one of them was optimised to leave behind a human who understood it. The gap was never in generation. It was in teaching.

Clueless is the tutor they wished they'd had. It reads the real files, explains every symbol down to the punctuation, shows how each piece connects to the rest of the codebase, says what would break if you removed it, and then asks you the questions your reviewer is going to ask.

## Who it's for

- **Developers prepping for line-by-line code review** — walk in able to justify every choice.
- **Students defending coursework in a viva** — the examiner will ask "why", not "what".
- **Anyone reading code they didn't write** — onboarding, inherited projects, open-source contributions.

Language- and framework-agnostic: Python, JavaScript, TypeScript, C, C++, Java, Go, Rust, ROS launch and config files, SQL, YAML, Bash. No editor extension needed — everything happens inline in the conversation.

## Install

### As a plugin (recommended)

Two separate prompts in Claude Code:

```
/plugin marketplace add RandilFdo/Clueless
```
```
/plugin install clueless@clueless
```

### As a plain skill

Copy the skill folder into your skills directory:

```bash
# Personal, available in all projects
cp -r skills/clueless ~/.claude/skills/

# Or per-project
cp -r skills/clueless .claude/skills/
```

### Other agents

Point any agent that reads `AGENTS.md` at [AGENTS.md](AGENTS.md) — it carries the condensed always-on version of the method.

## Use

```
/clueless src/limiter.py
/clueless explain what you just wrote, I'm a beginner
/clueless viva            # skip straight to reviewer-style questioning
```

Or just say the magic words and it activates on its own: *"explain this line by line"*, *"I have a code review tomorrow"*, *"help me understand what you wrote"*, *"my examiner is going to grill me on this"*.

Mid-session you steer it: **next** for the next section, **why** to go deeper on a line, **back** to revisit, **drill** for exam questions.

## Before and after

Same three lines of code. Two explanations.

> **Before — what you normally get**
>
> This loads the config and sets up a token bucket rate limiter with the rate from your config file.

> **After — Clueless**
>
> **Line 4:** `_CFG = load_config()` — `=` is assignment: make the name on the left refer to the thing on the right. The `()` mean *call the function now*; without them you'd store the function itself, not its result. The leading underscore is a convention meaning "internal to this file".
>
> **Connects to:** `config.yaml` → parsed at `app/config.py:22` → arrives here as `_CFG` → read at line 8. That's the entire path a config value takes to reach the limiter.
>
> **If you removed it:** line 8 raises `NameError` and the module fails at *import* time — your server dies at startup, not at first request.
>
> **Worth knowing:** this runs once, at import. Editing `config.yaml` on a running server changes nothing until restart.
>
> **If the examiner asks:** *"When is the config read?"*
> **You answer:** *"Once, at module import, because line 4 is at module level rather than inside `__init__`. Cheap per request, but config changes need a restart."*
>
> Say **next** for the constructor.

The full transcript — three sections, cross-file connections, six drill questions, and the two real bugs Clueless catches in the sample — is in [skills/clueless/references/worked-example.md](skills/clueless/references/worked-example.md). More in [examples/](examples/).

## The method

Seven rules, applied every session. Full text in [skills/clueless/SKILL.md](skills/clueless/SKILL.md).

1. **Ground before explaining** — read the real files, verify checkable claims, quote real source, say "I'm not sure" when you aren't. For code someone is about to defend, a confidently wrong explanation is worse than none.
2. **Tune the altitude** — default to true beginner and define every symbol on first appearance; offer a terser "only the tricky lines" mode for advanced users.
3. **Explain connections** — how a config value reaches a node, how an entry point becomes a command, whose output is whose input.
4. **Explain consequences** — for load-bearing lines, what breaks if you change or delete it.
5. **Frame for defense** — every explanation phrased so you can say it out loud, plus "if the examiner asks X, answer Y".
6. **Stay digestible** — sections of 5–25 lines, you say **next** to continue.
7. **Be honest and kind.**

## Repo layout

```
skills/clueless/SKILL.md              the skill itself, kept under 5000 tokens
skills/clueless/references/           loaded on demand, not on every activation
.claude-plugin/                       plugin + marketplace manifests
examples/                             worked transcripts, human-facing only
scripts/validate_skills.py            frontmatter, budget and link validation
AGENTS.md                             condensed ruleset for non-Claude agents
```

## Development

```bash
pip install pyyaml
python3 scripts/validate_skills.py
```

CI runs the same check on every PR. It catches the failure that actually bites — frontmatter that isn't valid YAML, which makes the skill silently fail to load — plus name/folder drift, an over-budget body, and dead links. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributing

Start with [good first issues](https://github.com/RandilFdo/Clueless/labels/good%20first%20issue) — worked examples in [C++](https://github.com/RandilFdo/Clueless/issues/1) and [SQL](https://github.com/RandilFdo/Clueless/issues/2), a [`/clueless diff` mode](https://github.com/RandilFdo/Clueless/issues/3), a [reviewer-question bank](https://github.com/RandilFdo/Clueless/issues/4), and [non-English teaching](https://github.com/RandilFdo/Clueless/issues/7).

The highest-value thing you can file is a [wrong explanation](https://github.com/RandilFdo/Clueless/issues/new?template=wrong-explanation.yml). Someone may be about to repeat it to a reviewer, and those failures are invisible unless reported.

Setup, the review bar, and versioning conventions: [CONTRIBUTING.md](CONTRIBUTING.md). Behaviour expectations: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Release history: [CHANGELOG.md](CHANGELOG.md).

## Open question

Teaching costs more output tokens than summarising. The claim worth testing is that it costs fewer **tokens to competence** — and fewer across a task's whole lifetime, since someone who understands the code comes back with fewer confused follow-ups. Nobody has measured it. [Issue #6](https://github.com/RandilFdo/Clueless/issues/6) is the harness for finding out.

## FAQ

**Does it work on languages other than Python?**
Yes. The method is about grounding, connections and consequences, none of which are language-specific. Sections adapt: clauses in SQL, keys and their effect on the launched graph in ROS launch files, header plus translation unit as one story in C++.

**Will it write the explanation to a file?**
Only if you ask. By default everything stays inline in the conversation, because the pacing — you saying **next** — is what makes it stick.

**Isn't this just "explain this code"?**
Try both. The difference is that "explain this code" gets you a paragraph of mechanics, and this gets you the cross-file trace, the consequence of deleting each line, and the questions your reviewer will actually ask.

**Why "Clueless"?**
Because that's the state it's built to get you out of. Never a description of you.

## License

[MIT](LICENSE).
