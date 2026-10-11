# SEC EDGAR filings

- Source: U.S. Securities and Exchange Commission, EDGAR (https://www.sec.gov/edgar), filings read from the EDGAR
  archive by accession number and found with EDGAR full-text search (efts.sec.gov). Every file is named in
  `sources.lock.json` with its sha256.
- Licence id: `LicenseRef-SEC-dissemination` ("Information presented on sec.gov is considered public information and
  may be copied or further distributed by users of the web site without the SEC's permission"). Source: U.S.
  Securities and Exchange Commission. No SEC seal or logos are used. Filing text is written by the filing companies.
- Attribution: "Contains text from SEC EDGAR filings (U.S. Securities and Exchange Commission)."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: primary documents only (no exhibits); cover pages, item headings, sentences naming item numbers and
  signature blocks are removed.
