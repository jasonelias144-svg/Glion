"""Unit tests for Hugging Face-compatible CheckpointStore and ArenaCliRunner."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from sim_env import CheckpointStore
from sim_env.cli_runner import ArenaCliRunner


class TestCheckpointStore(unittest.TestCase):
    def test_save_and_load_hf_directory_roundtrip(self) -> None:
        bridge = ArenaCliRunner.build_default_bridge()
        for ch in bridge.arena.challenges:
            bridge.run_challenge("agent_primary", ch)

        with tempfile.TemporaryDirectory() as tmp:
            paths = CheckpointStore.save_directory(tmp, bridge, model_name="test-organism")
            self.assertTrue(paths["config"].exists())
            self.assertTrue(paths["checkpoint"].exists())
            self.assertTrue(paths["readme"].exists())

            readme = paths["readme"].read_text(encoding="utf-8")
            self.assertIn("license: cc0-1.0", readme)
            self.assertIn("library_name: chem-lang-proto", readme)

            fresh = ArenaCliRunner.build_default_bridge()
            CheckpointStore.load_directory(tmp, fresh)
            self.assertEqual(fresh.arena.score, bridge.arena.score)
            self.assertEqual(fresh.coordinator.snapshot(), bridge.coordinator.snapshot())

    def test_load_rejects_incompatible_schema(self) -> None:
        bridge = ArenaCliRunner.build_default_bridge()
        with tempfile.TemporaryDirectory() as tmp:
            CheckpointStore.save_directory(tmp, bridge)
            ckpt_path = Path(tmp) / "checkpoint.json"
            data = json.loads(ckpt_path.read_text(encoding="utf-8"))
            data["schema_version"] = "99.0"
            ckpt_path.write_text(json.dumps(data), encoding="utf-8")

            with self.assertRaises(ValueError):
                CheckpointStore.load_directory(tmp, bridge)


if __name__ == "__main__":
    unittest.main()
