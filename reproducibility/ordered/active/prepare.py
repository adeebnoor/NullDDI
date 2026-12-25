"""Materialize the fixed samples from step 23 up to, but excluding, model fits."""
from pathlib import Path
import os,json,sys,hashlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
release,kit,ddinter,variant,mode=sys.argv[1:]
kit=Path(kit).resolve()
code=base/'code' if variant=='ordered' else kit/'code'
src=code/'23_predictors_v1_2.py'
raw=kit/'data/raw'
sys.argv=[str(src),'--tables',str(raw/'fda_ddi_tables'),'--rxnorm',str(raw/'rxnorm'),'--condition',str(kit/'data/interim/v1_2/condition/nullddi_nulls_condition_llm.jsonl'),'--ddinter',ddinter,'--wikidata',str(raw/'wikidata/wikidata_rxnorm_smiles_atc_20261120.json'),'--pairs',str(Path(release)/'nullddi_pairs.csv'),'--ssp','--positives',mode,'--remedy-split','pair,cold,strict','--seeds','5','--out',os.devnull]
text=src.read_text()
prefix=text[:text.index('        Xtr = X(Ptr + Rtr)')]
save="""
        if seed==0:
            expected=json.loads((kit/'reference'/('predictors_pk.json' if mode=='pk' else 'predictors_ddinter_SI.json')).read_text())
            assert sizes==expected['sizes']
            inputs={k:getattr(a,k) for k in ('rxnorm','ddinter','wikidata','pairs','condition')}
            inputs['tables']=mine.tables
            assert {k:sha256(v) for k,v in inputs.items()}==expected['input_sha256']
            assert g['di']==di
            q=dict(by_status=dict(Counter(g['nd_status'][pair] for pair in N_doc)),
                   directional=[not g['nd_status'][pair].startswith('N0') for pair in N_doc],
                   pair_order=hashlib.sha256(json.dumps(N_doc).encode()).hexdigest())
            (target/'status.json').write_text(json.dumps(q,indent=1))
            np.savez(target/'features.npz',M=g['M'],S=S)
        sets=dict(Ptr=Ptr,Pte=Pte,Rtr=Rtr,Rte=Rte,matched=R_drug,degree=R_deg,doc=N_doc,doc2=N_doc2,listed=N_listed,cond=N_cond)
        assert not (set(Ptr) & set(Pte) or set(Rtr) & set(Rte) or (set(Ptr)|set(Pte)|set(Rtr)|set(Rte)) & nd_all)
        for split in splits:
            fs=pair_folds(docs,500+seed) if split=='pair' else drug_folds(docs,500+seed,strict=(split=='strict'))
            for fold,(train,test) in enumerate(fs):
                assert set(train).isdisjoint(test)
                if split=='strict': assert {i for pair in train for i in pair}.isdisjoint({i for pair in test for i in pair})
                sets[f'{split}{fold}train']=train
                sets[f'{split}{fold}test']=test
        arrays={k:np.array([(di[p],di[v]) for p,v in pairs],dtype=np.int32) for k,pairs in sets.items()}
        np.savez(target/f'samples{seed}.npz',**arrays)
        digests={k:dict(n=len(pairs),ordered=hashlib.sha256(json.dumps(pairs).encode()).hexdigest(),members=hashlib.sha256(json.dumps(sorted(pairs)).encode()).hexdigest()) for k,pairs in sets.items()}
        (target/f'checks{seed}.json').write_text(json.dumps(digests,indent=1))
        assert np.array_equal(g['M'][arrays['Ptr'][:,0]]|g['M'][arrays['Ptr'][:,1]], X(Ptr)[:,:g['M'].shape[1]])
    (target/'ready').write_text(json.dumps(dict(mode=mode,variant=variant,inputs=expected['input_sha256'],sizes=sizes)))
main()
"""
target=base/os.environ.get('SAMPLE_CACHE','cache')/f'{variant}-{mode}'
target.mkdir(exist_ok=True,parents=True)
exec(compile(prefix+save,str(src),'exec'),dict(__file__=str(src),__name__='prep',target=target,kit=kit,variant=variant,mode=mode))
