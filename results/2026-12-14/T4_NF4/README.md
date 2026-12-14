# RepairScope-X R32 T4 NF4 — recovered archive, 14 December 2026

Separate precision and environment from the AMD BF16 experiment. The recovered Colab export contains 336/336 Qwen records (28 complete question groups), and only 1/56 LLaDA factorial records (0/14 complete groups). No LLaDA factorial effect is estimable from this archive. Other planned T4 stages are not evidenced.

All 337 outer record digests, job membership and protocol digests were checked. The nested evidence ZIP passes CRC and all 345 shared files match exactly. Qwen direct-large and cache policy match on raw tokens and scorer state in 28/28 groups. Conditioned-prompt hashes are absent in all 84 relevant T4 records; the nested T4 source has a prompt-input override but this does not prove prompt identity at execution. Treat these controls as exploratory, not independently verified semantic corrections. No new inference, independent human scoring, pooling across precision settings or equivalence claim.

Reproduce the exported aggregates with Python 3:
```sh
python reproduce_t4.py /authorized/path/RSX_R32_T4_NF4_v5-20261214T080453Z-1-001.zip
```
The private source archive and raw responses, questions, reference answers, question hashes, and logs are not included. The script verifies archive integrity and reproduces stored scoring states and descriptive contrasts; it does not rerun a model or independent semantic assessment. The archived p-values are descriptive, with small cohorts and shared questions.
