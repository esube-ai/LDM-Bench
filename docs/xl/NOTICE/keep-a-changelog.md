# Keep a Changelog files (PRD-2, PRD-3)

- Source: the changelog file of each repository below, in Keep a Changelog format (https://keepachangelog.com/).
- Copy used: raw.githubusercontent.com at the pinned commit listed (HEAD on 2026-10-09, found with `git ls-remote`).
- Licence id in rows: the repository's own licence, read from its licence file at the same commit. Repositories
  that are dual-licensed MIT OR Apache-2.0 (EmbarkStudios/*, PyO3/pyo3, emilk/egui, hynek/structlog,
  rust-random/rand, time-rs/time) are used under MIT. open-telemetry/opentelemetry-go and -go-contrib ship the
  Apache-2.0 text followed by a BSD-3-Clause notice for code taken from the Go project; the changelog is project
  text under Apache-2.0.
- Attribution: each row carries the repository URL and its copyright line (`source.copyright`, e-mail addresses
  removed); the full notice is the licence file at the pinned commit.
- Removal route: a maintainer can ask for removal by opening an issue in this repository; the repository is dropped
  from `REPOS` in `xl/sources/keep_a_changelog.py` and the rows disappear in the next corpus version.
- XL processing: undated releases and pre-releases are dropped; releases dated 2026-01-01 or later are private-split
  only. PRD-2 masks every version-like string in the release notes; PRD-3 removes section headings. Entries
  matching gate G10 PII patterns are dropped.

| Repository | File | Commit | Licence | Copyright line |
|---|---|---|---|---|
| EmbarkStudios/cargo-deny | CHANGELOG.md | 735416424c56 | MIT (LICENSE-MIT) | Copyright (c) 2019 Embark Studios |
| EmbarkStudios/cfg-expr | CHANGELOG.md | 2ccf04b84e32 | MIT (LICENSE-MIT) | Copyright (c) 2019 Embark Studios |
| EmbarkStudios/krates | CHANGELOG.md | 20aa42b4d371 | MIT (LICENSE-MIT) | Copyright (c) 2019 Embark Studios |
| PyO3/pyo3 | CHANGELOG.md | 914665c251f5 | MIT (LICENSE-MIT) | Copyright (c) 2023-present PyO3 Project and Contributors.  https://github.com/PyO3 |
| Textualize/rich | CHANGELOG.md | 9d8f9a372cc5 | MIT (LICENSE) | Copyright (c) 2020 Will McGugan |
| Textualize/textual | CHANGELOG.md | 06dbeef4bb70 | MIT (LICENSE) | Copyright (c) 2021 Will McGugan |
| cashapp/sqldelight | CHANGELOG.md | efd1689defd5 | Apache-2.0 (LICENSE.txt) | copyright the contributors of cashapp/sqldelight (Apache-2.0 licence file has no copyright line) |
| cashapp/turbine | CHANGELOG.md | 007dc75075c1 | Apache-2.0 (LICENSE.txt) | copyright the contributors of cashapp/turbine (Apache-2.0 licence file has no copyright line) |
| emilk/egui | CHANGELOG.md | 8f6d3d6ed99c | MIT (LICENSE-MIT) | Copyright (c) 2018-2021 Emil Ernerfeldt |
| encode/httpcore | CHANGELOG.md | 10a658221deb | BSD-3-Clause (LICENSE.md) | Copyright © 2020, [Encode OSS Ltd](https://www.encode.io/). |
| encode/httpx | CHANGELOG.md | b5addb64f016 | BSD-3-Clause (LICENSE.md) | Copyright © 2019, [Encode OSS Ltd](https://www.encode.io/). |
| hynek/argon2-cffi | CHANGELOG.md | ff02917de777 | MIT (LICENSE) | Copyright (c) 2015 Hynek Schlawack and the argon2-cffi contributors |
| hynek/stamina | CHANGELOG.md | e685d967933f | MIT (LICENSE) | Copyright (c) 2022 Hynek Schlawack and the stamina contributors |
| hynek/structlog | CHANGELOG.md | 5686b0a6cf81 | MIT (LICENSE-MIT) | Copyright (c) 2013 Hynek Schlawack and the structlog contributors |
| hynek/svcs | CHANGELOG.md | 5d93cbcdb0cd | MIT (LICENSE) | Copyright (c) 2023 Hynek Schlawack and the svcs contributors |
| import-js/eslint-plugin-import | CHANGELOG.md | a60d71548b0d | MIT (LICENSE) | Copyright (c) 2015 Ben Mosher |
| jsx-eslint/eslint-plugin-react | CHANGELOG.md | 88a74baba70e | MIT (LICENSE) | Copyright (c) 2014 Yannick Croissant |
| markdown-it/markdown-it | CHANGELOG.md | 3c51991c32aa | MIT (LICENSE) | Copyright (c) 2014 Vitaly Puzrin, Alex Kocharin. |
| mockery/mockery | CHANGELOG.md | ac940d7c4bbe | BSD-3-Clause (LICENSE) | Copyright (c) 2009-2023, Pádraic Brady |
| nikic/PHP-Parser | CHANGELOG.md | 8d2b672aff65 | BSD-3-Clause (LICENSE) | Copyright (c) 2011, Nikita Popov |
| nix-rust/nix | CHANGELOG.md | e35c00891f52 | MIT (LICENSE) | Copyright (c) 2015 Carl Lerche + nix-rust Authors |
| olivierlacan/keep-a-changelog | CHANGELOG.md | 08d0df5a7e93 | MIT (LICENSE) | Copyright (c) 2014 Olivier Lacan |
| open-telemetry/opentelemetry-go | CHANGELOG.md | 83a3528cf18e | Apache-2.0 (LICENSE) | copyright the contributors of open-telemetry/opentelemetry-go (Apache-2.0 licence file has no copyright line) |
| open-telemetry/opentelemetry-go-contrib | CHANGELOG.md | 33d034d81ab0 | Apache-2.0 (LICENSE) | copyright the contributors of open-telemetry/opentelemetry-go-contrib (Apache-2.0 licence file has no copyright line) |
| open-telemetry/opentelemetry-python | CHANGELOG.md | c4d8ff6ce388 | Apache-2.0 (LICENSE) | copyright the contributors of open-telemetry/opentelemetry-python (Apache-2.0 licence file has no copyright line) |
| pinterest/ktlint | CHANGELOG.md | 8811d14273b9 | MIT (LICENSE) | Copyright 2026 Ktlint |
| python-poetry/poetry | CHANGELOG.md | 63bba274f8ea | MIT (LICENSE) | Copyright (c) 2018-present Sébastien Eustace |
| rack/rack | CHANGELOG.md | a9833c8f3bd6 | MIT (MIT-LICENSE) | Copyright (C) 2007-2021 Leah Neukirchen |
| ramsey/uuid | CHANGELOG.md | dc681915388c | MIT (LICENSE) | Copyright (c) 2012-2025 Ben Ramsey |
| rust-random/rand | CHANGELOG.md | 9e7d328f60d6 | MIT (LICENSE-MIT) | Copyright 2018 Developers of the Rand project |
| sebastianbergmann/cli-parser | ChangeLog.md | 8e3c85451750 | BSD-3-Clause (LICENSE) | Copyright (c) 2020-2026, Sebastian Bergmann |
| sebastianbergmann/comparator | ChangeLog.md | 05fed36a38d7 | BSD-3-Clause (LICENSE) | Copyright (c) 2002-2026, Sebastian Bergmann |
| sebastianbergmann/complexity | ChangeLog.md | 21e03f31324d | BSD-3-Clause (LICENSE) | Copyright (c) 2020-2026, Sebastian Bergmann |
| sebastianbergmann/diff | ChangeLog.md | f5ab2604b302 | BSD-3-Clause (LICENSE) | Copyright (c) 2002-2026, Sebastian Bergmann |
| sebastianbergmann/environment | ChangeLog.md | 6427b8dd8562 | BSD-3-Clause (LICENSE) | Copyright (c) 2014-2026, Sebastian Bergmann |
| sebastianbergmann/exporter | ChangeLog.md | cdc43b339772 | BSD-3-Clause (LICENSE) | Copyright (c) 2002-2026, Sebastian Bergmann |
| sebastianbergmann/global-state | ChangeLog.md | 5eb9807900f0 | BSD-3-Clause (LICENSE) | Copyright (c) 2001-2026, Sebastian Bergmann |
| sebastianbergmann/lines-of-code | ChangeLog.md | 268eb3abbf54 | BSD-3-Clause (LICENSE) | Copyright (c) 2020-2026, Sebastian Bergmann |
| sebastianbergmann/php-file-iterator | ChangeLog.md | ec57806a7169 | BSD-3-Clause (LICENSE) | Copyright (c) 2009-2026, Sebastian Bergmann |
| sebastianbergmann/php-timer | ChangeLog.md | 288790a6367e | BSD-3-Clause (LICENSE) | Copyright (c) 2010-2026, Sebastian Bergmann |
| sebastianbergmann/recursion-context | ChangeLog.md | 02536086b09a | BSD-3-Clause (LICENSE) | Copyright (c) 2002-2026, Sebastian Bergmann |
| sebastianbergmann/type | ChangeLog.md | a1c0d10fc482 | BSD-3-Clause (LICENSE) | Copyright (c) 2019-2026, Sebastian Bergmann |
| thephpleague/commonmark | CHANGELOG.md | 718fda46b2e4 | BSD-3-Clause (LICENSE) | Copyright (c) 2014-2022, Colin O'Dell. All rights reserved. Some code based on commonmark.js (copyright 2014-2018, John MacFarlane) and commonmark-java (copyright 2015-2016, Atlassian Pty Ltd) |
| thephpleague/csv | CHANGELOG.md | 67b516bf9f67 | MIT (LICENSE) | Copyright (c) 2013 ignace nyamagana butera |
| thephpleague/html-to-markdown | CHANGELOG.md | 5411b9650dd4 | MIT (LICENSE) | Copyright (c) 2015 Colin O'Dell; Originally created by Nick Cernis |
| thephpleague/oauth2-server | CHANGELOG.md | 9d2f6fc0a0b5 | MIT (LICENSE) | Copyright (C) Alex Bilbie |
| thephpleague/uri | CHANGELOG.md | bce5bb45129f | MIT (LICENSE) | Copyright (c) 2015 ignace nyamagana butera |
| time-rs/time | CHANGELOG.md | 9b189628ecd0 | MIT (LICENSE-MIT) | Copyright (c) Jacob Pratt et al. |
| tj/commander.js | CHANGELOG.md | ba6d13ddb424 | MIT (LICENSE) | Copyright (c) 2011 TJ Holowaychuk |
| tokio-rs/tracing | tracing-subscriber/CHANGELOG.md | db5e784448bd | MIT (LICENSE) | Copyright (c) 2019 Tokio Contributors |
| tokio-rs/tracing | tracing/CHANGELOG.md | db5e784448bd | MIT (LICENSE) | Copyright (c) 2019 Tokio Contributors |
| tokio-rs/tracing | tracing-core/CHANGELOG.md | db5e784448bd | MIT (LICENSE) | Copyright (c) 2019 Tokio Contributors |
| uber-go/dig | CHANGELOG.md | 770912487056 | MIT (LICENSE) | Copyright (c) 2017-2018 Uber Technologies, Inc. |
| uber-go/fx | CHANGELOG.md | d5da5b04ac90 | MIT (LICENSE) | Copyright (c) 2016-2018 Uber Technologies, Inc. |
| guzzle/guzzle | CHANGELOG.md | 93939470950a | MIT (LICENSE) | Copyright (c) 2011 Michael Dowling |
| guzzle/psr7 | CHANGELOG.md | a3059ba1a84c | MIT (LICENSE) | Copyright (c) 2015 Michael Dowling |
| guzzle/promises | CHANGELOG.md | 42118e66a53c | MIT (LICENSE) | Copyright (c) 2015 Michael Dowling |

Calendar-versioned projects (hynek/argon2-cffi, hynek/stamina, hynek/structlog, hynek/svcs) feed PRD-3 only.
