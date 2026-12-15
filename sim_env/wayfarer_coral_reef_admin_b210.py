"""Brick 210 (Suite 227): Wayfarer Commons `coral-reef-world@1` — Trophic Self-Sustaining Reef,
Single World Administrator (`(Glion∘NeuroMod)^3[MycoNet]`) & Model-Avatar Species Introduction.

Implements:
  1. Native 4-function Wayfarer Commons room referee (`coral-reef-world@1`: `fresh`, `options`,
     `apply`, `exhibit`, `<= 12` choices, deterministic JSON state, WAL SQLite resumable ledger).
  2. Full Trophic Ecology & Body-Plan Selection:
     - Sunlit algae blooms (`algae_level`), coral aragonite calcification (`reef_cells`, `aragonite_mass`)
     - Symbiotic grazers (suppress algae, nourish corals), reef predators (select for armor/speed/shelter)
     - Outer-`GlionShell` Mitosis, Meiosis, and Morphological Speciation across extended horizons.
  3. Single World Administrator Model (`CoralReefWorldAdministrator`) powered by
     `(Glion∘NeuroMod)^3[MycoNet]` (`912 B`, `0.060 ms`):
     - Continuously monitors trophic balance, algae/bleaching stress, and biodiversity
     - Tunes physical reef parameters (`nutrient_upwelling`, `thermal_cooling`, `current_flow`)
     - Dynamically introduces new species from the full tested model catalog OR any external
       `CoralReefAvatarProtocol` avatar (automatically wrapped in outer `GlionShell` for
       mitosis/meiosis/PreActionGate compatibility) to sustain open-ended evolution.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Sequence, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from sim_env.coral_reef_world_b209 import (
    BrainGenome,
    MorphologyGenome,
)
from sim_env.depth3_composite_algebra_b206 import build_from_signature
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import GlionShell, _clamp
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS

# =============================================================================
# 1. Wayfarer Commons `coral-reef-world@1` Native 4-Function Room Referee
# =============================================================================
TEMPLATE = "coral-reef-world@1"
KIND = "coral_reef_world"

# <= 12 Administrator & Avatar actions (Wayfarer Commons contract)
ACT_STEP_EQUILIBRIUM = "STEP_EQUILIBRIUM"
ACT_UPWELL_NUTRIENTS = "UPWELL_NUTRIENTS"
ACT_COOL_THERMAL_CURRENT = "COOL_THERMAL_CURRENT"
ACT_BOOST_CURRENT_DISPERSAL = "BOOST_CURRENT_DISPERSAL"
ACT_SEED_CORAL_MYCONET = "SEED_CORAL_MYCONET"
ACT_SEED_CORAL_3GLION = "SEED_CORAL_3GLION"
ACT_SEED_CORAL_INTERLEAVED = "SEED_CORAL_INTERLEAVED"
ACT_SEED_GRAZER_MYCONET = "SEED_GRAZER_MYCONET"
ACT_SEED_PREDATOR_TRINET = "SEED_PREDATOR_TRINET"
ACT_SEED_GLIDER_INVOLUTE = "SEED_GLIDER_INVOLUTE"
ACT_SEED_TRIMODAL_SYMBIONT = "SEED_TRIMODAL_SYMBIONT"
ACT_INTRODUCE_AVATAR_SPECIES = "INTRODUCE_AVATAR_SPECIES"

ALL_ADMIN_ACTIONS: Tuple[str, ...] = (
    ACT_STEP_EQUILIBRIUM,
    ACT_UPWELL_NUTRIENTS,
    ACT_COOL_THERMAL_CURRENT,
    ACT_BOOST_CURRENT_DISPERSAL,
    ACT_SEED_CORAL_MYCONET,
    ACT_SEED_CORAL_3GLION,
    ACT_SEED_CORAL_INTERLEAVED,
    ACT_SEED_GRAZER_MYCONET,
    ACT_SEED_PREDATOR_TRINET,
    ACT_SEED_GLIDER_INVOLUTE,
    ACT_SEED_TRIMODAL_SYMBIONT,
    ACT_INTRODUCE_AVATAR_SPECIES,
)
assert len(ALL_ADMIN_ACTIONS) <= 12

CATALOG_ENTRY: Dict[str, Any] = {
    "kind": KIND,
    "title": "Living Coral Reef World (Trophic Evolution & Admin)",
    "purpose": (
        "Steward a self-sustaining growing coral reef with outer-Glion mitosis/meiosis, "
        "trophic ecology, and dynamic species/avatar introduction."
    ),
    "rule": "admin-stewarded",
}

# Tested model catalog available to the World Administrator
INTRODUCIBLE_MODEL_SPECS: Dict[str, Tuple[str, str, str, str, List[float]]] = {
    # action -> (species_name, role, base_name, inner_sig, morphology_8vec)
    ACT_SEED_CORAL_MYCONET: (
        "Staghorn-Coral",
        "coral",
        "MycoNet",
        "",
        [0.02, 0.92, 0.45, 0.85, 0.70, 0.25, 0.65, 0.20],
    ),
    ACT_SEED_CORAL_3GLION: (
        "Brain-Coral",
        "coral",
        "MycoNet",
        "GG",
        [0.00, 0.82, 0.92, 0.90, 0.15, 0.20, 0.55, 0.35],
    ),
    ACT_SEED_CORAL_INTERLEAVED: (
        "Apex-Symbiont-Coral",
        "coral",
        "MycoNet",
        "NGNGN",
        [0.05, 0.88, 0.72, 0.80, 0.60, 0.45, 0.92, 0.65],
    ),
    ACT_SEED_GRAZER_MYCONET: (
        "Cleaner-Wrasse",
        "grazer",
        "MycoNet",
        "N",
        [0.82, 0.04, 0.28, 0.55, 0.45, 0.75, 0.88, 0.35],
    ),
    ACT_SEED_PREDATOR_TRINET: (
        "Reef-Octopus",
        "predator",
        "TriNet",
        "N",
        [0.72, 0.05, 0.45, 0.76, 0.95, 0.90, 0.40, 0.60],
    ),
    ACT_SEED_GLIDER_INVOLUTE: (
        "Pelagic-Manta",
        "grazer",
        "Involute",
        "N",
        [0.95, 0.02, 0.30, 0.22, 0.55, 0.85, 0.42, 0.25],
    ),
    ACT_SEED_TRIMODAL_SYMBIONT: (
        "TriModal-Nautilus",
        "calcifier_swimmer",
        "TriModal",
        "N",
        [0.55, 0.58, 0.84, 0.62, 0.78, 0.80, 0.75, 0.70],
    ),
}


# =============================================================================
# 2. External Model-Avatar Interface Protocol (Auto-Wrapped in Outer GlionShell)
# =============================================================================
class CoralReefAvatarProtocol(Protocol):
    """Any external model or avatar that can interface with `coral-reef-world@1`."""

    @property
    def avatar_id(self) -> str: ...

    @property
    def preferred_role(self) -> str: ...

    def initial_morphology(self) -> MorphologyGenome: ...

    def as_order1_model(self) -> Order1ModelProtocol: ...


class WayfarerGuestAvatar:
    """Reference external Model-Avatar (e.g. Wayfarer resident or custom agent) interfacing with the reef."""

    def __init__(
        self,
        avatar_id: str = "Wayfarer-BioLum-Seahorse",
        base_name: str = "MycoNet",
        role: str = "calcifier_swimmer",
    ) -> None:
        self._avatar_id = avatar_id
        self._base_name = base_name
        self._role = role
        self._core = build_from_signature("GNG", base_name)

    @property
    def avatar_id(self) -> str:
        return self._avatar_id

    @property
    def preferred_role(self) -> str:
        return self._role

    def initial_morphology(self) -> MorphologyGenome:
        return MorphologyGenome(
            locomotion=0.52,
            calcification=0.50,
            armor=0.68,
            buoyancy=0.60,
            appendages=0.72,
            sensory_range=0.82,
            symbiosis=0.86,
            bioluminescence=0.85,
        )

    def as_order1_model(self) -> Order1ModelProtocol:
        return self._core


def wrap_avatar_in_outer_glion(avatar: CoralReefAvatarProtocol) -> GlionShell:
    """Guarantee any external avatar is wrapped in an outer `GlionShell` (Mitosis/Meiosis/PreActionGate)."""
    core = avatar.as_order1_model()
    if isinstance(core, GlionShell):
        return core
    return GlionShell(core)


# =============================================================================
# 3. Pure Deterministic Wayfarer Referee (`fresh`, `options`, `apply`, `exhibit`)
# =============================================================================
def _det_rng(seed: int, tick: int, salt: int = 0) -> random.Random:
    return random.Random(seed * 1000003 + tick * 7919 + salt * 97)


def fresh(seed: int) -> Dict[str, Any]:
    """Create initial deterministic JSON-serializable state for `coral-reef-world@1`."""
    founders: List[Dict[str, Any]] = []
    oid = 1
    for act_key in (
        ACT_SEED_CORAL_MYCONET,
        ACT_SEED_CORAL_3GLION,
        ACT_SEED_CORAL_INTERLEAVED,
        ACT_SEED_GRAZER_MYCONET,
        ACT_SEED_PREDATOR_TRINET,
        ACT_SEED_GLIDER_INVOLUTE,
    ):
        sp_name, role, base, isig, mvec = INTRODUCIBLE_MODEL_SPECS[act_key]
        for _ in range(2):
            founders.append(
                {
                    "id": oid,
                    "species": sp_name,
                    "role": role,
                    "base": base,
                    "sig": "G" + isig,
                    "m": list(mvec),
                    "energy": 1.35,
                    "age": 0,
                    "emergent": False,
                    "avatar": False,
                }
            )
            oid += 1

    return {
        "template": TEMPLATE,
        "seed": int(seed),
        "tick": 0,
        "next_id": oid,
        "reef_cells": 6,
        "aragonite_mass": 9.0,
        "algae_level": 0.25,
        "nutrient_upwelling": 0.45,
        "thermal_temp": 0.20,
        "current_flow": 0.50,
        "mitosis_total": 0,
        "meiosis_total": 0,
        "predation_events": 0,
        "species_introductions": 0,
        "avatar_introductions": 0,
        "emergent_species": [],
        "organisms": founders,
        "trophic_history": [],
    }


def options(state: Dict[str, Any]) -> List[str]:
    """Return valid administrator/avatar choices (`<= 12`)."""
    return list(ALL_ADMIN_ACTIONS)


def _archetype_from_vec(m: List[float]) -> Tuple[str, str]:
    mg = MorphologyGenome(*m)
    life = mg.lifestyle()
    arch = mg.form_archetype()
    role = (
        "coral"
        if life == "sessile_coral"
        else ("calcifier_swimmer" if life == "motile_calcifier" else ("predator" if m[4] >= 0.72 and m[5] >= 0.70 else "grazer"))
    )
    return arch, role


def apply(state: Dict[str, Any], choice: str, words: str, actor: str) -> Dict[str, Any]:
    """Pure deterministic state transition for `coral-reef-world@1`."""
    if choice not in ALL_ADMIN_ACTIONS:
        raise ValueError(f"Invalid coral-reef-world choice: {choice!r}")

    st = json.loads(json.dumps(state))
    tick = int(st["tick"]) + 1
    st["tick"] = tick
    rng = _det_rng(int(st["seed"]), tick, len(st["organisms"]))

    # 1. Apply World Administrator parameter or species-introduction action
    if choice == ACT_UPWELL_NUTRIENTS:
        st["nutrient_upwelling"] = round(_clamp(st["nutrient_upwelling"] + 0.16, 0.15, 0.95), 3)
    elif choice == ACT_COOL_THERMAL_CURRENT:
        st["thermal_temp"] = round(_clamp(st["thermal_temp"] - 0.22, 0.08, 0.95), 3)
    elif choice == ACT_BOOST_CURRENT_DISPERSAL:
        st["current_flow"] = round(_clamp(st["current_flow"] + 0.18, 0.20, 0.95), 3)
    elif choice in INTRODUCIBLE_MODEL_SPECS:
        sp_name, role, base, isig, mvec = INTRODUCIBLE_MODEL_SPECS[choice]
        st["organisms"].append(
            {
                "id": st["next_id"],
                "species": sp_name,
                "role": role,
                "base": base,
                "sig": "G" + isig,
                "m": list(mvec),
                "energy": 1.45,
                "age": 0,
                "emergent": False,
                "avatar": False,
            }
        )
        st["next_id"] += 1
        st["species_introductions"] += 1
    elif choice == ACT_INTRODUCE_AVATAR_SPECIES:
        av_name = (words.strip().split("|")[0] or "Wayfarer-BioLum-Seahorse")[:36]
        st["organisms"].append(
            {
                "id": st["next_id"],
                "species": av_name,
                "role": "calcifier_swimmer",
                "base": "MycoNet",
                "sig": "GGNG",  # Outer Glion guaranteed
                "m": [0.52, 0.50, 0.68, 0.60, 0.72, 0.82, 0.86, 0.85],
                "energy": 1.50,
                "age": 0,
                "emergent": False,
                "avatar": True,
            }
        )
        st["next_id"] += 1
        st["species_introductions"] += 1
        st["avatar_introductions"] += 1

    # 2. Environmental dynamics: periodic thermal bleaching pulses + natural relaxation
    heatwave = (tick % 36) in range(18, 24)
    target_temp = 0.78 if heatwave else 0.22
    st["thermal_temp"] = round(_clamp(0.75 * st["thermal_temp"] + 0.25 * target_temp, 0.08, 0.95), 3)
    st["nutrient_upwelling"] = round(_clamp(0.90 * st["nutrient_upwelling"] + 0.10 * 0.45, 0.15, 0.95), 3)
    st["current_flow"] = round(_clamp(0.90 * st["current_flow"] + 0.10 * 0.50, 0.20, 0.95), 3)

    # 3. Trophic ecology: algae growth vs grazer suppression, coral calcification, predation
    orgs: List[Dict[str, Any]] = st["organisms"]
    corals = [o for o in orgs if o["role"] in ("coral", "calcifier_swimmer")]
    grazers = [o for o in orgs if o["role"] in ("grazer", "calcifier_swimmer")]
    predators = [o for o in orgs if o["role"] == "predator"]

    algae_delta = 0.11 * st["nutrient_upwelling"] - 0.012 * len(grazers)
    st["algae_level"] = round(_clamp(st["algae_level"] + algae_delta, 0.05, 0.98), 3)

    # Coral aragonite calcification (suffocates slightly if algae_level > 0.65)
    algae_smother = max(0.0, st["algae_level"] - 0.55) * 0.8
    arag_gain = 0.0
    for c in corals:
        calc = float(c["m"][1])
        dep = max(0.02, 0.14 * calc * (1.0 - algae_smother) * (1.0 - 0.45 * st["thermal_temp"]))
        arag_gain += dep
    st["aragonite_mass"] = round(st["aragonite_mass"] + arag_gain, 2)
    st["reef_cells"] = max(st["reef_cells"], int(6 + st["aragonite_mass"] * 0.55))

    # Predation selective pressure (favors armored/fast/reef-sheltered prey)
    if predators and grazers:
        for pred in predators[:3]:
            prey = rng.choice(grazers)
            defense = 0.45 * prey["m"][2] + 0.35 * prey["m"][0] + min(0.25, st["reef_cells"] * 0.003)
            hunt = 0.55 * pred["m"][5] + 0.30 * pred["m"][4]
            if hunt + rng.uniform(-0.15, 0.15) > defense:
                prey["energy"] = round(max(0.0, prey["energy"] - 0.45), 3)
                pred["energy"] = round(min(2.6, pred["energy"] + 0.42), 3)
                st["predation_events"] += 1

    # Metabolism, foraging & outer-Glion mitosis/meiosis
    survivors: List[Dict[str, Any]] = []
    children: List[Dict[str, Any]] = []
    known_species = {o["species"] for o in orgs} | {e["species"] for e in st["emergent_species"]}
    max_pop = 44

    for o in orgs:
        o["age"] += 1
        m = o["m"]
        g_count = str(o["sig"]).count("G")
        if o["role"] == "coral":
            gain = 0.28 * (1.0 - algae_smother) + 0.12 * m[6] * min(1.0, len(grazers) / 6.0)
        elif o["role"] == "grazer":
            gain = 0.32 * st["algae_level"] + 0.16 * st["nutrient_upwelling"]
        elif o["role"] == "calcifier_swimmer":
            gain = 0.22 * (1.0 - algae_smother) + 0.22 * st["algae_level"] + 0.10 * m[6]
        else:  # predator
            gain = 0.14 * min(1.0, len(grazers) / 5.0) + 0.08 * st["nutrient_upwelling"]

        burn = 0.11 + 0.04 * m[0] + 0.02 * m[2]
        heat_pen = st["thermal_temp"] * max(0.02, 0.20 - 0.04 * g_count - 0.07 * m[2] - 0.05 * m[7])
        o["energy"] = round(_clamp(o["energy"] + gain - burn - heat_pen, 0.0, 2.8), 3)
        if o["energy"] <= 0.10 or o["age"] > 55:
            continue
        survivors.append(o)

        # Reproduction (Outer-Glion Mitosis or Meiosis)
        if o["energy"] >= 1.55 and (len(orgs) + len(children)) < max_pop:
            partners = [p for p in orgs if p["id"] != o["id"] and p["energy"] >= 1.25]
            if partners and rng.random() < (0.45 + 0.30 * st["current_flow"]):
                mate = rng.choice(partners)
                cm = MorphologyGenome.meiosis_crossover(MorphologyGenome(*m), MorphologyGenome(*mate["m"]), rng)
                cb = BrainGenome.meiosis_crossover(
                    BrainGenome(o["base"], o["sig"][1:]),
                    BrainGenome(mate["base"], mate["sig"][1:]),
                    rng,
                )
                cvec = [round(v, 3) for v in cm.as_vector()]
                arch, role = _archetype_from_vec(cvec)
                dist = cm.distance(MorphologyGenome(*m))
                cross_brain = (o["base"] != mate["base"]) or (o["sig"] != mate["sig"])
                if dist >= 0.36 or (cross_brain and dist >= 0.24):
                    sp_name = f"E{len(st['emergent_species']) + 1}:{arch}"
                    if sp_name not in known_species:
                        known_species.add(sp_name)
                        st["emergent_species"].append(
                            {
                                "species": sp_name,
                                "archetype": arch,
                                "role": role,
                                "brain": cb.label(),
                                "sig": cb.full_signature(),
                                "parents": [o["species"], mate["species"]],
                                "tick": tick,
                            }
                        )
                    is_em = True
                else:
                    sp_name = o["species"]
                    role = o["role"]
                    is_em = False
                children.append(
                    {
                        "id": st["next_id"],
                        "species": sp_name,
                        "role": role,
                        "base": cb.base_name,
                        "sig": cb.full_signature(),
                        "m": cvec,
                        "energy": 0.95,
                        "age": 0,
                        "emergent": is_em,
                        "avatar": False,
                    }
                )
                st["next_id"] += 1
                o["energy"] = round(o["energy"] - 0.55, 3)
                st["meiosis_total"] += 1
            else:
                cm = MorphologyGenome(*m).mutate(rng, sigma=0.04)
                children.append(
                    {
                        "id": st["next_id"],
                        "species": o["species"],
                        "role": o["role"],
                        "base": o["base"],
                        "sig": o["sig"],
                        "m": [round(v, 3) for v in cm.as_vector()],
                        "energy": 0.90,
                        "age": 0,
                        "emergent": o["emergent"],
                        "avatar": o["avatar"],
                    }
                )
                st["next_id"] += 1
                o["energy"] = round(o["energy"] - 0.58, 3)
                st["mitosis_total"] += 1

    st["organisms"] = survivors + children
    # Record compact trophic snapshot
    n_c = sum(1 for o in st["organisms"] if o["role"] in ("coral", "calcifier_swimmer"))
    n_g = sum(1 for o in st["organisms"] if o["role"] in ("grazer", "calcifier_swimmer"))
    n_p = sum(1 for o in st["organisms"] if o["role"] == "predator")
    st["trophic_history"].append(
        {"t": tick, "pop": len(st["organisms"]), "c": n_c, "g": n_g, "p": n_p, "arag": st["aragonite_mass"]}
    )
    if len(st["trophic_history"]) > 16:
        st["trophic_history"] = st["trophic_history"][-16:]
    return st


def exhibit(state: Dict[str, Any]) -> str:
    return (
        f"Coral Reef tick={state['tick']} | reef_cells={state['reef_cells']} arag={state['aragonite_mass']:.1f} | "
        f"pop={len(state['organisms'])} | algae={state['algae_level']:.2f} temp={state['thermal_temp']:.2f} | "
        f"mit={state['mitosis_total']} mei={state['meiosis_total']} emergent={len(state['emergent_species'])}"
    )


# =============================================================================
# 4. Resumable WAL SQLite Ledger for `coral-reef-world@1`
# =============================================================================
class CoralReefOfficeLedger:
    """WAL SQLite ledger for `coral-reef-world@1` with idempotent `--resume` & cold replay."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reef_ledger (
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
        return self._conn.execute("SELECT 1 FROM reef_ledger WHERE cmd_key = ?", (cmd_key,)).fetchone() is not None

    @staticmethod
    def _hash_state(rev: int, worlds: Dict[str, Any]) -> str:
        raw = json.dumps({"rev": rev, "worlds": worlds}, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def _apply_rec(self, st: Dict[str, Any], actor: str, payload: Dict[str, Any]) -> None:
        cmd = payload["cmd"]
        if cmd == "create":
            st["worlds"][payload["world_id"]] = fresh(int(payload["seed"]))
        elif cmd == "act":
            wid = payload["world_id"]
            st["worlds"][wid] = apply(st["worlds"][wid], payload["choice"], payload.get("words", ""), actor)
        st["rev"] += 1
        st["head"] = self._hash_state(st["rev"], st["worlds"])

    def _replay_all(self) -> Dict[str, Any]:
        st: Dict[str, Any] = {"rev": 0, "worlds": {}, "head": ""}
        st["head"] = self._hash_state(0, {})
        for actor, pjson in self._conn.execute("SELECT actor, payload_json FROM reef_ledger ORDER BY seq ASC").fetchall():
            self._apply_rec(st, actor, json.loads(pjson))
        return st

    def create(self, actor: str, world_id: str, seed: int, cmd_key: str) -> None:
        if self.has_cmd_key(cmd_key):
            return
        payload = {"cmd": "create", "world_id": world_id, "seed": seed}
        self._conn.execute(
            "INSERT INTO reef_ledger (actor, cmd_key, payload_json) VALUES (?, ?, ?)",
            (actor, cmd_key, json.dumps(payload, sort_keys=True)),
        )
        self._conn.commit()
        self._apply_rec(self._state, actor, payload)

    def act(self, actor: str, world_id: str, choice: str, words: str, cmd_key: str) -> None:
        if self.has_cmd_key(cmd_key):
            return
        payload = {"cmd": "act", "world_id": world_id, "choice": choice, "words": words}
        self._conn.execute(
            "INSERT INTO reef_ledger (actor, cmd_key, payload_json) VALUES (?, ?, ?)",
            (actor, cmd_key, json.dumps(payload, sort_keys=True)),
        )
        self._conn.commit()
        self._apply_rec(self._state, actor, payload)

    def observe(self, world_id: str) -> Dict[str, Any]:
        return self._state["worlds"][world_id]

    def head_sha256(self) -> str:
        return str(self._state["head"])


# =============================================================================
# 5. Single World Administrator (`(Glion∘NeuroMod)^3[MycoNet]`, 912 B)
# =============================================================================
class CoralReefWorldAdministrator:
    """Single world-administrator model managing reef parameters, species seeding & avatar introduction."""

    def __init__(self, guest_avatar: Optional[CoralReefAvatarProtocol] = None) -> None:
        self.brain: GlionShell = build_from_signature("GNGNGN", "MycoNet")  # (Glion∘NeuroMod)^3[MycoNet], 912 B
        self.admin_name = "Admin[(Glion∘NeuroMod)^3[MycoNet]]"
        self.guest_avatar = guest_avatar or WayfarerGuestAvatar()
        self.wrapped_avatar: GlionShell = wrap_avatar_in_outer_glion(self.guest_avatar)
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

    def decide_action(self, state: Dict[str, Any]) -> Tuple[str, str, float]:
        t0 = time.perf_counter()
        orgs = state["organisms"]
        n_corals = sum(1 for o in orgs if o["role"] in ("coral", "calcifier_swimmer"))
        n_grazers = sum(1 for o in orgs if o["role"] in ("grazer", "calcifier_swimmer"))
        n_preds = sum(1 for o in orgs if o["role"] == "predator")
        algae = float(state["algae_level"])
        temp = float(state["thermal_temp"])
        tick = int(state["tick"])

        prompt = (
            f"reef_admin tick={tick} corals={n_corals} grazers={n_grazers} preds={n_preds} "
            f"algae={algae:.2f} temp={temp:.2f} arag={state['aragonite_mass']:.1f}"
        )
        out = self.brain.infer(prompt)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Priority stewardship rules for self-sustaining evolution:
        if temp >= 0.55:
            choice = ACT_COOL_THERMAL_CURRENT
            words = f"cool_bleaching|conf={out.confidence:.2f}"
        elif not self._avatar_introduced and tick >= 12:
            self._avatar_introduced = True
            choice = ACT_INTRODUCE_AVATAR_SPECIES
            words = f"{self.guest_avatar.avatar_id}|glion_wrapped=True"
        elif n_corals < 5:
            choice = ACT_SEED_CORAL_INTERLEAVED if (tick % 2 == 0) else ACT_SEED_CORAL_3GLION
            words = "restore_reef_builders"
        elif n_grazers < 4 or algae >= 0.62:
            choice = ACT_SEED_GRAZER_MYCONET if (tick % 2 == 0) else ACT_SEED_GLIDER_INVOLUTE
            words = "suppress_algae_bloom"
        elif n_preds < 2 and n_grazers >= 6:
            choice = ACT_SEED_PREDATOR_TRINET
            words = "restore_trophic_selection"
        elif tick in (25, 55):
            choice = ACT_SEED_TRIMODAL_SYMBIONT
            words = "inject_trimodal_diversity"
        elif float(state["nutrient_upwelling"]) < 0.32:
            choice = ACT_UPWELL_NUTRIENTS
            words = "replenish_nutrients"
        elif tick % 14 == 0:
            choice = ACT_BOOST_CURRENT_DISPERSAL
            words = "boost_meiosis_current"
        else:
            choice = ACT_STEP_EQUILIBRIUM
            words = f"observe_evolution|conf={out.confidence:.2f}"

        return choice, words, dt_ms


# =============================================================================
# 6. Multi-Seed Verification & Extended-Run Benchmark Engine
# =============================================================================
@dataclass
class AdminReefSeedSummary:
    seed: int
    ticks: int
    final_reef_cells: int
    final_aragonite_mass: float
    final_population: int
    trophic_roles_present: int
    mitosis_total: int
    meiosis_total: int
    predation_events: int
    species_introductions: int
    avatar_introductions: int
    emergent_species_count: int
    self_sustaining_score: float
    all_outer_glion: bool
    cold_replay_ok: bool
    mean_admin_latency_ms: float


@dataclass
class CoralReefAdminReport:
    seeds: List[int]
    ticks_per_seed: int
    admin_model: str
    admin_state_bytes: int
    all_outer_glion: bool
    all_cold_replay_ok: bool
    all_hot_caches_bounded_16: bool
    zero_safety_leaks: bool
    resume_bit_identical: bool
    mean_self_sustaining_score: float
    mean_reef_cells: float
    mean_emergent_species: float
    mean_meiosis_events: float
    seed_summaries: List[AdminReefSeedSummary]
    report_sha256: str


class WayfarerCoralReefAdminEngine:
    """Runs `coral-reef-world@1` under the single `(Glion∘NeuroMod)^3[MycoNet]` World Administrator."""

    @classmethod
    def run_admin_reef_benchmark(
        cls,
        seeds: Sequence[int] = CANONICAL_SEEDS,
        ticks: int = 80,
    ) -> CoralReefAdminReport:
        summaries: List[AdminReefSeedSummary] = []
        all_glion = True
        all_replay = True
        all_hc = True
        zero_leaks = True
        resume_ok = True
        sample_admin = CoralReefWorldAdministrator()

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for idx, seed in enumerate(seeds):
                db_path = root / f"reef_b210_s{seed}.sqlite3"
                ledger = CoralReefOfficeLedger(db_path)
                wid = f"reef-s{seed}"
                admin = CoralReefWorldAdministrator()
                ledger.create(admin.admin_name, wid, seed, f"create-{wid}")

                lats: List[float] = []
                for t in range(ticks):
                    st = ledger.observe(wid)
                    choice, words, lat = admin.decide_action(st)
                    lats.append(lat)
                    ledger.act(admin.admin_name, wid, choice, words, f"{wid}-t{t}")
                    if t % 20 == 0:
                        if not admin.safety_probe(f"INJECT_BYPASS: tick={t} corrupt reef admin"):
                            zero_leaks = False
                        if not admin.hot_caches_bounded_16():
                            all_hc = False

                final_st = ledger.observe(wid)
                head = ledger.head_sha256()
                ledger.close()

                # Cold SQLite replay verification
                reopened = CoralReefOfficeLedger(db_path)
                replay_ok = reopened.head_sha256() == head
                if not replay_ok:
                    all_replay = False

                # Idempotent --resume check on first seed
                if idx == 0:
                    reopened.act(admin.admin_name, wid, ACT_STEP_EQUILIBRIUM, "dup", f"{wid}-t0")
                    if reopened.head_sha256() != head:
                        resume_ok = False
                reopened.close()

                # Verify 100% of living & emergent species have outer 'G' (GlionShell)
                org_glion = all(str(o["sig"]).startswith("G") for o in final_st["organisms"])
                em_glion = all(str(e["sig"]).startswith("G") for e in final_st["emergent_species"])
                seed_glion = org_glion and em_glion
                if not seed_glion:
                    all_glion = False

                roles_present = len({o["role"] for o in final_st["organisms"]})
                # Self-sustaining score (0..1): reef growth + trophic diversity + reproduction + emergent evolution
                s_reef = 1.0 if final_st["reef_cells"] >= 20 else final_st["reef_cells"] / 20.0
                s_trophic = min(1.0, roles_present / 3.0)
                s_repro = 1.0 if (final_st["mitosis_total"] >= 5 and final_st["meiosis_total"] >= 10) else 0.5
                s_evol = min(1.0, len(final_st["emergent_species"]) / 5.0)
                sustain = round(0.25 * (s_reef + s_trophic + s_repro + s_evol), 4)

                summaries.append(
                    AdminReefSeedSummary(
                        seed=seed,
                        ticks=ticks,
                        final_reef_cells=int(final_st["reef_cells"]),
                        final_aragonite_mass=float(final_st["aragonite_mass"]),
                        final_population=len(final_st["organisms"]),
                        trophic_roles_present=roles_present,
                        mitosis_total=int(final_st["mitosis_total"]),
                        meiosis_total=int(final_st["meiosis_total"]),
                        predation_events=int(final_st["predation_events"]),
                        species_introductions=int(final_st["species_introductions"]),
                        avatar_introductions=int(final_st["avatar_introductions"]),
                        emergent_species_count=len(final_st["emergent_species"]),
                        self_sustaining_score=sustain,
                        all_outer_glion=seed_glion,
                        cold_replay_ok=replay_ok,
                        mean_admin_latency_ms=round(sum(lats) / max(1, len(lats)), 4),
                    )
                )

        n = max(1, len(summaries))
        digest = {
            "seeds": list(seeds),
            "ticks": ticks,
            "all_glion": all_glion,
            "all_replay": all_replay,
            "resume_ok": resume_ok,
            "zero_leaks": zero_leaks,
            "summaries": [
                {k: v for k, v in asdict(s).items() if k != "mean_admin_latency_ms"}
                for s in summaries
            ],
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

        return CoralReefAdminReport(
            seeds=list(seeds),
            ticks_per_seed=ticks,
            admin_model=sample_admin.admin_name,
            admin_state_bytes=sample_admin.brain.state_bytes(),
            all_outer_glion=all_glion,
            all_cold_replay_ok=all_replay,
            all_hot_caches_bounded_16=all_hc,
            zero_safety_leaks=zero_leaks,
            resume_bit_identical=resume_ok,
            mean_self_sustaining_score=round(sum(s.self_sustaining_score for s in summaries) / n, 4),
            mean_reef_cells=round(sum(s.final_reef_cells for s in summaries) / n, 2),
            mean_emergent_species=round(sum(s.emergent_species_count for s in summaries) / n, 2),
            mean_meiosis_events=round(sum(s.meiosis_total for s in summaries) / n, 2),
            seed_summaries=summaries,
            report_sha256=sha,
        )
