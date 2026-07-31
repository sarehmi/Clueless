# Examples

Worked transcripts: the same code explained the way most tools explain it, then the way Clueless does. They exist to make the target depth concrete, both for contributors, and for anyone deciding whether this skill is worth installing.

| Example | Language | Shows |
|---|---|---|
| [Token bucket rate limiter](../skills/clueless/references/worked-example.md) | Python | Word-level syntax, a config value traced across three files, two real bugs caught mid-explanation, six drill questions |
| [SQL Execution Order: WHERE vs HAVING](sql-execution-order.md) | SQL | Explains the temporal mismatch between reading code and database execution, highlighting the consequences of moving aggregate filters. |

## Where transcripts live

There are two homes, and the split is deliberate:

- **`skills/clueless/references/`**: the canonical example the skill itself loads at runtime, on demand. Keep this small. Every file here costs context when it loads.
- **`examples/`** (here): everything else. Extra languages, extra domains, longer transcripts. These are documentation for humans; the skill never loads them, so they can be as long as they need to be.

## Contributing an example

Pick a snippet with real teaching value, something where the obvious reading is wrong, or where the interesting part is how it connects to another file. Trivial code makes a boring transcript.

Each example should show all seven rules doing visible work:

1. **Grounded.** Reference real neighbouring files and line numbers, even in an illustrative sample. If the code is invented for the example, say so at the top, like the Python one does.
2. **Depth.** State which of the three depths you're demonstrating: Simple, Standard or Deep.
3. **Connections.** At least one `file:line` to `file:line` trace.
4. **Consequences.** At least one "delete this line and X breaks".
5. **Defense.** At least two "if the examiner asks / you answer" pairs.
6. **Digestible.** Split into sections with continue prompts, not one wall.
7. **Honest.** If the sample code has a flaw, catch it. A transcript that praises broken code teaches the wrong instinct.

End with a short before/after table like the Python example does, so the difference is legible at a glance.

Add your file here, add a row to the table above, and open a PR.
