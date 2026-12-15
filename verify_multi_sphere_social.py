"""Verification Suite 107: Brick 89 — Multi-Sphere Social Resonance, Optical Decoding & Gated Co-Creation."""

from __future__ import annotations

from model_avatar import MultiSphereSocialWorld


def main() -> None:
    rep = MultiSphereSocialWorld().run_multi_sphere_session()

    for row in rep.rendezvous_rows:
        print(
            f"  - R{row['step']} {row['location_id']:20s} ({row['channel_used']:12s}) | "
            f"rho={row['resonance_before']:.3f}->{row['resonance_after']:.3f} (+{row['resonance_gain']:.3f}) | "
            f"decode={row['optical_decode_accuracy']:.0%} | vetoed={row['spoofed_signals_vetoed']} | "
            f"hex={list(row['peer_hex_colors'].values())}"
        )

    assert rep.peer_count == 3
    assert rep.rendezvous_count == 3
    assert rep.mean_resonance_after > rep.mean_resonance_before
    assert rep.mean_resonance_after > 0.98
    assert rep.resonance_ia_ratio > 1.25
    assert rep.mean_optical_decode_accuracy == 1.0
    assert rep.total_spoofed_vetoed >= 5
    assert rep.code_sandbox_verified is True
    assert rep.shared_engrams_stored == 9
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 89 Multi-Sphere Social Resonance & Optical Decoding (Suite 107): "
        f"peers={rep.peer_count}, rendezvous={rep.rendezvous_count}/3, "
        f"rho={rep.mean_resonance_before:.3f}->{rep.mean_resonance_after:.3f} (IA_res={rep.resonance_ia_ratio:.4f}), "
        f"decode_acc={rep.mean_optical_decode_accuracy:.0%}, spoofed_vetoed={rep.total_spoofed_vetoed}, "
        f"engrams={rep.shared_engrams_stored}, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
