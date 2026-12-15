"""Unit tests for Brick 208 (Suite 225): Glion v7.5.0 Release Freeze."""
from __future__ import annotations

import tomllib
import unittest
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]


class TestV750ReleaseFreezeB208(unittest.TestCase):
    def test_version_and_zero_deps(self) -> None:
        data = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(data["project"]["version"], "7.5.0")
        self.assertEqual(data["project"]["dependencies"], [])
        self.assertTrue((_REPO_ROOT / "docs" / "RELEASE_NOTES_v7.5.0.md").exists())

    def test_all_v750_modules_importable(self) -> None:
        from sim_env.colony16_interleaved_depth6_b207 import Colony16InterleavedEngine
        from sim_env.depth3_composite_algebra_b206 import Depth3CompositeAlgebraEngine
        from sim_env.depth_vs_colony_scaling_b202 import DepthVsColonyScalingEngine
        from sim_env.heterogeneous_colony16_b203 import HeterogeneousColony16Engine
        from sim_env.recursive_organism_composition import RecursiveCompositionBenchmarkEngine
        from sim_env.russian_doll_depth_b205 import RussianDollDepthEngine
        from sim_env.wayfarer_composed_extended_b204 import WayfarerComposedExtendedEngine

        self.assertIsNotNone(RecursiveCompositionBenchmarkEngine)
        self.assertIsNotNone(DepthVsColonyScalingEngine)
        self.assertIsNotNone(HeterogeneousColony16Engine)
        self.assertIsNotNone(WayfarerComposedExtendedEngine)
        self.assertIsNotNone(RussianDollDepthEngine)
        self.assertIsNotNone(Depth3CompositeAlgebraEngine)
        self.assertIsNotNone(Colony16InterleavedEngine)


if __name__ == "__main__":
    unittest.main()
