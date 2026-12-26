# EDGAR-CORPUS and SEC EDGAR filer data

- Text: EDGAR-CORPUS, Loukas, Fergadiotis, Androutsopoulos and Malakasiotis, "EDGAR-CORPUS: Billions of Tokens Make
  The World Go Round", ECONLP 2021. Copy used: https://huggingface.co/datasets/eloukas/edgar-corpus at commit
  7e90f0f342569b35213445f809cfaf3b91f9964f (files 2018-2020 test.jsonl and validate.jsonl). Dataset licence:
  Apache-2.0 (dataset card). The Zenodo original (record 5528490) is CC-BY-4.0.
- Filer metadata: U.S. Securities and Exchange Commission, Financial Statement Data Sets (sub.txt, 2018q1 to
  2020q4), https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets, and the SEC SIC code
  list, https://www.sec.gov/search-filings/standard-industrial-classification-sic-code-list.
- Content licence id: `LicenseRef-SEC-dissemination`. SEC website dissemination policy: "Information presented on
  sec.gov is considered public information and may be copied or further distributed by users of the web site
  without the SEC's permission." Source: U.S. Securities and Exchange Commission (EDGAR). No SEC seal or logos are
  used. Filing text is written by the filing companies.
- Attribution: "Contains text from EDGAR-CORPUS (Loukas et al., 2021, Apache-2.0) and SEC EDGAR filings; source: U.S.
  Securities and Exchange Commission."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: passages drop paragraphs that cross-reference item numbers; company names are masked as [COMPANY]
  in COM-3 excerpts; passages matching gate G10 PII patterns are dropped.
