# Open icon libraries (icons)

Rows of DSN-1, DSN-2 and DSN-3 show icons from six open icon libraries, rasterised by code. Each row's `license`
field names the licence of the library its icons come from. The LICENSE file in each release tarball was read.

| Library | Release used (npm) | Licence id in rows | Copyright notice |
|---|---|---|---|
| Material Symbols | @material-symbols/svg-400 0.48.0 | `Apache-2.0` | Google LLC (Apache License 2.0) |
| Tabler Icons | @tabler/icons 3.49.0 | `MIT` | Copyright (c) 2020-2026 Paweł Kuna |
| Lucide | lucide-static 1.54.0 | `ISC` | Copyright (c) 2026 Lucide Icons and Contributors |
| Bootstrap Icons | bootstrap-icons 1.13.2 | `MIT` | Copyright (c) 2019-2024 The Bootstrap Authors |
| Phosphor Icons | @phosphor-icons/core 2.1.1 | `MIT` | Copyright (c) 2023 Phosphor Icons |
| Heroicons | heroicons 2.2.0 | `MIT` | Copyright (c) Tailwind Labs, Inc. |

- Category metadata: Tabler `icons.json` (MIT, in the release); Material categories from
  `update/current_versions.json` of https://github.com/google/material-design-icons at commit
  49d4db35df873165d6bd6ba09b063c7dafbac2f4 (Apache-2.0).
- The MIT and ISC licences require the copyright and permission notice to be kept with copies; the full texts are
  in each library's LICENSE file at the release above and are reproduced by reference here: MIT
  (https://opensource.org/license/mit), ISC (https://opensource.org/license/isc), Apache-2.0
  (https://www.apache.org/licenses/LICENSE-2.0).
- Changes (Apache-2.0 section 4(b) notice): the SVG files were rasterised to PNG (black on white, 128 px) by
  `xl/sources/_a8_svg.py`; DSN-1 images add a letter label and a frame. No other change.
- Brand and logo icons are excluded (trademarks are not licensed by these libraries).
- Removal route: open an issue on the library's repository (google/material-design-icons, tabler/tabler-icons,
  lucide-icons/lucide, twbs/icons, phosphor-icons/core, tailwindlabs/heroicons); a row is removed from Decision
  Bench XL by a new corpus version.
