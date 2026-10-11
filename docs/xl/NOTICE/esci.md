# Shopping Queries Dataset (ESCI)

- Source: Amazon Science, Shopping Queries Dataset (ESCI), https://github.com/amazon-science/esci-data
  (Reddy et al., arXiv:2206.06588).
- Copy used: Hugging Face `tasksource/esci` (the upstream examples and products files joined), commit
  8113b17a5d4099e20243282c926f1bc1a08a4d13, file `data/test-00000-of-00004-d48474212b95f33b.parquet`.
- Licence id in rows: `Apache-2.0`. The upstream repository's LICENSE (read at commit 7916cdf) is the Apache License
  2.0 and its README states "This project is licensed under the Apache-2.0 License"; the queries, product texts and
  ESCI labels are released together under it. The mirror's card also states apache-2.0.
- Attribution: "Contains the Shopping Queries Dataset (ESCI) by Amazon Science, licensed under the Apache License
  2.0." Changes: product texts are HTML-stripped and truncated; options are assembled per query.
- Removal route: open an issue at https://github.com/amazon-science/esci-data ; a row is removed from Decision Bench
  XL by a new corpus version.
- XL processing: COM-1 shows one judged product per query (query, title, brand, colour, bullets truncated to 1,200
  characters, description to 800); COM-4 shows compact product cards (title, brand, colour) of the products judged
  for one query. Rows matching the PII patterns of gate G10 are dropped.
