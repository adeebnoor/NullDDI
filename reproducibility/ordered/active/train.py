"""One fit per atomic output. All predictions are anonymized and kept local."""
from pathlib import Path
import time, os, sys, warnings, json, hashlib, resource
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
D=Path(__file__).resolve().parent
def run(variant,mode,seed,task,bins=2):
    st=time.time()
    seed=int(seed);bins=int(bins)
    tag=variant+'-'+mode
    src=D/'cache'/tag
    assert (src/'ready').exists()
    out=D/'results'/tag
    out.mkdir(parents=True,exist_ok=True)
    name=f'{seed}_{task}'+('_255' if bins==255 else '')
    if bins in (3,4):
        import fastbinary
        fastbinary.enable()
        name+=('_fast' if bins==3 else '_compact')
    dest=out/(name+'.npz')
    if dest.exists():return
    with np.load(src/'features.npz') as z:M=z['M'];S=z['S']
    with np.load(src/f'samples{seed}.npz') as z: K=dict(z)
    def data(ids):
        if task=='ssp_mlp':
            u,v=S[ids[:,0]],S[ids[:,1]]
            return np.concatenate([u+v,np.abs(u-v)],axis=1)
        u,v=M[ids[:,0]],M[ids[:,1]]
        return np.concatenate([u|v,u&v],axis=1)
    train=np.concatenate([K['Ptr'],K['Rtr']])
    y=np.r_[np.ones(len(K['Ptr'])),np.zeros(len(K['Rtr']))]
    extra={}
    if task=='logreg':m=LogisticRegression(C=.5,max_iter=2000)
    elif task=='ssp_mlp':m=MLPClassifier(hidden_layer_sizes=(256,64),max_iter=60,early_stopping=True,random_state=seed)
    else:
        if bins==4:
            from compact import BinaryBoost
            m=BinaryBoost(max_iter=300,random_state=seed,max_bins=2)
        else:m=HistGradientBoostingClassifier(max_iter=300,random_state=seed,max_bins=2 if bins==3 else bins)
        if task!='gboost':
            k=K[task+'train']
            extra={'sample_weight':np.r_[np.ones(len(y)),np.full(len(k),5.)]}
            train=np.concatenate([train,k]); y=np.r_[y,np.zeros(len(k))]
    A=data(train)
    if task!='ssp_mlp':assert A.dtype==np.uint8 and A.max()==1
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        m.fit(A,y,**extra)
    del A
    results={}
    def score(k):
        a=K[k]
        return m.predict_proba(data(a))[:,1] if len(a) else np.array([])
    keys=['Pte','Rte']
    if task in ['logreg','ssp_mlp','gboost']:keys+=['matched','degree','doc','doc2','listed','cond']
    else:keys+=[task+'test']
    if task=='gboost':keys.extend(k for k in K if k.endswith('test'))
    for k in keys:
        results[k]=score(k)
        assert len(results[k])==len(K[k]) and np.isfinite(results[k]).all()
    meta=dict(variant=variant,mode=mode,seed=seed,task=task,bins=bins if hasattr(m,'max_bins') else None,iter=int(np.asarray(m.n_iter_).ravel()[0]),warnings=[str(w.message) for w in ws],runtime=round(time.time()-st,2),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    tmp=out/(name+'.tmp')
    with tmp.open('wb') as f:
        np.savez(f,meta=json.dumps(meta),**results)
        f.flush();os.fsync(f.fileno())
    os.replace(tmp,dest)
    print(time.strftime('%T'),json.dumps(meta),flush=True)
if __name__=='__main__':run(*sys.argv[1:])
