import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build
import pstack


class Lifecycle(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "a project"
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.skills = self.repo / ".agents/skills"
        self.skills.mkdir(parents=True)
        self.link = self.skills / "pstack-codex"
        self.cache = self.root / "build"
        replace = patch.object(pstack, "BUILDS", self.cache)
        replace.start()
        self.addCleanup(replace.stop)

    def run_action(self, action="install"):
        pstack.manage(action, self.repo)

    def test_install_update_remove(self):
        sibling = self.skills / "mine"
        sibling.mkdir()
        (sibling / "SKILL.md").write_text("keep")
        self.run_action()
        old = self.link.readlink()
        self.run_action()
        self.assertEqual(self.link.readlink(), old)
        (old / pstack.WATCHER_DEPS).mkdir()
        self.run_action("update")
        self.assertEqual(self.link.readlink(), old)

        # Advance a private Git fixture by one upstream change.
        upstream = self.root / "fixture"
        subprocess.run(["git", "init", "-q", upstream], check=True)
        shutil.copytree(build.ROOT / "pstack", upstream / "pstack")
        shutil.copytree(build.HERE, upstream / "codex", ignore=shutil.ignore_patterns("build"))
        source = upstream / "pstack/skills/why/SKILL.md"
        source.write_text(source.read_text() + "\nUpstream revision.\n")
        subprocess.run(["git", "add", "pstack"], cwd=upstream, check=True)
        subprocess.run(["git", "-c", "user.email=test@example.org", "-c", "user.name=Test",
                        "commit", "-qm", "New upstream"], cwd=upstream, check=True)
        with patch.object(build, "ROOT", upstream), patch.object(build, "HERE", upstream / "codex"):
            with self.assertRaisesRegex(ValueError, "Review upstream"):
                self.run_action("update")
            self.assertEqual(self.link.readlink(), old)
            tree = subprocess.check_output(["git", "rev-parse", "HEAD:pstack"], cwd=upstream)
            (upstream / "codex/upstream-tree").write_bytes(tree)
            with self.assertRaisesRegex(ValueError, "Use update"):
                self.run_action()
            self.run_action("update")
            self.assertNotEqual(self.link.readlink(), old)
            self.assertIn("Upstream revision.", (self.link / "skills/why/SKILL.md").read_text())
        self.assertTrue(old.is_dir())
        self.run_action("uninstall")
        self.run_action("uninstall")
        self.assertFalse(self.link.is_symlink())
        self.assertEqual((sibling / "SKILL.md").read_text(), "keep")

    def test_local_edits_survive(self):
        self.run_action()
        modified = self.link.resolve() / "skills/why/SKILL.md"
        modified.write_text("mine")
        for action in ["install", "update"]:
            with self.assertRaisesRegex(ValueError, "locally modified"):
                self.run_action(action)
        self.run_action("uninstall")
        self.assertEqual(modified.read_text(), "mine")

    def test_conflicts_and_foreign_links(self):
        other = self.skills / "poteto-mode"
        other.mkdir()
        with self.assertRaisesRegex(ValueError, "already present"):
            self.run_action()
        self.assertFalse(self.link.exists())
        self.link.symlink_to(self.root / "missing")
        for action in ["install", "update", "uninstall"]:
            with self.assertRaisesRegex(ValueError, "Not a pstack"):
                self.run_action(action)
        self.assertTrue(self.link.is_symlink())
        self.link.unlink()
        self.link.write_text("keep")
        with self.assertRaisesRegex(ValueError, "Refusing"):
            self.run_action("uninstall")
        self.assertEqual(self.link.read_text(), "keep")

    def test_symlink_parent(self):
        self.skills.rename(self.root / "unrelated")
        self.skills.symlink_to(self.root / "unrelated")
        with self.assertRaisesRegex(ValueError, "symlinked"):
            self.run_action()
        self.assertFalse(list(self.skills.iterdir()))

    def test_watcher_dependency_link(self):
        self.run_action()
        deps = self.link / pstack.WATCHER_DEPS
        deps.symlink_to(self.root)
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            self.run_action("update")
        self.assertTrue(deps.is_symlink())

    def test_scope_and_isolated_home(self):
        cli = [sys.executable, str(build.HERE / "pstack.py")]
        env = dict(os.environ, HOME=str(self.root))
        fake = self.root / "fake"
        fake.mkdir()
        (fake / ".git").touch()
        for args in [[], ["--repo", str(self.root / "missing")], ["--repo", str(fake)]]:
            self.assertNotEqual(subprocess.run(cli + ["install", *args], env=env,
                                               capture_output=True).returncode, 0)
        subprocess.run(cli + ["install", "--user"], env=env, check=True)
        link = self.root / ".agents/skills/pstack-codex"
        self.assertTrue((link / "skills/poteto-mode/SKILL.md").exists())
        subprocess.run(cli + ["uninstall", "--user"], env=env, check=True)
        self.assertFalse(link.is_symlink())


if __name__ == "__main__":
    unittest.main()
