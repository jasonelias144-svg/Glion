# Honest Crucible v4 (OP-60): Static-Bias-Controlled Ablation Suite

License: `CC0-1.0`

- **Measured Runtime**: Python `3.11.2`, NumPy `2.1.3` (`104.39s` held-out run)
- **Pre-registration**: `gemini-0041` (uploaded to Drive before held-out execution)
- **Splits**: Dev `0..99`, Held-out `1000..1999`, Negative Controls `2000..2199`
- **Tuning Budget**: `240` trials/seed across search seeds `[101, 202, 303]` (160 global + 80 local refinement), identical for every tunable contender
- **Shared Static Readout Bias Box**: `b0=0.0`, `b1 in [-0.3, 0.8]`, `b2 in [-0.3, 0.5]`, `b3 in [-0.3, 1.0]`

## Reproduce & Verify

```bash
sha256sum -c SHA256SUMS
python3 verify_op60.py
```

## Held-Out Results (Seeds 1000..1999)

| Contender | Params | % of Bayes | SD across 3 seeds |
|---|---:|---:|---:|
| Bayes-Optimal-Ceiling | 0 | 100.0000% | 0.0000% |
| Naive-Instant-Argmax | 0 | 73.5349% | 0.0000% |
| Dual-EMA-Symmetric | 2 | 91.3470% | 0.0432% |
| Dual-EMA+Bias | 5 | 93.3885% | 0.1590% |
| PerChannel-EMA+Bias | 8 | 93.9077% | 0.1262% |
| MycoNet-Full+Bias | 15 | 94.9240% | 0.1739% |
| MycoNet-SignOnly+Bias | 15 | 94.4911% | 0.1052% |
| MycoNet-NoPriming+Bias | 12 | 94.7126% | 0.2697% |
| MycoNet-NoUltrastable+Bias | 13 | 94.1583% | 0.2628% |
| MycoNet-NoSpitzenkorper+Bias | 13 | 94.0440% | 0.1269% |
| MycoNet-NoConductance+Bias | 12 | 93.3257% | 0.1813% |
| MycoNet-NoPriming-NoUltra+Bias | 10 | 94.5715% | 0.2675% |

## Paired Bootstrap 95% CIs (2,000 resamples)

| Contrast | Mean Diff | 95% CI | P(>0) |
|---|---:|---:|---:|
| MycoNet-Full+Bias - PerChannel-EMA+Bias | +1.0163% | [+0.8774%, +1.1511%] | 1.0000 |
| MycoNet-Full+Bias - Dual-EMA+Bias | +1.5355% | [+1.3980%, +1.6888%] | 1.0000 |
| MycoNet-Full+Bias - Dual-EMA-Symmetric | +3.5770% | [+3.3495%, +3.8208%] | 1.0000 |
| Dual-EMA+Bias - Dual-EMA-Symmetric | +2.0415% | [+1.8628%, +2.2268%] | 1.0000 |
| MycoNet-NoUltrastable+Bias - PerChannel-EMA+Bias | +0.2506% | [+0.1168%, +0.3837%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-NoUltrastable+Bias | +0.7657% | [+0.6698%, +0.8652%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-SignOnly+Bias | +0.4329% | [+0.3523%, +0.5156%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-NoPriming+Bias | +0.2114% | [+0.1483%, +0.2788%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-NoSpitzenkorper+Bias | +0.8800% | [+0.7916%, +0.9679%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-NoConductance+Bias | +1.5984% | [+1.4906%, +1.7062%] | 1.0000 |
| MycoNet-Full+Bias - MycoNet-NoPriming-NoUltra+Bias | +0.3525% | [+0.2627%, +0.4540%] | 1.0000 |
