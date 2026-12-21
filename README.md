# Sillok Metrics · 실록 메트릭스

**조선왕조실록을 기사 단위로 센 수치와, 수치마다 붙인 신뢰도.**
**The Veritable Records of the Joseon Dynasty counted article by article, with a reliability card on every number.**

Site: https://bowonkwon.github.io/Sillok-Metrics/ (한국어 · English) · Hub: https://bowonkwon.github.io/

## 무엇인가 / What it is

**범위 / Scope.** 태조~순종 27대(1392~1910). 고종·순종실록의 원문 데이터는 공공누리 제4유형(변경 금지·비상업)이라 본문을 가공·인용하지 않는 집계(기사 수·글자 수·국편 분류·키워드 건수)에만 쓰고, 기사 제목·본문 발췌·천문 대조에는 쓰지 않았다. 표본 코딩에는 두 실록의 기사도 들어가지만, 공개 코딩 표에서 그 기사의 제목·인용문·요약은 비웠다. The Gojong and Sunjong records are KOGL Type 4 (no derivatives, non-commercial); they enter only counts that neither alter nor quote the text and are excluded from titles, excerpts and the astronomical checks. Sample coding does include articles from the two records, but in the published coding tables their title, quote and summary are blanked.

국사편찬위원회가 공공데이터포털에 개방한 실록 원문 XML(태조~철종 381,701건은 공공누리 제1유형, 고종·순종 32,800건은 제4유형)을 기사(414,501건, 판본 33종) 단위로 세어 지표 34개를 만들었다. 일곱 계열이다: 기록의 양과 밀도, 판본 비교, 하늘과 기후, 정치·인사, 형정·사회, 그리고 1.2 에서 더한 「기록과 하늘 — 사료 셋」(고려사 천문지·고려사절요·승정원일기의 천문 기사 13,337건을 실록과 같은 코드북·같은 천문 계산으로 대조)과 「승정원일기 날씨 칸」(날 104,074건의 날씨 칸을 토큰 규칙으로 분해하고 Lyu 외 2024·Lee 외 2024 데이터셋, 측우기, 기상청 관측과 대조). 숫자마다 신뢰도 카드가 붙는다 — 원본에서 그대로 센 값인지, 천문 계산(JPL DE406)과 맞춰 본 비율인지, 언어모델 코더가 코딩한 층화 표본에서 잰 정밀도인지. 실록 원문을 통째로 싣지는 않으며(기사 표에는 기사 제목, 키워드 표에는 키워드 앞뒤 짧은 발췌가 있고, 코딩 표 등에는 판정·대조 근거로 옮긴 원문 조각이 있다. 짧은 기사는 발췌나 인용이 곧 기사 전체이고, 정밀도 표본의 경연 기사 110건은 기사 전체를 옮겼다. 범위는 LICENSE.md) 기사마다 국사편찬위원회 원문으로 연결한다.

34 metrics in seven series (volume, editions, sky and weather, politics, justice and society, and — added in 1.2 — 'Record and sky: three sources', which classifies by type 13,337 astronomy articles of the Goryeosa treatise, the Goryeosa-jeolyo and the Seungjeongwon Ilgi with the Sillok's codebook and the same DE406 computation, and 'The weather cell of the Seungjeongwon Ilgi', which decomposes the 104,074 daily weather cells with a token rule and checks them against the Lyu et al. 2024 and Lee et al. 2024 datasets, the rain gauge and KMA observations) computed over the 414,501 articles (33 editions) of the NIKH XML releases (381,701 for Taejo–Cheoljong under KOGL Type 1, 32,800 for Gojong and Sunjong under KOGL Type 4). Every metric carries a reliability card: exact count, external match against astronomical computation (JPL DE406), or sampled precision from coded stratified samples. The records are not republished as a whole (the article and keyword tables carry titles and short keyword excerpts; the coding tables and a few others keep the source text each judgment or comparison rests on, for short articles and the 110 royal-lecture sample articles the whole article — see LICENSE.md); every article links to the NIKH site.

## 저장소 구성 / Layout

| path | content |
|---|---|
| `docs/` | the built site (GitHub Pages source): `ko/`, `en/`, `data/` |
| `data/` | derived CSVs (one per table), `datapackage.json`, `coding/` (codebooks and every coding judgment) |
| `src/` | `registry.py` (every metric's definition, in one place) and `takeaways.py` (page takeaways), `build_articles.py`, `check_articles.py`, `extract_keywords.py`, `export_coding_input.py`, `astro.py`, `espenak.py`, `check_calendar.py`, `metrics_a.py`–`metrics_e.py`, `merge_coding.py`, `reliability.py`, `build_site.py`; 1.2: `build_articles_ext.py` (Goryeosa, Jeolyo, Ilgi tables), `weather_tokens.py` (token rule R1), `astro_ext.py` (918–1910, two sites), `export_coding_input_ext.py`, `check_coding.py`, `metrics_f.py`, `metrics_g.py`, `site_ext.py`, `fetch_asos.py`; 1.2.1: `extract_keywords_sillok_ext.py`; 1.2.10: `rel_gloss.py`; 1.2.11: `site_nav.py`; 1.2.13: `fig_notes.py` (the plain-language notes under every chart); 1.2.15: `term_gloss.py` (this site's abbreviations and technical words, explained on the pages that use them) |

## 공개 자료로 재현되는 범위 / What the public files reproduce

- `data/*.csv` 의 지표 표는 `data/articles.csv.gz`(기사 테이블)·천문 표(`solar_eclipses_seoul.csv` 등)·코딩 표에서 다시 계산할 수 있다. 사이트(`docs/`)는 `python src/build_site.py --derived data --out site` 로 `data/` 에서 다시 만들 수 있다(기사 중앙값은 `articles.csv.gz` 에서 읽는다).
- 기사 테이블과 천문 표 자체를 처음부터 다시 만들려면 원자료(공공데이터포털 XML, JPL DE406, Espenak 목록)를 아래 경로에 내려받아야 한다. 원자료와 작업 중간물(parquet)은 이 저장소에 없다.
- The metric tables in `data/*.csv` can be recomputed from `data/articles.csv.gz`, the astronomy tables and the coding tables; the site can be rebuilt from `data/` with `python src/build_site.py --derived data --out site`. Rebuilding the article table and the astronomy tables from scratch needs the raw sources (data.go.kr XML, JPL DE406, the Espenak catalog), which are not in this repository.

## 다시 만들기 / Rebuild

```
pip install pandas pyarrow numpy scipy skyfield jplephem korean_lunar_calendar
# put the NIKH XML zips (data.go.kr 15053647 and 15053646), the NIKH person zip (15053645), the AKS roster XML (15052752),
# JPL de406.bsp and the Espenak 5MCSEcatalog.txt under data/raw/ as named in the scripts
# 1.2 adds: the NIKH Goryeosa, Goryeosa-jeolyo and Seungjeongwon Ilgi zips under data/raw/, and under data/raw/external/: NASA 5MKLEcatalog.txt,
# the JPL SBDB comet query (sbdb_query.api, sb-kind=c, tp before 1911), the Zenodo files of Lyu et al. 2024 and Lee et al. 2024, KMA ASOS daily CSVs (fetch_asos.py needs a data.go.kr key)
python src/build_articles.py && python src/check_articles.py
python src/check_calendar.py && python src/astro.py && python src/espenak.py
python src/extract_keywords.py
python src/metrics_a.py && python src/metrics_b.py && python src/metrics_c.py && python src/metrics_d.py && python src/metrics_e.py
python src/build_articles_ext.py all && python src/astro_ext.py
python src/metrics_f.py && python src/metrics_g.py
python src/reliability.py && python src/build_site.py --out docs
```

## 출처 표시 / Attribution

자료별 출처 표시(쓴 판의 정식 이름과 주소)와 이용 조건은 `LICENSE.md` 에 모두 적었다. 공공누리 제1유형·제한 없음 자료의 출처 표시 문단은 다음과 같다. · The attribution for each source and its terms are in `LICENSE.md`; the attribution paragraph for the KOGL Type 1 and unrestricted sources is:

> 본 저작물은 '교육부 국사편찬위원회'가 공공누리 제1유형으로 개방한 「교육부 국사편찬위원회_조선왕조실록 정보_실록원문_20260821」(https://www.data.go.kr/data/15053647/fileData.do), 「교육부 국사편찬위원회_승정원일기 정보_20260818」(https://www.data.go.kr/data/15064218/fileData.do), 「교육부 국사편찬위원회_한국사데이터베이스 정보_고려사절요 원문_20230518」(https://www.data.go.kr/data/15115521/fileData.do)과 '기상청'이 공공누리 제1유형으로 개방한 「기상청_지상(종관, ASOS) 일자료 조회서비스」(https://www.data.go.kr/data/15059093/openapi.do)를 이용하였으며, 해당 저작물은 공공데이터포털에서 무료로 내려받거나 조회할 수 있습니다. '교육부 국사편찬위원회'가 이용허락범위 제한 없이 개방한 「교육부 국사편찬위원회_조선왕조실록 정보_부가정보 인물 데이터_20231101」(https://www.data.go.kr/data/15053645/fileData.do)·「교육부 국사편찬위원회_한국사데이터베이스 정보_고려사 원문_20221103」(https://www.data.go.kr/data/15053637/fileData.do)과 '한국학중앙연구원'이 개방한 「한국학중앙연구원_조선조문과급제자_20200929」(https://www.data.go.kr/data/15052752/fileData.do)도 이용하였습니다.

고종·순종실록(「교육부 국사편찬위원회_조선왕조실록 정보_고순종실록 원문_20260821」, 15053646, 공공누리 제4유형)은 건수 계산과 사형 표본 38건의 판정에만 썼고, 그 제목·발췌·인용은 싣지 않았다. 승정원일기 날씨 대조 자료는 Lyu 외(Zenodo doi:10.5281/zenodo.8382243)와 Lee, Shin & Hong(Zenodo doi:10.5281/zenodo.11076768)이며 둘 다 CC BY 4.0 이다. 원 파일은 재배포하지 않고 일치율·대조 집계와, 두 자료의 읽기값을 나란히 적은 차이 목록만 싣는다. 천문 계산은 NASA/JPL DE406, 일식·월식 목록은 Espenak & Meeus (NASA/TP-2006-214141, NASA/TP-2009-214173), 혜성 근일점은 NASA/JPL Small-Body Database 를 썼다. · The Gojong and Sunjong records (NIKH, 'Veritable Records of Gojong and Sunjong — original text', version 20260821, 15053646, KOGL Type 4) are used only for counts and for coding 38 articles of the death-penalty sample; no title, excerpt or quotation from them is published. The weather comparison data are the Zenodo datasets of Lyu et al. (doi:10.5281/zenodo.8382243) and of Lee, Shin & Hong (doi:10.5281/zenodo.11076768), both CC BY 4.0; their files are not redistributed, only agreement rates, comparison summaries and difference lists that show the readings of both sources. Astronomy from NASA/JPL DE406, eclipse catalogs from Espenak & Meeus (NASA/TP-2006-214141, NASA/TP-2009-214173), comet perihelia from the NASA/JPL Small-Body Database.

## 라이선스 / License

Code: MIT. Site text and this project's own contributions: CC BY 4.0. Derived tables keep each source's terms: KOGL Type 1 and unrestricted sources (attribution above), two CC BY 4.0 Zenodo datasets, and KOGL Type 4 for the Gojong and Sunjong rows. See `LICENSE.md`.

## 이번 판 / This version

1.2.15 (2026-12-21) — 낱말 풀이: JD · DE406 · ΔT 같은 약어와 내합 · 능범 · 객성 · 중앙값 같은 전문 용어를 그 낱말이 나오는 면마다 「이 면의 낱말」(카드가 없는 면은 끝의 「낱말 풀이」)에 풀었다(그림 설명이 이미 푼 면은 빼고). 금성 면 공식의 위상 서술을 실제 계산대로 바로잡았다. 수치 · 그림 · 자료 행은 그대로다. 판마다 바뀐 것은 사이트 방법 면의 「판」에 있다.

1.2.15 (2026-12-21) — glosses: abbreviations such as JD, DE406 and ΔT and technical words such as inferior conjunction, 犯, 客星 and median are explained on every page that uses them (except where a chart caption already explains them), under 'Words used on this page' (or a terms section at the end of pages without a reliability card). The Venus page's formula now states the phase as it is computed. No number, chart or data row changed. The Versions section of the Method page lists the changes in each version.

## 인용 / Citation

Kwon, Bowon (2026). *Sillok Metrics* 1.2.15. https://bowonkwon.github.io/Sillok-Metrics/

## 일러두기 · Note

이 저장소의 자료는 엮은이가 개인적으로 공부하며 엮은 것입니다. 엮은이가 속한 기관의 견해나 업무와는 관계가 없습니다.

These are personal study materials and do not represent the views or work of any institution the editor belongs to.
