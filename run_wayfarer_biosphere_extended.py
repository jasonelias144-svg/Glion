#!/usr/bin/env python3
"""Unpaced numerical simulation for Wayfarer Commons `island-biosphere-sky@1`.

Profile names select tick counts. CSV times are synthetic. Completed seeds
are reused automatically from the output directory. A partial seed starts over.

Usage:
  python3 run_wayfarer_biosphere_extended.py --profile short --pace fast --out-dir ./runs/bio-short
  python3 run_wayfarer_biosphere_extended.py --profile 2h --pace fast --out-dir ./runs/bio-2h
  python3 run_wayfarer_biosphere_extended.py --profile 2h --pace fast --out-dir ./runs/bio-2h --resume
  python3 run_wayfarer_biosphere_extended.py --profile 12h --pace fast --out-dir ./runs/bio-12h
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

_REPO_ROOT = str(Path(__file__).resolve().parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_island_biosphere_b216 import WayfarerBiosphereExtendedHarness


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unpaced simulation of Wayfarer Commons `island-biosphere-sky@1` under BiosphereAdmin[(Glion∘NeuroMod)^3[MycoNet]]."
    )
    parser.add_argument("--profile", choices=sorted(WayfarerBiosphereExtendedHarness.PROFILE_TICKS), default="short")
    parser.add_argument("--pace", choices=("fast", "realtime"), default="fast",
                        help="Legacy option. Both values run unpaced.")
    parser.add_argument("--out-dir", type=Path, default=Path("wayfarer_biosphere_run"))
    parser.add_argument("--seeds", type=str, default=",".join(str(s) for s in CANONICAL_SEEDS))
    parser.add_argument("--resume", action="store_true",
                        help="Legacy option. Completed seeds are always reused.")
    args = parser.parse_args()

    seeds = tuple(int(x.strip()) for x in args.seeds.split(",") if x.strip())
    if not seeds:
        parser.error("Supply at least one seed.")
    ticks = WayfarerBiosphereExtendedHarness.PROFILE_TICKS[args.profile]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ledger_dir = args.out_dir / "ledgers"
    ledger_dir.mkdir(parents=True, exist_ok=True)

    print(
        f"[Wayfarer Island Biosphere & Sky] profile={args.profile} ({ticks} ticks/seed) | "
        f"unpaced simulation | synthetic CSV times | seeds={list(seeds)} | "
        "completed seeds reused automatically"
    )
    t0 = time.perf_counter()
    report, bin_rows = WayfarerBiosphereExtendedHarness.run_extended(
        profile=args.profile, seeds=seeds, work_dir=ledger_dir
    )
    files = WayfarerBiosphereExtendedHarness.export_observed_edition_archive(args.out_dir, report, bin_rows)
    elapsed = time.perf_counter() - t0
    print(
        f"COMPLETE [island-biosphere-sky@1/{args.profile}] in {elapsed:.2f}s | "
        f"hives={report.mean_hives:.1f} | flowers={report.mean_flowers:.1f} | "
        f"ant_tunnels={report.mean_ant_tunnels:.1f} | mycelia={report.mean_mycelial_nodes:.1f} | "
        f"algae_o2={report.mean_algae_o2:.1f} | emergent={report.mean_emergent_species:.1f} | "
        f"cold_replay=unchecked | patch_fixture={report.templates_patch_verified} | "
        f"zero_safety_leaks={report.zero_safety_leaks} | sha={report.report_sha256}"
    )
    print("Archive files:", json.dumps(files, indent=2))


if __name__ == "__main__":
    main()
