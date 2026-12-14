"""Verify the archived, incomplete T4 NF4 study and export aggregate tables only."""
import argparse, collections, csv, hashlib, io, json, statistics, zipfile
from pathlib import Path

PREFIX = 'RSX_R32_T4_NF4_v5/'
ARCHIVE_SHA = '8a312ce6c8af134f7f23ccef83f25dd1a1b43dc567c51c4abfa176e03ce96201'

def digest(p):
    return hashlib.sha256(json.dumps(p, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('archive', type=Path)
    ap.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    a = ap.parse_args()
    assert hashlib.sha256(a.archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    a.out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(a.archive) as z:
        assert z.testzip() is None
        names = z.namelist()
        read = lambda p: json.loads(z.read(PREFIX + p))
        nested_bytes = z.read(PREFIX + 'RepairScopeX_R32_T4_Evidence.zip')
        with zipfile.ZipFile(io.BytesIO(nested_bytes)) as nested:
            assert nested.testzip() is None
            common = [n for n in nested.namelist() if PREFIX + n in names]
            assert all(nested.read(n) == z.read(PREFIX + n) for n in common)
        records = collections.defaultdict(list)
        for n in names:
            if '/records/' in n and n.endswith('.json'):
                d = json.loads(z.read(n)); p = d['payload']
                assert digest(p) == d['sha256'], n
                records[n.split('/')[2]].append(p)
        assert set(records) == {'qwen', 'factorial'}
        coverage = {}
        for stage, rr in records.items():
            root = 'results/' + stage + '/'
            jobs, protocol = read(root + 'jobs.json'), read(root + 'protocol.json')
            actual = {(p['question_hash'], p['seed'], p['arm']): p for p in rr}
            expected = {(q, seed, arm) for q, seed, arms in jobs for arm in arms}
            assert len(actual) == len(rr) and actual.keys() <= expected
            assert all(p['protocol_sha'] == digest(protocol) for p in rr)
            coverage[stage] = dict(saved_records=len(rr), planned_records=len(expected), complete_groups=sum(all((q, seed, arm) in actual for arm in arms) for q, seed, arms in jobs), planned_groups=len(jobs))
            if stage != 'qwen':
                continue
            summary = read(root + 'summary.json')
            assert actual.keys() == expected and summary['complete']
            rows = []
            for arm, s in summary['arms'].items():
                sub = [p for p in rr if p['arm'] == arm]
                states = collections.Counter(p['scoring']['state'] for p in sub)
                assert dict(states) == s['states']
                means = [statistics.mean(p[k] for p in sub) for k in ('wall_seconds', 'forward_calls', 'forward_input_positions')]
                assert all(abs(x - s[k]) < 1e-7 for x, k in zip(means, ('seconds', 'forward_calls', 'forward_positions')))
                rows.append([arm, len(sub), *(states[k] for k in 'CWIU'), *means])
            contrasts = []
            for c in summary.get('contrasts', []):
                pairs = [(actual[q, seed, c['from_arm']]['scoring']['state'], actual[q, seed, c['to_arm']]['scoring']['state']) for q, seed, _ in jobs]
                gains = sum(x != 'C' and y == 'C' for x, y in pairs)
                losses = sum(x == 'C' and y != 'C' for x, y in pairs)
                assert (gains, losses) == (c['gains'], c['losses'])
                contrasts.append([c['from_arm'], c['to_arm'], len(pairs), gains, losses, 100 * (gains - losses) / len(pairs), c['mc_nemar_p'], c['holm_p']])
            cache_raw = sum(actual[q, seed, 'direct_large']['raw_token_ids'] == actual[q, seed, 'cache_policy']['raw_token_ids'] for q, seed, _ in jobs)
            cache_state = sum(actual[q, seed, 'direct_large']['scoring']['state'] == actual[q, seed, 'cache_policy']['scoring']['state'] for q, seed, _ in jobs)
            hashes = sum(bool(p.get('conditioned_prompt_sha')) for p in rr if p['arm'] in ('finalize', 'verify_single', 'verify_two'))
        env = read('nf4_environment.json')
    assert coverage['qwen'] == dict(saved_records=336, planned_records=336, complete_groups=28, planned_groups=28)
    assert coverage['factorial'] == dict(saved_records=1, planned_records=56, complete_groups=0, planned_groups=14)
    for filename, header, data in [('arm_summary.csv', ['arm', 'n', 'C', 'W', 'I', 'U', 'mean_pipeline_seconds', 'mean_forward_calls', 'mean_forward_positions'], rows), ('paired_contrasts.csv', ['from', 'to', 'n', 'gains', 'losses', 'delta_pp', 'exact_mcnemar_p', 'holm_p'], contrasts)]:
        with (a.out / filename).open('w', newline='') as f:
            w = csv.writer(f); w.writerow(header); w.writerows(data)
    result = dict(archive_sha256=ARCHIVE_SHA, nested_archive_sha256=hashlib.sha256(nested_bytes).hexdigest(), nested_common_files_identical=len(common), record_digests_verified=sum(len(v) for v in records.values()), coverage=coverage, qwen_cache_raw_agreement=cache_raw, qwen_cache_state_agreement=cache_state, conditioned_prompt_hash_records=hashes, conditioned_prompt_hash_expected=84, environment=env)
    (a.out / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
