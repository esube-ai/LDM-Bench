# TED (Tenders Electronic Daily), csv subset

- Source: Publications Office of the European Union / European Commission, "Tenders Electronic Daily (TED) (csv
  subset) - public procurement notices", https://data.europa.eu/data/datasets/ted-csv
- Copy used: distribution "TED - Contract award notices 2019",
  https://data.europa.eu/api/hub/store/data/ted-contract-award-notices-2019.zip (`export_CAN_2019.csv`), pinned by
  its sha256 in sources.lock.json.
- Licence id in rows: `LicenseRef-EU-Commission-Decision-2011-833`. The portal metadata marks this distribution
  "European Commission reuse notice"; the Commission's reuse policy (Commission Decision 2011/833/EU) authorises
  reuse, commercial or not, with acknowledgement of the source (decision D2). The portal's legal notice was read on
  2026-10-09.
- Attribution: "Source: TED - Tenders Electronic Daily, (c) European Union, https://ted.europa.eu ; csv subset via
  data.europa.eu. Changes were made (selection and truncation)."
- Removal route: Publications Office of the EU (op-copyright@publications.europa.eu); a row is removed from
  LDM Decision Bench by a new corpus version.
- XL processing: only the contract title, the type of contract, the buyer's main activity and country are shown;
  buyer and winner names, addresses and identifiers are dropped; titles containing a CPV code or matching gate G10's
  PII patterns are dropped.
