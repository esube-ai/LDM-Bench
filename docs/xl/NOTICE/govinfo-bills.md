# GovInfo bill status and bill text (GOV-1)

- Source: U.S. Government Publishing Office, GovInfo Bulk Data Repository, https://www.govinfo.gov/bulkdata
  (BILLSTATUS and BILLS collections). Policy areas are assigned by the Congressional Research Service.
- Copy used: https://www.govinfo.gov/bulkdata/BILLSTATUS/117/s/BILLSTATUS-117-s.zip and
  https://www.govinfo.gov/bulkdata/BILLS/117/1/s/BILLS-117-1-s.zip, fetched 2026-10-09 and pinned by sha256 in
  `sources.lock.json` (the bulk files carry no version; a changed file is detected by the lock).
- Licence id in rows: `LicenseRef-US-Government-Work`. Bill text and status records are works of the U.S.
  Government (17 USC 105); each bill file's dc:rights states it "is not subject to copyright protection and is in the
  public domain". GovInfo's Public Domain & Copyright Notice (read 2026-10-09) says public documents can generally be
  reprinted without legal restriction.
- Attribution: "Bill data from GovInfo, U.S. Government Publishing Office; policy areas by the Congressional
  Research Service."
- Removal route: open an issue in this repository; the row is removed in the next corpus version.
- XL processing: only Senate bills of the 117th Congress with an introduced-in-Senate text from the 1st session.
  Sponsor and cosponsor names, the committee referral, actions, subjects and the CRS summary are dropped; the text is
  the official title plus the legislative body (tags stripped), truncated to 12,000 characters.
