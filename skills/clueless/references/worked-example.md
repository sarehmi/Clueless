# Worked example: before and after

One snippet, explained twice. The first version is what most tools produce. The second is the Clueless standard.

> The code below is an illustrative sample written for this document, not real code from any project. In a real session every claim here would be verified by opening the actual files first (rule 1).

## The code

`app/limiter.py`

```python
 1  import time
 2  from app.config import load_config
 3
 4  _CFG = load_config()
 5
 6  class TokenBucket:
 7      def __init__(self, rate=None, burst=None):
 8          self.rate = rate if rate is not None else _CFG["limiter"]["rate"]
 9          self.burst = burst or self.rate
10          self._tokens = float(self.burst)
11          self._last = time.monotonic()
12
13      def allow(self, cost=1.0):
14          now = time.monotonic()
15          self._tokens = min(self.burst, self._tokens + (now - self._last) * self.rate)
16          self._last = now
17          if self._tokens >= cost:
18              self._tokens -= cost
19              return True
20          return False
```

Relevant neighbours: `config.yaml` holds `limiter.rate: 10`, `app/config.py:22` parses it, and `app/server.py:41` does `if not bucket.allow(): return 429`.

---

## Before: the typical explanation

> This is a token bucket rate limiter. The constructor sets the rate and burst from config, and `allow()` refills tokens based on elapsed time and returns True if there are enough tokens for the request, otherwise False. It's a standard algorithm for throttling requests.

Accurate, and almost useless under questioning. It teaches no syntax, names no consequences, mentions no other file, and would collapse on the first "why?".

---

## After: the Clueless pass

*(Beginner altitude. Delivered as three sections, not one message.)*

### Lines 1 to 4: setting up and loading configuration once

```python
 1  import time
 2  from app.config import load_config
 3
 4  _CFG = load_config()
```

**Line 1:** `import` pulls in code written elsewhere so we can use it here. `time` is a module that ships with Python, so no install is needed. After this line, the name `time` exists in this file.

**Line 2:** `from X import Y` is the narrower form: instead of the whole module, take one named thing out of it. `app.config` is a path where the dots mean folders, so this is the file `app/config.py`. So: from that file, take the function `load_config`. I checked it: it's defined at `app/config.py:22` and it returns a plain dictionary parsed from `config.yaml`.

**Line 4:** `=` is assignment, meaning "make the name on the left refer to the thing on the right". The `()` after `load_config` mean *call it now*; without the parentheses you'd store the function itself rather than its result. The leading underscore in `_CFG` is a convention, not a rule: it signals "internal to this module, don't import this from outside". Capitals signal "treat as a constant".

**Connects to:** `config.yaml` → parsed by `app/config.py:22` → lands here as `_CFG`. This is the whole path a config value takes to reach the limiter.

**If you removed it:** line 8 would raise `NameError` and the module would fail at import time, taking the server down at startup rather than at first request.

**Worth knowing:** this runs at *import* time, once. Editing `config.yaml` while the server is running changes nothing until restart.

> **If the examiner asks:** "When is the config read?"
> **You answer:** "Once, at module import, because line 4 is at module level rather than inside `__init__`. That's a deliberate trade: cheap per-request, but config changes need a restart."

Say **next** to continue.

### Lines 6 to 11: the constructor

```python
 6  class TokenBucket:
 7      def __init__(self, rate=None, burst=None):
 8          self.rate = rate if rate is not None else _CFG["limiter"]["rate"]
 9          self.burst = burst or self.rate
10          self._tokens = float(self.burst)
11          self._last = time.monotonic()
```

**Line 6:** `class` defines a template for objects. The `:` at the end opens a block, and everything indented under it belongs to that block. In Python, indentation *is* the grouping, where other languages use `{ }`.

**Line 7:** `def` defines a function; inside a class it's called a method. `__init__` is a special name Python calls automatically when you write `TokenBucket()`. `self` is the object being built, passed in automatically. `rate=None` is a default: callers may omit it, and then `rate` is `None`, Python's "no value" object.

**Line 8:** read the right side first. `A if C else B` is a conditional expression, so it evaluates to `A` when `C` is true, otherwise `B`. `_CFG["limiter"]["rate"]` is two dictionary lookups chained: get the `"limiter"` entry, then its `"rate"` entry. The `.` in `self.rate` means "the attribute named `rate` belonging to `self`". So: use the caller's rate if they gave one, else fall back to config.

**Line 9:** `or` here is not a boolean test, it's Python's fallback idiom: it evaluates to the left side if that is truthy, otherwise the right. **This is the sharp edge in the file:** `0` is falsy, so `TokenBucket(burst=0)` silently becomes `burst = self.rate`. Line 8 avoids that bug by testing `is not None` explicitly; line 9 does not. That inconsistency is exactly what a reviewer will circle.

**Line 10:** `float(...)` converts to a floating-point number. It matters because line 15 adds a fractional amount; starting from an integer would still work in Python 3, but the explicit float documents that tokens are continuous, not whole.

**Line 11:** `time.monotonic()` reads a clock that only ever moves forward. Deliberately *not* `time.time()`, which can jump backwards when the system clock is corrected by NTP. That would make `now - self._last` negative at line 15 and hand out a burst of free capacity.

**Connects to:** `app/server.py:38` constructs `TokenBucket()` with no arguments, so in production both values come from config.

> **If the examiner asks:** "Why `monotonic` and not `time.time()`?"
> **You answer:** "Wall-clock time can step backwards on NTP correction; monotonic can't. Since line 15 multiplies an elapsed interval by the rate, a backwards step would inject tokens that were never earned."
>
> **If they ask:** "Is there a bug here?"
> **You answer:** "Line 9 uses `or`, so an explicit `burst=0` is silently replaced by the rate. It should mirror line 8's `is not None` check."

Say **next** to continue.

### Lines 13 to 20: the decision

```python
13      def allow(self, cost=1.0):
14          now = time.monotonic()
15          self._tokens = min(self.burst, self._tokens + (now - self._last) * self.rate)
16          self._last = now
17          if self._tokens >= cost:
18              self._tokens -= cost
19              return True
20          return False
```

**Line 13:** the method the rest of the app actually calls. `cost=1.0` lets an expensive endpoint charge more than one token.

**Line 15:** the heart of it, read inside-out. `(now - self._last)` is seconds elapsed since the last call. `* self.rate` converts seconds into tokens earned, which is why `rate` is "tokens per second". Adding that to `self._tokens` refills the bucket. `min(self.burst, ...)` caps it: the bucket can never hold more than `burst`, so idling for an hour doesn't buy an hour's worth of requests.

There is no background timer anywhere in this file. Refill is computed lazily, on demand, from two numbers. That is the elegant part and it's worth saying out loud in a review.

**Line 16:** resets the clock reference. **Delete this line and the limiter stops limiting.** Every call would measure elapsed time from the object's creation, so the bucket refills to full every time and `allow()` always returns `True`.

**Line 17:** `>=` is "greater than or equal". `if` runs the indented block only when the condition holds.

**Line 18:** `-=` is shorthand for `self._tokens = self._tokens - cost`. Spending happens *only* on the success path, so a rejected request costs nothing, which is what stops a client under load from being permanently starved.

**Lines 19 and 20:** `return` hands a value back and exits immediately. Line 20 is reached only when line 17 is false, so no `else` is needed.

**Connects to:** `app/server.py:41`, which reads `if not bucket.allow(): return 429`. That is where `False` becomes an HTTP "Too Many Requests" the client actually sees.

**Not thread-safe:** lines 15 to 18 read then write shared state with no lock. Two threads can both pass line 17 on the last token. Fine under a single-threaded async server; a real bug under a thread pool.

> **If the examiner asks:** "Where's the refill timer?"
> **You answer:** "There isn't one. Refill is computed lazily at line 15 from elapsed time, so the limiter costs nothing while idle."
>
> **If they ask:** "What if two requests arrive at the same instant?"
> **You answer:** "On one thread they serialise and it's correct. Across threads it's a race. Lines 15 to 18 are a read-modify-write with no lock, so both could spend the same token. Fixing it means a `threading.Lock` around the body of `allow`."

That's the file. Want the **drill** round, where I ask and you answer?

---

## What changed

| | Before | After |
|---|---|---|
| Grounded | Assumed the algorithm | Opened `app/config.py`, `app/server.py`, quoted real lines |
| Altitude | One paragraph, one level | Defined `=`, `.`, `()`, `[]`, `:`, `or`, `-=`, indentation |
| Connections | None | `config.yaml` → `config.py:22` → `_CFG` → `server.py:41` → HTTP 429 |
| Consequences | None | Delete line 16 → limiter silently stops limiting |
| Defense | None | Six answerable reviewer questions |
| Honesty | Called it "standard" | Flagged the `or` bug and the thread-safety gap |
| Pace | One block | Three sections, user-driven |
