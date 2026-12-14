# Phase 1 review

## Baseline and scope

[Lauren Tan's pstack 0.15.51](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack) is the source of truth. The fork tracks `cursor/plugins` as `upstream`. The adapter lives outside both `pstack/` and the [regenerated Claude tree](../scripts/generate-pstack-harness-trees.mjs). No generated skills are committed.

We inventoried 643 upstream files, including the two manifests, license, guides, agents, skills, playbooks, script entry points, tests and dormant automation pack. The 60 installed skill names come from `pstack/skills`. [Benny](../pstack/automations/benny/README.md) has three additional automation-only skills, which upstream deliberately leaves out of discovery. The worker and comment-review briefs are available to native delegates. The Codex version of the worktree audit omits Cursor transcript access and reports unknown activity.

## Ports compared

These observations apply to the linked revisions. Their scopes differ from the current upstream snapshot.

| Reference | Useful precedent | Why this fork differs |
| --- | --- | --- |
| [lengjingxu/pstack-for-codex](https://github.com/lengjingxu/pstack-for-codex/tree/5f8a3e0) | Explicit invocation policy, sibling skill references and static validation | Its snapshot has 55 skills, renamed commands and an older unlimited budget. A copy-only install can leave obsolete files behind. |
| [michael-denyer/pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/8d24912/plugins/pstack/skills/poteto-mode/references/codex-tools.md) | Checks tool schemas, available capacity and independent review | Session hooks, SQLite effort inference and multi-host packaging add maintenance for a Codex-only adapter. |
| [robertguss/pstack-portable](https://github.com/robertguss/pstack-portable/blob/9897386/lib/sync.mjs) | Pinned generation, collision detection and repeatable sync tests | Multi-host configuration edits and excluding swarm would change this project's scope. Tracking a path alone cannot detect local edits. |
| [gannonh/open-pstack](https://github.com/gannonh/open-pstack/blob/4dd040b/UPSTREAM.md) | Documents inclusion decisions and tests collisions | Its selected 0.15.9 skill set, provider catalog and separate runner would move beyond compatibility. |

## Checked on macOS

- Codex CLI 0.177.4, Python 3.15.2, Git 2.55.0 and Node 26.13.0. The client supplied native delegation. It lacked `update_plan` in the live runs, which used chat checklists. Only one model vendor was available.
- The adapter suite checks the upstream file inventory, executable bits, license, exact principle text, links, invocation policy, nine role rows at three budgets and lifecycle behavior. It simulates an upstream change in a private Git fixture. The Codex app server returned 60 enabled repo skills at their expected paths with no errors, then zero after uninstall.
- Upstream documentation and generated harness checks passed. The installed decision logger appended safe TSV rows. Eleven installed statechart tests passed, comprising ten Lean corpus replays and a POSIX launcher test. These use fixtures. They do not prove a live theorem.

## Reproduce the model smoke test

In a new temporary repository save this as `pricing.py` and commit the fixture locally before installing. The values are cents.

```python
def total(items):
    return sum(price * quantity for price, quantity in items)

def shipping(items):
    return 0 if total(items) >= 5000 else 425

if __name__ == '__main__':
    for cents in [4999, 5000, 5001]:
        print(cents, shipping([(cents, 1)]))
```

Install with `--repo` as in the [guide](README.md). In the fixture, use an authenticated Codex CLI. This optional check consumes normal Codex usage.

```sh
codex -a never exec --ignore-user-config --ephemeral -s read-only --json \
  '$poteto-mode Investigate how the shipping threshold works in pricing.py. Run its example. Use $swarm for two independent read-only checks, one for a cart with multiple units and one for an empty cart. For this run use the small reasoning budget for the workers. Report evidence and any missing capabilities. No changes, commits, PRs or external actions.'
```

The run read `CODEX.md`, the Investigation playbook, the worker brief, principle leaves and unslop. The CLI logged two completed `spawn_agent` events with distinct recipients and two waits. The parent executed the example and both additional cases. At 4,999, 5,000 and 5,001 cents the charges were 425, 0 and 0. Two units at 2,500 each shipped free. An empty cart cost 425. Independent Python execution matched these results. The tracked diff was clean and the installed link remained untracked.

The parent reported low worker effort for the small budget. CLI events confirmed delegation but omitted the effort argument and effective compute level. The tests verify the requested mapping. Persistent preference writes, other clients, live cross-vendor judging, paid or third-party services, PR mutations, overnight wakes and full formal verification were outside the live run. This is compatibility evidence, not a benchmark or a release.
