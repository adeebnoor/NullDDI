"""NullDDI step 25c v1.2 (issues #4, #9): write condition files with the normal-use rule applied, for
rerunning downstream counts (NHANES). 'lower' treats needs-review statements as normal use, 'upper' keeps
them as restrictions. Statements reclassified as normal use lose their strong condition types; everything
else is copied unchanged. v1.2.1: --expert applies the pharmacist-review decisions (see 25b)."""
import argparse, importlib.util, json
from pathlib import Path
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nu", here / "25b_normal_use_rule_v1_2.py")
nu = importlib.util.module_from_spec(spec); spec.loader.exec_module(nu)
ap = argparse.ArgumentParser()
for k in ("condition", "facts", "out_lower", "out_upper"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--expert")
a = ap.parse_args()
facts = json.load(open(a.facts))
expert = nu.load_expert(a.expert)
lo, up = open(a.out_lower, "w", encoding="utf-8"), open(a.out_upper, "w", encoding="utf-8")
n = {"normal_use": 0, "needs_review": 0, "restriction": 0}
for line in open(a.condition, encoding="utf-8"):
    x = json.loads(line)
    y_lo, y_up = dict(x), dict(x)
    if x["kind"] == "directional" and x.get("condition_llm") == "conditional" and set(x.get("condition_types", [])) & set(nu.STRONG):
        final, _ = nu.decide_final(x, facts, expert); n[final] += 1
        strip = [t for t in x["condition_types"] if t not in nu.STRONG]
        if final in ("normal_use", "needs_review"):
            y_lo["condition_types"] = strip
        if final == "normal_use":
            y_up["condition_types"] = strip
    lo.write(json.dumps(y_lo) + "\n"); up.write(json.dumps(y_up) + "\n")
print(n)
