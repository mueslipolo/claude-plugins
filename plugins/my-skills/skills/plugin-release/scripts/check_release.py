#!/usr/bin/env python3
"""Check a Claude Code plugin marketplace before it is released. Standard library only.

    python3 check_release.py [--root DIR] [--base REF]

Checks, for every plugin of `.claude-plugin/marketplace.json` that lives in the repository:
  - its `plugin.json` exists and agrees with the marketplace on name and description;
  - it has a `version`, and the version is bumped when the plugin changed since BASE
    (default `origin/main`, else `HEAD`; uncommitted and untracked files count as changes);
  - each `skills/<dir>/SKILL.md` has frontmatter whose `name` is the folder name and a `description`;
  - the README mentions the plugin.
Prints one line per problem and exits 1 when there is any, 0 otherwise. Never changes a file.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

VERSION = re.compile(r"^\d+\.\d+\.\d+$")


def git(root, *args):
    """Run git in root; return stdout, or None when git fails."""
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def default_base(root):
    return "origin/main" if git(root, "rev-parse", "--verify", "-q", "origin/main") else "HEAD"


def load_json(path, problems):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        problems.append(f"{path}: cannot read as JSON ({error})")
        return None


def frontmatter(text):
    """Return the top-level `key: value` pairs of a SKILL.md frontmatter, or None if it has none."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    pairs, key = {}, None
    for line in match.group(1).splitlines():
        top = re.match(r"([A-Za-z_-]+):\s*(.*)$", line)
        if top:
            key = top.group(1)
            pairs[key] = top.group(2).strip()
        elif key and line.startswith((" ", "\t")) and pairs[key] in ("", "|", "|-", ">", ">-"):
            pairs[key] = "text"  # a block scalar with content
    return pairs


def check_skills(plugin_dir, problems):
    for skill in sorted((plugin_dir / "skills").glob("*/")):
        file = skill / "SKILL.md"
        if not file.is_file():
            problems.append(f"{skill}: no SKILL.md")
            continue
        pairs = frontmatter(file.read_text(encoding="utf-8"))
        if pairs is None:
            problems.append(f"{file}: no frontmatter")
            continue
        if pairs.get("name") != skill.name:
            problems.append(f"{file}: name {pairs.get('name')!r} is not the folder name {skill.name!r}")
        if not pairs.get("description"):
            problems.append(f"{file}: empty description")


def changed_since(root, base, plugin_dir):
    """Files of the plugin that differ from BASE, or None when BASE cannot be read."""
    rel = plugin_dir.relative_to(root).as_posix()
    diff = git(root, "diff", "--name-only", base, "--", rel)
    new = git(root, "ls-files", "--others", "--exclude-standard", "--", rel)
    if diff is None or new is None:
        return None
    return [name for name in (diff + new).splitlines() if name]


def check_version(root, base, plugin_dir, version, problems):
    if not VERSION.match(str(version)):
        problems.append(f"{plugin_dir.name}: version {version!r} is not MAJOR.MINOR.PATCH")
        return
    manifest = (plugin_dir / ".claude-plugin" / "plugin.json").relative_to(root).as_posix()
    old = git(root, "show", f"{base}:{manifest}")
    if old is None:
        return  # new plugin: nothing to bump
    try:
        old_version = json.loads(old).get("version")
    except ValueError:
        return
    changed = changed_since(root, base, plugin_dir)
    if changed and old_version == version:
        problems.append(f"{plugin_dir.name}: {len(changed)} file(s) changed since {base} but version is still {version}")


def check(root, base):
    problems = []
    market = load_json(root / ".claude-plugin" / "marketplace.json", problems)
    if market is None:
        return problems
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    for entry in market.get("plugins", []):
        source = entry.get("source")
        if not isinstance(source, str):
            continue  # fetched from another repository: not ours to check
        name, plugin_dir = entry.get("name"), (root / source).resolve()
        manifest = load_json(plugin_dir / ".claude-plugin" / "plugin.json", problems)
        if manifest is None:
            continue
        if manifest.get("name") != name:
            problems.append(f"{name}: plugin.json name is {manifest.get('name')!r}")
        if manifest.get("description") != entry.get("description"):
            problems.append(f"{name}: description differs between plugin.json and marketplace.json")
        check_version(root, base, plugin_dir, manifest.get("version"), problems)
        check_skills(plugin_dir, problems)
        if f"`{name}`" not in readme:
            problems.append(f"{name}: not mentioned as `{name}` in README.md")
    return problems


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", default=".", help="repository root (default: current directory)")
    parser.add_argument("--base", help="git ref the released version is compared with")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    problems = check(root, args.base or default_base(root))
    for problem in problems:
        print(problem)
    print("release check: OK" if not problems else f"release check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
