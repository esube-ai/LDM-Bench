# CUAD v1 (Contract Understanding Atticus Dataset)

- Source: Hendrycks, Burns, Chen and Ball, "CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review",
  NeurIPS 2021 Datasets and Benchmarks; The Atticus Project, https://www.atticusprojectai.org/cuad
- Copy used: https://huggingface.co/datasets/theatticusproject/cuad at commit
  a3c393f5d103fd0c516374e4fdff676c8176dcb1, file `CUAD_v1/CUAD_v1.json`.
- Licence: CC-BY-4.0 (dataset card), kept on every row (`license`). Contract text is SEC filing text (exhibits on
  EDGAR): `content_license` LicenseRef-SEC-dissemination (information on sec.gov may be copied or further
  distributed without the SEC's permission; source: U.S. Securities and Exchange Commission).
- Attribution: "Contains data from CUAD v1 (The Atticus Project), CC BY 4.0. Changes: excerpts cut from the
  contracts around labelled spans; category definitions shown as options."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: the Parties, Document Name, Agreement Date and Effective Date categories are not used; e-mail
  addresses and phone-shaped numbers are replaced by placeholders and excerpts still matching the PII patterns of
  gate G10 are dropped; PDF-extraction spacing is collapsed.
