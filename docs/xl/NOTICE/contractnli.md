# ContractNLI

- Source: Koreeda and Manning, "ContractNLI: A Dataset for Document-level Natural Language Inference for Contracts",
  Findings of EMNLP 2021, https://stanfordnlp.github.io/contract-nli/
- Copy used: https://stanfordnlp.github.io/contract-nli/resources/contract-nli.zip (Last-Modified 2022-02-11),
  pinned by sha256 in sources.lock.json; files `train.json`, `dev.json`, `test.json`.
- Licence: CC-BY-4.0 (dataset page: "Our dataset is released under CC BY 4.0"; the Hitachi America Terms and
  Conditions of Use defer to the CC BY 4.0 licence), kept on every row (`license`). Only documents of type
  `sec-text`/`sec-html` (NDAs filed on SEC EDGAR) are used: `content_license` LicenseRef-SEC-dissemination (source:
  U.S. Securities and Exchange Commission).
- Attribution: "Contains data from ContractNLI (Koreeda and Manning, 2021), CC BY 4.0. Changes: SEC documents only;
  one hypothesis and one excerpt of the NDA per row."
- Removal route: a row is removed by a new corpus version on request; copyright notices for the dataset go to
  Hitachi America, Ltd. as described on the dataset page.
- XL processing: web-sourced (`search-pdf`) documents are excluded; excerpts are cut at annotated span boundaries so
  they contain every evidence span of an Entailment or Contradiction label; e-mail and phone-shaped strings are
  replaced by placeholders.
