---
name: implementation-plan
description: |-
  Turn a review, audit, or long list of findings into one ordered remediation plan where every
  step keeps the app working, includes tests, and updates docs. Use when the user has MANY
  items to sequence: "make a plan from this review", "how do I fix all this", "prioritize these
  findings", "remediation plan", "refactoring plan", "migration plan", or right after
  vibe-audit when the user wants to proceed with fixes. NOT for planning a single feature or
  backlog task (use superpowers writing-plans) and NOT for roadmaps or milestones (use backlog-keeper).
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
  - Agent
  - AskUserQuestion
  - Write
  - Edit
---

# Implementation Plan

## Purpose

Transform a list of changes (from audit, review, feature request, or migration) into
an **ordered plan** where:
- The app stays working after every step
- Tests are written WITH each change (not "later")
- Docs stay in sync
- Sample data / fixtures are updated when schemas change
- No step depends on a later step

## Process

```
Phase 1: INVENTORY  → List all changes needed
Phase 2: DEPENDENCY → Map dependencies between changes
Phase 3: ORDER      → Topological sort into steps
Phase 4: DETAIL     → Flesh out each step
Phase 5: PRESENT    → User approves, then execute
```

## Phase 1: Inventory

Gather all changes from the input (audit report, review, feature list).
Categorize each:

| Category | Examples |
|----------|---------|
| Foundation | Project structure, config, CI, linting setup |
| Data model | Schema changes, migrations, seed data |
| Security | Auth, validation, secrets, headers |
| Core logic | Business logic fixes, new features |
| API | Endpoint changes, error handling, pagination |
| Frontend | UI fixes, new pages, form validation |
| Testing | Missing tests, fixture improvements |
| Docs | README, API docs, .env.example, comments |
| Cleanup | Dead code removal, naming fixes, formatting |

## Phase 2: Dependency Mapping

For each change, identify:
- **Blocks**: what must be done BEFORE this?
- **Enables**: what can be done AFTER this?
- **Touches**: which files/modules are affected?

Rules:
- Foundation always comes first
- Data model before code that uses it
- Security before new features
- Core logic before tests of that logic
- Cleanup last (don't polish what you might rewrite)

## Phase 3: Ordering Principles

```
1. Foundation & config (CI, linting, project structure)
2. Data model & migrations (schemas, seed data)
3. Security fundamentals (auth, validation, secrets)
4. Core fixes (bugs, broken logic, missing error handling)
5. Feature completion (missing endpoints, UI)
6. Testing (for everything above)
7. Documentation (README, API docs, examples)
8. Cleanup (dead code, naming, formatting)
```

**Grouping rule**: changes that touch the same files go in the same step.
This avoids merge conflicts and repeated context-loading.

## Phase 4: Step Detail

Each step must include:

```markdown
### Step N: [Title]

**Goal**: [One sentence — what this achieves]
**Files**: [List of files to create/modify]

**Changes**:
1. [Specific change]
2. [Specific change]

**Tests**:
- [ ] [Test to write/update for this step]

**Docs**:
- [ ] [Doc to update, if any]

**Data**:
- [ ] [Seed data / fixtures to update, if any]

**Verify (test locally)**: [Exact command or click path, and the expected result]
**Coherence check**: [What to verify still works]
```

## Phase 5: Present

Output the full plan as:

```markdown
## Implementation Plan: [Project Name]

**Source**: [Audit report / code review / feature request]
**Total steps**: [N]
**Estimated scope**: [S/M/L per step]

### Overview
| Step | Title | Scope | Dependencies |
|------|-------|-------|-------------|
| 1 | ... | S | none |
| 2 | ... | M | Step 1 |

### Detailed Steps
[Each step with full detail from Phase 4]

### Coherence Matrix
| Artifact | Updated in step(s) |
|----------|-------------------|
| README | 1, 7 |
| API docs | 5, 7 |
| Schema | 2 |
| Seed data | 2 |
| Tests | 3, 4, 5, 6 |
| CI config | 1 |
| .env.example | 1, 3 |
```

## After approval: backlog, then build

Once the user approves the plan, do not execute it from this skill.

1. **Record it in the backlog.** If the project has a backlog (see `backlog-keeper`), hand the
   plan to `backlog-keeper`: the whole plan becomes one milestone (an outcome, with a demo line)
   and each step becomes a task. The step's **Verify** command is the task's "Test locally"
   recipe, and its Tests / Docs / Data checkboxes feed "Done when". Do not keep a second,
   parallel list of steps in the plan file.
2. **Build one step at a time** with the superpowers flow (`writing-plans` for the step,
   `test-driven-development`, `executing-plans` or `subagent-driven-development`,
   `finishing-a-development-branch`). If superpowers is not installed, implement one step, run
   its Verify command and the Coherence Rules below, then ask before the next.
3. Never skip ahead and never combine steps without asking.

## Coherence Rules

After EVERY step, verify:
- [ ] App starts without errors
- [ ] Existing tests still pass
- [ ] New tests pass
- [ ] No import errors or missing dependencies
- [ ] README still accurate (or flagged for update in a later step)
- [ ] Sample data still works with current schema
