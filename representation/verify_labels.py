"""Validate DailyMed section provenance. Uses local SPL XML files when supplied.
Otherwise retrieve the public SPL packages. Never substitutes a newer version.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
import csv,json,re,hashlib,sys,urllib.request,zipfile,io,time,os
here=Path(__file__).resolve().parent
cache=Path(sys.argv[1]) if len(sys.argv)>1 else here/'.spl'
cache.mkdir(parents=True,exist_ok=True)
TIO='910fae46-5eaf-427f-b137-e4e775b065c7'
ARC='39aadc39-0f4f-44f7-88de-83a0ea2ac332'
NS='{urn:hl7-org:v3}'
MANIFEST=[]
def check(ok,why):
    if not ok: raise ValueError(why)
def norm(t):return ' '.join(t.split())
def text(x):return norm(''.join(x.itertext()))
def label(k,v,purpose):
    url='https://dailymed.nlm.nih.gov/dailymed/downloadzipfile.cfm?setId='+k
    if k==ARC:url='https://dailymed.nlm.nih.gov/dailymed/getArchivalFile.cfm?archive_id=877949'
    p=cache/(k+'-v'+v+'.xml')
    if not p.exists():
        time.sleep(.45)
        with urllib.request.urlopen(url,timeout=60) as r:
            with zipfile.ZipFile(io.BytesIO(r.read())) as z:
                f,=[n for n in z.namelist() if n.lower().endswith('.xml')]
                data=z.read(f)
    else:data=p.read_bytes()
    root=ET.fromstring(data)
    check(root.find(NS+'setId').get('root')==k and root.find(NS+'versionNumber').get('value')==v,
          f'Expected {k} version {v}. Fetch that archival release into {p}.')
    if not p.exists():p.write_bytes(data)
    MANIFEST.append({'set_id':k,'version':v,'document_id':root.find(NS+'id').get('root'),
        'effective_time':root.find(NS+'effectiveTime').get('value'),'purpose':purpose,'xml_sha256':hashlib.sha256(data).hexdigest(),'url':url})
    return root
def verify():
    matches=[]
    for p in sorted((here/'examples').glob('*.trig')):
        src=p.read_text(encoding='utf8')
        blocks=re.findall(r'(?ms)^\w+:provenance \{(.*?)^\}',src)
        for b in blocks:
            m=re.search(r'dct:identifier "([^"]+)"\s*;\s*pav:version "(\d+)"',b)
            if not m:continue
            k,v=m.groups()
            section=re.search(r'dct:title "(\d+\.\d+)',b)[1]
            sentence=re.search(r'sulo:hasValue "([^"]+)"',b)[1]
            check(k in re.search(r'dct:source <([^>]+)>',b)[1],'Source URL mismatch')
            if p.name.startswith('NDDI-00841'):check((k,v)==(TIO,'3832'),'Mixed label source')
            root=label(k,v,p.name[:10]+' '+section)
            sections=[e for e in root.iter(NS+'section') if e.find(NS+'title') is not None and text(e.find(NS+'title')).startswith(section+' ')]
            check(any(norm(sentence) in text(e) for e in sections),f'Excerpt missing in {k}, section {section}')
            matches.append([p.name[:10],section,k,v])
    check(len(matches)==4 and {tuple(r[:2]) for r in matches}=={('NDDI-00841','7.3'),('NDDI-00841','12.3'),('NDDI-01016','12.3'),('NDDI-01022','12.3')},'Check source coverage')
    ids=json.loads((here/'rivastigmine_versions.json').read_text(encoding='utf8'))
    check(len(ids)==51,'Expected 51 sets')
    direct=[];forms=set()
    for k,v in sorted(ids.items()):
        r=label(k,v,'NDDI-00214')
        sentences={s.strip() for e in [r] for s in re.split(r'(?<=\.) +',text(e)) if 'fluoxetine' in s.lower()}
        sym=[s for s in sentences if 'interaction was observed between rivastigmine' in s]
        check(sym,'Symmetric evidence missing for '+k)
        forms.update(sym)
        for t in sentences:
            if t not in sym:
                check('metabolism of rivastigmine is not significantly affected by concurrent administration' in t,'Inspect additional wording for '+k)
                direct.append(k)
    check(len(forms)==3 and direct==['719ef928-c061-49d3-83d3-6e7482462679','fead084a-a376-4d57-bdf0-aa7ed3655505'],'Review new evidence')
    return dict(matched_graph_excerpts=matches,rivastigmine_sets=len(ids),symmetric_forms=len(forms),
                explicit_fluoxetine_to_rivastigmine_metabolism=direct,source_records=MANIFEST)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
