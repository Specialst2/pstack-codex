"""Local discovery and script smoke tests. No model turn or API key required."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Timer
import unittest

from build import ROOT
from pstack import manage


def catalog(repo, home):
    env = dict(os.environ, HOME=str(home), CODEX_HOME=str(home / ".codex"))
    with subprocess.Popen(["codex", "app-server", "--stdio"], cwd=repo, env=env,
                          text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as server:
        timeout = Timer(30, server.kill)
        timeout.start()
        try:
            def request(method, params, number):
                print(json.dumps(dict(method=method, params=params, id=number)), file=server.stdin, flush=True)
                for line in server.stdout:
                    reply = json.loads(line)
                    if reply.get("id") == number:
                        if "error" in reply:
                            raise RuntimeError(reply["error"])
                        return reply["result"]
                raise RuntimeError(f"Codex app-server exited or timed out awaiting {method}")

            request("initialize", {"clientInfo": {"name": "pstack-test", "version": "1"}}, 1)
            print('{"method":"initialized"}', file=server.stdin, flush=True)
            return request("skills/list", {"cwds": [str(repo)], "forceReload": True}, 2)["data"][0]
        finally:
            timeout.cancel()
            server.terminate()


class Installed(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        (self.home / ".codex").mkdir()
        self.repo = self.home / "isolated repo"
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        manage("install", self.repo)
        self.skills = self.repo / ".agents/skills/pstack-codex/skills"

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI required")
    def test_discovery_and_removal(self):
        found = catalog(self.repo, self.home)
        self.assertEqual(found["errors"], [])
        expected = {p.parent.name: (self.skills / p.parent.name / "SKILL.md").resolve()
                    for p in ROOT.glob("pstack/skills/*/SKILL.md")}
        actual = [skill for skill in found["skills"] if skill["scope"] == "repo"]
        self.assertEqual(len(actual), len(expected))
        self.assertEqual({s["name"]: Path(s["path"]).resolve() for s in actual if s["enabled"]}, expected)
        manage("uninstall", self.repo)
        after = catalog(self.repo, self.home)
        self.assertEqual(after["errors"], [])
        self.assertFalse([s for s in after["skills"] if s["scope"] == "repo"])

    @unittest.skipUnless(shutil.which("bash"), "Bash required")
    def test_decision_trail(self):
        script = self.skills / "show-me-your-work/scripts/log.sh"
        for event in ["first", "second"]:
            subprocess.run([script, "proof/log.tsv", event, "keep", "passes", "=example", "one\nrow"],
                           cwd=self.repo, check=True)
        rows = (self.repo / "proof/log.tsv").read_text().splitlines()
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], "ts\tphase\tdecision\twhy\tevidence\tresult")
        for event, line in zip(["first", "second"], rows[1:]):
            self.assertEqual(line.split("\t")[1:], [event, "keep", "passes", "'=example", "one row"])


if __name__ == "__main__":
    unittest.main()
