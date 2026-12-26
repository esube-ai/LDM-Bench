# PMC Open Access articles (NLM PMC Article Datasets on AWS)

- Source: NIH NLM NCBI PubMed Central (PMC) Article Datasets - Full-Text Biomedical and Life Sciences Journal
  Articles on AWS, accessed 2026-10-09 from https://registry.opendata.aws/ncbi-pmc (bucket `pmc-oa-opendata`).
- Copy used: article versions listed by four ListObjectsV2 queries (start-after PMC10500000, PMC10600000,
  PMC10700000, PMC10800000; snapshotted, records hash pinned), up to 2,400 article XML files chosen in hash order,
  each pinned by its PMCID and version (`PMCxxxxxxx.N/PMCxxxxxxx.N.xml`), and for SCI-5 the figure image files of the
  same article versions.
- Licence id in rows: the article's own licence, read from the JATS `<license>` element: `CC0-1.0`, `CC-BY-2.0`,
  `CC-BY-2.5`, `CC-BY-3.0`, `CC-BY-4.0`, `CC-BY-SA-3.0` or `CC-BY-SA-4.0`. Articles under any NC or ND licence, or
  without a Creative Commons licence URL, are dropped. Reference entries are bibliographic facts.
- Attribution: "Data from the NLM PubMed Central (PMC) Article Datasets (https://registry.opendata.aws/ncbi-pmc)";
  each row names its PMCID, version, publication date and licence in its provenance. Rows may not reflect the
  most current version of an article held by NLM. NLM does not endorse LDM Decision Bench.
- Removal route: PMC article questions go to NLM (https://pmc.ncbi.nlm.nih.gov/about/contact/); a row is removed
  from LDM Decision Bench by a new corpus version.
- XL processing: SCI-6 passages mask one single-reference citation marker and show other markers as [ref];
  SCI-5 drops captions that mention reproduction, adaptation, permission, copyright, patients, photographs or cases,
  and case reports, and removes figure labels from captions; SCI-4 shows one sentence with its test result and drops
  results reported with one-tailed tests, multiple-comparison corrections or non-parametric tests. Text matching the
  PII patterns of gate G10 is dropped.
