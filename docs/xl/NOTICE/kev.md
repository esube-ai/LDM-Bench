# CISA Known Exploited Vulnerabilities catalog (with NVD CVE records)

- Source: Cybersecurity and Infrastructure Security Agency (CISA), Known Exploited Vulnerabilities Catalog,
  https://www.cisa.gov/known-exploited-vulnerabilities-catalog ; GitHub mirror https://github.com/cisagov/kev-data
- Copy used: `known_exploited_vulnerabilities.json` at commit be330da604b41a3b29c84b3f0a0122d6d2167417 (catalog
  version 2026.10.08, 1,739 entries); NVD CVE JSON 2.0 feeds 2012-2025 fetched 2026-10-09 (archived by sha256).
- Licence ids in rows: `license: CC0-1.0` (kev-data LICENSE: "The KEV database is distributed under the Creative
  Commons 0 1.0 License"); `content_license: LicenseRef-NVD-public-record` for the CVE descriptions shown, which
  are CNA-written CVE text republished by NIST (decision D3).
- KEV notice: use of the information does not authorize use of the CISA logo or DHS seal and is not an endorsement
  by CISA or DHS. Information at third-party links in the KEV database is bound by those sites' policies.
- NVD notice: "This product uses data from the NVD API but is not endorsed or certified by the NVD."
- CVE Terms of Use: Copyright (c) The MITRE Corporation. "CVE Usage: MITRE hereby grants you a perpetual, worldwide,
  non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare derivative works of,
  publicly display, publicly perform, sublicense, and distribute Common Vulnerabilities and Exposures (CVE(TM)). Any
  copy you make for such purposes is authorized provided that you reproduce MITRE's copyright designation and this
  license in any such copy."
- Removal route: open an issue on the LDM Decision Bench repository naming the row id or CVE id; the row is removed in
  the next corpus version.
- XL processing: KEV entries added on or after 2026-01-01 are private-split only; descriptions over 1,500
  characters or matching gate G10's patterns are not used.
