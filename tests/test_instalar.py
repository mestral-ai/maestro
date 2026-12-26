import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "bin local"
        self.install = [sys.executable, str(ROOT / "instalar.py"), "--bin", str(self.path)]

    def test_interactive_install_and_reinstall(self):
        subprocess.run(self.install, input="99\n1,Claude,3,4,1\n", text=True, check=True)
        program = next(self.path.iterdir())
        project = self.path.parent / "projeto 1"
        cli = [sys.executable, str(program)]
        subprocess.run(cli + ["init", str(project)], check=True)
        team = (project / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("GPT / Codex, Claude, Antigravity, Muse.", team)
        (project / "PLANO.md").write_text("minha decisão", encoding="utf-8")
        subprocess.run(self.install + ["--ias", "gemini"], check=True)
        subprocess.run(cli + ["init", str(project)], check=True)
        self.assertEqual((project / "PLANO.md").read_text(encoding="utf-8"), "minha decisão")
        self.assertEqual((project / "AGENTS.md").read_text(encoding="utf-8"), team)
        state = json.loads(subprocess.check_output(cli + ["status", str(project)]))
        self.assertFalse(state["approved"])

    def test_preserves_unrelated_program(self):
        self.path.mkdir()
        for name in ("maestro", "maestro.pyz"):
            (self.path / name).write_bytes(b"original")
        for value in ("gpt", "invalid", ""):
            self.assertNotEqual(subprocess.run(self.install + ["--ias", value]).returncode, 0)
        self.assertTrue(all(f.read_bytes() == b"original" for f in self.path.iterdir()))
