# PlantVillage (color images)

- Source: PlantVillage dataset (Hughes and Salathe 2015; Mohanty, Hughes and Salathe 2016),
  https://github.com/spMohanty/PlantVillage-Dataset; Hugging Face copy mohanty/PlantVillage.
- Copies used: `splits/color_test.txt` and `leaf_grouping/leaf-map.json` from mohanty/PlantVillage at commit
  9e97599868962bd0079b8db4b7f1efa9185fa1e7; the selected images one by one from the authors'
  GitHub repository spMohanty/PlantVillage-Dataset at commit 7f7ecc7e1eaca78107e3affe7cb5abd9427e139a
  (`raw/color/<class>/<file>`), each pinned by its sha256 in `sources.lock.json`. The 2.2 GB image zip of
  mohanty/PlantVillage was not downloaded (disk budget).
- Licence id in rows: `CC-BY-SA-3.0` (mohanty/PlantVillage card licence field, read 2026-10-09; the images were
  taken by the PlantVillage project; the GitHub repository has no LICENSE file). The images are fetched from the
  authors' own repository, so that licence applies. Share-alike
  carries to the rows.
- Attribution: "PlantVillage (Hughes and Salathe, 2015), CC BY-SA 3.0."
- Removal route: the PlantVillage maintainers (repository issues); a row is removed from LDM Decision Bench by a new
  corpus version.
- XL processing: color configuration only; one image per leaf (leaf grouping); classes capped at 100 candidates;
  images re-encoded by `xl/images.py` (no crop); the text names nothing about the leaf.
