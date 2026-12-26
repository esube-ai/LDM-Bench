# Wikipedia and Wikimedia Commons (Wikimedia dumps)

- Source: English Wikipedia (https://en.wikipedia.org/) and Wikimedia Commons (https://commons.wikimedia.org/),
  written by their contributors.
- Copy used: the Wikimedia database dumps of 2026-10-01 on https://dumps.wikimedia.org/ (`enwiki`, `commonswiki`).
  Large tables were streamed and filtered without being kept; single pages were read from the multistream dumps by
  byte range. Raw hashes of every file and range are pinned in `sources.lock.json`.
- Licence id in rows: `CC-BY-SA-4.0`. Text contributed since 2023-06-29 is CC BY-SA 4.0 and earlier text CC BY-SA
  3.0 with the 4.0 upgrade path allowed by the Wikimedia Terms of Use; the dumps licence page
  (dumps.wikimedia.org/legal.html) allows reuse of dump content under the project licences. Share-alike: rows built
  from this text are distributed under CC BY-SA 4.0.
- Attribution: "From Wikipedia (https://en.wikipedia.org/), by Wikipedia contributors, CC BY-SA 4.0. Changes: wiki
  markup, templates, references and tables removed; text shortened." Each row names the article and revision id in
  its provenance and links that revision in `source.url`; the contributor list is in the revision's history.
- Removal route: a row is removed from LDM Decision Bench by a new corpus version on request.
- XL processing: maintenance templates (including the gold tag) never shown; text cut to about 3,000 characters;
  revisions saved on or after 2026-01-01 only in the private split.
