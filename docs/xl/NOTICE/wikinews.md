# Wikinews

- Source: Wikinews, https://www.wikinews.org/ (English, French, Spanish and German editions).
- Copy used: Wikimedia dumps of 2026-10-01, `<lang>wikinews-20261001-pages-articles.xml.bz2` for en, fr, es and de,
  from https://dumps.wikimedia.org/ (dated dump directories; raw and records hashes pinned in `sources.lock.json`).
- Licence id in rows: `CC-BY-2.5`. Wikinews:Copyright and the dumps licence page (read 2026-10-09): Wikinews text
  published from 2005-09-25 is under Creative Commons Attribution 2.5 (Attribution 4.0 for material published after
  2024-12-16; public domain before 2005-09-25). Only articles dated 2005-09-25 to 2024-12-15 are used, so every row
  is CC BY 2.5 text. Images are not used.
- Attribution: "From Wikinews, the free news source (https://www.wikinews.org/), CC BY 2.5"; each row names the
  article title, edition and date in its provenance.
- Removal route: Wikinews articles are maintained by the Wikinews community (the project is read-only since
  2026-05); a row is removed from LDM Decision Bench by a new corpus version on request.
- XL processing: only published articles; text cut at the sources / related-news / see-also sections; templates,
  tables, images, categories and interlanguage links removed; articles matching the PII patterns of gate G10
  dropped. JRN-7 redacts dates, month and weekday names, years and relative time words in the shown reports.
