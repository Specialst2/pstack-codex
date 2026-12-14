# pstack-codex

Run [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack) in Codex. Phase 1 targets **pstack 0.15.51**. The [original MIT license and attribution](../pstack/LICENSE) apply to pstack and this adapter. This fork keeps the upstream marketplace and its history intact.

## Try it in one repository

Use a local Git checkout on macOS or Linux with Python 3.9+, symlink support and a Codex client that reads [local skills](https://developers.openai.com/codex/skills/). Pick a trusted target repository and use its root path. No package install, service, API key or background process is required by the adapter.

```sh
git clone --branch codex/phase-1 https://github.com/Specialst2/pstack-codex.git
cd pstack-codex
python3 codex/pstack.py install --repo /path/to/project
```

Start a fresh Codex session in the target repository. In the CLI, find the skill with `/skills` or type `$`. Try a read-only task first.

```text
$poteto-mode Investigate how this project starts. Trace the entry point and cite the files. Do not change anything.
```

Use `$poteto-help` for the skill map. Start each new task with `$poteto-mode`. The 59 explicit skills use Codex's invocation policy. Only `$setup-pstack` also allows implicit activation.

## Models and delegation

The current chat owns the playbook. Codex [native subagents](https://developers.openai.com/codex/subagents/) receive the upstream role briefs by path, including the worker kickoff. This avoids requiring a custom agent type or writing to your agent registry. Workers share a filesystem. Scope writes separately. Delegation consumes normal Codex usage.

The [role table](CODEX.md#reasoning-budgets) retains the nine upstream roles, panel seats, judgment adjustments and verification exception. Large, medium and small start code work at xhigh, high and medium. Swarm workers start one level lower. To try a budget, name it in your prompt for that run. For persistent choices invoke `$setup-pstack` and confirm the table. It saves preferences in `$CODEX_HOME/pstack-models.md`, defaulting to `~/.codex/pstack-models.md`. Skills read that file when delegating. It is separate from Codex's own config.

Efforts are requests through native tools, subject to client, model and account limits. The adapter does not set the parent effort or guarantee an effective compute budget. It requires disclosure of unsupported settings and repeated vendors. A same-vendor model cannot provide a cross-vendor verdict.

## Install, update or remove

```sh
python3 codex/pstack.py install --repo /path/to/project
python3 codex/pstack.py update --repo /path/to/project
python3 codex/pstack.py uninstall --repo /path/to/project
```

For personal installation across projects use `--user` in place of `--repo /path/to/project` on every command. Choose one scope to avoid duplicate names. Check other collections for collisions. The installer checks direct skill directories in the selected scope.

- Installation creates one local symlink at `.agents/skills/pstack-codex` in the chosen repository or home. Keep the checkout in place. Do not commit this machine-specific link. The installer leaves Git ignores, AGENTS.md and Codex settings alone.
- The builder reads the reviewed, committed `pstack/` tree from Git, ignoring untracked and working-copy files. It generates a snapshot under `codex/build/<digest>/` in this checkout. Targets on the same build share that snapshot. Keep it read-only except for the watcher's dependency cache.
- To upgrade, review and fast-forward your fork checkout to the desired revision first, then run `update`. The command prepares a fresh snapshot and replaces only this checkout's link. It refuses foreign targets, modified builds and unreviewed upstream trees. Restart Codex after switching snapshots.
- Removal unlinks only that scope's link. Old builds, user preferences and any local edits stay on disk. Unlink all targets before moving or deleting the checkout. To recover from edits, save your changes, uninstall, move the edited snapshot aside and reinstall. Other links to that same snapshot will need the original build in place.
- To roll back, check out a previously reviewed adapter revision in this same clone and run `update` again. No install command fetches or merges code.

## Reviewing a new upstream revision

Use a clean branch based on the adapter. Add the remote once if missing. Review the whole incoming Git change and inspect the pstack changes in detail before merging.

```sh
git remote add upstream https://github.com/cursor/plugins.git
git fetch upstream main
git diff --stat HEAD...upstream/main
git diff HEAD...upstream/main -- pstack scripts/generate-pstack-harness-trees.mjs
```

When ready, merge that reviewed commit locally. Resolve conflicts and check that the upstream pstack tree is intact before refreshing its approval hash.

```sh
git merge --no-edit upstream/main
git diff --exit-code upstream/main HEAD -- pstack
git rev-parse HEAD:pstack > codex/upstream-tree
python3 -m unittest discover -s codex -v
node scripts/check-pstack-docs.mjs
node scripts/generate-pstack-harness-trees.mjs --check
```

Review the rendered changes, new dependencies, role defaults and any new host-specific behavior. Update bindings or inventory checks where warranted. Commit the reviewed tree hash with any necessary adapter changes. An unrelated marketplace change leaves the hash unchanged. Run `update` for each target only after the checks pass. The hash detects drift, it does not authenticate a publisher.

## Compatibility and limits

The upstream router, 60 skills, 24 principles, 22 playbooks, two role briefs, scripts and guide come from [pstack/](../pstack/). [build.py](build.py) changes host-specific instructions at install time. The upstream guides remain reference material for the original hosts. [CODEX.md](CODEX.md) governs the installed bindings.

- No Cursor cloud machines, custom mode persistence, webhook routines or secret cards. `$make-bot-ui` reports this before side effects. Benny remains dormant upstream. Native scheduling requires client support and authorization. An active thread cannot promise an overnight wake.
- The worktree audit reports chat activity as unknown and never recommends automatic removal. Recall, transcript audits, blind evaluations and independent reviews require scoped evidence and suitable models. Missing evidence stays unverified.
- External Cursor team-kit checks are not bundled. Use a real driver for live verification. The GitHub watcher needs GitHub CLI, credentials and Bun, which installs its locked dependencies on first use. Statechart needs a supported JS runtime and the relevant verifier for live proofs. See [the upstream requirements](../pstack/skills/statechart/SKILL.md).
- The installer does not bypass approvals. PRs, merges, deployments, messages and destructive operations remain subject to the user's authorization and host policies.

## Verify locally

Run `python3 -m unittest discover -s codex -v` from the clone. Tests create disposable repositories and homes. With Codex CLI on PATH the suite uses [app-server skills/list](https://developers.openai.com/codex/app-server/) before and after removal. Without it the discovery test is skipped. These tests run no model turns.

For a manual smoke test, start with a disposable Git repository containing a small executable example. Record the example output, install there, then ask `$poteto-mode` for a read-only investigation. Confirm that it reads the Investigation playbook, runs the example and leaves the tree unchanged. Ask `$swarm` for two independent read-only checks on a small budget. Verify two native spawns and both results. An authenticated live run consumes Codex usage. See [Phase 1 evidence and port comparisons](review.md).
