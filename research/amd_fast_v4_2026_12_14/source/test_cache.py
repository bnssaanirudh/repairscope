"""CPU mock verifies live KV path, single-token forwards, stop/preserve, and token accounting.
Does not certify actual Qwen/ROCm performance or compatibility."""
import types, torch
from r31 import cache_decode
class FakeCuda:
 def synchronize(self):pass
 def manual_seed_all(self,s):pass
 def reset_peak_memory_stats(self):pass
 def max_memory_allocated(self):return 0
class Torch:
 cuda=FakeCuda()
 def __getattr__(self,k):return getattr(torch,k)
class Model:
 def __init__(self,end):self.end=end;self.calls=[]
 def __call__(self,input_ids,attention_mask,past_key_values,use_cache,cache_position,return_dict):
  n=input_ids.shape[1];old=past_key_values or 0;assert attention_mask.shape[1]==n+old;assert cache_position.tolist()==list(range(old,old+n));self.calls.append((old,n));z=torch.zeros(1,n,32);z[0,-1,3 if len(self.calls)!=self.end else 7]=100;return types.SimpleNamespace(past_key_values=old+n,logits=z)
class E:
 t=Torch();ends={7}
 def __init__(self,end):self.model=Model(end)
 def input(self,c):return types.SimpleNamespace(input_ids=torch.tensor([[1,2,4]]),attention_mask=torch.ones((1,3),dtype=torch.long))
 def finish(self,ids,b):
  end=next((i for i,x in enumerate(ids) if x in self.ends),len(ids));return dict(text=' '.join(map(str,ids[:end])),raw_token_ids=ids,visible_ids=ids[:end],mask_count=0,stop_reason='eos' if end<len(ids) else ('length' if len(ids)>=b else 'unknown'),new_tokens=len(ids))
for stop in [2,4,8,99]:
 a,b=E(stop),E(stop);short,pol=cache_decode(a,{},8,17,split=3);direct=cache_decode(b,{},8,17)
 assert pol['raw_token_ids']==direct['raw_token_ids'];assert a.model.calls==b.model.calls;assert a.model.calls[0]==(0,3) and all(n==1 for _,n in a.model.calls[1:]);assert pol['forward_input_positions']==3+len(pol['raw_token_ids'])-1;assert (pol['action']=='preserve')==(stop<=3)
print('PASS: CPU live-cache control-flow mock (early EOS, boundary crossing, full cap), identical direct/split outputs, no re-prefill.')
