"""Validate both ordered preparations and the holdout restrictions."""
from pathlib import Path
import json,numpy as np,hashlib
root=Path(__file__).resolve().parent
result={}
def pairs(a):return set(map(tuple,a))
def drugs(a):return set(a.ravel())
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
for mode in ('pk','ddinter'):
    tag='ordered-'+mode; src,check=[root/p/tag for p in ['cache','check']]
    assert json.loads((src/'ready').read_text())==json.loads((check/'ready').read_text())
    log=result[mode]={'samples':[]}
    with np.load(src/'features.npz') as a,np.load(check/'features.npz') as b:
        assert set(a.files)==set(b.files)=={'M','S'}
        assert all(np.array_equal(a[k],b[k]) for k in a.files)
        log['features']={k:sha(a[k]) for k in a.files}
    for seed in range(5):
        basename='checks%d.json'%seed
        assert (src/basename).read_bytes()==(check/basename).read_bytes()
        fname='samples%d.npz'%seed
        with np.load(src/fname) as a,np.load(check/fname) as b:
            assert set(a.files)==set(b.files)
            x=dict(a)
            assert all(np.array_equal(v,b[k]) for k,v in x.items())
        p={k:pairs(v) for k,v in x.items()}
        assert all(len(p[k])==len(x[k]) for k in x)
        assert all(not np.any(v[:,0]==v[:,1]) for v in x.values())
        assert p['doc2']<p['doc'] and len(p['doc2'])==71 and len(p['doc'])==396
        assert len(p['matched'])==len(p['degree'])==1980
        assert drugs(x['matched'])<=drugs(x['doc'])
        assert p['Ptr'].isdisjoint(p['Rtr'])
        for k in ['Pte','Rte','degree','matched','doc','listed','cond']:
            assert (p['Ptr']|p['Rtr']).isdisjoint(p[k])
        assert p['Pte'].isdisjoint(p['Rte']|p['degree']|p['matched']|p['doc'])
        for i in range(5):
            a,b,c=[s+str(i) for s in ['pair','cold','strict']]
            for k in (a,b,c):
                assert p[k+'train'].isdisjoint(p[k+'test'])
            assert np.array_equal(x[b+'train'],x[c+'train'])
            assert p[c+'test']<=p[b+'test']
            for k in [a,b]:assert (p[k+'train']|p[k+'test'])==p['doc']
            used=drugs(x[b+'train'])
            assert drugs(x[c+'test']).isdisjoint(used)
            assert all(not set(pair)<=used for pair in p[b+'test'])
        groups=[p['pair%dtest'%i] for i in range(5)]
        assert set.union(*groups)==p['doc'] and sum(map(len,groups))==396
        log['samples'].append(dict(seed=seed,sets=len(x),sample_manifest_sha256=hashlib.sha256((src/basename).read_bytes()).hexdigest(),test_control_overlap={k:len(p[k]&p['Rte']) for k in ['degree','matched']},train_positives=len(p['Ptr']),test_positives=len(p['Pte'])))
    log['documented_status']=json.loads((check/'status.json').read_text())['by_status']
assert result['pk']['features']==result['ddinter']['features']
dest=root/'summaries';dest.mkdir(exist_ok=True)
(dest/'splits.json').write_text(json.dumps(result,indent=2))
print('Both preparations match. Arrays compared',sum(r['sets'] for v in result.values() for r in v['samples']))
