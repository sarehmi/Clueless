# Design questions

Every hard question raised while building Clueless, with the answer underneath it. Where something is unresolved, it says so rather than papering over it.

This exists because the awkward questions get asked repeatedly, and because a few of them have answers that constrain what this project is allowed to become. If you are about to open a PR that changes the method, read the section it touches first.

**Status legend:** **Resolved** means decided and implemented. **Accepted limitation** means real, known, and deliberately lived with. **Open** means genuinely unanswered.

| # | Question | Status |
|---|---|---|
| 1 | Can a skill be default behavior? | Accepted limitation |
| 2 | Can capture actually be silent? | Accepted limitation |
| 3 | Who pays for capture, and who benefits? | Open |
| 4 | How do we know a memory still matches the code? | Resolved |
| 5 | What if the code is edited outside Clueless? | Accepted limitation |
| 6 | Should `.clueless/` be committed? | Resolved |
| 7 | What if the memory is thin or badly drifted? | Resolved |
| 8 | Why did the skill read worse than plain Claude? | Resolved |
| 9 | How much detail is too much? | Resolved |
| 10 | Doesn't this cost 2 to 3 times more tokens? | Resolved |
| 11 | Can it be cheaper than a normal prompt? | Resolved |
| 12 | Where does real efficiency live? | Partly open |
| 13 | Is this useful at all, next to something like ponytail? | Open |
| 14 | Should mentor mode be the default entry point? | Open |
| 15 | What is the fair benchmark? | Open |
| 16 | Is this research area actually empty? | Resolved |

---

## Architecture

### 1. Can a skill be default behavior?

**No, and this is the most important constraint on the project.**

The intent is that capture happens automatically on any code writing task, without the user asking. A skill cannot do that. A skill's instructions enter the context window only when the skill activates, and activation is a judgment the model makes by reading the skill's `description` against what the user asked for.

So the thing we need is: on a task where the user explicitly wants no teaching, the model should load a teaching skill. That is precisely the situation where it is least likely to fire.

Ponytail hit the same wall and solved it with hooks. It ships `hooks/claude-codex-hooks.json` and a `pre_llm_call` hook, which is why its "always on" claim is true and ours is not. A hook runs unconditionally; a skill is invited.

**Where this leaves us.** `SKILL.md` is written as though capture were default, and it behaves correctly once invoked. That is honest but incomplete. Making it genuinely automatic needs a `SessionStart` or `UserPromptSubmit` hook that injects the capture rule into every turn. Until that ships, treat "default" as "the intended behavior once the skill is active".

Tracked as the highest-value piece of unbuilt work.

### 2. Can capture actually be silent?

**Not literally, and the docs should not claim otherwise.**

Writing `.clueless/memory/foo.md` is a Write tool call. The user sees it in the transcript. Under most permission modes they also get an approval prompt, which means capture interrupts them mid-task, repeatedly, which is exactly the interruption this mode exists to prevent.

**Decision.** "Silent" is defined in `SKILL.md` as *do not discuss it*: no narration, no explanation of what is being captured, no progress commentary, and exactly one closing line. The file operation itself stays visible because it cannot be otherwise.

A hook, or batching all captures into a single write at the end of the task rather than one per decision, would reduce the interruption. The batched write is the cheaper fix and worth doing.

### 3. Who pays for capture, and who benefits?

**Open, and the strongest practical objection to capture-by-default.**

Capture costs output tokens on every code writing task, forever, for every user. Only the subset who later run `/clueless explain` get anything back. And the cost lands at the worst possible moment: during the deadline crunch that the whole mode exists to protect.

Three ways out, none yet chosen:

- **Capture only when asked**, which abandons the premise that this is default.
- **Capture cheaply always, enrich on demand.** Record anchors and one-line reasons during the build, and expand into full entries only at explain time for the parts actually being explained. Much cheaper, and the irreplaceable part (what was rejected) is still captured while it is known.
- **Capture by heuristic**, only for code that looks review-prone: concurrency, magic numbers, error handling, anything with a comment explaining itself.

The middle option looks best and is not built.

---

## The semantic memory

### 4. How do we know a memory still matches the code?

**Resolved, and deliberately mechanical rather than a promise.**

The failure being prevented is the worst one this project has: explaining a stale note confidently to someone about to repeat it to a reviewer. Asking the model to "verify the code has not changed" without a mechanism means it eyeballs the diff, and eyeballing is exactly what rule 1 forbids.

Each entry records its enclosing **symbol** and a **hash** of that symbol's body. `scripts/clueless_memory.py verify` relocates the symbol by name, rehashes, and compares.

Two design details that matter:

- **Anchored by symbol, not line number.** Line numbers move constantly; symbol names mostly do not.
- **Whitespace normalised before hashing.** A reformat must not read as a code change, or every `black` run would invalidate the whole memory and force a full re-read.

`tests/test_memory.py` covers fresh, semantically changed, reformatted, deleted symbol, deleted file, absent memory, and JSON output. It runs in CI.

### 5. What if the code is edited outside Clueless?

**Accepted limitation.**

Any normal session that edits a file silently invalidates its notes. Nothing notices at edit time.

The hash check catches it at explain time, which is the moment that matters, and drift is reported rather than glossed. But between the edit and the next `/clueless explain` the memory is quietly wrong, and if more than about a third of entries have drifted the skill offers a fresh pass instead of patching note by note.

A `PostToolUse` hook on Edit and Write could re-capture on the spot. Not built, and it depends on question 1.

### 6. Should `.clueless/` be committed?

**Resolved: ask once, do not decide for them.**

Committed, it is real onboarding value. The next person to touch the file inherits the reasoning behind it.

Uncommitted, it stays private. That matters more than it first appears, because the memory is a written record that a model wrote the code, and it quotes real code, which can include things that should not be in a notes file.

For coursework there is a further wrinkle in both directions: it may be exactly the disclosure an institution wants, or something a student should decide deliberately rather than discover in a diff. Either way it is the user's call.

### 7. What if the memory is thin or badly drifted?

**Resolved.**

- **No entry for the line being asked about:** say so, read the code, explain it fresh, and add the entry. Never bluff coverage.
- **More than roughly a third of entries stale:** the file has been substantially rewritten. Say that and offer a fresh full pass rather than patching individually.
- **An entry contradicted by the code:** the code wins. The note is evidence, not scripture.
- **Notes reconstructed from someone else's code** are marked `inferred` rather than `verified`, and an inferred note is never presented as though it were known.

---

## Explanation quality

### 8. Why did the skill read worse than plain Claude?

**Resolved, and the cause was our own template.**

Side by side against an unassisted session on the same ROS file, the skill's output was worse in six specific ways, and the old `Section format` block in `SKILL.md` caused most of them directly.

1. **It narrated itself.** Three sentences about the skill loading and the format it was about to use, before any teaching. Now explicitly banned. Start at the first line and teach.
2. **A paragraph per line instead of a bullet per symbol.** `class FaceRecognitionNode(Node):` deserves four bullets, one each for `class`, the name, `(Node)`, and `:`. One dense paragraph carrying six ideas is much harder to absorb than six short bullets containing the same words.
3. **No synthesis step.** After decomposing a line, restate it in one plain-English sentence. That is where parsing turns into understanding, and it was missing.
4. **No tables for repetition.** Eight `declare_parameter` calls explained eight times is boring, patronising and expensive. Explain the first fully, table the rest. This is the single biggest improvement available, and it is a comprehension win and a cost win at the same time.
5. **Connections and consequences filed in a trailing block.** A ritual `Connects to / If you removed it / If the examiner asks` footer reads like paperwork and gets skipped. The moment to mention that `max(1, int(...))` prevents a division by zero further down is inside that bullet, while the reader is looking at it.
6. **No recap and no specific handoff.** Close each chunk by naming what was learned, then naming what is next and why it deserves care.

All six are now prescriptive in section 3 of `SKILL.md`. Note the lesson: a rigid output template produced rigid output. Prescribe the *shape of thinking*, not a form to fill in.

### 9. How much detail is too much?

**Resolved by making it the user's choice, then holding it.**

Three depths, chosen once at the start of `/clueless explain`: Simple (word by word, every symbol defined on first appearance), Standard (real terminology, taught as it comes up), Deep (alternatives, trade-offs, and where the approach stops working).

Default to Simple when it cannot be inferred, because overshooting leaves someone silently lost while undershooting costs a little time and gets corrected immediately.

The other half is the ledger: never define the same symbol twice in a session. Re-explaining `=` in section six is what makes an explanation feel condescending.

---

## Cost

### 10. Doesn't this cost 2 to 3 times more tokens?

**Resolved: it is worse than that, and pretending otherwise would poison the benchmark.**

For a 100 line file, a summary runs about 300 output tokens. A beginner word-by-word pass runs 4,000 to 6,000. That is 10x to 20x on the explanation turn, not 2x to 3x.

Measured always-on and per-invocation cost, from `claude plugin details clueless`, is in the repo and should be re-measured each release rather than estimated.

### 11. Can it be cheaper than a normal prompt?

**Resolved: no, and chasing it would sink the project.**

An explanation that defines every symbol is necessarily larger than the code it explains. You cannot produce more understanding with fewer tokens than the summary that produces less understanding. Any result showing otherwise is measuring the wrong thing.

**The denominator is wrong.** Tokens per response is not the metric. The metric is **tokens to competence**: tokens spent until the learner can correctly answer N reviewer questions. On that measure the comparison is genuinely open.

### 12. Where does real efficiency live?

**Partly open. Four levers, two of them built.**

- **User-paced sectioning is already a lazy evaluator.** Built. Most sessions stop early, because the reader gets it at chunk three of eight and leaves. If the median session consumes 40% of a full explanation, per-response cost overstates real cost by 2.5x. This is the biggest existing lever and it needs measuring, not building.
- **Prompt caching flattens grounding cost.** Built by construction. Chunks 2..n reuse the same file content in context, so a ten chunk walkthrough does not pay 10x input. This defuses the "reading real files is expensive" objection after the first chunk.
- **Tables for repeated constructs.** Built, see question 8.
- **Drill first, teach only the gaps.** Not built. See question 13.

---

## Value

### 13. Is this useful at all, next to something like ponytail?

**Open, and the doubt is substantially justified.**

Ponytail's benefit is immediate, visible, and lands on the same person in the same session: 404 lines become 23. It is a number you can screenshot. Clueless's benefit is deferred, invisible, and lands as a change inside someone's head. Nobody can screenshot "I understood it". That is a marketing problem, and marketing problems kill genuinely useful open-source projects.

Worse: nobody wakes up wanting to be taught. They want the deadline gone.

Three things cut the other way.

- **The comparison is wrong.** Ponytail competes with the agent's default output. Clueless competes with a human's time: the senior who walks you through the repo, the TA in office hours. That is the substitution, and it costs far more than tokens.
- **Grounding catches bugs for free.** The worked example finds two real defects in twenty lines purely as a side effect of having to read the code properly. That is a review pass nobody paid for, it lands in the same session, and it does not require the human to learn anything.
- **The wedge is panic, not curiosity.** "I have a viva Thursday and I can't explain my own code" is a high-stakes deadline moment. "Learn your codebase" is a vitamin; "find out what you can't defend, before someone else does" is a painkiller.

**Current position:** keep building, but sell defensibility rather than understanding. The teaching is the fix, not the product.

### 14. Should mentor mode be the default entry point?

**Open, and probably yes.**

Most people already know most of their own file. An eight chunk walkthrough of code you 70% understand is exactly the waste that makes this expensive.

Inverting it, quiz first and teach only the gaps, would plausibly cut cost 3x to 5x, produce a visible score, and match the real use case. It also fixes the invisible-benefit problem in question 13, because a scorecard is the one artifact this project produces that can be screenshotted.

The counterargument: someone who genuinely does not know the code gets a demoralising opening. A cheap guard is to ask whether they have read it before, and route accordingly.

Mentor mode is currently step 3. It should probably be step 1.

---

## Measurement

### 15. What is the fair benchmark?

**Open. Design is settled, execution is not.** Tracked in issue #6.

**The baseline must be a normal session that you prompt to explain step by step**, because that is what a motivated person actually does today. Beating a lazy baseline proves nothing.

Four arms: baseline, Clueless cold with no prior capture, Clueless with memory, and mentor-first. **Arm 3 minus arm 2 is the ablation that says whether capture earns its keep** or is ceremony. Without it, nothing is attributable to the memory.

Two things that must not be fudged:

- **Capture overhead counts against us.** The memory arm pays extra output tokens during the build that no other arm pays. Excluding it makes the result worthless.
- **Comprehension decides the result, not cost.** Tokens to competence, retention at 48 hours, and whether they can answer in their own words rather than recognise an option.

Start with **explanation accuracy**, which is fully automatable on real repos with no human subjects: check factual claims against ground truth, does the function return that, does the import resolve there, is the call site real. It stands alone as a result, and it de-risks the expensive human study. It is also the metric where capture-at-write-time could genuinely beat the baseline rather than merely tie, because recorded reasoning should hallucinate less than reconstructed reasoning.

Human comprehension work needs N of at least 30 to mean anything. An LLM-as-examiner grading the human's answers is a workable proxy, and any writeup must say so plainly instead of burying it.

### 16. Is this research area actually empty?

**Resolved: partly, and a paper claiming virgin territory will be desk rejected.**

Adjacent work exists. Code summarisation benchmarks score similarity to reference comments rather than human understanding. Program comprehension work in software engineering predates LLMs. There is a growing literature on LLM tutors in CS education.

What is genuinely sparse:

1. Tokens to competence as an optimisation target. Nobody optimises explanation for the cost efficiency of learning.
2. Grounded versus ungrounded explanation hallucination rates on real repositories, with automatable ground truth.
3. The expertise reversal effect applied to LLM depth tuning. Well established in educational psychology, untested for code tutors.
4. Whether understanding reduces downstream token spend. Longitudinal, difficult, and novel.

---

## Operational gotchas

Not design questions, but each one cost real time.

**Unquoted colons destroy a skill silently.** A `description` containing `framework-agnostic: Python` is invalid YAML, so the frontmatter fails to parse and the skill never loads. No error, no warning, it is simply absent. This has now happened twice in this repo, once in `SKILL.md` and once in a GitHub issue form. `scripts/validate_skills.py` fails CI on it, and covers `.github/` YAML as well as skills.

**"Already installed" looks like a broken install.** `claude plugin install clueless@clueless` reports `Plugin is already installed` if it is. That is success, not failure. To genuinely retest a first-time install, uninstall and remove the marketplace first.

**Plugin update needs the qualified name.** `claude plugin update clueless` fails with `Plugin "clueless" not found`. Use `claude plugin update clueless@clueless`.

**Force push does not delete commits.** Amending a commit and force pushing leaves the original reachable by SHA on GitHub, and cached views such as the contributor sidebar can keep counting it for hours. The APIs update first. Only GitHub can garbage collect the orphan.
