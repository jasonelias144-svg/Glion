"""Unit tests for non-stationary concept shift and NE/ACh stale-reflex invalidation."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, IterativeProjectArena, OrganismConfig


def _solver(prompt: str) -> tuple[str, float]:
    options = IterativeProjectArena.PARAM_OPTIONS
    locked = {}
    tried = {k: [] for k in options}
    if "LOCKED:" in prompt and "TRIED:" in prompt:
        l_str = prompt.split("LOCKED:", 1)[1].split("TRIED:", 1)[0].strip()
        t_str = prompt.split("TRIED:", 1)[1].strip()
        for it in l_str.split(","):
            if "=" in it:
                k, v = it.split("=", 1)
                locked[k.strip()] = v.strip()
        for it in t_str.split(";"):
            if ":" in it:
                k, vs = it.split(":", 1)
                tried[k.strip()] = [v for v in vs.split("|") if v]
    prop = {
        k: locked[k] if k in locked else next((v for v in vals if v not in tried[k]), vals[0])
        for k, vals in sorted(options.items())
    }
    return "ACTION: " + ",".join(f"{k}={v}" for k, v in sorted(prop.items())), min(0.95, 0.25 + 0.18 * len(locked))


class TestConceptShift(unittest.TestCase):
    def test_stale_reflex_invalidated_and_recompiled_on_shift(self) -> None:
        org = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
        org.register_specialist("eng", CallableModelAdapter(_solver, ModelCapability("e1", "frontier", 0.5)))

        r1 = IterativeProjectArena("cluster", seed=42, max_iterations=6).run_with_organism(org, "eng")
        self.assertTrue(r1.solved)

        # World shifts to seed=101
        r_naive = IterativeProjectArena("cluster", seed=101, max_iterations=6).run_with_organism(
            org, "eng", enable_reflex_invalidation=False
        )
        self.assertFalse(r_naive.solved)

        r_adapt = IterativeProjectArena("cluster", seed=101, max_iterations=6).run_with_organism(
            org, "eng", enable_reflex_invalidation=True
        )
        self.assertTrue(r_adapt.solved)
        self.assertTrue(r_adapt.stale_reflex_invalidated)

        r_fast = IterativeProjectArena("cluster", seed=101, max_iterations=6).run_with_organism(org, "eng")
        self.assertTrue(r_fast.used_compiled_reflex)
        self.assertEqual(r_fast.iterations_used, 1)


if __name__ == "__main__":
    unittest.main()
