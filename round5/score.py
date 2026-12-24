#!/usr/bin/env python3
"""Score a cases file: for every case run buggy() and fixed(), then report per-class results
against the pass bar written in the file BEFORE scoring.

    python3 score.py cases/cases_synthetic.json            # harness self-check
    python3 score.py cases/cases_real.json                 # your real spike (see docs/)

Per class: caught (of N), caught within `quick_runs` runs, false alarms on the fixed versions.
Synthetic cases are labelled and never count as evidence."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load_fn(module_path: str, name: str):
    path = module_path if os.path.isabs(module_path) else os.path.join(HERE, module_path)
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, name)


def main(path: str) -> int:
    with open(path) as f:
        doc = json.load(f)
    bar = doc["bar"]
    rows = []
    for c in doc["cases"]:
        buggy = load_fn(c["module"], c["buggy"])()
        fixed = load_fn(c["module"], c["fixed"])()
        rows.append({
            "id": c["id"], "cls": c["cls"], "synthetic": bool(c.get("synthetic")),
            "caught": bool(buggy), "quick": bool(buggy) and buggy[0].runs <= bar["quick_runs"],
            "runs": buggy[0].runs if buggy else None, "false_alarm": bool(fixed),
            "witness": str(buggy[0]) if buggy else "",
        })
    classes = sorted({r["cls"] for r in rows})
    lines = ["# Spike results", "", f"Cases file: `{os.path.basename(path)}`", ""]
    if any(r["synthetic"] for r in rows):
        lines += ["> **SYNTHETIC CASES PRESENT: these only prove the harness works. They are not evidence.**", ""]
    lines += [f"Pass bar (fixed before scoring): catch >= {bar['min_catch_rate']:.0%}, "
              f"false alarms on fixed versions <= {bar['max_false_alarm_rate']:.0%}, "
              f"quick catch = within {bar['quick_runs']} runs.", "",
              "| Class | Cases | Caught | Quick | False alarms | Passes bar |", "|---|---|---|---|---|---|"]
    all_pass = True
    for cl in classes:
        rs = [r for r in rows if r["cls"] == cl]
        n = len(rs)
        caught = sum(r["caught"] for r in rs)
        quick = sum(r["quick"] for r in rs)
        fa = sum(r["false_alarm"] for r in rs)
        ok = caught / n >= bar["min_catch_rate"] and fa / n <= bar["max_false_alarm_rate"]
        all_pass &= ok
        lines.append(f"| {cl} | {n} | {caught} | {quick} | {fa} | {'yes' if ok else 'no'} |")
    lines += ["", "## Per case", "", "| Case | Class | Caught | Runs to first witness | False alarm on fix |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['cls']} | {'yes' if r['caught'] else 'NO'} | "
                     f"{r['runs'] if r['runs'] is not None else '-'} | {'YES' if r['false_alarm'] else 'no'} |")
    lines += ["", "## First witness per caught case", ""]
    for r in rows:
        if r["witness"]:
            lines += [f"**{r['id']}**", "```", r["witness"], "```"]
    out_md = os.path.join(HERE, "RESULTS_" + os.path.basename(path).replace(".json", ".md"))
    with open(out_md, "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(out_md.replace(".md", ".json"), "w") as f:
        json.dump(rows, f, indent=2)
    print("\n".join(lines[:lines.index("## Per case")]))
    print(f"(full report: {out_md})")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cases", "cases_synthetic.json")))
