# QMSum (AMI and ICSI subsets)

- Source: QMSum, https://github.com/Yale-LILY/QMSum (Zhong et al., NAACL 2021).
- Copy used: commit 83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e, files `data/Product/jsonl/{train,val,test}.jsonl`
  (AMI meetings) and `data/Academic/jsonl/{train,val,test}.jsonl` (ICSI meetings). The Committee (parliamentary)
  subset is not used.
- Licence ids in rows: `MIT` (dataset: queries and answers written by QMSum annotators; LICENSE at the commit is the
  MIT License, Copyright (c) 2021 Yale-LILY) and `CC-BY-4.0` (content: the meeting transcripts come from the AMI
  and ICSI corpora, whose licence pages state CC BY 4.0 for the corpora and their annotations).
- Attribution: "QMSum by Yale-LILY (MIT License); transcripts from the AMI Meeting Corpus and the ICSI Meeting
  Corpus, licensed under CC BY 4.0." The MIT copyright and permission notice is retained by this file.
- Removal route: open an issue at https://github.com/Yale-LILY/QMSum ; a row is removed from LDM Decision Bench by a
  new corpus version.
- XL processing: transcripts are joined as "speaker: text" lines; rows whose transcript is estimated over 30,000
  tokens are not built; the missing_info variant cuts the turns QMSum marks as relevant to the query.
