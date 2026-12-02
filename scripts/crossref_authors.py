"""Get author names (family, given) from Crossref for every DOI in clean_dataset.json.
OpenAlex only gives the full name, which breaks surnames with two parts.
Usage: py scripts/crossref_authors.py  -> writes crossref_authors.json"""
import json, pathlib, time, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = json.loads((ROOT/"clean_dataset.json").read_text(encoding="utf-8"))
out = {}
for w in W:
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    if not doi: continue
    try:
        req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers={"User-Agent": "lit-review-script/1.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            au = json.load(r)["message"].get("author") or []
        names = [f"{a['family']}, {a['given']}" if a.get("given") else a["family"] for a in au if a.get("family")]
        if names and len(names) == len(w.get("authorships") or []):
            out[w["id"].split("/")[-1]] = names
    except Exception as e:
        pass
    time.sleep(0.25)
(ROOT/"crossref_authors.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("records with Crossref author names:", len(out), "of", len(W))
