<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <img src="assets/logo.png" width="420" alt="Clueless">
  </picture>
</p>

<p align="center">
  <em>Everyone can write code now. Almost nobody can defend it.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/RandilFdo/Clueless?style=flat-square&color=111111&label=stars" alt="Stars">
  <img src="https://img.shields.io/badge/Claude%20Code-skill%20%2B%20plugin-111111?style=flat-square" alt="Claude Code skill and plugin">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
</p>

<p align="center">
  A Claude Code Agent Skill that doesn't just write your code.<br>It makes sure you can <strong>defend every single line of it</strong>.
</p>

---

The name is the problem, not the person. It's the state you're in when a reviewer asks *why is this line here* and you've got nothing. Clueless is how you stop being in it, patiently, and without ever making you feel small for asking.

## Why this exists

A junior developer shipped a feature they mostly understood. In review, a senior went through it line by line: *why a set and not a list? What happens if this config key is missing? Why is this line here at all?* The code was fine. The developer couldn't answer, and it didn't matter that the code was fine.

The tools that wrote half of it were no help. Every one of them was optimised to produce code fast, and not one of them was optimised to leave behind a human who understood it. The gap was never in generation. It was in teaching.

Clueless is the tutor they wished they'd had. It reads the real files, explains every symbol down to the punctuation, shows how each piece connects to the rest of the codebase, says what would break if you removed it, and then sits you down and asks you the questions your reviewer is going to ask.

## Who it's for

- **Developers prepping for line-by-line code review.** Walk in able to justify every choice.
- **Students defending coursework in a viva.** The examiner will ask "why", not "what".
- **Anyone reading code they didn't write.** Onboarding, inherited projects, open-source contributions.

Language and framework agnostic: Python, JavaScript, TypeScript, C, C++, Java, Go, Rust, ROS launch and config files, SQL, YAML, Bash. No editor extension needed, since everything happens inline in the conversation.

## How it works

**By default it says nothing.** Ask for code, get code, at full speed. No lecture while you're on a deadline.

But while writing, it captures a **semantic memory**: what it considered and rejected, which lines are load-bearing, what breaks if you change them, and the question a reviewer will ask. Then one line at the end:

> Code written. Semantic memory captured. Run `/clueless explain` when you are ready to learn it.

The reason to capture then rather than reconstruct later is not just cost. **At write time the model knows things that are gone forever afterwards.** Why the timeout is five and not thirty. What lost to the approach that won. Read the finished file a week later and all anyone can do is invent a plausible-sounding rationale, which is exactly the confident-and-wrong failure this project exists to prevent.

```
...you ship...
/clueless explain           # now teach me, the night before the viva
```

Memories are anchored by symbol and hashed, so before explaining anything it checks the note still matches the code. Drifted notes get re-read and it tells you they drifted, because a stale note explained confidently is the worst thing this could do. That check is a script, not a promise:

```bash
python3 scripts/clueless_memory.py verify
```

## Pick your depth

`/clueless explain` asks how deep you want it before it starts.

| | What you get | Good for |
|---|---|---|
| **1. Simple** | Word by word. Every symbol defined the first time it appears: `=`, `.`, `()`, `[]`, `:`, quotes, indentation. No jargon. | True beginners, and anyone reading a language they don't know |
| **2. Standard** | Plain English, with the real terminology taught as it comes up. | Most people prepping for a review |
| **3. Deep** | Alternatives, trade-offs, performance costs, and where the approach stops working. | Anyone facing "why not X instead?" |

It re-tunes as it goes: answer fluently and it climbs, ask what a colon does and it drops back down without comment.

## Mentor mode

A mock code review, where **it asks and you answer**.

Clueless puts a reviewer in front of you and quizzes you with multiple-choice questions, escalating from *what does this do* to *why is it built this way* to *what breaks if I change it*. The wrong options are things a real person would actually believe, so picking one tells it exactly which misconception to fix.

Get one wrong and it doesn't just correct you. It tells you **why your answer was tempting**, because that's the thing worth fixing, then re-teaches that one point at your depth.

At the end you get an honest readout: what you scored, the pattern in what you missed, the two or three lines to revise before Thursday, and whether you're actually ready. If you're not, it says so, because false reassurance the night before a viva costs you something real.

```
/clueless mentor            # skip the walkthrough, go straight to being quizzed
```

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

```bash
# Personal, available in all projects
cp -r skills/clueless ~/.claude/skills/

# Or per-project
cp -r skills/clueless .claude/skills/
```

### Other agents

Point anything that reads `AGENTS.md` at [AGENTS.md](AGENTS.md), which carries the condensed always-on version of the method.

## Use

```
/clueless explain                  # teach me what you wrote
/clueless explain src/limiter.py   # teach me this file
/clueless deep src/limiter.py      # and go deep
/clueless mentor                   # quiz me instead
```

Capture is automatic on any code task. Explanation is on request, and these also trigger it on their own: *"explain this line by line"*, *"I have a code review tomorrow"*, *"help me understand what you wrote"*, *"quiz me on this"*, *"my examiner is going to grill me"*.

Mid-session you steer it: **next** for the next section, **why** to go deeper on a line, **back** to revisit, **simple / standard / deep** to change depth, **mentor** to be quizzed.

## Before and after

Same three lines of code. Two explanations.

> **Before, what you normally get**
>
> This loads the config and sets up a token bucket rate limiter with the rate from your config file.

> **After, Clueless at depth 1**
>
> **Line 4:** `_CFG = load_config()`. The `=` is assignment, meaning "make the name on the left refer to the thing on the right". The `()` mean *call the function now*; without them you'd store the function itself, not its result. The leading underscore is a convention meaning "internal to this file".
>
> **Connects to:** `config.yaml`, parsed at `app/config.py:22`, arrives here as `_CFG`, read at line 8. That's the entire path a config value takes to reach the limiter.
>
> **If you removed it:** line 8 raises `NameError` and the module fails at *import* time, so your server dies at startup rather than at first request.
>
> **Worth knowing:** this runs once, at import. Editing `config.yaml` on a running server changes nothing until restart.
>
> **If the examiner asks:** *"When is the config read?"*
> **You answer:** *"Once, at module import, because line 4 is at module level rather than inside `__init__`. Cheap per request, but config changes need a restart."*
>
> Say **next** for the constructor.

The full transcript, with three sections, cross-file connections, six drill questions and the two real bugs Clueless catches in the sample, is in [skills/clueless/references/worked-example.md](skills/clueless/references/worked-example.md). More in [examples/](examples/).

## The method

Seven rules, applied every session. Full text in [skills/clueless/SKILL.md](skills/clueless/SKILL.md).

1. **Ground before explaining.** Read the real files, verify checkable claims, quote real source, say "I'm not sure" when you aren't. For code someone is about to defend, a confidently wrong explanation is worse than none.
2. **Hold the chosen depth.** Keep a ledger of what's already been defined so nothing gets explained twice.
3. **Explain connections.** How a config value reaches a node, how an entry point becomes a command, whose output is whose input.
4. **Explain consequences.** For load-bearing lines, what breaks if you change or delete it.
5. **Frame for defense.** Every explanation phrased so you can say it out loud, plus "if the examiner asks X, answer Y".
6. **Stay digestible.** Sections of 5 to 25 lines, and you say **next** to continue.
7. **Be honest and kind.**

## Repo layout

```
skills/clueless/SKILL.md              the skill itself, kept under 5000 tokens
skills/clueless/references/           loaded on demand, not on every activation
.claude-plugin/                       plugin and marketplace manifests
examples/                             worked transcripts, human-facing only
scripts/validate_skills.py            frontmatter, budget and link validation
scripts/clueless_memory.py            semantic memory staleness verification
scripts/make_logo.py                  regenerates assets/ from Design/
assets/                               transparent wordmark, light and dark
tests/test_memory.py                  regression tests for the staleness check
AGENTS.md                             condensed ruleset for non-Claude agents
```

## Development

```bash
pip install pyyaml
python3 scripts/validate_skills.py
python3 tests/test_memory.py
```

CI runs both on every PR. It catches the failure that actually bites, which is frontmatter that isn't valid YAML and makes the skill silently fail to load, plus name and folder drift, an over-budget body, and dead links. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributing

Start with the [good first issues](https://github.com/RandilFdo/Clueless/labels/good%20first%20issue): worked examples in [C++](https://github.com/RandilFdo/Clueless/issues/1) and [SQL](https://github.com/RandilFdo/Clueless/issues/2), a [`/clueless diff` mode](https://github.com/RandilFdo/Clueless/issues/3), a [reviewer-question bank](https://github.com/RandilFdo/Clueless/issues/4), and [non-English teaching](https://github.com/RandilFdo/Clueless/issues/7).

The highest-value thing you can file is a [wrong explanation](https://github.com/RandilFdo/Clueless/issues/new?template=wrong-explanation.yml). Someone may be about to repeat it to a reviewer, and those failures are invisible unless reported.

Before proposing a change to the method, read [docs/design-questions.md](docs/design-questions.md). It records every hard question this project has hit with the answer underneath, including the ones still unresolved and the two limitations we knowingly live with.

Setup and review bar: [CONTRIBUTING.md](CONTRIBUTING.md). Behaviour expectations: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Release history: [CHANGELOG.md](CHANGELOG.md).

## Open questions

The honest ones are all in [docs/design-questions.md](docs/design-questions.md), including whether this is worth building at all. Two matter most.

Teaching costs more output tokens than summarising. Two claims are worth testing, and nobody has measured either.

**Is it cheaper than asking plainly?** Against a fair baseline, a normal session prompted to "explain this step by step", does capture-then-explain actually cost less? The reasoning is written down once at write time instead of reconstructed on every ask, and explaining verifies a few anchored regions rather than re-reading whole files.

**Is the explanation better?** Cost means nothing if comprehension drops. The second axis is whether people actually understand and retain it, measured by whether they can answer reviewer questions afterwards.

[Issue #6](https://github.com/RandilFdo/Clueless/issues/6) has the harness design, including the ablation arm that isolates how much the semantic memory is really worth.

## FAQ

**Does it work on languages other than Python?**
Yes. The method is about grounding, connections and consequences, none of which are language-specific. Sections adapt: clauses in SQL, keys and their effect on the launched graph in ROS launch files, a header plus its translation unit as one story in C++.

**Will it write the explanation to a file?**
Only if you ask. By default everything stays inline, because the pacing, you saying **next**, is what makes it stick.

**Isn't this just "explain this code"?**
Try both. "Explain this code" gets you a paragraph of mechanics. This gets you the cross-file trace, the consequence of deleting each line, the questions your reviewer will actually ask, and then a quiz that finds out whether any of it landed.

**Why "Clueless"?**
Because that's the state it's built to get you out of. Never a description of you.

## License

[MIT](LICENSE).
