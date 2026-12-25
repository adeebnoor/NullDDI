"""Reuse a single fitted model for two test subsets with identical fitting rows."""
from pathlib import Path
import os,json,numpy as np
from train import D,run
def fitfold(variant,mode,seed,task,bins):
    assert task.startswith(('pair','cold'))
    a=variant+'-'+mode; out=D/'results'/a
    run(variant,mode,seed,task,bins)
    if task.startswith('pair'):return
    s='strict'+task[-1]
    with np.load(D/'cache'/a/f'samples{seed}.npz') as k:
        assert np.array_equal(k[task+'train'],k[s+'train'])
        get={tuple(row):i for i,row in enumerate(k[task+'test'])}
        idx=[get[tuple(r)] for r in k[s+'test']]
        assert np.array_equal(k[task+'test'][idx],k[s+'test'])
    f=out/f'{seed}_{task}.npz'
    with np.load(f) as z:
        meta=json.loads(str(z['meta']));meta.update(task=s,reused_fit=task)
        path=out/f'{seed}_{s}.tmp'
        with path.open('wb') as g:
            np.savez(g,meta=json.dumps(meta),Pte=z['Pte'],Rte=z['Rte'],**{s+'test':z[task+'test'][idx]})
            g.flush();os.fsync(g.fileno())
        os.replace(path,path.with_suffix('.npz'))
