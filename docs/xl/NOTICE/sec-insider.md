# SEC Insider Transactions data sets

- Source: U.S. Securities and Exchange Commission, Insider Transactions Data Sets (Forms 3, 4 and 5),
  https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets. Quarterly files used are named
  in `sources.lock.json` with their sha256.
- Licence id: `LicenseRef-SEC-dissemination` ("Information presented on sec.gov is considered public information and
  may be copied or further distributed by users of the web site without the SEC's permission"). Source: U.S.
  Securities and Exchange Commission. No SEC seal or logos are used.
- Attribution: "Data from the SEC Insider Transactions Data Sets (U.S. Securities and Exchange Commission)."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: the transaction code is removed from the row and literal code mentions are stripped from
  footnotes and remarks; reporting persons' names, addresses and signatures are not shown.
