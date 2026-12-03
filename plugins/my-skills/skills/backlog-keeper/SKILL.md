---
name: backlog-keeper
description: Project-management layer that runs BEFORE planning or coding a new feature and AFTER finishing a task. Use this skill whenever the user asks to add, build, implement, or support a new feature or capability ("I want...", "can we add...", "let's build...", "next feature"), asks what to work on next, mentions the backlog, milestones, or roadmap, or says a task is done / finished / merged. It places the request in the backlog, slices it into small, locally testable tasks grouped under milestones, and on completion runs a safe cleanup (branch, worktree, temp files, processes, test data) and updates the backlog. Do NOT use for questions, explanations, typo fixes, or other tiny changes. If the superpowers plugin is installed, run this first, then hand each task to its brainstorming / planning / TDD flow.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - AskUserQuestion
  - Skill
---

# Backlog Keeper

A thin, simple project-management layer. It answers three questions that
per-feature workflows do not:

1. **Where does this request fit in the whole project?**
2. **How do we slice it so every piece is small, understandable, and testable locally?**
3. **Is the workspace clean again once a piece is done?**

It does not replace brainstorming, planning, TDD, or code review. It sits above
them: **intake (this skill) → build (superpowers or normal flow) → close (this skill)**.

## Working with superpowers

If the superpowers plugin is installed, this skill is the outer frame and
superpowers is the inner loop. The two must not fight over the same moment.

**Ordering (the key rule).** Superpowers' `brainstorming` and
`using-superpowers` ask to run before any feature work. For a new feature or
"what's next?" request, backlog-keeper **intake runs first**, because it decides
*which task* is being built. Brainstorming then runs *inside* that one task,
never over the whole feature. Any "task is done" moment goes to the **Close**
phase, which calls superpowers' finishing skill rather than duplicating it.

**Skill names.** Superpowers skills are written below as `superpowers:<name>`.
If superpowers is installed as standalone skills (for example through
`sbx skills add`), the same skills are named plain `<name>`, such as
`brainstorming`. Treat both forms as the same skill and use whichever is listed.

**Division of labor.** Never do a superpowers skill's job yourself, and never
let it redo ours:

| Moment | Owner | Skill |
|---|---|---|
| Place request, slice into tasks, write backlog | backlog-keeper | (this skill, Phase 1) |
| Clarify design of ONE task | superpowers | `superpowers:brainstorming` |
| Isolated workspace for the task | superpowers | `superpowers:using-git-worktrees` |
| Step-by-step plan for the task | superpowers | `superpowers:writing-plans` |
| Execute the plan | superpowers | `superpowers:subagent-driven-development` or `superpowers:executing-plans` |
| Write code | superpowers | `superpowers:test-driven-development` |
| Bug found while building | superpowers | `superpowers:systematic-debugging` |
| Review between tasks | superpowers | `superpowers:requesting-code-review` |
| Claim "it works" | superpowers | `superpowers:verification-before-completion` |
| Merge / PR / discard branch, remove worktree | superpowers | `superpowers:finishing-a-development-branch` |
| Leftovers: temp files, processes, test data, debug code, backlog update | backlog-keeper | (this skill, Phase 2) |

**Handing context across.** When invoking a superpowers skill for a task,
pass it the task ID, its one-sentence description, its **Test locally** recipe,
and its **Done when** checks. These are the acceptance criteria. The plan from
`writing-plans` must make that recipe pass, and the brainstorm stays scoped to
this single task. Treat the backlog task as the approved scope: do not let
brainstorming widen it. Extra ideas go to the Inbox (see Scope-creep rule).

**Where files live.** Superpowers writes its specs and plans to its own
folders (typically `docs/superpowers/`). Do not copy them into the backlog.
In the backlog, add at most a one-line pointer under the task, for example
`Plan: docs/superpowers/plans/<file>.md`.

**Branch and worktree.** If superpowers creates the branch or worktree, record
what it created next to the task (do not create a second one). If this skill
creates it first, pass the name to `using-git-worktrees` so it reuses it.
Either way, one task ID maps to one branch.

**No double cleanup.** `finishing-a-development-branch` already merges or opens
the PR and removes the worktree. In Phase 2, run it first, then only do what it
did not cover: check the worktree is really gone, then the rest of the cleanup
table (temp files, processes, test data, debug leftovers, docs, backlog).

**Without superpowers.** Everything still works: build with the normal flow
and skip the hand-offs above.

## When to run, and when not to

Run for: new features, new capabilities, "what's next?", requests that touch
several parts of the project, and any "task is done" moment.

**Skip the ritual** (just do the work) for: typos, one-line fixes, renames,
questions, explanations, and anything doable in a few minutes with an obvious
check. If unsure, say in one line that you are treating it as small and
proceed. For small tasks that still created a branch, run only the *light
close* (see Phase 2).

## Step 0: Resolve context (every time, before anything else)

1. **Find the backlog path.**
   - Use the path stated in the project's CLAUDE.md if there is one.
   - Otherwise use `BACKLOG.md` at the repository root.
   - If no file exists, offer to create one from the template below and wait
     for the user's OK. Do not create it silently.
2. **Read the backlog fully.** Then read `git log --oneline -20` and
   `git status`, so you know what is actually done versus what the backlog claims.
3. **Adopt the existing format.** If the backlog already has a structure
   (headings, checkbox style, ID scheme, language), follow it. Never migrate
   it silently. Suggest structural changes separately and let the user decide.
   Write in the language the backlog is already written in.
4. **Find project conventions**: how to start the app, run tests, reset local
   data, stop services. Look in CLAUDE.md, README, or a "Project conventions"
   section in the backlog. If you cannot find them and a task needs them, ask
   once, then offer to record the answer in the backlog under "Project conventions".
5. **Stale check.** Look for leftovers from earlier tasks: merged branches
   still present, extra worktrees (`git worktree list`), tasks marked in
   progress with no recent commits. If any, mention them in one short list and
   offer to run cleanup before starting new work. Do not delete without approval.

## Phase 1: Intake (new feature request)

1. **Restate the intent** in one sentence: "You want X so that Y." If Y is
   unclear, ask one question. Only one.
2. **Place it.** Decide, with a short reason:
   - fits an existing milestone,
   - needs a new milestone, or
   - is really two or more milestones in disguise (say so and split).
3. **Priority call.** State whether it should jump the queue or wait, and why,
   relative to the current milestone. The user decides.
4. **Slice it into tasks** following the task rules below.
5. **Confirmation gate.** Show the proposed placement and task list in a compact
   form, then wait for the user's OK or edits. Do not write to the backlog
   before this.
6. **Write to the backlog** (only the approved content).
7. **Hand off.** Start the first task with the normal build flow (with
   superpowers: brainstorming → writing-plans → TDD, and its worktree and
   branch skills if the project uses them; see "Working with superpowers").
   Create the branch with a name that maps to the task ID, for example
   `t1.2-login-session`, and record branch (and worktree path, if any) next to
   the task, with status in progress.

Keep the intake output short. A good intake is about 15 lines, not a document.

### Rules for a good task

- **Vertical slice**: it delivers one visible behavior. "Login returns a
  session cookie" is good. "Build the DB layer" is not.
- **Small**: one session or one PR. If it cannot be described in one sentence,
  split it.
- **Local test recipe (mandatory)**: an exact command, URL, or click path the
  user can run on their machine, with the expected result. A task without a
  test recipe is not ready, so do not add it as ready.
- **Done when**: one to three observable checks.
- **Explicit dependencies**: name the task IDs it depends on, if any.
- **One task in progress at a time** unless the user says otherwise.
- **No hidden scope**: refactors, cleanups, or "while we're here" work become
  their own tasks or go to the Inbox.

### Rules for milestones

- Written as an **outcome** ("Users can pay"), never an activity ("Payment work").
- Each has a **demo line**: how you would show it working in two minutes. This
  is how we know when to stop.
- About 3 to 6 tasks per milestone. More than that means it is two milestones.
- Detail only the **current and next** milestone. Later ones stay as one-liners.
  This avoids over-planning.

## Backlog template

Use this only when creating a new backlog or when the existing one is empty.
Adapt headings to the project's language.

```markdown
# Backlog

## Goal
One paragraph: what this project is trying to become.

## Project conventions
- Run locally: `...`
- Run tests: `...`
- Reset local data: `...`
- Stop services: `...`

## Milestone 1: <outcome in plain language>   [in progress]
Demo: <how to show it working in two minutes>

- [x] T1.1 <one-sentence task>
- [~] T1.2 <one-sentence task>
    Branch: t1.2-short-name
    Worktree: ../project-t1.2   (omit if none)
    Test locally: <exact command / URL / click path> → <expected result>
    Done when: <observable check 1>; <observable check 2>
    Depends on: T1.1
- [ ] T1.3 <one-sentence task>
    Test locally: ...
    Done when: ...

## Milestone 2: <outcome>   [planned]
(one-liner only until it becomes the next milestone)

## Inbox
Unsorted ideas and discoveries. One line each, with where it came from.

## Icebox
Decided not now. One line each, with the reason.

## Decisions
- <date> Chose X over Y because Z.

## Retro notes
- Milestone 1: what we learned, what changes for the next one (two lines max).
```

Status markers: `[ ]` todo, `[~]` in progress, `[x]` done.

## Phase 2: Close (a task is done)

A task is done only when it is verified **and** the workspace is clean.

1. **Verify.** Run the task's local test recipe again and check every "done
   when" item. Report pass or fail honestly. If the recipe did not work as
   written, fix the recipe in the backlog.
2. **Integrate.** Hand over to the normal finish flow (with superpowers: its
   finishing-a-development-branch skill): merge or open a PR, as the project does.
3. **Cleanup.** Follow the cleanup procedure below.
4. **Update the backlog.**
   - Tick the task, remove the branch and worktree lines.
   - Note in one line whether the test recipe worked as written.
   - Move any discoveries to the Inbox. Do not expand the current task.
   - If the milestone's demo now works, mark the milestone done, add a
     two-line retro note, and ask whether to detail the next milestone.
5. **Propose the next task**: name it, say why it is next, and wait for "go"
   or a reprioritization.

### Light close (small tasks)

If a small task created a branch: check it is merged, delete it, confirm
`git status` is clean, and stop. No backlog changes unless the task was in it.

## Cleanup procedure

### What to check

| Area | Action |
|---|---|
| Branch | Delete the local feature branch once merged. Delete the remote branch only if the PR is merged and the project's convention allows it. |
| Worktree | `git worktree remove <path>`, then `git worktree prune`. |
| Temp files | Scratch scripts, debug logs, `*.orig`, `tmp/`, ad hoc fixtures created for this task. |
| Debug leftovers | `console.log`, `print`, debug flags, `.only` / `.skip` in tests, commented-out code, TODOs left by this session. |
| Processes | Dev servers, watchers, containers started for testing. Stop only those started during this task. |
| Test data | Local DB rows, seeded users, uploaded files created while testing. Use the project's reset command from "Project conventions". |
| Dependencies | Packages added for experiments but not used in the final change. |
| Docs | README, `.env.example`, or changelog if the task changed setup or behavior. |
| Working tree | `git status` clean, back on the main branch, up to date with the remote. |

### Safety rules (non-negotiable)

- **Never delete unmerged or unpushed work.** Before removing a branch, check
  that it is merged (`git branch --merged <main>`) and has no unpushed commits.
  If in doubt, keep it and say so.
- **Dry run first.** List exactly what would be removed, grouped by area, then
  wait for one OK. No silent `rm -rf`, no force-deleting branches (`-D`)
  without explicit approval.
- **Only remove what this task created.** Use the branch and worktree recorded
  in the backlog and files you created during the session. Never touch
  pre-existing untracked files or other people's branches.
- **Unrelated changes in the working tree?** Stop and ask (stash, commit, or
  leave), rather than cleaning them up.
- **Prefer prevention.** During the task, put scratch work in one gitignored
  folder (for example `.scratch/`) so cleanup is one removal. Confirm it is
  gitignored before relying on it.
- **Report, don't hide.** End with a short summary: what was removed and what
  was deliberately kept, with the reason.

## Scope-creep rule

If, while working, you discover extra work ("we should also...", a bug nearby,
a refactor opportunity):

- do **not** silently expand the current task,
- add one line to the Inbox with the context,
- mention it to the user in one sentence, and continue the current task.

## Output style

- Short and scannable. The user wants project management that is simple and efficient.
- Ask at most one question at a time, and only when it blocks progress.
- Show proposals as compact lists. Never dump the whole backlog back at the user.
- Never claim something is done or cleaned up without having checked it.
