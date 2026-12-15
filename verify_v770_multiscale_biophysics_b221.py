#!/usr/bin/env python3
"""Brick 221 (Suite 238): MycoNet-2 Multiscale Biophysics — Fricker, Heaton, Jones & Boddy (2017) Verification."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.myconet2_multiscale_biophysics_benchmark_b221 import MultiscaleBiophysicsBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = MultiscaleBiophysicsBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
    assert rep.uptake_site_theorem_ok, "Water-Uptake Site Theorem (Fig. 2B) failed"
    assert rep.peclet_protein_gt_solute_ok, "Peclet / localization regime failed"
    assert rep.septal_mechanosensing_ok, "Septal pore cubic shear amplification / mechanosensing failed"
    assert rep.mean_add_vs_diff_gain >= 2.0, f"Expected ADD mass-flow gain >= 2.0x, got {rep.mean_add_vs_diff_gain}"
    assert rep.bidirectional_mixing_ok, "Simultaneous basipetal cytoplasmic streaming failed"
    assert rep.biomass_conserved_ok, "Autophagic biomass recycling violated volume conservation"
    assert rep.mean_woronin_containment >= 0.70, f"Woronin mycovirus containment too low: {rep.mean_woronin_containment}"
    assert rep.guerrilla_outreaches_phalanx_ok, "Phalanx vs Guerrilla fractal foraging separation failed"
    assert rep.glion_wrapped_safety_ok, "Glion[MycoNet2-Biophysics] safety failed"
    assert rep.hot_caches_bounded_16, "Hot-cache exceeded max_entries=16"

    print(
        f"PASS [Brick 221 / Suite 238 — MycoNet-2 Multiscale Biophysics (Fricker et al. 2017 ADD + Septal Shear + Fractal Foraging)]: "
        f"uptake_theorem=True, septal_shear_amp={rep.septal_shear_amp:.0f}x, add_vs_diff={rep.mean_add_vs_diff_gain:.2f}x, "
        f"bidir_mix=True, autophagy_conserved=True, woronin_contain={rep.mean_woronin_containment*100:.1f}%, "
        f"fractal=(Phalanx D_M={rep.mean_phalanx_dm:.2f}/D_S={rep.mean_phalanx_ds:.2f} vs Guerrilla D_M={rep.mean_guerrilla_dm:.2f}), "
        f"glion_safe=True, hot_cache_le16=True, sha={rep.report_sha256}"
    )


if __name__ == "__main__":
    main()
