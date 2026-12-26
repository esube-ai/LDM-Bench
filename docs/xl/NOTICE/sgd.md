# Schema-Guided Dialogue (SGD)

- Source: Rastogi et al., Towards Scalable Multi-Domain Conversational Agents: The Schema-Guided Dialogue Dataset
  (AAAI 2020); https://github.com/google-research-datasets/dstc8-schema-guided-dialogue
- Copy used: raw.githubusercontent.com, commit e852981ae34990f4358979625854259302feaa78: `train/schema.json`,
  `train/dialogues_001.json` to `_127.json`, `dev/schema.json`, `dev/dialogues_001.json` to `_020.json`,
  `test/schema.json`, `test/dialogues_001.json` to `_034.json`.
- Licence id in rows: `CC-BY-SA-4.0`. The README states "The SGD and SGD-X datasets are released under CC BY-SA 4.0"
  and LICENSE.txt is the CC BY-SA 4.0 legal code (both read at the pinned commit).
- Attribution: "Schema-Guided Dialogue Dataset, Google Research, CC BY-SA 4.0." Rows derived from SGD are shared
  under CC BY-SA 4.0 (share-alike).
- Removal route: open an issue at https://github.com/google-research-datasets/dstc8-schema-guided-dialogue ; a row
  is removed from LDM Decision Bench by a new corpus version.
- XL processing: travel and hospitality dialogues only; conversation cut at the decision turn; rows whose text
  matches the PII patterns of gate G10 (e.g. phone-number-shaped strings) are dropped. Changes: truncation only.
