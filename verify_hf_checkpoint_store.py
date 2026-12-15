"""Verification Suite 21: Hugging Face-compatible CheckpointStore directory export/load and CLI runner."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from sim_env import CheckpointStore
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    # 1. Run default arena bridge through all 6 challenges
    bridge = ArenaCliRunner.build_default_bridge()
    for ch in bridge.arena.challenges:
        bridge.run_challenge("agent_primary", ch)
    assert bridge.arena.score == 6.0 and bridge.arena.stability == 1.0

    # 2. Save Hugging Face repo directory (config.json, checkpoint.json, YAML Model Card README.md)
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "hf_organism_v1"
        paths = CheckpointStore.save_directory(out_dir, bridge, model_name="chem-lang-arena-v1")

        assert paths["config"].exists() and paths["checkpoint"].exists() and paths["readme"].exists()
        cfg = json.loads(paths["config"].read_text(encoding="utf-8"))
        readme = paths["readme"].read_text(encoding="utf-8")
        assert cfg["model_type"] == "chem_lang_order_n_federation"
        assert readme.startswith("---\nlicense: cc0-1.0\n")
        print(f"[PASS] HF Directory Export: files={sorted(paths.keys())}, model_type={cfg['model_type']}")

        # 3. Restore into a fresh ArenaBridge and verify exact state match
        fresh_bridge = ArenaCliRunner.build_default_bridge()
        assert fresh_bridge.arena.score == 0.0
        CheckpointStore.load_directory(out_dir, fresh_bridge)
        assert fresh_bridge.arena.score == bridge.arena.score
        assert fresh_bridge.arena.stability == bridge.arena.stability
        assert fresh_bridge.coordinator.snapshot() == bridge.coordinator.snapshot()
        print(
            f"[PASS] HF Directory Load: restored_score={fresh_bridge.arena.score:.1f}/6.0, "
            f"exact_snapshot_match=True"
        )

    # 4. Run CLI demo mode programmatically
    exit_code = ArenaCliRunner.run_cli(["--mode", "demo"])
    assert exit_code == 0
    print("[PASS] CLI Runner (--mode demo): exit_code=0")
    print("All Hugging Face CheckpointStore and CLI checks passed.")


if __name__ == "__main__":
    main()
