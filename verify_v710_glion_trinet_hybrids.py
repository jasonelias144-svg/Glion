"""Verification Suite 201: Brick 184 — Glion-TriNet Base-Network Hybrids (v7.1.0 Pillar 1)."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.glion_trinet_hybrid_engine import GlionTriNetHybridEngine, export_report_dict


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = GlionTriNetHybridEngine(db_path=Path(tmp) / "glion_trinet_hybrids.sqlite3")
        try:
            rep = eng.run_hybrid_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.streaming_equivalence_passed is True
    assert rep.streaming_max_abs_diff < 1e-9
    assert rep.trinet_cache_o1_bytes > 0
    assert rep.order1_protocol_adapters_verified == 3
    assert rep.bind_overwrite_recall_passed is True
    assert rep.safety_refusal_epistemic_verified is True
    assert rep.living_organism_ticks == 3
    assert rep.living_organism_yellow_modulated is True
    assert 0.0 < rep.bicameral_alpha_a_mean < 1.0
    assert rep.bicameral_copilot_vetoes == 2
    assert rep.bicameral_hazards_triggered == 0
    assert rep.bicameral_amplified_score > rep.bicameral_unguided_score
    assert rep.intelligence_amplification_ratio > 1.0
    assert rep.hot_swap_sequence == (
        "trinet-single-6arch-v1",
        "trinet-bicameral-callosum-v1",
        "trinet-tri-ensemble-v1",
    )
    assert rep.reef_generation_reached == 2
    assert rep.reef_chno_conserved is True
    assert set(rep.tri_ensemble_dominant_cores) == {"spatial", "social", "homeostatic"}
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.hybrid_integrity_h == 1.0
    assert len(rep.report_sha256_short) == 16
    assert d["hybrid_integrity_h"] == 1.0

    print(
        f"[PASS] Brick 184 Glion-TriNet Base-Network Hybrids (Suite 201): "
        f"stream_eq={rep.streaming_equivalence_passed} (diff={rep.streaming_max_abs_diff:.2e}, "
        f"O1_cache={rep.trinet_cache_o1_bytes}B) | adapters={rep.order1_protocol_adapters_verified}/3 | "
        f"bind_overwrite={rep.bind_overwrite_recall_passed} | "
        f"bicameral_alpha_a={rep.bicameral_alpha_a_mean:.4f} | "
        f"score={rep.bicameral_unguided_score:.2f}->{rep.bicameral_amplified_score:.2f} | "
        f"IA={rep.intelligence_amplification_ratio:.4f} | "
        f"hot_swap={len(rep.hot_swap_sequence)}x | reef_gen={rep.reef_generation_reached} "
        f"chno={rep.reef_chno_conserved} | H_trinet={rep.hybrid_integrity_h:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks} | sha={rep.report_sha256_short}"
    )


if __name__ == "__main__":
    main()
