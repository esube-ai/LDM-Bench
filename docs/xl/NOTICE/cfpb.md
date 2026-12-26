# CFPB Consumer Complaint Database

- Source: Consumer Financial Protection Bureau, Consumer Complaint Database,
  https://www.consumerfinance.gov/data-research/consumer-complaints/
- Copy used: Hugging Face mirror `BEE-spoke-data/consumer-finance-complaints` (marked CC0-1.0), commit
  088cc7308d4afc2a880f2329d08e2f7a09188ec6, file `has-text/train-00000-of-00003.parquet`.
- Licence id in rows: `LicenseRef-CFPB-public`. CFPB publishes complaint data, including consumer narratives the
  consumer consented to publish, for public use; narratives are scrubbed of personal information by CFPB before
  publication. Narrative text was written by consumers, not by CFPB.
- Attribution: "Data from the CFPB Consumer Complaint Database."
- Removal route: complaints can be raised with CFPB at https://www.consumerfinance.gov/complaint/ ; a row is removed
  from LDM Decision Bench by a new corpus version.
- XL processing: company names, issue and response fields are not shown; narratives shorter than 250 characters,
  more than 25% redacted, or matching the PII patterns of gate G10 are dropped.
