# openFDA Enforcement Reports (food recalls)

- Source: U.S. Food and Drug Administration, openFDA Food Enforcement Reports, https://open.fda.gov/apis/food/enforcement/
- Copy used: bulk file https://download.open.fda.gov/food/enforcement/food-enforcement-0001-of-0001.json.zip, export
  date 2026-10-06 (from https://api.fda.gov/download.json); rewritten weekly upstream, so the first fetch is
  snapshotted and pinned by sha256 in `sources.lock.json`.
- Licence id in rows: `CC0-1.0`. The openFDA Terms of Service (read 2026-10-09) state that content and data on
  openFDA are public domain under a CC0 1.0 Universal dedication unless otherwise noted. No GMDN content (device
  nomenclature, the only marked exception) is used.
- Attribution: "Data provided by the U.S. Food and Drug Administration (https://open.fda.gov)."
- Removal route: FDA corrects enforcement records at source; a row is removed from LDM Decision Bench by a new
  corpus version (open an issue in this repository).
- XL processing: food recalls only (drug and device records feed other tasks). Recalling firm name and address,
  recall number, status and classification fields are dropped; code info truncated to 400 characters; records
  matching gate G10 PII patterns are dropped; one product per recall event.
