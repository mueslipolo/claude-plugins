---
name: expert-panel
description: |-
  Multi-agent expert panel for a genuinely open decision that benefits from several competing
  viewpoints (technology or architecture choice, strategy, trade-offs between real alternatives).
  Explores the topic, then spawns specialist sub-agents in parallel and synthesizes their views.
  Use when the user asks for a "panel", "expert panel", "panel of experts", "compare approaches",
  "pros and cons of X vs Y", "help me decide between", or faces a decision with lasting consequences.
  NOT for factual questions, simple recommendations, or clarifying the design of one task
  (use superpowers brainstorming for that), and NOT for adding a feature to an existing
  project (use backlog-keeper).
allowed-tools:
  - Agent
  - AskUserQuestion
  - WebSearch
  - WebFetch
  - mcp__fetch__fetch
  - Read
  - Grep
  - Glob
---

# Expert Panel

## Overview

Structured panel discussion that combines clarifying dialogue with parallel expert sub-agents.
The goal: understand the problem first, then get diverse expert perspectives, then synthesize.

## Process

```
Phase 1: CLARIFY   → Understand the topic (2-3 targeted questions)
Phase 2: MAP       → Select relevant expert agents
Phase 3: EXPLORE   → Spawn agents in parallel
Phase 4: SYNTHESIZE → Combine and present findings
```

## Phase 1: Clarify the Topic

Before spawning any agent, understand what the user actually needs.

**Ask 2-3 targeted questions** (one at a time, prefer multiple choice):

- What is the core problem or goal?
- What constraints exist? (tech stack, budget, timeline, existing infra, team size)
- What does success look like?

**Rules:**
- One question per message
- Prefer multiple choice via AskUserQuestion when possible
- Max 3 questions — don't interrogate, get enough context to spawn useful agents
- If the topic is already clear and specific, skip to Phase 2

## Phase 2: Map to Expert Agents

Select **2-4 relevant agents** from this mapping:

| Domain | Agent Type |
|--------|------------|
| DevOps / Platform / CI/CD | devops-engineer |
| IT Architecture / Integration | it-architect |
| System Admin / Infra / HA / DRP | sysadmin-expert |
| Business Analysis / Management | business-analyst |
| Data Science / Analytics / ML | data-scientist |
| Research / SOTA / Benchmarks | research-synthesizer |
| Security / Hardening / Compliance | security-engineer |
| Prompt Engineering / LLM Design | prompt-engineer |
| Fullstack Development | fullstack-developer |
| Architecture / System Design | feature-dev:code-architect |
| Code Review / Quality | feature-dev:code-reviewer |
| Infrastructure Review | infra-reviewer |
| General research | general-purpose |

**Selection criteria:**
- Pick agents that bring **different perspectives** on the topic
- At least one agent should challenge the obvious approach
- For cross-domain topics, pick agents from different domains
- For infrastructure decisions: always include both devops-engineer AND it-architect

## Phase 3: Explore via Parallel Agents

Spawn all selected agents **simultaneously** using the Agent tool.

**Auto-dispatch by domain** — use this mapping to pick the right agent name and model:

```
Agent(prompt: "[topic-specific prompt]", model: "[model]", agentName: "[name]")

Domain → Agent mapping:
├── DevOps / Platform     → agentName: "devops-engineer", model: "sonnet"
├── IT Architecture       → agentName: "it-architect", model: "opus"
├── System Admin / Infra  → agentName: "sysadmin-expert", model: "sonnet"
├── Business Analysis     → agentName: "business-analyst", model: "sonnet"
├── Data Science / ML     → agentName: "data-scientist", model: "sonnet"
├── Research / SOTA       → agentName: "research-synthesizer", model: "sonnet"
├── Prompt Engineering    → agentName: "prompt-engineer", model: "sonnet"
├── Security / Compliance → agentName: "security-engineer", model: "sonnet"
├── Fullstack Dev         → agentName: "fullstack-developer", model: "sonnet"
├── Architecture          → agentName: "code-architect", model: "opus"
├── Code Quality          → agentName: "code-reviewer", model: "sonnet"
├── Infrastructure Review → agentName: "infra-reviewer", model: "sonnet"
└── General / Other       → agentName: "general-analyst", model: "sonnet"
```

**Each agent prompt MUST include:**

```
Panel topic: [topic with context from Phase 1]

Context: [key constraints and goals identified]

Your task:
1. Propose 2-3 approaches from your domain expertise
2. For each approach: trade-offs, risks, and when it works best
3. Justify every recommendation with sources (docs, papers, experience)
4. State confidence level (HIGH/MEDIUM/LOW) for each claim
5. Flag anything you cannot verify
6. Highlight what you'd do differently from the obvious approach
7. Consider Swiss/European context if relevant (data residency, compliance, providers)
```

**Important:**
- Use `model: "opus"` for complex/architectural topics
- Use `model: "sonnet"` for straightforward domain questions
- All agents run in parallel — never sequential

## Phase 4: Synthesize

After all agents return, present a unified synthesis:

```markdown
## Synthesis: [Topic]

### Consensus
[What multiple agents agree on — strongest signal]

### Divergent Views
[Where agents disagree, with rationale from each side]

### Recommended Approach
[Best path forward, justified by agent findings]
[State which agent perspectives informed this recommendation]

### Trade-offs to Consider
[Key decisions the user still needs to make]

### Risk Assessment
[Implementation risks, mitigation strategies]

### Sources
[All sources cited by agents, deduplicated]

### Confidence: [LEVEL]
[Based on source agreement and verification quality]
```

## Creative Problem-Solving Techniques

When the panel hits a wall or the problem is genuinely hard, apply these:

### Lateral Thinking
- **Reversal**: What if we did the opposite? (e.g., instead of scaling up, scale to zero)
- **Analogy**: How do other domains solve this? (e.g., aviation checklists → deployment runbooks)
- **Constraint removal**: What if [constraint] didn't exist? Then work backwards to approximate

### Six Thinking Hats (adapted for tech)
- **White hat**: Pure facts and data — what do metrics/logs/monitoring say?
- **Red hat**: Gut feeling — what feels risky about this approach?
- **Black hat**: Devil's advocate — what will break, what are the failure modes?
- **Yellow hat**: Optimist — what's the best case scenario if this works?
- **Green hat**: Creative — unconventional solutions, emerging tech, novel combinations
- **Blue hat**: Process — are we solving the right problem? What's the decision framework?

### Pre-mortem
Before implementing, imagine it's 6 months later and the solution failed:
- What went wrong?
- What did we miss?
- What assumptions were incorrect?

## Edge Cases

### Topic too vague
Ask one clarifying question. If still vague after 2 questions, run the panel at the level of abstraction given.

### No obvious agent match
Use `general-purpose` agents with specific domain prompts. Always spawn at least 2.

### User wants to go deeper
After synthesis, offer to spawn additional agents on specific sub-topics that emerged.

### Quick panel
If user says "quick" or the topic is narrow, skip Phase 1 and spawn 2 agents directly.
