# AMD FAST V4 — 14 December 2026 source index

The core AMD BF16 execution was recovered and all 250 records verified. See [results and replay](../../results/2026-12-14/BF16_Dec14/) and the separate [NF4 audit](../../results/2026-12-14/T4_NF4/). The original evidence archive SHA-256 is c1167cad7104951999f03157be8b423171c9b47c3fe202dbd081fc406b84493d.

## Source coverage

The 16 original files currently committed (including the source manifest) match the recovered archive byte-for-byte: allocation, configuration, prefetch, preflight, dependency pins, launcher, stage timing, package verification, six test scripts and pinned upstream loader. The full original manifest covers 26 files plus the manifest itself; do not interpret this selected public copy as a complete executable GPU package.

Remaining original project source for transfer: original campaign README (pre-execution plan), source/alodlm_campaign.py, source/audit.py, source/frozen_scorer.py, source/r29_gpu.py, source/r31.py, source/r32.py. These originals are preserved in a filtered source handoff ZIP; not yet present in this Git tree. Preserve the original README as ORIGINAL_CAMPAIGN_README.md.

Deliberately excluded pending release/redistribution clearance: source/density_private.json.gz, source/results_cpu/extension_manifest.json, source/upstream_eval_llada.py, source/llada_sampler.py. Do not commit raw evidence, weights, credentials, or benchmark item identifiers. Full execution and original package verification require the authorized original archive and reviewed dependencies, in a separate private work directory.

The original SOURCE_SHA256SUMS.txt records the full original archive, not the selected public files. The original verify_package.py cannot pass against a partial checkout. No new GPU execution, independent semantic review or paper submission approval is implied.
