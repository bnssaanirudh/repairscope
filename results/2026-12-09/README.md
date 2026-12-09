# R29 confirmation results — 9 December 2026

Both frozen follow-ups completed: 720 LLaDA arm records on 240 questions, 360 Qwen3 arm records on 120 questions (33 shared question keys). All record checksums and original scorer classifications were verified. The original scorer replay across this and the earlier principal AMD studies now covers 10,960 arm records, with 329 regression fixtures passing. This is not independent semantic validation.

| Prespecified contrast | Gains/losses | Delta (pp) | 95% CI (pp) | Holm p |
|---|---:|---:|---:|---:|
| LLaDA large256 vs large128 | 27/17 | +4.17 | [-1.25, 9.58] | 0.338 |
| LLaDA large256 vs short128 | 32/21 | +4.58 | [-1.25, 10.42] | 0.338 |
| Qwen prefix vs short | 7/0 | +5.83 | [2.50, 10.00] | 0.03125 |
| Qwen prefix vs direct large | 1/2 | -0.83 | [-4.17, 1.67] | 1.00 |

LLaDA short128, large128 and large256 match 75, 76 and 86 of 240, respectively. Mean decoder times are 3.65, 5.28 and 10.66 s. Fixed large-canvas step scaling has an uncertain positive effect at approximately twice the measured cost. Only 417/480 archived fixed-step replays are token-identical; 458/480 labels match. Primary inference uses contemporaneous controls. MATH-500's five gains and zero losses at fixed large canvas are exploratory (exact nominal p=0.0625); no proof of a general step-density mechanism.

Qwen short, direct-large and prefix policy match 24, 32 and 31 of 120. All short sequences are exact prefixes of direct-large; 88/120 policy outputs exactly match direct-large. 61 length-capped sources are replayed, 59 preserved. Prefix policy versus direct-large takes 8.72 vs 8.70 mean source-inclusive decoder seconds and more input positions. This is cache-free prefix replay, not cache-retaining continuation or a diffusion continuation test.

The alternative bounded exact-rational sensitivity check on 1,080 new records changes four U to C and two U to W. Fixed-canvas step effect remains +4.17 pp; matched-density versus short becomes +4.17 pp (from +4.58). Both Qwen planned effects and adjusted p-values are unchanged. This is not Math-Verify.

Files: `verified_summary.json` (recomputed aggregate output), `paired_effects.csv` (all six contrasts and seven dataset strata each; only planned contrasts have Holm values). The public update excludes raw responses, benchmark text, answer keys, review packets and unapproved manuscript. Full public artifact, DOI, independent semantic validation, external remasking baseline, ALoDLM continuation, multi-seed checks and author approvals remain pending.
