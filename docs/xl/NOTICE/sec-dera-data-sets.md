# SEC Financial Statement (and Notes) data sets

- Source: U.S. Securities and Exchange Commission, Division of Economic and Risk Analysis, Financial Statement and
  Notes data sets (https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets) and
  Financial Statement data sets. Files used are named per quarter in `sources.lock.json` with their sha256.
- Licence id: `LicenseRef-SEC-dissemination`. "Information presented on sec.gov is considered public information and
  may be copied or further distributed by users of the web site without the SEC's permission." Source: U.S.
  Securities and Exchange Commission. No SEC seal or logos are used. The numbers are the filing companies' own XBRL
  data.
- Attribution: "Data from the SEC Financial Statement and Notes data sets (U.S. Securities and Exchange Commission)."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: tables are rendered by code from the filing's values with the filer's own line labels; company
  names are not shown; gold is computed by code from the same values (decision D4, `method: rule`).
