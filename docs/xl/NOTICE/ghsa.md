# GitHub Advisory Database (GitHub-reviewed advisories)

- Source: GitHub, Inc., GitHub Advisory Database, https://github.com/advisories ; data repository
  https://github.com/github/advisory-database
- Copy used: commit 0ec11012960aad3e5fb0c8b5a3f1ad78be61f46c (2026-10-09); 3,200 advisories under
  `advisories/github-reviewed/2017..2025/` chosen by sha256 order of the path (list in
  `xl/sources/_a2_data/ghsa_reviewed_sample_0ec1101.txt`), fetched from raw.githubusercontent.com.
- Licence id in rows: `CC-BY-4.0` (the repository's LICENSE.md is the Creative Commons Attribution 4.0
  International licence text; read at the pinned commit).
- Attribution: "Contains advisories from the GitHub Advisory Database (github.com/github/advisory-database), CC BY 4.0."
- Changes: only the summary, details, affected package and its OSV range events are shown; the installed-version
  line is constructed by code (a range bound or one step below one), and the answer is computed by code from the
  OSV events. Advisories with non-numeric versions, withdrawn advisories and text over 3,000 characters are skipped.
- Removal route: open an issue on the LDM Decision Bench repository naming the row id or GHSA id; the row is removed in
  the next corpus version.
