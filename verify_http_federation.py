"""Verification Suite 18: Real local HTTP endpoints (Ollama + OpenAI/vLLM) wired into Order-3 FederatedCoordinator."""

from __future__ import annotations

from fractal_chem import EpistemicStatus, HttpProviderPresets
from sim_env import DevelopmentalOrganism, FederatedCoordinator, MockHttpModelServer, OrganismConfig


def main() -> None:
    # Start two real local HTTP servers speaking Ollama (/api/generate) and OpenAI/vLLM (/v1/chat/completions)
    srv_primary = MockHttpModelServer("node_primary")
    srv_backup = MockHttpModelServer("node_backup")
    url_primary = srv_primary.start()
    url_backup = srv_backup.start()

    try:
        a_res = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
        a_eng = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())

        # Wire real HTTP JSON adapters via presets (swap base_url to http://localhost:11434 or vLLM in production)
        ollama_slm = HttpProviderPresets.ollama(
            model_id="qwen3:4b",
            base_url=url_primary,
            tier="lightweight",
            metabolic_cost=0.08,
        )
        vllm_frontier = HttpProviderPresets.openai_compatible(
            model_id="frontier-reasoner-70b",
            base_url=f"{url_primary}/v1",
            tier="frontier",
            metabolic_cost=0.60,
        )
        backup_vllm = HttpProviderPresets.openai_compatible(
            model_id="backup-coder-32b",
            base_url=f"{url_backup}/v1",
            tier="midweight",
            metabolic_cost=0.25,
        )

        a_res.register_specialist("ollama_slm", ollama_slm)
        a_res.register_specialist("vllm_frontier", vllm_frontier)
        a_eng.register_specialist("backup_vllm", backup_vllm)

        fed = FederatedCoordinator()
        fed.register_agent("agent_research", a_res, {"math": ["ollama_slm", "vllm_frontier"]})
        fed.register_agent("agent_engineering", a_eng, {"math": ["backup_vllm"]})
        fed.connect_agents("agent_research", "agent_engineering", conductance=0.75)

        # 1. Calm dispatch -> real HTTP POST /api/generate (Ollama)
        r1 = fed.dispatch("agent_research", tick=0, domain="math", query="compute_trace")
        assert r1.executing_agent_id == "agent_research" and r1.selected_tier == "lightweight"
        assert r1.status == EpistemicStatus.OK
        assert srv_primary.requests_log[-1]["path"] == "/api/generate"
        print(f"[PASS] Live Ollama HTTP (/api/generate): model={r1.agent_telemetry.socket_model_id}, status={r1.status.name}")

        # 2. High NE/ACh surprise -> real HTTP POST /v1/chat/completions (OpenAI/vLLM) with chemical context
        a_res.field.set_level("math", "NE", 1.25)
        a_res.field.set_level("math", "ACh", 1.15)
        r2 = fed.dispatch("agent_research", tick=1, domain="math", query="prove_spectral_gap")
        assert r2.executing_agent_id == "agent_research" and r2.selected_tier == "frontier"
        last_req = srv_primary.requests_log[-1]
        assert last_req["path"] == "/v1/chat/completions"
        assert "NE=1.25" in last_req["body"]["messages"][0]["content"]
        print(
            f"[PASS] Live vLLM HTTP (/v1/chat/completions): model={r2.agent_telemetry.socket_model_id}, "
            f"chem_context_transmitted=True"
        )

        # 3. Real HTTP 503 outage on primary server -> ResilientHttpAdapter + reactive Order-3 HTTP failover to backup
        srv_primary.fail_503 = True
        r3 = fed.dispatch("agent_research", tick=2, domain="math", query="urgent_audit")
        assert r3.delegated and r3.executing_agent_id == "agent_engineering"
        assert r3.status == EpistemicStatus.OK
        assert srv_backup.requests_log[-1]["path"] == "/v1/chat/completions"
        print(
            f"[PASS] Live HTTP 503 Outage Failover: primary=503 -> delegated={r3.delegated} "
            f"to {r3.executing_agent_id} ({r3.agent_telemetry.socket_model_id}), status={r3.status.name}"
        )

        # 4. Live mid-run HTTP hot-swap on agent_research to point directly at healthy backup server
        hist = a_res.swap_specialist("vllm_frontier", backup_vllm)
        r4 = fed.dispatch("agent_research", tick=3, domain="math", query="post_swap_check")
        assert not r4.delegated and r4.executing_agent_id == "agent_research" and r4.status == EpistemicStatus.OK
        print(f"[PASS] Live HTTP Hot-Swap: history={hist} -> local_recovery={r4.status.name}")
        print("All live local HTTP federation checks passed.")
    finally:
        srv_primary.stop()
        srv_backup.stop()


if __name__ == "__main__":
    main()
