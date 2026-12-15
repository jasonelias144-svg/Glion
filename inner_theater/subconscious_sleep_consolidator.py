"""Subconscious Sleep Consolidation: synaptic pruning of low-utility engrams and cluster compression into Archetype Engrams."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

from inner_theater.intuition_engine import IntuitionEngine
from inner_theater.memory_engram import MemoryEngram
from inner_theater.subconscious_lake import SubconsciousMemoryLake


@dataclass(frozen=True)
class SleepConsolidationReport:
    """Summary of one biological sleep washout & archetype compression cycle."""

    engrams_before: int
    engrams_after: int
    pruned_ids: Tuple[str, ...]
    archetypes_created: Tuple[str, ...]
    raw_engrams_compressed: int
    compression_ratio_pct: float


class SubconsciousSleepConsolidator:
    """Prunes stale low-significance engrams and distills domain clusters into high-salience Archetype Engrams.

    Prevents unbounded memory lake bloat across long open-ended runs while
    preserving—and sharpening—associative recall and purpose-aligned intuition.
    """

    @staticmethod
    def _retention_utility(engram: MemoryEngram, prior: float) -> float:
        return 0.65 * prior + 0.35 * engram.salience

    @staticmethod
    def _primary_cluster_key(engram: MemoryEngram) -> str:
        if engram.associations:
            return engram.associations[0].lower()
        if engram.attributes:
            return engram.attributes[0].lower()
        return "general"

    @classmethod
    def _remove_engram(cls, lake: SubconsciousMemoryLake, intuition: IntuitionEngine, eid: str) -> None:
        lake._engrams.pop(eid, None)
        lake._buoyancy.pop(eid, None)
        lake._links.pop(eid, None)
        for nbr_map in lake._links.values():
            nbr_map.pop(eid, None)
        intuition._intuition_buoyancy.pop(eid, None)
        intuition._significance_prior.pop(eid, None)

    @classmethod
    def consolidate(
        cls,
        lake: SubconsciousMemoryLake,
        intuition: IntuitionEngine,
        prune_threshold: float = 0.48,
        cluster_min_size: int = 3,
    ) -> SleepConsolidationReport:
        """Execute a full sleep cycle: prune low-utility noise, compress clusters into archetypes, and wash out buoyancy."""
        before_count = lake.engram_count
        pruned_ids: List[str] = []

        # 1. Synaptic pruning of stale / low-utility non-archetype engrams
        for eid in sorted(list(lake._engrams.keys())):
            if eid.startswith("archetype_"):
                continue
            engram = lake._engrams[eid]
            prior = intuition.significance_prior(eid)
            if cls._retention_utility(engram, prior) < prune_threshold:
                cls._remove_engram(lake, intuition, eid)
                pruned_ids.append(eid)

        # 2. Group remaining non-archetype engrams by primary cluster key
        clusters: Dict[str, List[str]] = defaultdict(list)
        for eid in sorted(lake._engrams.keys()):
            if eid.startswith("archetype_"):
                continue
            key = cls._primary_cluster_key(lake._engrams[eid])
            clusters[key].append(eid)

        archetypes_created: List[str] = []
        raw_compressed = 0

        for cluster_key, member_ids in sorted(clusters.items()):
            if len(member_ids) < cluster_min_size:
                continue

            members = [lake._engrams[eid] for eid in member_ids]
            member_set: Set[str] = set(member_ids)

            # Extract invariant attributes appearing in >= 2 members (or all if small)
            attr_counts: Counter[str] = Counter()
            assoc_set: Set[str] = set()
            external_links: Dict[str, float] = {}
            fx_sum = fy_sum = fp_sum = 0.0
            max_salience = 0.0
            max_prior = 0.55

            for m in members:
                for a in m.attributes:
                    attr_counts[a.lower()] += 1
                for assoc in m.associations:
                    assoc_set.add(assoc.lower())
                fx_sum += m.focal_point[0]
                fy_sum += m.focal_point[1]
                fp_sum += m.focal_point[2]
                max_salience = max(max_salience, m.salience)
                max_prior = max(max_prior, intuition.significance_prior(m.engram_id))
                for nbr, w in lake._links.get(m.engram_id, {}).items():
                    if nbr not in member_set:
                        external_links[nbr] = max(external_links.get(nbr, 0.0), w)

            core_attrs = tuple(
                sorted(
                    {cluster_key}
                    | {a for a, cnt in attr_counts.items() if cnt >= 2}
                )
            )
            n = len(members)
            arch_id = f"archetype_{cluster_key}"
            arch_salience = round(min(0.98, max_salience + 0.05), 4)
            arch_prior = round(min(0.98, max_prior + 0.06), 4)
            arch_engram = MemoryEngram(
                engram_id=arch_id,
                label=f"{cluster_key} archetype ({n} consolidated patterns)",
                attributes=core_attrs,
                associations=tuple(sorted(assoc_set | {cluster_key, "archetype"})),
                salience=arch_salience,
                focal_point=(round(fx_sum / n, 3), round(fy_sum / n, 3), round(min(1.0, fp_sum / n), 3)),
            )

            # Remove compressed raw engrams and store the unified Archetype Engram
            for eid in member_ids:
                cls._remove_engram(lake, intuition, eid)
                raw_compressed += 1

            lake.store_engram(arch_engram)
            intuition._significance_prior[arch_id] = arch_prior
            for nbr, w in external_links.items():
                if nbr in lake._engrams:
                    lake.link_engrams(arch_id, nbr, weight=w)
            archetypes_created.append(arch_id)

        # 3. Biological sleep washout of residual transient buoyancy
        for eid in list(lake._buoyancy.keys()):
            lake._buoyancy[eid] *= 0.10
        for eid in list(intuition._intuition_buoyancy.keys()):
            intuition._intuition_buoyancy[eid] *= 0.10

        after_count = lake.engram_count
        comp_pct = round(((before_count - after_count) / max(1, before_count)) * 100.0, 1)

        return SleepConsolidationReport(
            engrams_before=before_count,
            engrams_after=after_count,
            pruned_ids=tuple(pruned_ids),
            archetypes_created=tuple(archetypes_created),
            raw_engrams_compressed=raw_compressed,
            compression_ratio_pct=comp_pct,
        )
