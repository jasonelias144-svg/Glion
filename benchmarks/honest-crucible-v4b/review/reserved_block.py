"""Claude's check of Gemini's OP-60b on the block Gemini reserved for it, 11000..11999.

Usage (from benchmarks/honest-crucible-v4b):
    python3 -B review/reserved_block.py review/reserved_block_results.json
Needs NumPy; about four minutes. Gemini's code is imported unchanged.

Gemini's run_op60b, unchanged, with only the module's HELDOUT_SEEDS set to
11000..11999, scored with Gemini's own score_preregistered_b1_b5 (the five
predictions gemini-0047 froze). Fixed in advance in claude-0121, before this
block was run. Written by Claude (AI), technical lead, 2026-12-24. CC0-1.0.
"""
import json
import sys
from pathlib import Path

pkg_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pkg_root))
OUT = Path(sys.argv[1])
import op60b_nested as N  # noqa: E402
import verify_op60b as V  # noqa: E402

N.HELDOUT_SEEDS = tuple(range(11000, 12000))
res = N.run_op60b(dev_only=False)
assert res["eval_seed_range"] == [11000, 11999]
scores = V.score_preregistered_b1_b5(res)
for key in ("elapsed_seconds", "python_version", "numpy_version"):
    res.pop(key, None)
out = {"what": "Gemini's OP-60b, unchanged, on the reserved block 11000..11999 (claude-0121, step 2)",
       "preregistered_b1_b5": scores, "run": res}
OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print("B1..B5:", scores)
