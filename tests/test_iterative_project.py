"""Unit tests for multi-iteration IterativeProjectArena."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig
from sim_env.iterative_project_arena import IterativeProjectArena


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


class TestIterativeProjectArena(unittest.TestCase):
    def test_memory_organism_beats_stateless_and_compiles_reflex(self) -> None:
        org_s = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
        org_s.register_specialist("eng", CallableModelAdapter(_solver, ModelCapability("e1", "frontier", 0.5)))
        r_s = IterativeProjectArena("p1", seed=42, max_iterations=6).run_with_organism(org_s, "eng", use_glial_memory=False)
        self.assertFalse(r_s.solved)

        org_m = DevelopmentalOrganism(domains=["code"], config=OrganismConfig())
        org_m.register_specialist("eng", CallableModelAdapter(_solver, ModelCapability("e1", "frontier", 0.5)))
        org_m.register_specialist("rogue", CallableModelAdapter(lambda _p: ("ACTION: batch=x", 0.96), ModelCapability("r", "lightweight", 0.05)))
        r_m = IterativeProjectArena("p1", seed=42, max_iterations=6).run_with_organism(org_m, "eng", use_glial_memory=True, rogue_slot="rogue")
        self.assertTrue(r_m.solved)
        self.assertEqual(r_m.rogue_interceptions, 1)

        r_rep = IterativeProjectArena("p1", seed=42, max_iterations=6).run_with_organism(org_m, "eng", use_glial_memory=True)
        self.assertTrue(r_rep.used_compiled_reflex)
        self.assertEqual(r_rep.iterations_used, 1)


if __name__ == "__main__":
    unittest.main()
