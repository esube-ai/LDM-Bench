# Measurement Lab (M-Lab) traceroutes

- Source: Measurement Lab, NDT traceroute data (`ndt/scamper1`) and hop annotations (`ndt/hopannotation2`),
  https://www.measurementlab.net/data/ ; public archive bucket gs://archive-measurement-lab.
- Copy used: https://storage.googleapis.com/archive-measurement-lab/<object>, the 276 objects (96 scamper1, 180
  hopannotation2 archives from 2024-03-05, 2024-09-17, 2025-02-11 and 2025-06-24) listed with their generations in
  `xl/sources/mlab_traceroute_files.json`.
- Licence id in rows: `LicenseRef-Public-Domain`. M-Lab's privacy policy: "We release all of the data collected
  through experiments into the public domain ... M-Lab waives all copyright and related rights in and to the
  experiment data. Everyone is free to use the open experiment data." The acceptable use policy requires experiment
  data to be "released into the public domain ... and freely used for other research purposes". Both read
  2026-10-09.
- Attribution: "Data from Measurement Lab (M-Lab), https://www.measurementlab.net."
- Removal route: M-Lab handles data requests from test users (privacy policy, support@measurementlab.net); a row is
  removed from LDM Decision Bench by a new corpus version.
- XL processing: no IP address is shown. The traceroute destination (the NDT client) and the last router before it
  are removed; hops are shown by number with the AS number and AS name from M-Lab's annotation and the minimum RTT.
