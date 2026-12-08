# R29 — planned scientific confirmation

**Status: not executed.** Freeze the protocol before collecting new results. Use the existing AMD MI300X ROCm environment; do not reinstall PyTorch or use a lower-precision fallback.

## Primary LLaDA step-density experiment

240 questions selected by outcome-independent hash ranking within the original benchmark strata: GSM8K 84, SVAMP 51, MATH-500 51, AMC2023 18, AIME2024/2025/2026 12 each. Use the pinned LLaDA-8B checkpoint revision `08b83a6feb34df1a6011b80c3c00c7563e963b07`, BF16, original prompt, per-question seed and low-confidence sampler, 32-token blocks.

| Arm | Arithmetic canvas | Competition canvas | Total steps |
|---|---:|---:|---:|
| Short | 256 | 512 | 128 |
| Large fixed steps | 512 | 1024 | 128 |
| Large matched density | 512 | 1024 | 256 |

720 fresh arm evaluations; archived outputs retained solely for reproduction comparison. Compare large/256 vs large/128 (additional steps at fixed canvas) and large/256 vs short/128 (matched steps per block). Report raw and original-cohort-standardized effects, paired bootstrap intervals (20,000 within-stratum resamples), exact McNemar and Holm adjustment across the two primary contrasts. Incomplete runs are descriptive only. This is not a full factorial design. Record model revision, actual forward calls, tokens, wall-clock and termination. Preserve atomic checkpoints and checksum verification.

## Optional Qwen3 prefix study

120 questions, 360 arm records, with preservation for completed sources. Append the exact short token IDs to the original prefix, then generate within the remaining allowance. Account for prefix replay cost; do not claim cache-retaining continuation. This does not resolve ALoDLM continuation.

## Reporting constraints

No new R29 inference results or independent human labels exist in this update. No implementation is represented as ReMDM, CORE or CoDR without a faithful verified adapter and matched controls. Do not retune the exposed routing test. CPU scorer replay and exact-arithmetic sensitivity are separate from the planned Math-Verify analysis. The private execution package contains embedded benchmark data and is not redistributed here.
