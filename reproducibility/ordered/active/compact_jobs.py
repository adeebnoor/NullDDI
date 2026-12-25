from train import run,D
from pathlib import Path
import numpy as np
import os,sys,json,multiprocessing as mp
def job(row):
    variant,mode,seed,task=row
    out=D/'results'/f'{variant}-{mode}'
    dest=out/f'{seed}_{task}.npz'
    if not dest.exists():
        run(variant,mode,seed,task,4)
        f=dest.with_name(dest.stem+'_compact.npz')
        if not dest.exists():os.link(f,dest)
    if not task.startswith('cold'):return
    s='strict'+task[-1]
    with np.load(D/'cache'/f'{variant}-{mode}'/f'samples{seed}.npz') as k:
        assert np.array_equal(k[task+'train'],k[s+'train'])
        lookup={tuple(row):i for i,row in enumerate(k[task+'test'])}
        idx=[lookup[tuple(r)] for r in k[s+'test']]
        assert np.array_equal(k[task+'test'][idx],k[s+'test'])
    with np.load(dest) as z:
        meta=json.loads(str(z['meta']));meta.update(task=s,reused_fit=task)
        path=out/f'{seed}_{s}.tmp'
        with path.open('wb') as g:
            np.savez(g,meta=json.dumps(meta),Pte=z['Pte'],Rte=z['Rte'],**{s+'test':z[task+'test'][idx]})
            g.flush();os.fsync(g.fileno())
        os.replace(path,path.with_suffix('.npz'))
if __name__=='__main__':
 mode,n=sys.argv[1:3]
 jobs=[('ordered',mode,s,'gboost') for s in range(1,5)] if mode=='ddinter' else []
 jobs += [('ordered',mode,s,t+str(i)) for s in range(5) for i in range(5) for t in ('pair','cold')]
 if mode=='pk':jobs=jobs[::-1]
 with mp.get_context('fork').Pool(int(n),maxtasksperchild=1) as pool:
  for _ in pool.imap_unordered(job,jobs):pass
 print('completed',mode)
