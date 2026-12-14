"""Conservative persisted wall-clock lease; restart never resets the original deadline."""
import json, os, time
from pathlib import Path

def atomic_json(path, value):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w') as f:
        json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    tmp.replace(path)

def lease(out, minutes, now=None):
    now=time.time() if now is None else now
    path=Path(out)/'allocation.json'
    if path.exists():
        old=json.loads(path.read_text())
        if old['minutes']!=minutes:raise ValueError('Allocation already frozen; do not change --minutes on resume')
        if not (old['started_epoch']<=now and old['deadline_epoch']==old['started_epoch']+minutes*60):raise ValueError('Invalid allocation or clock rollback; refuse launch')
        return max(0.,old['deadline_epoch']-now)
    atomic_json(path,{'minutes':minutes,'started_epoch':now,'deadline_epoch':now+minutes*60})
    return minutes*60
