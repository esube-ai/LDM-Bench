# Splunk security_content

- Source: Splunk Threat Research Team, security_content, https://github.com/splunk/security_content
  (https://research.splunk.com/)
- Copy used: the non-deprecated `detections/**/*.yml` files at commit d84e86d7e2796c5f06c1373c6e9e532d1620dd78,
  fetched from raw.githubusercontent.com (path list in `xl/sources/_a2_data/splunk_detections_d84e86d.txt`).
- Licence id in rows: `Apache-2.0` (repository LICENSE, Apache License 2.0). The repository has no NOTICE file at
  the pinned commit.
- Apache-2.0 notice: Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).
  Distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND.
- Changes (Apache-2.0 section 4(b)): only the `search`, `type` and `data_source` fields are shown; the rule's own
  `<name>_filter` macro and every `*_filter` macro call are removed from the search, and ATT&CK ids in the search are
  replaced by `T____`. The rule name, description, analytic stories and tags are not shown.
- Option names come from MITRE ATT&CK: "(c) 2026 The MITRE Corporation. This work is reproduced and distributed with
  the permission of The MITRE Corporation." MITRE grants a non-exclusive, royalty-free license to use ATT&CK for
  research, development, and commercial purposes provided MITRE's copyright designation and this license are
  reproduced (see the mitre-attack NOTICE).
- Removal route: open an issue on the LDM Decision Bench repository naming the row id or detection id; the row is
  removed in the next corpus version.
