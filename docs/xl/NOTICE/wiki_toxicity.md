# Wikipedia toxicity subtypes (English)

- Source: Jigsaw Toxic Comment Classification Challenge (English Wikipedia talk-page comments; Wulczyn, Thain and
  Dixon, "Ex Machina: Personal Attacks Seen at Scale", WWW 2017), the English config of TFDS
  `wikipedia_toxicity_subtypes`.
- Copy used: Hugging Face redistribution thesofakillers/jigsaw-toxic-comment-classification-challenge, commit
  50f3c926ec8c07b440cb17b55d8cd80e8484497e, file `train.csv`.
- Licence ids in rows: dataset `CC0-1.0`; comment text `CC-BY-SA-3.0` (Wikipedia talk-page contributions; TFDS
  describes the text as CC0 too, the CC-BY-SA notice is kept as the conservative reading).
- Attribution: "Comment text from English Wikipedia talk pages, CC BY-SA 3.0 (https://creativecommons.org/licenses/
  by-sa/3.0/); labels from the Jigsaw Toxic Comment Classification Challenge, CC0." Rows built from this text are
  shared under the same licence (share-alike).
- Removal route: open a discussion on the Hugging Face dataset page; a row is removed from LDM Decision Bench by a new
  corpus version.
- XL processing (SAF-7): only comments labelled toxic with exactly one of obscene, threat, insult, identity hate are
  used; text shown as is (trimmed); comments shorter than 20 or longer than 4,000 characters, or matching gate G10's PII
  patterns, are dropped. The comments are offensive by nature: they are the data being classified.
