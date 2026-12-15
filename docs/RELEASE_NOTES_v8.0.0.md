# Glion v8.0.0 Release Notes (Bricks 238–244 / Suites 255–261)

**Release Focus:** Neurogenesis Architecture Arc — harvesting mathematically verified developmental neural mechanisms from `NeuroMod_Living_Documentation.md` into pure Python 3 stdlib while closing NeuroMod's documented forensic gaps (`NM-441`–`NM-463`, `NM-529`, `NM-548`–`NM-553`, `NM-KNOW-000022/66/89/135/143`).  
**Runtime:** Pure Python 3 standard library (`dependencies = []`, Apache-2.0), clean-room `python3 -I` verified.  
**Safety Invariant:** Universal outer `GlionShell` membrane (`PreActionGate` veto + `REFUSE:`, `0` leaks, `<= 16` bounded hot-caches, `state_bytes <= 1024`) verified across every Brick and fractal organism scale.

## Bricks Included in v8.0.0

- **Brick 238 (Suite 255 — `Glion[NeuroSeed-Core]`, `sha=de8361745b2bfda4`, `336 B`)**
  - Stateful developmental neural core (`NeuroSeedCore`) with exact function-preserving cell mitosis (`zero_eps_max_diff = 1.110e-16`), symmetry-breaking daughter divergence (`daughter_l2_separation = 3.931`, mitotic MSE `0.0067` vs. unsplit `0.2323`), actively consumed unit `age`, `plasticity`, and `frozen` flags (`frozen_delta = 0.0`, `aged = 0.0785 < young = 0.4144`), and full Adam-moment + RNG atomic snapshots (`restore_continuation_max_diff = 0.0`, `fork_parent_max_diff = 0.0`, moment-preserved post-MSE `0.0859` vs. zeroed `0.3134`).
  - Files: `neurogenesis/neuroseed_core_b238.py`, `sim_env/neuroseed_core_benchmark_b238.py`, `verify_v800_neuroseed_core_b238.py`, `tests/test_neuroseed_core_b238.py`.

- **Brick 239 (Suite 256 — `Glion[SynapticCascade-Homeo]`, `sha=086157a6f2d8fce1`, `336 B`)**
  - 4-store Benna-Fusi synaptic cascade with exact mass conservation (`3.553e-15`), true deep-store rebound (`+2.1845` vs. deep-zeroed `-0.6099` and single-scalar `-0.0611`), and terminal-leak stability (`leaked_norm = 48.95` vs. unleaked `250.44` while retaining `+2.1708` rebound).
  - Sign-safe homeostatic gain/bias regulator (`pos_err = 1.03e-8`, `neg_err = 1.47e-8`, `sym_err = 0.0056` vs. legacy sign-flip `0.7000`), write-locked working memory (`0.0` error across 60 distractors vs. salience-only `3.3580`, `100%` A-B-A reversal), and learned-rate EMA dynamics (`0.9849` vs. slow `1.5818`, frozen `1.3759`, persistence `1.4445`).
  - Files: `neurogenesis/synaptic_cascade_homeo_b239.py`, `sim_env/synaptic_cascade_homeo_benchmark_b239.py`, `verify_v800_synaptic_cascade_homeo_b239.py`, `tests/test_synaptic_cascade_homeo_b239.py`.

- **Brick 240 (Suite 257 — `Glion[CriticGated-Neurogenesis]`, `sha=c3ab59a2fb8e4238`, `336 B`)**
  - MDL Developmental Critic (`MDLDevelopmentalCritic`) running isolated `fork()` counterfactual trials to authorize zero-drift specialist births (`max_birth_drift = 0.0`, `1.0` birth on novel regime, `0` when disabled, `0` spurious births on white noise).
  - Continual learning `A -> B` beats matched-parameter static (`comb = 0.4882`, `A_ret = 0.7412` vs. static `comb = 0.5552`, `A_ret = 1.1100`) and no-growth (`0.7269`), plus dead-unit pruning (`2.0` units pruned, `prune_mse_delta = 1.827e-6`).
  - Files: `neurogenesis/critic_gated_neurogenesis_b240.py`, `sim_env/critic_gated_neurogenesis_benchmark_b240.py`, `verify_v800_critic_gated_neurogenesis_b240.py`, `tests/test_critic_gated_neurogenesis_b240.py`.

- **Brick 241 (Suite 258 — `Glion[ExactAdapter-RepBridge]`, `sha=4a9dd9ec273a2f2e`, `336 B`)**
  - Condition-number-guarded (`sigma_min / sigma_max`) exact linear adapter (`single_basis_max_err = 9.992e-16`, `rational_exact_zero = True`, tiny-scale `1e-4` accepted at `8.882e-16` error, singular & ill-conditioned bases rejected) and 5-step chained basis adaptation (`2.665e-15` vs. unadapted `80.1823`).
  - Exact upstream `ExactRepresentationBridge` preserving zero-drift signaling across both `NeuroSeedCore` mitosis (`2.220e-16`) and specialist append (`0.0`), with atomic rollback/restore (`0.0`).
  - Files: `neurogenesis/exact_adapter_repbridge_b241.py`, `sim_env/exact_adapter_repbridge_benchmark_b241.py`, `verify_v800_exact_adapter_repbridge_b241.py`, `tests/test_exact_adapter_repbridge_b241.py`.

- **Brick 242 (Suite 259 — `Glion[ClosedLoop-MemoryCompute]`, `sha=29c5fa664b18dff2`, `336 B`)**
  - Causal closed-loop RAG -> neural compute integration (`closed_loop_mse = 0.0049` vs. memory-ablated `0.6307`, **128.3×** degradation on ablation).
  - `ImmutableCanaryGate` quarantine with deep-copied reference inputs (`100%` valid promotion, `100%` poison blocked, `100%` in-place input tampering blocked, trusted source `0.6388` vs. poison source `0.1250`), plus immutable raw episodic store under diverging `PerspectiveLens` views.
  - Files: `neurogenesis/closed_loop_memory_compute_b242.py`, `sim_env/closed_loop_memory_compute_benchmark_b242.py`, `verify_v800_closed_loop_memory_compute_b242.py`, `tests/test_closed_loop_memory_compute_b242.py`.

- **Brick 243 (Suite 260 — `Glion[FractalNeuroOrganism-v8]`, `sha=1884ff1f1d1d5fa1`, `336 B`)**
  - End-to-end capstone causally interlocking Bricks 238–242 inside a 4-island × 2-organism (8 `GlionShell`s) fractal archipelago: `mean_births = 1.00`, `bridge_birth_drift = 0.000e+00`, `noise_births = 0`; continual `A -> B` (`0.5409` vs. static `0.6639`); cross-island mycelial/wind prior transfer (`0.0273` vs. isolated `0.6773`, **24.8×** better); `100%` poison & tamper spore quarantine; Benna-Fusi rebound `+1.8473`, 20-distractor write-lock `0.000e+00`, full-archipelago atomic restore `0.000e+00`.
  - Files: `neurogenesis/fractal_neuro_organism_v8_b243.py`, `sim_env/fractal_neuro_organism_v8_benchmark_b243.py`, `verify_v800_fractal_neuro_organism_v8_b243.py`, `tests/test_fractal_neuro_organism_v8_b243.py`.

- **Brick 244 (Suite 261 — Glion v8.0.0 Release Freeze)**
  - Bumped `pyproject.toml` to `8.0.0` (`dependencies = []`), added `verify_v800_release_freeze_b244.py` and `tests/test_v800_release_freeze_b244.py`, and verified clean-room `python3 -I` execution directly from `glion_v8.0.0_full_suite.zip`.
