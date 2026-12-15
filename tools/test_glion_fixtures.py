"""Offline examples for the public inputs. No historic release gate is substituted."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from sim_env.architects_block097_public_library_commons_b335 import WayfarerV940ArchitectsBlock097Shell
from sim_env.architects_block099_ocean_telemetry_bridge_b337 import WayfarerV940ArchitectsBlock099Shell
from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334 import WayfarerV940Cycle7GenesisShell
from sim_env.cycle8_first_contact_strangers_lesson_b340 import (
    CODEX_RECORD_REL,
    DELIBERATION_OUT_REL,
    GLION_RECORD_REL,
    run_cycle8_first_contact,
)
from tools.glion_fixtures import PROTOCOL, _refresh_manifest, prepare_cycle7, prepare_cycle8

SOURCE = Path(__file__).resolve().parents[1]


class OfflineFixtures(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for rel in (Path("fixtures/atlas.json"), Path("docs") / PROTOCOL):
            (self.root / rel).parent.mkdir(exist_ok=True)
            shutil.copyfile(SOURCE / rel, self.root / rel)

    def test_atlas_checks_the_sites_without_a_mirror_or_private_history(self):
        evidence = prepare_cycle7(self.root)
        self.assertEqual(evidence["open_worlds_files"], 1)
        self.assertEqual(evidence["archipelago_modules"], 0)
        shell = WayfarerV940Cycle7GenesisShell(repo_root=self.root)
        result = shell.run_cycle7_genesis()
        self.assertFalse(result.li2_verified)
        self.assertEqual(result.li2_sha256, "")
        self.assertEqual(result.li2_pillars_digested, 0)
        self.assertFalse((self.root / "docs/PROJECT_HISTORY_LI2_DIGEST_b334.json").exists())
        self.assertEqual(result.public_library_open_worlds_files, 1)
        self.assertEqual(result.public_library_archipelago_files, 0)
        self.assertEqual((result.chosen_ocean_face, result.secondary_relay_face), ("N3", "N4"))
        bridge = WayfarerV940ArchitectsBlock099Shell()
        bridge.repo_root = self.root
        visit = bridge.run_architects_block099_cycle()
        self.assertTrue(visit.atlas_n3_n4_verified and visit.direct_neighbors_verified)

    def test_old_manifest_and_one_atlas_cannot_certify_a_checkout(self):
        prepare_cycle7(self.root)
        for name in (
            "CONSENSUS_BLOCKS_P1_P4_b334.json",
            "PUBLIC_LIBRARY_OPEN_WORLDS_ARCHIPELAGO_b334.json",
        ):
            shutil.copyfile(SOURCE / "docs" / name, self.root / "docs" / name)
        shell = WayfarerV940ArchitectsBlock097Shell()
        shell.repo_root = self.root
        result = shell.run_architects_block097_cycle()
        self.assertFalse(result.library_manifest_verified)
        self.assertFalse(result.open_worlds_commit_verified)

    def test_wrong_history_and_mirror_cannot_supply_evidence(self):
        bad_file = self.root / "invalid.txt"
        bad_file.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "pinned"):
            prepare_cycle7(self.root, bad_file)
        with self.assertRaisesRegex(ValueError, "LI2"):
            WayfarerV940Cycle7GenesisShell(repo_root=self.root).run_cycle7_genesis(history=bad_file)
        self.assertFalse((self.root / "docs/PROJECT_HISTORY_LI2_DIGEST_b334.json").exists())

    def test_reject_incomplete_or_linked_mirror_before_staging(self):
        partial = self.root / "partial"
        partial.mkdir()
        with self.assertRaisesRegex(ValueError, "pinned"):
            prepare_cycle7(self.root, partial)
        link = self.root / "link"
        link.symlink_to(partial, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            prepare_cycle7(self.root, link)
        self.assertEqual(list((self.root / "public_library").iterdir()), [])

    def test_rebuild_manifest_uses_actual_files_only(self):
        evidence = prepare_cycle7(self.root)
        path = self.root / "docs/PUBLIC_LIBRARY_OPEN_WORLDS_ARCHIPELAGO_b334.json"
        path.write_bytes(b"stale")
        _refresh_manifest(self.root)
        manifest = json.loads(path.read_bytes())
        self.assertEqual(manifest["open_worlds_repo"]["file_count"], 1)
        self.assertEqual(manifest["wayfarer_islands_archipelago"]["module_count"], 0)
        self.assertEqual(manifest["codex_integration_protocol"]["sha256"], evidence["protocol_sha256"][:16])
        self.assertFalse((self.root / "docs/PROJECT_HISTORY_LI2_DIGEST_b334.json").exists())

    def test_reject_modified_atlas(self):
        (self.root / "fixtures/atlas.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "atlas"):
            prepare_cycle7(self.root)

    def test_cycle8_labels_synthetic_inputs_and_rejects_a_mixed_pair(self):
        prepare_cycle8(self.root)
        summary = run_cycle8_first_contact(self.root)
        self.assertEqual(summary["public_library_records"]["mode"], "synthetic")
        self.assertEqual(summary["provenance_counts"]["jason_directed"], 0)
        self.assertEqual(len(summary["strangers_lesson"]["per_seed"]), 5)
        self.assertTrue(summary["strangers_lesson"]["all_l2_retrieved"])
        data = json.loads((self.root / DELIBERATION_OUT_REL).read_bytes())
        self.assertEqual(data["input_mode"], "synthetic")
        (self.root / GLION_RECORD_REL).write_bytes(b"unrecognized")
        with self.assertRaisesRegex(ValueError, "Mixed"):
            run_cycle8_first_contact(self.root)

    def test_existing_input_is_preserved(self):
        path = self.root / GLION_RECORD_REL
        path.parent.mkdir()
        path.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            prepare_cycle8(self.root)
        self.assertEqual(path.read_bytes(), b"keep")
        self.assertFalse((self.root / CODEX_RECORD_REL).exists())


if __name__ == "__main__":
    unittest.main()
