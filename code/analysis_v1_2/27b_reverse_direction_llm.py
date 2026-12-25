"""NullDDI step 27b v1.2 (NullDDI-revision issue #10): what do the two drugs' labels say about the
UNDOCUMENTED direction of each one-direction pair? Extractor-B style: one unit per pair (from 27a), the
pinned model reads only the label text given and returns a strict JSON verdict; two independent runs
(c1, c2); a field is accepted when both runs agree, otherwise 'uncertain'. No outside knowledge, no human
review. The result separates 'not studied' from 'unknown' as Michel asked:
  interaction_documented        the labels report that the reverse perpetrator changes the reverse victim
  no_interaction_documented     the labels report no change in the reverse direction
  mechanism_suggests_possible   in vitro or pathway text makes an effect plausible; no clinical result
  mechanism_suggests_unlikely   in vitro or pathway text makes an effect unlikely; no clinical result
  not_addressed                 nothing in the text bears on the reverse direction
It also flags text that reports a change in the DOCUMENTED direction (a conflict with the documented null).

Commands (run from the NullDDI folder; key from ANTHROPIC_API_KEY, never stored):
  submit  --dir data/interim/v1_2/reverse_llm      (contexts.jsonl from 27a must be there)
  status  --dir ...
  collect --dir ...
  analyze --dir ...
  run     --dir ... --base URL --model NAME   (v1.1: OpenAI-compatible endpoint, e.g. Runpod gpt-oss-120b; key from
                                              LLM_API_KEY; synchronous and resumable; writes answers_c1/c2.jsonl
                                              in a subfolder named after the model; analyze --sub NAME reads them)
"""
import argparse, hashlib, importlib.util, json, time
from collections import Counter
from pathlib import Path

VERSION = "1.1"
MODEL = "claude-sonnet-5-5"
RUNS = ["c1", "c2"]
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("x3", here / "03_llm_extract_v1_2.py")
x3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(x3)
api, API, API_VERSION = x3.api, x3.API, x3.API_VERSION
spec28 = importlib.util.spec_from_file_location("s28", here / "28_llm_evidence_four_way_v1_2.py")

SYSTEM = """A drug label documents that drug P has no clinically relevant effect on drug V (the DOCUMENTED direction). You are given label sentences about the two drugs. Decide what this text says about the REVERSE direction: whether V changes the exposure (pharmacokinetics) or the effect of P.

Use only the text given. Do not use outside knowledge about the drugs.

reverse_status:
- interaction_documented: the text reports that V (alone, or a regimen that contains V) changes P's exposure or effect, with a number or a clinical recommendation.
- no_interaction_documented: the text reports that V does not change P's exposure or effect in a clinically relevant way.
- mechanism_suggests_possible: there is no clinical result for V on P, but the text says that V inhibits or induces an enzyme or transporter that the text says is involved in P's elimination.
- mechanism_suggests_unlikely: there is no clinical result for V on P, and the text says that V does not inhibit or induce the enzymes or transporters involved in P's elimination, or that P's elimination does not depend on what V affects.
- not_addressed: the text does not bear on V's effect on P.
documented_direction_conflict: true only if the text reports that P changes V's exposure or effect by a clinically relevant amount or with a dose recommendation, which conflicts with the documented no-effect statement; otherwise false.
evidence_type: clinical_study, in_vitro, mechanistic_statement_without_study, or none (for not_addressed).
quote: the shortest exact words from the text that support reverse_status, or an empty string."""

SCHEMA = {"type": "object", "additionalProperties": False,
          "properties": {
              "reverse_status": {"type": "string", "enum": ["interaction_documented", "no_interaction_documented",
                                                            "mechanism_suggests_possible", "mechanism_suggests_unlikely", "not_addressed"]},
              "documented_direction_conflict": {"type": "boolean"},
              "evidence_type": {"type": "string", "enum": ["clinical_study", "in_vitro", "mechanistic_statement_without_study", "none"]},
              "quote": {"type": "string"}},
          "required": ["reverse_status", "documented_direction_conflict", "evidence_type", "quote"]}
FIELDS = ["reverse_status", "documented_direction_conflict", "evidence_type"]


def units_of(d):
    return [json.loads(l) for l in open(Path(d) / "contexts.jsonl", encoding="utf-8")]


def prompt(u):
    def block(title, xs):
        return title + ":\n" + ("\n".join("- " + x for x in xs) if xs else "- (none)")
    return (f"P (documented perpetrator): {u['documented_perpetrator']}\nV (documented victim): {u['documented_victim']}\n"
            f"DOCUMENTED: {u['documented_perpetrator']} has no clinically relevant effect on {u['documented_victim']}.\n"
            f"QUESTION: what does the text say about {u['documented_victim']} affecting {u['documented_perpetrator']}?\n\n"
            + block("Sentences naming both drugs", u["both_named"]) + "\n\n"
            + block(f"{u['documented_victim']} as an inhibitor or inducer", u["v_as_perp"]) + "\n\n"
            + block(f"How {u['documented_perpetrator']} is eliminated", u["p_disposition"]))


def cmd_submit(a):
    d = Path(a.dir)
    meta = {"script_version": VERSION, "model": MODEL,
            "prompt_sha256": hashlib.sha256((SYSTEM + json.dumps(SCHEMA, sort_keys=True)).encode()).hexdigest(),
            "contexts_sha256": hashlib.sha256((d / "contexts.jsonl").read_bytes()).hexdigest()}
    (d / "prompt_meta.json").write_text(json.dumps(meta, indent=1))
    for run in RUNS:
        rf = d / f"run_{run}.json"
        if rf.exists():
            print(f"{run}: already submitted, skipped"); continue
        reqs = [{"custom_id": f"{u['unit_id']}_{run}",
                 "params": {"model": MODEL, "max_tokens": 1024, "system": SYSTEM,
                            "messages": [{"role": "user", "content": prompt(u)}],
                            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}}} for u in units_of(d)]
        resp = json.loads(api("POST", API, {"requests": reqs}))
        rec = {"run": run, "model": MODEL, "batch_id": resp["id"], "n_requests": len(reqs), "api_version": API_VERSION,
               "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script_version": VERSION}
        rf.write_text(json.dumps(rec, indent=1)); print(json.dumps(rec))


def cmd_status(a):
    for run in RUNS:
        rec = json.loads((Path(a.dir) / f"run_{run}.json").read_text())
        b = json.loads(api("GET", f"{API}/{rec['batch_id']}"))
        print(run, b["processing_status"], json.dumps(b["request_counts"]))


def cmd_collect(a):
    d = Path(a.dir)
    for run in RUNS:
        rec = json.loads((d / f"run_{run}.json").read_text())
        b = json.loads(api("GET", f"{API}/{rec['batch_id']}"))
        if b["processing_status"] != "ended":
            raise SystemExit(f"{run} not ended yet: {b['processing_status']} {b['request_counts']}. Run collect again later.")
        raw = api("GET", b["results_url"]); (d / f"raw_{run}.jsonl").write_bytes(raw)
        st, rows = Counter(), []
        for line in raw.decode("utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line); uid = r["custom_id"].rsplit("_", 1)[0]; t = r["result"]["type"]; st[t] += 1
            row = {"unit_id": uid, "result_type": t}
            if t == "succeeded":
                m = r["result"]["message"]
                txt = "".join(c.get("text", "") for c in m["content"] if c.get("type") == "text")
                try:
                    row["answer"] = json.loads(txt)
                except json.JSONDecodeError:
                    st["parse_error"] += 1
                row["model"] = m.get("model")
            rows.append(row)
        with open(d / f"answers_{run}.jsonl", "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        rec["collected"] = dict(st); rec["raw_sha256"] = hashlib.sha256(raw).hexdigest()
        (d / f"run_{run}.json").write_text(json.dumps(rec, indent=1)); print(run, json.dumps(rec["collected"]))
    print("COLLECT COMPLETE")


def cmd_run(a):
    import os, re, threading
    from concurrent.futures import ThreadPoolExecutor
    s28 = importlib.util.module_from_spec(spec28); spec28.loader.exec_module(s28)
    s28.RPM[0] = a.rpm
    if os.name == "nt":
        try:
            import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:
            pass
    d = Path(a.dir); out = d / s28.slug(a.model); out.mkdir(exist_ok=True)
    json_line = ("\nReply with one JSON object and nothing else, with the keys reverse_status, documented_direction_conflict, "
                 "evidence_type and quote, using exactly the allowed values: " + json.dumps(
                     {k: v.get("enum", v["type"]) for k, v in SCHEMA["properties"].items()}) + ".")
    (out / "run_meta.json").write_text(json.dumps({"script_version": VERSION, "model": a.model, "base": a.base,
        "prompt_sha256": hashlib.sha256((SYSTEM + json_line).encode()).hexdigest(),
        "contexts_sha256": hashlib.sha256((d / "contexts.jsonl").read_bytes()).hexdigest()}, indent=1))
    enums = {k: v["enum"] for k, v in SCHEMA["properties"].items() if "enum" in v}

    def parse(txt):
        txt = re.sub(r"<think>.*?</think>", "", txt or "", flags=re.S)
        for m in reversed(list(re.finditer(r"\{.*?\}", txt, re.S))):
            try:
                j = json.loads(m.group(0))
            except Exception:
                continue
            if all(j.get(k) in v for k, v in enums.items()) and isinstance(j.get("documented_direction_conflict"), bool):
                j.setdefault("quote", ""); return j
        raise ValueError("no valid JSON answer")
    units = units_of(d); lock = threading.Lock(); stop = threading.Event()
    for run in RUNS:
        f = out / f"answers_{run}.jsonl"; done = set()
        if f.exists():
            for l in open(f, encoding="utf-8"):
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                if "answer" in r:
                    done.add(r["unit_id"])
        todo = [u for u in units if u["unit_id"] not in done]
        print(f"{a.model} {run}: {len(done)} done, {len(todo)} to ask", flush=True); n = [0]

        def work(u):
            if stop.is_set():
                return
            body = {"model": a.model, "max_tokens": 4096,
                    "messages": [{"role": "system", "content": SYSTEM + json_line}, {"role": "user", "content": prompt(u)}]}
            row = {"unit_id": u["unit_id"], "model": a.model}
            try:
                r = s28.http(a.base.rstrip("/") + "/chat/completions", body)
                try:
                    row["answer"] = parse(r["choices"][0]["message"].get("content"))
                except Exception as e:
                    row["error"] = type(e).__name__
            except s28.Quota as e:
                stop.set(); print("\nQUOTA:", str(e)[:300], flush=True); return
            except Exception as e:
                row["error"] = repr(e)[:200]
            with lock:
                with open(f, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                n[0] += 1
                if n[0] % 100 == 0:
                    print(f"  {run}: {n[0]}/{len(todo)}", flush=True)
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(work, todo))
        if stop.is_set():
            raise SystemExit("Stopped on quota. Run the launcher again later (it resumes).")
    print("RUN COMPLETE")


def cmd_analyze(a):
    d = Path(a.dir); units = {u["unit_id"]: u for u in units_of(d)}
    src = d / a.sub if getattr(a, "sub", None) else d
    ans = {run: {} for run in RUNS}
    for run in RUNS:
        for l in open(src / f"answers_{run}.jsonl", encoding="utf-8"):
            r = json.loads(l)
            if "answer" in r:
                ans[run][r["unit_id"]] = r["answer"]
    agree, status, conflict, rows = Counter(), Counter(), [], []
    for uid, u in units.items():
        a1, a2 = ans["c1"].get(uid), ans["c2"].get(uid)
        rec = {"unit_id": uid, "documented": f"{u['documented_perpetrator']}->{u['documented_victim']}", "reverse_fda": u["reverse_fda"]}
        if not a1 or not a2:
            rec.update({f: "missing" for f in FIELDS}); agree["missing"] += 1
        else:
            for f in FIELDS:
                same = a1[f] == a2[f]; agree[f + "_agree"] += same
                rec[f] = a1[f] if same else "uncertain"
            rec["quote"] = a1["quote"] if a1["quote"] == a2["quote"] else (a1["quote"] or a2["quote"])
        status[rec["reverse_status"]] += 1
        if rec["documented_direction_conflict"] is True:
            conflict.append(rec["documented"])
        rows.append(rec)
    with open(src / "reverse_direction_llm.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n = len(units)
    rep = {"units": n, "field_agreement": {k: round(v / n, 4) for k, v in agree.items()},
           "reverse_status": dict(status), "documented_direction_conflicts": len(conflict),
           "by_fda_class": {c: dict(Counter(r["reverse_status"] for r in rows if r["reverse_fda"] == c))
                            for c in sorted({r["reverse_fda"] for r in rows})}}
    (src / "reverse_direction_report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    for c in ("submit", "status", "collect"):
        p = sp.add_parser(c); p.add_argument("--dir", required=True)
    p = sp.add_parser("analyze"); p.add_argument("--dir", required=True); p.add_argument("--sub")
    p = sp.add_parser("run"); p.add_argument("--dir", required=True); p.add_argument("--model", required=True)
    p.add_argument("--base", required=True); p.add_argument("--rpm", type=float, default=30); p.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    {"submit": cmd_submit, "status": cmd_status, "collect": cmd_collect, "analyze": cmd_analyze, "run": cmd_run}[a.cmd](a)


if __name__ == "__main__":
    main()
