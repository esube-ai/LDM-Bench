# NusaX-Senti (IndoNLP)

- Source: NusaX, a parallel sentiment dataset for 10 Indonesian local languages, https://github.com/IndoNLP/nusax
  (Winata et al., EACL 2023).
- Copy used: `datasets/sentiment/<language>/{train,valid,test}.csv` for acehnese, balinese, banjarese, buginese,
  javanese, madurese, minangkabau, ngaju, sundanese and toba_batak at commit
  75b0be5d982348332509f296e10d9bf9cb66d60f (raw.githubusercontent.com).
- Licence id in rows: `CC-BY-SA-4.0`. The repository README ('License', read 2026-10-09) says "The dataset is
  licensed with CC-BY-SA, and the code is licensed with Apache-2.0"; the authors' Hugging Face card
  (indonlp/NusaX-senti) gives the version, cc-by-sa-4.0. Share-alike: rows carry CC BY-SA 4.0.
- Attribution: "NusaX-Senti (Winata et al., 2023), IndoNLP, CC BY-SA 4.0."
- Removal route: issues on the NusaX repository; a row is removed from LDM Decision Bench by a new corpus version.
- XL processing: each parallel item is used in one language only (hash of the item id); Indonesian and English
  versions are not used; the text is shown unchanged with the language name; rows whose text trips the PII
  patterns of gate G10 are dropped.
