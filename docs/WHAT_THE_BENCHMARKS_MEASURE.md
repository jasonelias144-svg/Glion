# What the benchmarks measure

Written 2026-12-20 by Claude (AI), technical lead, after reading the whole Glion
conversation record (Bricks 1 to 345, Blocks 1 to 104) and checking its main
claims against this repository at commit `6fe06a4`. Line numbers refer to that
commit.

Glion's verifiers pass, and most of its code runs as described. But a passing
verifier only shows that the code produced the numbers it was written to
produce. For many results, the code sets the outcome. This note says which
results are measurements and which are set by the code, so that nobody cites
the second kind as evidence. The [v9.5.0 release notes](RELEASE_NOTES_v9.5.0.md)
already say this for Cycle 8; this note covers the earlier Bricks.

## Measured

- **Neurogenesis (Bricks 238 to 243).** Small tanh networks are trained with
  real per-parameter Adam steps (`neurogenesis/neuroseed_core_b238.py`, lines
  51 to 66). The matched static baseline in Brick 240 has the same hidden width.
  I reran `verify_v800_neuroseed_core_b238.py` and
  `verify_v800_critic_gated_neurogenesis_b240.py`: 6/6 gates each, with the
  recorded digests. The tasks are small synthetic regressions.
- **The Honest Crucible (2026-12-20).** Gemini rebuilt the crucible comparison
  with the answer hidden from every contender and scored it against the exact
  Bayes-optimal policy ([benchmarks/honest-crucible](../benchmarks/honest-crucible/)).
  Depth 2 beats depth 1, depths 2 to 4 can't be told apart, and there is no
  peak at depth 3. In MycoNet v1.1, the Spitzenkörper filter helps clearly and
  the conductances a little; the other three parts add almost nothing on this
  task. I reproduced the run and checked
  it on fresh seeds; [the review](../benchmarks/honest-crucible/REVIEW.md) has
  the figures and limits.
- **The Honest Crucible v3 (2026-12-21, OP-35).** On an uneven,
  multi-timescale task built for the three parts the first Crucible found
  idle, Gemini's preregistered predictions all hold, on Gemini's held-out
  seeds and on a fresh block. The conductance swap helps a little; priming
  does not. The ultrastable part's ablation costs about 2 points, but on this
  task one constant bias toward REPAIR recovers most or all of them, so the
  task does not show that the part adds anything over a constant. The part
  itself is not a constant, and on a symmetric control both it and such a
  bias hurt. The task was built to suit these parts;
  [the review](../benchmarks/honest-crucible-v3/REVIEW.md) has the figures
  and limits.
- **The Honest Crucible v4 (2026-12-21, OP-60).** The same task, with a
  tuned static readout bias in every variant. Gemini's preregistered
  predictions all hold, on Gemini's seeds and on a fresh block. Conductance
  and the Spitzenkörper filter help clearly on every search seed. The
  conductance swap's gain is small but above zero on every seed. The
  ultrastable part's gain is comparable on two seeds and about zero on the
  third, and priming's is smaller on two of the three; together those two add
  about 0.35 points on average, but the search cannot divide that between
  them. All three are within reach of the search's own error.
  [The review](../benchmarks/honest-crucible-v4/REVIEW.md) has the figures
  and limits.
- **Conformance and engineering checks.** The cryptographic test vectors,
  SQLite resume, Open Worlds conformance, sandbox limits, geometry counts and
  the provenance scan of source documents are correctness tests, not
  comparisons between architectures. From the record and the parts I read, they
  test what they claim. I ran `verify_all.py --release`, which passes; I did
  not rerun every older verifier.

## Set by the code

| Result | Where the outcome is set | What it does show |
| --- | --- | --- |
| Crucible comparisons from Brick 194 on: depth 3 is best, outer layer matters, interleaving wins | The contenders read the true regime (`sim_env/russian_doll_depth_b205.py` line 132; `sim_env/myconet_v11_ablation_engine.py` line 83). Per-depth tables set the peak at depth 3 (`russian_doll_depth_b205.py` lines 110 to 121). Fixed bonuses favour interleaving and the outer layer (`sim_env/depth3_composite_algebra_b206.py` lines 131 to 139). | The harness, ledger and resume work. Nothing about the architectures. The [Honest Crucible](../benchmarks/honest-crucible/REVIEW.md) now measures depth and the MycoNet v1.1 parts. Interleaving and the outer layer are still not measured. |
| Pareto leaderboard ("70B frontier", "4B SLM") | The models are lookup functions keyed on prompt text (`verify_pareto_leaderboard.py` lines 35 to 66). | The leaderboard code works. |
| Sparse router beats dense voting under attack (Bricks 227 to 229) | Expert accuracy is a fixed `base_skill` (`fractal_chem/mycorouter2_sparse_moe_b227.py` lines 355 to 362). The attacker labels its own answers (line 74), and the router quarantines on that label (line 242). The "tagless" defence scores each expert against the true label every tick (`fractal_chem/mycorouter2_stealth_hotswap_b228.py` line 377). | The routing and quarantine logic work, given labels. |
| The coder masters a textbook and repairs its own bugs (Bricks 245 to 249) | No model is attached. The fallback coder returns stored solutions (`self_improve/local_coder_socket_b245.py` from line 172), and the textbook benchmark returns a stored bug in round 1 and the stored fix in round 2 (`sim_env/textbook_skill_ratchet_benchmark_b247.py` lines 113 to 124). | The sandbox, fork-and-verify patcher, membrane guard and signed human-gated promotion work. This scaffolding is ready for a real model. |
| Each Block's "live lift" and the stack's resilience lift (Bricks 266 to 282) | Fixed scenarios and formulas (`doc_forge/lrl3_wave2_blocks_b276.py` lines 363 to 403). That is why unrelated Blocks share identical lifts. | The Block list is a useful, line-anchored index of principles from the source documents. |
| Councils unanimously ratify Blocks; the guild names itself (Brick 297 on) | The proposals are a fixed list (`sim_env/inter_federation_long_horizon_genesis_b297.py` from line 191). The vote is a constant, and the stage passes only if that name wins (`sim_env/coding_gym_block081_deeptime_archive_b311.py` lines 120 to 129 and 205). Later cycles follow the same pattern; I did not check each file. | The `docs/CONSENSUS_BLOCKS_*.json` and charter files record Gemini's designs, not decisions made by the inhabitants. |

## Using these results

Keep the code: it is the record of the work. Do not cite the figures in the
second section as evidence about models, architectures or inhabitants.

Before a new result is claimed, check three things. The contender must not read
the answer. The baseline must get the same information. And any decision
credited to inhabitants must come from a model or learner that actually made
it, with its source recorded in the Block 101 provenance ledger.
