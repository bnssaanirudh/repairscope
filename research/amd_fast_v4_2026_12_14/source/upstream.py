"""Load only author sampler functions from verified upstream source; no lm-eval install."""
import ast, hashlib, pathlib, urllib.request, types
COMMIT='169c9b9198dc1979582900cc6bb888d308bf9304'
BLOB='c687df17e9a2db853c079451cdf4539572aba4d6'
URL=f'https://raw.githubusercontent.com/guanghanwang/ReMDM-LLaDA/{COMMIT}/eval_llada.py'
def gitblob(data):return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
def get_source(path):
 p=pathlib.Path(path)
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  with urllib.request.urlopen(URL,timeout=60) as r:data=r.read(1000000)
  if gitblob(data)!=BLOB:raise RuntimeError('Upstream source blob mismatch; no fallback sampler allowed')
  tmp=p.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(p)
 data=p.read_bytes()
 if gitblob(data)!=BLOB:raise RuntimeError('Upstream source blob mismatch; replace with verified original')
 return data

def methods(data):
 import torch, numpy as np
 import torch.nn.functional as F
 tree=ast.parse(data);cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='LLaDAEvalHarness')
 names=['llada_conf_sample','llada_remdm_sample']; nodes=[next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_sample_categorical')]+[next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==name) for name in names]
 env=dict(torch=torch,np=np,F=F);exec(compile(ast.Module(body=nodes,type_ignores=[]),'verified_upstream_eval_llada.py','exec'),env)
 return {n:env[n] for n in names}

def sampler(model,tok,canvas,fn):
 # Exactly the upstream function body, with attributes supplied by the adapter.
 obj=types.SimpleNamespace(model=model,tokenizer=tok,mask_length=canvas,sampling_steps=canvas,block_size=32,mask_id=126336,remdm_number=1)
 return lambda prompt:fn(obj,prompt)

def smoke(up):
 # Author functions are executed on a tiny CPU fake model before real GPU work.
 # A dominant ordinary token guarantees the known forward schedule without EOS.
 import torch
 class Fake:
  device=torch.device('cpu')
  calls=0
  def __call__(self,x):
   self.calls+=1
   z=torch.full((*x.shape,8),-100.,dtype=torch.float32);z[...,2]=100.
   return types.SimpleNamespace(logits=z)
 # Actual upstream function takes self.mask_id, so use small toy mask token.
 for name,n in [('llada_conf_sample',32),('llada_remdm_sample',64)]:
  model=Fake();p=torch.tensor([[1,3]])
  obj=types.SimpleNamespace(model=model,tokenizer=types.SimpleNamespace(eos_token_id=7),mask_length=32,sampling_steps=32,block_size=32,mask_id=6,remdm_number=1)
  torch.manual_seed(3);out=up[name](obj,p)
  assert model.calls==n and torch.equal(out[:,:2],p) and bool((out[:,2:]==2).all()),(name,model.calls)
 print('PASS: exact upstream sampler CPU smoke; 32/64 forwards; prefix preserved',flush=True)
