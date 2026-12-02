# Lesson 2: Subagents and Skills

## The one-line difference
- **Skill** = a *recipe* (instructions + optional files/scripts) that loads into the **current** conversation when needed.
- **Subagent** = a *separate worker* with its **own fresh context window**, own system prompt, own tools and model. It does a job and returns only a summary.
- **CLAUDE.md** = always-on memory. Skill = on-demand memory. Subagent = delegated work.

## Subagents
**What:** a Markdown file in `~/.claude/agents/` (all projects) or `.claude/agents/` (one project). Frontmatter = config, body = its system prompt.
```yaml
---
name: reviewer
description: When to use it (Claude reads this to decide delegation)
tools: Read, Grep, Glob, Bash     # omit = inherits all tools
disallowedTools: Agent, Write     # remove tools
model: opus                       # sonnet | opus | haiku | inherit
skills: [hackathon-judging]       # preload these skills into its context
effort: high
---
You are ... (its instructions)
```
**How to call:** automatic (Claude matches the `description`), or explicit: "use the reviewer agent to…", or `@"reviewer (agent)"`. In v2.1.334+ the `/agents` wizard is gone: edit the files directly; `/context` shows how many agents loaded.

**Why they help:**
1. **Context isolation**: a researcher reads 20 web pages; your main chat only receives a 20-line brief. Main context stays clean → better quality, longer sessions.
2. **Specialization**: a focused system prompt + preloaded skills beats one generalist prompt.
3. **Independence**: the reviewer didn't write the code, so it doesn't "grade its own homework".
4. **Parallelism**: two agents on independent lanes at once.
5. **Model choice per job**: Opus where judgment matters, Sonnet for volume.

**What they cost:** each starts cold, so it re-reads files it needs → tokens. Handoffs lose nuance. They can't ask you questions mid-task.
**Use when** the work is noisy (search, logs), independent (separate folder/lane), or needs fresh eyes (review).
**Don't use when** the task is tiny, or tightly coupled to what you're discussing right now. Do it in the main session.

**Our 8:** architect (Opus) · backend-engineer · frontend-engineer · ai-engineer · researcher · qa-tester (Sonnet) · reviewer (Opus, read-only) · demo-producer.
Design choices: all have `disallowedTools: Agent` (no runaway sub-sub-agents burning usage); each reports in ≤ 12-30 lines; each owns one folder.

## Skills
**What:** a folder `~/.claude/skills/<name>/SKILL.md` (+ optional templates/scripts). Frontmatter decides how it's used:
| Setting | Effect |
|---|---|
| (default) | You can type `/name`, and Claude auto-loads it when your request matches `description` |
| `disable-model-invocation: true` | Only you can trigger it (`/name`). Its description isn't loaded either → zero cost until used |
| `user-invocable: false` | Hidden from `/` menu; Claude-only background knowledge |
| `model: opus` | That skill's turn runs on Opus |
| `context: fork` + `agent: X` | Runs the skill inside a subagent instead of your chat |

Useful tricks inside SKILL.md: `$ARGUMENTS` (what you typed after the command), `` !`git status` `` (runs a command and injects the output before Claude reads it), links to supporting files that load only when needed.

**Two kinds in HackForge:**
- **Pipeline skills** (you trigger, `disable-model-invocation: true`): `/kickoff` `/research` `/architect` `/plan-tasks` `/build` `/verify` `/ship-demo` `/retro`
- **Knowledge skills** (Claude auto-loads, and agents preload): `fastapi-supabase-patterns` `react-ui-system` `llm-app-patterns` `hackathon-judging`

## How they fit together
```
you ──/kickoff──► main (Opus) ──► docs/PROBLEM.md ──► you pick angle
    ──/research─► main ──► researcher ×2 (parallel) ──► docs/RESEARCH.md
    ──/architect► main ──► architect (Opus) ──► docs/ARCHITECTURE/API/DATA ──► YOU APPROVE
    ──/plan-tasks► main (Opus) ──► TODO.md (lanes, AC) ──► YOU APPROVE
    ──/build────► main (Sonnet) ──► backend-eng ∥ frontend-eng (max 2) ──► main runs tests ──► commit
    ──/verify───► qa-tester ──► reviewer (Opus) ──► fixes ──► git tag demo-safe-Mx
    ──/ship-demo► demo-producer ∥ ai-engineer(demo mode) ──► checklist
```
The files in `docs/` are the shared memory between agents. That's why every agent reads docs instead of relying on chat history.

## Try it (verification)
1. `/context` → shows "8 agents" (Custom agents ≈ 600 tokens).
2. Type `/` → see kickoff, research, architect, plan-tasks, build, verify, ship-demo, retro.
3. Ask: "What skills and agents do you have available? One line each." → it should know the knowledge skills.
4. Ask: "Use the researcher agent: what is the current recommended way to install shadcn/ui with Vite? Brief only." → watch it delegate and come back with a short cited brief (and how little your context grew: `/context`).
