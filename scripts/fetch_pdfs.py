"""Phase 2: find open-access PDFs with the Unpaywall API and download them.

Usage: set UNPAYWALL_EMAIL, then  py scripts/fetch_pdfs.py
Reads clean_dataset.json. Saves PDFs to pdfs/ and writes pdf_log.csv.
The email address is read from the environment and is not stored in any file.
"""
import csv
import json
import os
import pathlib
import re
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMAIL = os.environ.get("UNPAYWALL_EMAIL")
if not EMAIL:
    raise SystemExit("Set UNPAYWALL_EMAIL first")
UA = {"User-Agent": "lit-review-script/1.0", "Accept": "application/pdf,*/*"}


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def file_name(w):
    au = ((w.get("authorships") or [{}])[0].get("author") or {}).get("display_name") or "Unknown"
    last = re.sub(r"[^A-Za-z]", "", au.split()[-1]) or "Unknown"
    return f"{w['publication_year']}_{last}_{w['id'].split('/')[-1]}.pdf"


def main():
    works = json.loads((ROOT / "clean_dataset.json").read_text(encoding="utf-8"))
    (ROOT / "pdfs").mkdir(exist_ok=True)
    rows, stats = [], {"no DOI": 0, "not open access": 0, "open access, no PDF link": 0,
                       "PDF downloaded": 0, "download failed": 0, "Unpaywall error": 0}
    for w in works:
        wid = w["id"].split("/")[-1]
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        target = ROOT / "pdfs" / file_name(w)
        if not doi:
            status, used = "no DOI", ""
        else:
            try:
                data = json.loads(fetch("https://api.unpaywall.org/v2/" + urllib.parse.quote(doi)
                                        + "?email=" + urllib.parse.quote(EMAIL)))
            except Exception as e:
                status, used, data = "Unpaywall error", str(e)[:60], None
            if data is not None:
                if not data.get("is_oa"):
                    status, used = "not open access", ""
                else:
                    locs = [data.get("best_oa_location") or {}] + (data.get("oa_locations") or [])
                    urls = []
                    for loc in locs:
                        u = loc.get("url_for_pdf")
                        if u and u not in urls:
                            urls.append(u)
                    if not urls:
                        status, used = "open access, no PDF link", (locs[0].get("url") or "")
                    else:
                        status, used = "download failed", urls[0]
                        for u in urls:
                            try:
                                body = fetch(u)
                                if body[:5] == b"%PDF-":
                                    target.write_bytes(body)
                                    status, used = "PDF downloaded", u
                                    break
                            except Exception:
                                pass
                            time.sleep(0.5)
            time.sleep(0.3)
        stats[status] += 1
        print(status, "|", wid, "|", (w["title"] or "")[:60])
        rows.append([wid, doi, w["title"], status, used, target.name if status == "PDF downloaded" else ""])
    with open(ROOT / "pdf_log.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["openalex_id", "doi", "title", "status", "url", "file"])
        wr.writerows(rows)
    print(stats)


if __name__ == "__main__":
    main()
