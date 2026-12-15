"""HMAC-SHA256 signed checkpoint persistence for Glion's SubconsciousMemoryLake and IntuitionEngine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem.socket_security_guard import SocketSecurityGuard
from inner_theater.intuition_engine import IntuitionEngine
from inner_theater.memory_engram import MemoryEngram
from inner_theater.subconscious_lake import SubconsciousMemoryLake


class SubconsciousCheckpointStore:
    """Serializes, HMAC-signs, verifies, and restores Glion's submerged engrams and intuition priors."""

    SCHEMA_VERSION = "1.0"

    @classmethod
    def export_mind_snapshot(
        cls,
        lake: SubconsciousMemoryLake,
        intuition: IntuitionEngine,
    ) -> Dict[str, Any]:
        """Export deterministic JSON-serializable snapshot of submerged engrams, links, and priors."""
        engrams_list: List[Dict[str, Any]] = []
        for eid in sorted(lake._engrams.keys()):
            e = lake._engrams[eid]
            engrams_list.append(
                {
                    "engram_id": e.engram_id,
                    "label": e.label,
                    "attributes": list(e.attributes),
                    "associations": list(e.associations),
                    "salience": e.salience,
                    "focal_point": list(e.focal_point),
                }
            )

        # Canonical undirected associative edges (src < dst)
        edges: List[List[Any]] = []
        seen: set[Tuple[str, str]] = set()
        for src in sorted(lake._links.keys()):
            for dst, weight in sorted(lake._links[src].items()):
                pair = (src, dst) if src < dst else (dst, src)
                if pair not in seen:
                    seen.add(pair)
                    edges.append([pair[0], pair[1], round(float(weight), 4)])

        priors = {k: round(float(v), 4) for k, v in sorted(intuition._significance_prior.items())}
        return {
            "schema_version": cls.SCHEMA_VERSION,
            "engrams": engrams_list,
            "links": edges,
            "significance_priors": priors,
        }

    @classmethod
    def restore_mind_snapshot(
        cls,
        snapshot: Dict[str, Any],
        lake: SubconsciousMemoryLake,
        intuition: IntuitionEngine,
    ) -> None:
        """Restore submerged engrams, associative links, and learned intuition priors."""
        for item in snapshot.get("engrams", []):
            fp = item.get("focal_point", [0.5, 0.5, 0.7])
            lake.store_engram(
                MemoryEngram(
                    engram_id=str(item["engram_id"]),
                    label=str(item["label"]),
                    attributes=tuple(str(a) for a in item.get("attributes", [])),
                    associations=tuple(str(a) for a in item.get("associations", [])),
                    salience=float(item.get("salience", 0.5)),
                    focal_point=(float(fp[0]), float(fp[1]), float(fp[2])),
                )
            )
        for edge in snapshot.get("links", []):
            src, dst, weight = str(edge[0]), str(edge[1]), float(edge[2])
            if src in lake._engrams and dst in lake._engrams:
                lake.link_engrams(src, dst, weight=weight)
        for eid, prior in snapshot.get("significance_priors", {}).items():
            intuition._significance_prior[str(eid)] = float(prior)

    @classmethod
    def save_checkpoint(
        cls,
        path: str | Path,
        payload: Dict[str, Any],
        signing_secret: Optional[str] = None,
    ) -> Path:
        """Write a JSON checkpoint to disk with optional HMAC-SHA256 signature."""
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        to_write = (
            SocketSecurityGuard.sign_checkpoint(payload, signing_secret)
            if signing_secret
            else dict(payload)
        )
        out.write_text(json.dumps(to_write, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return out

    @classmethod
    def load_checkpoint(
        cls,
        path: str | Path,
        signing_secret: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read and cryptographically verify a JSON checkpoint from disk."""
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        if signing_secret is not None:
            if not SocketSecurityGuard.verify_checkpoint(raw, signing_secret):
                raise ValueError("Subconscious checkpoint HMAC integrity check failed.")
        return raw
