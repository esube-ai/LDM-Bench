# CaseHOLD (LexGLUE configuration)

- Source: Zheng, Guha, Anderson, Henderson and Ho, "When Does Pretraining Help? Assessing Self-Supervised Learning
  for Law and the CaseHOLD Dataset of 53,000+ Legal Holdings", ICAIL 2021 (https://github.com/reglab/casehold);
  distributed in LexGLUE (Chalkidis et al., ACL 2022).
- Copy used: https://huggingface.co/datasets/coastalcph/lex_glue at commit c23fdff1a6bf74e0e1a71cb86f1e781d37da888c,
  file `case_hold/train-00000-of-00001.parquet`.
- Licence: CC-BY-4.0 (LexGLUE card licence; the CaseHOLD repository, commit daea97c, is Apache-2.0, also
  permissive), kept on every row (`license`). The citing contexts and holdings are text of US court opinions from the
  Harvard Caselaw Access Project; court opinions are not subject to copyright (government edicts doctrine), so
  `content_license` is LicenseRef-Public-Domain.
- Attribution: "Contains data from CaseHOLD (Zheng, Guha et al., 2021) via LexGLUE, CC BY 4.0. Changes: names of
  private parties masked."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: names of private parties are masked by code (caption words in "X v. Y" / "In re X" citations
  other than institutional words, and capitalised words never seen in lower case in the corpus) as [Name-n] in the
  context and the holdings. Masking is word-list and corpus-frequency based: a surname that is also a common English
  word and appears outside a citation caption can remain. Rows matching the PII patterns of gate G10 are dropped.
