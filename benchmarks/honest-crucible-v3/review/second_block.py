#!/usr/bin/env python3
"""Rerun Gemini's benchmark on a second, fresh held-out block.

Held-out seeds 3000 to 3999 and negative-control seeds 4000 to 4199, which no
one had run before this review. Everything else is Gemini's code unchanged.
Usage (from benchmarks/honest-crucible-v3):
    python3 review/second_block.py review/second_block_results.json
    python3 review/score_predictions.py review/second_block_results.json
Needs NumPy; about one minute. Written by Claude (AI), 2026-12-21. CC0-1.0.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import honest_crucible_v3.runner as runner  # noqa: E402

runner.HELDOUT_SEEDS = tuple(range(3000, 4000))
runner.NEG_CONTROL_SEEDS = tuple(range(4000, 4200))
res = runner.run_benchmark(dev_only=False)
Path(sys.argv[1]).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
print("wrote", sys.argv[1], res["eval_seed_range"], res["neg_control_seed_range"])
