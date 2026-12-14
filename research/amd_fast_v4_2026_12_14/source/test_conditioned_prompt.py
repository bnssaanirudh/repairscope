"""Regression tests for the formerly ignored conditioned Qwen prompt."""
from types import SimpleNamespace
from r29_gpu import Engine
import r32
class Tokenizer:
 def apply_chat_template(self,messages,**kwargs):return messages[0]['content']
 def __call__(self,text,**kwargs):return SimpleNamespace(to=lambda dev:text)
e=Engine.__new__(Engine);e.qwen=True;e.tok=Tokenizer();e.proto={'prompt':' ORIGINAL'}
assert e.input({'question':'Q'})=='Q ORIGINAL'
assert e.input({'question':'Q','_prompt':'Q DRAFT VERIFY'})=='Q DRAFT VERIFY'
# Exercise all adapted control arms, with distinct prompt text and accounting.
c={'question':'Q','dataset':'gsm8k'};have={};calls=[]
def fake(e,c,b,s,split=None,sample=False):
 calls.append((c.get('_prompt'),b,s,split,sample));r=dict(text='draft',raw_token_ids=[1],visible_ids=[1],mask_count=0,stop_reason='eos',new_tokens=1,budget=b,wall_seconds=1.,forward_calls=1,forward_input_positions=2,peak_vram_gib=1.)
 return (dict(r,budget=split),r) if split else r
r32.old.cache_decode=fake
r32.old.vote=lambda draws,limit:dict(draws[0],budget=limit)
r32.qgroup(e,c,11,have,lambda a,r:have.__setitem__(a,r))
assert set(have)==set(r32.QARMS)
for a in ['finalize','verify_single','verify_two']:
 assert have[a]['conditioned_prompt_sha'] and have[a]['allocated_pipeline_tokens']==512
assert len(set(have[a]['conditioned_prompt_sha'] for a in ['finalize','verify_single','verify_two']))==3
print('PASS: modified prompts reach tokenizer; 12 Qwen arms and budget accounting')
