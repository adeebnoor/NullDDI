"""One-at-a-time checks of the S15 query outputs, all performed in memory."""
from pathlib import Path
from pyoxigraph import Store,RdfFormat
import json
D=Path(__file__).resolve().parent
files=[*D.glob('imports/*.ttl'),*D.glob('ontology/*.ttl'),*D.glob('examples/*.trig'),*D.glob('patients/*.trig')]
queries=[q.read_text(encoding='utf8') for q in sorted(D.glob('queries/*.rq'))]
assert len(queries)==2 and len(files)==9
def run(name,old=None,new=None,drop_annotation=False):
    store=Store(); substitutions=0
    for f in files:
        text=f.read_text(encoding='utf8')
        if old:
            substitutions+=text.count(old)
            text=text.replace(old,new)
        if drop_annotation and '00841' in f.name:text=text.split('# Nanopublication 2:')[0]
        store.load(input=text,format=RdfFormat.TURTLE if f.suffix=='.ttl' else RdfFormat.TRIG)
    if old:assert substitutions==1
    results=[]
    for query in queries:
        rows=list(store.query(query,use_default_graph_as_union=True))
        people=sorted(r['patient'].value.rsplit('/',1)[-1] for r in rows)
        assert len(set(people))==len(people)
        results.append(people)
    return {'test':name,'retrieved':results[0],'differences':results[1]}
all3=['patient1','patient2','patient3']
checks=[run('reference'),run('same dose count','p1RifampinNumberOfDoses a ddi:NumberOfDoses ; sulo:hasValue 28 .','p1RifampinNumberOfDoses a ddi:NumberOfDoses ; sulo:hasValue 1 .'),
        run('same route','p2TiotropiumRoute a ddi:InhalationRoute','p2TiotropiumRoute a ddi:IntravenousRoute'),
        run('single analyte part','sub:alectinibInPlasma , sub:m4InPlasma ;','sub:alectinibInPlasma ;'),
        run('withhold direction annotation',drop_annotation=True)]
for r,removed in zip(checks,[None,1,2,3,2]):
    expected=[p for p in all3 if p!='patient'+str(removed)]
    assert r['differences']==expected,r
    assert r['retrieved']==(expected if r==checks[-1] else all3),r
print(json.dumps(checks,indent=2))
