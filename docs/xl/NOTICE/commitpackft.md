# CommitPackFT

- Source: BigCode, CommitPackFT (Muennighoff et al., OctoPack, 2023), https://huggingface.co/datasets/bigcode/commitpackft
- Copy used: Hugging Face `bigcode/commitpackft`, commit fc56fe33c030c6daa414c2b112c932b8eed085e6, the per-language
  files `data/<language>/data.jsonl` listed in `xl/sources/commitpackft.py`.
- Licence id in rows: `license: MIT` (dataset card). Each record carries its repository's licence; only MIT,
  Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC and CC0-1.0 records are used and that licence is the row's
  `content_license`. Code and commit messages belong to the repositories' authors.
- Attribution: "Contains data from CommitPackFT by BigCode (MIT), https://huggingface.co/datasets/bigcode/commitpackft;
  code and commit messages belong to the listed repositories and their contributors under each repository's licence."
- Changes: the unified diff is computed from the before/after file contents; in ENG-5, identifiers that also occur
  in the diff are replaced by `<identifier>` in the message options.
- Removal route: open an issue on the LDM Decision Bench repository naming the row id or the commit sha; the row is
  removed in the next corpus version.
- XL processing: diffs under 120 or over 6,000 characters and records matching gate G10's PII or live-credential
  patterns are dropped.
