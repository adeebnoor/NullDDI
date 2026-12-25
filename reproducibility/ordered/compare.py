"""Reaggregate both series and contrast the archived vs ordered designs in full precision."""
from pathlib import Path
import json,csv,statistics as st,sys
from reaggregate import check
R=Path(__file__).resolve().parent
def compare(summ):
    out=[];audit={}
    for design,archive in [('pk','pk'),('ddinter','ddinter_SI')]:
        p=R/'archive'/('predictors_'+archive+'.json')
        q=summ/('ordered-'+design)/'results.json'
        old,new=[json.loads(f.read_text()) for f in (p,q)]
        for attr in ['input_sha256','sizes']:assert old[attr]==new[attr]
        audit[design]={'archived':check(p),'ordered':check(q)}
        def record(kind,name,a,b,unit='rate'):
            out.append(dict(design=design,comparison=kind,metric=name,unit=unit,archived=a,ordered=b,difference=b-a))
        for m,rr in new['per_seed'].items():
            assert len(rr)==5
            for key in rr[0]:
                if key=='seed':continue
                for fun in (st.mean,st.pstdev):
                    record(m,key+'_'+fun.__name__,*(fun(r[key] for r in source['per_seed'][m]) for source in [old,new]))
            for key in ['documented_pairs_unstable_across_seeds','documented_pairs_flagged_in_all_seeds','seeds_documented_above_drug_matched']:
                record(m,key,*(a['summary_mean_sd_over_seeds'][m][key] for a in (old,new)),unit='count' if key.startswith('seeds') else 'rate')
            print(design,m,[round(v['ordered']*100,2) for v in out if v['comparison']==m and v['design']==design and v['metric'] in ('fpr_documented_mean','fpr_drug_matched_mean','fpr_random_mean','documented_minus_drug_matched_mean')])
        for split in ['pair','cold','strict']:
            def pool(d):
                r=d['remedy_rows'][split]
                v=[]
                for arm in ['without','with']:
                    x=[]
                    for i in range(5):
                        sel=[a for a in r if a['seed']==i]
                        den=sum(t['n_test_docs'] for t in sel)
                        x.append(sum(round(t['n_test_docs']*t['fpr_documented_'+arm]) for t in sel)/den)
                    v.append(x)
                return [st.mean(z) for z in v]+[st.mean(v[1])/st.mean(v[0])-1,sum(a>b for a,b in zip(*v))]
            a,b=pool(old),pool(new)
            for slot,k in enumerate(['baseline','weighted','relative_change','seeds_decreased']):record(split,k,a[slot],b[slot],'count' if slot==3 else 'rate')
            print(design,split,*[[round(i*100,3) for i in v[:3]]+[v[-1]] for v in (a,b)])
    with (summ/'archived_vs_ordered.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader();w.writerows(out)
    (summ/'recomputed.json').write_text(json.dumps(audit,indent=2))
if __name__=='__main__':compare(Path(sys.argv[1]) if len(sys.argv)>1 else R/'expected')
