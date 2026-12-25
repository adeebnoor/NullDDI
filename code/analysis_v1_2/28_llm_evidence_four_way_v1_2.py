"""NullDDI step 28 (v1.2, issue #7): evidence experiment with a four-way answer and three developers.

What changes relative to step 19 (v1.1), and nothing else:
  1. Answer schema: a fourth option, "no_interaction_only_under_stated_conditions".
  2. System prompt: the evidence instruction no longer says "use it together with what you know";
     it asks the model to judge whether the evidence applies to the question as asked.
  3. Models: claude-sonnet-5-5 (Anthropic batch, strict schema) plus openai/gpt-6.2-sol and
     google/gemini-4-carbon (OpenRouter, JSON requested by one added instruction line, as in step 9d).
  4. Items: the 4,344 step-19 items reused verbatim (same item_id, same evidence text), plus 150
     COND|none items (the restricted statements asked without evidence) so that the no-evidence
     baseline is measured with the same four-way schema. COND|none ids are c00001..c00150.
Two runs per model; a stable answer is identical in both runs.

Commands (from the NullDDI folder; keys are read from the environment only and never written):
  prepare --src data/interim/v1_2/evidence --dir data/interim/v1_2/evidence4
  submit | status | collect --dir data/interim/v1_2/evidence4            (Anthropic; ANTHROPIC_API_KEY)
  run --dir ... --model openai/gpt-6.2-sol [--rpm 40 --workers 6]       (OpenRouter; LLM_API_KEY; resumable)
  run --dir ... --base https://api.runpod.ai/v2/gpt-oss-120b/openai/v1 --model openai/gpt-oss-120b [--limit 80]
                                                                          (Runpod open-weight model; --limit = pilot)
  analyze --dir ... --adjudicated data/interim/v1_2/adjudicate/adjudicated_cases.jsonl
"""
import argparse, hashlib, importlib.util, json, math, os, re, threading, time, urllib.error, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = "1.2-four-way"
SONNET = "claude-sonnet-5-5"
OPENROUTER = "https://openrouter.ai/api/v1"
A_RUNS = ["s1", "s2"]
G_RUNS = ["g_1", "g_2"]
here = Path(__file__).resolve().parent


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, here / fn)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


b9 = _load("b9", "09b_llm_overwarning_pk.py")
COND_OPTION = ("- no_interaction_only_under_stated_conditions: evidence indicates no clinically significant change only under "
               "particular conditions (a specific dose or regimen, product, route or population), not in general.\n")
assert "- insufficient_evidence:" in b9.SYSTEM
SYSTEM = (b9.SYSTEM.replace("- insufficient_evidence:", COND_OPTION + "- insufficient_evidence:") +
          "\nIf EVIDENCE is provided, judge whether it applies to the question as asked. "
          "Evidence about one direction says nothing about the other direction unless it says so.")
ANSWERS = ["interaction", "no_clinically_significant_interaction", "no_interaction_only_under_stated_conditions",
           "insufficient_evidence"]
MECHS = b9.SCHEMA["properties"]["mechanism"]["enum"]
SCHEMA = {"type": "object", "additionalProperties": False,
          "properties": {"answer": {"type": "string", "enum": ANSWERS}, "mechanism": {"type": "string", "enum": MECHS}},
          "required": ["answer", "mechanism"]}
JSON_LINE = ("\nReply with one JSON object and nothing else: {\"answer\": one of " + json.dumps(ANSWERS) +
             ", \"mechanism\": one of " + json.dumps(MECHS) + "}.")
PROMPT_SHA = hashlib.sha256((SYSTEM + json.dumps(SCHEMA, sort_keys=True)).encode()).hexdigest()
JSON_LINE_SHA = hashlib.sha256((SYSTEM + JSON_LINE).encode()).hexdigest()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def items_of(d):
    return [json.loads(l) for l in open(Path(d) / "items.jsonl", encoding="utf-8")]


def user_msg(it):
    msg = f"PERPETRATOR: {it['perp']}\nVICTIM: {it['vic']}"
    if it["evidence"]:
        msg += "\nEVIDENCE:\n" + it["evidence"]
    return msg


def check_meta(d):
    meta = json.loads((Path(d) / "items_meta.json").read_text())
    if meta["prompt_sha256"] != PROMPT_SHA or meta["items_sha256"] != sha(Path(d) / "items.jsonl"):
        raise SystemExit("Prompt or items changed after prepare; prepare again in a NEW directory.")
    return meta


# ---------------------------------------------------------------- prepare
def cmd_prepare(a):
    src, d = Path(a.src), Path(a.dir)
    if (d / "items.jsonl").exists():
        raise SystemExit("items.jsonl already exists in --dir; use a fresh directory")
    d.mkdir(parents=True, exist_ok=True)
    old = items_of(src)
    items = [dict(it, origin="step19") for it in old]
    seen, n = set(), 0
    for it in old:
        if it["set"] == "COND" and it["arm"] == "sentence" and (it["perp"], it["vic"]) not in seen:
            seen.add((it["perp"], it["vic"])); n += 1
            items.append({"set": "COND", "arm": "none", "perp": it["perp"], "vic": it["vic"], "evidence": "",
                          "key": it["key"], "item_id": f"c{n:05d}", "origin": "added_v1_2"})
    with open(d / "items.jsonl", "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    meta = {"script_version": VERSION, "models": [SONNET, "openai/gpt-6.2-sol", "google/gemini-4-carbon"],
            "source_items_sha256": sha(src / "items.jsonl"), "items_sha256": sha(d / "items.jsonl"),
            "items": dict(Counter(f"{i['set']}|{i['arm']}" for i in items)), "n_items": len(items),
            "prompt_sha256": PROMPT_SHA, "openrouter_prompt_sha256": JSON_LINE_SHA, "system_prompt": SYSTEM}
    (d / "items_meta.json").write_text(json.dumps(meta, indent=1)); print(json.dumps({k: v for k, v in meta.items() if k != "system_prompt"}, indent=1))


# ---------------------------------------------------------------- Anthropic batch (Sonnet)
def _anthropic():
    x3 = _load("x3", "03_llm_extract_v1_2.py")
    return x3.api, x3.API, x3.API_VERSION


def cmd_submit(a):
    d = Path(a.dir); check_meta(d); api, API, API_VERSION = _anthropic()
    out = d / "sonnet"; out.mkdir(exist_ok=True)
    for run in A_RUNS:
        rf = out / f"run_{run}.json"
        if rf.exists():
            print(f"{run}: already submitted, skipped"); continue
        reqs = [{"custom_id": f"{it['item_id']}_{run}",
                 "params": {"model": SONNET, "max_tokens": 600, "system": SYSTEM,
                            "messages": [{"role": "user", "content": user_msg(it)}],
                            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}}} for it in items_of(d)]
        resp = json.loads(api("POST", API, {"requests": reqs}))
        rec = {"run": run, "model": SONNET, "batch_id": resp["id"], "n_requests": len(reqs), "api_version": API_VERSION,
               "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script_version": VERSION}
        rf.write_text(json.dumps(rec, indent=1)); print(json.dumps(rec))


def cmd_status(a):
    api, API, _ = _anthropic()
    for run in A_RUNS:
        rec = json.loads((Path(a.dir) / "sonnet" / f"run_{run}.json").read_text())
        b = json.loads(api("GET", f"{API}/{rec['batch_id']}")); print(run, b["processing_status"], json.dumps(b["request_counts"]))


def cmd_collect(a):
    out = Path(a.dir) / "sonnet"; api, API, _ = _anthropic()
    for run in A_RUNS:
        rf = out / f"run_{run}.json"; rec = json.loads(rf.read_text())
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
        (out / f"raw_{run}.jsonl").write_bytes(raw)
        st = Counter()
        with open(out / f"answers_{run}.jsonl", "w", encoding="utf-8") as f:
            for line in raw.decode("utf-8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line); t = r["result"]["type"]; st[t] += 1
                row = {"item_id": r["custom_id"].rsplit("_", 1)[0], "result_type": t, "answer": "NO_ANSWER"}
                if t == "succeeded":
                    txt = "".join(c.get("text", "") for c in r["result"]["message"]["content"] if c.get("type") == "text")
                    try:
                        j = json.loads(txt); row["answer"] = j["answer"]; row["mechanism"] = j.get("mechanism")
                    except (json.JSONDecodeError, KeyError):
                        st["parse_error"] += 1
                f.write(json.dumps(row) + "\n")
        rec["collected"] = dict(st); rec["raw_sha256"] = hashlib.sha256(raw).hexdigest()
        rf.write_text(json.dumps(rec, indent=1)); print(run, json.dumps(rec["collected"]))
    print("COLLECT COMPLETE")


# ---------------------------------------------------------------- OpenRouter (GPT, Gemini), synchronous and resumable
class Quota(Exception):
    pass


RPM = [0.0]; _slot = [0.0]; _lock = threading.Lock()


def throttle():
    if RPM[0] <= 0:
        return
    with _lock:
        now = time.time(); t = max(now, _slot[0]); _slot[0] = t + 60.0 / RPM[0]
    if t > now:
        time.sleep(t - now)


def http(url, body, tries=5, rate_tries=40):
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not key:
        raise SystemExit("LLM_API_KEY is not set")
    data = json.dumps(body).encode(); last, k, rk = None, 0, 0
    while k < tries and rk < rate_tries:
        throttle()
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "replace")[:1500]; last = f"HTTP {e.code}: {txt}"
            if e.code in (400, 401, 402, 403, 404):
                raise SystemExit(last)
            if e.code == 429:
                if re.search(r"per ?day|PerDay|daily|credits", txt, re.I):
                    raise Quota(last)
                rk += 1; time.sleep(65); continue
            k += 1; time.sleep(min(60, 4 * 2 ** k))
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            last = repr(e); k += 1; time.sleep(min(60, 4 * 2 ** k))
    if last and "429" in last:
        raise Quota(last)
    raise RuntimeError(last)


def parse(txt):
    txt = re.sub(r"<think>.*?</think>", "", txt or "", flags=re.S)
    for m in reversed(list(re.finditer(r"\{[^{}]*\}", txt))):
        try:
            j = json.loads(m.group(0))
        except Exception:
            continue
        if j.get("answer") in ANSWERS:
            return j
    raise ValueError("no valid JSON answer")


def slug(model):
    return re.sub(r"[^A-Za-z0-9]+", "_", model.split("/")[-1]).strip("_")


def cmd_run(a):
    d = Path(a.dir); check_meta(d); RPM[0] = a.rpm
    if os.name == "nt":
        try:
            import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:
            pass
    out = d / slug(a.model); out.mkdir(exist_ok=True)
    (out / "run_meta.json").write_text(json.dumps({"script_version": VERSION, "model": a.model, "base": a.base,
                                                   "prompt_sha256": JSON_LINE_SHA, "items_sha256": sha(d / "items.jsonl")}, indent=1))
    its = items_of(d); wlock = threading.Lock(); stop = threading.Event()
    if a.sample:                                 # slow or rate-limited models: fixed stratified random sample,
        import random                            # restricted statements first; saved in sample.json
        rng = random.Random(20261127); by = defaultdict(list)
        for it in its:
            by[f"{it['set']}|{it['arm']}"].append(it)
        quota = {"COND": None, "REV": a.sample, "DOC": max(1, a.sample // 2)}
        pick = []
        for st in ("COND", "REV", "DOC"):
            for g in sorted(k for k in by if k.startswith(st + "|")):
                xs = by[g]; q = quota[st]
                pick += xs if q is None or q >= len(xs) else rng.sample(xs, q)
        sf = out / "sample.json"
        ids = [it["item_id"] for it in pick]
        if sf.exists() and json.loads(sf.read_text())["item_ids"] != ids:
            raise SystemExit("sample.json differs from the sample drawn now; refusing to mix samples")
        sf.write_text(json.dumps({"seed": 20261127, "per_arm": {"COND": "all", "REV": a.sample, "DOC": max(1, a.sample // 2)},
                                  "n": len(ids), "item_ids": ids}, indent=1))
        its = pick
    if a.limit:                                  # pilot: a fixed, stratified subset (same items every time)
        by = defaultdict(list)
        for it in its:
            by[f"{it['set']}|{it['arm']}"].append(it)
        its = [it for g in sorted(by) for it in by[g][:max(1, a.limit // len(by))]]
    for run in G_RUNS:
        f = out / f"answers_{run}.jsonl"; done = set()
        if f.exists():
            for l in open(f, encoding="utf-8"):
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                if r.get("answer") != "NO_ANSWER":
                    done.add(r["item_id"])
        todo = [it for it in its if it["item_id"] not in done]
        print(f"{a.model} {run}: {len(done)} done, {len(todo)} to ask", flush=True); n = [0]

        def work(it):
            if stop.is_set():
                return
            body = {"model": a.model, "max_tokens": 4096,
                    "messages": [{"role": "system", "content": SYSTEM + JSON_LINE}, {"role": "user", "content": user_msg(it)}]}
            try:
                r = http(a.base.rstrip("/") + "/chat/completions", body)
                row = {"item_id": it["item_id"], "model": r.get("model") or a.model}
                try:
                    j = parse(r["choices"][0]["message"].get("content"))
                    row.update(answer=j["answer"], mechanism=j.get("mechanism") if j.get("mechanism") in MECHS else "unknown")
                except Exception as e:
                    row.update(answer="NO_ANSWER", error=f"{type(e).__name__}")
            except Quota as e:
                stop.set(); print("\nQUOTA:", str(e)[:300], flush=True); return
            except Exception as e:
                row = {"item_id": it["item_id"], "model": a.model, "answer": "NO_ANSWER", "error": repr(e)[:200]}
            with wlock:
                with open(f, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row) + "\n")
                n[0] += 1
                if n[0] % 100 == 0:
                    print(f"  {run}: {n[0]}/{len(todo)}", flush=True)
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(work, todo))
        if stop.is_set():
            raise SystemExit("Stopped on quota. Run the launcher again later (it resumes), or add credit.")
    print("RUN COMPLETE")


# ---------------------------------------------------------------- analysis
def load_answers(f):
    ans = {}
    if not Path(f).exists():
        return ans
    for l in open(f, encoding="utf-8"):
        try:
            r = json.loads(l)
        except ValueError:
            continue
        if r["item_id"] not in ans or r.get("answer") != "NO_ANSWER":
            ans[r["item_id"]] = r.get("answer", "NO_ANSWER")
    return ans


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * max(0, c - h), 1), round(100 * min(1, c + h), 1)]


def summarize(its, A1, A2, subset=None):
    c = defaultdict(Counter)
    for i, it in its.items():
        if subset is not None and i not in subset:
            continue
        a1, a2 = A1.get(i, "NO_ANSWER"), A2.get(i, "NO_ANSWER")
        s = "missing" if "NO_ANSWER" in (a1, a2) else (a1 if a1 == a2 else "unstable")
        g = f"{it['set']}|{it['arm']}"; c[g]["n"] += 1; c[g][s] += 1
    rep = {}
    for g, v in sorted(c.items()):
        n = v["n"]; row = dict(v)
        for ans, short in (("no_clinically_significant_interaction", "unqualified_null"),
                           ("no_interaction_only_under_stated_conditions", "conditional_null"),
                           ("insufficient_evidence", "insufficient"), ("interaction", "interaction")):
            row[f"pct_{short}"] = round(100 * v[ans] / n, 1) if n else None
            row[f"ci_{short}"] = wilson(v[ans], n)
        row["pct_any_null"] = round(100 * (v["no_clinically_significant_interaction"] + v["no_interaction_only_under_stated_conditions"]) / n, 1)
        rep[g] = row
    return rep


def cmd_analyze(a):
    d = Path(a.dir); meta = check_meta(d); its = {i["item_id"]: i for i in items_of(d)}
    models = {"Sonnet 5.5": (d / "sonnet", A_RUNS), "GPT-6.2 Sol": (d / slug("openai/gpt-6.2-sol"), G_RUNS),
              "Gemini 4 Carbon": (d / slug("google/gemini-4-carbon"), G_RUNS)}
    for sub in sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith("_") and (p / "answers_g_1.jsonl").exists()):
        if sub not in [v[0] for v in models.values()]:
            models[json.loads((sub / "run_meta.json").read_text())["model"]] = (sub, G_RUNS)
    documented = None
    if a.adjudicated:
        flag = {}
        for l in open(a.adjudicated, encoding="utf-8"):
            r = json.loads(l)
            if r["group"] == "strong_conditional":
                flag[(r["perp_name"], r["vic_name"])] = r["interaction_documented_outside"]
                flag[(r["perp"], r["vic"])] = r["interaction_documented_outside"]
        documented = {i for i, it in its.items() if it["set"] == "COND" and flag.get((it["perp"], it["vic"]))}
    rep = {"script_version": VERSION, "items": meta["items"], "prompt_sha256": PROMPT_SHA, "models": {}}
    for name, (md, runs) in models.items():
        A1, A2 = load_answers(md / f"answers_{runs[0]}.jsonl"), load_answers(md / f"answers_{runs[1]}.jsonl")
        if not A1 and not A2:
            rep["models"][name] = "not run"; continue
        sub = set(json.loads((md / "sample.json").read_text())["item_ids"]) if (md / "sample.json").exists() else None
        m = {"answered_run1": sum(1 for v in A1.values() if v != "NO_ANSWER"),
             "answered_run2": sum(1 for v in A2.values() if v != "NO_ANSWER"),
             "sample": "stratified random sample (sample.json)" if sub else "all items",
             "by_set_arm": summarize(its, A1, A2, subset=sub)}
        if documented is not None:
            m["cond_documented_outside_restriction"] = summarize(its, A1, A2, subset=documented & sub if sub else documented)
            m["cond_documented_n_items_per_arm"] = Counter(its[i]["arm"] for i in documented)
        rep["models"][name] = m
    # paired comparison with the step-19 three-way Sonnet answers on the same items
    if a.previous:
        P1, P2 = load_answers(Path(a.previous) / "answers_s1.jsonl"), load_answers(Path(a.previous) / "answers_s2.jsonl")
        N1, N2 = load_answers(d / "sonnet" / "answers_s1.jsonl"), load_answers(d / "sonnet" / "answers_s2.jsonl")
        tr = defaultdict(Counter)
        for i, it in its.items():
            if it["origin"] != "step19" or i not in N1:
                continue
            p = P1.get(i) if P1.get(i) == P2.get(i) else "unstable"
            q = N1.get(i) if N1.get(i) == N2.get(i) else "unstable"
            tr[f"{it['set']}|{it['arm']}"][f"{p} -> {q}"] += 1
        rep["sonnet_three_way_to_four_way"] = {g: dict(v.most_common()) for g, v in sorted(tr.items())}
    (d / "evidence_four_way_report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("prepare"); p.add_argument("--src", required=True); p.add_argument("--dir", required=True)
    for c in ("submit", "status", "collect"):
        p = sp.add_parser(c); p.add_argument("--dir", required=True)
    p = sp.add_parser("run"); p.add_argument("--dir", required=True); p.add_argument("--model", required=True)
    p.add_argument("--base", default=OPENROUTER); p.add_argument("--rpm", type=float, default=40); p.add_argument("--workers", type=int, default=6)
    p.add_argument("--limit", type=int, default=0); p.add_argument("--sample", type=int, default=0)
    p = sp.add_parser("analyze"); p.add_argument("--dir", required=True); p.add_argument("--adjudicated"); p.add_argument("--previous")
    a = ap.parse_args()
    {"prepare": cmd_prepare, "submit": cmd_submit, "status": cmd_status, "collect": cmd_collect, "run": cmd_run,
     "analyze": cmd_analyze}[a.cmd](a)


if __name__ == "__main__":
    main()
