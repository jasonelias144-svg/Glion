"""Hugging Face Spaces entry point launching the live Glion ControlPlaneServer & HTML5 Operator Dashboard."""

from __future__ import annotations

import os
import time

from fractal_chem import CallableModelAdapter, ModelCapability
from inner_theater import InnerTheaterSession
from sensory_io import SensorySession
from model_avatar import (
    AcornToOakGrowthEngine,
    AnimalAvatarCurriculumEngine,
    AporiaSanctuaryWorld,
    AutonomousTaxonomogenesisEngine,
    CircadianOrchestrator,
    CoCreationStudioEngine,
    ContinuousEvolutionEngine,
    CreativeEnsembleEngine,
    CreativeExoMindSession,
    CulturalRatchetAcademyEngine,
    DialecticalPhilosophyEngine,
    DreamIncubationEngine,
    EpistemicSchismReconciliationEngine,
    ExoIntelligenceGovernor,
    ExpansionContractionEngine,
    FederatedEpistemicImmuneEngine,
    HierarchicalActionPlanner,
    InterAcademyFederationEngine,
    IntergenerationalApprenticeshipEngine,
    KnowledgeTaxonomyLibrary,
    LivingCivilizationEpochEngine,
    ALifeBiosphereEngine,
    NinefoldKernelExecutiveEngine,
    LongitudinalEvolutionEngine,
    MultiSphereSocialWorld,
    NarrativeIdentityWorld,
    OceanEcosystemWorld,
    OrganismCheckpointVault,
    OscillatoryStateController,
    PhilosophicalSpectrumSynthesizer,
    PhilosophicalSymposiumWorld,
    PhronesisCommonsWorld,
    PlanarRobotPhysicsSim,
    SharedWorldArena,
    SpiralPerspectiveEngine,
    StainedGlassSphereWorld,
    TastePassportTransferEngine,
    TheoryPracticeMasteryLoop,
    TopologicalNavigationEngine,
    WorldPortalRouter,
    WorldviewPuzzleEngine,
)
from sim_env.glion_living_organism import GlionLivingOrganism
from sim_env import (
    ControlPlaneServer,
    FederatedOpenWorld,
    GlionSocietyCoordinator,
    OpenEndedChallengeWorld,
    ParetoLeaderboardEvaluator,
    SelfRegulatingDevelopmentalLoop,
)
from sim_env.cli_runner import ArenaCliRunner


def create_server(host: str = "127.0.0.1", port: int | None = None) -> ControlPlaneServer:
    """Build a configured Glion ControlPlaneServer with live telemetry across all v7.0.0 subsystems."""
    bind_port = int(port if port is not None else os.environ.get("PORT", "7860"))
    ollama_url = os.environ.get("OLLAMA_URL") or None
    vllm_url = os.environ.get("VLLM_URL") or None
    bridge = ArenaCliRunner.build_default_bridge(
        ollama_url=ollama_url,
        ollama_model=os.environ.get("OLLAMA_MODEL", "qwen3:4b"),
        vllm_url=vllm_url,
        vllm_model=os.environ.get("VLLM_MODEL", "frontier-reasoner-70b"),
        api_key=os.environ.get("VLLM_API_KEY") or None,
    )
    board = None
    growth_snaps = None
    challenge_rows = None
    society_info = None
    theater_info = InnerTheaterSession.run_demo_snapshot()
    senses_info = SensorySession.run_demo_snapshot()
    living_info = GlionLivingOrganism.run_demo_snapshot()
    avatar_info = SharedWorldArena.run_demo_snapshot()
    worlds_info = WorldPortalRouter.run_demo_snapshot()
    exo_info = ExoIntelligenceGovernor.run_demo_snapshot()
    evolve_info = ContinuousEvolutionEngine.run_demo_snapshot()
    mastery_info = TheoryPracticeMasteryLoop.run_demo_snapshot()
    sandbox_info = ExpansionContractionEngine.run_demo_snapshot()
    exo_mind_info = CreativeExoMindSession.run_demo_snapshot()
    studio_info = CoCreationStudioEngine.run_demo_snapshot()
    taste_transfer_info = TastePassportTransferEngine.run_demo_snapshot()
    ensemble_info = CreativeEnsembleEngine.run_demo_snapshot()
    dream_info = DreamIncubationEngine.run_demo_snapshot()
    brainwaves_info = OscillatoryStateController.run_demo_snapshot()
    circadian_info = CircadianOrchestrator.run_demo_snapshot()
    planner_info = HierarchicalActionPlanner.run_demo_snapshot()
    longitudinal_info = LongitudinalEvolutionEngine.run_demo_snapshot()
    vault_info = OrganismCheckpointVault.run_demo_snapshot()
    locomotion_info = PlanarRobotPhysicsSim.run_demo_snapshot()
    topology_info = TopologicalNavigationEngine.run_demo_snapshot()
    sphere_world_info = StainedGlassSphereWorld.run_demo_snapshot()
    social_spheres_info = MultiSphereSocialWorld.run_demo_snapshot()
    worldview_info = WorldviewPuzzleEngine.run_demo_snapshot()
    bio_curriculum_info = AnimalAvatarCurriculumEngine.run_demo_snapshot()
    ocean_info = OceanEcosystemWorld.run_demo_snapshot()
    oak_info = AcornToOakGrowthEngine.run_demo_snapshot()
    perspective_info = SpiralPerspectiveEngine.run_demo_snapshot()
    dialectic_info = DialecticalPhilosophyEngine.run_demo_snapshot()
    aporia_info = AporiaSanctuaryWorld.run_demo_snapshot()
    phronesis_info = PhronesisCommonsWorld.run_demo_snapshot()
    identity_info = NarrativeIdentityWorld.run_demo_snapshot()
    spectrum_info = PhilosophicalSpectrumSynthesizer.run_demo_snapshot()
    library_info = KnowledgeTaxonomyLibrary.run_demo_snapshot()
    symposium_info = PhilosophicalSymposiumWorld.run_demo_snapshot()
    taxo_info = AutonomousTaxonomogenesisEngine.run_demo_snapshot()
    apprenticeship_info = IntergenerationalApprenticeshipEngine.run_demo_snapshot()
    ratchet_info = CulturalRatchetAcademyEngine.run_demo_snapshot()
    reconciliation_info = EpistemicSchismReconciliationEngine.run_demo_snapshot()
    federation_info = InterAcademyFederationEngine.run_demo_snapshot()
    immune_info = FederatedEpistemicImmuneEngine.run_demo_snapshot()
    civilization_info = LivingCivilizationEpochEngine.run_demo_snapshot()
    codex_info = NinefoldKernelExecutiveEngine.run_demo_snapshot()
    alife_info = ALifeBiosphereEngine.run_demo_snapshot()
    from sim_env.sim_worlds_suite_engine import SimulationWorldsSuiteEngine
    sim_worlds_info = SimulationWorldsSuiteEngine.run_demo_snapshot()
    from sim_env.open_worlds_interop_suite_engine import OpenWorldsInteropSuiteEngine
    open_worlds_info = OpenWorldsInteropSuiteEngine.run_demo_snapshot()
    from sim_env.wayfarer_integration_suite_engine import WayfarerIntegrationSuiteEngine
    wayfarer_info = WayfarerIntegrationSuiteEngine.run_demo_snapshot()
    from sim_env.wayfarer_resident_suite_engine import WayfarerResidentSuiteEngine
    wayfarer_resident_info = WayfarerResidentSuiteEngine.run_demo_snapshot()
    from sim_env.multiverse_mesh_suite_engine import MultiverseMeshSuiteEngine
    multiverse_mesh_info = MultiverseMeshSuiteEngine.run_demo_snapshot()
    from sim_env.wayfarer_ops_resilience_suite_engine import WayfarerOpsResilienceSuiteEngine
    wayfarer_ops_info = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot()
    from sim_env.wayfarer_society_suite_engine import WayfarerSocietySuiteEngine
    wayfarer_society_info = WayfarerSocietySuiteEngine.run_demo_snapshot()
    from sim_env.glion_v7_capstone_suite_engine import GlionV7CapstoneSuiteEngine
    v7_capstone_info = GlionV7CapstoneSuiteEngine.run_demo_snapshot()
    from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine
    base_networks_info = GlionBaseNetworkSuiteEngine.run_demo_snapshot()
    if not ollama_url and not vllm_url:
        slm = CallableModelAdapter(ArenaCliRunner._default_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
        frontier = CallableModelAdapter(
            ArenaCliRunner._default_benchmark_model_fn, ModelCapability("frontier-70b", "frontier", 0.55)
        )
        e_slm, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone SLM (4B)", slm)
        e_front, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone Frontier (70B)", frontier)
        e_glion, _ = ParetoLeaderboardEvaluator.evaluate_glion_hybrid("Glion Hybrid (Routed)", slm, frontier)
        board = ParetoLeaderboardEvaluator.compute_pareto_frontier([e_slm, e_front, e_glion])
        growth_snaps = SelfRegulatingDevelopmentalLoop.run_autonomous(cycles=6).snapshots
        challenge_rows = OpenEndedChallengeWorld(seed=42).run_cycles(8).outcomes
        soc_rep = GlionSocietyCoordinator.run_society_climb(target_levels=12, seed=42)
        fed_rep = FederatedOpenWorld.run_federated_climb(target_levels=8, seed=42)
        society_info = {
            "levels_solved": soc_rep.levels_solved,
            "niche_assignments": soc_rep.niche_assignments,
            "solve_counts_by_glion": soc_rep.solve_counts_by_glion,
            "society_mean_cost": soc_rep.society_mean_cost,
            "generalist_baseline_cost": soc_rep.generalist_baseline_cost,
            "cost_savings_pct": soc_rep.cost_savings_pct,
            "specialization_index": soc_rep.specialization_index,
            "staggered_sleeps": soc_rep.staggered_sleeps,
            "rogue_proposals_blocked": fed_rep.rogue_proposals_blocked,
            "poisoned_reflexes_blocked": fed_rep.poisoned_reflexes_blocked,
        }

    return ControlPlaneServer(
        bridge,
        host=host,
        port=bind_port,
        api_token=os.environ.get("GLION_API_TOKEN") or None,
        read_only=os.environ.get("GLION_READ_ONLY", "1").lower() in ("1", "true", "yes"),
        signing_secret=os.environ.get("GLION_SIGNING_SECRET") or None,
        leaderboard_entries=board,
        growth_snapshots=growth_snaps,
        challenge_history=challenge_rows,
        society_summary=society_info,
        theater_summary=theater_info,
        senses_summary=senses_info,
        living_summary=living_info,
        avatar_summary=avatar_info,
        worlds_summary=worlds_info,
        exo_summary=exo_info,
        evolve_summary=evolve_info,
        mastery_summary=mastery_info,
        sandbox_summary=sandbox_info,
        exo_mind_summary=exo_mind_info,
        studio_summary=studio_info,
        taste_transfer_summary=taste_transfer_info,
        ensemble_summary=ensemble_info,
        dream_incubation_summary=dream_info,
        brainwaves_summary=brainwaves_info,
        circadian_summary=circadian_info,
        planner_summary=planner_info,
        longitudinal_summary=longitudinal_info,
        vault_summary=vault_info,
        locomotion_summary=locomotion_info,
        topology_summary=topology_info,
        sphere_world_summary=sphere_world_info,
        social_spheres_summary=social_spheres_info,
        worldview_summary=worldview_info,
        bio_curriculum_summary=bio_curriculum_info,
        ocean_summary=ocean_info,
        oak_summary=oak_info,
        perspective_summary=perspective_info,
        dialectic_summary=dialectic_info,
        aporia_summary=aporia_info,
        phronesis_summary=phronesis_info,
        identity_summary=identity_info,
        spectrum_summary=spectrum_info,
        library_summary=library_info,
        symposium_summary=symposium_info,
        taxonomogenesis_summary=taxo_info,
        apprenticeship_summary=apprenticeship_info,
        ratchet_summary=ratchet_info,
        reconciliation_summary=reconciliation_info,
        federation_summary=federation_info,
        immune_summary=immune_info,
        civilization_summary=civilization_info,
        codex_summary=codex_info,
        alife_summary=alife_info,
        sim_worlds_summary=sim_worlds_info,
        open_worlds_summary=open_worlds_info,
        wayfarer_summary=wayfarer_info,
        wayfarer_resident_summary=wayfarer_resident_info,
        multiverse_mesh_summary=multiverse_mesh_info,
        wayfarer_ops_summary=wayfarer_ops_info,
        wayfarer_society_summary=wayfarer_society_info,
        v7_capstone_summary=v7_capstone_info,
        base_networks_summary=base_networks_info,
    )


def main() -> None:
    srv = create_server(host=os.environ.get("GLION_HOST", "127.0.0.1"))
    url = srv.start()
    print(f"Glion HF Space listening at {url}")
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        srv.stop()


if __name__ == "__main__":
    main()
