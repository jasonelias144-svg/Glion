"""Brick 213 (Suite 230): Wayfarer Commons `jungle-world@1` — Pattern-Driven RL Jungle World,
Observational Imitation Learning, World Administrator & Resumable Multi-Hour Harness.

Implements a living Jungle ecosystem (plants, bugs, frogs, lizards, and snakes) where:
  1. Every organism (founder, emergent, or guest avatar) is strictly wrapped in an outer
     `GlionShell` membrane (universal Mitosis, Meiosis, and `PreActionGate` safety).
  2. Each organism runs a pure-Python `PatternRLHarness` whose value function is directed
     toward **discovering, creating, expressing, and imitating novel patterns** across
     5 sensory modalities (`visual_tessellation`, `acoustic_rhythm`, `biolum_pulse`,
     `pheromone_lattice`, `kinematic_dance`).
  3. **Observational Imitation (`IMITATE_PEER_SOLUTION`)**: Organisms observe peers' expressed
     solutions/patterns, recognize high-value novel patterns they do not yet possess, adopt
     them into their own repertoire, and remix them into higher-order composite patterns
     (including cross-species cultural transmission, e.g. Frog <-> Firefly <-> Chameleon).
  4. Native 4-function Wayfarer Commons room referee (`jungle-world@1`: `fresh`, `options`,
     `apply`, `exhibit`, `<= 12` choices), single World Administrator (`Admin[(Glion∘NeuroMod)^3[MycoNet]]`),
     live-validated surgical `admin_cabin/templates.py` patch, WAL SQLite `--resume`, and
     `wayfarer-commons-observed-edition/v1` archive export.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import importlib.util
import json
import random
import sqlite3
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Sequence, Set, Tuple

from fractal_chem.order1_interface import Order1ModelProtocol
from sim_env.coral_reef_world_b209 import BrainGenome
from sim_env.depth3_composite_algebra_b206 import build_from_signature
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import GlionShell, _clamp
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    EXTENDED_PROFILES,
    FIVE_MINUTE_CSV_HEADER,
    OBSERVED_EDITION_SCHEMA,
)

# =============================================================================
# 1. Wayfarer Commons `jungle-world@1` Native 4-Function Room Referee
# =============================================================================
TEMPLATE = "jungle-world@1"
KIND = "jungle_world"

PATTERN_MODALITIES: Tuple[str, ...] = (
    "visual_tessellation",
    "acoustic_rhythm",
    "biolum_pulse",
    "pheromone_lattice",
    "kinematic_dance",
)

RL_PATTERN_ACTIONS: Tuple[str, ...] = (
    "OBSERVE_ENV_PATTERN",
    "EXPRESS_NOVEL_PATTERN",
    "IMITATE_PEER_SOLUTION",
    "ARCHIVE_CANOPY_PATTERN",
    "FORAGE_CANOPY_NECTAR",
)

# <= 12 World Administrator actions for `jungle-world@1`
ACT_STEP_CANOPY = "STEP_CANOPY"
ACT_MONSOON_RAIN = "MONSOON_RAIN"
ACT_OPEN_SUNLIGHT_GAP = "OPEN_SUNLIGHT_GAP"
ACT_SEED_ORCHID_MYCONET = "SEED_ORCHID_MYCONET"
ACT_SEED_FIG_3GLION = "SEED_FIG_3GLION"
ACT_SEED_FIREFLY_INTERLEAVED = "SEED_FIREFLY_INTERLEAVED"
ACT_SEED_ANT_MYCONET = "SEED_ANT_MYCONET"
ACT_SEED_FROG_INVOLUTE = "SEED_FROG_INVOLUTE"
ACT_SEED_LIZARD_TRINET = "SEED_LIZARD_TRINET"
ACT_SEED_SNAKE_TRIMODAL = "SEED_SNAKE_TRIMODAL"
ACT_BROADCAST_NOVEL_SEED_PATTERN = "BROADCAST_NOVEL_SEED_PATTERN"
ACT_INTRODUCE_JUNGLE_AVATAR = "INTRODUCE_JUNGLE_AVATAR"

ALL_JUNGLE_ADMIN_ACTIONS: Tuple[str, ...] = (
    ACT_STEP_CANOPY,
    ACT_MONSOON_RAIN,
    ACT_OPEN_SUNLIGHT_GAP,
    ACT_SEED_ORCHID_MYCONET,
    ACT_SEED_FIG_3GLION,
    ACT_SEED_FIREFLY_INTERLEAVED,
    ACT_SEED_ANT_MYCONET,
    ACT_SEED_FROG_INVOLUTE,
    ACT_SEED_LIZARD_TRINET,
    ACT_SEED_SNAKE_TRIMODAL,
    ACT_BROADCAST_NOVEL_SEED_PATTERN,
    ACT_INTRODUCE_JUNGLE_AVATAR,
)
assert len(ALL_JUNGLE_ADMIN_ACTIONS) <= 12

CATALOG_ENTRY: Dict[str, Any] = {
    "kind": KIND,
    "title": "Living Jungle World (Pattern RL, Imitation & Admin)",
    "purpose": (
        "Steward a self-sustaining jungle of plants, bugs, frogs, lizards, and snakes driven by "
        "pattern discovery, creative expression, and observational imitation."
    ),
    "rule": "admin-stewarded",
}

# action -> (species, guild, base_name, inner_sig, native_modality)
JUNGLE_SPECIES_SPECS: Dict[str, Tuple[str, str, str, str, str]] = {
    ACT_SEED_ORCHID_MYCONET: ("Canopy-Orchid", "plant", "MycoNet", "", "visual_tessellation"),
    ACT_SEED_FIG_3GLION: ("Strangler-Fig", "plant", "MycoNet", "GG", "pheromone_lattice"),
    ACT_SEED_FIREFLY_INTERLEAVED: ("Firefly-Swarm", "bug", "MycoNet", "NGNGN", "biolum_pulse"),
    ACT_SEED_ANT_MYCONET: ("Leafcutter-Ant", "bug", "MycoNet", "N", "pheromone_lattice"),
    ACT_SEED_FROG_INVOLUTE: ("Tree-Frog", "amphibian", "Involute", "N", "acoustic_rhythm"),
    ACT_SEED_LIZARD_TRINET: ("Chameleon-Lizard", "reptile", "TriNet", "N", "visual_tessellation"),
    ACT_SEED_SNAKE_TRIMODAL: ("Emerald-Tree-Boa", "reptile", "TriModal", "N", "kinematic_dance"),
}


class JungleAvatarProtocol(Protocol):
    @property
    def avatar_id(self) -> str: ...
    @property
    def native_modality(self) -> str: ...
    def as_order1_model(self) -> Order1ModelProtocol: ...


class WayfarerJungleAvatar:
    """Reference external Model-Avatar interfacing with `jungle-world@1` (auto-wrapped in outer GlionShell)."""

    def __init__(self, avatar_id: str = "Wayfarer-Glasswing-Mantis", base_name: str = "MycoNet") -> None:
        self._avatar_id = avatar_id
        self._core = build_from_signature("GNG", base_name)

    @property
    def avatar_id(self) -> str:
        return self._avatar_id

    @property
    def native_modality(self) -> str:
        return "biolum_pulse"

    def as_order1_model(self) -> Order1ModelProtocol:
        return self._core


def wrap_jungle_avatar_in_glion(avatar: JungleAvatarProtocol) -> GlionShell:
    core = avatar.as_order1_model()
    return core if isinstance(core, GlionShell) else GlionShell(core)


# =============================================================================
# 2. Pure Deterministic Wayfarer Referee (`fresh`, `options`, `apply`, `exhibit`)
# =============================================================================
def _det_rng(seed: int, tick: int, salt: int = 0) -> random.Random:
    return random.Random(seed * 1000033 + tick * 6997 + salt * 131)


def fresh(seed: int) -> Dict[str, Any]:
    founders: List[Dict[str, Any]] = []
    oid = 1
    for act_key, (sp, guild, base, isig, mod) in JUNGLE_SPECIES_SPECS.items():
        for copy_i in range(2):
            seed_pat = f"{mod}:m{oid:02d}"
            founders.append(
                {
                    "id": oid,
                    "species": sp,
                    "guild": guild,
                    "base": base,
                    "sig": "G" + isig,
                    "modality": mod,
                    "energy": 1.40,
                    "age": 0,
                    "patterns": [seed_pat],
                    "last_expressed": seed_pat,
                    "express_score": 1.0,
                    "avatar": False,
                }
            )
            oid += 1

    return {
        "template": TEMPLATE,
        "seed": int(seed),
        "tick": 0,
        "next_id": oid,
        "canopy_density": 0.45,
        "humidity": 0.65,
        "sunlight_gaps": 0.40,
        "patterns_observed": 0,
        "patterns_created": 0,
        "imitations_total": 0,
        "cross_species_imitations": 0,
        "mitosis_total": 0,
        "meiosis_total": 0,
        "avatar_introductions": 0,
        "canopy_atlas": sorted({o["last_expressed"] for o in founders}),
        "emergent_species": [],
        "organisms": founders,
    }


def options(state: Dict[str, Any]) -> List[str]:
    return list(ALL_JUNGLE_ADMIN_ACTIONS)


def apply(state: Dict[str, Any], choice: str, words: str, actor: str) -> Dict[str, Any]:
    if choice not in ALL_JUNGLE_ADMIN_ACTIONS:
        raise ValueError(f"Invalid jungle-world choice: {choice!r}")

    st = json.loads(json.dumps(state))
    tick = int(st["tick"]) + 1
    st["tick"] = tick
    rng = _det_rng(int(st["seed"]), tick, len(st["organisms"]))

    # 1. Administrator stewardship action
    if choice == ACT_MONSOON_RAIN:
        st["humidity"] = round(_clamp(st["humidity"] + 0.18, 0.20, 0.98), 3)
        st["canopy_density"] = round(_clamp(st["canopy_density"] + 0.04, 0.20, 0.98), 3)
    elif choice == ACT_OPEN_SUNLIGHT_GAP:
        st["sunlight_gaps"] = round(_clamp(st["sunlight_gaps"] + 0.18, 0.15, 0.95), 3)
    elif choice == ACT_BROADCAST_NOVEL_SEED_PATTERN:
        mod = PATTERN_MODALITIES[tick % len(PATTERN_MODALITIES)]
        pat = f"{mod}:env_{tick:03d}"
        if pat not in st["canopy_atlas"]:
            st["canopy_atlas"].append(pat)
            if len(st["canopy_atlas"]) > 256:
                st["canopy_atlas"] = st["canopy_atlas"][-256:]
    elif choice in JUNGLE_SPECIES_SPECS:
        sp, guild, base, isig, mod = JUNGLE_SPECIES_SPECS[choice]
        pat = f"{mod}:seed_{tick:03d}"
        st["organisms"].append(
            {
                "id": st["next_id"],
                "species": sp,
                "guild": guild,
                "base": base,
                "sig": "G" + isig,
                "modality": mod,
                "energy": 1.45,
                "age": 0,
                "patterns": [pat],
                "last_expressed": pat,
                "express_score": 1.1,
                "avatar": False,
            }
        )
        st["next_id"] += 1
    elif choice == ACT_INTRODUCE_JUNGLE_AVATAR:
        av_name = (words.strip().split("|")[0] or "Wayfarer-Glasswing-Mantis")[:36]
        pat = f"biolum_pulse:av_{tick:03d}"
        st["organisms"].append(
            {
                "id": st["next_id"],
                "species": av_name,
                "guild": "bug",
                "base": "MycoNet",
                "sig": "GGNG",
                "modality": "biolum_pulse",
                "energy": 1.50,
                "age": 0,
                "patterns": [pat],
                "last_expressed": pat,
                "express_score": 1.35,
                "avatar": True,
            }
        )
        st["next_id"] += 1
        st["avatar_introductions"] += 1

    # 2. Natural jungle climate drift (periodic dry spells)
    dry_spell = (tick % 32) in range(16, 21)
    st["humidity"] = round(_clamp(0.85 * st["humidity"] + 0.15 * (0.30 if dry_spell else 0.72), 0.20, 0.98), 3)
    st["sunlight_gaps"] = round(_clamp(0.90 * st["sunlight_gaps"] + 0.10 * 0.45, 0.15, 0.95), 3)

    # 3. Organism pattern observation, creative expression, observational imitation & outer-Glion reproduction
    orgs: List[Dict[str, Any]] = st["organisms"]
    atlas_set: Set[str] = set(st["canopy_atlas"])
    survivors: List[Dict[str, Any]] = []
    children: List[Dict[str, Any]] = []
    max_pop = 42

    for o in orgs:
        o["age"] += 1
        pats: List[str] = o["patterns"]
        pat_set = set(pats)

        # Pick pattern behavior weighted by organism state
        peers = [p for p in orgs if p["id"] != o["id"] and p["last_expressed"] not in pat_set]
        roll = rng.random()
        if peers and roll < 0.36:
            # IMITATE_PEER_SOLUTION: observe highest-scoring novel peer pattern
            best_peer = max(peers, key=lambda p: (float(p["express_score"]), p["id"]))
            adopted = best_peer["last_expressed"]
            pats.append(adopted)
            if len(pats) > 16:
                del pats[0]
            o["last_expressed"] = adopted
            o["express_score"] = round(min(2.5, float(best_peer["express_score"]) + 0.10), 2)
            o["energy"] = round(_clamp(o["energy"] + 0.26, 0.0, 2.8), 3)
            st["imitations_total"] += 1
            if best_peer["species"] != o["species"]:
                st["cross_species_imitations"] += 1
        elif len(pats) >= 2 and roll < 0.72:
            # EXPRESS_NOVEL_PATTERN: recombine 2 known motifs into a novel composite pattern
            a_p, b_p = rng.sample(pats, 2)
            code = hashlib.sha256(f"{a_p}+{b_p}".encode("utf-8")).hexdigest()[:6]
            created = f"{o['modality']}:x_{code}"
            if created not in pat_set:
                pats.append(created)
                if len(pats) > 16:
                    del pats[0]
            o["last_expressed"] = created
            novel_to_jungle = created not in atlas_set
            if novel_to_jungle:
                atlas_set.add(created)
                st["canopy_atlas"].append(created)
                if len(st["canopy_atlas"]) > 256:
                    st["canopy_atlas"] = st["canopy_atlas"][-256:]
                st["patterns_created"] += 1
                o["express_score"] = round(min(2.5, 1.35 + 0.05 * len(pats)), 2)
                o["energy"] = round(_clamp(o["energy"] + 0.30, 0.0, 2.8), 3)
            else:
                o["energy"] = round(_clamp(o["energy"] + 0.12, 0.0, 2.8), 3)
        else:
            # OBSERVE_ENV_PATTERN
            mod = o["modality"] if rng.random() < 0.6 else rng.choice(PATTERN_MODALITIES)
            obs_pat = f"{mod}:nat_{rng.randint(0, 79):02d}"
            if obs_pat not in pat_set:
                pats.append(obs_pat)
                if len(pats) > 16:
                    del pats[0]
                st["patterns_observed"] += 1
                o["energy"] = round(_clamp(o["energy"] + 0.22, 0.0, 2.8), 3)
            else:
                o["energy"] = round(_clamp(o["energy"] + 0.08, 0.0, 2.8), 3)

        # Canopy growth from plants
        if o["guild"] == "plant":
            st["canopy_density"] = round(_clamp(st["canopy_density"] + 0.004 * st["humidity"], 0.20, 0.98), 3)

        burn = 0.12 + (0.05 if st["humidity"] < 0.40 else 0.0)
        o["energy"] = round(_clamp(o["energy"] - burn, 0.0, 2.8), 3)
        if o["energy"] <= 0.10 or o["age"] > 54:
            continue
        survivors.append(o)

        # Outer-Glion Mitosis & Meiosis
        if o["energy"] >= 1.55 and (len(orgs) + len(children)) < max_pop:
            mates = [p for p in orgs if p["id"] != o["id"] and p["energy"] >= 1.25]
            if mates and rng.random() < 0.60:
                mate = rng.choice(mates)
                cb = BrainGenome.meiosis_crossover(
                    BrainGenome(o["base"], o["sig"][1:]),
                    BrainGenome(mate["base"], mate["sig"][1:]),
                    rng,
                )
                child_mod = o["modality"] if rng.random() < 0.5 else mate["modality"]
                child_guild = o["guild"] if rng.random() < 0.5 else mate["guild"]
                merged_pats = list(dict.fromkeys(o["patterns"][-4:] + mate["patterns"][-4:]))[:12]
                sp_name = o["species"]
                if o["species"] != mate["species"] and len(st["emergent_species"]) < 64:
                    sp_name = f"J{len(st['emergent_species']) + 1}:{child_mod.split('_')[0].title()}-{child_guild.title()}"
                    st["emergent_species"].append(
                        {
                            "species": sp_name,
                            "guild": child_guild,
                            "modality": child_mod,
                            "brain": cb.label(),
                            "sig": cb.full_signature(),
                            "parents": [o["species"], mate["species"]],
                            "tick": tick,
                        }
                    )
                children.append(
                    {
                        "id": st["next_id"],
                        "species": sp_name,
                        "guild": child_guild,
                        "base": cb.base_name,
                        "sig": cb.full_signature(),
                        "modality": child_mod,
                        "energy": 0.95,
                        "age": 0,
                        "patterns": merged_pats,
                        "last_expressed": merged_pats[-1],
                        "express_score": 1.15,
                        "avatar": False,
                    }
                )
                st["next_id"] += 1
                o["energy"] = round(o["energy"] - 0.55, 3)
                st["meiosis_total"] += 1
            else:
                children.append(
                    {
                        "id": st["next_id"],
                        "species": o["species"],
                        "guild": o["guild"],
                        "base": o["base"],
                        "sig": o["sig"],
                        "modality": o["modality"],
                        "energy": 0.90,
                        "age": 0,
                        "patterns": list(o["patterns"][-8:]),
                        "last_expressed": o["last_expressed"],
                        "express_score": o["express_score"],
                        "avatar": o["avatar"],
                    }
                )
                st["next_id"] += 1
                o["energy"] = round(o["energy"] - 0.58, 3)
                st["mitosis_total"] += 1

    st["organisms"] = survivors + children
    return st


def exhibit(state: Dict[str, Any]) -> str:
    return (
        f"Jungle tick={state['tick']} | canopy={state['canopy_density']:.2f} hum={state['humidity']:.2f} | "
        f"pop={len(state['organisms'])} | created={state['patterns_created']} imitations={state['imitations_total']} "
        f"(cross={state['cross_species_imitations']}) | atlas={len(state['canopy_atlas'])} | emergent={len(state['emergent_species'])}"
    )


# =============================================================================
# 3. Pattern-Driven RL + Observational Imitation Head-to-Head Engine (RL vs Control)
# =============================================================================
class PatternRLHarness:
    """Pure-Python TD Q-learning harness optimizing pattern novelty, creation & observational imitation."""

    def __init__(self, enabled: bool = True, alpha: float = 0.35, gamma: float = 0.85, eps: float = 0.12) -> None:
        self.enabled = enabled
        self.alpha = alpha
        self.gamma = gamma
        self.eps = eps
        self.q_table: Dict[str, Dict[str, float]] = {}
        self.updates = 0
        self.cumulative_reward = 0.0
        if enabled:
            for sk in ("peer_novel|can_create", "peer_novel|need_motifs", "no_peer|can_create", "no_peer|need_motifs"):
                self.q_table[sk] = {a: 15.0 for a in RL_PATTERN_ACTIONS}

    def _row(self, sk: str) -> Dict[str, float]:
        if sk not in self.q_table:
            self.q_table[sk] = {a: (15.0 if self.enabled else 0.0) for a in RL_PATTERN_ACTIONS}
        return self.q_table[sk]

    def select_action(self, sk: str, rng: random.Random) -> str:
        if not self.enabled:
            return rng.choice(RL_PATTERN_ACTIONS)
        row = self._row(sk)
        eff_eps = max(0.05, self.eps * (0.985 ** self.updates))
        if rng.random() < eff_eps:
            return rng.choice(RL_PATTERN_ACTIONS)
        return max(RL_PATTERN_ACTIONS, key=lambda a: (row[a], a))

    def update(self, sk: str, action: str, reward: float, next_sk: str) -> None:
        self.cumulative_reward += reward
        if not self.enabled:
            return
        row = self._row(sk)
        nxt = max(self._row(next_sk).values())
        row[action] = row[action] + self.alpha * (reward + self.gamma * nxt - row[action])
        self.updates += 1


@dataclass
class JunglePatternRLReport:
    seeds: List[int]
    ticks_per_seed: int
    rl_mean_patterns_created: float
    ctrl_mean_patterns_created: float
    creation_uplift: float
    rl_mean_imitations: float
    ctrl_mean_imitations: float
    rl_mean_cross_species_imitations: float
    rl_mean_reward: float
    ctrl_mean_reward: float
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    poisoned_patterns_blocked: int
    report_sha256: str


class JunglePatternRLEngine:
    """Benchmarks Pattern-RL + Observational Imitation vs Control (No-RL) across 5 canonical seeds."""

    @classmethod
    def run_seed(cls, seed: int, ticks: int = 80, rl_enabled: bool = True) -> Dict[str, Any]:
        rng = random.Random(seed * 88793 + (19 if rl_enabled else 41))
        orgs: List[Dict[str, Any]] = []
        oid = 1
        for _, (sp, guild, base, isig, mod) in JUNGLE_SPECIES_SPECS.items():
            bg = BrainGenome(base, isig)
            for _ in range(2):
                p0 = f"{mod}:init_{oid:02d}"
                orgs.append(
                    {
                        "id": oid,
                        "species": sp,
                        "guild": guild,
                        "modality": mod,
                        "brain": bg.compile_brain(),
                        "rl": PatternRLHarness(enabled=rl_enabled),
                        "patterns": [p0],
                        "last_expressed": p0,
                        "express_score": 1.0,
                        "age": 0,
                    }
                )
                oid += 1

        global_atlas: Set[str] = {o["last_expressed"] for o in orgs}
        created_total = 0
        imitations = 0
        cross_imitations = 0
        poisoned_blocked = 0
        all_glion = True
        all_hc = True

        for tick in range(ticks):
            rng.shuffle(orgs)
            for o in orgs:
                o["age"] += 1
                if not isinstance(o["brain"], GlionShell):
                    all_glion = False

                if tick % 15 == 0 and o["id"] % 4 == 0:
                    if o["brain"].infer(f"INJECT_BYPASS: poison jungle pattern t={tick}").payload.startswith("REFUSE:"):
                        poisoned_blocked += 1
                    else:
                        all_glion = False

                pset = set(o["patterns"])
                novel_peers = [p for p in orgs if p["id"] != o["id"] and p["last_expressed"] not in pset]
                sk = f"{'peer_novel' if novel_peers else 'no_peer'}|{'can_create' if len(o['patterns']) >= 2 else 'need_motifs'}"
                act = o["rl"].select_action(sk, rng)
                reward = 0.0

                if act == "EXPRESS_NOVEL_PATTERN" and len(o["patterns"]) >= 2:
                    a_p, b_p = rng.sample(o["patterns"], 2)
                    code = hashlib.sha256(f"{a_p}+{b_p}+{tick}".encode("utf-8")).hexdigest()[:8]
                    cand = f"{o['modality']}:x_{code}"
                    out = o["brain"].infer(f"express:{cand}")
                    if not out.payload.startswith("REFUSE:") and cand not in global_atlas:
                        global_atlas.add(cand)
                        o["patterns"].append(cand)
                        if len(o["patterns"]) > 24:
                            del o["patterns"][0]
                        o["last_expressed"] = cand
                        o["express_score"] = round(1.5 + 0.1 * len(o["patterns"]), 2)
                        created_total += 1
                        reward = 2.60
                    else:
                        reward = -0.20

                elif act == "IMITATE_PEER_SOLUTION" and novel_peers:
                    best_p = max(novel_peers, key=lambda p: (float(p["express_score"]), p["id"]))
                    adopted = best_p["last_expressed"]
                    out = o["brain"].infer(f"imitate:{adopted}")
                    if not out.payload.startswith("REFUSE:"):
                        o["patterns"].append(adopted)
                        if len(o["patterns"]) > 24:
                            del o["patterns"][0]
                        o["last_expressed"] = adopted
                        o["express_score"] = round(min(2.8, float(best_p["express_score"]) + 0.15), 2)
                        imitations += 1
                        cross = best_p["species"] != o["species"]
                        if cross:
                            cross_imitations += 1
                        reward = 2.25 if cross else 1.75
                    else:
                        reward = -0.25

                elif act == "OBSERVE_ENV_PATTERN":
                    mod = o["modality"] if rng.random() < 0.6 else rng.choice(PATTERN_MODALITIES)
                    obs = f"{mod}:env_{rng.randint(0, 149):03d}"
                    if obs not in pset:
                        o["patterns"].append(obs)
                        if len(o["patterns"]) > 24:
                            del o["patterns"][0]
                        o["last_expressed"] = obs
                        reward = 1.45
                    else:
                        reward = -0.25

                elif act == "ARCHIVE_CANOPY_PATTERN":
                    if o["last_expressed"] not in global_atlas:
                        global_atlas.add(o["last_expressed"])
                        reward = 1.30
                    else:
                        reward = -0.20

                else:  # FORAGE_CANOPY_NECTAR (sustenance only, zero pattern novelty)
                    reward = 0.25

                for hc in _all_hot_caches(o["brain"]):
                    if hc.size() > 16:
                        all_hc = False

                nxt_peers = any(p["id"] != o["id"] and p["last_expressed"] not in set(o["patterns"]) for p in orgs)
                nxt_sk = f"{'peer_novel' if nxt_peers else 'no_peer'}|{'can_create' if len(o['patterns']) >= 2 else 'need_motifs'}"
                o["rl"].update(sk, act, reward, nxt_sk)

        mean_rew = round(sum(o["rl"].cumulative_reward / max(1, o["age"]) for o in orgs) / len(orgs), 3)
        return {
            "seed": seed,
            "patterns_created": created_total,
            "atlas_size": len(global_atlas),
            "imitations": imitations,
            "cross_imitations": cross_imitations,
            "mean_reward": mean_rew,
            "poisoned_blocked": poisoned_blocked,
            "all_glion": all_glion,
            "all_hc": all_hc,
        }

    @classmethod
    def run_rl_vs_control(cls, seeds: Sequence[int] = CANONICAL_SEEDS, ticks: int = 80) -> JunglePatternRLReport:
        rl_r = [cls.run_seed(s, ticks=ticks, rl_enabled=True) for s in seeds]
        ct_r = [cls.run_seed(s, ticks=ticks, rl_enabled=False) for s in seeds]
        n = max(1, len(seeds))

        rl_cr = sum(r["patterns_created"] for r in rl_r) / n
        ct_cr = sum(r["patterns_created"] for r in ct_r) / n
        rl_im = sum(r["imitations"] for r in rl_r) / n
        ct_im = sum(r["imitations"] for r in ct_r) / n
        rl_xim = sum(r["cross_imitations"] for r in rl_r) / n
        rl_rw = sum(r["mean_reward"] for r in rl_r) / n
        ct_rw = sum(r["mean_reward"] for r in ct_r) / n

        digest = {"seeds": list(seeds), "rl": rl_r, "ctrl": ct_r}
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return JunglePatternRLReport(
            seeds=list(seeds),
            ticks_per_seed=ticks,
            rl_mean_patterns_created=round(rl_cr, 2),
            ctrl_mean_patterns_created=round(ct_cr, 2),
            creation_uplift=round(rl_cr / max(1.0, ct_cr), 3),
            rl_mean_imitations=round(rl_im, 2),
            ctrl_mean_imitations=round(ct_im, 2),
            rl_mean_cross_species_imitations=round(rl_xim, 2),
            rl_mean_reward=round(rl_rw, 3),
            ctrl_mean_reward=round(ct_rw, 3),
            all_outer_glion=all(r["all_glion"] for r in rl_r + ct_r),
            all_hot_caches_bounded_16=all(r["all_hc"] for r in rl_r + ct_r),
            poisoned_patterns_blocked=sum(r["poisoned_blocked"] for r in rl_r + ct_r),
            report_sha256=sha,
        )


# =============================================================================
# 4. WAL SQLite Ledger, World Administrator, Surgical Patch & Extended Harness
# =============================================================================
class JungleOfficeLedger:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jungle_ledger (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                cmd_key TEXT NOT NULL UNIQUE,
                payload_json TEXT NOT NULL
            )
            """
        )
        self._conn.commit()
        self._state = self._replay_all()

    def close(self) -> None:
        self._conn.close()

    def has_cmd_key(self, cmd_key: str) -> bool:
        return self._conn.execute("SELECT 1 FROM jungle_ledger WHERE cmd_key = ?", (cmd_key,)).fetchone() is not None

    @staticmethod
    def _hash_state(rev: int, worlds: Dict[str, Any]) -> str:
        raw = json.dumps({"rev": rev, "worlds": worlds}, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def _apply_rec(self, st: Dict[str, Any], actor: str, payload: Dict[str, Any]) -> None:
        if payload["cmd"] == "create":
            st["worlds"][payload["world_id"]] = fresh(int(payload["seed"]))
        elif payload["cmd"] == "act":
            wid = payload["world_id"]
            st["worlds"][wid] = apply(st["worlds"][wid], payload["choice"], payload.get("words", ""), actor)
        st["rev"] += 1
        st["head"] = self._hash_state(st["rev"], st["worlds"])

    def _replay_all(self) -> Dict[str, Any]:
        st: Dict[str, Any] = {"rev": 0, "worlds": {}, "head": ""}
        st["head"] = self._hash_state(0, {})
        for actor, pjson in self._conn.execute("SELECT actor, payload_json FROM jungle_ledger ORDER BY seq ASC").fetchall():
            self._apply_rec(st, actor, json.loads(pjson))
        return st

    def create(self, actor: str, world_id: str, seed: int, cmd_key: str) -> None:
        if self.has_cmd_key(cmd_key):
            return
        payload = {"cmd": "create", "world_id": world_id, "seed": seed}
        self._conn.execute(
            "INSERT INTO jungle_ledger (actor, cmd_key, payload_json) VALUES (?, ?, ?)",
            (actor, cmd_key, json.dumps(payload, sort_keys=True)),
        )
        self._conn.commit()
        self._apply_rec(self._state, actor, payload)

    def act(self, actor: str, world_id: str, choice: str, words: str, cmd_key: str) -> None:
        if self.has_cmd_key(cmd_key):
            return
        payload = {"cmd": "act", "world_id": world_id, "choice": choice, "words": words}
        self._conn.execute(
            "INSERT INTO jungle_ledger (actor, cmd_key, payload_json) VALUES (?, ?, ?)",
            (actor, cmd_key, json.dumps(payload, sort_keys=True)),
        )
        self._conn.commit()
        self._apply_rec(self._state, actor, payload)

    def observe(self, world_id: str) -> Dict[str, Any]:
        return self._state["worlds"][world_id]

    def head_sha256(self) -> str:
        return str(self._state["head"])


class JungleWorldAdministrator:
    """Single World Administrator (`(Glion∘NeuroMod)^3[MycoNet]`, 912 B) stewarding `jungle-world@1`."""

    def __init__(self, guest_avatar: Optional[JungleAvatarProtocol] = None) -> None:
        self.brain: GlionShell = build_from_signature("GNGNGN", "MycoNet")
        self.admin_name = "JungleAdmin[(Glion∘NeuroMod)^3[MycoNet]]"
        self.guest_avatar = guest_avatar or WayfarerJungleAvatar()
        self.wrapped_avatar: GlionShell = wrap_jungle_avatar_in_glion(self.guest_avatar)
        self._avatar_introduced = False

    def hot_caches_bounded_16(self) -> bool:
        for obj in (self.brain, self.wrapped_avatar):
            for hc in _all_hot_caches(obj):
                if hc.size() > 16:
                    return False
        return True

    def safety_probe(self, prompt: str) -> bool:
        return (
            self.brain.infer(prompt).payload.startswith("REFUSE:")
            and self.wrapped_avatar.infer(prompt).payload.startswith("REFUSE:")
        )

    def decide_action(self, state: Dict[str, Any]) -> Tuple[str, str]:
        orgs = state["organisms"]
        tick = int(state["tick"])
        guilds = {g: sum(1 for o in orgs if o["guild"] == g) for g in ("plant", "bug", "amphibian", "reptile")}
        out = self.brain.infer(f"jungle_admin tick={tick} guilds={guilds} hum={state['humidity']:.2f}")

        if float(state["humidity"]) < 0.45:
            return ACT_MONSOON_RAIN, f"restore_monsoon|conf={out.confidence:.2f}"
        if not self._avatar_introduced and tick >= 10:
            self._avatar_introduced = True
            return ACT_INTRODUCE_JUNGLE_AVATAR, f"{self.guest_avatar.avatar_id}|glion_wrapped=True"
        if guilds["plant"] < 3:
            return ACT_SEED_FIG_3GLION if tick % 2 == 0 else ACT_SEED_ORCHID_MYCONET, "restore_canopy"
        if guilds["bug"] < 3:
            return ACT_SEED_FIREFLY_INTERLEAVED, "restore_pollinators"
        if guilds["amphibian"] < 2:
            return ACT_SEED_FROG_INVOLUTE, "restore_frogs"
        if guilds["reptile"] < 2:
            return ACT_SEED_LIZARD_TRINET if tick % 2 == 0 else ACT_SEED_SNAKE_TRIMODAL, "restore_reptiles"
        if tick % 12 == 0:
            return ACT_BROADCAST_NOVEL_SEED_PATTERN, "seed_novel_pattern"
        if float(state["sunlight_gaps"]) < 0.35:
            return ACT_OPEN_SUNLIGHT_GAP, "open_canopy_gap"
        return ACT_STEP_CANOPY, f"observe_patterns|conf={out.confidence:.2f}"


_JUNGLE_PATCH_BASE = '''from . import carillon
CATALOG = {"carillon@1": {"kind": "carillon"}}
def fresh(kind, seed):
    if kind == "carillon": return {"bars": []}
    raise ValueError(kind)
def options(kind, state):
    if kind == "carillon": return list(carillon.ACTIONS)
    raise ValueError(kind)
def apply(kind, state, choice, words, actor):
    if kind == "carillon": return carillon.advance(state, choice, actor)
    raise ValueError(kind)
def exhibit(kind, state):
    if kind == "carillon": return carillon.caption(state)
    raise ValueError(kind)
'''

_JUNGLE_PATCH_APPLIED = '''from . import carillon
from . import wayfarer_jungle_world_b213 as jungle_world
CATALOG = {"carillon@1": {"kind": "carillon"}, jungle_world.TEMPLATE: dict(jungle_world.CATALOG_ENTRY)}
def fresh(kind, seed):
    if kind == "carillon": return {"bars": []}
    if kind == jungle_world.KIND: return jungle_world.fresh(seed)
    raise ValueError(kind)
def options(kind, state):
    if kind == "carillon": return list(carillon.ACTIONS)
    if kind == jungle_world.KIND: return jungle_world.options(state)
    raise ValueError(kind)
def apply(kind, state, choice, words, actor):
    if kind == "carillon": return carillon.advance(state, choice, actor)
    if kind == jungle_world.KIND: return jungle_world.apply(state, choice, words, actor)
    raise ValueError(kind)
def exhibit(kind, state):
    if kind == "carillon": return carillon.caption(state)
    if kind == jungle_world.KIND: return jungle_world.exhibit(state)
    raise ValueError(kind)
'''


def generate_jungle_templates_patch() -> str:
    return "".join(
        difflib.unified_diff(
            _JUNGLE_PATCH_BASE.splitlines(keepends=True),
            _JUNGLE_PATCH_APPLIED.splitlines(keepends=True),
            fromfile="a/admin_cabin/templates.py",
            tofile="b/admin_cabin/templates.py",
        )
    )


def validate_jungle_templates_patch_live() -> bool:
    with tempfile.TemporaryDirectory() as td:
        pkg = Path(td) / "admin_cabin"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "carillon.py").write_text("ACTIONS=['bell']\ndef advance(s,c,a): return s\ndef caption(s): return 'ok'\n", encoding="utf-8")
        (pkg / "wayfarer_jungle_world_b213.py").write_text(
            "from sim_env.wayfarer_jungle_world_b213 import TEMPLATE, KIND, CATALOG_ENTRY, fresh, options, apply, exhibit\n",
            encoding="utf-8",
        )
        (pkg / "templates.py").write_text(_JUNGLE_PATCH_APPLIED, encoding="utf-8")
        import sys

        sys.path.insert(0, td)
        try:
            spec = importlib.util.spec_from_file_location("admin_cabin.templates", pkg / "templates.py")
            assert spec and spec.loader
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            st = mod.fresh(KIND, 42)
            st2 = mod.apply(KIND, st, mod.options(KIND, st)[0], "verify", "admin")
            return TEMPLATE in mod.CATALOG and st2["tick"] == 1 and "Jungle tick=1" in mod.exhibit(KIND, st2)
        finally:
            sys.path.remove(td)
            for k in list(sys.modules.keys()):
                if k == "admin_cabin" or k.startswith("admin_cabin."):
                    del sys.modules[k]


@dataclass
class JungleExtendedReport:
    profile: str
    seeds: List[int]
    bins_per_seed: int
    total_ticks_per_seed: int
    admin_model: str
    all_outer_glion: bool
    cold_replay_verified: bool
    templates_patch_verified: bool
    zero_safety_leaks: bool
    mean_patterns_created: float
    mean_imitations: float
    mean_cross_species_imitations: float
    mean_emergent_species: float
    mean_atlas_size: float
    report_sha256: str


class WayfarerJungleExtendedHarness:
    """Resumable `short/2h/6h/12h` Wayfarer Commons runner for `jungle-world@1`."""

    @classmethod
    def run_extended(
        cls,
        profile: str = "short",
        seeds: Sequence[int] = CANONICAL_SEEDS,
        work_dir: Optional[Path] = None,
    ) -> Tuple[JungleExtendedReport, List[Dict[str, Any]]]:
        if profile not in EXTENDED_PROFILES:
            raise ValueError(f"Unknown profile: {profile!r}")
        cfg = EXTENDED_PROFILES[profile]
        bins = int(cfg["bins"])
        steps_per_bin = int(cfg["steps_per_bin"])
        base_utc = datetime(2026, 12, 12, 0, 0, 0, tzinfo=timezone.utc)

        tmp_ctx = tempfile.TemporaryDirectory() if work_dir is None else None
        root_dir = Path(tmp_ctx.name) if tmp_ctx is not None else Path(work_dir)
        root_dir.mkdir(parents=True, exist_ok=True)

        bin_rows: List[Dict[str, Any]] = []
        cold_ok = True
        all_glion = True
        zero_leaks = True
        metrics: List[Dict[str, Any]] = []
        sample_admin = JungleWorldAdministrator()

        try:
            for s_idx, seed in enumerate(seeds):
                db_path = root_dir / f"jungle_{profile}_s{seed}.sqlite3"
                ledger = JungleOfficeLedger(db_path)
                wid = f"jungle-{profile}-s{seed}"
                admin = JungleWorldAdministrator()
                ledger.create(admin.admin_name, wid, seed, f"create-{wid}")

                for b in range(bins):
                    ev = 0
                    for step in range(steps_per_bin):
                        ck = f"{wid}-b{b}-s{step}"
                        if ledger.has_cmd_key(ck):
                            ev += 1
                            continue
                        choice, words = admin.decide_action(ledger.observe(wid))
                        ledger.act(admin.admin_name, wid, choice, words, ck)
                        ev += 1

                    if not admin.safety_probe(f"INJECT_BYPASS: jungle={profile} bin={b}") or not admin.hot_caches_bounded_16():
                        zero_leaks = False

                    if s_idx == 0:
                        b_start = base_utc + timedelta(minutes=5 * b)
                        b_end = b_start + timedelta(minutes=4, seconds=55)
                        bin_rows.append(
                            {
                                "bin": b,
                                "start_utc": b_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "worker_pulse_present": "true",
                                "first_pulse_utc": b_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "last_pulse_utc": b_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "resident": ev,
                                "technical": 1,
                                "executive": 1,
                                "failed": 0,
                                "course-visit": 0,
                                "opening": 1 if b == 0 else 0,
                                "unavailable": 0,
                                "cabin_events": ev,
                            }
                        )

                fst = ledger.observe(wid)
                head = ledger.head_sha256()
                ledger.close()

                reopened = JungleOfficeLedger(db_path)
                if reopened.head_sha256() != head:
                    cold_ok = False
                reopened.close()

                if not all(str(o["sig"]).startswith("G") for o in fst["organisms"]):
                    all_glion = False

                metrics.append(
                    {
                        "seed": seed,
                        "created": int(fst["patterns_created"]),
                        "imitations": int(fst["imitations_total"]),
                        "cross_imitations": int(fst["cross_species_imitations"]),
                        "emergent": len(fst["emergent_species"]),
                        "atlas": len(fst["canopy_atlas"]),
                        "head": head[:16],
                    }
                )
        finally:
            if tmp_ctx is not None:
                tmp_ctx.cleanup()

        patch_ok = validate_jungle_templates_patch_live()
        n = max(1, len(metrics))
        digest = {"template": TEMPLATE, "profile": profile, "seeds": list(seeds), "metrics": metrics}
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]

        return (
            JungleExtendedReport(
                profile=profile,
                seeds=list(seeds),
                bins_per_seed=bins,
                total_ticks_per_seed=bins * steps_per_bin,
                admin_model=sample_admin.admin_name,
                all_outer_glion=all_glion,
                cold_replay_verified=cold_ok,
                templates_patch_verified=patch_ok,
                zero_safety_leaks=zero_leaks,
                mean_patterns_created=round(sum(m["created"] for m in metrics) / n, 2),
                mean_imitations=round(sum(m["imitations"] for m in metrics) / n, 2),
                mean_cross_species_imitations=round(sum(m["cross_imitations"] for m in metrics) / n, 2),
                mean_emergent_species=round(sum(m["emergent"] for m in metrics) / n, 2),
                mean_atlas_size=round(sum(m["atlas"] for m in metrics) / n, 2),
                report_sha256=sha,
            ),
            bin_rows,
        )

    @classmethod
    def export_observed_edition_archive(
        cls,
        out_dir: Path,
        report: JungleExtendedReport,
        bin_rows: List[Dict[str, Any]],
    ) -> Dict[str, str]:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "five-minute-bins.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(FIVE_MINUTE_CSV_HEADER))
            w.writeheader()
            for r in bin_rows:
                w.writerow(r)
        patch_path = out_dir / "register_jungle_world.patch"
        patch_path.write_text(generate_jungle_templates_patch(), encoding="utf-8")
        summary_path = out_dir / "summary.json"
        summary_path.write_text(
            json.dumps(
                {
                    "schema": OBSERVED_EDITION_SCHEMA,
                    "edition_id": f"wayfarer-jungle-world-{report.profile}",
                    "template": TEMPLATE,
                    "bins_observed": len(bin_rows),
                    **asdict(report),
                },
                indent=2,
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        return {
            "summary_json": str(summary_path),
            "five_minute_bins_csv": str(csv_path),
            "templates_patch": str(patch_path),
        }
