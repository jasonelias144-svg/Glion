"""Verification Suite 111: Brick 93 — 18-Species, 37-Agent Lightweight Glion Underwater Ecosystem & Boids Schooling."""

from __future__ import annotations

from model_avatar import OceanEcosystemWorld


def main() -> None:
    rep = OceanEcosystemWorld().run_ecosystem_simulation(ticks=40)

    for s in rep.tick_samples:
        print(
            f"  - T{s['tick']:2d} | fish_polarization={s['fish_school_polarization']:.3f} "
            f"spread={s['fish_school_spread_m']:5.2f}m | dolphin_pod={s['dolphin_pod_distance_m']:5.2f}m | "
            f"agents={s['active_agents']} | evasions={s['total_evasions']} | forage={s['total_forage_events']}"
        )

    assert rep.unique_species_count == 18
    assert rep.total_glion_agents == 37
    assert rep.final_school_polarization > rep.initial_school_polarization
    assert rep.final_school_polarization > 0.85
    assert rep.species_extinct == 0
    assert rep.forage_events_total >= 10
    assert rep.ecological_hazards_vetoed == 2
    assert rep.engrams_stored == 3
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 93 18-Species Underwater Glion Ecosystem (Suite 111): "
        f"species={rep.unique_species_count}, glion_agents={rep.total_glion_agents}, "
        f"fish_pol={rep.initial_school_polarization:.3f}->{rep.final_school_polarization:.3f} (+{rep.polarization_gain:.3f}), "
        f"spread={rep.initial_school_spread_m:.2f}m->{rep.final_school_spread_m:.2f}m, "
        f"dolphin_pod={rep.dolphin_pod_cohesion_final_m:.2f}m, evasions={rep.predator_evasions_executed}, "
        f"forage={rep.forage_events_total}, vetoed={rep.ecological_hazards_vetoed}/2, extinct=0, truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
