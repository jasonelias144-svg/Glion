"""The two Hugging Face release folders build, and their cards and manifests hold."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "build_hf_release.py"
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?")


def relative_links(card: str) -> list[str]:
    text = re.sub(r"```.*?```", "", card, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return [t for t in LINK.findall(text) if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t) and not t.startswith("#")]


def in_git_checkout() -> bool:
    try:
        subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def load_script():
    spec = importlib.util.spec_from_file_location("build_hf_release", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class OutputGuard(unittest.TestCase):
    def test_refuses_folders_it_must_not_clear(self) -> None:
        mod = load_script()
        for bad in (ROOT, ROOT.parent):
            with self.assertRaises(mod.BuildError):
                mod.check_out(bad)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            mod.check_out(t / "missing")
            (t / "empty").mkdir()
            mod.check_out(t / "empty")
            (t / "other").mkdir()
            (t / "other" / "notes.txt").write_text("keep me")
            with self.assertRaises(mod.BuildError):
                mod.check_out(t / "other")
            (t / "clone").mkdir()
            (t / "clone" / ".git").mkdir()
            (t / "clone" / "HF_RELEASE.json").write_text("{}")
            with self.assertRaises(mod.BuildError):
                mod.check_out(t / "clone")
            (t / "earlier").mkdir()
            (t / "earlier" / "HF_RELEASE.json").write_text("{}")
            mod.check_out(t / "earlier")

    def test_unsafe_destinations_refused(self) -> None:
        mod = load_script()
        for bad in ("../x", "/abs", "a/../b", "a//b", ""):
            with self.assertRaises(mod.BuildError):
                mod.safe_dest(bad)


@unittest.skipUnless(in_git_checkout(), "needs the git checkout the release is built from")
class BuildHFRelease(unittest.TestCase):
    def build(self, out: Path) -> None:
        subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "build_hf_release.py"),
                        "--out", str(out), "--owner", "example-owner"], check=True, cwd=ROOT,
                       capture_output=True)

    def check_manifest(self, folder: Path) -> None:
        m = json.loads((folder / "HF_RELEASE.json").read_text(encoding="utf-8"))
        self.assertEqual(m["licence"], "CC0-1.0")
        for e in m["files"]:
            self.assertEqual(hashlib.sha256((folder / e["path"]).read_bytes()).hexdigest(), e["sha256"], e["path"])
        on_disk = {str(p.relative_to(folder)) for p in folder.rglob("*")
                   if p.is_file() and p.name != "HF_RELEASE.json"}
        self.assertEqual({e["path"] for e in m["files"]}, on_disk)

    def test_both_releases(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "hf"
            self.build(out)
            glion, comp = out / "Glion", out / "Glion-MycoNet"
            card = (glion / "README.md").read_text(encoding="utf-8")
            self.assertTrue(card.startswith("---\nlicense: cc0-1.0\n"))
            self.assertIn("untrained", card)
            self.assertIn("https://huggingface.co/example-owner/MycoNet", card)
            for name in ("AGENTS.md", "CLAUDE.md", "STATUS.md", "hf", ".github"):
                self.assertFalse((glion / name).exists(), name)
            self.assertTrue((glion / ".gitignore").exists())
            for c, folder in ((card, glion), ((comp / "README.md").read_text(encoding="utf-8"), comp)):
                for target in relative_links(c):
                    self.assertTrue((folder / target.partition("#")[0].rstrip("/")).exists(), target)
            self.assertTrue((glion / "sim_env" / "recursive_organism_composition.py").exists())
            self.check_manifest(glion)
            ccard = (comp / "README.md").read_text(encoding="utf-8")
            self.assertTrue(ccard.startswith("---\nlicense: cc0-1.0\n"))
            self.assertIn("# Glion[MycoNet]", ccard)
            self.assertNotIn("{OWNER}", ccard + card)
            self.assertEqual(sorted(p.name for p in comp.iterdir()),
                             ["HF_RELEASE.json", "LICENSE", "README.md", "compose.py"])
            self.check_manifest(comp)


if __name__ == "__main__":
    unittest.main()
