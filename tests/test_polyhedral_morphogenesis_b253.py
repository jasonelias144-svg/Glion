"""Unit tests for Brick 253 (Suite 270 / Glion v8.2.0) — Glion[Polyhedral-Morphogenesis]."""

from __future__ import annotations

import unittest

from geometry_world.polyhedral_morphogenesis_b253 import (
    build_glion_polyhedral_morphogenesis_world,
)
from sim_env.polyhedral_morphogenesis_benchmark_b253 import (
    run_polyhedral_morphogenesis_benchmark,
)


class TestPolyhedralMorphogenesisB253(unittest.TestCase):
    def test_four_polyhedra_topology_and_bracing(self) -> None:
        expected = {
            "tetrahedron": (4, 6, 4, True),
            "octahedron": (6, 12, 8, True),
            "dodecahedron": (20, 30, 12, False),
            "geodesic_sphere": (42, 120, 80, True),
        }
        for shape, (v, e, f, rigid) in expected.items():
            _, w = build_glion_polyhedral_morphogenesis_world(seed=11, radius=2.0)
            w.seed_perturbed_polyhedron(shape, noise_scale=0.35, geodesic_freq=2)
            rep = w.run_morphogenesis(steps=16)
            self.assertEqual((rep.vertices, rep.shell_edges, rep.faces), (v, e, f))
            self.assertEqual(rep.euler_chi, 2)
            self.assertEqual(rep.is_rigid, rigid)
            if shape == "dodecahedron":
                added = w.add_internal_rigidity_bracing()
                self.assertEqual(added, 24)
                braced = w.inspect_polyhedron()
                self.assertTrue(braced.is_rigid)
                self.assertEqual(braced.euler_chi, 2)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_polyhedral_morphogenesis_benchmark()
        s2 = run_polyhedral_morphogenesis_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertTrue(s1.all_euler_chi_two)
        self.assertTrue(s1.dodeca_braced_rigid)
        self.assertTrue(s1.heal_euler_restored)
        self.assertTrue(s1.restore_exact_match)
        self.assertTrue(s1.glion_safe)


if __name__ == "__main__":
    unittest.main()
