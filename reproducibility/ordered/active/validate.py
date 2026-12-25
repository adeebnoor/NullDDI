"""Check numerical equivalence on registered comparison fits and report convergence sensitivity."""
from pathlib import Path
import csv,sys,json,statistics
import numpy as np
from equal import validate
from sklearn.metrics import roc_auc_score
root=Path(__file__).resolve().parent
summ=root/'summaries'; comps=[];limits=[]
for mode in ['pk','ddinter']:
    d=root/'results'/('ordered-'+mode)
    for task in ['gboost','strict0']:
        ref=d/f'0_{task}_255.npz'
        for suffix in (['','_compact'] if mode=='ddinter' and task=='gboost' else ['']):
            f=d/f'0_{task}{suffix}.npz'
            if not ref.exists() and '--pending' in sys.argv:continue
            x=validate(f,ref)
            with np.load(f) as ff:
                md=json.loads(str(ff['meta']))
            row=dict(mode=mode,task=task,seed=0,implementation=('stock-2' if md['bins']==2 else 'binary-compact'),reference='stock-255',**x)
            print(row,flush=True)
            assert not x['label_changes'] and x['max_error']<1e-10
            comps.append(row)
if '--pending' in sys.argv:sys.exit()
(summ/'numerical_checks.json').write_text(json.dumps(comps,indent=1))
for i in range(5):
    for cap,folder in [(60,'results'),(120,'sensitivity120')]:
        f=root/folder/'ordered-ddinter'/f'{i}_ssp_mlp.npz'
        with np.load(f) as a:
            md=json.loads(str(a['meta']))
            assert md['seed']==i and md['task']=='ssp_mlp'
            t=np.quantile(a['Pte'],.1)
            rates={k:float(np.mean(a[k]>=t)) for k in ['Pte','Rte','doc','matched']}
            limits.append(dict(seed=i,cap=cap,iterations=md['iter'],warning=' '.join(md['warnings']),**rates,delta_pp=(rates['doc']-rates['matched'])*100,random_auc=roc_auc_score(np.r_[np.ones(len(a['Pte'])),np.zeros(len(a['Rte']))],np.r_[a['Pte'],a['Rte']])))
with (summ/'mlp_sensitivity.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(limits[0]))
    w.writeheader();w.writerows(limits)
for cap in (60,120):
    rows=[r for r in limits if r['cap']==cap]
    print('iterations',cap,[r['iterations'] for r in rows],sum(bool(r['warning']) for r in rows),sum(r['delta_pp']>0 for r in rows),[round(statistics.mean(r[k] for r in rows),5) for k in ['doc','matched','delta_pp','random_auc']])
rows=[]
for seed in range(5):
    f=f'ordered-ddinter/{seed}_ssp_mlp.npz'
    rows.append(dict(seed=seed,**validate(root/'results'/f,root/'sensitivity120'/f)))
(summ/'mlp_scores.json').write_text(json.dumps(rows,indent=1))
