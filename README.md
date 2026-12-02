# Digital Twins for Warehouse and Logistics Operations – Literature Review

Assignment for the guest workshop of Prof. Ingars Eriņš in the course DE0750 Business Analytics (Riga Technical University).

**Dashboard:** open `index.html` or the GitHub Pages link of this repository.

## What is in this repository

| File | Content |
|------|---------|
| `index.html` | Single-file dashboard (Tailwind CSS and Chart.js from a CDN) |
| `clean_dataset.ris` | The 73 included papers, ready for Zotero |
| `prisma_log.md` | Every count and decision of the review, in the order they were made |
| `synthesis.md` | Source matrix, disagreements, research gaps, synthesis paragraph, references |
| `screening_decisions.csv` | Screening decision for each of the 413 unique records |
| `scripts/` | Python scripts that produced the dataset and the dashboard |

## Method in short

1. Search in OpenAlex (title and abstract, 2019–2026, articles and reviews, English): 415 records.
2. Duplicates removed: 2. Unique records: 413.
3. Screening with four written rules: 340 excluded, 73 included.
4. DOIs of the included papers checked with the Crossref API.
5. Seven papers read in full text and compared in a source matrix.

## Limitation

Only one database (OpenAlex) was searched. Papers that are indexed only in Scopus or Web of Science may be missing.
