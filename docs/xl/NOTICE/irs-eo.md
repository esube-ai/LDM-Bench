# IRS exempt-organization records (TEOS e-file XML and EO Business Master File)

- Source: Internal Revenue Service. Form 990 Series Downloads (TEOS e-file XML),
  https://www.irs.gov/charities-non-profits/form-990-series-downloads ; Exempt Organizations Business Master File
  Extract, https://www.irs.gov/charities-non-profits/exempt-organizations-business-master-file-extract-eo-bmf
  (field list: https://www.irs.gov/pub/foia/ig/tege/eo-info.pdf, January 2026).
- Copies used: `https://apps.irs.gov/pub/epostcard/990/xml/2024/2024_TEOS_XML_01A.zip` (Last-Modified 2025-03-06)
  and the BMF state extracts `eo_ca.csv`, `eo_ny.csv`, `eo_pa.csv`, `eo_fl.csv`, `eo_il.csv`, `eo_tx.csv` as of
  2026-09-07 (monthly files, snapshotted on first fetch), all pinned by sha256 in sources.lock.json.
- Licence id in rows: `LicenseRef-IRS-public-record` (decision D3). Return content (mission and program
  descriptions) is written by the filing organisations and made public by the IRS under IRC 6104; the NTEE code is
  an IRS record. Neither page states terms of use.
- Attribution: "Data from IRS Form 990-series e-file returns and the IRS Exempt Organizations Business Master File
  Extract."
- Removal route: an organisation can ask for a row to be removed; a row is removed by a new corpus version.
- XL processing: only mission statements, up to three program-service descriptions, form type and tax year are
  shown; names, addresses, EINs, officers and amounts are not shown. E-mail and phone-shaped strings are replaced
  by placeholders and texts still matching the PII patterns of gate G10 are dropped. Organisations with no NTEE code
  or the Z (unknown) group are dropped.
