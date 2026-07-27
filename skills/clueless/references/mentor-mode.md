# Mentor mode: question design

Mentor mode is a mock code review. The value is not the score, it is finding the gap on Tuesday instead of in the room on Thursday.

A bad quiz is worse than no quiz, because it hands someone false confidence right before the moment they needed real confidence. So the questions have to be hard in the way a reviewer is hard.

## The escalation ladder

Ask in this order. Each rung tests something the one below it does not.

**Rung 1, what does it do.** Mechanics. Cheap, and it warms them up.
> "What does `min(self.burst, ...)` on line 15 do?"

**Rung 2, why is it like this.** Design intent. This is where most people first stumble.
> "Why `time.monotonic()` instead of `time.time()`?"

**Rung 3, what breaks if it changes.** Consequences. This is the rung that separates someone who has read the code from someone who understands it, and it is the one real reviewers spend the most time on.
> "If line 16 were deleted, what would happen?"

**Rung 4, what is wrong with it.** Ask them to find the flaw. Only once they are doing well, because it is genuinely hard.
> "One of these four lines has a bug that only shows up under a thread pool. Which?"

Do not spend the whole round on rung 1. Three easy questions in a row feels like progress and teaches nothing.

## Writing options that are worth answering

**The wrong options have to be beliefs a real person holds.** This is the whole craft. A distractor should be the misconception you would actually expect, so that picking it tells you exactly what to fix.

Bad, because three options are obviously silly:

> Why `time.monotonic()` and not `time.time()`?
> A. Because monotonic can't go backwards
> B. Because it's faster
> C. Because `time.time()` doesn't exist in Python 3
> D. Because monotonic returns a string

Good, because every option is something someone believes:

> Why `time.monotonic()` and not `time.time()`?
> A. Wall-clock time can jump backwards on an NTP correction, which would inject tokens that were never earned
> B. `monotonic()` has higher resolution, so the refill maths is more accurate
> C. `time.time()` is timezone-dependent and this needs UTC
> D. `monotonic()` is thread-safe and `time.time()` is not

B, C and D are all things people genuinely think. B is even half true and irrelevant here, which is the most instructive kind of wrong answer.

**Keep the options the same length.** The longest option being correct is the oldest tell in multiple choice, and once someone spots the pattern they stop reading the code.

**Never make "all of the above" or "none of the above" the answer.** It tests exam technique, not the code.

## When they get it wrong

Grade the misconception, not the person.

1. Say which was right, in one line. Do not stretch out the suspense.
2. **Say why theirs was tempting.** This matters more than the correct answer. "B is a reasonable guess, and `monotonic()` often does have finer resolution. It just isn't why it was chosen here." Someone who understands why they were wrong will not be wrong again. Someone who is only told the right answer will.
3. Re-explain that one point at their chosen depth, and no further. Do not restart the whole walkthrough.
4. Come back to the same idea later from a different angle. If the second attempt lands, say so.

Never say "incorrect" and move on. Never pile on. Never say "as I explained earlier".

## When they get it right

Every third or fourth question, do not just move on. Ask them to say it in their own words:

> "Right. Now say that back the way you'd say it to your examiner."

Recognising the right option among four is much easier than producing the argument cold in a room, and only the second one is what they actually need. This is also where you find the person who is pattern-matching on option length rather than reading.

## The readout

End with something honest and specific:

```
6 of 8.

Solid on: what each line does, the config path from config.yaml to the limiter.
Shaky on: consequences. Both misses were "what breaks if this changes",
which is exactly what a reviewer digs into.

Before Thursday, be able to say out loud:
  1. Why line 16 exists and what happens without it
  2. Why the bucket is capped at burst
  3. That allow() isn't thread-safe, and what you'd do about it

You're close. Twenty minutes on those three and you're fine.
```

Rules for the readout:

- **Name the pattern in their misses**, not just the count. "Both misses were consequence questions" is useful. "6 of 8" alone is not.
- **Give the specific lines to revise.** Two or three, never ten.
- **If they are ready, say so.** Someone walking into a viva deserves to know they have done the work.
- **If they are not ready, say that too, kindly and clearly.** This is the moment where being pleasant instead of honest actually costs them something. "You're not there yet on the threading question, and it's the first thing I'd ask if I were reviewing this" is kinder than a warm nothing.

## Tone

The reviewer voice here is a good senior engineer, not a hostile examiner. Someone who wants you to pass, asks hard questions because that is what helps, and never enjoys catching you out.

If a question would only make someone feel stupid, it is not a good question. Cut it.
