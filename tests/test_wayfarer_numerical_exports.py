"""Exercise B214–216 exports and their CLI labels without running a world."""

import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import fields
from pathlib import Path
from unittest.mock import patch

import run_wayfarer_abyssal_extended as abyss_cli
import run_wayfarer_archipelago_extended as arch_cli
import run_wayfarer_biosphere_extended as bio_cli
from sim_env import wayfarer_beach_archipelago_b215 as arch
from sim_env import wayfarer_hydrothermal_vent_world_b214 as abyss
from sim_env import wayfarer_island_biosphere_b216 as bio

CASES = (
    (abyss, abyss_cli, abyss.WayfarerAbyssalExtendedHarness, abyss.AbyssalExtendedReport,
     ("symbioses", "forecast_hits", "emergent_species")),
    (arch, arch_cli, arch.WayfarerArchipelagoExtendedHarness, arch.ArchipelagoExtendedReport,
     ("migrations", "vent_to_light", "emergent_hybrids")),
    (bio, bio_cli, bio.WayfarerBiosphereExtendedHarness, bio.BiosphereExtendedReport,
     ("hives_built", "flower_field_cells", "emergent_species")),
)


class NumericalExports(unittest.TestCase):
    def test_columns_and_cli_labels(self):
        for mod, cli, harness, report_type, metrics in CASES:
            with self.subTest(world=mod.TEMPLATE), tempfile.TemporaryDirectory() as tmp:
                values = dict.fromkeys((f.name for f in fields(report_type)), 0)
                values.update(template=mod.TEMPLATE, profile="short", seeds=(7, 42),
                              cold_replay_verified=True, zero_safety_leaks=False)
                report = report_type(**values)
                rows = [dict(seed=s, tick=10, mean_reward=0.75, **dict(zip(metrics, (11, 22, 33))))
                        for s in report.seeds]
                args = ["run", "--out-dir", tmp, "--seeds", "7,42", "--resume", "--pace", "realtime"]
                output = io.StringIO()
                with patch.object(harness, "run_extended", return_value=(report, rows)), \
                     patch.object(mod, "generate_and_verify_templates_patch", return_value=("fixture", True)), \
                     patch.object(sys, "argv", args), redirect_stdout(output):
                    cli.main()

                with (Path(tmp) / "five-minute-bins.csv").open(newline="") as file:
                    header, first, second = csv.reader(file)
                self.assertEqual(len(header), len(first))
                self.assertEqual(header, ["bin", "synthetic_start_utc", "synthetic_end_utc",
                                          "template", "seed", "tick", "mean_reward", *metrics])
                self.assertEqual(first, ["0", "2026-12-12T00:00:00+00:00", "2026-12-12T00:05:00+00:00",
                                         mod.TEMPLATE, "7", "10", "0.75", "11", "22", "33"])
                self.assertEqual((second[0], second[1], second[4]), ("1", first[2], "42"))
                doc = json.loads((Path(tmp) / "summary.json").read_text())
                self.assertEqual(doc["mode"], "synthetic")
                self.assertIsNone(doc["report"]["cold_replay_verified"])
                self.assertTrue(report.cold_replay_verified)  # Original benchmark object is untouched.
                log = output.getvalue()
                self.assertIn("unpaced", log)
                self.assertIn("completed seeds", log)
                self.assertIn("zero_safety_leaks=False", log)
                self.assertNotIn("cold_replay=True", log)
                self.assertIn(f"COMPLETE [{mod.TEMPLATE}/short]", log)
