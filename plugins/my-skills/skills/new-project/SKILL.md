---
name: new-project
description: |-
  Project inception from scratch: research existing solutions, challenge assumptions,
  make key tech decisions, THEN set up a new repository. Use ONLY when there is no existing
  codebase: "start a new project", "build X from scratch", "new repo", "greenfield project",
  "bootstrap a project", "scaffold a new app", "I have an idea for an app/tool".
  Runs research and creative challenge BEFORE any code and routes through the right pipeline
  based on project type. NOT for adding a feature or capability to an existing project
  (use backlog-keeper), and NOT for a single task inside a project that already has a backlog.
allowed-tools:
  - Agent
  - AskUserQuestion
  - WebSearch
  - WebFetch
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
  - Skill
---

# New Project Inception

## Overview

Structured orchestrator that takes a project idea from concept to a scaffolded repository with a
backlog. Research is mandatory. Creative challenge is mandatory. No code without evidence.
This skill is self-contained for phases 1-6, then hands off to `backlog-keeper` and superpowers.

```
Phase 1: VISION     --> Classify the project
Phase 2: RESEARCH   --> Find existing solutions (MANDATORY, never skip)
Phase 3: CHALLENGE  --> Challenge assumptions (MANDATORY)
Phase 4: ASSEMBLE   --> Pick expert team based on findings
Phase 5: DECISIONS  --> Parallel expert panel on stack, architecture, MVP
Phase 6: SCAFFOLD   --> Minimal repo skeleton (git, README, license, CLAUDE.md)
Phase 7: HAND OFF   --> backlog-keeper seeds BACKLOG.md, superpowers builds task 1
```

## Phase 1: Vision — Classify the Project

Ask the user to describe their project idea. Then classify along these axes:

| Axis | Options |
|------|---------|
| **Scale** | Solo, Small (2-5), Medium (5-15), Large (15+) |
| **Type** | CLI/Library, Web app, Mobile, API/Backend, Platform, Infrastructure/IaC, Hardware/IoT |
| **Novelty** | Solved problem, Partial solutions exist, Genuinely novel |
| **Clarity** | Crystal clear, Mostly defined, Exploratory |
| **User type** | Developer tool, Consumer, Enterprise, Internal |

Present the classification to the user for confirmation before proceeding.

**Output:** Project classification card saved to `docs/project-classification.md`.

## Phase 2: Research — Find Existing Solutions (MANDATORY)

**This phase NEVER gets skipped, even for "quick" projects.**

Spawn a research sub-agent (Agent tool, `general-purpose`, model `sonnet`):

```
Agent(
  description: "Research existing solutions",
  subagent_type: "general-purpose",
  model: "sonnet",
  prompt: "Research existing solutions for: [project idea]. Find top 5 alternatives (open source, SaaS, libraries). Evaluate maturity, community, limitations, license. Identify gaps vs user needs. Cite sources with links and say which claims you verified versus only saw in search snippets."
)
```

Use the agent's output to:

1. **Search for existing solutions** — open source, SaaS, libraries that solve the same problem
2. **Evaluate top 3-5 alternatives** — maturity, community, limitations, license
3. **Identify gaps** — what do existing solutions NOT do that the user needs?
4. **Check for prior art** — blog posts, papers, discussions about this problem space

Present findings as a decision point:

```
## Research Findings

### Existing Solutions
| Solution | Pros | Cons | Gap vs. your needs |
|----------|------|------|--------------------|
| ...      | ...  | ...  | ...                |

### Recommendation
- [ ] USE existing solution X (stop here, no project needed)
- [ ] FORK/EXTEND solution Y (smaller scope)
- [ ] BUILD from scratch (justified because: ...)

Awaiting your decision before proceeding.
```

**EXIT RAMP:** If an existing solution covers 80%+ of needs, recommend using it and stop.
The user decides. If they choose to stop, save the research report and exit gracefully.

**Output:** `docs/research-report.md`

## Phase 3: Challenge — Question Assumptions (MANDATORY)

**This phase NEVER gets skipped.**

Spawn a challenger sub-agent (Agent tool, `general-purpose`, model `opus`):

```
Agent(
  description: "Challenge project assumptions",
  subagent_type: "general-purpose",
  model: "opus",
  prompt: "Challenge assumptions for this project: [idea + classification]. Question: 1) Is this one project or three? 2) Is the assumed stack right? 3) Who actually needs this? 4) Which parts should use existing tools? Be constructive but rigorous."
)
```

The agent should challenge:

1. **Scope assumptions** — Is this actually one project or three? Too ambitious for MVP?
2. **Technical assumptions** — Is the assumed stack the right one? What about alternatives?
3. **User assumptions** — Who actually needs this? Have you validated demand?
4. **Build vs. integrate** — Which parts should be built, which should use existing tools?

Present as a brief challenge report. The user reviews and confirms or adjusts direction.

**Output:** `docs/assumptions-challenged.md`

## Phase 4: Assemble — Pick Expert Team

Based on Phase 1 classification and Phase 2-3 findings, select the expert team:

**Always included:**
- Architect (system design, scalability, tech stack)
- Strategist (scope, MVP definition, prioritization)

**Add by type:**

| Signal | Add specialist |
|--------|---------------|
| Web app / Platform | UX/Frontend expert |
| API / Backend | Backend/Infrastructure expert |
| Infrastructure / IaC | Infrastructure architect (ops, CI/CD, monitoring) |
| Data-heavy | Data architecture expert |
| Security-critical | Security expert |
| Developer tool | DX (developer experience) expert |
| Enterprise / Integration | Business analyst |
| Mobile | Mobile platform expert |

Experts are roles in a prompt, not installed agents. Each one is a `general-purpose` sub-agent.

**Team size:** 2 (solo/CLI) to 4 (large/platform). Never more than 5.

## Phase 5: Decisions — Parallel Expert Panel

Spawn all assembled experts **simultaneously** using the Agent tool:

```
# Example for a Web app project (all subagent_type: "general-purpose"):
Agent(description: "Architect", model: "opus", prompt: "You are the architect. Tech stack for [project]: recommend language, framework, key libraries. Justify choices.")
Agent(description: "Strategist", model: "sonnet", prompt: "You are the strategist. MVP scope for [project]: what's in v1, what's deferred. Prioritize ruthlessly.")
Agent(description: "UX expert", model: "sonnet", prompt: "You are the UX expert. UX for [project]: user flows, key screens, interaction patterns.")
```

Each expert addresses from their domain:

1. **Tech stack recommendation** — language, framework, key libraries (with justification)
2. **Architecture pattern** — monolith, microservices, serverless, etc. (with trade-offs)
3. **MVP scope** — what's in v1, what's deferred (with reasoning)
4. **Key risks** — what could go wrong from their perspective

After agents return, synthesize into:

```markdown
## Technical Decisions

### Stack: [chosen stack]
Rationale: [why, citing which experts agreed]

### Architecture: [chosen pattern]
Rationale: [why]

### MVP Scope
- IN: [features for v1]
- OUT: [deferred to v2+]

### Key Risks & Mitigations
1. [risk] → [mitigation]
```

Save decisions as ADRs (Architecture Decision Records) in `docs/decisions/`.

**Output:** `docs/decisions/001-tech-stack.md`, `docs/decisions/002-architecture.md`, `docs/decisions/003-mvp-scope.md`

## Phase 6: Scaffold — Minimal Repo Skeleton

Show the planned file list and wait for the user's OK, then create only what the decisions
justify:

- `git init`, default branch `main`, a `.gitignore` for the chosen stack that also ignores `.scratch/`
- `README.md` (what it is, how to run it, how to test it) and a `LICENSE` the user picked
- `CLAUDE.md` with the **Project conventions**: run locally, run tests, reset local data, stop
  services, and the backlog path. `backlog-keeper` reads these.
- Stack skeleton: the smallest runnable "hello" plus one passing test, nothing more
- Add a CI skeleton only if the user asks

Do not scaffold features. Everything else is backlog work.

**Output:** first commit on `main` containing the skeleton and the `docs/` files from phases 1-5.

## Phase 7: Hand Off — Backlog, Then Build

1. **Seed the backlog with `backlog-keeper`.** Invoke it with the MVP scope from Phase 5. Its
   intake rules apply: milestones are outcomes with a demo line, and every task is a small
   vertical slice with a "Test locally" recipe. Only Milestone 1 is detailed.
2. **Build task 1** with the superpowers flow (`brainstorming` → `writing-plans` →
   `test-driven-development` → `finishing-a-development-branch`), scoped to that single task.
3. **Close** with `backlog-keeper` (cleanup and backlog update).

If superpowers is not installed, build task 1 with the normal flow and keep the same gates.

**Final output checklist** (only items that were produced):

```
docs/
├── project-classification.md    # Phase 1
├── research-report.md           # Phase 2
├── assumptions-challenged.md    # Phase 3
└── decisions/
    ├── 001-tech-stack.md        # Phase 5
    ├── 002-architecture.md      # Phase 5
    └── 003-mvp-scope.md         # Phase 5
BACKLOG.md                       # Phase 7 (backlog-keeper)
CLAUDE.md, README.md, LICENSE    # Phase 6
```

## Edge Cases

### User says "just build it" / "skip the research"
Research is NOT optional. Briefly explain why: "Spending 5 minutes checking existing solutions can save days of building something that already exists." Run Phase 2 in quick mode (top 3 results only) but still run it.

### Idea is too vague
Stay in Phase 1. Ask up to 3 clarifying questions (one at a time). If still vague after 3 questions, classify as Exploratory and run one extra Phase 3 (Challenge) pass on the open question before Phase 2.

### User wants to pivot mid-way
Pause. Update the classification, re-run the affected phases (usually 3 and 5), and amend the
decision records. If the backlog already exists, let `backlog-keeper` re-slice it.

### Very small project (script, single file)
Classify as Solo + CLI + Clear. Run phases 2-3 in quick mode, skip the expert team (one architect view is enough), and keep the scaffold to a single file plus a test.
