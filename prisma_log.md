# PRISMA log

Topic: Digital twins for warehouse and logistics operations
Course: DE0750 Business Analytics (RTU), assignment from the workshop of Prof. Ingars Eriņš
All numbers below come from real API responses. Nothing is estimated.

## Phase 1 – Search (2 Dec 2026)

### Decisions

| # | Decision | Reason |
|---|----------|--------|
| 1 | Topic confirmed by Jakob on 2 Dec 2026. | – |
| 2 | Database: OpenAlex (API, `api.openalex.org/works`). | Free and usable from home, supports Boolean operators, the search can be repeated by script, RIS export is possible. Scopus and Web of Science need campus or VPN access. To be checked in SearchSmart by Jakob. |
| 3 | Search field: title and abstract (`title_and_abstract.search`). | Same idea as "Article title, Abstract, Keywords" in Scopus. Full-text search would return too many irrelevant records. |
| 4 | Filters: publication year 2019–2026, type = article or review, language = English. | "Recent" papers are required. Articles and reviews are the peer-reviewed types. |
| 5 | No Open Access filter (the workshop page uses Open Access = Yes). | An Open Access-only search would bias the sample. Full-text PDFs are only needed for the final 5–7 papers. |
| 6 | Query A is the main query. Query B is only a sensitivity check and is not exported. | Query A gives a set that can be screened (415). Query B is much broader (2,190) and adds mostly general supply chain papers. |

### Queries

Query A (main):

```
("digital twin" OR "digital twins") AND (warehouse OR warehousing OR "distribution center" OR "distribution centre" OR intralogistics OR "material handling")
```

Query B (sensitivity check):

```
("digital twin" OR "digital twins" OR "cyber-physical system") AND (warehouse OR warehousing OR intralogistics OR logistics OR "supply chain") AND (simulation OR optimization OR "decision support" OR performance)
```

Full filter string used for Query A:

```
title_and_abstract.search:<Query A>,publication_year:2019-2026,type:article|review,language:en
```

Note: OpenAlex applies stemming, so "digital twin" also matches "digital twins".

### Counts

| Stage | Count | Source |
|-------|-------|--------|
| Query A, records identified in OpenAlex | 415 | API `meta.count`, 2 Dec 2026 |
| Query A, records exported to `raw_openalex.ris` | 415 | 415 unique OpenAlex IDs |
| Query B, records identified (not exported) | 2,190 | API `meta.count`, 2 Dec 2026 |

Details of the 415 exported records:

- Type: 397 articles, 18 reviews
- With DOI: 394; without DOI: 21
- With abstract: 370; without abstract: 45
- Marked as retracted: 0
- By year: 2019: 8, 2020: 12, 2021: 14, 2022: 29, 2023: 33, 2024: 47, 2025: 122, 2026: 150

### Open points for Phase 2

- OpenAlex labels some repository items (for example Zenodo uploads) as "article". These are not peer-reviewed journal papers and must be removed during screening.
- 45 records have no abstract. They can only be screened by title.
- 21 records have no DOI. They can only be deduplicated by title.

### Files

- `scripts/fetch_openalex.py` – runs Query A and writes the two files below
- `raw_openalex.json` – raw API records
- `raw_openalex.ris` – 415 records in RIS format

## Phase 2 – Cleaning and screening (2 Dec 2026)

### Decisions

| # | Decision | Reason |
|---|----------|--------|
| 7 | Deduplication in two steps: first by DOI (lower case), then by normalised title (lower case, only letters and digits). | Some records have no DOI, and the same paper can have two DOIs. |
| 8 | When two records are duplicates, the journal version is kept; if both are journals, the older one. | The journal version is the peer-reviewed one. |
| 9 | Screening is done on title and abstract with four exclusion rules (E1–E4, see below), applied in this order. | Simple rules that can be repeated by script. |
| 10 | Records without an abstract are screened by title only. | 45 of the raw records have no abstract in OpenAlex. |
| 11 | E4 is a manual check. Title and abstract of all 81 records that passed E1–E3 were read. | A keyword rule cannot see that "warehouse" sometimes means a data warehouse. |

### Inclusion and exclusion criteria

A record is included if all of these are true:

1. It is published in a journal (OpenAlex source type = journal).
2. "Digital twin" is in the title, so the digital twin is the main subject.
3. A warehouse term (warehouse, warehousing, distribution centre, intralogistics, material handling) is in the title, or at least twice in the abstract.
4. The digital twin models physical warehouse or intralogistics operations.

| Code | Exclusion reason | Records |
|------|------------------|---------|
| E1 | Not a journal publication (repository upload or no source) | 23 |
| E2 | "Digital twin" not in the title | 221 |
| E3 | Warehouse context too weak (rule 3 not met) | 88 |
| E4 | Manual check: twin does not model warehouse operations | 8 |
| | Total excluded | 340 |

The 8 records excluded under E4 (reasons are in `scripts/manual_exclusions.json`):

- W4411805379 – data warehouse in health care
- W4289705126 – twin of a 5G radio network
- W4392057644 – wireless communication analysis
- W7171874615 – RFID signal decoding
- W4221025550 and W3200900293 – twin of the product (fruit quality)
- W3132147660 – robot handling of flexible materials
- W3093380613 – twin of a single production machine

### Counts

| Stage | Count |
|-------|-------|
| Records identified (raw) | 415 |
| Duplicates removed by DOI | 0 |
| Duplicates removed by title | 2 |
| Unique records | 413 |
| Excluded in screening (E1–E4) | 340 |
| Records in `clean_dataset.ris` | 73 |

Duplicates removed: W7123913431 (Figshare copy of a journal article) and W7124262594 (same title published again in a second journal).

Details of the 73 included records:

- Type: 70 articles, 3 reviews
- With DOI: 72; with URL only: 1 (W7217609226)
- With abstract: 65; without abstract: 8
- Open access according to OpenAlex: 56 (gold 23, hybrid 13, diamond 10, bronze 7, green 3); closed: 17
- By year: 2019: 1, 2020: 2, 2021: 5, 2022: 1, 2023: 12, 2024: 9, 2025: 16, 2026: 27

### DOI check (Crossref API, 2 Dec 2026)

| Result | Records |
|--------|---------|
| DOI found in Crossref and title matches | 69 |
| DOI registered at doi.org but not with Crossref (other agency) | 3 |
| No DOI, URL only | 1 |
| DOI not found | 0 |

The full result is in `doi_check.csv`.

### Open points

- The dataset still contains journals of very different quality. The 5–7 papers for the source matrix must come from well-known peer-reviewed journals. This is checked again in Phase 3.
- PDF download through Unpaywall has not started yet (waiting for permission to send the email address).

### Files

- `scripts/clean_dataset.py` – deduplication and screening
- `scripts/manual_exclusions.json` – the 8 manual exclusions with reasons
- `scripts/verify_dois.py` – DOI check
- `screening_decisions.csv` – decision for each of the 413 unique records
- `doi_check.csv` – DOI check result for each of the 73 records
- `clean_dataset.ris` – 73 records

## Phase 2 – Open-access PDFs (Unpaywall API, 2 Dec 2026)

Decision 12: PDFs are downloaded only from the open-access locations that Unpaywall lists. No paywall or bot protection is bypassed. Jakob approved sending his email address to Unpaywall (the API requires one).

| Result for the 73 included records | Records |
|------------------------------------|---------|
| PDF downloaded to `pdfs/` | 26 |
| Open access, but the publisher blocked the script download | 13 |
| Open access, but Unpaywall has no direct PDF link | 13 |
| Not open access | 17 |
| DOI not known to Unpaywall (not a Crossref DOI) | 3 |
| No DOI | 1 |
| Total | 73 |

The 26 open-access papers without a downloaded PDF can be fetched in Zotero ("Find Available PDFs") or in the browser. The result for each record is in `pdf_log.csv`.

## Phase 3 – Preparation of the web-tool steps (2 Dec 2026)

| # | Decision | Reason |
|---|----------|--------|
| 13 | Author names in `clean_dataset.ris` now come from Crossref (family name, given name) for 68 of the 73 records. The other 5 keep the OpenAlex names. | OpenAlex gives only the full name, which splits surnames with two parts in the wrong place and would give a wrong APA 7 list. |
| 14 | One Crossref record has first and last name swapped (W4416420387, "Rosin, Frédéric"). It is corrected in `scripts/author_fixes.json`. | Checked against the OpenAlex record of the same paper. |
| 15 | A shortlist of 7 papers and 2 reserve papers is proposed in `phase3_instructions.md`, with five selection criteria. | The final choice is made after the Elicit step. |

The number of records in `clean_dataset.ris` did not change (73).

Counts still to come from the web tools: records accepted by Elicit, papers added through ResearchRabbit, full texts analysed in NotebookLM.

## SearchSmart check (searchsmart.org, 2 Dec 2026)

Settings: record type = Scholarly records; subjects = Computer Science + Business, Management and Accounting; search type = Systematic keyword searching ("with Boolean search strings"). SearchSmart has no subject called "Business & Economics"; "Business, Management and Accounting" is the closest one.

Result: 67 of 100 databases meet these criteria.

| Database | Total coverage | Coverage in the 2 subjects | Open access records | Systematic keyword searching |
|----------|----------------|----------------------------|---------------------|------------------------------|
| Scopus | 84.92M (1864–2021) | 4.85M (5.72%) | 16.90M (19.91%) | meets the filter |
| Web of Science Core Collection | 79.89M (1900–2021) | 3.94M (4.94%) | 15.53M (19.44%) | meets the filter |
| OpenAlex | 248.20M (1800–2024) | not shown (multidisciplinary) | 52.86M (21.30%) | rated "limited", so it is not in the filtered list of 67 |

Other facts SearchSmart shows for OpenAlex: access to the search interface is open; API is open; bulk export up to 100,000 records; backward and forward citation searching are rated "sufficient".

| # | Decision | Reason |
|---|----------|--------|
| 16 | OpenAlex stays the database, and the limitation is stated openly. | OpenAlex has about three times the total coverage of Scopus or Web of Science and is free to use and to repeat by API. SearchSmart rates its systematic keyword searching only as "limited", so some relevant papers may be missed, and the results include items that are not peer-reviewed. Both points are handled in screening (rule E1) and reported as a limitation. A cross-check in Scopus through the RTU VPN is possible and would make the search stronger. |

## PDFs for the shortlist (2 Dec 2026)

Two more open-access PDFs were downloaded from the publisher sites (Nature Communications and Springer), this time with cookies enabled: `2026_Li_W7204253485.pdf` and `2024_Guerrazzi_W4399686756.pdf`. The folder `pdfs/` now holds 28 PDFs. Of the 7 shortlist papers, 4 are in the folder. The 3 Elsevier papers (ICT Express, Cleaner Logistics and Supply Chain, Decision Analytics Journal) are open access but must be downloaded by hand in the browser.

## Phase 3 – Web tools (2 Dec 2026)

### Consensus (done)

Question: "Do digital twins improve the operational performance of warehouses and intralogistics systems?"

- Mode shown by Consensus: Pro, 2 searches, 20 papers read
- Consensus Meter: N = 11 papers; Yes 100%, Possibly 0%, Mixed 0%, No 0%
- Consensus adds its own caveat: most evidence comes from single-site case studies, not from controlled comparisons, and the field lacks standardisation.
- Screenshot: `evidence/consensus_meter.jpg`

### Elicit (upload done, table not done)

- `clean_dataset.ris` uploaded to the Elicit library: 73 of 73 records accepted.
- At the time of the check, Elicit had enriched 60 of the 73 records and found full-text PDFs for 29.
- Only 51 of the 73 records can be selected as sources for an analysis in Elicit. The other 22 have metadata only (no abstract or full text in Elicit).
- The table with the columns Summary, Intervention and Outcomes measured has not been created yet.

### Not done yet

ResearchRabbit, NotebookLM, Paperpal.

### Elicit table (done, but weak) – 2 Dec 2026

- Elicit no longer offers the table workflow shown on the workshop page. The "Research agent" was used instead, with the papers attached from the library.
- Elicit allows at most 50 attached papers. 50 of the 51 selectable records were analysed. The agent reported that 3 of them had no abstract or full text.
- Columns: Summary, Intervention, Outcomes measured. Export: `evidence/elicit_table.csv` (50 rows).
- Result of "Outcomes measured": 20 rows "no measured outcome", 17 rows "evaluation described, but no numerical result in the abstract", 13 rows with a result.
- Quality problem: the agent worked mostly from abstracts and with fixed phrases. One checked row is wrong: Li et al. (2026) is marked "no measured outcome", although its abstract reports +10.56% average sorting throughput. Three shortlist papers (Alam 2026, Ali 2026, Drissi Elbouzidi 2025) are not in the table.
- Decision 17: the Elicit table is kept as evidence of the screening step, but it is not used to judge the papers. The source matrix will be built from the full texts in NotebookLM.

### ResearchRabbit (search done, screenshot missing) – 2 Dec 2026

- ResearchRabbit now imports BibTeX or Zotero, not RIS. `clean_dataset.bib` was created from the same 73 records.
- Collection "Digital Twin Warehouse Graph": 71 of 73 records were matched and imported.
- The free plan limits a search to 50 seed papers. "Search from Collection" was run with "Continue with fewer inputs": 50 seeds, 20 recommended papers shown, 1,285 available. The new interface calls this "Grow"; it replaces the old Similar Work and Later Work buttons.
- Decision 18: two recommended papers are proposed as additions from citation mapping. Both are journal articles, checked in Crossref:
  - Coelho, Relvas & Barbosa-Póvoa (2021). Simulation-based decision support tool for in-house logistics: the basis for a digital twin. Computers & Industrial Engineering. https://doi.org/10.1016/j.cie.2020.107094 – reason: decision support for in-house logistics, the core Business Informatics view; our search missed it because "warehouse" terms are not in the title.
  - Le & Fan (2024). Digital twins for logistics and supply chain systems: Literature review, conceptual framework, research potential, and practical challenges. Computers & Industrial Engineering. https://doi.org/10.1016/j.cie.2023.109768 – reason: broad review that gives the wider logistics context for the warehouse papers.
- Still open: add the two papers to the collection and take the graph screenshot (`evidence/researchrabbit_graph.png`). The screenshot function did not work on this page.

### ResearchRabbit – update (2 Dec 2026)

- Screenshots saved: `evidence/researchrabbit_graph.jpg` (graph of the collection and recommendations) and `evidence/researchrabbit_graph_coelho2021_links.jpg` (links of Coelho et al., 2021, to our papers).
- The two papers from Decision 18 could not be added to the collection: the free plan shows "Seed limit reached". They are reported as "identified through citation mapping" and are not part of the 73 screened records.

### NotebookLM (done) – 2 Dec 2026

- Notebook with 7 full-text PDFs (the shortlist). Full texts analysed: 7 of 7.
- Three prompts were run (text in `phase3_instructions.md`, each with "Answer in English." in front). Answers saved without changes:
  - `notebooklm/answer1_comparison_table.md` (10,455 characters)
  - `notebooklm/answer2_contradictions.md` (9,041 characters)
  - `notebooklm/answer3_gaps.md` (7,624 characters)
- The copy function of NotebookLM removes the inline citation numbers. Answer 3 has 43 inline citations on screen.
- Citation check: 3 inline citations of answer 3 were opened and compared with the passage that NotebookLM highlights.

| # | Claim in the answer | Source passage | Result |
|---|---------------------|----------------|--------|
| 1 | Pracucci (2024) names high implementation and management costs, compared with traditional systems, as a main limit for small and medium enterprises (citation 8) | Pracucci, Introduction: SMEs in construction are "often constrained by limited resources"; reasons for slow adoption include "high implementation costs" | Partly supported. The passage is about digital technologies in construction in general, not about digital twins, and it does not compare with traditional systems. |
| 2 | Drissi Elbouzidi et al. (2025) took data from an active WMS in a French 28,000 m2 3PL warehouse (citation 36) | Drissi Elbouzidi, Abstract: the framework integrates "data streams from Warehouse Management Systems (WMS) and sensor inputs" | Supported for the WMS link. The size of 28,000 m2 is not in this passage, but it is in the case description of the paper (checked in the PDF text). |
| 3 | Drissi Elbouzidi et al. (2025) say that financial trade-offs need more empirical study (citation 5) | Drissi Elbouzidi, Limitations: "Scope boundaries" and "Implementation effort" (up-front investment in IoT, data integration and training can be a barrier for small organisations) | Partly supported. The passage supports the investment barrier. The sentence "requires further study" in the paper is about the environmental impact of the twin itself, not about financial trade-offs. |

- Screenshot of check 1 (answer with citation 8 and the highlighted passage side by side): `evidence/notebooklm_citation_check.jpg`.
- Decision 19: because 2 of 3 checked citations were only partly supported, no number or claim goes from NotebookLM into the source matrix without a check in the PDF text. The text of the 7 PDFs was extracted with `pdftotext` into `pdf_text/` and searched for every number used.
- Corrections found by this check:
  - Guerrazzi et al. (2024): 29,607 stocking tires and 26,457 picking tires belong to the 6-day use phase, not to the whole 30 days (answer 1 was unclear).
  - "12 warehouse operators" for Pracucci (2024) could not be found in the PDF text and is not used.
  - Ali et al. (2026): the text gives the weights 0.188 (collaborative learning), 0.170 (contextual training) and 0.153 (gamification elements). The factor codes are not the same in all parts of the paper (for example, collaborative learning is DTW2 in Table 1 but DTW7 in the list of factors). The matrix uses the names and weights from the results text.
  - Return on investment: the words "ROI", "return on investment" or "payback" appear only in Alam et al. (2026) (5 times) and 0 times in the other six papers (text search in `pdf_text/`).

## Phase 4 – Synthesis (2 Dec 2026)

- `synthesis.md` written: source matrix (7 papers), 4 points of disagreement, 3 research gaps, draft paragraph (version 2), APA 7 references. All numbers were checked in the PDF text (Decision 19).
- APA 7 data (authors, volume, issue, pages) come from Crossref. Guerrazzi et al. (2024) has no volume or pages in Crossref and is cited as "Advance online publication".
- Paperpal (free plan, edit.paperpal.com): the 200-word draft was pasted. Grammar panel: 16 suggestions in 7 sentences before the rewrite. "Rewrite > Make Academic" was run in two parts (99 and 101 words), because the free plan allows at most 150 words per run; 2 of 5 daily uses were used. After the rewrite, the Grammar panel showed 1 suggestion, which was accepted.
- Decision 20: one manual correction after Paperpal in sentence 8 (see `synthesis.md`, section 6), because the Paperpal version could be read as if Alam et al. had counted the other six papers. Paperpal also changed the spelling to American English (centers, organizational) and uses some words above B2 level ("albeit", "conversely"). The polished text is kept as Paperpal produced it, apart from sentence 8; the draft and the polished version are both shown in the dashboard.
- Screenshots: `evidence/paperpal_make_academic.jpg`, `evidence/paperpal_grammar.jpg`.

## Phase 5 – Dashboard (2 Dec 2026)

- `index.html` is built by `py scripts/build_dashboard.py` from `scripts/dashboard_template.html` and `clean_dataset.json`. It is one file; Tailwind CSS and Chart.js are loaded from a CDN.
- Content: 5 KPI cards, search string and exclusion rules, PRISMA funnel (415 > 413 > 390 > 169 > 81 > 73 > 7), papers per year (found and included), research method of the 7 full-text papers, open access (56 open, 17 closed), top journals, tool evidence, source matrix, 4 disagreements, 3 research gaps, synthesis paragraph (draft and Paperpal version), table of all 73 papers with search, 3 filters, a full-text switch and sorting, APA 7 references.
- Decision 21: the method doughnut shows only the 7 papers read in full text. The method of the other 66 papers was not coded, so no method chart is shown for them.
- The two citation-mapping papers were checked again in Crossref for the reference list (Coelho et al., 2021, vol. 153, article 107094; Le & Fan, 2024, vol. 187, article 109768).
- Local test (2 Dec 2026): no console errors; type filter "review" shows 3 of 73; full-text switch shows 7 of 73; reset shows 73 of 73; no horizontal page scroll at 1024 px.
