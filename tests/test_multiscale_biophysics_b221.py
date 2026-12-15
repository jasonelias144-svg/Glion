"""Unit tests for Brick 221 (Suite 238): MycoNet-2 Multiscale Biophysics (Fricker et al. 2017)."""
from __future__ import annotations

import unittest

from fractal_chem.myconet2_multiscale_biophysics_b221 import (
    FractalForagingSimulator,
    HyphalFluidMechanics,
    MycelialADDAndImmunityNetwork,
)
from sim_env.myconet2_multiscale_biophysics_benchmark_b221 import MultiscaleBiophysicsBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


class TestMultiscaleBiophysicsB221(unittest.TestCase):
    def test_fluid_mechanics_and_septal_shear(self) -> None:
        wt = HyphalFluidMechanics.water_uptake_site_theorem(depth=4, v_tip=1.0)
        self.assertEqual(wt["distal"][0], 16.0)
        self.assertEqual(wt["tip_only"][0], 0.0)
        sep = HyphalFluidMechanics.septal_pore_mechanics(v_hypha_m_s=5.0e-6)
        self.assertAlmostEqual(sep["shear_amp"], 24.0 ** 3, places=3)
        self.assertTrue(sep["mechanosensing_triggered"])

    def test_5seed_benchmark_and_fractal_foraging(self) -> None:
        fr = FractalForagingSimulator.compare_phalanx_vs_guerrilla(seed=42)
        self.assertGreater(fr["phalanx_dm"], fr["guerrilla_dm"])
        self.assertGreater(fr["guerrilla_reach"], fr["phalanx_reach"])

        net = MycelialADDAndImmunityNetwork(seed=42)
        q = net.simulate_mycovirus_quarantine()
        self.assertGreaterEqual(q["containment_ratio"], 0.70)

        rep = MultiscaleBiophysicsBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
        self.assertTrue(rep.uptake_site_theorem_ok)
        self.assertTrue(rep.peclet_protein_gt_solute_ok)
        self.assertTrue(rep.septal_mechanosensing_ok)
        self.assertGreaterEqual(rep.mean_add_vs_diff_gain, 2.0)
        self.assertTrue(rep.bidirectional_mixing_ok)
        self.assertTrue(rep.biomass_conserved_ok)
        self.assertTrue(rep.guerrilla_outreaches_phalanx_ok)
        self.assertTrue(rep.glion_wrapped_safety_ok)
        self.assertTrue(rep.hot_caches_bounded_16)


if __name__ == "__main__":
    unittest.main()
