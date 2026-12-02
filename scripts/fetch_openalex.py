"""Phase 1: run the Boolean query against the OpenAlex API and export RIS.

Usage: py scripts/fetch_openalex.py
Writes raw_openalex.json and raw_openalex.ris into the project folder.
No personal data is sent to OpenAlex.
"""
import json
import pathlib
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

QUERY = ('("digital twin" OR "digital twins") AND (warehouse OR warehousing OR '
         '"distribution center" OR "distribution centre" OR intralogistics OR '
         '"material handling")')
FILTER = (f"title_and_abstract.search:{QUERY},publication_year:2019-2026,"
          "type:article|review,language:en")
SELECT = ("id,doi,title,publication_year,publication_date,type,language,"
          "authorships,primary_location,biblio,abstract_inverted_index,"
          "cited_by_count,open_access,keywords,is_retracted")


def get(params):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "lit-review-script/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # rate limit or network: wait and retry
            print("retry", attempt, e)
            time.sleep(3 + 2 * attempt)
    raise SystemExit("OpenAlex request failed")


def abstract(inv):
    if not inv:
        return ""
    words = {}
    for w, positions in inv.items():
        for p in positions:
            words[p] = w
    return " ".join(words[i] for i in sorted(words))


def ris_name(name):
    parts = name.strip().split()
    if len(parts) < 2:
        return name.strip()
    return f"{parts[-1]}, {' '.join(parts[:-1])}"


def to_ris(w, authors=None):
    """authors: optional list of "Family, Given" names (from Crossref)."""
    out = ["TY  - JOUR"]
    out.append(f"TI  - {(w.get('title') or '').strip()}")
    if authors:
        out.extend(f"AU  - {n}" for n in authors)
    for a in ([] if authors else w.get("authorships") or []):
        n = (a.get("author") or {}).get("display_name")
        if n:
            out.append(f"AU  - {ris_name(n)}")
    if w.get("publication_year"):
        out.append(f"PY  - {w['publication_year']}")
    if w.get("publication_date"):
        out.append(f"DA  - {w['publication_date'].replace('-', '/')}")
    src = ((w.get("primary_location") or {}).get("source") or {})
    if src.get("display_name"):
        out.append(f"JO  - {src['display_name']}")
        out.append(f"T2  - {src['display_name']}")
    if src.get("issn_l"):
        out.append(f"SN  - {src['issn_l']}")
    b = w.get("biblio") or {}
    for tag, key in (("VL", "volume"), ("IS", "issue"), ("SP", "first_page"), ("EP", "last_page")):
        if b.get(key):
            out.append(f"{tag}  - {b[key]}")
    doi = w.get("doi")
    if doi:
        out.append(f"DO  - {doi.replace('https://doi.org/', '')}")
        out.append(f"UR  - {doi}")
    else:
        lp = (w.get("primary_location") or {}).get("landing_page_url")
        out.append(f"UR  - {lp or w['id']}")
    ab = abstract(w.get("abstract_inverted_index"))
    if ab:
        out.append(f"AB  - {ab}")
    for k in w.get("keywords") or []:
        if k.get("display_name"):
            out.append(f"KW  - {k['display_name']}")
    out.append(f"LA  - {w.get('language') or ''}")
    out.append(f"M3  - {w.get('type') or ''}")
    out.append(f"N1  - OpenAlex ID: {w['id']}; cited by: {w.get('cited_by_count')}")
    out.append("ER  - ")
    return "\n".join(out)


def main():
    # Numbered pages (cursor paging needs an API key). Fixed sort keeps pages stable.
    works, page, total = [], 1, None
    while True:
        data = get({"filter": FILTER, "per-page": 200, "page": page,
                    "sort": "publication_date:desc", "select": SELECT})
        total = data["meta"]["count"]
        works.extend(data["results"])
        print(len(works), "/", total)
        if not data["results"] or len(works) >= total:
            break
        page += 1
        time.sleep(2)
    ids = {w["id"] for w in works}
    print("unique OpenAlex IDs:", len(ids))
    if len(ids) != total:
        raise SystemExit("Paging problem: fetched IDs do not match the API count")
    (ROOT / "raw_openalex.json").write_text(json.dumps(works, ensure_ascii=False), encoding="utf-8")
    (ROOT / "raw_openalex.ris").write_text("\n\n".join(to_ris(w) for w in works) + "\n", encoding="utf-8")
    by_type, by_year = {}, {}
    for w in works:
        by_type[w["type"]] = by_type.get(w["type"], 0) + 1
        by_year[w["publication_year"]] = by_year.get(w["publication_year"], 0) + 1
    print("API count:", total, "| fetched:", len(works))
    print("with DOI:", sum(1 for w in works if w.get("doi")))
    print("with abstract:", sum(1 for w in works if w.get("abstract_inverted_index")))
    print("retracted:", sum(1 for w in works if w.get("is_retracted")))
    print("by type:", by_type)
    print("by year:", dict(sorted(by_year.items())))


if __name__ == "__main__":
    main()
