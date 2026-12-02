"""Check every DOI in clean_dataset.json against Crossref (fallback: doi.org).
Usage: py scripts/verify_dois.py   -> writes doi_check.csv"""
import csv, json, pathlib, re, time, urllib.request, urllib.parse, urllib.error
ROOT = pathlib.Path(__file__).resolve().parent.parent
W = json.loads((ROOT/"clean_dataset.json").read_text(encoding="utf-8"))
nt = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lit-review-script/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()
rows = []; stats = {}
for w in W:
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    if not doi:
        res = "no DOI (URL only)"
    else:
        try:
            _, body = fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi))
            ct = (json.loads(body)["message"].get("title") or [""])[0]
            res = "Crossref: title matches" if nt(ct)[:40] == nt(w["title"])[:40] else "Crossref: found, title differs: " + ct[:80]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                try:
                    _, body = fetch("https://doi.org/api/handles/" + urllib.parse.quote(doi))
                    res = "doi.org: registered (not Crossref)" if json.loads(body).get("responseCode") == 1 else "NOT FOUND"
                except Exception as e2:
                    res = "NOT FOUND (" + str(e2)[:40] + ")"
            else:
                res = "error " + str(e.code)
        except Exception as e:
            res = "error " + str(e)[:50]
        time.sleep(0.3)
    key = res.split(":")[0] if not res.startswith("Crossref: found") else "Crossref title differs"
    key = res if res.startswith("Crossref: title") or res.startswith("doi.org") else key
    stats[key] = stats.get(key, 0) + 1
    rows.append([w["id"].split("/")[-1], doi, w["title"], res])
with open(ROOT/"doi_check.csv", "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f); wr.writerow(["openalex_id", "doi", "title", "result"]); wr.writerows(rows)
print(stats)
for r in rows:
    if not r[3].startswith("Crossref: title"): print(r[0], r[1], "|", r[3])
