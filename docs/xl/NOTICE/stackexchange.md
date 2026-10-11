# Stack Exchange Data Dump (Server Fault, Japanese Stack Overflow)

- Source: Stack Exchange Data Dump, release 2024-04-02, archive.org item `stackexchange`
  (https://archive.org/details/stackexchange), uploaded by Stack Exchange, Inc. This is the last release before the
  July 2024 change; later dumps (behind a login, with terms restricting LLM and commercial use) are not used.
- Copy used: `serverfault.com.7z` (sha1 d9e7c0987f9e11c44d279aa95e1345f8563b1f81) and `ja.stackoverflow.com.7z`
  (sha1 9585321d29a7c7f3ed4a79e5de4bb7b7281c3475) from https://archive.org/download/stackexchange/.
- Licence id in rows: the post's own licence from the dump's `ContentLicense` field, `CC-BY-SA-3.0` or
  `CC-BY-SA-4.0` ("All user content contributed to the Stack Exchange network is cc-by-sa licensed"; the version
  depends on when the post was contributed). A row is built only when the question and all its answers carry the
  same licence; posts under CC BY-SA 2.5 are not used. These rows are share-alike: derivative works of them must be
  shared under the same licence.
- Attribution (required by Stack Exchange for CC BY-SA reuse): each row's `source.attribution` holds the question URL
  (https://serverfault.com/q/<id> or https://ja.stackoverflow.com/q/<id>), and for the question and every answer the
  author's display name and profile URL (https://<site>/users/<id>). Any display of a row must show "Content from
  Server Fault / Stack Overflow (Stack Exchange Network)", link the question, and name and link the authors.
- Removal route: Stack Exchange (https://stackexchange.com/legal) or the post's author; a row is removed from Decision
  Bench XL by a new corpus version.
- XL processing: post HTML converted to plain text (code kept, images replaced by [image]); vote counts, the
  accepted-answer mark, dates and user names are never shown in the evidence or options; rows whose text matches the
  PII or credential patterns of gate G10 are dropped.
