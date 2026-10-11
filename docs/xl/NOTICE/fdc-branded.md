# USDA FoodData Central, Branded Foods

- Source: USDA Agricultural Research Service, FoodData Central (https://fdc.nal.usda.gov), Branded Foods data type.
- Copy used: release archive `FoodData_Central_branded_food_csv_2019-12-17.zip` from
  https://fdc.nal.usda.gov/fdc-datasets/ (file `branded_food.csv`), pinned by its sha256 in `sources.lock.json`.
- Licence id in rows: `CC0-1.0`. FDC API Guide, 'Licensing' (read 2026-10-09): "USDA FoodData Central data are in
  the public domain and they are not copyrighted. They are published under CC0 1.0 Universal (CC0 1.0)." Ingredient
  statements are manufacturer label text released by USDA under CC0 (flagged for AE in the design catalog).
- Attribution (requested): "Source: USDA FoodData Central, fdc.nal.usda.gov."
- Removal route: corrections go to FoodData Central (fdc.nal.usda.gov, contact page); a row is removed from Decision
  Bench XL by a new corpus version.
- XL processing: a fixed 1-in-6 share of products by hash of the FDC id; only the ingredient statement and serving
  size are shown; product description, brand owner, GTIN/UPC and data source are never shown; products with an
  ingredient statement already used are skipped; rows tripping the PII patterns of gate G10 are dropped.
