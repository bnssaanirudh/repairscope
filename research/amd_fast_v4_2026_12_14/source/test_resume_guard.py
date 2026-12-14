"""CPU regressions for frozen cohort, protocol and persisted wall-clock allocation."""
import tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from allocation import lease
import r32
from r29_gpu import write, digest, filehash, load_data
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 assert lease(p,180,1000)==10800
 assert lease(p,180,1600)==10200
 assert lease(p,180,11800)==0
 for minutes,now in [(179,1600),(180,999)]:
  try:lease(p,minutes,now)
  except ValueError:pass
  else:raise AssertionError('bad allocation accepted')
 d=load_data();cfg=dict(factorial_n=7,repeat_n=3,seed_n=7,published_n=14,qwen_n=7)
 jobs=r32.plan(d,cfg,'factorial');write(p/'jobs.json',r32.expected_jobs(d,cfg,'factorial'));assert r32.verify_jobs(p,d,cfg,'factorial')==jobs
 proto=dict(stage='factorial',cohort_sha=digest(jobs),config=cfg,code_sha={q.name:filehash(q) for q in r32.BASE.glob('*.py')},data_sha=filehash(r32.BASE/'density_private.json.gz'),upstream_sha=filehash(r32.BASE/'upstream_eval_llada.py'))
 write(p/'protocol.json',proto);assert r32.validated_protocol(p,'factorial',cfg,jobs)==digest(proto)
 proto['cohort_sha']='tampered';write(p/'protocol.json',proto)
 try:r32.validated_protocol(p,'factorial',cfg,jobs)
 except RuntimeError:pass
 else:raise AssertionError('bad protocol accepted')
 write(p/'jobs.json',r32.expected_jobs(d,cfg,'factorial')[1:])
 try:r32.verify_jobs(p,d,cfg,'factorial')
 except RuntimeError:pass
 else:raise AssertionError('bad jobs accepted')
print('PASS: immutable 180-minute wall lease, restart/expiry/rollback, exact jobs and protocol checks')
