"""Phase 5: build the single-file dashboard index.html.

Usage: py scripts/build_dashboard.py
Reads clean_dataset.json, crossref_authors.json and scripts/dashboard_template.html.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHORTLIST = {"W7204253485", "W7124975850", "W7140481365", "W4416420387",
             "W4401664887", "W4399686756", "W4401322493"}


def short_authors(names):
    fam = [n.split(",")[0].strip() for n in names]
    if not fam:
        return "Unknown"
    if len(fam) == 1:
        return fam[0]
    if len(fam) == 2:
        return f"{fam[0]} & {fam[1]}"
    return f"{fam[0]} et al."


def main():
    works = json.loads((ROOT / "clean_dataset.json").read_text(encoding="utf-8"))
    names = {}
    for fn in ("crossref_authors.json", "scripts/author_fixes.json"):
        names.update(json.loads((ROOT / fn).read_text(encoding="utf-8")))
    papers = []
    for w in works:
        wid = w["id"].split("/")[-1]
        au = names.get(wid)
        if not au:  # fall back to OpenAlex display names ("Given Family")
            au = []
            for a in w.get("authorships") or []:
                n = ((a.get("author") or {}).get("display_name") or "").split()
                if n:
                    au.append(n[-1] + ", " + " ".join(n[:-1]))
        loc = w.get("primary_location") or {}
        papers.append({
            "year": w["publication_year"],
            "authors": short_authors(au),
            "title": (w["title"] or "").strip(),
            "journal": (loc.get("source") or {}).get("display_name") or "",
            "type": w["type"],
            "oa": bool((w.get("open_access") or {}).get("is_oa")),
            "cited": w.get("cited_by_count") or 0,
            "url": w.get("doi") or loc.get("landing_page_url") or w["id"],
            "short": wid in SHORTLIST,
        })
    assert len(papers) == 73 and sum(p["short"] for p in papers) == 7
    data = json.dumps(papers, ensure_ascii=False).replace("</", "<\\/")
    html = (ROOT / "scripts" / "dashboard_template.html").read_text(encoding="utf-8")
    assert "/*PAPERS*/" in html
    (ROOT / "index.html").write_text(html.replace("/*PAPERS*/", data), encoding="utf-8")
    print("papers:", len(papers), "| open access:", sum(p["oa"] for p in papers),
          "| reviews:", sum(p["type"] == "review" for p in papers))


if __name__ == "__main__":
    main()
