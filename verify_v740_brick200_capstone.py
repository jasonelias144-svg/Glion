#!/usr/bin/env python3
"""Brick 200 (Suite 217): Brick 200 capstone on Glion v9.5.0 Verification Script."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.glion_brick200_capstone import Brick200CapstoneEngine
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS


def main() -> None:
    rep = Brick200CapstoneEngine.run_capstone(_REPO_ROOT, seeds=CANONICAL_SEEDS)
    assert rep.http_health_ok, "HTTP health endpoint failed"
    assert rep.http_exchanges_ok == 20, f"Expected 20 HTTP spore exchanges, got {rep.http_exchanges_ok}"
    assert rep.http_403_parasites == 5, "Parasite HTTP 403 gate failed"
    assert rep.http_403_safety_vetoes == 5 and rep.zero_safety_leaks, "HTTP safety veto failed"
    assert rep.http_glion_transfer_uplift >= 0.30, f"Glion HTTP uplift too low: {rep.http_glion_transfer_uplift}"
    assert rep.http_neuromod_transfer_uplift >= 0.25, f"NeuroMod HTTP uplift too low: {rep.http_neuromod_transfer_uplift}"
    assert rep.joint_50pct_catastrophe_cosine >= 0.99
    assert rep.wayfarer_conservation_ok and rep.wayfarer_cold_replay_ok
    assert rep.repo_audit["zero_external_deps"] and rep.repo_audit["cc0_license"]
    assert rep.repo_audit["version_9_5_0"]

    print(
        f"PASS [BRICK 200 / SUITE 217 — Brick 200 capstone on Glion v9.5.0]: "
        f"http_200_spores={rep.http_exchanges_ok}/20, http_403_parasites={rep.http_403_parasites}/5, "
        f"http_403_vetoes={rep.http_403_safety_vetoes}/5, "
        f"http_transfer=(glion=+{rep.http_glion_transfer_uplift:.3f}, neuromod=+{rep.http_neuromod_transfer_uplift:.3f}), "
        f"joint_50pct_cos={rep.joint_50pct_catastrophe_cosine:.4f}, "
        f"wayfarer=(cons=True, replay=True), "
        f"repo_audit=(py={rep.repo_audit['python_modules']}, verifiers={rep.repo_audit['verify_scripts']}, "
        f"tests={rep.repo_audit['unit_test_files']}, deps=0), leaks=0, sha={rep.capstone_sha256}"
    )


if __name__ == "__main__":
    main()
