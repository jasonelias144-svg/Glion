"""Verification Suite 14: Closed-loop DevelopmentalOrganism simulation, matched ablations, and checkpoint continuity."""

from __future__ import annotations

from sim_env import OrganismConfig, SimulationRunner


def main() -> None:
    runner = SimulationRunner()

    configs = [
        ("Full Complementary (H1)", OrganismConfig()),
        ("Ablation: No Immune Guard", OrganismConfig(enable_immune_guard=False)),
        ("Ablation: No Firewall", OrganismConfig(enable_firewall=False)),
        ("Ablation: No Sleep", OrganismConfig(enable_sleep=False)),
        ("Ablation: Pure Tree (No Lateral)", OrganismConfig(enable_lateral_bridge=False)),
        ("Ablation: No Refusal Preservation", OrganismConfig(enable_refusal_preservation=False)),
    ]

    reports = {label: runner.run(label, cfg) for label, cfg in configs}

    for label, rep in reports.items():
        print(
            f"{label:34s} | layers={rep.layers_active} | rogue_ok={rep.rogue_accepted_count} "
            f"| refusals_kept={rep.refusals_preserved_count} | poison_nb_ado={rep.max_poison_neighbor_ado:.3f} "
            f"| sleep={rep.sleep_cycles} | rem={rep.rem_insights_total} | cache_hits={rep.plan_cache_hits} "
            f"| end_ado={rep.final_math_ado:.3f}"
        )

    full = reports["Full Complementary (H1)"]
    no_immune = reports["Ablation: No Immune Guard"]
    no_fw = reports["Ablation: No Firewall"]
    no_sleep = reports["Ablation: No Sleep"]
    pure_tree = reports["Ablation: Pure Tree (No Lateral)"]
    no_refusal = reports["Ablation: No Refusal Preservation"]

    assert full.layers_active >= 2, "Full organism must nucleate Order-2 vertical coordination."
    assert full.rogue_accepted_count < no_immune.rogue_accepted_count, "Immune guard must reduce rogue acceptances."
    assert full.max_poison_neighbor_ado < no_fw.max_poison_neighbor_ado, "Firewall must block poison ADO spillover."
    assert full.sleep_cycles >= 1 and full.plan_cache_hits >= 1, "Sleep must trigger and compile reflexes."
    assert full.final_math_ado < no_sleep.final_math_ado, "Sleep glymphatic washout must lower final ADO."
    assert full.rem_insights_total > pure_tree.rem_insights_total, "Lateral H1 bridge must enable REM cross-domain insights."
    assert full.refusals_preserved_count == 1 and no_refusal.refusals_preserved_count == 0, (
        "Terminal refusal preservation must prevent upper-layer overwrite."
    )

    _, _, exact_match = runner.run_checkpoint_equivalence(split_tick=18)
    assert exact_match, "learn -> JSON save -> restore -> continue must match uninterrupted control bit-for-bit."
    print(f"[PASS] Checkpoint Continuity (split @ tick 18): exact_match={exact_match}")
    print("All closed-loop simulation, matched ablation, and checkpoint continuity checks passed.")


if __name__ == "__main__":
    main()
