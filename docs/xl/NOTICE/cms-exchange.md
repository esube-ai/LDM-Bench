# CMS Health Insurance Exchange Public Use Files (PY2025)

- Source: Centers for Medicare & Medicaid Services. (2024). 2025 Health Insurance Exchange Public Use Files (Plan
  Attributes PUF; Benefits and Cost Sharing PUF) [Data file and code book].
  https://www.cms.gov/marketplace/resources/data/public-use-files
- Copies used: `https://download.cms.gov/marketplace-puf/2025/plan-attributes-puf.zip` and
  `https://download.cms.gov/marketplace-puf/2025/benefits-and-cost-sharing-puf.zip` (Last-Modified 2025-08-12),
  pinned by sha256 in sources.lock.json.
- Licence id in rows: `LicenseRef-CMS-public-record` (decision D3): plan data submitted by issuers and published by
  CMS as free public downloads. The CMS Disclaimer-User Agreement (PY2026 version read 2026-10-09) puts no
  restriction on redistribution or commercial use; it states that data altered by a user may not be presented or
  referenced as CMS data.
- Attribution: "Derived from the CMS 2025 Health Insurance Exchange Public Use Files. This is not CMS data: plan
  attributes were selected and reformatted, and the gold answer was computed from the plan-reported Summary of
  Benefits and Coverage example amounts."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: individual-market medical plans (standard on-exchange variant) only; per row 3 to 8 plans of one
  state and metal level; the plan-reported SBC coverage-example amounts are withheld and used only to compute gold;
  rows with a tied lowest total are dropped.
