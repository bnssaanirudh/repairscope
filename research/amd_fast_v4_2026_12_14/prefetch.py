"""Optional CPU-only cache preparation. Run before starting GPU billing when possible."""
import argparse, os, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'source'))
from r29_gpu import load_data
from alodlm_campaign import MODEL, REV, COMMIT

def main():
 p=argparse.ArgumentParser();p.add_argument('--check-only',action='store_true');p.add_argument('--workers',type=int,default=4);p.add_argument('--skip-qwen',action='store_true');p.add_argument('--skip-alodlm',action='store_true');a=p.parse_args()
 from huggingface_hub import snapshot_download
 proto=load_data()['llada_protocol']
 qproto=load_data()['qwen_protocol']
 patterns=['*.json','*.py','*.safetensors','*.model','*.txt','*.tiktoken','*.jinja']
 targets=[(proto['model'],proto['revision'],patterns)]
 if not a.skip_qwen:targets.insert(0,(qproto['model'],qproto['revision'],patterns))
 if not a.skip_alodlm:targets.append((MODEL,REV,None))
 for model,rev,patterns in targets:
  path=Path(snapshot_download(model,revision=rev,allow_patterns=patterns,local_files_only=a.check_only,max_workers=a.workers))
  assert path.name==rev
  weights=list(path.rglob('*.safetensors'));assert weights and all(f.stat().st_size>0 for f in weights),f'Missing weights {path}'
  import json
  for idx in path.rglob('*.safetensors.index.json'):
   files=set(json.loads(idx.read_text())['weight_map'].values());assert all((idx.parent/f).is_file() for f in files),f'Missing indexed shards {idx}'
  print('CACHE_OK',model,rev,len(weights),flush=True)
 if a.skip_alodlm:return
 repo=Path(os.environ.get('RSX_ALODLM_REPO',str(Path(__file__).resolve().parent/'upstream_alodlm')))
 if not (repo/'.git').exists():
  if a.check_only:raise RuntimeError('Missing upstream clone')
  subprocess.run(['git','clone','https://github.com/amazon-science/ALoDLM.git',str(repo)],check=True)
 if not a.check_only:subprocess.run(['git','-C',str(repo),'checkout','--detach',COMMIT],check=True)
 assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==COMMIT
 assert not subprocess.check_output(['git','-C',str(repo),'status','--porcelain','--untracked-files=no'],text=True).strip()
 print('PINNED_SOURCE_OK',COMMIT,flush=True)
if __name__=='__main__':main()
