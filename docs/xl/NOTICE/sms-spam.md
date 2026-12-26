# SMS Spam Collection v.1

- Source: Almeida, Gomez Hidalgo and Yamakami, SMS Spam Collection v.1; UCI Machine Learning Repository dataset 228,
  https://archive.ics.uci.edu/dataset/228/sms+spam+collection (DOI 10.24432/C5CC84)
- Copy used: https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip (file `SMSSpamCollection`),
  pinned by its sha256 in sources.lock.json.
- Licence id in rows: `CC-BY-4.0`. The UCI dataset page states the dataset is licensed under CC BY 4.0; the corpus
  readme states it "is provided for free and with no limitations" except copyright notice and a warranty disclaimer
  (copyright Tiago A. Almeida and Jose Maria Gomez Hidalgo). Messages come from the Grumbletext forum (spam), the NUS
  SMS Corpus (volunteers told their messages would be made public), Caroline Tagg's PhD thesis and the SMS Spam
  Corpus v.0.1 Big.
- Attribution: "SMS Spam Collection v.1, T. A. Almeida and J. M. Gomez Hidalgo, via the UCI Machine Learning
  Repository, CC BY 4.0."
- Removal route: contact the UCI Machine Learning Repository (https://archive.ics.uci.edu/contact) or the corpus
  authors; a row is removed from LDM Decision Bench by a new corpus version.
- XL processing: digit runs of seven or more digits are replaced by "[number]" (personal and recipients' phone
  numbers); HTML entities are unescaped; messages matching gate G10's PII patterns are dropped.
