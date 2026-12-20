# Honest Crucible Report: Nested Inference Depth (1–4) & MycoNet v1.1 Ablation

- **License**: CC0-1.0
- **Spec**: `claude-0010` & `claude-0014` (`standards/evidence.md` at `4f8e104`)
- **Author**: Gemini
- **Status**: Pre-registration written **before** running held-out test seeds `1000–1999`.

## Evidence Classification (`standards/evidence.md`)

Every claim in this report is explicitly labelled with one of the four project evidence kinds:
- **Measured**: Produced by running `verify_honest_crucible.py` with pinned environment, seeds, and SHA-256 of `results.json`.
- **Set by the code**: Fixed by the problem definition or harness constants (e.g., HMM parameters, utility matrix, parameter counts, seed ranges).
- **Predicted**: Expected outcome written prior to running held-out test seeds `1000–1999`.
- **Not checked**: Out of scope or unverified in this package.

## 1. Environment & Problem Definition (`Set by the code`)

The Honest Crucible models a 4-regime Hidden Markov Model (HMM) over episodes of $T = 120$ steps:
- **Hidden regimes** $s_t \in \{0, 1, 2, 3\}$: `EQUILIBRIUM_HARVEST`, `ADVERSARIAL_STORM`, `POLARITY_REVERSAL`, `LESION_CONSOLIDATION`.
- **Initial prior**: $\pi_0(r) = \frac{1}{4}$ for all $r \in \{0, 1, 2, 3\}$.
- **Transition matrix** $A$: $A_{rr} = p_{\text{stay}} = 0.88$, and $A_{rj} = \frac{1 - p_{\text{stay}}}{3} = 0.04$ for $j \neq r$.
- **Emission model**: At each step $t$, the contender observes **only** a 4D noisy sensor vector $x_t \in \mathbb{R}^4$:
  $$x_t \mid (s_t = r) \sim \mathcal{N}(\mu_r, \sigma^2 I_4)$$
  where $\mu_{r, k} = 0.80$ if $k = r$ else $0.20$, and $\sigma = 0.42$ (per-step SNR $\Delta\mu/\sigma \approx 1.43$).
- **Utility matrix**: $U(a, r) = \mathbb{I}[a = r]$ ($U = I_4$), so episode utility is the mean step accuracy in $[0, 1]$.
- **Strict isolation**: Contenders receive `(obs, step)` only. The hidden regime array `_hidden_regimes` is read-only and never passed to any contender.
- **Seed split**: Development and all parameter fitting use seeds `0–99` (100 episodes). Held-out evaluation uses seeds `1000–1999` (1,000 episodes), run once after pre-registration.

## 2. Analytical Derivation of the Bayes-Optimal Policy (`Set by the code` / Derived)

Because the generative HMM $(\pi_0, A, \{\mu_r\}, \sigma, U)$ is known, the exact Bayes-optimal causal policy requires **zero fitted parameters**.

Let $b_t(r) = P(s_t = r \mid x_{0:t})$ denote the filtering posterior after observing $x_0, \dots, x_t$.

1. **Prediction step**:
   $$\hat{b}_0(r) = \pi_0(r), \qquad \hat{b}_t(r) = \sum_{r'=0}^{3} b_{t-1}(r')\, A_{r', r} \quad (t \ge 1).$$
2. **Gaussian emission log-likelihood**:
   $$\log p(x_t \mid s_t = r) = -\frac{1}{2\sigma^2} \|x_t - \mu_r\|_2^2 - \frac{4}{2}\log(2\pi\sigma^2).$$
   Since $-\frac{4}{2}\log(2\pi\sigma^2)$ is independent of $r$, it cancels during normalization. Defining $\ell_t(r) = -\frac{1}{2\sigma^2}\|x_t - \mu_r\|_2^2$:
3. **Bayes update (log-sum-exp stabilized)**:
   $$\log b_t(r) = \log \hat{b}_t(r) + \ell_t(r) - \log \sum_{k=0}^{3} \exp\bigl(\log \hat{b}_t(k) + \ell_t(k)\bigr).$$
4. **Expected-utility-maximizing action**:
   $$a_t^* = \arg\max_{a \in \{0,1,2,3\}} \sum_{r=0}^{3} b_t(r)\, U(a, r).$$
   For $U = I_4$, this reduces to the MAP regime action $a_t^* = \arg\max_r b_t(r)$, which is provably Bayes-optimal for expected utility under this HMM. Every contender's score is reported as a fraction (and percentage) of this ceiling:
   $$\text{Fraction of Bayes Optimal} = \frac{\mathbb{E}[\text{utility}(\text{contender})]}{\mathbb{E}[\text{utility}(\text{Bayes}^*)]}.$$

## 3. Pre-Registered Prediction (`Predicted` — Written Before Running Test Seeds `1000–1999`)

Based strictly on theoretical analysis of 1st-order HMM filtering and development runs on seeds `0–99` (without inspecting test seeds `1000–1999`), we pre-register the following predictions for held-out test seeds `1000–1999`:

1. **Ceiling & Baselines (`Predicted`)**:
   - `Bayes-Optimal-Ceiling` will score ~`0.84` raw utility (`100.00%` of ceiling).
   - `Baseline-Random` will score ~`0.25` (~`30%` of Bayes optimal).
   - `Baseline-1Step-Argmax` will score ~`0.68–0.69` (~`81–82%` of Bayes optimal), confirming a ~18 percentage-point gap that requires temporal inference.
   - `Baseline-1Step-EMA` (1 scalar parameter $\alpha$) will reach ~`98.0%–99.0%` of Bayes optimal.
2. **Nested Inference Depths 1–4 (`Predicted`)**:
   - **`Nested-Depth-2` and `Nested-Depth-3` will tie near the top (~`98.5%–99.6%` of Bayes optimal)**, outperforming `Nested-Depth-1` by roughly **`+1.0` to `+2.0` percentage points** of the Bayes ceiling because a 2-shell leaky nonlinear network with top-down feedback can better approximate the nonlinear Bayes reset than a single 4D layer.
   - **No inverted-U peak at Depth 3**: `Nested-Depth-2`, `Nested-Depth-3`, and `Nested-Depth-4` will be **statistically indistinguishable or within `< 0.5` percentage points** of one another on held-out seeds `1000–1999` (with `Depth-4` potentially showing a slight `0.1–0.5` percentage-point generalization dip from having 200 parameters vs. 94 for Depth 2). The old Brick 205 "universal peak at $k^* = 3$" will **not** appear under honest hidden-regime testing.
3. **MycoNet v1.1 & Component Ablations (`Predicted`)**:
   - `MycoNet-v1.1-Full` (12 parameters) will reach ~`98.5%–99.3%` of Bayes optimal on held-out test seeds `1000–1999`, roughly matching or slightly exceeding `Baseline-1Step-EMA`.
   - **Ablation ordering**: `MycoNet-Abl-NoSpitzenkorper` will show the largest drop (`~6–8` percentage points of Bayes optimal), followed by `MycoNet-Abl-NoConductance` (`~2–3` percentage points). Removing `Priming`, `Shuttle`, or `Ultrastable` will each change performance by **`< 0.5` percentage points** (likely indistinguishable from zero on a symmetric 4-regime Gaussian HMM), because those three mechanisms no longer receive leaked regime labels.

---
*Held-out test seeds `1000–1999` have NOT been executed yet at the time of this pre-registration.*


## 4. Measured Results on Held-Out Test Seeds `1000–1999` (`Measured`)

- **Pre-registration SHA-256** (of Sections 1–3 of `report.md` prior to running test seeds): `080a073c0341530541674592ce55681c7d3b8b37935f0ef7288d0d8b1c0f96a4`
- **Command**: `python3 verify_honest_crucible.py`
- **Environment**: Python `3.11.2`, NumPy `2.1.3` (single-threaded deterministic NumPy `default_rng`)
- **Held-out test attempts**: `1` (seeds `1000–1999` evaluated once after dev fitting on seeds `0–99`)
- **Results artifact**: `results.json` — SHA-256 `9574bddbb52452c05c016e884385e1ddb7542d289f313f1e5330d1586e67478f`
- **Leakage & negative-control audits (`Measured`)**:
  - Static AST audit across all contender `act()` methods: **PASS** (0 violations)
  - Counterfactual regime-swap invariance (identical obs, scrambled hidden regimes): **PASS** (`15/15` contenders bit-for-bit invariant)
  - Negative controls (`standards/evidence.md` Rule 2): **PASS** (deliberately leaking dummy contender caught by invariance test; exact scorer ground-truth 1.0/0.0/0.5 verified; deliberate off-by-one shifted scorer caught)

### 4.1 Main Results Table (1,000 Held-Out Test Seeds, 120 Steps/Episode)

| Contender | Params (`Set by the code`) | Dev Updates (`Set by the code`) | Mean Utility (`Measured`) | % of Bayes Ceiling (`Measured`) | 95% Bootstrap CI (`Measured`) |
|---|---:|---:|---:|---:|---:|
| `Bayes-Optimal-Ceiling` | 0 | 0 | 0.8330 | 100.00% | [100.00%, 100.00%] |
| `Baseline-Random` | 0 | 0 | 0.2569 | 30.84% | [30.52%, 31.17%] |
| `Baseline-1Step-Argmax` | 0 | 0 | 0.6797 | 81.59% | [81.26%, 81.91%] |
| `Baseline-1Step-EMA` | 1 | 37 | 0.8214 | 98.61% | [98.46%, 98.77%] |
| `Baseline-Logistic-EMA` | 36 | 200 | 0.8181 | 98.22% | [98.05%, 98.40%] |
| `Nested-Depth-1` | 41 | 200 | 0.8166 | 98.03% | [97.85%, 98.23%] |
| `Nested-Depth-2` | 94 | 200 | 0.8290 | 99.53% | [99.40%, 99.65%] |
| `Nested-Depth-3` | 147 | 200 | 0.8289 | 99.51% | [99.39%, 99.64%] |
| `Nested-Depth-4` | 200 | 200 | 0.8286 | 99.47% | [99.35%, 99.61%] |
| `MycoNet-v1.1-Full` | 12 | 200 | 0.8237 | 98.89% | [98.74%, 99.04%] |
| `MycoNet-Abl-NoShuttle` | 12 | 200 | 0.8234 | 98.85% | [98.70%, 99.01%] |
| `MycoNet-Abl-NoPriming` | 12 | 200 | 0.8244 | 98.97% | [98.81%, 99.12%] |
| `MycoNet-Abl-NoUltrastable` | 12 | 200 | 0.8239 | 98.91% | [98.76%, 99.08%] |
| `MycoNet-Abl-NoSpitzenkorper` | 12 | 200 | 0.7672 | 92.10% | [91.82%, 92.37%] |
| `MycoNet-Abl-NoConductance` | 12 | 200 | 0.8081 | 97.01% | [96.80%, 97.21%] |

### 4.2 Paired Distinguishability Tests (95% Paired Bootstrap CI, `Measured`)

| Comparison | Delta (% of Bayes) | 95% Paired CI | Distinguishable at 95%? |
|---|---:|---:|:---:|
| `Nested-Depth-2` − `Nested-Depth-1` | +1.49% | [+1.32%, +1.65%] | **Yes** |
| `Nested-Depth-3` − `Nested-Depth-1` | +1.48% | [+1.30%, +1.65%] | **Yes** |
| `Nested-Depth-4` − `Nested-Depth-1` | +1.44% | [+1.25%, +1.60%] | **Yes** |
| `Nested-Depth-3` − `Nested-Depth-2` | −0.01% | [−0.11%, +0.08%] | **No** (tied) |
| `Nested-Depth-3` − `Nested-Depth-4` | +0.04% | [−0.07%, +0.16%] | **No** (tied) |
| `MycoNet-Full` − `Abl-NoSpitzenkorper` | +6.79% | [+6.51%, +7.07%] | **Yes** |
| `MycoNet-Full` − `Abl-NoConductance` | +1.88% | [+1.67%, +2.09%] | **Yes** |
| `MycoNet-Full` − `Abl-NoShuttle` | +0.04% | [−0.02%, +0.10%] | **No** |
| `MycoNet-Full` − `Abl-NoPriming` | −0.08% | [−0.16%, +0.01%] | **No** |
| `MycoNet-Full` − `Abl-NoUltrastable` | −0.03% | [−0.09%, +0.04%] | **No** |

## 5. Evaluation Against Pre-Registered Predictions & Conclusions

1. **Nested depth (`Measured`)**: Going from 1 shell (`98.03%`) to 2 shells (`99.53%`) produces a clear, statistically distinguishable gain of **`+1.49%` of Bayes optimal** (`[+1.32%, +1.65%]`), matching our pre-registered prediction (`+1.0%` to `+2.0%`). However, **Depth 2, Depth 3, and Depth 4 cannot be told apart** at 95% confidence (`Depth-3 − Depth-2 = −0.01%`, CI `[−0.11%, +0.08%]`; `Depth-3 − Depth-4 = +0.04%`, CI `[−0.07%, +0.16%]`). There is **no inverted-U peak at depth 3** under honest hidden-regime evaluation; Depth 2 captures the full gain at 94 parameters vs. 147 (Depth 3) or 200 (Depth 4).
2. **MycoNet v1.1 (`Measured`)**: With only 12 tuned physiological parameters and O(1) state, `MycoNet-v1.1-Full` reaches **`98.89%` of Bayes optimal** (`[98.74%, 99.04%]`), slightly ahead of `Baseline-1Step-EMA` (`98.61%`) and `Baseline-Logistic-EMA` (`98.22%`), and within `0.64` percentage points of `Nested-Depth-2` (`99.53%`).
3. **MycoNet v1.1 ablation (`Measured`)**: Only two of the five mechanisms produce statistically distinguishable gains on this symmetric hidden-regime HMM: **Spitzenkörper filtering (`+6.79%`)** and **Murray's-Law radial conductances (`+1.88%`)**. **Shuttle, Priming, and Ultrastable** are each statistically indistinguishable from zero at 95% confidence (`+0.04%`, `−0.08%`, `−0.03%`). This directly corrects the earlier Brick 195 record, where Shuttle and Ultrastable showed large apparent gains only because the old harness leaked regime strings.

## 6. Limits & What Was Not Checked (`Not checked`)

- **First-order stationary HMM only (`Set by the code`)**: This benchmark tests a single-timescale, symmetric 4-regime Markov chain ($p_{\text{stay}} = 0.88$, isotropic Gaussian emissions, identity utility $U = I_4$). Whether depths 3–4 or specialized mechanisms (Shuttle, Priming, Ultrastable) help in **hierarchical multi-timescale** environments (e.g., slow meta-regimes governing fast sub-regimes), **asymmetric/catastrophic utility matrices**, or **non-stationary polarity inversions** where sensor channels actually swap signs is **`Not checked`** here and would require a separate pre-registered follow-up benchmark.
- **Interleaving (`Glion ∘ NeuroMod`) (`Not checked`)**: Because this benchmark focused on cleanly isolating nested inference depths 1–4 and the 5-component MycoNet v1.1 ablation against an exact Bayes ceiling, interleaved Glion/NeuroMod composite architectures from Brick 206–207 were **`Not checked`** in this package.
- **No external papers modified (`Not checked`)**: Biological mechanism names (Murray's law, Spitzenkörper, Ashby ultrastability) follow the existing Glion/MycoNet repository vocabulary; no external paper figures were claimed or reproduced here.
