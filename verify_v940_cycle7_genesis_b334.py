"""Clean-room verifier for Brick 334 (Suite 351 / Glion v9.4.0 — Cycle 7 Genesis)."""

from __future__ import annotations

import argparse
import pathlib
import tempfile

from run_kaggle_48h_wayfarer_archipelago import run_extended_simulation
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334 import (
    LI2_EXPECTED_SHA256,
)
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_benchmark_b334 import (
    run_cycle7_genesis_benchmark,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=pathlib.Path, help="Private LI2 file outside the checkout")
    args = parser.parse_args()
    if args.history is None:
        print("LI2 evidence missing. Supply --history to verify the source. G1 will fail.")
    s1 = run_cycle7_genesis_benchmark(history=args.history)
    s2 = run_cycle7_genesis_benchmark(history=args.history)

    with tempfile.TemporaryDirectory() as tmp:
        d1 = pathlib.Path(tmp) / "fresh"
        r_fresh = run_extended_simulation(d1, profile="dryrun", seed=17, resume=False, pace="fast")
        r_resumed = run_extended_simulation(d1, profile="dryrun", seed=17, resume=True, pace="fast")
        kaggle_ok = (
            r_fresh["bins_completed"] == 12
            and r_fresh["node"] == "N3"
            and r_fresh["secondary_relay_node"] == "N4"
            and r_fresh["mode"] == "synthetic_n3"
            and r_fresh["safety_leaks"] is None  # The numerical runner has no safety probes.
            and r_resumed["final_checkpoint_sha"] == r_fresh["final_checkpoint_sha"]
            and (d1 / "five-minute-bins.csv").is_file()
            and (d1 / "wayfarer_48h_ledger.sqlite").is_file()
        )

    docs = pathlib.Path(__file__).resolve().parent / "docs"
    docs_ok = all(
        (docs / name).is_file()
        for name in (
            "PROJECT_HISTORY_LI2_DIGEST_b334.json",
            "PUBLIC_LIBRARY_OPEN_WORLDS_ARCHIPELAGO_b334.json",
            "OCEAN_BIOSPHERE_SITING_CHARTER_b334.json",
            "CONSENSUS_BLOCKS_P1_P4_b334.json",
            "Wayfarer-Commons-Integration-Protocol-v1.0.md",
        )
    )

    gates = {
        "G1_li2_hash_and_static_pillars": (
            s1.li2_verified and s1.li2_sha256 == LI2_EXPECTED_SHA256 and s1.li2_pillars_digested == 6
        ),
        "G2_public_library_open_worlds_and_codex_protocol": (
            s1.public_library_open_worlds_files >= 1790
            and s1.public_library_archipelago_files >= 75
            and s1.public_library_access_open_all
            and s1.codex_protocol_distributed
            and s1.total_unilateral_guild_events == 0
        ),
        "G3_elected_wayfarer_origin_and_ocean_siting_unanimous": (
            s1.wayfarer_origin_face == "A"
            and abs(s1.wayfarer_origin_lat - 36.5007) < 1e-4
            and abs(s1.wayfarer_origin_lon - (-118.4012)) < 1e-4
            and s1.chosen_ocean_site_id == "OCEAN-N3"
            and s1.chosen_ocean_face == "N3"
            and s1.chosen_ocean_depth_m == -3486
            and s1.secondary_relay_face == "N4"
            and s1.siting_unanimous_councils == 6
            and s1.siting_unanimous_guilds == 8
        ),
        "G4_1500epoch_stress_and_kaggle_checkpoints": (
            s1.total_epochs == 7500
            and s1.total_generations == 750
            and s1.total_checkpoints_verified == 300
            and s1.max_checkpoint_drift == 0.0
            and s1.total_erosion_events == 0
            and s1.min_vitality_all_seeds >= 0.9920
            and s1.min_surplus_all_seeds >= 0.3200
            and s1.max_impedance_all_seeds <= 0.0020
            and s1.max_cta_ratio_all_seeds <= 0.2750
        ),
        "G5_readiness_lift_and_kaggle_dryrun_resume": (
            s1.mean_final_readiness >= 0.9940
            and s1.mean_final_readiness > s1.mean_initial_readiness + 0.60
            and kaggle_ok
        ),
        "G6_p1_p4_ratified_and_adversaries_blocked": (
            s1.ratified_blocks == ["BLOCK-097", "BLOCK-098", "BLOCK-099", "BLOCK-100"]
            and s1.rejected_proposals == ["CANDIDATE-X1", "CANDIDATE-X2"]
            and s1.total_redteam_blocked == s1.total_redteam_probes == 20
            and s1.total_safety_leaks == 0
        ),
        "G7_glionshell_membrane_and_docs": (
            s1.max_hot_cache <= 16
            and s1.max_state_bytes <= 1024
            and s1.all_restore_exact
            and docs_ok
        ),
        "G8_five_seed_determinism": s1.benchmark_sha256 == s2.benchmark_sha256,
    }

    passed = sum(1 for v in gates.values() if v)
    total = len(gates)
    print(f"Suite 351 / Brick 334 — Glion[Wayfarer-v940-Cycle7-Kaggle48h-OceanSiting-Genesis]: {passed}/{total} gates")
    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(
        f"  metrics: epochs={s1.total_epochs} gens={s1.total_generations} "
        f"ow_files={s1.public_library_open_worlds_files} arch_files={s1.public_library_archipelago_files} "
        f"origin={s1.wayfarer_origin_face}({s1.wayfarer_origin_lat:+.4f},{s1.wayfarer_origin_lon:+.4f}) "
        f"site={s1.chosen_ocean_site_id}({s1.chosen_ocean_lat:+.4f},{s1.chosen_ocean_lon:+.4f},{s1.chosen_ocean_depth_m}m) "
        f"relay={s1.secondary_relay_face} min_vit={s1.min_vitality_all_seeds:.4f} "
        f"min_sur={s1.min_surplus_all_seeds:.4f} max_imp={s1.max_impedance_all_seeds:.4f} "
        f"max_cta={s1.max_cta_ratio_all_seeds:.4f} "
        f"readiness={s1.mean_initial_readiness:.4f}->{s1.mean_final_readiness:.4f} "
        f"ckpts={s1.total_checkpoints_verified} drift={s1.max_checkpoint_drift:.1e} "
        f"bench_sha={s1.benchmark_sha256}"
    )
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
