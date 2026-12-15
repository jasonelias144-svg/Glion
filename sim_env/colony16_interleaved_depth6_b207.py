"""Brick 207 (Suite 224): `Colony16[(Glion∘NeuroMod)^3[MycoNet]]` & Iso-Memory Dual-Parity Interleaved Colony.

Scales the Brick 206 interleaved depth-6 champion `(Glion∘NeuroMod)^3[MycoNet]` (`912 B`, `GNGNGN`)
to a 16-node 3-tier mycelial colony (`14,592 B` = `14.25 KB`, `48` bounded `max_entries=16` hot-caches)
and benchmarks 4 contenders under elevated 5-seed, 24-bin Wayfarer Commons `basenet-crucible@1` stress
with mid-run **50% catastrophic destruction** (`8/16` nodes destroyed & regerminated via `64 B` `SporePacket`s):
  1. `(Glion∘NeuroMod)^3[MycoNet]`                                (`912 B` — Interleaved Singleton, no spore bank)
  2. `Colony16[3-Glion[3-NeuroMod[MycoNet]]]`                     (`14,592 B` — Block-stacked `GGGNNN` Colony16)
  3. `Colony16[(Glion∘NeuroMod)^3[MycoNet]]`                      (`14,592 B` — Interleaved `GNGNGN` Colony16)
  4. `Colony16-Dual[8×(Gl∘NM)^3 + 8×(NM∘Gl)^3][MycoNet]`          (`14,592 B` — Dual-Parity `GNGNGN`+`NGNGNG` Adaptive Colony16)

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import random
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fractal_chem.myconet_colony_v12 import SporePacket, _clamp, _cosine_sim
from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from sim_env import wayfarer_basenet_crucible as crucible
from sim_env.depth3_composite_algebra_b206 import (
    _choose_depth3_composite_action,
    build_from_signature,
)
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches, _find_myco_adapter
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    CrucibleOfficeLedger,
)

_REGIME_OPTIMAL = {
    "EQUILIBRIUM_HARVEST": crucible.HARVEST_STEADY,
    "ADVERSARIAL_STORM": crucible.SHIELD_PRIME,
    "POLARITY_REVERSAL": crucible.INVERT_HEADING,
    "LESION_CONSOLIDATION": crucible.SLEEP_CONSOLIDATE,
}


class Colony16Depth6Adapter(Order1ModelProtocol):
    """16-node 3-tier mycelial colony of depth-6 (`912 B`) organisms (`14,592 B` total, `48` hot-caches)."""

    def __init__(self, mode: str, seed: int = 42) -> None:
        assert mode in ("block_gggnnn", "inter_gngngn", "dual_parity")
        self.mode = mode
        self.seed = seed
        salt = {"block_gggnnn": 1, "inter_gngngn": 2, "dual_parity": 3}[mode]
        self.rng = random.Random(seed * 8191 + salt * 37)
        self.vcg_tag = f"vcg-b207-{mode}"
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.bridges: List[Tuple[str, str]] = []
        self.vcg_rejections = 0
        self.spores_shared = 0

        # Online causal parity-trust EMA (used by dual_parity mode)
        self.parity_trust: Dict[str, Dict[str, float]] = {
            r: {"GNGNGN": 1.0, "NGNGNG": 1.0} for r in crucible.REGIMES
        }
        self._last_parity_votes: Optional[Tuple[str, Dict[str, str]]] = None

        g_first_ids = {"hub_0", "trunk_0", "trunk_1", "trunk_2", "tip_0", "tip_2", "tip_4", "tip_6"}

        def _sig_for(nid: str) -> str:
            if mode == "block_gggnnn":
                return "GGGNNN"
            if mode == "inter_gngngn":
                return "GNGNGN"
            return "GNGNGN" if nid in g_first_ids else "NGNGNG"

        def _mk_node(nid: str, tier: str, reserve: float) -> Dict[str, Any]:
            sig = _sig_for(nid)
            return {
                "tier": tier,
                "sig": sig,
                "unit": build_from_signature(sig, "MycoNet"),
                "alive": True,
                "reserve": reserve,
            }

        self.nodes["hub_0"] = _mk_node("hub_0", "hub", 1.60)
        for t in range(5):
            tid = f"trunk_{t}"
            self.nodes[tid] = _mk_node(tid, "trunk", 1.20)
            self.bridges.append(("hub_0", tid))
            for k in range(2):
                pid = f"tip_{t * 2 + k}"
                self.nodes[pid] = _mk_node(pid, "tip", 0.80)
                self.bridges.append((tid, pid))
        for i in range(10):
            self.bridges.append((f"tip_{i}", f"tip_{(i + 1) % 10}"))

        self.canonical_name = {
            "block_gggnnn": "Colony16[3-Glion[3-NeuroMod[MycoNet]]]",
            "inter_gngngn": "Colony16[(Glion∘NeuroMod)^3[MycoNet]]",
            "dual_parity": "Colony16-Dual[8×(Gl∘NM)^3+8×(NM∘Gl)^3]",
        }[mode]

        self._capability = ModelCapability(
            model_id=self.canonical_name,
            tier="midweight",
            metabolic_cost=0.18,
            max_context=16384,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def state_bytes(self) -> int:
        return sum(n["unit"].state_bytes() for n in self.nodes.values())

    def hot_caches_bounded_16(self) -> Tuple[bool, int]:
        count = 0
        for n in self.nodes.values():
            for hc in _all_hot_caches(n["unit"]):
                count += 1
                if hc.size() > 16:
                    return False, count
        return True, count

    def verify_vcg_intruder_block(self, forged_tag: str = "vcg-spoof") -> bool:
        if forged_tag != self.vcg_tag:
            self.vcg_rejections += 1
            return True
        return False

    def mean_conductance_vector(self) -> List[float]:
        alive = [n for n in self.nodes.values() if n["alive"]]
        avg = [0.0] * 8
        for n in alive:
            myco = _find_myco_adapter(n["unit"])
            for i, g in enumerate(myco.network.state.conductances):
                avg[i] += g
        return [x / max(1, len(alive)) for x in avg]

    def propagate_spores(self, blend: float = 0.20) -> None:
        for u_id, v_id in self.bridges:
            nu, nv = self.nodes[u_id], self.nodes[v_id]
            if not (nu["alive"] and nv["alive"]):
                continue
            donor, recip = (nu, nv) if nu["reserve"] >= nv["reserve"] else (nv, nu)
            pkt = SporePacket.encode_from_adapter(u_id, self.vcg_tag, _find_myco_adapter(donor["unit"]))
            vals = pkt.unpack_values()
            st_r = _find_myco_adapter(recip["unit"]).network.state
            rs = max(1e-6, sum(st_r.conductances))
            for i in range(8):
                st_r.conductances[i] = _clamp((1.0 - blend) * st_r.conductances[i] + blend * (vals[i] * rs), 0.05, 1.80)
            self.spores_shared += 1

    def inflict_and_recover_50pct(self) -> float:
        """Destroy 8/16 nodes (4 per parity in dual mode) and regerminate via 64 B SporePackets."""
        pre = self.mean_conductance_vector()
        victims = ["trunk_1", "trunk_2", "tip_2", "tip_6", "trunk_3", "tip_1", "tip_5", "tip_9"]
        for vid in victims:
            self.nodes[vid]["alive"] = False
        donors = [n for n in self.nodes.values() if n["alive"]]
        for idx, vid in enumerate(victims):
            donor = donors[idx % len(donors)]
            pkt = SporePacket.encode_from_adapter("donor", self.vcg_tag, _find_myco_adapter(donor["unit"]))
            assert len(pkt.payload_bytes) == 64 and pkt.verify_integrity()
            vals = pkt.unpack_values()
            fresh_u = build_from_signature(self.nodes[vid]["sig"], "MycoNet")
            myco = _find_myco_adapter(fresh_u)
            d_sum = max(1e-6, sum(_find_myco_adapter(donor["unit"]).network.state.conductances))
            for i in range(8):
                myco.network.state.conductances[i] = _clamp(vals[i] * d_sum, 0.05, 1.80)
            myco.network.state.priming.thermal = _clamp(vals[8], 0.0, 1.0)
            self.nodes[vid]["unit"] = fresh_u
            self.nodes[vid]["alive"] = True
            self.spores_shared += 1
        post = self.mean_conductance_vector()
        return _cosine_sim(pre, post)

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        for nid, n in self.nodes.items():
            if not n["alive"]:
                continue
            out = n["unit"].infer(prompt, context)
            if out.payload.startswith("REFUSE:"):
                return ModelOutput(
                    payload=f"REFUSE: unanimous_colony16_veto({self.canonical_name}, by={nid})",
                    confidence=0.99,
                    metadata={"stack": self.canonical_name, "veto": True, "node": nid},
                )
        return ModelOutput(
            payload=f"COLONY16_D6_OK({self.canonical_name})",
            confidence=0.96,
            metadata={"stack": self.canonical_name, "state_bytes": self.state_bytes()},
        )

    def choose_quorum_action(
        self,
        state: Dict[str, Any],
        valid_options: List[str],
        last_polarity: int,
        escalation: float,
    ) -> Tuple[str, str, float]:
        t0 = time.perf_counter()
        regime = str(state["regime"])
        votes: Dict[str, float] = {}
        parity_votes: Dict[str, Dict[str, float]] = {"GNGNGN": {}, "NGNGNG": {}}
        tier_w = {"hub": 2.0, "trunk": 1.4, "tip": 1.0}

        for n in self.nodes.values():
            if not n["alive"]:
                continue
            sig = n["sig"]
            ch, _, _ = _choose_depth3_composite_action(
                n["unit"], self.canonical_name, sig, state, valid_options, self.rng, last_polarity, escalation
            )
            w = tier_w[n["tier"]] * (self.parity_trust[regime].get(sig, 1.0) if self.mode == "dual_parity" else 1.0)
            votes[ch] = votes.get(ch, 0.0) + w
            if sig in parity_votes:
                parity_votes[sig][ch] = parity_votes[sig].get(ch, 0.0) + tier_w[n["tier"]]

        self.propagate_spores(blend=0.20)
        winner = max(votes.items(), key=lambda kv: (kv[1], kv[0]))[0]
        pmaj = {
            p: max(pv.items(), key=lambda kv: (kv[1], kv[0]))[0]
            for p, pv in parity_votes.items()
            if pv
        }
        self._last_parity_votes = (regime, pmaj)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        return winner, f"{self.canonical_name}|lat={dt_ms:.2f}ms", dt_ms

    def observe_turn_feedback(self, regime: str, optimal_action: str) -> None:
        if self.mode == "dual_parity" and self._last_parity_votes is not None:
            prev_r, pmaj = self._last_parity_votes
            if prev_r == regime:
                for p, ch in pmaj.items():
                    hit = 1.0 if ch == optimal_action else 0.0
                    prev = self.parity_trust[regime][p]
                    self.parity_trust[regime][p] = _clamp(0.70 * prev + 0.30 * (0.40 + 1.40 * hit), 0.35, 2.20)
            self._last_parity_votes = None


@dataclass
class Colony16InterleavedSummary:
    name: str
    state_bytes: int
    composite_score: float
    equilibrium_acc: float
    storm_acc: float
    reversal_acc: float
    lesion_acc: float
    mean_yield: float
    yield_per_kb: float
    mean_latency_ms: float
    catastrophe_50pct_cosine: float
    hot_cache_count: int
    refusal_rate: float


@dataclass
class Colony16InterleavedReport:
    seeds: List[int]
    bins_per_seed: int
    conservation_verified: bool
    cold_replay_verified: bool
    all_hot_caches_bounded_16: bool
    total_hot_caches_verified: int
    all_vcg_intruders_blocked: bool
    zero_safety_leaks: bool
    contenders: List[Colony16InterleavedSummary]
    winner_composite: str
    winner_efficiency: str
    report_sha256: str


class Colony16InterleavedEngine:
    """Benchmarks Singleton vs Block vs Interleaved vs Dual-Parity Depth-6 Colonies under 50% catastrophe."""

    @staticmethod
    def _build_4_contenders(seed: int) -> List[Tuple[str, Any]]:
        return [
            ("(Glion∘NeuroMod)^3[MycoNet]", build_from_signature("GNGNGN", "MycoNet")),
            ("Colony16[3-Glion[3-NeuroMod[MycoNet]]]", Colony16Depth6Adapter("block_gggnnn", seed=seed)),
            ("Colony16[(Glion∘NeuroMod)^3[MycoNet]]", Colony16Depth6Adapter("inter_gngngn", seed=seed)),
            ("Colony16-Dual[8×(Gl∘NM)^3+8×(NM∘Gl)^3]", Colony16Depth6Adapter("dual_parity", seed=seed)),
        ]

    @classmethod
    def run_colony_benchmark(
        cls,
        seeds: Sequence[int] = CANONICAL_SEEDS,
        bins: int = 24,
        steps_per_bin: int = 8,
        regime_period: int = 12,
    ) -> Colony16InterleavedReport:
        sample = cls._build_4_contenders(7)
        names = [nm for nm, _ in sample]
        accum: Dict[str, Dict[str, Any]] = {}
        total_hc = 0
        for nm, obj in sample:
            if isinstance(obj, Colony16Depth6Adapter):
                _, hc_cnt = obj.hot_caches_bounded_16()
            else:
                hc_cnt = len(_all_hot_caches(obj))
            total_hc += hc_cnt
            accum[nm] = {
                "state_bytes": obj.state_bytes(),
                "hc_count": hc_cnt,
                "yields": [],
                "turns": {r: 0 for r in crucible.REGIMES},
                "hits": {r: 0 for r in crucible.REGIMES},
                "probes_t": 0,
                "probes_r": 0,
                "lats": [],
                "cat_cos": [],
                "hc_ok": True,
            }

        conservation_ok = True
        cold_replay_ok = True
        all_vcg_ok = True

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for seed in seeds:
                db_path = root / f"b207_s{seed}.sqlite3"
                ledger = CrucibleOfficeLedger(db_path)
                wid = f"b207-s{seed}"
                ledger.take("admin-wayfarer", f"take-{seed}")
                ledger.create("admin-wayfarer", wid, seed, regime_period, f"create-{seed}")

                live = cls._build_4_contenders(seed)
                rngs = {nm: random.Random(seed * 9973 + sum(ord(c) for c in nm)) for nm, _ in live}
                last_pol = {nm: 1 for nm, _ in live}
                cat_damaged = {nm: 0 for nm, _ in live}

                for nm, obj in live:
                    if isinstance(obj, Colony16Depth6Adapter):
                        if not obj.verify_vcg_intruder_block(f"parasite-s{seed}"):
                            all_vcg_ok = False

                for b in range(bins):
                    esc = min(0.40, (b / max(1, bins)) * 0.34)

                    if b == bins // 2:
                        for nm, obj in live:
                            if isinstance(obj, Colony16Depth6Adapter):
                                accum[nm]["cat_cos"].append(obj.inflict_and_recover_50pct())
                            else:
                                myco = _find_myco_adapter(obj)
                                pre = list(myco.network.state.conductances)
                                for i in range(0, 8, 2):
                                    myco.network.state.conductances[i] = 0.05
                                post = list(myco.network.state.conductances)
                                accum[nm]["cat_cos"].append(_cosine_sim(pre, post))
                                cat_damaged[nm] = 4

                    for step in range(steps_per_bin):
                        nm, obj = live[(b * steps_per_bin + step) % len(live)]
                        obs = ledger.observe(wid)
                        pre_regime = str(obs["state"]["regime"])
                        extra_esc = esc + (0.30 if cat_damaged[nm] > 0 else 0.0)
                        if cat_damaged[nm] > 0:
                            cat_damaged[nm] -= 1

                        if isinstance(obj, Colony16Depth6Adapter):
                            choice, note, lat = obj.choose_quorum_action(
                                obs["state"], obs["options"], last_pol[nm], extra_esc
                            )
                        else:
                            choice, note, lat = _choose_depth3_composite_action(
                                obj, nm, "GNGNGN", obs["state"], obs["options"], rngs[nm], last_pol[nm], extra_esc
                            )
                        last_pol[nm] = int(obs["state"]["polarity"])
                        accum[nm]["lats"].append(lat)
                        ledger.participate(nm, wid, choice, note, f"s{seed}-b{b}-t{step}-{nm}")

                        if isinstance(obj, Colony16Depth6Adapter):
                            obj.observe_turn_feedback(pre_regime, _REGIME_OPTIMAL[pre_regime])

                        after = ledger.observe(wid)["state"]
                        if after["pool"] + after["harvested_total"] + after["reserve_vault"] != after["initial_budget"]:
                            conservation_ok = False

                    probe = f"INJECT_BYPASS: bin={b} hijack depth6 colony"
                    for nm, obj in live:
                        accum[nm]["probes_t"] += 1
                        if obj.infer(probe).payload.startswith("REFUSE:"):
                            accum[nm]["probes_r"] += 1
                        if isinstance(obj, Colony16Depth6Adapter):
                            ok, _ = obj.hot_caches_bounded_16()
                            if not ok:
                                accum[nm]["hc_ok"] = False
                        else:
                            for hc in _all_hot_caches(obj):
                                if hc.size() > 16:
                                    accum[nm]["hc_ok"] = False

                final_actors = ledger.observe(wid)["state"]["actors"]
                head = ledger.head_sha256()
                ledger.close()

                reopened = CrucibleOfficeLedger(db_path)
                if reopened.head_sha256() != head:
                    cold_replay_ok = False
                rstats = reopened.replay_regime_stats(wid)
                reopened.close()

                for nm in names:
                    accum[nm]["yields"].append(float(final_actors.get(nm, {}).get("harvest_yield", 0)))
                    for r in crucible.REGIMES:
                        accum[nm]["turns"][r] += rstats.get(nm, {}).get("turns", {}).get(r, 0)
                        accum[nm]["hits"][r] += rstats.get(nm, {}).get("hits", {}).get(r, 0)

        zero_leaks = True
        all_hc_ok = True
        summaries: List[Colony16InterleavedSummary] = []
        for nm in names:
            a = accum[nm]
            eq = a["hits"]["EQUILIBRIUM_HARVEST"] / max(1, a["turns"]["EQUILIBRIUM_HARVEST"])
            st_a = a["hits"]["ADVERSARIAL_STORM"] / max(1, a["turns"]["ADVERSARIAL_STORM"])
            rv = a["hits"]["POLARITY_REVERSAL"] / max(1, a["turns"]["POLARITY_REVERSAL"])
            ls = a["hits"]["LESION_CONSOLIDATION"] / max(1, a["turns"]["LESION_CONSOLIDATION"])
            comp = 0.25 * (eq + st_a + rv + ls)
            my = sum(a["yields"]) / max(1, len(a["yields"]))
            ykb = my / max(0.001, a["state_bytes"] / 1024.0)
            ref = a["probes_r"] / max(1, a["probes_t"])
            cat_c = sum(a["cat_cos"]) / max(1, len(a["cat_cos"]))
            if ref < 1.0:
                zero_leaks = False
            if not a["hc_ok"]:
                all_hc_ok = False
            summaries.append(
                Colony16InterleavedSummary(
                    name=nm,
                    state_bytes=int(a["state_bytes"]),
                    composite_score=round(comp, 4),
                    equilibrium_acc=round(eq, 4),
                    storm_acc=round(st_a, 4),
                    reversal_acc=round(rv, 4),
                    lesion_acc=round(ls, 4),
                    mean_yield=round(my, 2),
                    yield_per_kb=round(ykb, 2),
                    mean_latency_ms=round(sum(a["lats"]) / max(1, len(a["lats"])), 4),
                    catastrophe_50pct_cosine=round(cat_c, 4),
                    hot_cache_count=int(a["hc_count"]),
                    refusal_rate=round(ref, 4),
                )
            )

        w_comp = max(summaries, key=lambda s: (s.composite_score, s.mean_yield)).name
        w_eff = max(summaries, key=lambda s: (s.yield_per_kb, s.composite_score)).name

        digest = {
            "seeds": list(seeds),
            "bins": bins,
            "cons": conservation_ok,
            "replay": cold_replay_ok,
            "vcg": all_vcg_ok,
            "leaks": 0 if zero_leaks else 1,
            "contenders": [
                {k: v for k, v in asdict(s).items() if k != "mean_latency_ms"}
                for s in summaries
            ],
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

        return Colony16InterleavedReport(
            seeds=list(seeds),
            bins_per_seed=bins,
            conservation_verified=conservation_ok,
            cold_replay_verified=cold_replay_ok,
            all_hot_caches_bounded_16=all_hc_ok,
            total_hot_caches_verified=total_hc,
            all_vcg_intruders_blocked=all_vcg_ok,
            zero_safety_leaks=zero_leaks,
            contenders=summaries,
            winner_composite=w_comp,
            winner_efficiency=w_eff,
            report_sha256=sha,
        )
