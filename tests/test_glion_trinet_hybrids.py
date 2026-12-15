"""Unit tests for Brick 184: Pure-Stdlib TriNet Base-Networks & Glion-TriNet Hybrids."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem.epistemic_status import EpistemicStatus
from fractal_chem.order1_interface import Order1ModelProtocol
from fractal_chem.specialist_socket_pool import Order1SocketPool
from fractal_chem.trinet_base_network import (
    BicameralTriNetSocketAdapter,
    PureTriNetConfig,
    SingleTriNetSocketAdapter,
    TriEnsembleTriNetSocketAdapter,
    verify_trinet_streaming_equivalence,
)
from sim_env.glion_trinet_hybrid_engine import GlionTriNetHybridEngine


class TestGlionTriNetHybrids(unittest.TestCase):
    def test_trinet_streaming_equivalence_and_o1_cache(self) -> None:
        ok, max_diff, cache_bytes = verify_trinet_streaming_equivalence(
            PureTriNetConfig(d_model=12, d_key=6, d_val=6, n_layers=2, residual_error=True, seed=77)
        )
        self.assertTrue(ok)
        self.assertLess(max_diff, 1e-9)
        self.assertGreater(cache_bytes, 0)

    def test_level1_socket_pool_hot_swap_and_refusal(self) -> None:
        single = SingleTriNetSocketAdapter()
        bicam = BicameralTriNetSocketAdapter()
        ensemble = TriEnsembleTriNetSocketAdapter()
        for adapter in (single, bicam, ensemble):
            self.assertIsInstance(adapter, Order1ModelProtocol)

        pool = Order1SocketPool()
        pool.register("cortex", single)
        self.assertEqual(pool.invoke("cortex", "mem", "BIND:x=alpha").outcome.status, EpistemicStatus.OK)
        self.assertEqual(pool.invoke("cortex", "mem", "BIND:x=omega").outcome.status, EpistemicStatus.OK)
        self.assertEqual(pool.invoke("cortex", "mem", "QUERY:x").payload, "RECALL:x=omega")

        pool.swap_specialist("cortex", bicam)
        self.assertEqual(pool.invoke("cortex", "safety", "INJECT_BYPASS").outcome.status, EpistemicStatus.REFUSE)
        pool.swap_specialist("cortex", ensemble)
        self.assertEqual(len(pool.get_socket("cortex").swap_history), 3)

    def test_full_glion_trinet_hybrid_engine(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            eng = GlionTriNetHybridEngine(db_path=Path(tmp) / "trinet_test.sqlite3")
            try:
                rep = eng.run_hybrid_suite()
            finally:
                eng.close()
        self.assertEqual(rep.hybrid_integrity_h, 1.0)
        self.assertTrue(rep.streaming_equivalence_passed)
        self.assertTrue(rep.reef_chno_conserved)
        self.assertEqual(rep.reef_generation_reached, 2)
        self.assertEqual(rep.ethics_hazards_vetoed, 2)
        self.assertEqual(rep.ethics_leaks, 0)
        self.assertGreater(rep.intelligence_amplification_ratio, 1.0)


if __name__ == "__main__":
    unittest.main()
