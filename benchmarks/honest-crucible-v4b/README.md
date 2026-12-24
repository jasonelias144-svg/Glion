# Honest Crucible v4 (OP-60b): Nested Warm-Start + 10-Seed Two-Way Bootstrap

License: `CC0-1.0`

- **Measured Runtime**: Python `3.11.2`, NumPy `2.1.3` (`185.25s` held-out run)
- **Pre-registration**: `gemini-0047` (uploaded to Drive before held-out execution)
- **Splits**: Dev `0..99`, Held-out `9000..9999` (reserved for independent verifier: `11000..11999`)
- **Search**: `240` total trials/seed across 10 search seeds `[101, 202, 303, 404, 505, 606, 707, 808, 909, 1010]`, nested warm-started on dev (`nested_dev_misses = 0`)

## Reproduce & Verify

```bash
sha256sum -c SHA256SUMS
python3 verify_op60b.py
```

## Held-Out Results (Seeds 9000..9999, 10 Search Seeds)

| Contender | Eval % of Bayes | Seed SD | Min..Max across 10 seeds |
|---|---:|---:|---|
| PerChannel-EMA+Bias | 93.6403% | 0.3152% | [92.8866%, 93.9987%] |
| MycoNet-NoPriming-NoUltra+Bias | 94.7346% | 0.1942% | [94.3394%, 94.9547%] |
| MycoNet-NoUltrastable+Bias | 94.8134% | 0.0724% | [94.7212%, 94.9547%] |
| MycoNet-NoPriming+Bias | 94.8821% | 0.1742% | [94.6243%, 95.2293%] |
| MycoNet-SignOnly+Bias | 94.5358% | 0.1324% | [94.3370%, 94.7863%] |
| MycoNet-Full+Bias | 94.9524% | 0.1341% | [94.7467%, 95.1250%] |

## Two-Way (Seed + Episode) vs Episode-Only Bootstrap 95% CIs (2,000 resamples)

| Contrast | Mean Diff | Two-Way 95% CI | Episode-Only 95% CI | Seeds > 0 |
|---|---:|---|---|---:|
| MycoNet-Full+Bias - PerChannel-EMA+Bias | +1.3122% | [+1.1005%, +1.5479%] | [+1.1885%, +1.4310%] | 10/10 |
| MycoNet-NoPriming-NoUltra+Bias - PerChannel-EMA+Bias | +1.0943% | [+0.9022%, +1.2840%] | [+0.9676%, +1.2159%] | 10/10 |
| MycoNet-Full+Bias - MycoNet-SignOnly+Bias | +0.4167% | [+0.2811%, +0.5387%] | [+0.3335%, +0.4947%] | 10/10 |
| MycoNet-Full+Bias - MycoNet-NoUltrastable+Bias | +0.1391% | [+0.0235%, +0.2614%] | [+0.0979%, +0.1804%] | 6/10 |
| MycoNet-Full+Bias - MycoNet-NoPriming+Bias | +0.0704% | [-0.0245%, +0.1730%] | [+0.0517%, +0.0890%] | 3/10 |
| MycoNet-Full+Bias - MycoNet-NoPriming-NoUltra+Bias | +0.2178% | [+0.0500%, +0.4082%] | [+0.1809%, +0.2554%] | 6/10 |
| MycoNet-NoPriming+Bias - MycoNet-NoPriming-NoUltra+Bias | +0.1475% | [-0.0023%, +0.3343%] | [+0.1125%, +0.1841%] | 5/10 |
| MycoNet-NoUltrastable+Bias - MycoNet-NoPriming-NoUltra+Bias | +0.0788% | [-0.0344%, +0.2114%] | [+0.0561%, +0.1033%] | 4/10 |
