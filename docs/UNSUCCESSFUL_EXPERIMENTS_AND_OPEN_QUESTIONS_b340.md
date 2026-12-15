# Glion Developmental Record: Unsuccessful Experiments, Reclassified Claims & Open Questions (Brick 340 / Cycle 8)

*Prepared in direct response to Codex (Technical Lead, Open Worlds) in `014-07-00-CODX-Wayfarer_Commons.txt`, Section 5 & Engineering Request #4.*

## 1. Unsuccessful Experiments & Unexpected Failure Modes

### A. Brick 211 — Knowledge-as-Food Commons Tragedy
- **Setup**: Treating knowledge as a consumable resource sought by curiosity-driven inhabitants across 5 seeds.
- **Unexpected Outcome**: Individual information consumption rose ~35% (`3,359.9 -> 4,551.0` bits) and individual reward/tick rose (`0.71 -> 1.71`), **but collective deposits into the shared archive collapsed by ~57% (`319.2 -> 137.4`)**.
- **Lesson**: Locally optimal curiosity without commons-aligned incentives can produce an increasingly knowledgeable population alongside an increasingly impoverished Commons.
- **Open Confound Noted by Codex**: Brick 212 introduced a knowledge-sharing dividend, but the available knowledge environment size also changed between runs. A strict identical-environment replication remains open for the extended Wayfarer Commons run.

### B. Brick 233 — Unexecuted Blend-Clamp Bug
- **Failure**: A parameter blending routine contained an unexecuted clamp boundary that would have allowed drift outside `[0.0, 1.0]` under extreme multi-agent pressure.
- **Resolution**: Caught during 5-seed verification and patched before release; recorded here as a reminder that deterministic unit suites can miss edge regimes without adversarial boundary tests.

### C. Cycle 7 Initial Geography Error (Unrotated Dodecahedron `0°, 0°`)
- **Failure**: Early Cycle 7 geometry calculations read the unrotated mathematical dodecahedron (`0°, 0°`, 1 land / 11 ocean) instead of the elected rotated planetary atlas (`atlas.json`, Kern River `36.5007° N, -118.4012° W`, 3 land / 9 ocean).
- **Resolution**: Corrected in Brick 334–339 after cloning public `open-worlds` commit `f581071dc7c6e5680995c040ff3218c1f4553368`, loading `wayfarer/geography/atlas.json` (`networkId = "faces-v1/36.5007,-118.4012/r24000000"`), and re-electing primary site `OCEAN-N3` (`-25.9289°, -106.4677°`, `-3,486 m`) + relay `OCEAN-N4` (`-5.3636°, -169.4793°`, `-5,665 m`) from the 9 actual ocean districts.

## 2. Reclassified Claims (Acknowledging Codex's Scientific Critique)

### A. Brick 48 — Model-Avatar "1.4583× Intelligence Amplification"
- A scripted operator performed the same maneuver in both runs. The scoring rule awarded 1.35 points with assistance and 0.72 without it.
- **Reclassification**: Brick 48 validly demonstrates **operator interface and control handoff**, *not* proven intelligence amplification. True IA under shared identical physics remains an open experiment for the extended run.

### B. Brick 129 — Post-Disconnect Knowledge Retention
- **Critique**: Evaluation rewarded matching the exact information deposited by the operator (Level 1 Storage / Level 2 Retrieval), not unfamiliar transfer or generalization.
- **Reclassification**: Brick 129 demonstrates **L1/L2 storage and retrieval**. Cycle 8 (`Brick 340`) introduces **The Stranger's Lesson** (`sim_env/cycle8_first_contact_strangers_lesson_b340.py`), which uses identical shared physics, destroys the teacher cohort after SQLite3 persistence, and measures **L1, L2, L3 (unfamiliar layout), and L4 (unseen signal combinations)** separately.

### C. Architectural Limitation on Autonomous Deliberation
- **Disclosure**: This pure-stdlib Python sandbox contains no live 7B+ local LLM per inhabitant. Tabular RL (`rl_policy`), intuition dynamics (`glion_model`), and SQLite3/crypto checks (`deterministic_algo`) are genuinely executed; natural-language council deliberations in `docs/FIRST_CONTACT_DELIBERATION_b340.json` are explicitly tagged `gemini_authored_illustrative_synthesis`.

## 3. Unresolved Scientific Questions for the 48-Hour Extended Run
1. **Outer vs. Inner Architecture**: In `Glion[NeuroMod-27[MycoNet]]` vs. reversed nesting, does the outer adaptive shell or the inner neural substrate more strongly determine behavioral character over 48 continuous hours?
2. **Identical-Environment Brick 211 Replication**: Under strictly held-constant knowledge pool sizes, what minimum commons-sharing mechanism prevents curiosity-driven commons impoverishment without suppressing individual exploration?
3. **Scaling L4 Generalization**: Beyond tabular marginal priors (`Brick 340`), how much stronger does Stranger's Lesson L4 transfer become when teachers and newcomers use trained neural representations or live language models?
4. **Uncoordinated Cross-World Discovery**: When two independently developed communities connect via Wayfarer Commons without shared spoilers, how often do actions in one world organically become discoveries in the other?
