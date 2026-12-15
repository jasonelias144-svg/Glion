"""Verification Suite 40: Glion Developmental Growth Telemetry, Bloat Detection, JSONL Ledger & /growth API."""

from __future__ import annotations

import json
import tempfile
import urllib.request
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import (
    ControlPlaneServer,
    DevelopmentalOrganism,
    GrowthTelemetryTracker,
    OrganismConfig,
)
from sim_env.cli_runner import ArenaCliRunner


def main() -> None:
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
    org.register_specialist("slm_slot", CallableModelAdapter(lambda _p: ("ACTION: 5", 0.85), ModelCapability("slm-4b", "lightweight", 0.08)))

    # Epoch 0: v1.0.0 Baseline Genotype
    s0 = GrowthTelemetryTracker.capture(
        org,
        version="1.0.0",
        stage_label="baseline_v1_0",
        ladder_accuracy=0.60,
        mean_metabolic_cost=0.12,
        calibration_error=0.05,
        forgetting_rate=0.0,
        adaptation_iters=4,
    )

    # Epoch 1: Exploration / Expansion (unseen domain spawns specialist + frontier escalation lifts accuracy to 100%)
    org.register_specialist("sql_spec", CallableModelAdapter(lambda _p: ("ACTION: 250", 0.94), ModelCapability("sql-spec", "midweight", 0.22)))
    s1 = GrowthTelemetryTracker.capture(
        org,
        version="1.1.0",
        stage_label="exploration_neurogenesis",
        ladder_accuracy=1.00,
        mean_metabolic_cost=0.45,
        calibration_error=0.02,
        forgetting_rate=0.0,
        adaptation_iters=3,
        spawned_total=2,
        graduated_total=1,
    )
    assert GrowthTelemetryTracker.classify_regime(s0, s1) == "EXPLORATION_EXPANSION"

    # Epoch 2: Consolidation / Myelination (reflexes compile -> accuracy stays 100%, cost drops 0.45 -> 0.22, G(t) surges!)
    org.plan_cache["project:cluster"] = "auth=jwt,cache=redis"
    org.plan_cache["sql:join"] = "ACTION: 250"
    s2 = GrowthTelemetryTracker.capture(
        org,
        version="1.1.0",
        stage_label="myelination_consolidation",
        ladder_accuracy=1.00,
        mean_metabolic_cost=0.22,
        calibration_error=0.01,
        forgetting_rate=0.0,
        adaptation_iters=1,
        spawned_total=2,
        graduated_total=1,
    )
    assert GrowthTelemetryTracker.classify_regime(s1, s2) == "HEALTHY_MYELINATION"
    assert s2.developmental_index > s1.developmental_index

    # Epoch 3: Synthetic Bloat Pathology (adding redundant specialists + cache with zero accuracy gain & higher cost)
    org.register_specialist("redundant_1", CallableModelAdapter(lambda _p: ("ACTION: x", 0.50), ModelCapability("dup-1", "midweight", 0.30)))
    org.plan_cache["noise:1"] = "unused"
    s3_bloat = GrowthTelemetryTracker.capture(
        org,
        version="1.1.0",
        stage_label="synthetic_bloat_probe",
        ladder_accuracy=1.00,
        mean_metabolic_cost=0.38,
        calibration_error=0.03,
        forgetting_rate=0.0,
        adaptation_iters=2,
        spawned_total=4,
        graduated_total=1,
    )
    assert GrowthTelemetryTracker.classify_regime(s2, s3_bloat) == "BLOAT_WARNING"

    # Baseline comparison v1.0.0 -> myelinated v1.1.0
    delta = GrowthTelemetryTracker.compare_against_baseline(s0, s2)
    assert delta.delta_accuracy > 0.39 and delta.delta_developmental_index > 0.0 and delta.delta_adaptation_iters == -3

    # Append-only JSONL ledger round-trip
    with tempfile.TemporaryDirectory() as tmp:
        ledger_path = Path(tmp) / "glion_growth_ledger.jsonl"
        for snap in (s0, s1, s2, s3_bloat):
            GrowthTelemetryTracker.append_ledger(ledger_path, snap)
        loaded = GrowthTelemetryTracker.load_ledger(ledger_path)
        assert loaded == [s0, s1, s2, s3_bloat]

    # Live GET /growth endpoint on ControlPlaneServer
    bridge = ArenaCliRunner.build_default_bridge()
    srv = ControlPlaneServer(bridge, host="127.0.0.1", port=0, growth_snapshots=[s0, s1, s2])
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/growth", timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        assert payload["model_name"] == "Glion"
        assert len(payload["snapshots"]) == 3
    finally:
        srv.stop()

    print(
        f"[PASS] Glion Growth Telemetry: G(v1.0.0)={s0.developmental_index:.2f} -> "
        f"G(explore)={s1.developmental_index:.2f} -> G(myelinated)={s2.developmental_index:.2f} | "
        f"bloat_detected={GrowthTelemetryTracker.classify_regime(s2, s3_bloat)} | /growth=3 rows"
    )
    print("All Glion Developmental Growth Telemetry checks passed.")


if __name__ == "__main__":
    main()
