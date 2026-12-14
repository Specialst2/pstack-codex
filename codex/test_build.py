from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest

from build import ROOT, build


SOURCE = ROOT / "pstack"


class Fidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name)
        build(cls.out)

    def test_inventory_and_permissions(self):
        tracked = subprocess.check_output(
            ["git", "ls-tree", "-r", "HEAD:pstack", "skills", "agents", "docs", "README.md", "LICENSE"],
            cwd=ROOT, text=True)
        expected = set()
        for line in tracked.splitlines():
            mode, _, _, relative = line.split(maxsplit=3)
            expected.add(relative)
            path = self.out / relative
            self.assertTrue(path.is_file(), relative)
            self.assertEqual(bool(path.stat().st_mode & 0o111), mode == "100755", relative)
            if relative == "LICENSE" or ("/scripts/" in relative and path.name != "worktree-audit.sh"):
                self.assertEqual(path.read_bytes(), (SOURCE / relative).read_bytes(), relative)
        actual = {str(p.relative_to(self.out)) for p in self.out.rglob("*") if p.is_file()}
        extras = {"CODEX.md"} | {f"skills/{p.parent.name}/agents/openai.yaml"
                                  for p in SOURCE.glob("skills/*/SKILL.md") if p.parent.name != "setup-pstack"}
        self.assertEqual(actual, expected | extras)
        self.assertIn("Copyright (c) 2026 Lauren Tan", (self.out / "LICENSE").read_text())

    def test_skills_and_invocation(self):
        skills = list(self.out.glob("skills/*/SKILL.md"))
        self.assertEqual(len(skills), 60)
        self.assertEqual(len(list(self.out.glob("skills/principle-*/SKILL.md"))), 24)
        self.assertEqual(len(list(self.out.glob("skills/poteto-mode/playbooks/*.md"))), 22)
        for path in skills:
            original = (SOURCE / path.relative_to(self.out)).read_text()
            text = path.read_text()
            self.assertIn(f"\nname: {path.parent.name}\n", text)
            self.assertNotIn("disable-model-invocation:", text)
            if "disable-model-invocation: true" in original:
                self.assertEqual((path.parent / "agents/openai.yaml").read_text(),
                                 "policy:\n  allow_implicit_invocation: false\n")
            if path.parent.name.startswith("principle-"):
                self.assertEqual(text, original.replace("disable-model-invocation: true\n", ""))
        router = (self.out / "skills/poteto-mode/SKILL.md").read_text()
        self.assertIn("$poteto-mode", router)
        self.assertIn("playbooks/<title>.md", router)
        self.assertIn("poteto-agent", router)
        self.assertIn("worker.md", router)

    def test_commands_do_not_rewrite_paths(self):
        skills = self.out / "skills"
        author = (skills / "automate-me/SKILL.md").read_text()
        self.assertIn(".agents/skills/<handle>/<handle>-mode/SKILL.md", author)
        self.assertIn("~/.agents/skills/<handle>-mode/", author)
        self.assertIn("$<handle>-mode", author)
        verify = (skills / "create-verification-skill/SKILL.md").read_text()
        self.assertIn(".agents/skills/verify-<app>/SKILL.md", verify)
        recipes = (skills / "poteto-help/references/recipes.md").read_text()
        self.assertIn("$verify-<app>", recipes)
        help_text = (skills / "poteto-help/SKILL.md").read_text()
        self.assertNotIn("their own machine", help_text)
        self.assertIn("Unsupported in Codex", help_text)

    def test_runtime_instructions(self):
        for path in [self.out / "README.md", *(self.out / "docs").rglob("*.md")]:
            self.check_links(path)
        for folder in ["skills", "agents"]:
            for path in (self.out / folder).rglob("*.md"):
                if "scripts" in path.parts:
                    continue
                text = path.read_text()
                self.assertNotRegex(text, r"\.cursor/|claude-opus-|gemini-4-|claude-fable-|subagent_type|"
                                    r"generalPurpose|run_in_background|AskQuestion|agent-transcripts|"
                                    r"\x60Task\x60|/loop\b|/deslop\b|cursor-team-kit|/add-plugin\b", str(path))
                self.check_links(path)
        audit = self.out / "skills/poteto-mode/scripts/worktree-audit.sh"
        subprocess.run(["bash", "-n", audit], check=True)
        self.assertNotRegex(audit.read_text(), r"\.cursor|bucket=safe")
        self.assertIn("unsupported in Codex", (self.out / "skills/make-bot-ui/SKILL.md").read_text())

    def check_links(self, path):
        for link in re.findall(r"\]\(([^ )]+)\)", path.read_text()):
            if "://" not in link:
                self.assertTrue((path.parent / link.split("#")[0]).exists(), f"{path} -> {link}")

    def test_effort_table_matches_upstream_defaults_and_shifts(self):
        setup = (SOURCE / "skills/setup-pstack/SKILL.md").read_text()
        rows = [line.split(": ", 1) for line in setup.splitlines() if re.match(r"^[a-z, -]+: claude-", line)]
        self.assertEqual(len(rows), 9)
        bindings = (self.out / "CODEX.md").read_text()
        ladder = ["xhigh", "high", "medium", "low"]
        for name, models in rows:
            defaults = [m.removesuffix("-fast").split("-")[-1] for m in models.split(", ")]
            cells = [", ".join(ladder[min(3, ladder.index(e) + shift)] for e in defaults) for shift in range(3)]
            self.assertIn("| " + " | ".join([name, *cells]) + " |", bindings)
        self.assertIn("reasoning_effort", bindings)
        self.assertIn("explicitly skip", bindings)


if __name__ == "__main__":
    unittest.main()
