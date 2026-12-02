"""Phase 2: deduplicate, screen and write clean_dataset.ris.

Usage: py scripts/clean_dataset.py
Reads raw_openalex.json. Writes clean_dataset.ris, clean_dataset.json and
screening_decisions.csv. Prints every count for prisma_log.md.
"""
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_openalex import abstract, to_ris  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DT = re.compile(r"digital twin", re.I)
WH = re.compile(r"warehous|distribution cent(er|re)|intralogistic|material[- ]handling", re.I)

# Manual exclusions after reading title and abstract. Key = OpenAlex ID.
MANUAL_EXCLUDE = {}
manual_file = ROOT / "scripts" / "manual_exclusions.json"
if manual_file.exists():
    MANUAL_EXCLUDE = json.loads(manual_file.read_text(encoding="utf-8"))


def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def source(w):
    return (w.get("primary_location") or {}).get("source") or {}


def quality(w):
    """Which duplicate to keep: journal first, then abstract, then older record."""
    return (source(w).get("type") == "journal",
            bool(w.get("abstract_inverted_index")),
            -(w.get("publication_year") or 9999))


def main():
    works = json.loads((ROOT / "raw_openalex.json").read_text(encoding="utf-8"))
    print("raw records:", len(works))

    # 1. Deduplicate by DOI
    by_doi, step1 = {}, []
    for w in works:
        d = (w.get("doi") or "").lower()
        if d and d in by_doi:
            continue
        if d:
            by_doi[d] = w
        step1.append(w)
    print("after DOI deduplication:", len(step1), "| removed:", len(works) - len(step1))

    # 2. Deduplicate by normalised title
    groups = {}
    for w in step1:
        groups.setdefault(norm_title(w["title"]), []).append(w)
    unique, removed_dupes = [], []
    for g in groups.values():
        g.sort(key=quality, reverse=True)
        unique.append(g[0])
        removed_dupes.extend(g[1:])
    print("after title deduplication:", len(unique), "| removed:", len(removed_dupes))
    for w in removed_dupes:
        print("   duplicate removed:", w["id"], w.get("doi"))

    # 3. Screening
    rows, included = [], []
    counts = {}
    for w in unique:
        wid = w["id"].split("/")[-1]
        title = w["title"] or ""
        ab = abstract(w.get("abstract_inverted_index"))
        if source(w).get("type") != "journal":
            decision = "E1 not a journal publication"
        elif not DT.search(title):
            decision = "E2 digital twin not in title"
        elif not (WH.search(title) or len(WH.findall(ab)) >= 2):
            decision = "E3 warehouse context too weak"
        elif wid in MANUAL_EXCLUDE:
            decision = "E4 " + MANUAL_EXCLUDE[wid]
        else:
            decision = "INCLUDED"
            included.append(w)
        key = decision[:2] if decision != "INCLUDED" else decision
        counts[key] = counts.get(key, 0) + 1
        rows.append([wid, w["publication_year"], w.get("doi") or "", title, decision])
    print("screening:", dict(sorted(counts.items())))
    print("included:", len(included))
    print("included with DOI:", sum(1 for w in included if w.get("doi")))
    print("included with abstract:", sum(1 for w in included if w.get("abstract_inverted_index")))
    print("included open access (OpenAlex):", sum(1 for w in included if (w.get("open_access") or {}).get("is_oa")))
    years, types = {}, {}
    for w in included:
        years[w["publication_year"]] = years.get(w["publication_year"], 0) + 1
        types[w["type"]] = types.get(w["type"], 0) + 1
    print("included by year:", dict(sorted(years.items())))
    print("included by type:", types)

    included.sort(key=lambda w: (-(w["publication_year"] or 0), w["title"] or ""))
    (ROOT / "clean_dataset.json").write_text(json.dumps(included, ensure_ascii=False), encoding="utf-8")
    # Author names from Crossref (family, given) where available.
    # author_fixes.json corrects records where Crossref itself is wrong.
    names = {}
    for fn in ("crossref_authors.json", "scripts/author_fixes.json"):
        if (ROOT / fn).exists():
            names.update(json.loads((ROOT / fn).read_text(encoding="utf-8")))
    (ROOT / "clean_dataset.ris").write_text(
        "\n\n".join(to_ris(w, names.get(w["id"].split("/")[-1])) for w in included) + "\n", encoding="utf-8")
    with open(ROOT / "screening_decisions.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["openalex_id", "year", "doi", "title", "decision"])
        wr.writerows(rows)

    if "--review" in sys.argv:
        for w in included:
            ab = abstract(w.get("abstract_inverted_index"))
            print(f"\n{w['id'].split('/')[-1]} | {w['publication_year']} | {source(w).get('display_name')} | cited {w['cited_by_count']}")
            print("  T:", w["title"])
            print("  A:", ab[:330] if ab else "(no abstract)")


if __name__ == "__main__":
    main()
