# Open Food Facts

- Source: Open Food Facts, https://world.openfoodfacts.org (data page https://world.openfoodfacts.org/data).
- Copy used: five daily delta exports from https://static.openfoodfacts.org/data/delta/ (file names in
  xl/sources/openfoodfacts.py and sources.lock.json; archived as snapshots because the site keeps 14 days).
- Licence id in rows: `ODbL-1.0`. The terms of use and data page (read 2026-10-09) state the database is available
  under the Open Database License 1.0 and its individual contents under the Database Contents License 1.0; the
  DbCL is the contents licence designed to accompany the ODbL and is not on the XL allowlist, so rows carry the
  database licence for both fields (flagged for AE in the build log). No product photos (CC BY-SA) are used.
- Attribution: "Contains data from Open Food Facts, available under the Open Database License (ODbL)."
  Share-alike: the XL rows built from the database are offered under the ODbL as well.
- Removal route: products can be edited or reported on https://world.openfoodfacts.org ; a row is removed from
  LDM Decision Bench by a new corpus version.
- XL processing: COM-5 shows the category facts and the nutrient values the Nutri-Score 2023 algorithm takes (no
  points, score or grade); COM-6 shows product name, main category and the ingredient list (truncated to 2,500
  characters). Products created on or after 2026-01-01 are private-split only; rows matching gate G10's PII
  patterns are dropped.
