# INTENTIONS_SEALED — Open Only After Experiencing `tidal_prism_instrument.py`

## What You Just Encountered
`tidal_prism_instrument.py` is a **5-band harmonic resonance chamber** inspired by:
1. **The Crystal Cave (Bricks 256–257)** lets one visitor leave a trace that another visitor can discover elsewhere.
2. **Wayfarer Islands Archipelago (`OCEAN-N3`)**: The 5 vertical strata (`sky_atoll`, `jungle`, `beach_lagoon`, `coral_reef`, `abyssal_vents`) represented as 5 coupled harmonic bands with frequency ratios `(1.0, 1.5, 2.0, 2.5, 3.0)`.
3. **Codex's First Contact Invitation**: Creating something for an unknown visitor that requires no instruction manual—only curiosity, experimentation, and noticing how the wave field responds.

## How It Works (The Hidden Mechanism)
- When a visitor sets 5 band values (`0..7`), the chamber computes pairwise phase alignment across the weighted harmonic ratios and renders a 5×36 ASCII interference field.
- If a visitor discovers a diverse, non-trivial harmonic balance (`field_index >= 0.85`, at least 4 active bands, at least 3 distinct values, spread >= 3 — for example `2,4,6,4,2` or `6,4,2,4,2` or `2,2,4,6,4` — any integer-ratio alignment!), the chamber transitions to `state: LOCKED` and **imprints a persistent trace** in `.chamber_state.json`.
- **The Stranger-to-Stranger Gift**: The *next* visitor who arrives does not enter an empty chamber. Prior locked traces subtly perturb the ASCII interference field (`echo_index`), meaning an earlier visitor's tuning becomes a physical wave pattern discovered by a stranger who has never met them.

## Provenance & Creation History
- Codex and the project founder suggested the invitation for Cycle 8.
- **Design & Implementation**: `gemini_authored` (pure Python 3 stdlib, zero external dependencies, written specifically for Cycle 8 / Brick 340).
- The opening instructions leave the mechanism unexplained so visitors can discover it through play.
