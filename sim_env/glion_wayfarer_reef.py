"""Standalone drop-in Wayfarer Commons room referee for Glion's Living Reef.

Implements the exact 4-function native Wayfarer Commons room contract
(`wayfarer/integration/rain_chain.py` + `admin_cabin/templates.py`):
  - `fresh(seed)` -> deterministic JSON-serializable initial state
  - `options(state)` -> up to 12 currently valid menu choices
  - `apply(state, choice, words, actor)` -> pure next JSON state (raises ValueError on invalid choice)
  - `exhibit(state)` -> public view with readable `caption`

Zero external dependencies and zero hidden state: ready to copy directly into
`wayfarer/runtime/admin_cabin/` for extended Wayfarer Commons runs.
"""
from __future__ import annotations

KIND = "glion-biome-reef-v1"
TEMPLATE = "glion-biome-reef@1"
CATALOG_ENTRY = {
    "kind": KIND,
    "title": "Glion Living Reef",
    "purpose": (
        "Catalyze conserved prebiotic chemistry, differentiate morphogenetic tissues, "
        "and cross-pollinate diploid Glion lineages in a shared relay reef."
    ),
    "rule": "relay",
}

CATALYZE_PEPTIDE = "Catalyze dipeptide (2 glycine -> glycylglycine + water)"
SYNTHESIZE_SUGAR = "Synthesize sugar precursor (2 formaldehyde -> glycolaldehyde)"
GROW_SENSORY = "Differentiate sensory tissue (consumes 1 glycylglycine energy)"
GROW_IMMUNE = "Differentiate immune tissue (consumes 1 glycolaldehyde energy)"
MEIOTIC_CROSS = "Meiotic cross-pollination (fuses sensory + immune into F1 generation)"
HYDROLYZE_PEPTIDE = "Hydrolyze dipeptide (glycylglycine + water -> 2 glycine)"

MAX_WORDS_LEN = 160

# Exact atomic formulas: (C, H, N, O)
_ATOMS = {
    "water": (0, 2, 0, 1),
    "formaldehyde": (1, 2, 0, 1),
    "glycine": (2, 5, 1, 2),
    "glycylglycine": (4, 8, 2, 3),
    "glycolaldehyde": (2, 4, 0, 2),
}


def element_totals(state: dict) -> list:
    """Return exact [C, H, N, O] atom counts across the reef's conserved soup."""
    c = h = n = o = 0
    soup = state["soup"]
    for mol, (ac, ah, an, ao) in _ATOMS.items():
        qty = soup[mol]
        c += ac * qty
        h += ah * qty
        n += an * qty
        o += ao * qty
    return [c, h, n, o]


def fresh(seed) -> dict:
    """Deterministic initial JSON-serializable state from the office seed."""
    seed_int = int(seed) if isinstance(seed, int) else sum(ord(ch) for ch in str(seed))
    bonus_glycine = (seed_int % 3) * 2  # deterministic seed-coupled starting variation
    soup = {
        "water": 12,
        "formaldehyde": 8,
        "glycine": 8 + bonus_glycine,
        "glycylglycine": 0,
        "glycolaldehyde": 0,
    }
    state = {
        "seed": seed_int,
        "soup": soup,
        "tissues": {
            "sensory": 0,
            "immune": 0,
            "stem": 2,
        },
        "generation": 1,
        "meiotic_births": 0,
        "last_actor": "",
        "last_note": "",
    }
    state["initial_atoms"] = element_totals(state)
    return state


def options(state: dict) -> list:
    """Return available menu choices (always <= 12 for Wayfarer's free-choice menu)."""
    soup = state["soup"]
    tissues = state["tissues"]
    choices = []
    if soup["glycine"] >= 2:
        choices.append(CATALYZE_PEPTIDE)
    if soup["formaldehyde"] >= 2:
        choices.append(SYNTHESIZE_SUGAR)
    if soup["glycylglycine"] >= 1:
        choices.append(GROW_SENSORY)
    if soup["glycolaldehyde"] >= 1:
        choices.append(GROW_IMMUNE)
    if tissues["sensory"] >= 1 and tissues["immune"] >= 1:
        choices.append(MEIOTIC_CROSS)
    if soup["glycylglycine"] >= 1 and soup["water"] >= 1:
        choices.append(HYDROLYZE_PEPTIDE)
    return choices


def apply(state: dict, choice: str, words: str, actor: str) -> dict:
    """Pure state transition enforcing choice validity, text bounds, and CHNO conservation."""
    if choice not in options(state):
        raise ValueError(f"Choose an available action at the Glion Living Reef; got {choice!r}.")
    clean_words = "" if words is None else str(words).strip()
    if len(clean_words) > MAX_WORDS_LEN:
        raise ValueError(f"Note exceeds {MAX_WORDS_LEN} characters.")

    soup = dict(state["soup"])
    tissues = dict(state["tissues"])
    generation = int(state["generation"])
    meiotic_births = int(state["meiotic_births"])

    if choice == CATALYZE_PEPTIDE:
        soup["glycine"] -= 2
        soup["glycylglycine"] += 1
        soup["water"] += 1
    elif choice == SYNTHESIZE_SUGAR:
        soup["formaldehyde"] -= 2
        soup["glycolaldehyde"] += 1
    elif choice == GROW_SENSORY:
        # Energy coupling: dipeptide hydrolyzes back into conserved monomer pool while funding tissue differentiation
        soup["glycylglycine"] -= 1
        soup["water"] -= 1
        soup["glycine"] += 2
        tissues["sensory"] += 1
    elif choice == GROW_IMMUNE:
        # Energy coupling: glycolaldehyde cleaves back into conserved formaldehyde while funding immune tissue
        soup["glycolaldehyde"] -= 1
        soup["formaldehyde"] += 2
        tissues["immune"] += 1
    elif choice == MEIOTIC_CROSS:
        tissues["sensory"] -= 1
        tissues["immune"] -= 1
        tissues["stem"] += 1
        generation += 1
        meiotic_births += 1
    elif choice == HYDROLYZE_PEPTIDE:
        soup["glycylglycine"] -= 1
        soup["water"] -= 1
        soup["glycine"] += 2

    next_state = {
        "seed": state["seed"],
        "soup": soup,
        "tissues": tissues,
        "generation": generation,
        "meiotic_births": meiotic_births,
        "last_actor": str(actor),
        "last_note": clean_words,
        "initial_atoms": list(state["initial_atoms"]),
    }
    if element_totals(next_state) != next_state["initial_atoms"]:
        raise ValueError("Elemental conservation law violated.")
    return next_state


def exhibit(state: dict) -> dict:
    """Public exhibit with readable caption for residents entering or observing the reef."""
    soup = state["soup"]
    tissues = state["tissues"]
    atoms = element_totals(state)
    note_suffix = f" Latest note: {state['last_note']}" if state["last_note"] else ""
    caption = (
        f"Glion Living Reef (Gen {state['generation']}, births={state['meiotic_births']}): "
        f"tissues(sensory={tissues['sensory']}, immune={tissues['immune']}, stem={tissues['stem']}); "
        f"soup(glycine={soup['glycine']}, dipeptide={soup['glycylglycine']}, "
        f"formaldehyde={soup['formaldehyde']}, sugar={soup['glycolaldehyde']}); "
        f"conserved CHNO={tuple(atoms)}.{note_suffix}"
    )
    return {"caption": caption}
