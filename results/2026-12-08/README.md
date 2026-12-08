# RepairScope-X — 8 December 2026 evidence update

Current author-review manuscript: **Completion Is Not Correction: Attributing Accuracy Gains to Decoding Budgets, Extraction and Revision in Diffusion Language Models**.

## Published evidence in this directory

- `benchmark_effects.csv`: 21 benchmark/model paired comparisons from the shared 1,000-question cohort. The exported table retains the archived numeric counts and bootstrap estimates; insignificant decimal serialization differences may occur.
- `rescoring_audit.json`: frozen R27 scorer replay of 9,880 records, zero changed states, 329 fixture checks passed; 20,000-replicate stratified bootstrap summaries.
- `paired_sensitivity.csv`: conservative exact-arithmetic extension, retaining the archived classifications as the primary endpoint. Nine unresolved arm records became matches and two became completed-wrong (all MATH-500 fraction-notation cases). This was not Math-Verify, which was dependency-blocked, and not independent semantic adjudication.
- `r29_protocol.md`: planned confirmation study. No new R29 GPU results are claimed.

The primary cross-model strict-match differences are +25.1 pp (ALoDLM-8B), +9.9 pp (Qwen3-8B), and -2.3 pp (LLaDA-8B). The exact-arithmetic sensitivity yields +25.1, +9.9, and -2.4 pp respectively. Saturation and all eight native editing net changes are unchanged.

LLaDA's fixed 128-step schedule confounds canvas length with denoising steps per block. Its 125 losses among 399 originally matched responses cannot be attributed solely to canvas length. The published table separates benchmark effects; these are paired observations, not independent model-question samples. Degenerate empirical bootstrap intervals do not imply certainty.

## Boundaries

This is an aggregate-evidence update, not a complete independent reproduction release or a Zenodo deposit. The private input archive, prompt/response texts, answer keys, human review packets, author-review manuscript and embedded-data notebooks are withheld until redistribution and author approval are confirmed. No human ratings or published-method comparisons have been completed. Historical R09 and E10 compact ledgers lack sufficient raw text and gold answers for a uniform project-wide rescoring. The current Q8 progress log is not a final research result.
