# PhiUSIIL Phishing URL Dataset

- Source: Prasad, A. & Chandra, S. (2024). PhiUSIIL Phishing URL (Website) [Dataset]. UCI Machine Learning
  Repository, dataset 967. https://doi.org/10.1016/j.cose.2023.103545 ;
  https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
- Copy used: https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip, pinned by raw sha256
  in sources.lock.json (fetched 2026-10-09).
- Licence id in rows: `CC-BY-4.0` ("This dataset is licensed under a Creative Commons Attribution 4.0 International
  (CC BY 4.0) license", UCI dataset page, read 2026-10-09).
- Attribution: "Contains data from the PhiUSIIL Phishing URL Dataset by Arvind Prasad and Shalini Chandra
  (CC BY 4.0), UCI Machine Learning Repository."
- Changes: URLs are defanged (hxxp scheme, [.] in host names) and never fetched; page titles mis-decoded as cp1252
  are repaired; only a subset of page-structure features is shown; derived similarity scores are not shown.
- Removal route: open an issue on the LDM Decision Bench repository naming the row id or the dataset FILENAME; the row
  is removed in the next corpus version.
- XL processing: URLs or titles over 300 characters and rows matching gate G10's PII or credential patterns are
  dropped. Label provenance is not documented by the dataset (known limitation).
