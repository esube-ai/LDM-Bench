# MultiWOZ 2.2 and the MultiWOZ venue databases

- Source: Budzianowski et al., MultiWOZ (EMNLP 2018); Zang et al., MultiWOZ 2.2 (NLP4ConvAI 2020);
  https://github.com/budzianowski/multiwoz
- Copy used: raw.githubusercontent.com, commit fe0c8e65cfcd8462bd33c86e35f21addc84ca82b: `data/MultiWOZ_2.2/train/
  dialogues_001.json` to `_006.json`, `dev/dialogues_001.json`, `dev/dialogues_002.json`, `test/dialogues_001.json`,
  `test/dialogues_002.json`, and `db/restaurant_db.json`, `db/hotel_db.json`, `db/attraction_db.json`.
- Licence id in rows: `MIT`. The repository's LICENSE (read at the pinned commit) is the MIT License, Copyright (c)
  2019 Pawel Budzianowski, and covers the repository contents including the data.
- Attribution: "MultiWOZ 2.2, Copyright (c) 2019 Pawel Budzianowski, MIT License."
- Removal route: open an issue at https://github.com/budzianowski/multiwoz ; a row is removed from LDM Decision Bench
  by a new corpus version.
- XL processing: dialogues are crowd-written Wizard-of-Oz role play (no real guests). Venue names are masked in the
  conversation; only the conversation up to the last constraint change is shown; venue tables keep name and the
  database constraint attributes only (no phone numbers, postcodes or addresses).
