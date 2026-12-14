"""CPU control-flow test; does not execute a model or measure GPU speed."""
import tempfile
from pathlib import Path
import r32
calls=[];done=set();loads=[]
class Engine:
 def __init__(self,proto,qwen):loads.append((proto,qwen));self.qwen=qwen
r32.AMDEngine=Engine
r32.load_data=lambda: {'llada_protocol':{'model':'mock'}}
r32.needs_work=lambda stage,*args: stage not in done
def fake(stage,root,cfg,minutes,engine):
 calls.append((stage,minutes,id(engine)));done.add(stage)
r32.run=fake
with tempfile.TemporaryDirectory() as td:
 root=Path(td);limits={'published':55,'factorial':15,'repeat':5,'seeds':45}
 r32.run_family('amd_selected',root,{},125,limits)
 assert len(loads)==1 and [x[0] for x in calls]==['published','factorial','repeat','seeds']
 assert len(set(x[2] for x in calls))==1 and 0<calls[0][1]<=55 and calls[-1][1]>45
 r32.run_family('amd_selected',root,{},125,limits)
 assert len(loads)==1 and len(calls)==4
print('PASS: one shared model, published/factorial/repeat/seed order, unused-time transfer, complete-family skip')
