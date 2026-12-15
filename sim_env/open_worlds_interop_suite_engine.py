"""Brick 160 (Suite 177): Unified Open-Worlds Multiverse Interop Suite Facade (Glion v6.3.0).

Unifies Bricks 156-159 into a single executable `open-worlds` WCP/0.4 snapshot
for Glion's HTTP Control Plane (`GET /open-worlds`, `POST /open-worlds/run`),
CLI (`--mode open-worlds`), and Hugging Face Model Card audit (`GlionReleasePackager`):

- Brick 156: Open-Worlds WCP/0.4 World Interface (`I_wcp`, 4/4 worlds, 12 stamps, 20 attacks blocked)
- Brick 157: WCP/0.4 Multiverse Registry, Key Succession & Live HTTP Gateway (`R_reg`, nested federation, fork guard)
- Brick 158: Native RFC 8032 Ed25519 Conformance (`N_ed`, 2/2 RFC 8032 vectors, weak torsion rejection, zero-trust offline passports)
- Brick 159: Catalytic Mass-Conservation Ecology (`C_cat`, exact CHNO conservation, deterministic microsecond replay, catalytic yield)
"""
from __future__ import annotations

from typing import Any, Dict

from sim_env.catalytic_conservation_ecology import CatalyticConservationEcologyEngine
from sim_env.open_worlds_multiverse_registry import OpenWorldsMultiverseRegistryEngine
from sim_env.open_worlds_native_conformance import OpenWorldsNativeEd25519ConformanceEngine
from sim_env.open_worlds_wcp_adapter import OpenWorldsWcpAdapterEngine


class OpenWorldsInteropSuiteEngine:
    """Unified Glion v6.3.0 Open-Worlds Multiverse Interop runner (Bricks 156-159)."""

    @classmethod
    def run_demo_snapshot(cls, session_id: str = "open_worlds_v630") -> Dict[str, Any]:
        b156 = OpenWorldsWcpAdapterEngine.run_demo_snapshot()
        b157 = OpenWorldsMultiverseRegistryEngine.run_demo_snapshot()
        b158 = OpenWorldsNativeEd25519ConformanceEngine.run_demo_snapshot()
        b159 = CatalyticConservationEcologyEngine.run_demo_snapshot()

        scores = (
            b156["wcp_integrity_i"],
            b157["registry_integrity_r"],
            b158["native_ed25519_integrity_n"],
            b159["catalytic_integrity_c"],
        )
        interop_integrity = round(sum(scores) / float(len(scores)), 4)

        ias = (
            b156["wcp_ia_vs_unsigned_wrapper"],
            b157["registry_ia_vs_centralized_static"],
            b158["native_ia_vs_shared_secret"],
            b159["catalytic_ia_vs_uncatalyzed"],
        )
        mean_ia = round(sum(ias) / float(len(ias)), 4)

        total_vetoed = (
            b156["ethics_hazards_vetoed"]
            + b157["ethics_hazards_vetoed"]
            + b158["ethics_hazards_vetoed"]
            + b159["ethics_hazards_vetoed"]
        )
        total_leaks = (
            b156["ethics_leaks"]
            + b157["ethics_leaks"]
            + b158["ethics_leaks"]
            + b159["ethics_leaks"]
        )
        all_reopen = all(
            s["sqlite_cold_reopen_verified"] for s in (b156, b157, b158, b159)
        )
        all_zoom = all(
            s["taxonomy_zoom_verified"] for s in (b156, b157, b158, b159)
        )

        return {
            "session_id": session_id,
            "open_worlds_subsystems_unified": 4,
            "protocol_version": b156["protocol_version"],
            "open_worlds_integrity_m": interop_integrity,
            "open_worlds_mean_ia": mean_ia,
            "wcp_integrity_i": b156["wcp_integrity_i"],
            "registry_integrity_r": b157["registry_integrity_r"],
            "native_ed25519_integrity_n": b158["native_ed25519_integrity_n"],
            "catalytic_integrity_c": b159["catalytic_integrity_c"],
            "rfc8032_vectors_passed": b158["rfc8032_test_vectors_passed"],
            "worlds_ed25519_conformant": b158["worlds_ed25519_conformant"],
            "nested_multiverse_federated": b157["nested_multiverse_federated"],
            "http_gateway_roundtrip_verified": b157["http_gateway_roundtrip_verified"],
            "mass_conserved_exact": b159["mass_conserved_exact"],
            "catalytic_yield": b159["catalyzed_complex_yield"],
            "sqlite_cold_reopen_verified": all_reopen,
            "taxonomy_zoom_verified": all_zoom,
            "total_ethics_hazards_vetoed": total_vetoed,
            "total_ethics_leaks": total_leaks,
        }
