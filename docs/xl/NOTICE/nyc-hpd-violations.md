# NYC HPD Housing Maintenance Code Violations (REC-1, REC-6)

- Source: NYC Department of Housing Preservation and Development (HPD), "Housing Maintenance Code Violations", NYC
  Open Data dataset wvxf-dwi5,
  https://data.cityofnewyork.us/Housing-Development/Housing-Maintenance-Code-Violations/wvxf-dwi5
- Version used: SODA API query run 2026-10-09 (URL in `xl/sources/nyc_hpd_violations.py`): notices of violation
  issued 2024-01-02 to 2024-01-19, ordered by violation id, first 50,000 rows; the response is snapshotted and pinned
  by sha256 in `sources.lock.json`.
- Licence id in rows: `LicenseRef-NYC-HPD-public-record`. The dataset has no licence field. NYC Administrative Code
  section 23-502(d) requires city public data sets to be available "without any registration requirement, license
  requirement or restrictions on their use", and allows the City to ask third parties to identify the source and
  version and describe modifications (this notice). Flagged for AE: municipal data is not on the spec's licence list
  by name, and the nyc.gov terms-of-use page could not be read from the build network (403).
- Attribution: "Data: NYC Department of Housing Preservation and Development, via NYC Open Data (dataset wvxf-dwi5,
  query of 2026-10-09). Modified for LDM Decision Bench as described below."
- Removal route: open an issue in this repository; the row is removed in the next corpus version.
- Modifications: only the violation description, story, class and rent-impairing fields are used. Code section
  citations and order numbers in the description are replaced by "[code section]"/"[code]" (they determine the
  class). Address, house number, street, zip, apartment field, block, lot, BIN/BBL, coordinates, registration and
  building ids are dropped. Exact repeats of a description are kept once per task.
