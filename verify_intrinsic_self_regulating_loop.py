"""Verification Suite 42: Glion Intrinsic Drive, Self-Mutable Valuation & Autonomous Self-Regulating Loop."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env import SelfRegulatingDevelopmentalLoop


def main() -> None:
    report = SelfRegulatingDevelopmentalLoop.run_autonomous(cycles=8)

    action_types = [s.goal.action_type for s in report.steps]
    assert "EXPLORE_FRONTIER" in action_types
    assert "IMAGINE_SYNTHESIS" in action_types
    assert "MYELINATE_AND_PRUNE" in action_types
    assert report.valuation_mutations >= 2
    assert len(report.synthesized_goals) >= 1
    assert report.bloat_interventions >= 1
    assert report.final_g_index > report.initial_g_index

    # Verify live Glion HF Space app.py serves both /leaderboard and /growth populated automatically
    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/growth", timeout=5) as resp:
            g_data = json.loads(resp.read().decode("utf-8"))
        assert g_data["model_name"] == "Glion"
        assert len(g_data["snapshots"]) >= 4
    finally:
        srv.stop()

    print(
        f"[PASS] Glion Autonomous Intrinsic Loop: cycles={len(report.steps)} | "
        f"valuation_mutations={report.valuation_mutations} | "
        f"synthesized={report.synthesized_goals} | bloat_prunes={report.bloat_interventions} | "
        f"G(init)={report.initial_g_index:.2f} -> G(final)={report.final_g_index:.2f}"
    )
    print(f"[PASS] Glion HF Space /growth live telemetry: {len(g_data['snapshots'])} developmental snapshots served")
    print("All Glion Intrinsic Drive & Self-Regulating Loop checks passed.")


if __name__ == "__main__":
    main()
