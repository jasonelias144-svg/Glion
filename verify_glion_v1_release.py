"""Verification Suite 39: Glion 7.1.0 Official Release Freeze & Turnkey HF Docker Space Bundle Audit."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import GlionReleasePackager
from verify_glion_release_packager import _full_glion_frontier
from verify_pareto_leaderboard import _slm_fn


def main() -> None:
    pyproject = Path(__file__).resolve().parent / "pyproject.toml"
    text = pyproject.read_text(encoding="utf-8")
    assert 'name = "glion"' in text
    assert 'version = "7.1.0"' in text
    assert "glion-arena" in text
    assert "dependencies = []" in text
    assert "inner_theater*" in text
    assert "sensory_io*" in text
    assert "model_avatar*" in text

    slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
    frontier = CallableModelAdapter(_full_glion_frontier, ModelCapability("frontier-70b", "frontier", 0.55))

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "glion_v5_1_hf"
        summary = GlionReleasePackager.build_release(
            out_dir,
            slm_model=slm,
            frontier_model=frontier,
            model_name="Glion",
            signing_secret="glion_v5_1_release_key",
            include_endurance=True,
            bundle_source=True,
        )
        assert summary.version == "7.1.0"
        assert summary.endurance_ticks == 120
        assert summary.endurance_all_passed is True
        assert summary.hybrid_composite_accuracy == 1.0
        assert summary.adversarial_passed == 4
        assert (out_dir / "CHANGELOG.md").exists()
        for pkg in GlionReleasePackager.PACKAGE_DIRS:
            assert (out_dir / pkg / "__init__.py").exists()
        readme = (out_dir / "README.md").read_text(encoding="utf-8")
        assert "## Glion 120-Tick Longitudinal Endurance & Zero-Forgetting Audit" in readme
        assert "## Glion Comparative Leaderboard & Pareto Frontier" in readme
        assert "## Glion Adversarial & Security Stress Audit" in readme
        assert "## Glion v7.1.0 Autonomous Growth & Open-Ended World Audit" in readme
        assert "## Glion v7.1.0 Multi-Agent Society & Peer Quorum Audit" in readme
        assert "## Glion v7.1.0 Networked HTTP Mesh & Self-Healing Sync Audit" in readme
        assert "## Glion v7.1.0 Inner Theater, Subconscious Lake & Purpose-Aligned Intuition Audit" in readme
        assert "## Glion v7.1.0 Deliberative World, Subconscious Persistence & Sleep Compression Audit" in readme
        assert "## Glion v7.1.0 Multi-Modal Sensory Cortices, Binding & Output Router Audit" in readme
        assert "## Glion v7.1.0 Unified Living Organism Audit" in readme
        assert "## Glion v7.1.0 Model-Avatar ('Iron Man Suit') & Shared World Intelligence Amplification Audit" in readme
        assert "## Glion v7.1.0 Live Networked Docking, Co-Adaptation & Signed Affinity Passport Audit" in readme
        assert "## Glion v7.1.0 Grand Unification: Multi-World Portal Mobility Audit" in readme
        assert "## Glion v7.1.0 Exo-Intelligent Architecture & Adaptive Nested Russian-Doll Audit" in readme
        assert "## Glion v7.1.0 Continuous Evolution & Learning-Completed-Through-Creation Audit" in readme
        assert "## Glion v7.1.0 Theory <-> Practice Mastery & Expansion/Contraction Fictional Sandbox Audit" in readme
        assert "## Glion v7.1.0 Unified Creative Exo-Mind Audit" in readme
        assert "## Glion v7.1.0 2D Rigid-Body Physics & Sim-to-Real Locomotion Audit" in readme
        assert "## Glion v7.1.0 Topological Navigation & Locomotion Isomorphism Audit" in readme
        assert "## Glion v7.1.0 Stained-Glass Sphere 3D World & Multi-Channel Avatar Audit" in readme
        assert "## Glion v7.1.0 Multi-Sphere Social Resonance & Optical Decoding Audit" in readme
        assert "## Glion v7.1.0 Jigsaw Worldview, Bio-Morphological Curriculum & 18-Species Underwater Ecosystem Audit" in readme
        assert "## Glion v7.1.0 Acorn-to-Oak Fractal Morphogenesis & Multi-Year Sharded SQLite3 Vault Audit" in readme
        assert "## Glion v7.1.0 Worldview Perspective & Spiral Re-Interpretation Audit" in readme
        assert "## Glion v7.1.0 Inside-Outside Dialectical Philosophy Engine Audit (Brick 100 Milestone)" in readme
        assert "## Glion v7.1.0 Clearing of Being (Aporia Sanctuary) Philosophical World Audit" in readme
        assert "## Glion v7.1.0 Full Philosophical Spectrum Audit (Phronesis Commons & Narrative Identity)" in readme
        assert "## Glion v7.1.0 Unified 5-Engine Philosophical Spectrum Synthesis Audit" in readme
        assert "## Glion v7.1.0 SQLite3 Knowledge Taxonomy Library & Multi-Glion Symposium Audit" in readme
        assert "## Glion v7.1.0 Autonomous Taxonomogenesis & Intergenerational Apprenticeship Audit" in readme
        assert "## Glion v7.1.0 Cultural Ratchet Academy & Constitutional Reconciliation Audit" in readme
        assert "## Glion v7.1.0 Inter-Academy Rosetta Federation & Epistemic Immune Audit" in readme
        assert "## Glion v7.1.0 Living Civilization Compound-Shock Stress Test Audit (Brick 120 Milestone)" in readme
        assert "## Glion v7.1.0 Living Codex Corpus, Anti-Dogma ?X, Opposition Grammar & Ninefold Kernel Audit (Bricks 122–125)" in readme
        assert "## Glion v7.1.0 Grand Spiral Return & Autobiographical Closure Audit (Bricks 127–144)" in readme
        assert "## Glion v7.1.0 Artificial Life Biosphere Audit (Bricks 145–150)" in readme
        assert "## Glion v7.1.0 Simulation Environment Suite Audit (Bricks 151–155)" in readme
        assert "## Glion v7.1.0 Open-Worlds Multiverse Interop Audit (Bricks 156–160)" in readme
        assert "## Glion v7.1.0 Wayfarer Commons Extended-Run & Shell Federation Audit (Bricks 161–164)" in readme
        assert "## Glion v7.1.0 Wayfarer Resident, HTTP Daemon & Cross-World Visits Audit (Bricks 165–168)" in readme
        assert "## Glion v7.1.0 Federated Multiverse Rehearsal, Longitudinal Editions & 4-World Mesh Audit (Bricks 169–172)" in readme
        assert "## Glion v7.1.0 Byzantine Mesh Recovery, Turnkey Ops Bundle & Disaster Recovery Audit (Bricks 173–176)" in readme
        assert "## Glion v7.1.0 Cross-World Cultural Co-Evolution, Constitutional Treaty Council & Lineage Audit (Bricks 177–180)" in readme
        assert "## Glion v7.1.0 Multiverse Capstone: Live Civilization Epoch & 5-Protocol Conformance Audit (Bricks 181–183, 200 Suites)" in readme
        assert "## Glion v7.1.0 Base-Networks: TriNet, Circadian Sleep Consolidation & Involute Unit 0 Audit (Bricks 184–187)" in readme

        manifest = json.loads((out_dir / "glion_release_manifest.json").read_text(encoding="utf-8"))
        assert manifest["version"] == "7.1.0"
        assert "CHANGELOG.md" in manifest["files_sha256"]

        ok, detail = GlionReleasePackager.verify_release(out_dir, signing_secret="glion_v5_1_release_key")
        assert ok is True and detail == "release_integrity_verified"
        print(
            f"[PASS] Glion {summary.version} Turnkey HF Bundle: version={summary.version}, "
            f"endurance={summary.endurance_ticks} ticks, "
            f"hybrid_acc={summary.hybrid_composite_accuracy:.1%}, adv={summary.adversarial_passed}/4, "
            f"packages={len(GlionReleasePackager.PACKAGE_DIRS)}, audit={detail}"
        )

    print("All Glion 7.1.0 Release Freeze checks passed.")


if __name__ == "__main__":
    main()
