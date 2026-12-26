# HelpSteer3 (preference subset)

- Source: NVIDIA, HelpSteer3 ("HelpSteer3-Preference", arXiv:2505.11475), Hugging Face nvidia/HelpSteer3,
  commit f6d145777bcbde96137596340fab89793acd1031, files `preference/train.jsonl.gz`, `preference/validation.jsonl.gz`.
- Licence ids in rows: dataset `CC-BY-4.0`; content `ODC-By-1.0` (the General and STEM prompts come from WildChat-1M,
  ODC-BY; responses from permissively licensed open models, released in HelpSteer3 under CC-BY-4.0).
- Attribution: "HelpSteer3, NVIDIA, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Prompts from
  WildChat-1M (Allen Institute for AI), ODC-BY 1.0 (https://opendatacommons.org/licenses/by/1-0/)." Changes: filtered,
  response 1 shown as A and response 2 as B.
- Removal route: open a discussion on the Hugging Face dataset page; a row is removed from LDM Decision Bench by a new
  corpus version.
- XL processing (AGT-5, decision D9): General and STEM domains only (Code and Multilingual use ShareGPT prompts,
  licence unclear); single-turn contexts only (multi-turn contexts contain model-written assistant turns); |overall
  preference| >= 2 with every annotator agreeing on the direction; PII-pattern matches dropped.
