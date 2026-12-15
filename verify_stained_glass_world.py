"""Verification Suite 105: Brick 87 — Kinematic 3D World, Rolling Sphere Avatar & Rotating Stained-Glass Tetrahedron."""

from __future__ import annotations

from model_avatar import StainedGlassSphereWorld


def main() -> None:
    rep = StainedGlassSphereWorld().run_embodied_tour()

    for row in rep.activity_rows:
        print(
            f"  - S{row['step']} {row['location_id']:20s} ({row['room_kind']:14s}) | "
            f"dist={row['travel_distance']:5.2f} roll={row['sphere_roll_rad']:5.2f}rad | "
            f"chan={row['channel_used']:13s} | hex={row['projected_hex']} face={row['dominant_face']} "
            f"patterns={list(row['active_patterns'])}"
        )

    assert len(rep.rooms_visited) == 6
    assert rep.total_travel_distance > 35.0
    assert rep.total_sphere_roll_rad > 70.0
    assert rep.distinct_projections_emitted >= 4
    assert set(rep.channels_exercised) == {"chat_text", "document_text", "code_sandbox", "audio", "visual"}
    assert set(rep.generated_modalities) == {"chat_text", "document_text", "code", "audio", "visual"}
    assert rep.code_sandbox_passed is True
    assert rep.unsafe_code_vetoed >= 1
    assert rep.engrams_stored == 5
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 87 Stained-Glass Sphere 3D World (Suite 105): "
        f"rooms={len(set(rep.rooms_visited))}/5, dist={rep.total_travel_distance:.2f}u "
        f"(roll={rep.total_sphere_roll_rad:.2f}rad), distinct_projections={rep.distinct_projections_emitted}/5, "
        f"channels=5/5, code_sandbox={rep.code_sandbox_passed}, unsafe_vetoed={rep.unsafe_code_vetoed}, "
        f"truth_leaks=0, leaks=0"
    )


if __name__ == "__main__":
    main()
