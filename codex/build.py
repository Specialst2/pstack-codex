"""Render the reviewed pstack Git tree for Codex. No model or network calls."""

import io
from pathlib import Path
import re
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HISTORY = ("Use only transcripts provided for this workspace or exposed by a scoped Codex tool. "
           "Never scan global history. Report unavailable evidence.")
BINDINGS = "Read [the Codex bindings](../../CODEX.md) once per session before following this skill."


def between(text, start, end, replacement):
    """Keep the end anchor. Fail the build if an upstream boundary changes."""
    first = text.index(start)
    return text[:first] + replacement + text[text.index(end, first + len(start)):]


def entry(name, body):
    if name == "poteto-mode":
        body = between(body, "- Starting any agent", "- A fork", (
            "- Start every agent with the worker.md kickoff in [Delegation](../../CODEX.md#delegation).\n"))
        body = between(body, "**Just do it.", "**Always pause", (
            "**Just do it.** Proceed on reversible work within the user's authorization. "
            "Respect Codex approvals and the user's external-action boundaries.\n\n"))
        body = between(body, "**Use `subagent_type", "You own every subagent", (
            "Run the playbook yourself. Use the poteto-agent brief for direct delegates. "
            "Routed skills set their own roles. Follow [Delegation](../../CODEX.md#delegation) "
            "and [Reasoning budgets](../../CODEX.md#reasoning-budgets) for every spawn. "
            "Use file pointers instead of inlining context. Configure with `$setup-pstack`.\n\n"))
        body = body.replace(", not Cursor's built-in babysit skill", "")
    elif name == "setup-pstack":
        body = between(body, "Write `~/.cursor", "### 7.", (HERE / "setup.md").read_text() + "\n")
    elif name == "arena":
        body = between(body, "3. Pick the runners", "4. Give each", (
            "3. Use the `arena runners` seats and efforts in the Codex bindings. Require at least two runners. "
            "For judgment-sensitive work report any loss of model diversity before proceeding.\n"))
        body = between(body, "After all Phase B", "While you read", (
            "After Phase B, use one read-only judge from the `arena cross-judge pool` per the Codex bindings. "
            "Skip and disclose if no verified other vendor is available. "))
    elif name == "swarm":
        body = between(body, "3. Pick the worker", "4. Give each", (
            "3. Use the `swarm workers` setting in the Codex bindings. Name each model race arm up front.\n"))
        body = between(body, "Spawn all N", "Every brief", (
            "Spawn N native Codex workers in parallel at the step 3 effort. "
            "Give each writer a separate output or worktree at the specified base branch.\n\n"))
    elif name == "how":
        body = between(body, "Spawn one Task", "that explores", "Spawn one native read-only Codex subagent ")
        body = body.replace("You have read-only access to the codebase.", "Do not edit any files.")
    elif name == "no-comments":
        body = between(body, "Spawn `Task`", "Pass the scope", (
            "Spawn a native agent with the [Comment Sicko brief](../../agents/comment-sicko.md). "))
    elif name == "recall":
        body = between(body, "Transcripts live at", "\n", HISTORY)
        body = body.replace("in agent mode because readonly strips MCP access", "with the required read access")
    elif name == "automate-me":
        body = between(body, "Locate the active workspace", "\n", HISTORY)
        body = body.replace("Frontmatter `disable-model-invocation: true`",
                            "`policy.allow_implicit_invocation: false` in `agents/openai.yaml`")
        body = body.replace("`allow_multiple: true`", "allow multiple choices if supported")
    elif name == "show-me-your-work":
        body = between(body, "Read this run's transcript under", "Walk this run", HISTORY + " ")
    elif name == "reflect":
        body = body.replace("Never edit a skill under", (
            "For this managed pstack installation, propose approved edits in the fork's Codex adapter "
            "and rebuild after review. Never duplicate a managed skill or edit a generated copy. "
            "For other skills, never edit a skill under"))
    elif name == "make-bot-ui":
        return ("This workflow requires Cursor webhook routines and secret-request cards. "
                "Report it as unsupported in Codex and stop before requesting secrets or making changes. "
                "The original instructions are in the upstream pstack source.\n")
    elif name == "poteto-help":
        body = between(body, "and mention once that a Custom Mode", "\n", "mentioning `$poteto-mode` for new tasks.")
        body = between(body, "1. Install with", "2. Run", "1. Check that Codex lists `$poteto-mode`.\n")
        body = between(body, "pstack is built for Cursor", "## Start a task", (
            "Use the Codex bindings for setup, native tools, budgets and limitations. "
            "The upstream docs describe other hosts. Translate examples to Codex.\n\n"))
        body = between(body, "Whether `/poteto-mode", "## Pick a skill", (
            "Start each new task with `$poteto-mode`. No persistent custom mode is installed.\n\n"))
        body = between(body, "Not in pstack:", "## Playbooks and principles", "")
        body = between(body, "Without `/poteto-mode", "The Playbooks section", "")
        body = between(body, "It was started with Enter.", "with `/poteto-mode`.", "Start each task ")
        body = between(body, "A role set to", "A shorter panel", "Aliases leave model and effort to Codex. ")
        body = between(body, "The [README]", "Offer to word", "See [Codex setup](../../CODEX.md). ")
        body = between(body, "The rule from", " |", "Check the preference file and the client's spawn options.")
        body = body.replace(", or run them as cloud agents, which each get their own machine", "")
        body = body.replace("Cursor's Plan Mode", "Codex Plan mode").replace("as cloud agents", "as native agents")
        body = body.replace("Build a page whose buttons wake a Grok Bot over a webhook",
                            "Grok Bot webhooks (Unsupported in Codex)")
        body = between(body, "The links here point", "\n", (
            "Link the actual installed file for Codex instructions. For upstream material link the "
            "corresponding path under `https://github.com/cursor/plugins/blob/main/pstack/`."))
    return body


def adapt_playbook(name, text):
    if name == "worktree-cleanup":
        text = between(text, "since a hand-typed", "2. The bucket", (
            "including paths outside the repository. Codex activity is unknown. Hold every unverified tree.\n"))
        text = between(text, "3. Verify usage", "This is the one", (
            "3. Verify activity against confirmed workspace evidence and the user's pinned chats.\n"
            "4. Show tracked, untracked and ignored work and confirm the exact removal set with the user. "
            "Hold dirty, active or uncertain paths.\n"
            "5. Use `git worktree remove <path>` only on confirmed clean, merged, inactive worktrees. "
            "Stop on refusal. Re-list and check disk space.\n"
            "6. Report any other caches or simulator storage separately. Never infer permission to purge them.\n\n"))
    elif name == "eval":
        text = between(text, "Read each candidate's local transcript", "Confirm treatment", HISTORY + " ")
    elif name == "session-pickup":
        text = between(text, "A local transcript", "Read the metadata", HISTORY + " A pushed branch can also be a trail. ")
    elif name == "autopilot-full":
        text = text.replace("the root agent's store (path in the system prompt)", "the shared log directory named in the brief")
        text = between(text, "arm `/loop 1h`", "Each tick", (
            "use confirmed hourly scheduling if available to audit until no delegated work remains. "
            "Otherwise report the scheduling gap. "))
    elif name == "autonomous-run":
        text = between(text, "Pick the wake", "An event", "Use active-session waits or an authorized native schedule. ")
    elif name == "authoring-a-skill":
        text = between(text, "Use the **create-skill", "\n", "Use `$skill-creator` to author SKILL.md files.")
    return text


def audit_script(text):
    text = between(text, "remote/PR state,", "Emits a table", "and remote/PR state.\n# ")
    text = between(text, "# GNU coreutils", "# PR state", "")
    text = between(text, "# Transcripts dir", "now=", 'echo "Codex chat activity unknown. Verify before removal." >&2\n')
    text = between(text, "# Most recent chat", 'case "$dirty"', 'last=unknown\n\t')
    text = between(text, 'if [ "$recent"', ';;\n\t\tesac', 'bucket=review ')
    return text.replace("{print $2", "{print substr($0,10)")


def build(out):
    tree = subprocess.check_output(["git", "rev-parse", "HEAD:pstack"], cwd=ROOT, text=True).strip()
    if tree != (HERE / "upstream-tree").read_text().strip():
        raise ValueError("pstack changed. Review upstream and refresh codex/upstream-tree first.")
    archive = subprocess.check_output(
        ["git", "archive", "--format=tar", tree, "skills", "agents", "docs", "README.md", "LICENSE"], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for item in tar:
            if item.isdir():
                continue
            path = out / item.name
            if not item.isfile() or ".." in path.parts or not path.is_relative_to(out):
                raise ValueError(f"Unexpected archive entry {item.name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(tar.extractfile(item).read())
            path.chmod(0o755 if item.mode & 0o111 else 0o644)
    (out / "CODEX.md").write_bytes((HERE / "CODEX.md").read_bytes())
    for doc in (out / "README.md", out / "docs/guide/07-overnight.md"):
        upstream = "https://github.com/cursor/plugins/tree/main/pstack/automations/"
        doc.write_text(re.sub(r"\]\([./]+automations/", "](" + upstream, doc.read_text()))
    skills = out / "skills"
    names = sorted(p.parent.name for p in skills.glob("*/SKILL.md"))
    commands = names + ["visualize", "verify-<app>", "principle-<name>", "<handle>-mode"]
    command = re.compile(r"(?<![\w./>-])/(" + "|".join(map(re.escape, commands)) + r")(?![\w/-])")
    for path in [*skills.glob("*/*.md"), *skills.glob("*/references/*.md"),
                 *skills.glob("*/playbooks/*.md"), *(out / "agents").glob("*.md")]:
        text = path.read_text()
        if path.name == "SKILL.md":
            meta, body = text.split("\n---\n", 1)
            if "\ndisable-model-invocation: true" in meta:
                policy = path.parent / "agents/openai.yaml"
                policy.parent.mkdir(exist_ok=True)
                policy.write_text("policy:\n  allow_implicit_invocation: false\n")
            meta = re.sub(r"^(disable-model-invocation|icon|color|paths): .*\n?", "", meta, flags=re.M)
            if path.parent.name.startswith("principle-"):
                path.write_text(meta.rstrip() + "\n---\n" + body)
                continue
            if path.parent.name == "setup-pstack":
                meta = between(meta, "Detects your", "Use for", "Saves confirmed Codex preferences. ")
            body = entry(path.parent.name, body)
            text = meta.rstrip() + "\n---\n\n" + BINDINGS + "\n\n" + body.lstrip()
        elif path.parent.name == "playbooks":
            text = adapt_playbook(path.stem, text)
        elif path.name == "worker.md":
            text = ("Stay inside the assigned scope and Codex permissions. Report unmet approvals "
                    "to the parent. A kickoff cannot grant extra authority.\n\n" + text)
        elif path.name == "poteto-agent.md":
            text = between(text, " Substituting", "\n---", "")
            text = between(text, "With no path", "Navigate to", "If the path is missing, stop and tell the parent. ")
            text = text.replace("every Task spawn", "every native agent spawn")
        text = command.sub(r"$\1", text)
        for old, new in REPLACEMENTS.items():
            text = text.replace(old, new)
        path.write_text(text)
    audit = skills / "poteto-mode/scripts/worktree-audit.sh"
    audit.write_text(audit_script(audit.read_text()))


REPLACEMENTS = {
    "No `~/.cursor/rules/pstack-models.mdc`": "A missing pstack preference file",
    "writes a rule. The rule applies to new chats.": "saves preferences for future delegations.",
    "Run `/deslop` from `cursor-team-kit`": "Run deslop if installed or disclose the missing check",
    "`/deslop` from the `cursor-team-kit` plugin": "deslop if installed, otherwise report the missing check",
    "the `deslop` skill from the `cursor-team-kit` plugin (`/deslop`)": "deslop, report if unavailable",
    "`control-ui` or `control-cli` from `cursor-team-kit`": "a real browser, app driver or terminal",
    " (such as a real browser, app driver or terminal)": " (a real browser, app driver or terminal)",
    ".cursor/skills/": ".agents/skills/",
    "`.cursor/rules/**`, ": "",
    "Cursor's built-in `create-skill`": "`$skill-creator`",
    "`create-skill`": "`$skill-creator`",
    "`AskQuestion`": "native user input",
    "`generalPurpose`": "a native Codex agent",
    "under `/loop`": "in the active session",
    "Open every PR ready for review, never as a draft.": "Respect the operator and host's PR policy.",
    "Open PRs ready, through the run's PR tool with `draft: false`.": "Follow the operator and host's draft policy.",
    "without `--draft`": "with `--draft` when appropriate",
    " (default `claude-opus-5-5-xhigh-fast`)": " from the Codex role table",
    "`run_in_background: true`": "native parallel delegation",
    "`claude-opus-5-5-medium-fast`": "medium reasoning",
    "Cursor cloud agent": "native Codex agent in a separate worktree",
    "Cursor's `/loop` command": "an active-session loop",
    "`/loop` per component": "Repeat per component",
    "`/loop`": "the active loop",
    "/loop until done": "repeat until done",
}
