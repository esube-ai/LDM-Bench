# CRC-VAL-HE-7K (colorectal histology patches)

- Source: Kather, Halama and Marx, "100,000 histological images of human colorectal cancer and healthy tissue",
  Zenodo, 2018, doi:10.5281/zenodo.1214456; described in Kather et al., "Predicting survival from colorectal cancer
  histology slides using deep learning: A retrospective multicenter study", PLOS Medicine 16(1): e1002730 (2019).
- Copy used: Zenodo record 1214456, file `CRC-VAL-HE-7K.zip` (800,276,929 bytes, md5
  2fd1651b4f94ebd818ebf90ad2b6ce06), https://zenodo.org/records/1214456/files/CRC-VAL-HE-7K.zip; raw and records
  hashes pinned in `sources.lock.json`.
- Licence: CC-BY-4.0, stated on the Zenodo record (metadata `rights`: cc-by-4.0, read 2026-10-10 from
  /records/1214456/export/json); it covers the images and their class labels (folder names). The patches are
  de-identified tissue images (no patient data).
- Attribution: "Contains images from CRC-VAL-HE-7K (Kather, Halama and Marx 2018, Zenodo record 1214456), CC BY 4.0.
  Changes: images re-encoded as JPEG."
- Removal route: a row is removed by a new corpus version on request.
- XL processing: at most 340 patches per class; images re-encoded by `xl/images.py`; file names (which start with
  the class code) are never shown and row ids are hashes.
