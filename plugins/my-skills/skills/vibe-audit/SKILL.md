---
name: vibe-audit
description: |-
  Whole-codebase audit of AI-generated ("vibe-coded") projects. Identifies the failure patterns
  typical of LLM-written code and produces a prioritized remediation plan. Use when the user wants
  the entire repository assessed: "audit this codebase", "review my vibe code", "vibe coded",
  "AI generated code", "technical debt review", "what's wrong with this codebase".
  NOT for reviewing a diff, PR, or finished task (use superpowers requesting-code-review or
  /code-review), and NOT for questions about a single file or snippet.
allowed-tools:
  - Agent
  - Read
  - Grep
  - Glob
  - Bash
  - WebSearch
---

# Vibe-Code Audit

## The 12 Rules

These rules — adapted from Holzmann's power-of-ten and extended for AI-assisted engineering —
form the audit framework. Every finding maps to a rule. Every rule has an AI guardrail.

```
CONTROL & STRUCTURE
 01. Keep it linear       → No deep nesting, top-to-bottom readability, max 2 levels
 02. Bound every loop     → Explicit caps on retries, polls, recursion, crawlers

MEMORY & RESOURCES
 03. Know what you own    → Every open/acquire has a close/release, even on error paths
 04. One function, one job → 40-60 lines max, describable in one sentence without "and"

CORRECTNESS & OBSERVABILITY
 05. State your assumptions → Runtime assertions for preconditions and postconditions
 06. Never swallow errors   → No bare except/catch, no unchecked returns, always log or raise
 07. Narrow your state      → Local scope, explicit dependencies, no globals
 08. Surface your side effects → I/O and mutations visible at call site, not buried in helpers

ABSTRACTION & INDIRECTION
 09. One layer of magic    → Favour readable composition over clever indirection
 10. Warnings are errors   → Linters, type checkers, static analysis as hard gates in CI

WORKING WITH AI
 11. Read every line       → Treat AI output as unreviewed PR from absent contractor
 12. Tests first           → Tests define correctness before implementation begins
```

## Process

```
Phase 1: DISCOVER  → Map the codebase (files, deps, structure)
Phase 2: SCAN      → Parallel agents check against the 12 rules
Phase 3: CLASSIFY  → Rate and prioritize findings by rule
Phase 4: PLAN      → Hand off to implementation-plan skill
```

## Phase 1: Discover

Before reviewing code, understand what exists:

```
1. File structure (Glob: **/*.{py,ts,tsx,js,jsx,go,rs})
2. Dependencies (Read: package.json, pyproject.toml, go.mod)
3. Entry points (Read: main files, app factory, index)
4. Config files (Read: .env.example, docker-compose, CI config)
5. Tests (Glob: **/*test*, **/*spec*)
6. Docs (Read: README, docs/)
```

## Phase 2: Parallel Scan

Spawn 3 agents simultaneously. Each agent checks its assigned rules:

```
Agent 1 — Structure & Quality (sonnet):
"Audit this codebase against these rules:

 Rule 01 (Linear): Flag functions with >2 levels of nesting,
   deeply nested conditionals, complex early-exit chains.
 Rule 02 (Bounded): Check all loops, retries, polls, recursion
   for explicit upper bounds. Flag unbounded iterations.
 Rule 04 (Single job): Flag functions >60 lines or doing multiple
   things. Check if name matches what the function actually does.
 Rule 07 (Narrow state): Flag globals, module-level mutable state,
   class attributes used as shared state. Check data flows locally.
 Rule 09 (One layer): Flag deep abstraction chains, callback pyramids,
   dynamic dispatch that obscures what actually runs.

 Also check for AI-specific anti-patterns:
 - Dead code, unused imports, hallucinated packages
 - Copy-paste duplication across files
 - TODO/FIXME/HACK comments left by AI
 - Type safety gaps (any, untyped, missing schemas)
 - Naming inconsistencies"

Agent 2 — Safety & Correctness (sonnet):
"Audit this codebase against these rules:

 Rule 03 (Own resources): Trace every file handle, DB connection,
   HTTP client, lock, temp file — confirm cleanup on ALL paths
   including error branches.
 Rule 05 (Assertions): Check for runtime validation of preconditions
   and postconditions. Flag functions with implicit assumptions.
 Rule 06 (No swallowed errors): Find bare except/catch, empty error
   handlers, unchecked return values, silent failures.
 Rule 08 (Visible side effects): Flag I/O, mutations, network calls
   hidden inside helpers or pure-looking functions.
 Rule 10 (Warnings = errors): Check for linter/type-checker config,
   CI integration, whether warnings are enforced as failures.

 Also check security basics (this is a scan, not a pentest):
 - Hardcoded secrets, inconsistent auth between routes, missing
   input validation, injection (SQL, shell, template), OWASP Top 10
 - Dependency vulnerabilities (use the ecosystem's audit command if
   installed, e.g. npm audit, pip-audit), missing security headers
 For a deeper pass on a branch's changes, the user can run /security-review."

Agent 3 — Coherence & Process (sonnet):
"Audit this codebase against these rules:

 Rule 11 (Read every line): Look for signs of unreviewed AI output:
   contradictory patterns, hallucinated APIs, code that looks correct
   but doesn't match project conventions or actual dependencies.
 Rule 12 (Tests first): Check test coverage, test quality, whether
   tests define behavior or just exercise happy paths.
   Flag test theater (assertions that always pass).

 Also check project coherence:
 - Does README match what the code actually does?
 - Do tests actually test the real behavior?
 - Is sample/seed data consistent with schemas?
 - Are environment variables documented?
 - Do API docs (if any) match actual endpoints?
 - Are there orphaned files (referenced nowhere)?
 - Is the project structure consistent?"
```

## Phase 3: Classify Findings

Merge all agent findings into one report. Every finding references its rule:

```markdown
## Vibe-Code Audit Report

**Project**: [name]
**Files reviewed**: [count]
**Overall health**: [CRITICAL / NEEDS WORK / DECENT / SOLID]

### Rule Compliance Summary
| Rule | Status | Key Finding |
|------|--------|-------------|
| 01. Linear control flow | PASS/WARN/FAIL | ... |
| 02. Bounded loops | PASS/WARN/FAIL | ... |
| 03. Resource ownership | PASS/WARN/FAIL | ... |
| 04. Single-responsibility | PASS/WARN/FAIL | ... |
| 05. Explicit assumptions | PASS/WARN/FAIL | ... |
| 06. Error handling | PASS/WARN/FAIL | ... |
| 07. Narrow state | PASS/WARN/FAIL | ... |
| 08. Visible side effects | PASS/WARN/FAIL | ... |
| 09. Minimal indirection | PASS/WARN/FAIL | ... |
| 10. Warnings as errors | PASS/WARN/FAIL | ... |
| 11. Code reviewed | PASS/WARN/FAIL | ... |
| 12. Tests first | PASS/WARN/FAIL | ... |

### Critical (fix before anything else)
| # | Finding | Rule | File(s) |
|---|---------|------|---------|

### Major (fix soon)
| # | Finding | Rule | File(s) |
|---|---------|------|---------|

### Minor (improve when touching these files)
| # | Finding | Rule | File(s) |
|---|---------|------|---------|

### Coherence Issues
| # | What says X | What says Y | Resolution |

### Positive Findings
- [What's already well done — don't break these]

### Missing Entirely
- [ ] Tests
- [ ] Error handling
- [ ] Input validation
- [ ] Logging / observability
- [ ] Runtime assertions
- [ ] Linter / type-checker in CI
- [ ] Health endpoint
- [ ] API documentation
- [ ] .env.example
- [ ] CI/CD pipeline
- [ ] Docker setup
```

## Phase 4: Hand Off

After presenting the report, ask:

> "Want me to create an implementation plan from these findings?
> I'll order the fixes so nothing breaks, include tests with each step,
> and keep docs in sync."

If yes → trigger `implementation-plan` skill with the audit findings.

## AI-Generated Code Anti-Patterns (by rule)

| Pattern | Rule | How to Detect | Severity |
|---------|------|--------------|----------|
| Deep nesting / spaghetti flow | 01 | >2 indent levels in functions | MAJOR |
| Unbounded retry / poll loops | 02 | No max iteration cap | CRITICAL |
| Leaked resources on error path | 03 | Open handles without finally/defer/with | CRITICAL |
| God functions (>60 lines) | 04 | Line count, multiple responsibilities | MAJOR |
| No precondition assertions | 05 | Functions with implicit assumptions | MAJOR |
| Swallowed errors (bare except) | 06 | Empty catch, unchecked returns | CRITICAL |
| Global / module-level mutable state | 07 | Shared state modified from multiple sites | MAJOR |
| Hidden side effects in helpers | 08 | I/O buried in pure-looking functions | MAJOR |
| Abstraction pyramids | 09 | >1 level of indirection to trace a call | MINOR |
| No linting / type-checking in CI | 10 | Missing config or CI step | MAJOR |
| Hallucinated imports | 11 | `import` of packages not in deps | CRITICAL |
| Inconsistent auth | 11 | Some routes protected, others not | CRITICAL |
| README fantasy | 11 | Docs describe features that don't exist | MAJOR |
| Test theater | 12 | Tests that always pass, no real assertions | MAJOR |
| No tests at all | 12 | Missing test files | CRITICAL |
| Dead code | 11 | Functions/classes never called | MAJOR |
| Environment leaks | 06 | Hardcoded URLs, ports, credentials | CRITICAL |
| Cargo-cult abstractions | 09 | AbstractFactoryProvider for 2 cases | MINOR |
| Inconsistent naming | 11 | camelCase + snake_case mixed | MINOR |
