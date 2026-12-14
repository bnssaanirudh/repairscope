"""Time-bounded single-GPU campaign; reuse LLaDA, preserve scientific protocol."""
import argparse, hashlib, json, os, pathlib, subprocess, sys, time, zipfile, signal, fcntl
P=pathlib.Path(__file__).resolve().parent; S=P/'source'
from allocation import lease, atomic_json
EXPORT_RESERVE=300

def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--minutes',type=float,default=180);p.add_argument('--execute',action='store_true');p.add_argument('--online',action='store_true',help='Allow downloads during billed time');p.add_argument('--skip-qwen',action='store_true',help='Only if existing Qwen evidence has been independently verified');p.add_argument('--skip-alodlm',action='store_true',help='Defer exploratory replay');a=p.parse_args()
 if not 0<a.minutes<=180:p.error('minutes must be in (0,180]')
 if not a.execute:print('Plan only: preflight -> Qwen cache/verification -> single-load LLaDA (published, factorial, repeat, seeds) -> optional ALoDLM -> export. Pass --execute to launch.');return
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
 if out.is_relative_to(P) or P.is_relative_to(out):raise ValueError('Use a separate persistent output directory outside the package')
 lock=out/'active.lock';fd=os.open(lock,os.O_CREAT|os.O_RDWR,0o600)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:os.close(fd);raise RuntimeError('Another campaign is active')
 os.ftruncate(fd,0);os.write(fd,str(os.getpid()).encode())
 if not a.online:os.environ['RSX_OFFLINE']='1'
 os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
 logs=out/'logs';logs.mkdir(exist_ok=True);result={}
 try: remaining=lease(out,a.minutes)
 except BaseException:
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd);raise
 deadline=time.monotonic()+remaining
 if remaining<=EXPORT_RESERVE+30:
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd);raise RuntimeError('Original allocation exhausted or inside export reserve; no GPU launch')
 def interrupted(signum,frame):raise KeyboardInterrupt(f'Signal {signum}')
 previous_handler=signal.signal(signal.SIGTERM,interrupted)
 def run(name,args,budget=None,internal=False):
  sec=min(budget*60 if budget is not None else float('inf'),deadline-time.monotonic()-EXPORT_RESERVE)
  if sec<30:result[name]={'status':'skipped_time'};return False
  args=list(args)
  if internal:args+=['--minutes',str(max(.05,(sec-20)/60))]
  started=time.monotonic()
  with (logs/f'{name}.log').open('a') as f:
   f.write(f'\n--- {time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())} --- allowance_seconds={sec:.1f}\n');f.flush()
   proc=subprocess.Popen([sys.executable,'-u',*map(str,args)],cwd=S,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
   try:rc=proc.wait(timeout=sec)
   except (subprocess.TimeoutExpired,KeyboardInterrupt) as exc:
    os.killpg(proc.pid,signal.SIGTERM)
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
    result[name]={'status':'interrupted_or_timeout','elapsed_seconds':time.monotonic()-started}
    if isinstance(exc,KeyboardInterrupt):raise
    return False
  result[name]={'status':f'exit_{rc}','elapsed_seconds':time.monotonic()-started};return rc==0
 try:
  if not run('integrity',[P/'verify_package.py'],1):raise RuntimeError('Package integrity failed')
  cache_args=[P/'prefetch.py','--check-only']+(['--skip-qwen'] if a.skip_qwen else [])+(['--skip-alodlm'] if a.skip_alodlm else [])
  if not a.online and not run('cache_check',cache_args,2):raise RuntimeError('Pinned cache missing; prepare before billing or explicitly use --online')
  if not run('preflight',[P/'preflight.py'],3):raise RuntimeError('GPU admission failed')
  if not run('cpu_protocol',[S/'r31.py','--stage','selftest'],2):raise RuntimeError('Protocol selftest failed')
  if not run('cpu_sampler',[S/'test_fast_sampler.py'],2):raise RuntimeError('Sampler selftest failed')
  if not run('cpu_cache',[S/'test_cache.py'],1):raise RuntimeError('Cache control-flow selftest failed')
  if not run('cpu_conditioned',[S/'test_conditioned_prompt.py'],1):raise RuntimeError('Conditioned prompt selftest failed')
  if not run('cpu_upstream',[S/'test_upstream_sampler.py'],1):raise RuntimeError('Upstream sampler selftest failed')
  # Reviewer-critical cache/verification controls before exploratory ALoDLM.
  common=['--config',P/'config.json','--limits',P/'stage_minutes.json']
  if not a.skip_qwen:run('qwen',[S/'r32.py','--stage','qwen_family','--out',out/'qwen',*common],40,internal=True)
  else:result['qwen']={'status':'explicitly_skipped'}
  run('llada_shared',[S/'r32.py','--stage','amd_selected','--out',out/'llada',*common],120,internal=True)
  if a.skip_alodlm:result['alodlm']={'status':'explicitly_skipped'}
  elif deadline-time.monotonic()-EXPORT_RESERVE<600:result['alodlm']={'status':'deferred_insufficient_time_for_load'}
  else:run('alodlm',[S/'alodlm_campaign.py','--out',out/'alodlm'],25,internal=True)
 finally:
  from pathlib import Path
  summaries={'qwen':out/'qwen/qwen/summary.json','published':out/'llada/published/summary.json','factorial':out/'llada/factorial/summary.json','repeat':out/'llada/repeat/summary.json','seeds':out/'llada/seeds/summary.json','alodlm':out/'alodlm/summary.json'}
  coverage={}
  for key,path in summaries.items():
   planned={'qwen':84,'published':42,'factorial':28,'repeat':12,'seeds':84,'alodlm':42}[key]
   count=len(list((path.parent/'records').glob('*.json')))
   row={'planned_records':planned,'checkpoint_files_unverified':count,'summary_reports_complete':False}
   if path.is_file():
    q=json.loads(path.read_text());row.update(summary_saved_records=q.get('saved_records'),complete_groups=q.get('complete_groups'),planned_groups=q.get('planned_groups'),summary_reports_complete=bool(q.get('complete') and q.get('saved_records')==planned and count==planned))
   coverage[key]=row
  result['coverage']=coverage;result['all_planned_complete']=all(v['summary_reports_complete'] for v in coverage.values())
  result['all_core_summary_complete']=all(coverage[k]['summary_reports_complete'] for k in ('qwen','published','factorial','repeat','seeds'))
  result['optional_alodlm_complete']=coverage['alodlm']['summary_reports_complete']
  atomic_json(out/'campaign_status.json',result)
  # Persistent per-record checkpoints survive even if archival exceeds reserve.
  zpath=out.parent/(out.name+'_PRIVATE_EVIDENCE.zip');tmp=zpath.with_suffix('.tmp')
  try:
   with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    for f in sorted(out.rglob('*')):
     if f.is_file() and f!=lock and not f.name.endswith('.tmp'):z.write(f,'evidence/'+str(f.relative_to(out)))
    for line in (P/'SOURCE_SHA256SUMS.txt').read_text().splitlines():
     _,name=line.split('  ',1);f=P/name;z.write(f,'campaign_source/'+name)
    z.write(P/'SOURCE_SHA256SUMS.txt','campaign_source/SOURCE_SHA256SUMS.txt')
   tmp.replace(zpath)
   with zpath.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
   zpath.with_suffix('.zip.sha256').write_text(sha+'  '+zpath.name+'\n');print(zpath,sha)
  finally:signal.signal(signal.SIGTERM,previous_handler);fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
if __name__=='__main__':main()
