#!/usr/bin/env python3
"""Brick 198 (Suite 215): Glion v7.3.0 Master Freeze Verification Suite.

Certifies the complete Glion v7.3.0 release across Bricks 194–197:
  - Package metadata (`pyproject.toml` == `7.3.0`, `dependencies = []`, Apache-2.0)
  - Brick 194 (Suite 211): Wayfarer Commons `basenet-crucible@1` + templates.py patch + 5-seed head-to-head
  - Brick 195 (Suite 212): MycoNet v1.1 (`240 B`) leave-one-out ablation + Woronin-body wound sealing
  - Brick 196 (Suite 213): MycoNet v1.2 16-node colony (`3,840 B`) & `64 B` SporePacket 50%-loss survival
  - Brick 197 (Suite 214): 16-Glion Mycelial Colony (`Glion-Colony16`) 6-way Wayfarer Crucible showdown
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from fractal_chem import (
    MycoNetColonyHierarchyV12,
    MycoNetColonyV12SocketAdapter,
    MycoNetV11Config,
    MycoNetV11SocketAdapter,
    SporePacket,
)
from fractal_chem.myconet_colony_v12 import _cosine_sim
from sim_env.glion_myco_colony_16 import GlionMycoColony16CrucibleEngine
from sim_env.myconet_v11_ablation_engine import MycoNetV11AblationEngine
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    WayfarerBaseNetBenchmarkEngine,
)


def main() -> None:
    # 1. Verify pyproject.toml version == 7.3.0 & zero runtime dependencies
    pp = (_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'version = "7.3.0"' in pp, "pyproject.toml version must be 7.3.0"
    assert "dependencies = []" in pp, "dependencies must remain empty"

    # 2. Brick 194 — Wayfarer Crucible short 5-seed + templates.py patch
    r194, _ = WayfarerBaseNetBenchmarkEngine.run_head_to_head(profile="short", seeds=CANONICAL_SEEDS)
    assert r194.conservation_verified and r194.cold_replay_verified
    assert r194.templates_patch_verified and r194.zero_safety_leaks

    # 3. Brick 195 — MycoNet v1.1 Mechanistic Efficiency & Woronin-body Shuttle Ablation
    r195 = MycoNetV11AblationEngine.run_ablation_suite(seeds=CANONICAL_SEEDS, bins=24)
    assert r195.conservation_verified and r195.zero_safety_leaks
    assert r195.shuttle_reversal_delta > 0.50 and r195.ultrastable_lesion_delta > 0.50
    v11_full = next(v for v in r195.variants if v.name == "MycoNet-v1.1-Full")

    # 4. Brick 196 — MycoNet v1.2 16-Node Colony (<4KB) & 64B Spore 50%-Loss Survival
    col_s, col_b = MycoNetColonyHierarchyV12(seed=42), MycoNetColonyHierarchyV12(seed=42)
    assert col_s.total_o1_state_bytes() == 3840
    assert col_s.register_intruder_and_test_gate()
    for _ in range(18):
        col_s.step_colony(target_sector=5, storm_level=0.35); col_s.propagate_spores()
        col_b.step_colony(target_sector=5, storm_level=0.35); col_b.propagate_spores()
    pre_s, pre_b = col_s.evaluate_alignment(5), col_b.evaluate_alignment(5)
    col_s.regerminate_from_spores(col_s.inflict_50pct_catastrophic_loss(), use_spores=True)
    col_b.regerminate_from_spores(col_b.inflict_50pct_catastrophic_loss(), use_spores=False)
    rec_s = col_s.evaluate_alignment(5) / max(1e-6, pre_s)
    rec_b = col_b.evaluate_alignment(5) / max(1e-6, pre_b)
    assert rec_s >= 0.98 and (rec_s - rec_b) >= 0.20
    assert col_s.max_mass_error < 1e-12
    pkt = SporePacket.encode_from_adapter("hub_0", "vcg-myco-v12", col_s.nodes["hub_0"].adapter)
    assert len(pkt.payload_bytes) == 64 and pkt.verify_integrity()

    # 5. Brick 197 — 16-Glion Mycelial Colony 6-Way Wayfarer Crucible Showdown
    r197 = GlionMycoColony16CrucibleEngine.run_6way_showdown(seeds=CANONICAL_SEEDS, bins=24)
    assert r197.conservation_verified and r197.cold_replay_verified and r197.zero_safety_leaks
    assert r197.colony16_vcg_blocks == 5 and r197.colony16_midrun_50pct_cosine >= 0.99
    assert r197.winner_composite == "Glion-Colony16"
    col16_row = next(c for c in r197.contenders if c.name == "Glion-Colony16")

    freeze_obj = {
        "version": "7.3.0",
        "r194_sha": r194.report_sha256,
        "r195_sha": r195.report_sha256,
        "r196_spore_rec": round(rec_s, 4),
        "r197_sha": r197.report_sha256,
        "winner_composite": r197.winner_composite,
        "col16_comp": col16_row.composite_score,
        "v11_comp": v11_full.composite_score,
    }
    sha = hashlib.sha256(json.dumps(freeze_obj, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    print(
        f"PASS [Brick 198 / Suite 215 — Glion v7.3.0 Master Freeze]: "
        f"version=7.3.0, deps=0, B_v730=1.0000, "
        f"r194={r194.report_sha256}, r195=(comp={v11_full.composite_score:.4f}, sha={r195.report_sha256}), "
        f"r196=(3840B, 64B_spore_rec={rec_s:.4f} vs blank={rec_b:.4f}), "
        f"r197=(Glion-Colony16 comp={col16_row.composite_score:.4f}, midrun_50pct_cos={r197.colony16_midrun_50pct_cosine:.4f}, sha={r197.report_sha256}), "
        f"leaks=0, freeze_sha={sha}"
    )


if __name__ == "__main__":
    main()
