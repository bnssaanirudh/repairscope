"""Recompute descriptive manuscript tables from the private FAST V4 evidence ZIP.
No raw benchmark questions, answers, or generated responses are exported.
Python standard library only. Usage: python reproduce_tables.py <evidence.zip>
"""
import csv, hashlib, json, sys, zipfile, statistics, collections
from pathlib import Path
P=Path(__file__).resolve().parent
Z=Path(sys.argv[1])
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()).hexdigest()
counts={'qwen':84,'published':42,'factorial':28,'repeat':12,'seeds':84}
with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    records=collections.defaultdict(list)
    for n in z.namelist():
        if '/records/' not in n or not n.endswith('.json'):continue
        d=json.loads(z.read(n));p=d['payload']; assert digest(p)==d['sha256'],n
        stage=n.split('/')[2]; records[stage].append(p)
    assert {s:len(v) for s,v in records.items()}==counts
    rows=[]; contrasts=[]; seed_rows=[]; verification={}
    for s,rr in records.items():
        base='evidence/qwen/qwen' if s=='qwen' else f'evidence/llada/{s}'
        jobs=json.loads(z.read(base+'/jobs.json')); summary=json.loads(z.read(base+'/summary.json')); protocol=json.loads(z.read(base+'/protocol.json'))
        actual={(p['question_hash'],p['seed'],p['arm']):p for p in rr}
        expected={(q,seed,a) for q,seed,arms in jobs for a in arms}
        assert len(actual)==len(rr) and actual.keys()==expected
        assert all(p['protocol_sha']==digest(protocol) for p in rr)
        assert summary['complete'] and summary['saved_records']==len(rr)
        for a,st in summary['arms'].items():
            rec=[p for p in rr if p['arm']==a]; states=collections.Counter(p['scoring']['state'] for p in rec)
            assert dict(states)==st['states']
            means=[statistics.mean(p[k] for p in rec) for k in ('wall_seconds','forward_calls','forward_input_positions')]
            assert all(abs(x-st[k])<1e-7 for x,k in zip(means,['seconds','forward_calls','forward_positions']))
            rows.append([s,a,len(rec),*(states[k] for k in 'CWIU'),*means])
        for c in summary.get('contrasts',[]):
            pairs=[(actual[q,seed,c['from_arm']]['scoring']['state'],actual[q,seed,c['to_arm']]['scoring']['state']) for q,seed,_ in jobs]
            g=sum(a!='C' and b=='C' for a,b in pairs);l=sum(a=='C' and b!='C' for a,b in pairs)
            assert (g,l)==(c['gains'],c['losses'])
            contrasts.append([s,c['from_arm'],c['to_arm'],len(pairs),g,l,100*(g-l)/len(pairs),c.get('mc_nemar_p'),c.get('holm_p')])
        if s=='seeds':
            for seed in sorted({p['seed'] for p in rr}):
                for a in ('short128','short256','large128','large256'):
                    sub=[p for p in rr if p['seed']==seed and p['arm']==a];c=sum(p['scoring']['state']=='C' for p in sub)
                    assert c==summary['by_seed'][str(seed)]['correct'][a]
                    seed_rows.append([seed,a,len(sub),c])
        if s=='qwen':
            verification['qwen_cache_raw_token_agreement']=sum(actual[q,seed,'direct_large']['raw_token_ids']==actual[q,seed,'cache_policy']['raw_token_ids'] for q,seed,_ in jobs)
            verification['qwen_cache_state_agreement']=sum(actual[q,seed,'direct_large']['scoring']['state']==actual[q,seed,'cache_policy']['scoring']['state'] for q,seed,_ in jobs)
            verification['conditioned_prompt_hashes']=sum(bool(p.get('conditioned_prompt_sha')) for p in rr if p['arm'] in ('finalize','verify_single','verify_two'))
    ref={(p['question_hash'],p['seed'],p['arm']):p for p in records['factorial']}
    verification['repeat_agreement']={k:sum(p[k]==ref[p['question_hash'],p['seed'],p['arm']][k] for p in records['repeat']) for k in ('raw_token_ids','visible_ids','stop_reason','scoring')}
    verification.update(record_counts=counts,distinct_question_hashes=len({p['question_hash'] for rr in records.values() for p in rr}),archive_sha256=hashlib.sha256(Z.read_bytes()).hexdigest(),all_core_summary_complete=True)
for name,header,data in [('arm_summary.csv',['stage','arm','n','C','W','I','U','mean_pipeline_seconds','mean_forward_calls','mean_forward_positions'],rows),('paired_contrasts.csv',['stage','from','to','n','gains','losses','delta_pp','exact_mcnemar_p','holm_p'],contrasts),('seed_summary.csv',['seed','arm','n','C'],seed_rows)]:
    with (P/name).open('w',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(data)
(P/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
