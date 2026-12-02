import json, re, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = json.loads((ROOT/"raw_openalex.json").read_text(encoding="utf-8"))
def nt(t): return re.sub(r"[^a-z0-9]", "", (t or "").lower())
doi = collections.Counter((w.get("doi") or "").lower() for w in W if w.get("doi"))
print("dup DOIs:", {k:v for k,v in doi.items() if v>1})
tit = collections.defaultdict(list)
for w in W: tit[nt(w["title"])].append(w)
d = {k:v for k,v in tit.items() if len(v)>1}
print("dup title groups:", len(d), "extra records:", sum(len(v)-1 for v in d.values()))
for k,v in d.items():
    print(" *", v[0]["title"][:90])
    for w in v: print("     ", w.get("doi"), "|", ((w.get("primary_location") or {}).get("source") or {}).get("display_name"), "|", w["publication_year"])
src = collections.Counter(((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "NONE" for w in W)
st = collections.Counter(((w.get("primary_location") or {}).get("source") or {}).get("type") or "NONE" for w in W)
print(st)
for s,c in src.most_common(45): print(c, s)
