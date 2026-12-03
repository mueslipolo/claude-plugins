---
name: plugin-release
description: |-
  Release a change to a Claude Code plugin marketplace repository: pick the version bump, keep
  plugin.json, marketplace.json and the README in step, run the checks and tests, then commit and push.
  Use when the user has edited a skill, hook or plugin in a marketplace repo and says "release",
  "publish", "bump the version", "ship this plugin", "push the plugin update", or asks whether the
  plugin is ready to release. NOT for application code, and NOT for opening a pull request on an
  ordinary project (use /ship).
allowed-tools:
  - Bash
  - Read
  - Edit
  - Grep
  - Glob
  - AskUserQuestion
---

# Plugin Release

A marketplace plugin is only updated on other machines when its `version` changes, so an edit
that is pushed without a bump never arrives. This skill makes the bump, and the files that must
agree with it, a checked routine instead of a memory.

Works in a repository with `.claude-plugin/marketplace.json` at the root and local plugins under
it. Plugins fetched from another repository (a `source` that is an object) are not touched.

## Steps

1. **See what changed.** `git status --short` and `git diff --stat origin/main` (use `HEAD` if
   there is no `origin/main`). Name the plugins touched. If nothing changed, say so and stop.
   Unrelated changes in the tree: ask whether to leave them out of the release.
2. **Run the check.** From the repository root:
   `python3 <this skill's folder>/scripts/check_release.py`
   It prints one line per problem: version not bumped, `plugin.json` and `marketplace.json`
   descriptions that differ, a `SKILL.md` whose `name` is not its folder or that has no
   `description`, a plugin missing from the README. It changes nothing.
3. **Choose the bump** for each changed plugin, using the diff, and say why in one line:
   - **patch** (0.1.0 → 0.1.1): wording, a fix, a corrected reference, no change in behaviour.
   - **minor** (0.1.1 → 0.2.0): a new skill, command or hook, or a new behaviour of an existing one.
   - **major** (0.2.0 → 1.0.0): a removed or renamed skill, a changed hook contract, anything
     that makes an existing use stop working.
   While the version starts with `0.`, a removal may be a minor bump; say that you chose it.
4. **Bring the files into step.** Edit `version` in the plugin's `plugin.json`. If the plugin's
   purpose changed (a skill added or removed), update its `description` in **both** `plugin.json`
   and `marketplace.json`, identically, and the README table row. Realign README tables if edited.
5. **Test.** Run the plugin's own tests if it has some (`tests/` folder: `python3 -m unittest
   discover -s plugins/<name>/tests`), then the check from step 2 again. It must end with
   `release check: OK`. Report any failure as it is; never edit a test to make it pass.
6. **Show the release** in a few lines: plugin, old → new version, the reason, files that will be
   committed. Wait for the user's OK.
7. **Commit.** Stage the plugin's files, the manifests and the README by name (not `git add -A`).
   One commit per release, message `<plugin>: <what changed> (vX.Y.Z)`.
8. **Push** only if the user says so. Then tell them the command for the machines that use it:
   `/plugin update <name>` (or `claude plugin update <name>` from a shell).

## Rules

- Never push, tag, or force anything without an explicit OK in this conversation.
- Never bump a version the user did not ask to release; for a bare "is it ready?", stop after step 2.
- One bump per release, however many commits it covers. Do not bump twice for the same push.
- If the check cannot read `origin/main` (no remote, shallow clone), say which base it used.
