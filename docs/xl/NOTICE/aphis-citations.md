# APHIS Animal Welfare Act inspection citations (Data Liberation Project)

- Source: APHIS Inspection Report Scraper by the Data Liberation Project and Big Local News,
  https://github.com/data-liberation-project/aphis-inspection-reports, which collects the inspection reports USDA
  APHIS Animal Care publishes in its public search tool.
- Copy used: `data/combined/inspections-citations.csv` and `data/combined/inspections.csv` at commit
  a24e773743182f8fec22a342d423b0451caf87e9 (raw.githubusercontent.com).
- Licence ids in rows: dataset `CC-BY-SA-4.0` (README 'Licensing', read 2026-10-09: "The raw data files (in
  data/fetched) and PDFs are public domain. All other data files are available under Creative Commons' CC BY-SA 4.0
  license terms"; code MIT); content `LicenseRef-US-Government-Work` (the narratives and section titles are written
  by USDA inspectors in official inspection reports). Share-alike: rows built from these files carry CC BY-SA 4.0.
- Attribution: "APHIS inspection data collected by the Data Liberation Project and Big Local News
  (github.com/data-liberation-project/aphis-inspection-reports), from USDA APHIS Animal Care inspection reports."
- Removal route: corrections to the parsed data go to the Data Liberation Project (repository issues); a row is
  removed from LDM Decision Bench by a new corpus version.
- XL processing: AGR-3 and AGR-4 use disjoint inspections (hash of the report id); licensee and site names are
  replaced by "[licensee]"; the end-of-report trailer (exit briefing, inspector lines) is cut; e-mail and phone
  strings become placeholders; citations whose narrative states the section number (AGR-3) or a severity word
  (AGR-4) are dropped; the cited code is hidden in both tasks, the section title is shown only in AGR-4, and the
  severity kind and repeat flag are never shown.
