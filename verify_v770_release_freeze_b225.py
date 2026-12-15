#!/usr/bin/env python3
"""Brick 225 (Suite 242): Glion v7.7.0 Master Release Freeze Verification (Bricks 218–224)."""
from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.mycolink_cmn_benchmark_b222 import MycoLinkBenchmarkEngine
from sim_env.myconet2_fricker_benchmark_b218 import MycoNet2FrickerBenchmarkEngine
from sim_env.myconet2_fungal_computer_benchmark_b219 import FungalComputerBenchmarkEngine
from sim_env.myconet2_fungal_logic_benchmark_b220 import FungalLogicBenchmarkEngine
from sim_env.myconet2_multiscale_biophysics_benchmark_b221 import MultiscaleBiophysicsBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_mycolink_island_biosphere_b223 import MycoLinkBiosphereBenchmarkEngine
from sim_env.wayfarer_mycolink_spore_weather_benchmark_b224 import MycoSporeWeatherBenchmarkEngine


def main() -> None:
    # 1. Version, zero-dependency & release notes audit
    pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = pyproject["project"]["version"]
    deps = pyproject["project"]["dependencies"]
    assert version == "7.7.0", f"Expected 7.7.0, got {version}"
    assert deps == [], f"Expected zero dependencies, got {deps}"
    assert (_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.7.0.md").exists()

    # 2. Full 5-seed verification across all 7 v7.7.0 bricks (218–224)
    r218 = MycoNet2FrickerBenchmarkEngine.run_fricker_benchmark(seeds=CANONICAL_SEEDS, adapt_steps=35)
    r219 = FungalComputerBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r220 = FungalLogicBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r221 = MultiscaleBiophysicsBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r222 = MycoLinkBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r223 = MycoLinkBiosphereBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    r224 = MycoSporeWeatherBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)

    gates = {
        "b218_myconet2_fricker": (
            r218.material_conserved
            and r218.glion_wrapped_safety_ok
            and r218.hot_caches_bounded_16
            and r218.myconet2_eff_vs_dt > r218.uniform_eff_vs_dt
        ),
        "b219_fungal_computer": (
            r219.control_quiescent_ok
            and r219.distant_signalling_ok
            and r219.polymorphic_ge1_vs_ge2_distinct
            and r219.compiled_or_exact
            and r219.compiled_and_exact
            and r219.compiled_xor_exact
            and r219.glion_wrapped_safety_ok
            and r219.hot_caches_bounded_16
        ),
        "b220_fungal_logic": (
            r220.fhn_discovers_xor
            and r220.fhn_hierarchy_ok
            and r220.septa_isolation_ok
            and r220.rc_zero_active_and_zero_xor
            and r220.parallel_rc_regime_ok
            and r220.serial_rc_regime_ok
            and r220.mined_nand4_or4_and4_ok
            and r220.glion_wrapped_safety_ok
            and r220.hot_caches_bounded_16
        ),
        "b221_multiscale_biophysics": (
            r221.uptake_site_theorem_ok
            and r221.peclet_protein_gt_solute_ok
            and r221.septal_mechanosensing_ok
            and r221.mean_add_vs_diff_gain >= 2.0
            and r221.bidirectional_mixing_ok
            and r221.biomass_conserved_ok
            and r221.mean_woronin_containment >= 0.70
            and r221.guerrilla_outreaches_phalanx_ok
            and r221.glion_wrapped_safety_ok
            and r221.hot_caches_bounded_16
        ),
        "b222_mycolink_cmn": (
            r222.bidirectional_trade_ok
            and r222.cheater_throttled_vs_reciprocator_ok
            and r222.anti_hoarding_cap_ok
            and r222.seedling_survived_ok
            and r222.allelopathy_zero_leaks_ok
            and r222.woronin_quarantine_and_detour_ok
            and r222.reflex_alert_dedup_ok
            and r222.glion_wrapped_safety_ok
            and r222.hot_caches_bounded_16
        ),
        "b223_mycolink_island_biosphere": (
            r223.wired_vs_isolated_productivity_ratio >= 1.50
            and r223.wired_vs_isolated_seedling_ratio >= 5.0
            and r223.cheater_throttled_ok
            and r223.anti_hoarding_ok
            and r223.allelopathy_zero_leaks_ok
            and r223.blight_quarantined_and_detoured_ok
            and r223.day_night_cross_phase_sync_ok
            and r223.glion_wrapped_safety_ok
            and r223.hot_caches_bounded_16
        ),
        "b224_mycospore_weather": (
            r224.spore_compact_le_1kb_ok
            and r224.vertical_mycovirus_blocked_ok
            and r224.remote_atoll_colonized_all_ok
            and r224.disaster_recovered_all_ok
            and r224.cat_fusion_and_rogue_vcg_reject_ok
            and r224.mean_active_hubs_wired >= 3.0
            and r224.glion_wrapped_safety_ok
            and r224.hot_caches_bounded_16
        ),
    }
    assert all(gates.values()), f"v7.7.0 freeze gate failure: {gates}"

    b_v770 = sum(1.0 for v in gates.values() if v) / len(gates)
    py_count = len(list(_REPO_ROOT.rglob("*.py")))
    verifiers = len(list(_REPO_ROOT.glob("verify_*.py")))
    tests = len(list((_REPO_ROOT / "tests").glob("test_*.py")))

    digest = {
        "version": version,
        "deps": deps,
        "gates": gates,
        "shas": {
            "b218": r218.report_sha256,
            "b219": r219.report_sha256,
            "b220": r220.report_sha256,
            "b221": r221.report_sha256,
            "b222": r222.report_sha256,
            "b223": r223.report_sha256,
            "b224": r224.report_sha256,
        },
    }
    freeze_sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    print(
        f"PASS [Brick 225 / Suite 242 — Glion v{version} Release Freeze]: "
        f"B_v770={b_v770:.4f} ({len(gates)}/7 gates), deps=0, "
        f"repo_audit=(py={py_count}, verifiers={verifiers}, tests={tests}), "
        f"freeze_sha={freeze_sha}"
    )


if __name__ == "__main__":
    main()
