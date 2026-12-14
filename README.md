# RepairScopeX — Diffusion language model repair and evaluation

Research notebook archive for **Completion Is Not Correction: Attributing Accuracy Gains to Decoding Budgets, Extraction and Revision in Diffusion Language Models**.

**Authors:** Badampudi Agasthya Anirudh; Subramaniyaswamy V (corresponding author).

## Repository layout

- `notebooks/01_foundations/`: task generators, AR controls, early Dream/SDLM experiments.
- `notebooks/02_native_repair/`: Dream, ALoDLM, MDLM, BD3LM source and native repair studies.
- `notebooks/03_evaluability/`: NB29 and E01–E05 evidence on scorable answers and decoding length.
- `notebooks/04_policy_and_mechanism/`: E06–E12, calibration, mechanism studies and V2 protocols.
- `notebooks/05_external_validation/`: R02–R08 external testing and grading.
- `notebooks/legacy_versions/`: historical revisions and previous notebook variants.
- `NOTEBOOK_INVENTORY.csv`: recovered source and execution/provenance status.
- `results/`: result archive manifest; binary model/data archives are *not* indiscriminately mirrored.
- `MISSING_OR_UNVERIFIED.md`: sources and experiments that remain unavailable or unverified.

Notebooks are preserved as **source code**, but outputs may be stripped before publication to avoid leaking credentials, personally identifiable notes or private model records. A notebook being present **does not** establish that its experiments were executed.

## Empirical scope and negative results

The archived 774 native-repair attempts comprise nonexchangeable cohorts and should not be pooled into a single success rate. On 36 archived E10 problems with a pre-specified manifest, the recovered router returned 20 correct compared with 24 under preservation; it repaired one initially unsuccessful response while damaging five initially correct responses. In R06, 256-token initial generation achieved 28/48 strict successes versus 4/48 at 128 tokens. A separate fixed R08 cohort produced 19/48 versus 0/48; 256-token regeneration also achieved 19/48. None of these results validates a universally superior repair policy.

## Scientific update — 14 December 2026 (AMD BF16 and T4 NF4)

- [AMD FAST V4 BF16 aggregates, paired contrasts, verification and replay code](results/2026-12-14/BF16_Dec14/): all 250 planned core records verified against the recovered archive; optional ALoDLM was not executed. The original source archive passed its 26-file checksum manifest. Only 28 unique question hashes across the BF16 evidence; repeated seeds and arms are not independent.
- [R32 CPU reconciliation and reproducible tables](results/2026-12-14/R32_CPU/): aggregate package passed its checksum manifest and 145 arithmetic checks.
- [T4 NF4 aggregates and verification](results/2026-12-14/T4_NF4/): 336/336 Qwen records (28 complete groups); only 1/56 factorial records (zero complete groups). NF4 conditioned-prompt hashes were absent (0/84), so exact conditioned prompt identity cannot be verified. Keep NF4 and BF16 separate; neither validates independent human assessment.
- [FAST V4 campaign source and handoff status](research/amd_fast_v4_2026_12_14/README.md): selected original configuration, launchers, environment checks and tests, with the original source hash manifest and explicit remaining source-transfer status.

All public results are aggregates. The original private record archives, questions, references, raw generated outputs, item-level hashes, weights and restricted upstream source are intentionally not mirrored. These exploratory results do not establish equivalence or an independently confirmed repair mechanism.

## Scientific update — 9 December 2026 (R29 completed)

See [R29 results and scope](results/2026-12-09/README.md), [verified aggregates](results/2026-12-09/verified_summary.json) and [paired effects by benchmark](results/2026-12-09/paired_effects.csv). Both frozen studies completed (1,080 arm records). LLaDA large-canvas step doubling yields +4.17 pp (95% CI -1.25 to 9.58, Holm p=0.338) at approximately double decoding time. Qwen3 cache-free prefix replay improves on the short baseline (+5.83 pp, adjusted p=0.03125) but not direct larger generation (-0.83 pp, adjusted p=1). The previous confound is partially addressed, not conclusively explained. No independent human ratings are claimed.

## Earlier scientific update — 8 December 2026

See [aggregate evidence and limitations](results/2026-12-08/README.md), [benchmark-level paired effects](results/2026-12-08/benchmark_effects.csv), [scorer replay](results/2026-12-08/rescoring_audit.json), [exact-arithmetic sensitivity](results/2026-12-08/paired_sensitivity.csv), and the [R29 confirmation protocol](results/2026-12-08/r29_protocol.md).

The frozen scorer reproduced 9,880 archived arm records without discrepancies (329 fixtures passed). Conservative arithmetic sensitivity preserved the major conclusions, but is not independent semantic validation or Math-Verify. Across the shared 1,000-question cohort, paired strict-match differences were +25.1, +9.9 and -2.3 percentage points for ALoDLM-8B, Qwen3-8B and LLaDA-8B. LLaDA's canvas expansion also changed step density, limiting causal attribution. R29 was planned at the time of this earlier update; completed results are linked above. No independent human validation results are claimed.

## Reproduction

Open the target notebook in Google Colab, inspect its first cells for runtime and dependency constraints, acquire any third-party weights or datasets under their original terms, and check the expected protocol/manifest before comparing outputs. CUDA availability is not guaranteed on free Colab; some runs require model licensing or an authorized Hugging Face session. Keep credentials in private runtime secrets, never in notebooks or GitHub.

Use `NOTEBOOK_INVENTORY.csv` and `MISSING_OR_UNVERIFIED.md` to distinguish notebooks from result-only checkpoints and planned but incomplete protocols.

## Publication status

This is an ongoing research archive. No journal acceptance, persistent dataset DOI, equivalence finding or comprehensive redistributability clearance is claimed. Consult the research manuscript and coauthor-approved disclosures before citing results. Third-party datasets and checkpoints retain their original licenses.
