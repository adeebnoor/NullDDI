"""Recompute the published step 23 metrics from saved scores. No model fitting."""
from collections import defaultdict
from pathlib import Path
import json,sys,csv,hashlib
import numpy as np
from sklearn.metrics import roc_auc_score
D=Path(__file__).resolve().parent
def evaluate(mode,variant='ordered',partial=False):
    tag=variant+'-'+mode
    src=D/'cache'/tag
    dst=D/'summaries'/tag;dst.mkdir(exist_ok=True,parents=True)
    rd=D/'results'/tag
    cols=json.loads((src/'ready').read_text())
    res=defaultdict(list);remedy=defaultdict(list);flips=defaultdict(list)
    checks=[];details=[];sen=[];calls=[]
    status=json.loads((D/'check'/tag/'status.json').read_text())
    direction=np.array(status['directional'])
    for seed in range(5):
        k=json.loads((src/f'checks{seed}.json').read_text())
        assert k['doc']['ordered']==status['pair_order']
        def load(name):
            with np.load(rd/f'{seed}_{name}.npz') as z:
                md=json.loads(str(z['meta']));assert (md['mode'],md['seed'],md['task'],md['variant'])==(mode,seed,name,variant)
                details.append(md);a={key:z[key] for key in z.files if key!='meta'}
                assert all(k[key]['n']==len(v) and np.isfinite(v).all() and v.min()>=0 and v.max()<=1 for key,v in a.items())
                return a
        for name in ['logreg','gboost','ssp_mlp']:
            z=load(name)
            p=z['Pte'];thr=np.quantile(p,.10)
            flag=lambda a:(a>=thr)
            rate=lambda a:float(flag(a).mean())
            auc=lambda a:float(roc_auc_score(np.r_[np.ones(len(p)),np.zeros(len(a))],np.r_[p,a]))
            if name=='gboost':b=z;bthr=thr
            row=dict(seed=seed)
            for key,lab in [('Rte','random'),('matched','drug_matched'),('degree','degree_weighted'),('doc','documented'),('doc2','documented_N2'),('listed','documented_but_listed'),('cond','conditional')]:
                row['fpr_'+lab]=rate(z[key])
                if key not in ['listed','cond']:row['auc_'+lab]=auc(z[key])
            row['documented_minus_drug_matched']=row['fpr_documented']-row['fpr_drug_matched']
            res[name].append(row);flips[name].append(flag(z['doc']).astype(int))
            sen.append(dict(design=mode,seed=seed,model=name,n_directional=int(direction.sum()),n_undirected=int((~direction).sum()),doc_directional=rate(z['doc'][direction]),undirected=rate(z['doc'][~direction]),all_doc=rate(z['doc']),matched=rate(z['matched']),random=rate(z['Rte']),threshold=float(thr),positive_sensitivity=rate(p)))
        if partial:continue
        for sp in ['pair','cold','strict']:
            for fold in range(5):
                name=sp+str(fold);z=load(name)
                key=name+'test';t=np.quantile(z['Pte'],.10)
                record=dict(seed=seed,fold=fold,n_train_docs=k[name+'train']['n'],n_test_docs=k[key]['n'])
                for suffix,a,threshold in [('without',b,bthr),('with',z,t)]:
                    record['fpr_documented_'+suffix]=float((a[key]>=threshold).mean())
                    record['fpr_random_'+suffix]=float((a['Rte']>=threshold).mean())
                    record['auc_random_'+suffix]=float(roc_auc_score(np.r_[np.ones(len(a['Pte'])),np.zeros(len(a['Rte']))],np.r_[a['Pte'],a['Rte']]))
                remedy[sp].append(record)
    src23=(D/'code/23_predictors_v1_2.py').read_text()
    # Use the original pooling code verbatim and check with an independent aggregator.
    import textwrap
    s=textwrap.dedent(src23[src23.index('    def agg(rows'):src23.index('    inputs = {k: getattr(a')])
    env=dict(np=np,res=res,flips=flips,remedy=remedy)
    exec(compile(s,'summary23','exec'),env)
    result=dict(script='23_predictors_v1_2.py',version='1.2.0-ordered-review',sizes=cols['sizes'],input_sha256=cols['inputs'],summary_mean_sd_over_seeds=env['summ'],remedy=env['rem'],per_seed=res,remedy_rows=remedy)
    if not partial:
        assert len(details)==90 and sum(map(len,remedy.values()))==75
        for sp,rows in remedy.items():
            for i in range(5):
                subset=[r for r in rows if r['seed']==i]
                n=sum(r['n_test_docs'] for r in subset)
                values=[sum(round(r['n_test_docs']*r['fpr_documented_'+field]) for r in subset) for field in ['without','with']]
                if sp=='pair':
                    assert n==396 and values[0]==round(res['gboost'][i]['fpr_documented']*396)
                calls.append(dict(design=mode,split=sp,seed=i,test_appearances=n,baseline_calls=values[0],refit_calls=values[1],baseline_rate=values[0]/n,refit_rate=values[1]/n,delta_pp=100*(values[1]-values[0])/n))
        (dst/'results.json').write_text(json.dumps(result,indent=1))
        (dst/'fit_details.json').write_text(json.dumps(details,indent=1))
        for file,rows in [('seed_calls',calls),('direction_sensitivity',sen)]:
            with open(dst/(file+'.csv'),'w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for name,x in res.items():
        print(mode,name,[round(100*np.mean([s[a] for s in x]),3) for a in ['fpr_random','fpr_drug_matched','fpr_documented']],sum(s['documented_minus_drug_matched']>0 for s in x),'seeds')
        y=[r for r in sen if r['model']==name];print('restricted to directional pairs',round(100*np.mean([r['doc_directional'] for r in y]),2),sum(r['doc_directional']>r['matched'] for r in y))
    for sp,r in env['rem'].items():
        print(mode,sp,r['pooled_fpr_documented_without'][0],r['pooled_fpr_documented_with'][0],r['relative_reduction'],sum(t['delta_pp']<0 for t in calls if t['split']==sp))
    return result
if __name__=='__main__':
 for mode in ['pk','ddinter']:evaluate(mode)
