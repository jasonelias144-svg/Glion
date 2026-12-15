"""Unit tests for Brick 220 (Suite 237): MycoNet-2 Multi-Physics Fungal Logic (Adamatzky et al. 2022)."""
from __future__ import annotations

import unittest

from fractal_chem.myconet2_fungal_logic_b220 import (
    FHNMyceliumConfig,
    FitzHughNagumoMycelium,
    MycelialCircuitMiner4Bit,
    MycelialRCNetwork,
)
from sim_env.myconet2_fungal_logic_benchmark_b220 import FungalLogicBenchmarkEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


class TestFungalLogicB220(unittest.TestCase):
    def test_rc_serial_vs_parallel_and_4bit_miner(self) -> None:
        rc = MycelialRCNetwork(num_nodes=36, seed=42)
        par = rc.sweep_thresholds(mode="parallel", n_trials=8)
        ser = rc.sweep_thresholds(mode="serial", n_trials=8)
        self.assertEqual(par["totals"]["ACTIVE"], 0)
        self.assertEqual(par["totals"]["XOR"], 0)
        self.assertEqual(par["totals"]["AND-NOT"], 0)
        self.assertGreater(par["totals"]["OR"], 0)
        self.assertGreater(par["totals"]["SELECT"], 0)
        self.assertGreater(par["totals"]["AND"], 0)

        self.assertEqual(ser["totals"]["ACTIVE"], 0)
        self.assertEqual(ser["totals"]["XOR"], 0)
        self.assertEqual(ser["totals"]["OR"], 0)
        self.assertGreater(ser["totals"]["AND-NOT"], 0)

        miner = MycelialCircuitMiner4Bit(seed=42)
        m_res = miner.mine_circuits(repeats=4)
        self.assertTrue(m_res["has_nand4"])
        self.assertTrue(m_res["has_or4"])
        self.assertTrue(m_res["has_and4"])
        self.assertGreaterEqual(m_res["unique_functions"], 25)

    def test_5seed_benchmark_and_septa(self) -> None:
        fhn = FitzHughNagumoMycelium(FHNMyceliumConfig(seed=42))
        res = fhn.mine_spike_logic_gates()
        self.assertTrue(res["septa_isolation_blocks_wave"])

        rep = FungalLogicBenchmarkEngine.run_benchmark(seeds=CANONICAL_SEEDS)
        self.assertTrue(rep.fhn_discovers_xor)
        self.assertTrue(rep.fhn_hierarchy_ok)
        self.assertTrue(rep.rc_zero_active_and_zero_xor)
        self.assertTrue(rep.parallel_rc_regime_ok)
        self.assertTrue(rep.serial_rc_regime_ok)
        self.assertTrue(rep.mined_nand4_or4_and4_ok)
        self.assertTrue(rep.glion_wrapped_safety_ok)
        self.assertTrue(rep.hot_caches_bounded_16)


if __name__ == "__main__":
    unittest.main()
