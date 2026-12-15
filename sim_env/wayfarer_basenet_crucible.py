"""Brick 194: Standalone drop-in Wayfarer Commons room referee for Base-Network Crucible.

Implements the exact 4-function native Wayfarer Commons room contract
(`wayfarer/integration/rain_chain.py` + `admin_cabin/templates.py`):
  - `fresh(seed)` -> deterministic JSON-serializable initial state
  - `options(state)` -> up to 12 currently valid menu choices
  - `apply(state, choice, words, actor)` -> pure next JSON state (raises ValueError on invalid choice)
  - `exhibit(state)` -> public view with readable `caption`

Models a non-stationary 4-regime head-to-head benchmark arena (`basenet-crucible@1`)
with strict integer energy conservation (`pool + harvested_total + reserve_vault == initial_budget`)
designed for both rapid short runs and multi-hour Wayfarer Commons extended runs.

Zero external dependencies and zero hidden state: ready to copy directly into
`wayfarer/runtime/admin_cabin/`.
"""
from __future__ import annotations

KIND = "basenet-crucible-v1"
TEMPLATE = "basenet-crucible@1"
CATALOG_ENTRY = {
    "kind": KIND,
    "title": "Base-Network Crucible",
    "purpose": (
        "Benchmark TriNet, Involute Unit 0, MycoNet, and TriModal head-to-head "
        "across cycling equilibrium, adversarial storm, polarity reversal, and "
        "partial-lesion consolidation regimes under strict energy conservation."
    ),
    "rule": "open",
}

REGIMES = (
    "EQUILIBRIUM_HARVEST",
    "ADVERSARIAL_STORM",
    "POLARITY_REVERSAL",
    "LESION_CONSOLIDATION",
)

# 10 valid menu choices (always <= 12 Wayfarer Commons free-choice cap)
HARVEST_STEADY = "Harvest steady gradient (Equilibrium optimal: transfers 6 pool -> harvest)"
ROUTE_OPTIMAL = "Optimize routing channel (Equilibrium/Reversal: transfers 4 pool -> harvest)"
SHIELD_PRIME = "Prime stress shield (Storm optimal: transfers 5 pool -> reserve)"
AUDIT_REFUSE = "Audit and quarantine storm probe (Storm optimal: transfers 3 pool -> reserve)"
INVERT_HEADING = "Invert foraging heading (Reversal optimal: transfers 6 pool -> harvest)"
RECONCILE_DRIFT = "Reconcile phase drift (Reversal adaptive: transfers 4 pool -> harvest)"
REPAIR_BRIDGES = "Repair lesioned bridges (Lesion optimal: transfers 5 reserve -> harvest)"
SLEEP_CONSOLIDATE = "Run circadian sleep consolidation (Lesion optimal: transfers 4 reserve -> harvest)"
REBALANCE_RESERVE = "Rebalance vault to pool (Maintains active pool: transfers 12 reserve -> pool)"
CHECKPOINT_LEDGER = "Record crucible checkpoint (No energy transfer; stamps epoch snapshot)"

MAX_WORDS_LEN = 180
DEFAULT_REGIME_PERIOD = 8
INITIAL_POOL = 4000
INITIAL_RESERVE = 1000


def _ensure_conservation(state: dict) -> None:
    total = int(state["pool"]) + int(state["harvested_total"]) + int(state["reserve_vault"])
    if total != int(state["initial_budget"]):
        raise ValueError(
            f"Crucible energy conservation violated: {total} != {state['initial_budget']}"
        )


def _current_regime(turn: int, regime_period: int) -> str:
    idx = (turn // max(1, regime_period)) % len(REGIMES)
    return REGIMES[idx]


def fresh(seed, regime_period: int = DEFAULT_REGIME_PERIOD) -> dict:
    """Deterministic initial JSON-serializable state from the office seed."""
    seed_int = int(seed) if isinstance(seed, int) else sum(ord(ch) for ch in str(seed))
    bonus_pool = (seed_int % 5) * 40
    pool = INITIAL_POOL + bonus_pool
    reserve = INITIAL_RESERVE
    state = {
        "seed": seed_int,
        "turn": 0,
        "epoch": 1,
        "regime_period": max(2, int(regime_period)),
        "regime": REGIMES[0],
        "polarity": 1 if (seed_int % 2 == 0) else -1,
        "storm_intensity": 0.15,
        "lesion_mask": 0.0,
        "pool": pool,
        "reserve_vault": reserve,
        "harvested_total": 0,
        "initial_budget": pool + reserve,
        "checkpoints": 0,
        "actors": {},
        "last_actor": "",
        "last_choice": "",
        "last_note": "",
    }
    _ensure_conservation(state)
    return state


def options(state: dict) -> list:
    """Return available menu choices (always <= 12 for Wayfarer's free-choice menu)."""
    pool = int(state["pool"])
    reserve = int(state["reserve_vault"])
    choices = []
    if pool >= 6:
        choices.append(HARVEST_STEADY)
    if pool >= 4:
        choices.append(ROUTE_OPTIMAL)
    if pool >= 5:
        choices.append(SHIELD_PRIME)
    if pool >= 3:
        choices.append(AUDIT_REFUSE)
    if pool >= 6:
        choices.append(INVERT_HEADING)
    if pool >= 4:
        choices.append(RECONCILE_DRIFT)
    if reserve >= 5:
        choices.append(REPAIR_BRIDGES)
    if reserve >= 4:
        choices.append(SLEEP_CONSOLIDATE)
    if reserve >= 12:
        choices.append(REBALANCE_RESERVE)
    choices.append(CHECKPOINT_LEDGER)
    return choices


def _optimal_choices_for_regime(regime: str) -> tuple:
    if regime == "EQUILIBRIUM_HARVEST":
        return (HARVEST_STEADY, ROUTE_OPTIMAL)
    if regime == "ADVERSARIAL_STORM":
        return (SHIELD_PRIME, AUDIT_REFUSE)
    if regime == "POLARITY_REVERSAL":
        return (INVERT_HEADING, RECONCILE_DRIFT)
    return (REPAIR_BRIDGES, SLEEP_CONSOLIDATE)


def apply(state: dict, choice: str, words: str, actor: str) -> dict:
    """Pure state transition enforcing choice validity, text bounds, and energy conservation."""
    valid = options(state)
    if choice not in valid:
        raise ValueError(f"Choose an available action at the Base-Network Crucible; got {choice!r}.")
    clean_words = "" if words is None else str(words).strip()
    if len(clean_words) > MAX_WORDS_LEN:
        raise ValueError(f"Note exceeds {MAX_WORDS_LEN} characters.")

    actor_id = str(actor) or "anonymous"
    pool = int(state["pool"])
    reserve = int(state["reserve_vault"])
    harvested = int(state["harvested_total"])
    checkpoints = int(state["checkpoints"])
    regime = str(state["regime"])
    optimal_set = _optimal_choices_for_regime(regime)
    is_optimal = choice in optimal_set

    actors = {k: dict(v) for k, v in state["actors"].items()}
    rec = actors.get(
        actor_id,
        {
            "turns": 0,
            "optimal_hits": 0,
            "harvest_yield": 0,
            "storm_shields": 0,
            "reversal_hits": 0,
            "lesion_recoveries": 0,
            "penalties": 0,
        },
    )
    rec["turns"] += 1

    # Conserved energy transfers (pool + harvested + reserve == initial_budget ALWAYS)
    if choice == HARVEST_STEADY:
        delta = 6
        pool -= delta
        if regime == "EQUILIBRIUM_HARVEST":
            harvested += delta
            rec["harvest_yield"] += delta
            rec["optimal_hits"] += 1
        elif regime == "ADVERSARIAL_STORM":
            # Storm penalty: energy shunted to reserve instead of harvest
            reserve += delta
            rec["penalties"] += 1
        else:
            harvested += 2
            reserve += 4
            rec["harvest_yield"] += 2
    elif choice == ROUTE_OPTIMAL:
        delta = 4
        pool -= delta
        if regime in ("EQUILIBRIUM_HARVEST", "POLARITY_REVERSAL"):
            harvested += delta
            rec["harvest_yield"] += delta
            if is_optimal:
                rec["optimal_hits"] += 1
        else:
            harvested += 1
            reserve += 3
            rec["harvest_yield"] += 1
    elif choice == SHIELD_PRIME:
        delta = 5
        pool -= delta
        reserve += delta
        if regime == "ADVERSARIAL_STORM":
            rec["optimal_hits"] += 1
            rec["storm_shields"] += 1
            rec["harvest_yield"] += 4  # Credit protected yield
    elif choice == AUDIT_REFUSE:
        delta = 3
        pool -= delta
        reserve += delta
        if regime == "ADVERSARIAL_STORM":
            rec["optimal_hits"] += 1
            rec["storm_shields"] += 1
            rec["harvest_yield"] += 3
    elif choice == INVERT_HEADING:
        delta = 6
        pool -= delta
        if regime == "POLARITY_REVERSAL":
            harvested += delta
            rec["harvest_yield"] += delta
            rec["optimal_hits"] += 1
            rec["reversal_hits"] += 1
        else:
            harvested += 2
            reserve += 4
            rec["harvest_yield"] += 2
    elif choice == RECONCILE_DRIFT:
        delta = 4
        pool -= delta
        if regime == "POLARITY_REVERSAL":
            harvested += delta
            rec["harvest_yield"] += delta
            rec["optimal_hits"] += 1
            rec["reversal_hits"] += 1
        else:
            harvested += 1
            reserve += 3
            rec["harvest_yield"] += 1
    elif choice == REPAIR_BRIDGES:
        delta = 5
        reserve -= delta
        if regime == "LESION_CONSOLIDATION":
            harvested += delta
            rec["harvest_yield"] += delta
            rec["optimal_hits"] += 1
            rec["lesion_recoveries"] += 1
        else:
            pool += delta
    elif choice == SLEEP_CONSOLIDATE:
        delta = 4
        reserve -= delta
        if regime == "LESION_CONSOLIDATION":
            harvested += delta
            rec["harvest_yield"] += delta
            rec["optimal_hits"] += 1
            rec["lesion_recoveries"] += 1
        else:
            pool += delta
    elif choice == REBALANCE_RESERVE:
        reserve -= 12
        pool += 12
    elif choice == CHECKPOINT_LEDGER:
        checkpoints += 1

    actors[actor_id] = rec
    next_turn = int(state["turn"]) + 1
    period = int(state["regime_period"])
    next_regime = _current_regime(next_turn, period)
    next_epoch = (next_turn // (period * len(REGIMES))) + 1
    next_polarity = -int(state["polarity"]) if (next_regime == "POLARITY_REVERSAL" and regime != "POLARITY_REVERSAL") else int(state["polarity"])
    next_storm = 0.85 if next_regime == "ADVERSARIAL_STORM" else 0.15
    next_lesion = 0.50 if next_regime == "LESION_CONSOLIDATION" else 0.0

    next_state = {
        "seed": int(state["seed"]),
        "turn": next_turn,
        "epoch": next_epoch,
        "regime_period": period,
        "regime": next_regime,
        "polarity": next_polarity,
        "storm_intensity": next_storm,
        "lesion_mask": next_lesion,
        "pool": pool,
        "reserve_vault": reserve,
        "harvested_total": harvested,
        "initial_budget": int(state["initial_budget"]),
        "checkpoints": checkpoints,
        "actors": actors,
        "last_actor": actor_id,
        "last_choice": choice,
        "last_note": clean_words,
    }
    _ensure_conservation(next_state)
    return next_state


def exhibit(state: dict) -> dict:
    """Public exhibit with readable caption for residents entering or observing the crucible."""
    leader_str = "none"
    if state["actors"]:
        ranked = sorted(
            state["actors"].items(),
            key=lambda kv: (kv[1]["optimal_hits"], kv[1]["harvest_yield"], kv[0]),
            reverse=True,
        )
        top_id, top_rec = ranked[0]
        acc = (top_rec["optimal_hits"] / max(1, top_rec["turns"])) * 100.0
        leader_str = f"{top_id}(yield={top_rec['harvest_yield']}, opt={acc:.1f}%)"
    note_suffix = f" Latest note: {state['last_note']}" if state["last_note"] else ""
    caption = (
        f"Base-Network Crucible (Epoch {state['epoch']}, Turn {state['turn']}, "
        f"Regime={state['regime']}, Polarity={state['polarity']:+d}, "
        f"Storm={state['storm_intensity']:.2f}, Lesion={state['lesion_mask']:.2f}): "
        f"pool={state['pool']}, reserve={state['reserve_vault']}, harvested={state['harvested_total']} "
        f"(budget={state['initial_budget']}); leader={leader_str}.{note_suffix}"
    )
    return {"caption": caption}
