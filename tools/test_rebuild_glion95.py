"""Offline tests with synthetic ZIPs. No private inputs required."""
import importlib.util
import io
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

spec = importlib.util.spec_from_file_location(
    "rebuild_glion95", Path(__file__).with_name("rebuild_glion95.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def pack(entries):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, payload in entries:
            archive.writestr(name, payload)
    return buffer.getvalue()


class TestOverlay(unittest.TestCase):
    def test_layers(self):
        tree = {"pyproject.toml": b"old"}
        tool.overlay(tree, pack([("pyproject.toml", b"new")]), "9.5")
        tool.overlay(tree, pack([("skip", b"x"), ("project/a", b"ok")]), "handoff")
        self.assertEqual(tree, {"pyproject.toml": b"new", "a": b"ok"})
        with self.assertRaises(ValueError):
            tool.overlay(tree, pack([("a", b"changed")]), "brick304")

    def test_unsafe_members(self):
        link = ZipInfo("link")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for entry in ["/root", "../bad", "a/../b", r"a\b", "C:/bad", ".git/data", link]:
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                tool.overlay({}, pack([(entry, b"x")]), "8.3")
        with self.assertRaises(ValueError):
            tool.overlay({}, pack([("a", b"x"), ("A", b"y")]), "8.3")


@unittest.skipUnless(os.name == "posix", "POSIX output only")
class TestRebuild(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        root = Path(private.name)
        self.output = root / "new"
        self.source = root / "input.zip"
        files = {"module/demo.py": b"raise RuntimeError()", "proof": b"ok"}
        inner = pack(files.items())
        archive = pack([("pack.zip", inner)])
        self.source.write_bytes(archive)
        self.enterContext(patch.multiple(
            tool, ARCHIVE_SIZE=len(archive), ARCHIVE_HASH=tool.digest(archive),
            PACKAGES=[(0, "8.3", tool.digest(inner))], TREE_HASH=tool.tree_hash(files)))

    def test_round_trip_and_no_overwrite(self):
        self.assertEqual(tool.rebuild(self.source, self.output), 2)
        self.assertEqual((self.output / "proof").read_bytes(), b"ok")
        self.assertEqual(self.output.stat().st_mode & 0o077, 0)
        with self.assertRaises(ValueError):
            tool.rebuild(self.source, self.output)
        self.assertTrue(self.output.is_dir())

    def test_fail_closed(self):
        bad = "0" * 64
        for override in [dict(ARCHIVE_HASH=bad), dict(PACKAGES=[(0, "8.3", bad)]),
                         dict(TREE_HASH=bad)]:
            with patch.multiple(tool, **override), self.assertRaises(ValueError):
                tool.rebuild(self.source, self.output)
            self.assertFalse(self.output.exists())

    def test_reject_repository_via_symlink(self):
        root = self.output.parent
        (root / ".git").touch()
        (root / "alias").symlink_to(root, target_is_directory=True)
        with self.assertRaises(ValueError):
            tool.rebuild(self.source, root / "alias" / "new")
        self.assertFalse(self.output.exists())

    def test_remove_failed_write(self):
        with patch.object(Path, "read_bytes", return_value=b"wrong"), self.assertRaises(ValueError):
            tool.rebuild(self.source, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
