# CrossWOZ

- Source: Zhu et al., CrossWOZ: A Large-Scale Chinese Cross-Domain Task-Oriented Dialogue Dataset (TACL 2020);
  https://github.com/thu-coai/CrossWOZ
- Copy used: raw.githubusercontent.com, commit df82c9fdff91b9b130f2d6b89110d3870ba6260e: `data/crosswoz/train.json.zip`,
  `val.json.zip`, `test.json.zip` and `data/crosswoz/database/{hotel,restaurant,attraction}_db.json`.
- Licence id in rows: `Apache-2.0`. The repository's LICENSE (read at the pinned commit) is the Apache License 2.0
  and covers the repository contents including the data.
- Attribution: "CrossWOZ, Tsinghua University CoAI group, Apache License 2.0."
- Removal route: open an issue at https://github.com/thu-coai/CrossWOZ ; a row is removed from LDM Decision Bench by a
  new corpus version.
- XL processing: dialogues are crowd-written Wizard-of-Oz role play. Venue names of the decision's domain are masked;
  the conversation is cut before the decision turn; venue tables show the name and the constrained attributes only
  (no phone numbers or addresses). Rows whose text matches the PII patterns of gate G10 are dropped. Changes:
  truncation and masking only.
