#!/usr/bin/env python3
"""Validate every skill in skills/ before it ships.

Catches the failures that silently break a skill at load time:
  - frontmatter that isn't valid YAML (an unquoted "word: word" in the
    description is the classic one, and it kills the whole skill)
  - a `name` that doesn't match its folder, so the host can't resolve it
  - a thin description, which means the skill never triggers
  - a SKILL.md body over the token budget, which crowds the context window
  - relative links that point at files that don't exist

Run: python3 scripts/validate_skills.py
"""

import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, "skills")

TOKEN_BUDGET = 5000
CHARS_PER_TOKEN = 3.5  # deliberately conservative, so we warn early
MIN_DESCRIPTION_CHARS = 200
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

errors = []
warnings = []


def fail(where, msg):
    errors.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def split_frontmatter(text, rel):
    """Return the raw frontmatter block and the body, or (None, None)."""
    if not text.startswith("---\n"):
        fail(rel, "must start with a '---' frontmatter fence on line 1")
        return None, None
    end = text.find("\n---", 3)
    if end == -1:
        fail(rel, "frontmatter is never closed with '---'")
        return None, None
    return text[4:end], text[end + 4:]


def check_skill(skill_dir):
    folder = os.path.basename(skill_dir)
    path = os.path.join(skill_dir, "SKILL.md")
    rel = os.path.relpath(path, ROOT)
    before = len(errors)

    if not os.path.isfile(path):
        fail(os.path.relpath(skill_dir, ROOT), "no SKILL.md in this skill folder")
        return

    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    if "\r\n" in text:
        fail(rel, "contains CRLF line endings; use LF")

    raw, body = split_frontmatter(text, rel)
    if raw is None:
        return

    try:
        meta = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        # This is the one that bites: an unquoted colon in a long description.
        fail(rel, f"frontmatter is not valid YAML -> the skill will not load.\n    {exc}")
        return

    if not isinstance(meta, dict):
        fail(rel, "frontmatter must be a YAML mapping")
        return

    name = meta.get("name")
    if not name:
        fail(rel, "frontmatter has no 'name'")
    else:
        if name != folder:
            fail(rel, f"name '{name}' does not match its folder '{folder}'")
        if not NAME_PATTERN.match(str(name)):
            fail(rel, f"name '{name}' must be lowercase kebab-case")

    desc = meta.get("description")
    if not desc:
        fail(rel, "frontmatter has no 'description'")
    else:
        if "\n" in desc.strip():
            fail(rel, "description must fold to a single line")
        if len(desc) < MIN_DESCRIPTION_CHARS:
            warn(rel, f"description is only {len(desc)} chars; thin descriptions rarely trigger")
        if '"' not in desc:
            warn(rel, "description has no quoted trigger phrases")

    if "user-invocable" in meta and not isinstance(meta["user-invocable"], bool):
        fail(rel, "user-invocable must be true or false")

    tokens = int(len(body) / CHARS_PER_TOKEN)
    if tokens > TOKEN_BUDGET:
        fail(rel, f"body is ~{tokens} tokens, over the {TOKEN_BUDGET} budget; move depth into references/")

    check_links(path, body)
    if len(errors) == before:
        print(f"  ok  {rel}  (~{tokens} tokens, name={name})")

    for extra in sorted(walk_markdown(os.path.join(skill_dir, "references"))):
        at = len(errors)
        with open(extra, encoding="utf-8") as fh:
            check_links(extra, fh.read())
        if len(errors) == at:
            print(f"  ok  {os.path.relpath(extra, ROOT)}")


def walk_markdown(directory):
    if not os.path.isdir(directory):
        return
    for dirpath, _, filenames in os.walk(directory):
        for filename in filenames:
            if filename.endswith(".md"):
                yield os.path.join(dirpath, filename)


def check_links(path, text):
    rel = os.path.relpath(path, ROOT)
    for target in LINK_PATTERN.findall(text):
        target = target.split("#")[0].strip()
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
        if not os.path.exists(resolved):
            fail(rel, f"link points at a file that does not exist: {target}")


def check_github_yaml():
    """Issue forms and workflows are YAML too, and break the same way SKILL.md does.

    An unquoted "word: word" inside a description silently disables the whole form,
    which is exactly the bug this script was written for.
    """
    targets = []
    for sub in (".github/ISSUE_TEMPLATE", ".github/workflows"):
        directory = os.path.join(ROOT, sub)
        if not os.path.isdir(directory):
            continue
        targets += [
            os.path.join(directory, f)
            for f in sorted(os.listdir(directory))
            if f.endswith((".yml", ".yaml"))
        ]

    for path in targets:
        rel = os.path.relpath(path, ROOT)
        try:
            with open(path, encoding="utf-8") as fh:
                yaml.safe_load(fh)
        except yaml.YAMLError as exc:
            fail(rel, f"is not valid YAML -> GitHub will ignore this file.\n    {exc}")
            continue
        print(f"  ok  {rel}")


def check_docs():
    """Root and docs/ markdown, so a doc nobody imports still can't rot unnoticed."""
    targets = [os.path.join(ROOT, f) for f in sorted(os.listdir(ROOT))
               if f.endswith(".md") and os.path.isfile(os.path.join(ROOT, f))]
    for sub in ("docs", "examples", ".github"):
        directory = os.path.join(ROOT, sub)
        if os.path.isdir(directory):
            targets += [os.path.join(dp, f)
                        for dp, _, fns in os.walk(directory)
                        for f in sorted(fns) if f.endswith(".md")]

    for path in targets:
        rel = os.path.relpath(path, ROOT)
        before = len(errors)
        with open(path, encoding="utf-8") as fh:
            check_links(path, fh.read())
        if len(errors) == before:
            print(f"  ok  {rel}")


def check_manifests():
    """A plugin.json name that drifts from the skill name breaks /plugin install."""
    import json

    for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            fail(rel, "missing")
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                json.load(fh)
        except json.JSONDecodeError as exc:
            fail(rel, f"is not valid JSON: {exc}")
            continue
        print(f"  ok  {rel}")


def main():
    if not os.path.isdir(SKILLS_DIR):
        print("no skills/ directory", file=sys.stderr)
        return 1

    print("checking skills...")
    skill_dirs = [
        os.path.join(SKILLS_DIR, entry)
        for entry in sorted(os.listdir(SKILLS_DIR))
        if os.path.isdir(os.path.join(SKILLS_DIR, entry))
    ]
    if not skill_dirs:
        fail("skills/", "contains no skill folders")

    for skill_dir in skill_dirs:
        check_skill(skill_dir)
    check_manifests()
    check_github_yaml()
    check_docs()

    # Everything on stdout so CI logs stay in order.
    for warning in warnings:
        print(f"  WARN  {warning}")
    for error in errors:
        print(f"  FAIL  {error}")

    if errors:
        print(f"\n{len(errors)} error(s)")
        return 1
    print(f"\nall good ({len(skill_dirs)} skill(s), {len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
