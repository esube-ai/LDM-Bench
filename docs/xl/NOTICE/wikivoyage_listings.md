# Wikivoyage listings (English)

- Source: Wikivoyage, the free worldwide travel guide, https://en.wikivoyage.org/ (Wikivoyage contributors).
- Copy used: Wikimedia dump of 2026-01-01, `enwikivoyage-20260101-pages-articles.xml.bz2` (127,666,504 bytes, md5
  6b86d1efcb1e87c8dfd330214b2657e7), https://dumps.wikimedia.org/enwikivoyage/20260101/; raw and records hashes
  pinned in `sources.lock.json`.
- Licence id in rows: `CC-BY-SA-4.0`. Wikivoyage:Copyleft (read 2026-10-10): "All written contributions to
  Wikivoyage are and must be licensed under Creative Commons Attribution-ShareAlike 4.0"; the dumps licence page
  (dumps.wikimedia.org/legal.html) allows reuse of dump content under the project licences. Share-alike: rows built
  from this text are distributed under CC BY-SA 4.0.
- Attribution: "From Wikivoyage (https://en.wikivoyage.org/), by Wikivoyage contributors, CC BY-SA 4.0. Changes:
  listing name masked; only the description is shown." Each row names the article and revision id in its
  provenance and links the revision in `source.url` (the contributor list is in that revision's history).
- Removal route: listings are edited by the Wikivoyage community; a row is removed from LDM Decision Bench by a new
  corpus version on request.
- XL processing: only listings whose template type matches the article section they sit in; listing name and
  alternative name replaced by "[name]"; address, phone, e-mail, web site, hours, price and coordinates never
  shown; wiki markup removed; descriptions under 15 words, over 2,500 characters, with URLs or e-mail-like text, or
  matching the PII patterns of gate G10 dropped; listings last edited on or after 2026-01-01 dropped.
