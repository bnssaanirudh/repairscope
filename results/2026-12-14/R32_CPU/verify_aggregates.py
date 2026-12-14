from pathlib import Path
import csv, json, hashlib, math
P=Path(__file__).resolve().parent
for line in (P/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    assert hashlib.sha256((P/name).read_bytes()).hexdigest()==digest,name
checks=0
def rows(name):
    return list(csv.DictReader((P/name).open()))
def eq(a,b):
    global checks
    assert math.isclose(float(a),float(b),abs_tol=1e-8),(a,b)
    checks+=1
for f in ['fresh_benchmark_effects.csv','alternative_paired_effects.csv']:
    for r in rows(f):
        n,s,l,g,h=map(int,[r['n'],r['small'],r['large'],r['gains'],r['losses']]);assert 0<=h<=s<=n and 0<=g<=n-s and 0<=l<=n
        eq(l-s,g-h);eq(r['delta_pp'],100*(l-s)/n)
for r in rows('numeric_diagnostic_by_dataset.csv'):
    n=int(r['n']);eq(r['strict_delta_pp'],100*(int(r['large_strict'])-int(r['small_strict']))/n);eq(r['numeric_eos_delta_pp'],100*(int(r['large_numeric_match'])-int(r['small_numeric_match']))/n)
for r in rows('pilot_seed_contrasts.csv'):
    eq(r['delta_pp'],100*(int(r['gains'])-int(r['losses']))/int(r['n']))
d=json.loads((P/'principal_tables_recomputed.json').read_text())
for m,v in d['source_comparisons'].items():
    for state,n in v['small'].items():eq(n,sum(c for k,c in v['transitions'].items() if k.startswith(state+'->')))
    for state,n in v['large'].items():eq(n,sum(c for k,c in v['transitions'].items() if k.endswith('->'+state)))
    eq(sum(v['small'].values()),1000);eq(sum(v['large'].values()),1000)
for a,v in d['native_transitions'].items():eq(sum(v.values()),310)
f=json.loads((P/'technical_summary.json').read_text())['finalization'];s=rows('finalization_stop_states.csv');fin=[r for r in s if r['arm']=='finalize128'];eq(sum(int(r['n']) for r in fin),f['n']);eq(sum(int(r['n']) for r in fin if r['label']!='correct'),f['finalize_fail']);eq(sum(int(r['n']) for r in fin if r['label']!='correct' and r['stop_reason']=='length'),f['fail_length'])
print(f'PASS: checksum manifest and {checks} numerical consistency checks. Not a raw-data or semantic validation.')
