import torch, types, time
from llada_sampler import generate, generate_reference
class Model:
 def __init__(self,kind,dtype):self.device=torch.device('cpu');self.kind=kind;self.calls=0;self.dtype=dtype
 def __call__(self,x,attention_mask=None):
  self.calls+=1
  g=torch.Generator().manual_seed(173+self.calls)
  y=torch.randn((*x.shape,17),generator=g).to(self.dtype)
  if self.kind==1:y.zero_() # ties
  if self.kind==2:y[:,:,16]=20 # residual masks
  if self.kind==3:y=y.transpose(1,2).contiguous().transpose(1,2) # noncontiguous strides
  return types.SimpleNamespace(logits=y)
torch.set_num_threads(min(2,torch.get_num_threads()))
n=0
for dtype in (torch.float32,torch.bfloat16):
 for kind in range(4):
  for length,steps in [(8,4),(8,16),(16,8),(16,32)]:
   for temp in (0.,.3):
    a,b=Model(kind,dtype),Model(kind,dtype);p=torch.tensor([[1,2,3]])
    args=dict(attention_mask=torch.ones_like(p),gen_length=length,block_length=4,steps=steps,mask_id=16,temperature=temp)
    torch.manual_seed(197);x=generate_reference(a,p,**args);rng=torch.get_rng_state()
    torch.manual_seed(197);y=generate(b,p,**args)
    assert torch.equal(x,y),(kind,length,steps,temp,dtype,x,y)
    assert torch.equal(rng,torch.get_rng_state()),(kind,temp,dtype,'RNG mismatch')
    assert a.calls==b.calls==steps
    n+=1
print(f'PASS: {n} CPU greedy/stochastic equivalence cases; identical output, RNG and NFE')
