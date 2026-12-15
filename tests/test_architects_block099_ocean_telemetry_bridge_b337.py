"""Unit tests for Brick 337 (Suite 354 / Glion v9.4.0) BLOCK-099 (P3) simulation."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from sim_env.architects_block099_ocean_telemetry_bridge_b337 import (
    ATLAS_REL_PATH,
    WayfarerV940ArchitectsBlock099Shell,
)
from sim_env.architects_block099_ocean_telemetry_bridge_benchmark_b337 import (
    DEFAULT_SEEDS,
    run_architects_block099_benchmark,
)


class TestArchitectsBlock099OceanTelemetryBridgeB337(unittest.TestCase):
    def test_nested_relief_and_reciprocal_neighbors(self) -> None:
        shell = WayfarerV940ArchitectsBlock099Shell()
        atlas = (shell.repo_root / ATLAS_REL_PATH).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            shell.repo_root = Path(tmp)
            path = shell.repo_root / ATLAS_REL_PATH
            path.parent.mkdir(parents=True)
            for node_id in ("N3", "N4"):
                for case in ("control", "missing", "unmapped", "bad_depth", "bad_lon", "one_way"):
                    with self.subTest(node=node_id, case=case):
                        data = json.loads(atlas)
                        node = next(n for n in data["nodes"] if n["id"] == node_id)
                        if case == "missing":
                            del node["relief"]
                        elif case == "unmapped":
                            node["relief"]["hasMappedFloor"] = False
                        elif case == "bad_depth":
                            node["relief"]["centerElevationMetres"] = -85
                        elif case == "bad_lon":
                            node["lon"] += 1.0
                        elif case == "one_way":
                            node["neighbors"].remove("A")
                        path.write_text(json.dumps(data), encoding="utf-8")
                        _, valid, linked, _, _, n3, n4 = shell._verify_charter_and_atlas()
                        self.assertEqual(valid, case in ("control", "one_way"))
                        self.assertEqual(linked, case != "one_way")
                        if valid:
                            self.assertEqual((n3, n4), (-3486, -5665))

    def test_single_seed_block099_n3_n4_geo_coupling(self) -> None:
        shell = WayfarerV940ArchitectsBlock099Shell(seed=42)
        res = shell.run_architects_block099_cycle()
        self.assertTrue(res.charter_verified)
        self.assertTrue(res.atlas_n3_n4_verified)
        self.assertTrue(res.direct_neighbors_verified)
        self.assertEqual(res.base_blocks, 98)
        self.assertEqual(res.active_blocks_after_deploy, 99)
        self.assertEqual(res.p_blocks_live, 3)
        self.assertEqual(res.primary_node, "N3")
        self.assertEqual(res.relay_node, "N4")
        self.assertEqual(res.vertical_strata_count, 5)
        self.assertEqual(res.geo_coupling_breaches, 0)
        self.assertGreaterEqual(res.min_geo_coupling_fidelity, 0.96)
        self.assertGreaterEqual(res.min_n4_relay_sync, 0.95)
        self.assertEqual(res.vertical_habitat_continuity, 1.0)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_determinism_and_glion_shell_invariants(self) -> None:
        s1 = run_architects_block099_benchmark(seeds=DEFAULT_SEEDS)
        s2 = run_architects_block099_benchmark(seeds=DEFAULT_SEEDS)
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_epochs_simulated, 400)
        self.assertEqual(s1.total_breaches, 0)
        self.assertTrue(s1.hot_cache_ok)
        self.assertTrue(s1.state_bytes_ok)
        self.assertTrue(s1.restore_exact)
        self.assertEqual(s1.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
