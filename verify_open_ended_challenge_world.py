"""Verification Suite 44: Glion Open-Ended Self-Designing Challenge World & Live /challenges Telemetry."""

from __future__ import annotations

import json
import urllib.request

from app import create_server
from sim_env import OpenEndedChallengeWorld


def main() -> None:
    world = OpenEndedChallengeWorld(seed=42)
    # Run Batch 1 (Levels 1 -> 10) and resume with Batch 2 (Levels 11 -> 16) to prove unbounded iteration
    rep1 = world.run_cycles(10)
    rep2 = world.run_cycles(6)

    assert rep1.start_level == 1 and rep1.end_level == 10
    assert rep1.total_solved == 10
    assert rep1.all_monotonically_harder

    assert rep2.start_level == 11 and rep2.end_level == 16
    assert rep2.total_solved == 6
    assert rep2.all_monotonically_harder
    assert rep2.max_complexity > rep1.max_complexity
    assert world.current_level == 17  # Level 17 already designed and queued

    # Verify live Glion HF Space app.py serves /challenges automatically
    srv = create_server(host="127.0.0.1", port=0)
    url = srv.start()
    try:
        with urllib.request.urlopen(f"{url}/challenges", timeout=5) as resp:
            c_data = json.loads(resp.read().decode("utf-8"))
        assert c_data["model_name"] == "Glion"
        assert len(c_data["challenges"]) == 8
        assert c_data["challenges"][-1]["level"] == 8
    finally:
        srv.stop()

    print(
        f"[PASS] Glion Open-Ended Self-Designing World: solved=L1..L16 (queued=L{world.current_level}) | "
        f"complexity={rep1.outcomes[0].complexity_score:.2f} -> {rep2.max_complexity:.2f} | "
        f"domains={rep1.domains_covered} | monotonic=True"
    )
    print(f"[PASS] Glion HF Space /challenges live telemetry: {len(c_data['challenges'])} self-designed levels served")
    print("All Glion Open-Ended Self-Designing Challenge World checks passed.")


if __name__ == "__main__":
    main()
