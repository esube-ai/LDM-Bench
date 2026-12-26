# libphonenumber metadata

- Source: Google, libphonenumber, `resources/PhoneNumberMetadata.xml`; https://github.com/google/libphonenumber
- Copy used: raw.githubusercontent.com at commit 33be5664343676b27761213d8f5500d682568ea7 (head on 2026-10-09) and
  at commit 1eb06f31e1dd3ee3ce699d095a0ad4f281ee0f2c (release tag v8.0.0).
- Licence id in rows: `Apache-2.0`. The repository's LICENSE (read at the pinned commit) is the Apache License 2.0;
  the metadata file is part of the licensed repository.
- Attribution: "Phone-number metadata from Google libphonenumber, Apache License 2.0."
- Removal route: open an issue at https://github.com/google/libphonenumber ; a row is removed from LDM Decision Bench
  by a new corpus version.
- XL processing: per territory, each number type's national-number pattern, possible lengths and example number are
  extracted; the example number is shown with the plan of the same release. No other changes.
