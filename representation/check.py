#!/usr/bin/env python3
"""Check the NullDDI representation files: parse, query, and (optionally) reason.

    pip install pyoxigraph rdflib owlready2     # owlready2 only for --reason (needs Java)
    python check.py            # parse the ontology and examples, run the queries
    python check.py --reason   # also run HermiT on the ontology plus the example data

Uses bundled, digest-checked SULO and PRO copies.
"""
import hashlib, argparse, glob, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".imports")
IMPORTS = {"sulo.ttl": "https://w3id.org/sulo", "pro.ttl": "https://w3id.org/ontostart/pro/1.0.2"}


EXPECTED = {"sulo.ttl": "433c83980ff2c37f241f8150d5525b84caeed9fa87825ff30341716c93c25a5e",
            "pro.ttl": "88bc87eeb3b9ccbb4bb9cae4915aa9daabe2e9d5f65cfed6ec3454f47c25c2ab"}

def fetch_imports():
    os.makedirs(CACHE, exist_ok=True)
    paths = []
    for name, url in IMPORTS.items():
        p = os.path.join(HERE, "imports", name)
        with open(p, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != EXPECTED[name]:
                raise ValueError(f"Wrong cached import: {name}")
        paths.append(p)
    return paths


def ontology_files():
    return fetch_imports() + [
        f"{HERE}/ontology/pro-output-role.ttl",
        f"{HERE}/ontology/ddi.ttl",
        f"{HERE}/ontology/mappings.ttl",
    ]


def data_files():
    return sorted(glob.glob(f"{HERE}/examples/*.trig")) + [f"{HERE}/patients/patient-graph.trig"]


def run_queries():
    from pyoxigraph import Store, RdfFormat, NamedNode, Literal

    store = Store()
    print("Parsing:")
    for p in ontology_files():
        store.load(path=p, format=RdfFormat.TURTLE)
        print(f"  ok   {os.path.basename(p)}")
    for p in data_files():
        store.load(path=p, format=RdfFormat.TRIG)
        print(f"  ok   {os.path.basename(p)}")
    print(f"  {len(store)} quads\n")

    def short(v):
        if v is None:
            return "-"
        if isinstance(v, NamedNode):
            s = v.value
            return s.split("/np/")[-1] if "/np/" in s else (s.split("/")[-1].split("#")[-1] or s)
        return v.value if isinstance(v, Literal) else str(v)

    failures = 0
    for qf in sorted(glob.glob(f"{HERE}/queries/*.rq")):
        print(f"=== {os.path.basename(qf)} ===")
        t0 = time.time()
        rows = list(store.query(open(qf).read(), use_default_graph_as_union=True))
        print(f"  ({time.time() - t0:.2f}s, {len(rows)} rows)")
        if not rows:
            failures += 1
            print("  NO ROWS - the query matched nothing")
        for sol in rows:
            print("  " + " | ".join(short(v) for v in sol))
        print()
    return failures


def run_reasoner():
    import rdflib
    from owlready2 import World, sync_reasoner_hermit, Nothing, OwlReadyInconsistentOntologyError

    g = rdflib.Graph()
    for p in ontology_files():
        g.parse(p, format="turtle")
    ds = rdflib.Dataset()
    for p in data_files():
        ds.parse(p, format="trig")
    for s_, p_, o_, _ in ds.quads((None, None, None, None)):
        g.add((s_, p_, o_))
    g.remove((None, rdflib.OWL.imports, None))  # the imports are already merged in

    classes = set(g.subjects(rdflib.RDF.type, rdflib.OWL.Class))
    inds = {s_ for s_, _, o_ in g.triples((None, rdflib.RDF.type, None))
            if o_ in classes and not isinstance(s_, rdflib.term.BNode)}
    for i in inds:
        g.add((i, rdflib.RDF.type, rdflib.OWL.NamedIndividual))

    out = os.path.join(CACHE, "merged.owl")
    g.serialize(destination=out, format="xml")
    w = World()
    onto = w.get_ontology("file://" + out).load()
    print(f"Reasoning over {len(list(onto.classes()))} classes and {len(inds)} individuals")
    try:
        with onto:
            sync_reasoner_hermit(w, infer_property_values=False, debug=0)
    except OwlReadyInconsistentOntologyError:
        print("  INCONSISTENT")
        return 1
    unsat = [c.name for c in onto.classes() if Nothing in getattr(c, "equivalent_to", [])]
    print("  consistent; unsatisfiable classes:", unsat or "none")
    return 1 if unsat else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", action="store_true", help="also run the HermiT reasoner")
    a = ap.parse_args()
    rc = run_queries()
    if a.reason:
        rc += run_reasoner()
    sys.exit(1 if rc else 0)
