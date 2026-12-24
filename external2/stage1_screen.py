#!/usr/bin/env python3
"""Stage 1 of EXTERNAL2_PLAN.md: metadata screen of PyPI ranks 1..N from a pinned list.

Usage: python3 stage1_screen.py LIST_JSON OUT_DIR [--max-rank 5000] [--only NAME ...]
Writes OUT_DIR/stage1_metadata.jsonl (one line per package) and OUT_DIR/stage1_summary.json.
A package is a candidate if any requires_dist entry names cachetools, aiocache or flask-caching
(case and separator insensitive). No judgement is applied here.
"""
import json, re, sys, time, argparse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

LIBS = {"cachetools", "aiocache", "flask-caching"}

def norm(n): return re.sub(r"[-_.]+", "-", n).lower()

def req_name(r):
    m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", r)
    return norm(m.group(1)) if m else ""

def fetch(name, tries=4):
    url = f"https://pypi.org/pypi/{name}/json"
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kv-external2-screen/1"}), timeout=30) as r:
                return 200, json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404: return 404, None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return 0, None

def one(row):
    rank, name = row
    code, d = fetch(name)
    out = {"rank": rank, "name": name, "http": code}
    if d is None: return out
    info = d["info"]; req = info.get("requires_dist") or []
    hits = sorted({req_name(r) for r in req} & LIBS)
    sd = [u for u in d.get("urls", []) if u.get("packagetype") == "sdist"]
    out.update(version=info.get("version"), license=info.get("license_expression") or info.get("license") or "",
               requires_hits=hits, candidate=bool(hits),
               sdist_url=sd[0]["url"] if sd else None,
               sdist_sha256=sd[0]["digests"]["sha256"] if sd else None,
               sdist_upload=sd[0]["upload_time_iso_8601"] if sd else None,
               upload=(d.get("urls") or [{}])[0].get("upload_time_iso_8601"),
               project_urls=info.get("project_urls") or {})
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list_json"); ap.add_argument("out_dir")
    ap.add_argument("--max-rank", type=int, default=5000)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    rows = json.load(open(a.list_json))["rows"]
    todo = [(i + 1, r["project"]) for i, r in enumerate(rows[:a.max_rank])]
    if a.only: todo = [(r, n) for r, n in todo if n in a.only]
    import os; os.makedirs(a.out_dir, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex: res = list(ex.map(one, todo))
    res.sort(key=lambda x: x["rank"])
    with open(f"{a.out_dir}/stage1_metadata.jsonl", "w") as f:
        for r in res: f.write(json.dumps(r, sort_keys=True) + "\n")
    summ = {"screened": len(res), "fetched": sum(r["http"] == 200 for r in res),
            "not_found_404": sum(r["http"] == 404 for r in res), "failed": sum(r["http"] == 0 for r in res),
            "candidates": sum(bool(r.get("candidate")) for r in res),
            "by_lib": {l: sum(l in r.get("requires_hits", []) for r in res) for l in sorted(LIBS)}}
    json.dump(summ, open(f"{a.out_dir}/stage1_summary.json", "w"), indent=1)
    print(summ)

if __name__ == "__main__": main()
