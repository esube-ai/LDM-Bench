# ICSI Meeting Corpus (MRDA dialogue acts)

- Source: ICSI Meeting Corpus, https://groups.inf.ed.ac.uk/ami/icsi/ (Janin et al., ICASSP 2003), with the Meeting
  Recorder Dialog Act annotations (Shriberg et al., SIGDIAL 2004) as distributed in the NXT release.
- Copy used: `ICSI_core_NXT.zip` (release 1.0), https://groups.inf.ed.ac.uk/ami/ICSICorpusAnnotations/ICSI_core_NXT.zip;
  hash in sources.lock.json. The dialogue acts are in `ICSI/DialogueActs/` inside this archive.
- Licence id in rows: `CC-BY-4.0`. The licence page (https://groups.inf.ed.ac.uk/ami/icsi/license.shtml) states the
  ICSI corpus and its annotations are released under the Creative Commons Attribution 4.0 licence; the dialogue
  acts are part of the annotation release covered by that page (the page does not name MRDA separately).
- Attribution: "ICSI Meeting Corpus and MRDA annotations (International Computer Science Institute), licensed under
  CC BY 4.0." Changes: transcript windows are assembled from the annotations; the general tag is derived by code.
- Removal route: contact the corpus maintainers listed on https://groups.inf.ed.ac.uk/ami/icsi/ ; a row is removed
  from LDM Decision Bench by a new corpus version.
- XL processing: speakers are shown by channel letter; rows matching the PII patterns of gate G10 are dropped.
