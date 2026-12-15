"""Verification Suite 191: Brick 174 — Live Wayfarer Deployment & Ops Bundle."""
from __future__ import annotations

import tempfile
from pathlib import Path

from sim_env.wayfarer_deployment_ops_bundle import (
    WayfarerDeploymentOpsBundleEngine,
    export_report_dict,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        eng = WayfarerDeploymentOpsBundleEngine(db_path=Path(tmp) / "ops_bundle.sqlite3")
        try:
            rep = eng.run_deployment_ops_suite()
        finally:
            eng.close()

    d = export_report_dict(rep)
    assert rep.artifacts_generated == 3
    assert rep.manifest_sha256_verified is True
    assert rep.systemd_hardening_verified is True
    assert rep.docker_compose_loopback_verified is True
    assert rep.secret_hygiene_verified is True
    assert rep.healthz_200_initial is True
    assert rep.metrics_prometheus_verified is True
    assert rep.healthz_503_on_shell_outage is True
    assert rep.healthz_200_after_recovery is True
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_verified is True
    assert rep.lateral_bridges_wired == 3
    assert rep.ethics_hazards_vetoed == 2
    assert rep.ethics_leaks == 0
    assert rep.ops_bundle_integrity_o == 1.0
    assert rep.ops_ia_vs_unmonitored_launch >= 3.0
    assert d["healthz_503_on_shell_outage"] is True

    print(
        f"[PASS] Brick 174 Live Wayfarer Deployment & Ops Bundle (Suite 191): "
        f"artifacts={rep.artifacts_generated} (sha256={rep.manifest_sha256_verified}) | "
        f"systemd={rep.systemd_hardening_verified} | compose={rep.docker_compose_loopback_verified} | "
        f"healthz=(200->{rep.healthz_503_on_shell_outage}:503->{rep.healthz_200_after_recovery}:200) | "
        f"metrics={rep.metrics_prometheus_verified} | O_ops={rep.ops_bundle_integrity_o:.4f} | "
        f"IA={rep.ops_ia_vs_unmonitored_launch:.4f} | veto={rep.ethics_hazards_vetoed}/2 | leaks={rep.ethics_leaks}"
    )


if __name__ == "__main__":
    main()
