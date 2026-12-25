from pathlib import Path
import numpy as np, json
root=Path(__file__).resolve().parent
def validate(p,q):
    with np.load(p) as a,np.load(q) as b:
        assert set(a.files)==set(b.files)
        diff={k:float(np.max(np.abs(a[k]-b[k]))) for k in a.files if k!='meta'}
        discrep={k:int(((a[k]>=np.quantile(a['Pte'],0.10))!=(b[k]>=np.quantile(b['Pte'],0.10))).sum()) for k in a.files if k!='meta'}
        return dict(n=sum(len(a[k]) for k in diff),max_error=max(diff.values()),label_changes=sum(discrep.values()),iterations=[json.loads(str(x['meta']))['iter'] for x in (a,b)])
if __name__=='__main__':
 for path in (root/'results').glob('*/*_*.npz'):
    if path.stem.endswith(('_fast','_255','_compact')):
        ref=path.with_name(path.stem.rsplit('_',1)[0]+'.npz')
        if ref.exists():print(path.name,path.parent.name,validate(path,ref))
