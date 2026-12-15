# Glion v7.8.0 Release Notes (Bricks 226–232 / Suites 243–249)

**Release Date**: 2026-12-14  
**Runtime**: Pure Python 3 standard library (`dependencies = []`, Apache-2.0)  
**Canonical Verification Seeds**: `(7, 19, 36, 42, 99)`

## Highlights

Glion **v7.8.0** unifies the four-paper v7.7.0 `MycoNet-2` biophysical engines into a single `320 B` composable core, dethrones the v7.6.0 depth-6 singleton champion, and scales fungal biophysics from single-organism routing (`MycoRouter-2`) to stealth-hardened multi-architecture fleets (`MycoRouter-2.1`), 4-biome/32-expert `MycoLink` federation (`MycoRouter-2.2`), and zero-intermediate-label distributed collaborative project execution (`MycoSwarm-DAG` v1/v2).

## Verified Brick Summary (Bricks 226–231)

| Brick / Suite | Module & Milestone | Key Verified Results (5 Canonical Seeds) | SHA-256 (16) |
| :--- | :--- | :--- | :--- |
| **B226 / S243** | Unified `MycoNet-2` Core (`320 B`) & `MycoLinkColony16` | `(Glion∘NeuroMod)^3[MycoNet-2]` (`992 B`) beat v1 (`912 B`): `158.40` vs `137.40` yield (`+15.3%`), `91.2%` vs `81.2%` acc, `0.9771` vs `0.8961` 50%-shock retention, `163.5` vs `154.3` y/KB. `MycoLinkColony16`: `1.0000` 50%-wipe recovery (`419 B` spore), `cheater=0.0159`, `0` toxin leaks. | `1a6f973a47a14032` |
| **B227 / S244** | `Glion[MycoRouter-2]` (`480 B`) Sparse Neural-Fungal MoE | `80.2%` acc (`+24.4 pp` vs Static MoE, `+27.9 pp` vs Online Softmax), beat `Dense-All8` in P4 Byzantine poisoning (`84.0%` vs `82.0%`), `mean_k=1.72` (`78.5%` FLOP savings), `0.922` load entropy, `1.47%` bad traffic. | `c9eb7634c808a806` |
| **B228 / S245** | `Glion[MycoRouter-2.1]` (`544 B`) Stealth & Spore Hot-Swap | Live `TriNet`/`Involute`/`TriModal`/`MycoNet-2` fleet; tagless Brier overconfidence quarantine + `422 B` signed `MycoSpore` hot-swaps. Beat `Dense-All8` overall (`83.2%` vs `80.7%`) and P4 stealth (`85.3%` vs `24.3%`), `84.7%` cost savings, `1.94%` bad traffic (`3.6x` < Tag-Only). | `5f3a090c56a4eaac` |
| **B229 / S246** | `Federated-MycoLink[4x MycoRouter-2.2]` (`2,176 B`, 32 experts) | 4-biome (`reef`, `jungle`, `vent`, `island`) reflex-alert herd immunity: `1.6` alerts → `5.4` pre-emptive peer immunizations healing `31.2/32` experts, `79.4%` cost savings, `0.92%` wave bad traffic (`15.5x` < Dense), `0` allelopathy leaks, `40/40` rogue spores blocked. | `153f756616cf0465` |
| **B230 / S247** | `Glion[MycoSwarm-DAG]` (`736 B`) Collaborative Project DAG | 4-stage, 12-subtask DAG with zero intermediate ground-truth labels: `0.438` project score (`1.95x` Static, `1.57x` NaiveQ3), `0.333` P4 stealth sabotage (`3.3x` Dense `0.100`), `73.7%` cost savings, `2.2` zero-label quarantines, `7.2/8` healed. | `cfae0bec23d7cde5` |
| **B231 / S248** | `Glion[MycoSwarm-DAG-v2]` (`768 B`) Septal Checkpointing | Unsupervised split-vote escalation & septal checkpoints: beat `Dense-Committee-All8` overall (`0.746` vs `0.742`, `+0.308` over DAG-v1) and crushed P4 stealth sabotage `7.0x` (`0.700` vs `0.100`), `58.2%` cost savings (`2.41x` score/cost), `2.61%` bad calls (`14.4x` < Dense), `0` allelopathy leaks, `38` rogue spores blocked. | `c317d5508f587940` |

## Global Invariants Verified (Suite 249 / Brick 232)
- Zero external runtime dependencies (`dependencies = []`)
- Universal outer `GlionShell` membrane (`PreActionGate` `0` adversarial leaks) across all v7.8.0 adapters
- Bounded hot-caches (`<= 16` entries) across all shells and colonies
- Deterministic 5-seed verification & clean-room `python3 -I` archive replay
