"""Verification Suite 203: Brick 186 — Glion-Involute & Heterogeneous TriNet+Involute Hybrids."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.glion_involute_hybrid_engine import GlionInvoluteHybridEngine, export_report_dict


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = GlionInvoluteHybridEngine(db_path=Path(tmp) / "glion_involute_hybrids.sqlite3")
        try:
            rep = eng.run_involute_hybrid_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.involute_streaming_eq_passed is True
    assert rep.involute_streaming_max_diff < 1e-9
    assert rep.involute_cache_o1_bytes > 0
    assert rep.gf2_odd_overwrite_verified is True
    assert rep.gf2_even_involution_verified is True
    assert rep.context_steering_shift_norm > 0.01
    assert rep.hierarchy_boundary_steps >= 1
    assert rep.order1_adapters_verified == 3
    assert rep.heterogeneous_refusal_verified is True
    assert rep.involute_copilot_vetoes == 2
    assert rep.involute_hazards_triggered == 0
    assert rep.involute_amplified_score > rep.involute_unguided_score
    assert rep.involute_ia_ratio > 1.0
    assert rep.heterogeneous_hot_swap_sequence == (
        "trinet-single-6arch-v1",
        "involute-unit0-hier-v1",
        "hybrid-trinet-involute-v1",
    )
    assert rep.reef_generation_reached == 2
    assert rep.reef_chno_conserved is True
    assert rep.heterogeneous_consensus_achieved is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.involute_integrity_i == 1.0
    assert len(rep.report_sha256_short) == 16
    assert d["involute_integrity_i"] == 1.0

    print(
        f"[PASS] Brick 186 Glion-Involute & TriNet+Involute Hybrids (Suite 203): "
        f"stream_eq={rep.involute_streaming_eq_passed} (diff={rep.involute_streaming_max_diff:.2e}, "
        f"O1_cache={rep.involute_cache_o1_bytes}B) | gf2=(odd={rep.gf2_odd_overwrite_verified}, "
        f"even_inv={rep.gf2_even_involution_verified}) | ctx_shift={rep.context_steering_shift_norm:.4f} | "
        f"score={rep.involute_unguided_score:.2f}->{rep.involute_amplified_score:.2f} | "
        f"IA={rep.involute_ia_ratio:.4f} | hot_swap={len(rep.heterogeneous_hot_swap_sequence)}x "
        f"(consensus={rep.heterogeneous_consensus_achieved}) | reef_gen={rep.reef_generation_reached} "
        f"chno={rep.reef_chno_conserved} | I_inv={rep.involute_integrity_i:.4f} | "
        f"veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks} | sha={rep.report_sha256_short}"
    )


if __name__ == "__main__":
    main()
