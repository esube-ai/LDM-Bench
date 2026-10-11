# LEDGAR (LexGLUE release)

- Source: Tuggener, von Daeniken, Peetz and Cieliebak, "LEDGAR: A Large-Scale Multi-label Corpus for Text
  Classification of Legal Provisions in Contracts", LREC 2020; as packaged in Chalkidis et al., "LexGLUE: A Benchmark
  Dataset for Legal Language Understanding in English", ACL 2022.
- Copy used: Zenodo record 5529774 (LexGLUE, published 2021-09-27), file `ledgar.jsonl` (63,416,947 bytes, md5
  1db4936e68a09b1af2735e6206750b42), https://zenodo.org/records/5529774/files/ledgar.jsonl; raw and records hashes
  pinned in `sources.lock.json`.
- Licence: CC-BY-4.0, the licence stated on the Zenodo record (metadata `rights`: cc-by-4.0, read 2026-10-10 from
  /records/5529774/export/json). The original LEDGAR release (drive.switch.ch link in the paper and in
  github.com/dtuggener/LEDGAR_provision_classification) states no licence; the LexGLUE Hugging Face card lists
  cc-by-4.0 with "More Information Needed" in its licensing section. Provision text is SEC EDGAR filing text:
  `content_license` LicenseRef-SEC-dissemination (information on sec.gov may be copied or further distributed without
  the SEC's permission; source: U.S. Securities and Exchange Commission).
- Attribution: "Contains data from LEDGAR (Tuggener et al. 2020) in the LexGLUE release (Chalkidis et al. 2021,
  Zenodo record 5529774), CC BY 4.0. Changes: provisions sampled; label names shown as options."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: provisions under 15 words or over 4,000 characters, duplicate texts and provisions matching the
  PII patterns of gate G10 are dropped; at most 95 provisions per label enter the pool; rows whose gold is the
  evidence-overlap pick are kept for a hashed 35% (gate G6).
