"""Check stored predictor results without fitting. Does not reconstruct per-item predictions."""
from pathlib import Path
from statistics import mean,pstdev
import json,sys
def check(p):
 d=json.loads(p.read_text())
 metrics=0;folds=0
 for model,rows in d['per_seed'].items():
  s=d['summary_mean_sd_over_seeds'][model]
  assert sorted(r['seed'] for r in rows)==list(range(5))
  for k in rows[0]:
   if k=='seed':continue
   v=[r[k] for r in rows if r[k] is not None]
   if not v:assert s[k] is None;continue
   assert abs(mean(v)-s[k][0])<5.01e-5 and abs(pstdev(v)-s[k][1])<5.01e-5,(k,model)
   metrics+=1
  assert s['seeds_documented_above_drug_matched']==sum(r['fpr_documented']>r['fpr_drug_matched'] for r in rows)
 effects={}
 for key,rows in d['remedy_rows'].items():
  assert sorted((r['seed'],r['fold']) for r in rows)==[(s,i) for s in range(5) for i in range(5)]
  folds+=len(rows);s=d['remedy'][key]
  avg=[]
  for arm in ['without','with']:
   v=[]
   for seed in range(5):
    part=[r for r in rows if r['seed']==seed]
    v.append(sum(r['n_test_docs']*r['fpr_documented_'+arm] for r in part)/sum(r['n_test_docs'] for r in part))
   x=s['pooled_fpr_documented_'+arm]
   assert abs(mean(v)-x[0])<5.01e-5 and abs(pstdev(v)-x[1])<5.01e-5
   avg.append(mean(v))
  effects[key]=round(1-avg[1]/avg[0],4)
  assert abs(effects[key]-s['relative_reduction'])<1.01e-4
 return dict(metrics_checked=metrics,folds_checked=folds,relative_reduction=effects,documented_higher_than_drug_matched={m:t['seeds_documented_above_drug_matched'] for m,t in d['summary_mean_sd_over_seeds'].items()})
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Run without -O')
 files=list(map(Path,sys.argv[1:])) or sorted((Path(__file__).parent/'reference').glob('predictors*.json'))
 print(json.dumps({p.name:check(p) for p in files},indent=2))
