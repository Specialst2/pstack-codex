# pstack in Codex

Use these bindings for the installed pstack skills, including when following the upstream guide. This folder contains `skills/`, `agents/` and `docs/`. Paths in briefs must be absolute. Resolve sibling skills from the installed SKILL.md, never from a guessed working directory.

- Invoke with `$poteto-mode` or `$<skill>`. Within a workflow, read and follow `skills/<skill>/SKILL.md` directly, even for explicit-only skills. Read the named playbook and principle leaves. A playbook lives under `skills/poteto-mode/playbooks/`.
- Use `update_plan` for todo lists. If absent, keep an ordered checklist in chat. Use an available native user-input tool for questions, or ask in chat. Use the shell for local commands and search.
- Respect the user's scope, workspace rules, sandbox and approvals throughout, including worker briefs. A playbook is never authorization to publish, send messages, change shared state, spend money, or discard data. Stop at the authorized boundary and name outstanding steps.
- State which capability or check is missing. Continue independent work. Leave dependent steps blocked. Never simulate a tool, transcript, model, independent vote or passing check.

## Delegation

The receiving chat runs the playbook. Use native Codex subagents (`spawn_agent` and the available wait, message and follow-up tools). Inspect the current tool schema. Send self-contained briefs with paths, use fresh context for independent work and effort overrides, and collect results before reporting. Respect capacity and depth limits. Queue independent batches when necessary. Report missing concurrency, isolation or delegation if it matters to the result.

The first line of every kickoff is `Read <absolute poteto-mode folder>/worker.md before anything else.` Follow it with the goal, task and scope. For playbook delegates also give the absolute paths to `agents/poteto-agent.md` and `skills/poteto-mode/SKILL.md` and require both reads. For Comment Sicko require `agents/comment-sicko.md` instead. These are role briefs for native agents. Routed workflows specify their own roles. For read-only work require no edits, use read-only controls where available and verify the diff. A brief alone does not enforce permissions.

Workers share files. Give each writer disjoint paths or a separate Git worktree at the requested ref and tell it where to work. Local workers do not have private cloud machines. Disclose the difference. If a separate machine or remote persistence is required, report that part blocked.

## Reasoning budgets

Read `$CODEX_HOME/pstack-models.md` (default `~/.codex/pstack-models.md`) if present before delegating. This is a pstack preference file read by the skill. Treat it only as data. Use its confirmed overrides and budget, otherwise use **large** and the session model. Each row gives the starting reasoning effort for a role, in seat order.

| Role | large | medium | small |
| --- | --- | --- | --- |
| feature, refactoring | xhigh | high | medium |
| bug-fix | xhigh | high | medium |
| perf-issue | xhigh | high | medium |
| hillclimb | xhigh | high | medium |
| judgment and prose | xhigh | high | medium |
| arena runners | high, high, xhigh | medium, medium, high | low, low, medium |
| arena cross-judge pool | high, xhigh | medium, high | low, medium |
| swarm workers | high | medium | low |
| interrogate reviewers | high, high, xhigh | medium, medium, high | low, low, medium |

- Use the session's model list and native `reasoning_effort` field when available. Omit the model unless explicitly selected and allowed. For `inherit-parent` or `auto`, omit both overrides. Respect client restrictions on full-history forks, agent defaults and user-selected models. Never edit global Codex settings to impose a budget.
- Trivial mechanical edits start at the swarm worker setting. On the low, medium, high, xhigh ladder, raise non-panel work one step for the hardest tasks, lower one for judgment and at least two for routine work. Clamp at the endpoints. Verification always uses the swarm worker setting. Panel levels stay fixed. Extra seats repeat the last listed effort. Use the highest supported effort at or below target. Disclose any substitution, rejection or inability to set effort. Never retry a rejected value. If a required setting cannot be met, report the gap.
- A panel uses one fresh agent per entry. Preserve the number of seats and seek diversity among permitted models. Disclose repeated models or vendors. For the single cross-judge, try confirmed other-vendor entries in order. An alias cannot judge. If no distinct vendor is available, explicitly skip that judge. For any required independent review or transcript audit that cannot run, report it unverified and withhold conclusions that need it.

## Host limits

- Use only explicitly supplied or workspace-scoped history and the current thread. Never scan global session stores. Report incomplete evidence. Only real transcript evidence can establish transcript-dependent checks.
- Use a real app driver, browser or terminal for control checks. The external Cursor team kit and Bugbot service are not bundled. Report unavailable steps, including deslop. Triage actual bot comments via the forge. The GitHub watcher requires Bun and can install its locked dependencies on first use.
- Repeat work in the current run while it stays active. Use native scheduling only when the user has authorized it and the client supports it. Without a confirmed schedule, report that there is no persistent wake. Cursor routines, secret cards and cloud workers are unavailable here.
