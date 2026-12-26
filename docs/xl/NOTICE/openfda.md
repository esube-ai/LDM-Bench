# openFDA (U.S. Food and Drug Administration)

- Source: openFDA, https://open.fda.gov (Enforcement Reports for drug recalls; food recalls are used by SCL-4 under their own notice).
- Copy used: bulk file `drug/enforcement/drug-enforcement-0001-of-0001.json.zip` from https://download.open.fda.gov, export date
  2026-10-06 (as listed in https://api.fda.gov/download.json). The files are rewritten weekly, so the first fetch is
  snapshotted and the records hash is pinned in `sources.lock.json`.
- Licence id in rows: `CC0-1.0`. The openFDA Terms of Service and Data Licensing pages (read 2026-10-09) state that
  data on openFDA is public domain and made available with a Creative Commons CC0 1.0 Universal dedication unless
  otherwise noted. GMDN content (licensed separately) is not used.
- Attribution (requested, not required): "Data provided by the U.S. Food and Drug Administration
  (https://open.fda.gov)".
- Removal route: corrections go to FDA through openFDA (https://open.fda.gov/about/contact/); a row is removed from
  LDM Decision Bench by a new corpus version.
- XL processing: 'Not Yet Classified' records are dropped; one product per recall event; the recalling firm, its
  address, status and termination fields are not shown; long lot-code lists are truncated to 400 characters;
  records matching the PII patterns of gate G10 are dropped.
