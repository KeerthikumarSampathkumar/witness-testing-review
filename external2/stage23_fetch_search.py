#!/usr/bin/env python3
"""Stages 2 and 3 of EXTERNAL2_PLAN.md (and ADDENDUM1): download sdists of candidates in rank order, check sha256, unpack,
and text-search non-test source for the listed cache decorators with a custom key.

Usage: python3 stage23_fetch_search.py STAGE1_JSONL EXCLUDED_TXT WORK_DIR OUT_DIR [--max-handread 60]
Output: OUT_DIR/stage3_log.jsonl (one line per candidate) and OUT_DIR/stage3_hits/<name>.txt (snippets for hand reading).
The automatic class is only a suggestion; the hand read decides. A candidate counts toward the hand-read limit
only if the text search finds at least one hit that needs reading (ADDENDUM1, item 1).
"""
import json, re, sys, os, hashlib, tarfile, zipfile, argparse, urllib.request, shutil

TESTY = re.compile(r"(^|/)(tests?|testing|test_utils)(/|$)|(^|/)conftest\.py$|(^|/)test_[^/]*\.py$|_tests?\.py$")
IMPORT = re.compile(r"\b(cachetools|aiocache|flask_caching)\b")
DECOR = re.compile(r"(cachedmethod|cached|multi_cached|memoize)\s*\(")
CUSTOM = re.compile(r"\b(key|key_builder|make_cache_key)\s*=")

def norm(n): return re.sub(r"[-_.]+", "-", n).lower()

def fetch(url, sha, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "kv-external2-fetch/1"})
    with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
    if hashlib.sha256(data).hexdigest() != sha: raise ValueError("sha256 mismatch")
    open(dest, "wb").write(data)

def unpack(path, to):
    if path.endswith((".tar.gz", ".tgz", ".tar.bz2", ".tar")):
        with tarfile.open(path) as t:
            for m in t.getmembers():
                p = os.path.realpath(os.path.join(to, m.name))
                if not p.startswith(os.path.realpath(to) + os.sep): raise ValueError("unsafe path")
            t.extractall(to)
    else:
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                p = os.path.realpath(os.path.join(to, n))
                if not p.startswith(os.path.realpath(to) + os.sep): raise ValueError("unsafe path")
            z.extractall(to)

def search(root):
    hits, imports = [], 0
    for dp, dn, fn in os.walk(root):
        for f in sorted(fn):
            if not f.endswith(".py"): continue
            full = os.path.join(dp, f); rel = os.path.relpath(full, root)
            parts = rel.split(os.sep, 1); rel2 = parts[1] if len(parts) > 1 else rel
            if TESTY.search(rel2): continue
            try: lines = open(full, encoding="utf-8", errors="replace").read().splitlines()
            except Exception: continue
            if not any(IMPORT.search(l) for l in lines): continue
            imports += 1
            for i, l in enumerate(lines):
                if DECOR.search(l) and l.lstrip().startswith("@"):
                    block = "\n".join(lines[i:i + 6])
                    kind = "custom_key_candidate" if CUSTOM.search(block) else "default_key"
                    hits.append((rel, i + 1, kind, "\n".join(lines[max(0, i - 1):i + 9])))
    return imports, hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage1"); ap.add_argument("excluded"); ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--max-handread", type=int, default=60)
    ap.add_argument("--max-qualify", type=int, default=8)
    a = ap.parse_args()
    excl = {l.strip() for l in open(a.excluded) if l.strip() and not l.startswith("#")}
    rows = [json.loads(l) for l in open(a.stage1)]
    cands = [r for r in rows if r.get("candidate")]
    os.makedirs(a.work, exist_ok=True); os.makedirs(f"{a.out}/stage3_hits", exist_ok=True)
    log = open(f"{a.out}/stage3_log.jsonl", "w"); handread = 0; custom_pkgs = 0
    for r in cands:
        n = norm(r["name"]); rec = {"rank": r["rank"], "name": r["name"], "version": r.get("version")}
        if n in excl: rec["status"] = "already_examined"
        elif not r.get("sdist_url"): rec["status"] = "no_sdist"
        else:
            try:
                d = f"{a.work}/{n}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
                fn = f"{d}/sdist"; fetch(r["sdist_url"], r["sdist_sha256"], fn)
                ext = ".zip" if r["sdist_url"].endswith(".zip") else ".tar.gz"
                os.rename(fn, fn + ext); unpack(fn + ext, f"{d}/src")
                imports, hits = search(f"{d}/src")
                rec.update(files_importing=imports, hits=len(hits),
                           custom_key_candidates=sum(h[2] == "custom_key_candidate" for h in hits))
                if not hits: rec["status"] = "no_pattern"
                elif not rec["custom_key_candidates"]: rec["status"] = "default_key"
                else: rec["status"] = "needs_hand_read"
                if hits:
                    handread += 1; rec["handread_index"] = handread
                    with open(f"{a.out}/stage3_hits/{n}.txt", "w") as f:
                        for rel, ln, kind, snip in hits: f.write(f"=== {rel}:{ln} [{kind}]\n{snip}\n\n")
                    if rec["status"] == "needs_hand_read": custom_pkgs += 1
            except Exception as e:
                rec["status"] = "download_or_unpack_failed"; rec["error"] = str(e)[:200]
        log.write(json.dumps(rec, sort_keys=True) + "\n"); log.flush()
        if handread >= a.max_handread: log.write(json.dumps({"stop": "hand-read limit reached"}) + "\n"); break
    log.close(); print({"candidates": len(cands), "handread": handread, "custom_candidates": custom_pkgs})

if __name__ == "__main__": main()
