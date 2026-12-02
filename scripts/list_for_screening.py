import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = json.loads((ROOT/"raw_openalex.json").read_text(encoding="utf-8"))
def ab(inv):
    if not inv: return ""
    d={}
    for w,ps in inv.items():
        for p in ps: d[p]=w
    return " ".join(d[i] for i in sorted(d))
WH = r"warehous|distribution cent|intralogistic|material handling|material-handling"
rows=[]
for w in W:
    t=(w["title"] or ""); a=ab(w.get("abstract_inverted_index"))
    s=((w.get("primary_location") or {}).get("source") or {})
    rows.append((w["id"].split("/")[-1], w["publication_year"], w["type"][0], (s.get("type") or "none")[0],
      "T" if re.search("digital twin",t,re.I) else "-", "T" if re.search(WH,t,re.I) else "-",
      len(re.findall("digital twin",a,re.I)), len(re.findall(WH,a,re.I)), "D" if re.search("data warehous",t+" "+a,re.I) else "-",
      w["cited_by_count"], (s.get("display_name") or "NONE")[:28], t[:120]))
rows.sort(key=lambda r:(r[4]+r[5], -r[9]), reverse=False)
for r in rows: print("|".join(str(x) for x in r))
