# arXiv metadata

- Source: arXiv.org e-print metadata, harvested through the OAI-PMH interface https://oaipmh.arxiv.org/oai
  (metadataPrefix=arXiv).
- Copy used: one-day ListRecords queries per set (cs, math, physics, stat, eess, q-bio, q-fin, econ) for datestamps
  2024-03-05, 2024-04-09, 2024-05-14 and (for the smaller sets) 2024-06-11; first page of each query only. Each
  query is snapshotted on first fetch and its raw and records hashes are pinned in `sources.lock.json`.
- Licence id in rows: `CC0-1.0`. The arXiv Terms of Use for APIs (read 2026-10-09) state that descriptive metadata
  (title, abstract, authors, identifiers, classification terms) may be used under the Creative Commons CC0 1.0
  Public Domain Declaration. The e-prints themselves (under their own licences) are not used.
- Attribution: "Metadata from arXiv.org (CC0 1.0)."
- Removal route: arXiv metadata corrections go through arXiv (https://info.arxiv.org/help/contact.html); a row is
  removed from LDM Decision Bench by a new corpus version.
- XL processing: only the title and abstract are shown (authors, comments, journal references and DOIs are not);
  mis-decoded characters are repaired; abstracts shorter than 300 characters or matching the PII patterns of gate
  G10 are dropped.
