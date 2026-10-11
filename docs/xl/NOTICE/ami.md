# AMI Meeting Corpus

- Source: AMI Meeting Corpus, https://groups.inf.ed.ac.uk/ami/corpus/ (Carletta et al., MLMI 2005).
- Copy used: AMI manual annotations release 1.6.2 (`ami_public_manual_1.6.2.zip`,
  https://groups.inf.ed.ac.uk/ami/AMICorpusAnnotations/ami_public_manual_1.6.2.zip); hash in sources.lock.json.
- Licence id in rows: `CC-BY-4.0`. The licence page (https://groups.inf.ed.ac.uk/ami/corpus/license.shtml) states
  "The AMI corpus and its annotations are released under the Creative Commons Attribution 4.0 license agreement".
- Attribution: "AMI Meeting Corpus (AMI Consortium), licensed under CC BY 4.0." Changes: transcript windows are
  assembled from the word and dialogue-act annotations; labels are derived by code from the summary links.
- Removal route: contact amicorpus@amiproject.org (address in the release README); a row is removed from Decision
  Bench XL by a new corpus version.
- XL processing: speakers are shown by channel letter only; acts shorter than four words are not highlighted; rows
  matching the PII patterns of gate G10 are dropped.
