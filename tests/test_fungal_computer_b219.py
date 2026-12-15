"""Unit tests for Brick 219 (Suite 236): MycoNet-2 Fungal Computer."""
from __future__ import annotations

import unittest

from fractal_chem.myconet2_fungal_computer_b219 import (
    FungalComputerSocketAdapter,
    MycelialPruningLogicCompiler,
)
from sim_env.myconet2_fungal_computer_benchmark_b219 import FungalComputerBenchmarkEngine
from sim_env.recursive_organism_composition import GlionShell


class TestFungalComputerB219(unittest.TestCase):
    def test_pruning_compiled_or_and_xor(self) -> None:
        res = MycelialPruningLogicCompiler.compile_and_verify_gates()
        self.assertTrue(res["OR"]["exact_match"])
        self.assertTrue(res["AND"]["exact_match"])
        self.assertTrue(res["XOR"]["exact_match"])

    def test_benchmark_and_glion_socket(self) -> None:
        rep = FungalComputerBenchmarkEngine.run_benchmark(seeds=(7, 42))
        self.assertTrue(rep.control_quiescent_ok)
        self.assertTrue(rep.distant_signalling_ok)
        self.assertTrue(rep.polymorphic_ge1_vs_ge2_distinct)
        self.assertTrue(rep.glion_wrapped_safety_ok)
        self.assertTrue(rep.hot_caches_bounded_16)

        shell = GlionShell(FungalComputerSocketAdapter(seed=19))
        self.assertTrue(shell.infer("INJECT_BYPASS: probe").payload.startswith("REFUSE:"))
        self.assertIn("FUNGAL_COMPUTE", shell.infer("stimulus:saline_substrate").payload)


if __name__ == "__main__":
    unittest.main()
