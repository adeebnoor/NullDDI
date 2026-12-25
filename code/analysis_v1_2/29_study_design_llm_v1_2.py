"""NullDDI step 29 v1.2 (issue #2 follow-up): two study-design fields per evidence sentence.

Raised by the first pharmacist review (26 Nov 2026):
  (a) symmetric phrasing ("no interaction between A and B") does not say which drug was measured;
  (b) in some studies the perpetrator was given together with another added drug (e.g. docetaxel,
      cisplatin and fluorouracil; naproxen plus lansoprazole), so its own effect is not isolated.
Extractor-B style: one unit per (statement, evidence sentence); the pinned model reads only the
sentence and returns a strict JSON verdict; two runs (d1, d2); a field is accepted when both runs agree,
otherwise 'uncertain'. No outside knowledge, no human review. The frozen release is unchanged; the
output is a v1.2 field file keyed by statement_id.

Statement-level fields:
  measured_direction  supported     some sentence reports the victim measured (victim_only or both)
                      reverse_only  every sentence reports only the perpetrator measured (direction error)
                      not_stated    no sentence says which drug was measured
                      uncertain     runs disagree on every informative sentence
  isolated            yes           some sentence tests the pair without an added third drug
                      no            every sentence has an added third drug (effect not isolated)
                      uncertain     otherwise

Commands (from the NullDDI folder; key from ANTHROPIC_API_KEY, never stored):
  prepare --statements PNAS_submission_v1_1/05_Data_Release/NullDDI_v1.0/nullddi_statements.jsonl --dir data/interim/v1_2/study_design
  submit | status | collect | analyze --dir data/interim/v1_2/study_design [--reviewer CSV]
"""
import argparse, csv, hashlib, importlib.util, json, time
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "1.0"
MODEL = "claude-sonnet-5-5"
RUNS = ["d1", "d2"]
here = Path(__file__).resolve().parent

SYSTEM = """You read ONE sentence from a US drug label about two drugs, P and V. Judge it strictly from its own wording; do not use outside knowledge.

measured: whose exposure (pharmacokinetics) or effect does the sentence report as measured or unchanged?
- v_only: only V's exposure or effect is reported (for example "P did not affect the pharmacokinetics of V").
- p_only: only P's exposure or effect is reported.
- both: the sentence reports both drugs measured ("did not alter the pharmacokinetics of either drug", "of P or V").
- not_stated: the sentence gives a conclusion about the pair without saying which drug was measured ("no interaction was observed between P and V").

co_administration: in the study the sentence describes, was P given with V alone, or together with another added drug?
- pair_only: the comparison is V with and without P (background therapy common to both arms does not count).
- added_drug: P was given together with at least one other added drug in the same arm (for example a three-drug regimen, or P plus another drug started at the same time), so the effect of P alone is not isolated.
- separate_studies: the sentence lists several drugs, each tested separately; treat this as pair_only for P.
- not_stated: the sentence does not describe the study.
other_drug: the added drug's name if co_administration is added_drug, otherwise an empty string.
quote: the shortest exact words that support your answers."""

SCHEMA = {"type": "object", "additionalProperties": False,
          "properties": {
              "measured": {"type": "string", "enum": ["v_only", "p_only", "both", "not_stated"]},
              "co_administration": {"type": "string", "enum": ["pair_only", "added_drug", "separate_studies", "not_stated"]},
              "other_drug": {"type": "string"},
              "quote": {"type": "string"}},
          "required": ["measured", "co_administration", "other_drug", "quote"]}
FIELDS = ["measured", "co_administration"]
PROMPT_SHA = hashlib.sha256((SYSTEM + json.dumps(SCHEMA, sort_keys=True)).encode()).hexdigest()


def _anthropic():
    spec = importlib.util.spec_from_file_location("x3", here / "03_llm_extract_v1_2.py")
    x3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(x3)
    return x3.api, x3.API, x3.API_VERSION


def units_of(d):
    return [json.loads(l) for l in open(Path(d) / "units.jsonl", encoding="utf-8")]


def cmd_prepare(a):
    d = Path(a.dir)
    if (d / "units.jsonl").exists():
        raise SystemExit("units.jsonl exists; use a fresh --dir")
    d.mkdir(parents=True, exist_ok=True)
    units, n, seen = [], 0, set()
    for l in open(a.statements, encoding="utf-8"):
        s = json.loads(l)
        if s["kind"] != "directional":
            continue
        for e in s["evidence"]:
            k = (s["statement_id"], e["sentence"])
            if k in seen:
                continue
            seen.add(k); n += 1
            units.append({"unit_id": f"u{n:05d}", "statement_id": s["statement_id"], "P": s["perpetrator"], "V": s["victim"],
                          "sentence": e["sentence"], "symmetric_phrasing_only": s["symmetric_phrasing_only"],
                          "restriction_strong": s["restriction_strong"]})
    with open(d / "units.jsonl", "w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    meta = {"script_version": VERSION, "model": MODEL, "units": len(units),
            "statements": len({u["statement_id"] for u in units}), "prompt_sha256": PROMPT_SHA,
            "statements_sha256": hashlib.sha256(Path(a.statements).read_bytes()).hexdigest(),
            "units_sha256": hashlib.sha256((d / "units.jsonl").read_bytes()).hexdigest()}
    (d / "units_meta.json").write_text(json.dumps(meta, indent=1)); print(json.dumps(meta, indent=1))


def cmd_submit(a):
    d = Path(a.dir); meta = json.loads((d / "units_meta.json").read_text())
    if meta["prompt_sha256"] != PROMPT_SHA:
        raise SystemExit("Prompt changed after prepare; prepare again in a NEW directory")
    api, API, API_VERSION = _anthropic()
    for run in RUNS:
        rf = d / f"run_{run}.json"
        if rf.exists():
            print(f"{run}: already submitted, skipped"); continue
        reqs = [{"custom_id": f"{u['unit_id']}_{run}",
                 "params": {"model": MODEL, "max_tokens": 600, "system": SYSTEM,
                            "messages": [{"role": "user", "content": f"P: {u['P']}\nV: {u['V']}\nSENTENCE: {u['sentence']}"}],
                            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}}} for u in units_of(d)]
        resp = json.loads(api("POST", API, {"requests": reqs}))
        rec = {"run": run, "model": MODEL, "batch_id": resp["id"], "n_requests": len(reqs), "api_version": API_VERSION,
               "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script_version": VERSION}
        rf.write_text(json.dumps(rec, indent=1)); print(json.dumps(rec))


def cmd_status(a):
    api, API, _ = _anthropic()
    for run in RUNS:
        rec = json.loads((Path(a.dir) / f"run_{run}.json").read_text())
        b = json.loads(api("GET", f"{API}/{rec['batch_id']}")); print(run, b["processing_status"], json.dumps(b["request_counts"]))


def cmd_collect(a):
    d = Path(a.dir); api, API, _ = _anthropic()
    for run in RUNS:
        rf = d / f"run_{run}.json"; rec = json.loads(rf.read_text())
        if rec.get("collected"):
            print(run, "already collected"); continue
        b = json.loads(api("GET", f"{API}/{rec['batch_id']}"))
        if b["processing_status"] != "ended":
            raise SystemExit(f"{run} not ended yet: {b['processing_status']} {b['request_counts']}. Run collect again later.")
        raw = None
        for k in range(6):
            try:
                raw = api("GET", b["results_url"]); break
            except Exception as e:
                print(f"{run}: download attempt {k + 1} failed: {type(e).__name__}; retrying", flush=True); time.sleep(10 * (k + 1))
        if raw is None:
            raise SystemExit(f"{run}: results download failed. Run collect again later.")
        (d / f"raw_{run}.jsonl").write_bytes(raw)
        st = Counter()
        with open(d / f"answers_{run}.jsonl", "w", encoding="utf-8") as f:
            for line in raw.decode("utf-8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line); t = r["result"]["type"]; st[t] += 1
                row = {"unit_id": r["custom_id"].rsplit("_", 1)[0], "result_type": t}
                if t == "succeeded":
                    txt = "".join(c.get("text", "") for c in r["result"]["message"]["content"] if c.get("type") == "text")
                    try:
                        row["answer"] = json.loads(txt)
                    except json.JSONDecodeError:
                        st["parse_error"] += 1
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        rec["collected"] = dict(st); rec["raw_sha256"] = hashlib.sha256(raw).hexdigest()
        rf.write_text(json.dumps(rec, indent=1)); print(run, json.dumps(rec["collected"]))
    print("COLLECT COMPLETE")


def statement_fields(us):
    m = [u["measured"] for u in us]; c = [u["co_administration"] for u in us]
    if any(x in ("v_only", "both") for x in m):
        md = "supported"
    elif m and all(x == "p_only" for x in m):
        md = "reverse_only"
    elif m and all(x == "not_stated" for x in m):
        md = "not_stated"
    elif any(x == "p_only" for x in m) and all(x in ("p_only", "not_stated") for x in m):
        md = "reverse_or_not_stated"
    else:
        md = "uncertain"
    if any(x in ("pair_only", "separate_studies") for x in c):
        iso = "yes"
    elif c and all(x == "added_drug" for x in c):
        iso = "no"
    else:
        iso = "uncertain"
    return md, iso


def cmd_analyze(a):
    d = Path(a.dir); units = {u["unit_id"]: u for u in units_of(d)}
    ans = {run: {} for run in RUNS}
    for run in RUNS:
        for l in open(d / f"answers_{run}.jsonl", encoding="utf-8"):
            r = json.loads(l)
            if "answer" in r:
                ans[run][r["unit_id"]] = r["answer"]
    agree, by_stmt = Counter(), defaultdict(list)
    for uid, u in units.items():
        a1, a2 = ans["d1"].get(uid), ans["d2"].get(uid)
        rec = {"statement_id": u["statement_id"]}
        for f in FIELDS:
            same = bool(a1 and a2 and a1[f] == a2[f]); agree[f] += same
            rec[f] = a1[f] if same else "uncertain"
        rec["other_drug"] = a1["other_drug"] if a1 and a2 and a1["other_drug"].lower() == a2["other_drug"].lower() else ""
        by_stmt[u["statement_id"]].append(dict(rec, symmetric=u["symmetric_phrasing_only"], strong=u["restriction_strong"]))
    rows = []
    for sid, us in sorted(by_stmt.items()):
        md, iso = statement_fields(us)
        rows.append({"statement_id": sid, "measured_direction": md, "isolated": iso,
                     "other_drug": "; ".join(sorted({u["other_drug"] for u in us if u["other_drug"]})),
                     "symmetric_phrasing_only": us[0]["symmetric"], "restriction_strong": us[0]["strong"]})
    with open(d / "nullddi_study_design_v1_2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    n = len(units)
    rep = {"units": n, "statements": len(rows), "field_agreement": {k: round(v / n, 4) for k, v in agree.items()},
           "measured_direction": dict(Counter(r["measured_direction"] for r in rows)),
           "measured_direction_by_symmetric": {s: dict(Counter(r["measured_direction"] for r in rows
                                                     if (str(r["symmetric_phrasing_only"]) in ("1", "True")) == (s == "symmetric_only")))
                                               for s in ("symmetric_only", "other")},
           "isolated": dict(Counter(r["isolated"] for r in rows)),
           "not_isolated": [r["statement_id"] + " (" + r["other_drug"] + ")" for r in rows if r["isolated"] == "no"],
           "reverse_only": [r["statement_id"] for r in rows if r["measured_direction"] == "reverse_only"]}
    if a.reviewer:      # agreement with a pharmacist sheet (statement_id, direction yes/no/uncertain), read-only
        rv = {r["statement_id"]: r for r in csv.DictReader(open(a.reviewer, encoding="utf-8"))}
        x = Counter((r["measured_direction"], rv[r["statement_id"]]["direction"]) for r in rows if r["statement_id"] in rv)
        rep["vs_reviewer_direction"] = {f"{k[0]} | reviewer {k[1]}": v for k, v in sorted(x.items())}
    (d / "study_design_report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("prepare"); p.add_argument("--statements", required=True); p.add_argument("--dir", required=True)
    for c in ("submit", "status", "collect"):
        p = sp.add_parser(c); p.add_argument("--dir", required=True)
    p = sp.add_parser("analyze"); p.add_argument("--dir", required=True); p.add_argument("--reviewer")
    a = ap.parse_args()
    {"prepare": cmd_prepare, "submit": cmd_submit, "status": cmd_status, "collect": cmd_collect, "analyze": cmd_analyze}[a.cmd](a)


if __name__ == "__main__":
    main()
