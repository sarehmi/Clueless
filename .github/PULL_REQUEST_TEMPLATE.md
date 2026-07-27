## What this changes

<!-- One or two sentences. -->

## Why

<!-- If this changes the method in SKILL.md, describe the session that went wrong.
     Preferences are not reasons; transcripts are. -->

## Checklist

- [ ] `python3 scripts/validate_skills.py` passes
- [ ] I installed this branch (`cp -r skills/clueless ~/.claude/skills/`) and ran it on real code I didn't write
- [ ] `SKILL.md` is still under the 5000-token budget, with new depth going into `references/` or `examples/`
- [ ] Nothing here lets the model explain code it hasn't opened (rule 1 outranks everything)
- [ ] No phrasing that could land as "you should already know this" (rule 7)

## Token impact

<!-- Required if you touched SKILL.md, since every user pays this on every activation.
     Before / after from the validator output, or "none" for docs-only changes. -->

Before: ~N tokens → After: ~N tokens

## Session evidence

<!-- For method changes, paste the before/after of a real session. This is the single most
     persuasive thing you can put in a PR here. -->
