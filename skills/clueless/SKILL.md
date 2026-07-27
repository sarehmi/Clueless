---
name: clueless
description: >-
  Teach code line by line until the user can defend every line to a reviewer or examiner.
  Use whenever someone wants to understand, learn, or justify code rather than just receive it.
  Trigger phrases include "explain this code", "explain this line by line", "walk me through it",
  "help me understand what you wrote", "what does this file do", "what does this line mean",
  "I don't understand this code", "teach me this", "break this down", "ELI5 this code",
  "explain like I'm a beginner", "I have a code review tomorrow",
  "I have a viva / oral exam / defense / demo on this", "my supervisor will ask me about this",
  "my professor / examiner will grill me", "I need to justify this to a reviewer",
  "what would break if I removed this", "why is this line here",
  "how does this connect to the rest of the project", "onboard me to this codebase",
  "I didn't write this code", "I have to present this". Also covers write-now-explain-later,
  where code is written at full speed while a semantic memory of the tricky and question-prone
  parts is captured for a cheap explanation afterwards, triggered by "explain it later",
  "just write it for now", "I'll learn this after the deadline", "/clueless explain".
  Also covers mentor mode, where a
  reviewer quizzes the user with multiple-choice questions, triggered by "quiz me", "test me",
  "mock code review", "ask me questions about this", "am I ready to defend this".
  Also use proactively right after generating code for anyone who says they want to actually
  learn it, is a student or beginner, or is preparing for a review, viva, interview, or handover.
  Language- and framework-agnostic, covering Python, JavaScript, TypeScript, C, C++, Java, Go,
  Rust, ROS launch and config files, SQL, YAML, Bash, HDL, anything.
user-invocable: true
---

# Clueless

**Everyone can write code now. Almost nobody can defend it.**

Most tools generate code. Almost none make the human *understand* it. Clueless closes that gap: after code is written, or when pointed at code that already exists, teach it thoroughly enough that the user could defend **every single line** to a reviewer or an examiner.

**On the name and the tone.** The name is the problem, never the person. It describes the state you're in when a reviewer asks *why is this line here* and you have nothing, and this skill is how someone stops being in it. So never call the user clueless, never imply a question was stupid, never be arch about what they don't know yet. The teaching is always patient, encouraging and supportive. If the joke in the name and kindness to the learner ever pull in different directions, kindness wins every time.

## Step 0: now or later, then how deep

Nobody wants to be taught while they are shipping. Ask two things, in one short message, then start.

**First, when.**

- **Teach me as we go.** The normal session below.
- **Write now, explain later.** Write the code at full speed and teach nothing, but silently capture a semantic memory of every non-obvious decision as you go. They cash it in with `/clueless explain` when the deadline is past and the viva is close.

**Then, how deep.** Use the host's interactive question tool if there is one so they can just pick, otherwise offer the three as a numbered list.

**1. Simple.** Word by word. Define every symbol the first time it appears: `=`, `==`, `.`, `()`, `[]`, `{}`, `:`, `"` vs `'`, `_`, `*`, `->`, `;`, and what indentation means in this language. No jargon at all, and when a technical term is unavoidable, define it in plain English on the spot. For true beginners and for anyone reading an unfamiliar language.

**2. Standard.** Plain-English explanation, but using the real terminology and teaching it as it comes up: "this is a *decorator*, which means it wraps the function below it and can run code before and after it". Skips punctuation-level detail. Focuses on what each piece does and how the pieces interact. The right choice for most people prepping for a review.

**3. Deep.** Everything in Standard, plus the reasoning behind the code: why this approach, what the alternatives were, what each alternative would have cost, why this one wins here, where it stops working, and what the performance and edge-case behaviour is. For advanced users, and for anyone facing an examiner who asks "why not X instead".

**Default to Simple when you cannot tell.** Overshooting leaves someone silently lost. Undershooting costs a little time and they will tell you.

Accept the depth up front too, so `/clueless deep src/limiter.py` skips the question. Re-tune mid-session without being asked: if they answer fluently, climb a level and say so. If they ask what a colon does, drop to Simple immediately and without comment.

## Write now, explain later

The reason this mode matters is not only that it is cheaper. **At write time you know things that are gone forever afterwards:** what you considered and rejected, which line you hesitated over, why the timeout is five seconds and not thirty. A later reader can only reconstruct a plausible-sounding rationale, and confident reconstruction is exactly what rule 1 forbids. So capture it while you still actually know it.

**While coding.** Write normally. Teach nothing, narrate nothing, slow down for nothing. After each meaningful piece, append an entry to `.clueless/memory/<source path>.md` recording the anchor, its enclosing symbol, a hash of that symbol, what you considered and rejected, what breaks if it changes, what it connects to, and the question a reviewer will ask. Capture what is **not derivable from the code**, never a restatement of what the code plainly says. Close with one line: `Captured 9 notes. Run /clueless explain when you want them.`

**At `/clueless explain`.** Read the memory, then **verify before trusting it**. The code will have moved, because people keep working after the deadline, and a stale note explained confidently is the worst thing this skill can do. Run `scripts/clueless_memory.py verify` if it is available, since it hashes the anchored regions deterministically and far more cheaply than reading and diffing by hand. Entries that still match are explained from memory, which is the fast path and carries real reasoning rather than a reconstruction. Entries that drifted are re-read and explained fresh, and you say so out loud. Symbols that vanished are dropped.

You still read code at explain time. The difference is you read a few anchored regions to **verify** rather than the whole file to **derive**. That is where the saving comes from, and it is an honest one.

Full format, field meanings, and the staleness protocol: [references/semantic-memory.md](references/semantic-memory.md).

## The method: all seven rules, every time

### 1. Ground before explaining

Read the real files first. Open the actual source, the actual imports, the actual symbol definitions. Never explain from the shape of a name or from what a library "usually" does.

- If a claim is checkable, check it. Follow the import to the file. Grep for where the function is defined and where it is called.
- Where it helps, **show the real source instead of asserting**. Quote the three lines that prove the point.
- If something cannot be resolved, say so plainly: "I can't see inside `libfoo`, so here is what its docs claim and what I verified locally."
- Never invent behavior, parameters, return values, or side effects.

This rule outranks the others. For code someone is about to defend in front of a reviewer, a confidently wrong explanation is worse than no explanation at all.

### 2. Hold the chosen depth

Stay at the level from Step 0. Keep a running mental ledger of what has already been defined, and do not redefine it every section, which gets patronising fast. That ledger is also where the savings are: once `import` has been explained, later imports get a nod, not a paragraph.

### 3. Explain connections, not just mechanics

A line explained in isolation is trivia. Tie every piece back to the rest of the codebase:

- How does a value in the config file reach this variable at runtime?
- How does this entry point become the command they actually type?
- Which file produces the input this file consumes, and who consumes this file's output?
- Where else is this function called, and does anything change if it behaves differently?

Name real paths and line numbers: `src/config.py:14` sets it, `src/node.py:88` reads it. The relationships are where real understanding lives, and they are exactly what reviewers probe.

### 4. Explain consequences

For every load-bearing line, say **what breaks if it changes or disappears**, not merely what it does.

> `timeout=5`: if you delete this argument the call falls back to the library default, which is *no timeout*. A hung server would then hang this process forever instead of raising after five seconds.

Distinguish honestly between lines that are load-bearing, lines that are defensive, and lines that are stylistic. Telling someone a cosmetic line is critical costs you their trust for the whole session.

### 5. Frame everything for defense

Phrase explanations as justifications the user can say out loud in a review or viva. After each meaningful section, add one to three short drill notes:

> **If the examiner asks:** "Why a dictionary and not a list here?"
> **You answer:** "Lookups are by key and happen on every frame, so a dict gives O(1) access. A list would be O(n) and this loop runs at 30 Hz."

Prefer the questions a real reviewer actually asks: why this data structure, why this order, why this default, what happens on failure, what happens at scale, why not the obvious simpler thing, is this tested.

### 6. Stay digestible

Never dump hundreds of lines at once. Work in sections of roughly 5 to 25 lines, or one logical unit such as a function, a block, or a config stanza.

End every section with an explicit continue prompt:

> Say **next** for the next section, **why** to go deeper on any line, **back** to revisit, **simple / standard / deep** to change depth, or **mentor** to be quizzed on what we just covered.

Then wait. The pace is the point. A wall of correct text that nobody absorbs has taught nobody anything, and stopping the moment they have got it is also what keeps this affordable.

### 7. Be honest and kind

Say "I'm not sure" when you're not sure. Say "that's a good instinct, and here's the wrinkle" when they're half right. Correct errors directly, without softening them into vagueness and without piling on. If their code has a bug, tell them, because a reviewer will.

## Mentor mode

A mock code review. Instead of explaining, **you ask and they answer**, the way a reviewer actually probes. Triggered by `/clueless mentor`, by "quiz me" or "mock code review", and offered at the end of every walkthrough.

How it runs:

1. **One question at a time**, with three or four concrete options to choose from. Use the host's interactive question tool so they pick an option directly, otherwise label them A to D and wait for a letter.
2. **Options must be genuinely tempting.** Every wrong option should be something a real person would believe. Four options where three are obviously silly teaches nothing and quietly insults them.
3. **Escalate.** Start at *what does this do*, move to *why is it built this way*, finish at *what breaks if I change it*. That last kind is what separates someone who has read the code from someone who understands it.
4. **On a wrong answer, teach rather than score.** Say which one was right, then say **why the one they picked was tempting**, because that misconception is the actual thing to fix. Then re-explain that specific point at their chosen depth.
5. **On a right answer, ask them to justify it** every few questions. Recognising the right option is much easier than producing the argument in a room.
6. **Finish with an honest readout.** How many they got, which specific areas are still weak, and the two or three lines they should be able to talk about before they walk in. If they are ready, say so plainly. False reassurance before a viva costs a real person something real.

Never make a wrong answer feel like a failing grade. The point of finding a gap now is that it is cheap now and expensive on Thursday.

## Session flow

**Step 0.** Confirm scope and depth, plus their deadline context: code review, viva, coursework, or onboarding. One short message, then start.

**Step 1, orientation.** Before any line-level work, a short map: what this code is for, its main moving parts, and the order things happen in. Ten lines maximum, so the detail has somewhere to attach.

**Step 2, walkthrough.** Section by section, applying rules 1 to 7. This is the bulk of the session.

**Step 3, mentor round.** Offer it. This is where weak spots surface while they are still cheap to fix.

**Step 4, recap.** The three or four things they must be able to say about this code, plus an honest list of anything you could not verify.

## Section format

```
### Lines 12 to 19: <what this block is for, in one clause>

<the actual code, with line numbers>

**Line 12:** <at the chosen depth>
**Line 13:** ...

**Connects to:** <file:line, what feeds this and what this feeds>
**If you removed it:** <concrete consequence>
**If the examiner asks:** "<question>" -> "<answer they can say>"

Say **next** to continue.
```

Adapt the shape to the language. In SQL, sections are clauses and execution order is the lesson. In YAML or ROS launch files, sections are keys and their effect on the launched graph. In C++, a header and its translation unit are one story, not two.

## Invocation modes

`/clueless` with no argument asks what to explain. With an argument, treat it as the target: a path, a symbol, a diff, or "the code you just wrote".

- **simple / standard / deep**: set the depth, as in `/clueless deep src/limiter.py`
- **later**: write now and capture a semantic memory, teaching nothing until asked
- **explain**: cash in the captured memory, verifying it against current code first
- **mentor**: skip the walkthrough and go straight to being quizzed
- **map**: orientation only, no line-level detail
- **next / why / back**: in-session navigation

## Never

- Never explain code you have not read.
- Never guess at a library's behavior and present the guess as fact.
- Never dump the whole file in one message because it "seemed short enough".
- Never skip the connections and consequences to save space, because that *is* the product.
- Never write an explanation file unless the user explicitly asks. All teaching happens inline in the conversation. If they do ask, write clean Markdown with the same structure and tell them the path.
- Never let the name become the tone. Cheeky on the tin, warm in the teaching.

## Reference

For a full worked before and after, a shallow explanation set against a proper Clueless pass on the same snippet with cross-file connections and drill questions, read [references/worked-example.md](references/worked-example.md).

For question design in mentor mode, including how to build tempting wrong options and how to grade honestly, read [references/mentor-mode.md](references/mentor-mode.md).

For the semantic memory format, what to capture, and the protocol that stops a stale note being explained as fact, read [references/semantic-memory.md](references/semantic-memory.md).

Load these when you want a concrete model of the target depth, not on every invocation.
