"""Regression tests for the read-only Cycle 8 audit. No historical success claims reused."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import verify_v950_release_freeze_b345 as audit


class TestDatabaseReplay(unittest.TestCase):
    def test_row_mutation_cannot_pass_on_integrity_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / "example.sqlite3"
            with audit.contextlib.closing(audit.sqlite3.connect(path)) as con:
                con.execute("CREATE TABLE places(name TEXT)")
                con.executemany("INSERT INTO places VALUES(?)", [("reef",), ("beach",)])
                con.commit()
                raw = b'[["name"],[["beach"],["reef"]]]'
                expected = {"places": (2, audit.hashlib.sha256(raw).hexdigest())}
                self.assertTrue(audit._database_matches(path, expected))
                con.execute("UPDATE places SET name='island' WHERE name='reef'")
                con.commit()
                self.assertFalse(audit._database_matches(path, expected))


class TestRecords(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "docs").mkdir()
        self.parent = "docs/RELEASE_FREEZE_v940_b339.json"
        self.freeze = "docs/RELEASE_FREEZE_v950_b345.json"
        for name in [self.parent, self.freeze, *(r[1] for r in audit.EXPECTED_CHAIN)]:
            shutil.copyfile(ROOT / name, self.root / name)

    def test_source_records_consistent_without_inferring_success(self):
        flags = audit._records(self.root, ROOT)
        self.assertTrue(all(flags[k] for k in ("parent", "stored_chain", "freeze", "replay_matches")))
        self.assertNotIn("gates", flags)

    def test_changed_benchmark_cannot_be_repaired_by_replay(self):
        path = self.root / audit.EXPECTED_CHAIN[0][1]
        block = audit._read(path)
        block["per_seed"][0]["state_bytes"] += 1
        path.write_text(json.dumps(block))
        self.assertFalse(audit._records(self.root, ROOT)["stored_chain"])
        self.assertFalse(audit._records(ROOT, self.root)["replay_matches"])

    def test_registry_recomputed_even_with_rehashed_benchmark(self):
        path = self.root / audit.EXPECTED_CHAIN[-1][1]
        block = audit._read(path)
        block["per_seed"][0]["passage_open_step"] += 1
        del block["benchmark_sha256"]
        block["benchmark_sha256"] = audit._digest(block)
        path.write_text(json.dumps(block))
        self.assertFalse(audit._records(self.root, ROOT)["stored_chain"])

    def test_damaged_parent_or_freeze_blocks_gate(self):
        for rel in (self.parent, self.freeze):
            with self.subTest(record=rel):
                path = self.root / rel
                data = audit._read(path)
                data.get("freeze", data)["freeze_sha256"] = "nonempty"
                path.write_text(json.dumps(data))
                self.assertFalse(audit._records(self.root, ROOT)["freeze"])
                shutil.copyfile(ROOT / rel, path)
        (self.root / self.freeze).write_text("{}")
        self.assertFalse(audit._records(self.root, ROOT)["freeze"])


class TestResults(unittest.TestCase):
    def test_verifier_zero_exit_needs_all_gates(self):
        for receipt in ({}, {"gates": {"G1": True}, "passed": 1, "total": 1},
                        {"gates": {"G1": True, "G2": False}, "passed": 2, "total": 2}):
            with patch.object(audit, "_child", return_value=(receipt, "")):
                self.assertFalse(audit._verify(ROOT, "test", 2)["ok"])

    def test_no_tests_skip_error_and_missing_module_do_not_count_as_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for index, body in enumerate(("", "@unittest.skip('skip')\n    def test_a(self): pass",
                                         "def test_a(self): self.fail()", "def test_a(self): pass",
                                         "def test_a(self): raise ValueError('private input')", None)):
                with self.subTest(test=index):
                    name = f"fake{index}.py"
                    if body is not None:
                        (root / name).write_text("import unittest\nclass T(unittest.TestCase):\n    pass\n    " + body)
                    with patch.object(audit, "CYCLE8_TESTS", [name]), patch.object(audit, "TEST_COUNTS", [1]), \
                            patch.object(sys, "path", [str(root), *sys.path]):
                        result = audit._test_summary(audit._test_receipt())
                    self.assertEqual(result["ok"], index == 3)
                    self.assertEqual(result["passed"], int(index == 3))
                    self.assertNotIn("private input", json.dumps(result))

    def test_truncated_or_unexpected_test_output_is_never_relayed(self):
        for output in ({"ok": True, "passed": 16, "raw": "private output"},
                       {rel: {"passed": 3, "raw": "private output"} for rel in audit.CYCLE8_TESTS}):
            result = audit._test_summary(output)
            self.assertFalse(result["ok"])
            self.assertNotIn("private output", json.dumps(result))

    def test_missing_inputs_leave_stored_evidence_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "tools").mkdir()
            shutil.copyfile(ROOT / "tools/glion_fixtures.py", root / "tools/glion_fixtures.py")
            for name in ("RELEASE_NOTES_v9.5.0.md", "RELEASE_FREEZE_v950_b345.json"):
                (root / "docs" / name).write_text("historic claim")
            with patch.object(audit, "_child", return_value=({}, "cannot start")):
                report = audit.check(root)
            self.assertEqual(report["library_inputs"], "missing")
            self.assertLess(report["passed"], report["total"])
            self.assertIsNone(report["tests"]["passed"])
            self.assertNotIn("historic claim", json.dumps(report))
            self.assertEqual([p.read_text() for p in (root / "docs").iterdir()], ["historic claim"] * 2)


if __name__ == "__main__":
    unittest.main()
