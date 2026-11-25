# Licenses

## Code (`src/`) — MIT License

Copyright (c) 2026 Bowon Kwon

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Site text, metric definitions, codebooks and this project's own contributions — CC BY 4.0

https://creativecommons.org/licenses/by/4.0/

## Derived data (`data/`, `docs/data/`)

The tables are derivative works of the sources below. `data/datapackage.json` lists the sources of each table it describes; the coding tables in `data/coding/` are not listed there; they hold this project's coding judgments on articles of the same Veritable Records, Goryeosa, Goryeosa-jeolyo and Seungjeongwon Ilgi sources (and, in `kasi_match.csv`, the result of looking up 30 eclipse reports in the KASI database). `docs/data/` is a byte-identical copy of `data/`.

| Source (version used) | data.go.kr / DOI | Terms of the version used |
|---|---|---|
| 교육부 국사편찬위원회 (NIKH), 조선왕조실록 정보_실록원문_20260821 — Veritable Records, Taejo to Cheoljong | 15053647 | KOGL Type 1 (attribution) |
| NIKH, 승정원일기 정보_20260818 — Seungjeongwon Ilgi | 15064218 | KOGL Type 1 |
| NIKH, 한국사데이터베이스 정보_고려사절요 원문_20230518 — Goryeosa-jeolyo | 15115521 | KOGL Type 1 (the current portal version, 20260812, is also marked KOGL Type 1 (AI training use) in its license field, though its description text says non-commercial use only and no changes) |
| 기상청 (Korea Meteorological Administration), 지상(종관, ASOS) 일자료 조회서비스 — open API, Seoul (108), queried for 1907-10-01 to 1910-12-31 (the published comparison covers 1907-10-01 to 1910-08-29) | 15059093 | KOGL Type 1, as shown in the current license field, which also carries a third-party rights notice (copyright notice) |
| NIKH, 조선왕조실록 정보_부가정보 인물 데이터_20231101 — person data | 15053645 | released without restriction (the current portal version is KOGL Type 1) |
| NIKH, 한국사데이터베이스 정보_고려사 원문_20221103 — Goryeosa | 15053637 | released without restriction (the current portal version is KOGL Type 1) |
| 한국학중앙연구원 (Academy of Korean Studies), 조선조문과급제자_20200929 — civil-examination roster | 15052752 | released without restriction |
| NIKH, 조선왕조실록 정보_고순종실록 원문_20260821 — Veritable Records of Gojong and Sunjong | 15053646 | KOGL Type 4 (attribution, non-commercial, no derivatives) |
| Lee, J.-W., Shin, H.-J. & Hong, J., Precipitation data in Seoul, Korea during 1778–1907 (Zenodo dataset, v7) | 10.5281/zenodo.11076768 | CC BY 4.0 |
| Lyu, Z., Ichikawa, K., Cheng, Y., Hayakawa, H. & Kawamoto, Y., Digitisation of Weather Records of Seungjeongwon Ilgi: A Historical Weather Dynamics Dataset of the Korean Peninsula (1623-1910) (Zenodo dataset, v6) | 10.5281/zenodo.8382243 | CC BY 4.0 |

Computation and cross-checking also use the JPL DE406 ephemeris (NASA/JPL), Espenak & Meeus, *Five Millennium Canon of Solar Eclipses* (NASA/TP-2006-214141) and *Five Millennium Catalog of Lunar Eclipses* (NASA/TP-2009-214173), the NASA/JPL Small-Body Database (comet perihelion dates) and the `korean_lunar_calendar` package (MIT). The two NASA catalogs are not redistributed as a whole; `espenak_1392_1863.csv` reproduces the entries of the solar canon for 1392–1863 (catalog number, date, time of greatest eclipse, type, gamma, magnitude, plus a computed Julian day number) used in the eclipse matching.

**Terms.** This project's own contributions to the tables are released under CC BY 4.0. Material taken from the sources stays under each source's terms:

- KOGL Type 1 sources — KOGL Type 1 requires the attribution below. The unrestricted sources impose no condition; please credit them in the same way.
- The two Zenodo datasets (used in `f_compare_lee.csv`, `f_compare_lee_diff.csv`, `f_rain_gauge.csv`, `f_compare_lyu.csv`, `f_compare_lyu_diff.csv`) — when sharing these tables, credit the authors, title and DOI (https://doi.org/10.5281/zenodo.11076768, https://doi.org/10.5281/zenodo.8382243) with a link to CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), state that the data were compared and transformed here, keep the copyright, license and disclaimer notices supplied with the datasets and the notice of changes given here, and indicate any further changes. The two difference tables also keep the source datasets' own readings for the days compared (`lee_text`, `lyu_text`).
- The Gojong and Sunjong rows — follow KOGL Type 4 (see below).

> 본 저작물은 '교육부 국사편찬위원회'가 공공누리 제1유형으로 개방한 「교육부 국사편찬위원회_조선왕조실록 정보_실록원문_20260821」(https://www.data.go.kr/data/15053647/fileData.do), 「교육부 국사편찬위원회_승정원일기 정보_20260818」(https://www.data.go.kr/data/15064218/fileData.do), 「교육부 국사편찬위원회_한국사데이터베이스 정보_고려사절요 원문_20230518」(https://www.data.go.kr/data/15115521/fileData.do)과 '기상청'이 공공누리 제1유형으로 개방한 「기상청_지상(종관, ASOS) 일자료 조회서비스」(https://www.data.go.kr/data/15059093/openapi.do)를 이용하였으며, 해당 저작물은 공공데이터포털에서 무료로 내려받거나 조회할 수 있습니다. '교육부 국사편찬위원회'가 이용허락범위 제한 없이 개방한 「교육부 국사편찬위원회_조선왕조실록 정보_부가정보 인물 데이터_20231101」(https://www.data.go.kr/data/15053645/fileData.do)·「교육부 국사편찬위원회_한국사데이터베이스 정보_고려사 원문_20221103」(https://www.data.go.kr/data/15053637/fileData.do)과 '한국학중앙연구원'이 개방한 「한국학중앙연구원_조선조문과급제자_20200929」(https://www.data.go.kr/data/15052752/fileData.do)도 이용하였습니다.

**Titles and excerpts.** The `title` column of `articles.csv.gz` and `articles_ext.csv.gz` holds the article titles of the source XML (NIKH's titles, mostly in Korean). The `context` column of `keyword_hits.csv.gz` (93,689 of its 94,965 rows filled, up to 84 characters each) and of `keyword_hits_ext.csv.gz` (all 15,484 rows, up to 33 characters each) holds a short excerpt of the article text around the first hit of each keyword pattern in each article (`n_hits` counts all hits). Other tables keep source text where it is what is measured or judged: the Ilgi's weather and date notes in `sjw_days.csv.gz` (`weather`, up to 59 characters; `solar_note`, `ganji_raw`) and the date notes in `articles_ext.csv.gz` (`solar_note`); the paired readings of the Ilgi (`weather`) and of the source dataset (`lee_text`, `lyu_text`) in `f_compare_lee_diff.csv` and `f_compare_lyu_diff.csv`; keyword contexts in `c_solar_articles.csv`, `c_lunar_articles.csv` and `c_quake_articles.csv` (up to 82 characters); celestial names taken from the contexts in `g3_appulse_articles.csv` and `g3_appulse_control.csv`; and, in `data/coding/`, the quotations, summaries, time and magnitude notes and reasons behind each judgment (mostly short, but all 110 royal-lecture quotations in `precision_sillok_samples.csv` reproduce the whole article, the longest 2,411 characters). Short articles also appear whole in the excerpts: a context runs 40 characters either side of the first hit, so it covers the whole of a short article (35,112 of the 93,689 filled contexts in `keyword_hits.csv.gz` are as long as the article). All of them come from the KOGL Type 1 and unrestricted sources and the two Zenodo datasets above; none comes from the Gojong and Sunjong records. Beyond these, the text of the records is not republished.

**Gojong and Sunjong records (KOGL Type 4).** Their text was read only to compute counts (character counts, keyword hits) and to code 38 articles of the death-penalty sample; no title, excerpt or quotation from it is published. The 32,800 rows of `articles.csv.gz` marked `KOGL-4` in the `license` column carry article-level metadata (ID, date, character counts, NIKH subject codes, link) with the title left blank; their 1,276 rows in `keyword_hits.csv.gz` carry counts with the context left blank; their 38 rows in `coding/death_penalty_sample.csv` keep the coding judgments with title, quote and summary left blank. Their counts also enter the tables by edition, reign and year (for example `a_editions.csv`, `d_justice.csv`, `e_death_reign.csv`); `datapackage.json` lists 15053646 among the sources of every such table. This project does not settle whether KOGL Type 4 reaches metadata, counts and coding judgments derived from the text; when reusing these rows, please follow it: credit '교육부 국사편찬위원회, 「교육부 국사편찬위원회_조선왕조실록 정보_고순종실록 원문_20260821」, 공공데이터포털 https://www.data.go.kr/data/15053646/fileData.do (공공누리 제4유형)', make no commercial use and do not alter them (commercial use needs separate permission from NIKH; see https://www.kogl.or.kr/info/licenseType4.do).
