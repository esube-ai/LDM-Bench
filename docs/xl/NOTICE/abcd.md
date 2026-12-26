# ABCD: Action-Based Conversations Dataset (ASAPP)

- Source: Chen, Chen, Yang, Lin and Yu, "Action-Based Conversations Dataset: A Corpus for Building More In-Depth
  Task-Oriented Dialogue Systems", NAACL 2021. https://github.com/asappresearch/abcd
- Copy used: commit 6b8700ce67c6b37b062dd7a60abc76d7ef832a97, files `data/abcd_v1.1.json.gz`, `data/guidelines.json`
  and `data/ontology.json`, fetched from raw.githubusercontent.com.
- Licence id in rows: `MIT`. The repository's LICENSE file is the MIT License, "Copyright (c) 2021 ASAPP Research",
  and covers the data files in the repository.
- Attribution and notice: "ABCD (c) 2021 ASAPP Research, MIT License. Permission is hereby granted, free of charge,
  to any person obtaining a copy of this software and associated documentation files ... THE SOFTWARE IS PROVIDED
  'AS IS', WITHOUT WARRANTY OF ANY KIND." (full text: https://github.com/asappresearch/abcd/blob/6b8700ce67c6b37b062dd7a60abc76d7ef832a97/LICENSE)
- Removal route: ASAPP via the upstream repository; a row is removed from LDM Decision Bench by a new corpus version.
- XL processing: the delexicalised text ABCD ships is used (e-mails, phones, usernames, order ids appear as
  placeholders); scenario e-mail, phone, address and account fields are never shown; dialogues are split between
  SUP-4 and SUP-5 by a hash of the conversation id so no dialogue feeds both.
