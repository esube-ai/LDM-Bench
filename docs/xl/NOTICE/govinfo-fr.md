# Federal Register daily issues via GovInfo (GOV-2)

- Source: Office of the Federal Register (NARA) and U.S. Government Publishing Office, Federal Register, daily issue
  XML from the GovInfo Bulk Data Repository, https://www.govinfo.gov/bulkdata/FR
- Copy used: 48 issues of 2023 and 2024 (`DAYS` in `xl/sources/govinfo_fr.py`), fetched 2026-10-09 and pinned by
  sha256 in `sources.lock.json`.
- Licence id in rows: `LicenseRef-US-Government-Work`. Federal Register documents are works of the U.S. Government
  (17 USC 105); GovInfo's Public Domain & Copyright Notice (read 2026-10-09) says public documents can generally be
  reprinted without legal restriction. No NARA/OFR logo or seal is reproduced.
- Attribution: "Federal Register, Office of the Federal Register and U.S. Government Publishing Office, via GovInfo."
- Removal route: open an issue in this repository; the row is removed in the next corpus version.
- XL processing: agency, contact, address and signature blocks are dropped; agency names and acronyms of the offered
  options and the parent department, e-mail addresses, URLs, phone numbers, docket numbers and CFR title numbers are
  masked; rows where code still finds an option's name or acronym are dropped. Personal names in contact and
  signature blocks never reach the rows.
