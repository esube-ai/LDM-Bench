# Amazon Berkeley Objects (ABO)

- Source: Amazon Berkeley Objects, https://amazon-berkeley-objects.s3.amazonaws.com/index.html (AWS Registry of
  Open Data: https://registry.opendata.aws/amazon-berkeley-objects/).
- Copy used: `listings/metadata/listings_0.json.gz` to `listings_3.json.gz` (S3 ETags in sources.lock.json),
  `images/metadata/images.csv.gz`, and `images/small/<path>` catalogue images (max 256 px) of the rows shipped.
- Licence id in rows: `CC-BY-4.0`. The index page and listings/README.md state the work (metadata, catalogue images
  and 3D models) is licensed under the Creative Commons Attribution 4.0 International Public License; the registry
  page notes the licence changed from CC BY-NC to CC BY in 2023.
- Attribution: "Data, including all images: Amazon.com. Dataset: Matthieu Guillaumin, Thomas Dideriksen, Kenan
  Deng, Himanshu Arora (Amazon.com), Jasmine Collins and Jitendra Malik (UC Berkeley). Licensed under CC BY 4.0."
  Changes: images are re-encoded (xl/images.py); listing text is truncated and, for COM-2, product-type words are
  masked.
- Removal route: contact the dataset maintainers listed on the registry page; a row is removed from Decision Bench
  XL by a new corpus version.
- XL processing: COM-2 hides product_type, browse-node, keyword and model fields and masks every word of every
  option's type name in the listing text; COM-7 shows a photo and short listing cards. Listings whose main image is
  shared with another listing are dropped; rows matching the PII patterns of gate G10 are dropped.
