# Language and protocol proposals: PEPs, EIPs, ERCs, Swift Evolution (PRD-4)

- Sources and pinned copies (raw.githubusercontent.com at the HEAD commit of 2026-10-09; file lists in
  `xl/sources/_a6_data/proposal_files.json`):
  - Python Enhancement Proposals, https://github.com/python/peps, commit 545c670f1e986162eb7161d63c944108e504bd09
  - Ethereum Improvement Proposals, https://github.com/ethereum/EIPs, commit c9802c3aab3b7f8228330ac1523631594523c745
  - Ethereum Requests for Comments, https://github.com/ethereum/ERCs, commit f4df3d0537d54d05dc428ff10243171ba26073a8
  - Swift Evolution, https://github.com/swiftlang/swift-evolution, commit 0e0827ce2c63ed889257715a0d6eeb8a9675a1ed
- Licence ids in rows (per row):
  - PEPs: `CC0-1.0`. Each PEP used states it is placed in the public domain or under CC0-1.0-Universal, whichever is
    more permissive (checked per file: a PEP without such a statement is skipped).
  - EIPs and ERCs: `CC0-1.0` ("Copyright and related rights waived via CC0", checked per file).
  - Swift Evolution: `Apache-2.0` (repository LICENSE.txt: Apache License 2.0 with the Swift Runtime Library
    Exception, which only adds permissions). Copyright Apple Inc. and the Swift project authors.
- Attribution: "Python Enhancement Proposals (python/peps); Ethereum EIPs and ERCs (ethereum/EIPs, ethereum/ERCs);
  Swift Evolution (swiftlang/swift-evolution), Apache-2.0." Each row links its file at the pinned commit.
- Removal route: open an issue in this repository; the file is removed from the list and the row disappears in the
  next corpus version.
- XL processing: status, resolution, review and decision-note header fields and author lines are removed; sections
  about the decision and paragraphs saying what happened to the proposal are removed by pattern, and a proposal is
  dropped if such a phrase remains; e-mail addresses and phone numbers become placeholders; text truncated to
  30,000 characters. Swift proposals are dated by the first git commit adding the numbered file
  (`_a6_data/swift_evolution_dates.json`); those from 2026 fall to the private split.
