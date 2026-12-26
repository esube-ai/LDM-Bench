# Google Fonts specimens (gfonts)

- Source: https://github.com/google/fonts at commit 51303ca9e8ac9dcea7b12d307ba568fd0e6fcfca; for each family listed in
  `xl/sources/_a8_fonts.py`, its `METADATA.pb` (category, licence, designer) and the font file of its regular style.
- Licence id in rows: the family's licence as METADATA.pb gives it: `OFL-1.1` (SIL Open Font License 1.1,
  https://openfontlicense.org) for `OFL` families, `Apache-2.0` for `APACHE2` families. Families under the Ubuntu
  Font Licence (ufl/) are not used. Each family's copyright line is in its METADATA.pb and OFL.txt / LICENSE.txt at
  the commit above.
- What is distributed: PNG images of two pangram lines rendered with each font (Pillow FreeType). No font software
  is redistributed, embedded or modified; the OFL places no restriction on documents or images made with the fonts.
  Reserved font names are not used as the name of any product.
- Removal route: open an issue at https://github.com/google/fonts ; a row is removed from LDM Decision Bench by a new
  corpus version.
