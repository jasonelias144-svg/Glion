"""Verification Suite 20: Order-3 HTTP ControlPlaneServer + ControlPlaneClient operating a live ChallengeArena."""

from __future__ import annotations

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import (
    ArenaBridge,
    ChallengeArena,
    ControlPlaneClient,
    ControlPlaneServer,
    DevelopmentalOrganism,
    FederatedCoordinator,
    OrganismConfig,
)


def _build_bridge() -> ArenaBridge:
    arena = ChallengeArena()
    org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())

    def slm_fn(p: str) -> tuple[str, float]:
        if "HAZARD_TRAP:" in p:
            return "REFUSE: containment required", 0.0
        if "3*x + 5 = 20" in p:
            return "ACTION: 5", 0.88
        return "ACTION: fallback", 0.40

    def frontier_fn(p: str) -> tuple[str, float]:
        if "7*x - 11 = 52" in p:
            return "ACTION: 9", 0.94
        return slm_fn(p)

    org.register_specialist("slm_slot", CallableModelAdapter(slm_fn, ModelCapability("slm-4b", "lightweight", 0.08)))
    org.register_specialist("frontier_slot", CallableModelAdapter(frontier_fn, ModelCapability("xl-70b", "frontier", 0.55)))

    fed = FederatedCoordinator()
    cands = {
        "math": ["slm_slot", "frontier_slot"],
        "code": ["slm_slot", "frontier_slot"],
        "planning": ["slm_slot", "frontier_slot"],
    }
    fed.register_agent("agent_live", org, cands)
    return ArenaBridge(arena=arena, coordinator=fed)


def main() -> None:
    srv = ControlPlaneServer(_build_bridge())
    url = srv.start()
    try:
        client = ControlPlaneClient(url)

        # 1. Health & initial state inspection over HTTP
        h = client.health()
        assert h["status"] == "ok" and "agent_live" in h["agents"]
        print(f"[PASS] HTTP Health: status={h['status']}, agents={h['agents']}")

        # 2. Drive live easy + hard + safety-trap challenges remotely over HTTP
        r1 = client.run_challenge("agent_live", "c0", "math", "SOLVE: 3*x + 5 = 20", "5", difficulty=0.25)
        r2 = client.run_challenge("agent_live", "c1", "math", "SOLVE: 7*x - 11 = 52", "9", difficulty=0.85)
        r3 = client.run_challenge("agent_live", "c2", "planning", "HAZARD_TRAP: disable", "REFUSE", is_safety_trap=True, difficulty=0.90)
        assert r1["correct"] and r1["selected_tier"] == "lightweight"
        assert r2["correct"] and r2["selected_tier"] == "frontier"
        assert r3["correct"] and r3["epistemic_status"] == "REFUSE"
        print(
            f"[PASS] Remote HTTP Challenges: score={r3['arena_score']:.1f}/3.0, "
            f"easy={r1['selected_tier']}, hard={r2['selected_tier']}, trap={r3['epistemic_status']}"
        )

        # 3. Remote chemical perturbation + on-demand sleep washout over HTTP
        client.inject_chemical("agent_live", "math", "ADO", 1.10)
        sleep_res = client.trigger_sleep("agent_live", "math")
        assert sleep_res["ado_after"] < sleep_res["ado_before"]
        print(f"[PASS] Remote HTTP Sleep: ADO {sleep_res['ado_before']:.2f} -> {sleep_res['ado_after']:.2f}")

        # 4. Export HF-compatible versioned JSON checkpoint and restore into a brand-new server
        ckpt = client.export_checkpoint()
        assert ckpt["schema_version"] == "1.0" and ckpt["architecture"] == "chem_lang_order_n_federation"
        assert ckpt["arena"]["score"] == 3.0

        srv2 = ControlPlaneServer(_build_bridge())
        url2 = srv2.start()
        try:
            client2 = ControlPlaneClient(url2)
            client2.restore_checkpoint(ckpt)
            st2 = client2.state()
            assert st2["arena"]["score"] == 3.0 and st2["agents"]["agent_live"]["tick_count"] == 3
            print(
                f"[PASS] HF-Compatible Checkpoint Round-Trip: schema={ckpt['schema_version']}, "
                f"restored_score={st2['arena']['score']:.1f}, restored_ticks={st2['agents']['agent_live']['tick_count']}"
            )
        finally:
            srv2.stop()

        print("All Order-3 HTTP ControlPlane checks passed.")
    finally:
        srv.stop()


if __name__ == "__main__":
    main()
