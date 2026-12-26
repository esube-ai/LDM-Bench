# USPTO trademark case files

- Source: United States Patent and Trademark Office, Trademark Full Text XML Data (No Images), annual applications
  (TRTYRAP) and daily applications (TRTDXFAP); https://data.uspto.gov/
- Copy used: Hugging Face dataset `illeatmyhat/uspto-trademarks` (relational Parquet rebuilt from the USPTO bulk XML,
  data current through 2026-09-30), commit 6e643d9a96d57133f9be2e4487c25f5277498d6e: `data/statement/data_1.parquet`,
  `data/case_file/data_2.parquet`, `data/intl_class/data_0.parquet`.
- Licence id in rows: `LicenseRef-US-Government-Work`. The dataset card gives "United States government work -
  public domain" (licence link https://www.usa.gov/government-works); the data.gov catalogue entry for the
  Trademark Application XML marks the text data with the Creative Commons Public Domain Mark 1.0 (images excluded;
  none are used).
- Attribution: "Trademark data from the United States Patent and Trademark Office."
- Removal route: corrections to a trademark record go to USPTO (https://www.uspto.gov/trademarks); a row is removed
  from LDM Decision Bench by a new corpus version.
- XL processing: only the goods-and-services identification is shown; owner, attorney, correspondent, examiner and
  mark fields are never used. USPTO amendment markers are removed (deleted [..] text dropped, asterisks dropped).
  Identifications that name a class or match gate G10's PII patterns are dropped.
