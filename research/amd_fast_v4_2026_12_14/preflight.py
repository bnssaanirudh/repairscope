import json, sys, subprocess, platform
from pathlib import Path
import torch, transformers, accelerate, huggingface_hub
assert torch.version.hip and torch.cuda.is_available(), 'ROCm GPU required; preserve installed PyTorch'
assert torch.cuda.is_bf16_supported(), 'BF16 unavailable'
free,total=torch.cuda.mem_get_info();assert free>=30*2**30, 'Insufficient free VRAM'
for dtype in [torch.bfloat16,torch.float32]:
 x=torch.ones((256,256),device='cuda',dtype=dtype);assert torch.isfinite(x@x).all().item()
print(json.dumps(dict(gpu=torch.cuda.get_device_name(0),hip=torch.version.hip,torch=str(torch.__version__),transformers=transformers.__version__,accelerate=accelerate.__version__,hf=huggingface_hub.__version__,python=platform.python_version(),free_gib=free/2**30,total_gib=total/2**30)))
assert transformers.__version__=='4.56.1', 'Use pinned Transformers; do not replace ROCm torch'
