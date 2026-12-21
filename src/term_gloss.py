# -*- coding: utf-8 -*-
"""Plain-language notes for the abbreviations and technical words of this site (1.2.15).

rel_gloss.py (shared with Munjip Metrics) explains the words of the reliability cards. The words below belong to this
site only: time scales and day counts (JD, JDN, TT, UT1, ΔT), the ephemeris (DE406), astronomical and record words
(conjunction, elongation, 太白晝見, 犯, 客星, perihelion), statistics (median, standard error, uniform distribution),
coding words (v1/v2, yes/no, overrides, false hits) and source names (NIKH, KOGL). A reader met them unexplained in the
reader tests of 2026-11-17 and 2026-12-21.

`add_terms(body, lang, where)` adds a note for each word the page uses, after the reliability-card words (the same
paragraph) or, on a page without a card, in the terms section at the end of the page. A word the page already explains
in its own text (the `done` pattern) is not explained again. Only page text counts: charts, navigation, scripts and
styles are left out, as in rel_gloss.
"""
from __future__ import annotations

import re

from rel_gloss import page_text, HEAD, HEAD_PAGE

# (key, Korean trigger, English trigger, Korean done, English done, Korean note, English note)
# A trigger of None means the word is not glossed in that language. Order = order of the notes.
TERMS = [
    ("jd", r"\bJD\b|율리우스일", r"\bJD\b|Julian dates?\b",
     None, None,
     "<b>JD(율리우스일)</b> — 율리우스력으로 기원전 4713년 1월 1일 정오부터 하루씩 이어 센 날 수. 소수 자리는 하루 안의 시각이다. 음력 · 양력처럼 달력이 달라도 두 때 사이의 날 수를 뺄셈 한 번으로 잴 수 있다.",
     "<b>JD (Julian date)</b> — the count of days, with the fraction giving the time of day, since noon on 1 January 4713 BC in the Julian calendar. Whatever calendar a date was written in, the days between two moments are one subtraction."),
    ("jdn", r"\bJDN\b", r"\bJDN\b",
     None, None,
     "<b>JDN(율리우스 일 번호)</b> — 날마다 하나씩 붙인 정수 번호로, 그날 정오의 JD 와 같다. 두 날짜의 JDN 을 빼면 그 사이 날 수가 나오므로, 음력으로 적힌 날과 양력으로 적힌 날(실록은 1896년부터)을 같은 잣대로 잴 수 있다.",
     "<b>JDN (Julian day number)</b> — the whole number given to each day, equal to the JD at its noon. Subtracting two JDNs gives the days between them, so dates written in the lunar calendar and in the solar calendar (the Veritable Records use it from 1896) are measured alike."),
    ("tt", r"\bTT\b", r"\bTT\b",
     None, None,
     "<b>TT(지구시)</b> — 지구 자전의 흔들림과 상관없이 고르게 흐르도록 정한 천문 계산용 시각.",
     "<b>TT (Terrestrial Time)</b> — the uniform time scale used for astronomical computation, independent of the irregular rotation of the Earth."),
    ("ut1", r"\bUT1\b", r"\bUT1\b",
     None, None,
     "<b>UT1(세계시)</b> — 지구가 실제로 자전한 만큼을 따라가는, 그리니치 기준의 평균 태양시. 자전이 고르지 않아 TT 와 조금씩 벌어진다.",
     "<b>UT1 (Universal Time)</b> — mean solar time at Greenwich as set by the Earth's actual rotation; because the rotation is irregular, it drifts against TT."),
    ("dt", r"ΔT", r"ΔT",
     None, None,
     "<b>ΔT(델타 T)</b> — TT 와 UT1 의 차(TT − UT1). 지구 자전이 길게 보아 느려져 온 탓에, 오랜 기간을 놓고 보면 대체로 거슬러 올라갈수록 커지고 불확실해진다. 망원경 관측 이전 시대의 값은 옛 일식 · 월식 기록 등에 맞춘 모형으로 정한다.",
     "<b>ΔT (delta T)</b> — the difference TT − UT1. Because the Earth's rotation has slowed over the long run, it is broadly larger, and less certain, the further back one goes; for the centuries before telescopic observation it is a model value fitted to records such as ancient eclipses."),
    ("lmt", r"지방평균시", r"local mean time",
     None, None,
     "<b>지방평균시</b> — 그 땅의 경도에 맞춘 평균 태양시. 서울(동경 126.978°)은 그리니치보다 8시간 28분쯤(126.978 ÷ 15 ≈ 8.47시간) 빠르다.",
     "<b>Local mean time</b> — mean solar time set to the longitude of the place. Seoul (126.978° E) is about 8 h 28 min (126.978 ÷ 15 ≈ 8.47 h) ahead of Greenwich."),
    ("de406", r"DE406", r"DE406",
     r"DE406\s*\(미국", r"DE406, the NASA|DE406 \(the table",
     "<b>DE406</b> — 미국 항공우주국(NASA) 제트추진연구소(JPL)가 1997년에 만든 태양 · 달 · 행성의 위치 계산표(천체력). 기원전 3000년 무렵부터 서기 3000년까지를 다룬다. 이 사이트는 이것으로 합삭 · 일식 · 월식과 금성의 내합 · 이각을 계산했다.",
     "<b>DE406</b> — a table of the positions of the Sun, Moon and planets (an ephemeris) made in 1997 by NASA's Jet Propulsion Laboratory (JPL), covering roughly 3000 BC to AD 3000. This site computes new moons, eclipses and the inferior conjunctions and elongation of Venus from it."),
    ("julian", r"율리우스력", r"Julian calendar|dates are Julian",
     None, None,
     "<b>율리우스력</b> — 4년마다 윤년을 두는 옛 서양 양력. 1582년 10월 일부 가톨릭 나라부터 지금의 그레고리력으로 바뀌었고(그곳에서는 10월 4일 다음 날이 15일), 그 무렵 두 달력은 열흘 차이가 났다. 이 사이트는 1582년 10월 15일 이전 날짜를 율리우스력으로 적는다.",
     "<b>Julian calendar</b> — the older Western solar calendar with a leap year every four years, replaced by the present Gregorian calendar beginning in some Catholic countries in October 1582 (where 4 October was followed by 15 October), when the two differed by ten days. This site writes dates before 15 October 1582 in the Julian calendar."),
    ("newmoon", r"합삭", r"\bnew moons?\b",
     r"합삭\(달이", None,
     "<b>합삭(合朔)</b> — 달이 해와 같은 방향에 와서 보이지 않게 되는 때(새달). 역법은 계산한 합삭이 든 날을 그 달 초하루(朔)로 삼지만, 옛 기록의 초하루는 오늘의 계산과 하루 다른 달이 있다. 일식은 합삭 무렵에만 일어난다.",
     "<b>New moon</b> — the moment the Moon is in the same direction as the Sun and cannot be seen. The calendar makes the day of the computed new moon the first of the lunar month, though in old records some months begin a day off today's computation. Solar eclipses happen only around a new moon."),
    ("ganji", r"간지", r"\bganji\b|sexagenary",
     None, None,
     "<b>간지(干支)</b> — 갑자 · 을축 … 으로 이어지는 60개 이름. 날마다 차례로 붙여 60일마다 되풀이되므로, 기록의 날짜를 따로 확인하는 데 쓴다.",
     "<b>Ganji (sexagenary day name)</b> — one of 60 names (gapja, eulchuk …) given to the days in turn and repeating every 60 days, so a record's date can be checked against them."),
    ("conj", r"내합", r"(?i:inferior conjunction)",
     r"내합 = |이때를 내합이라", r"Inferior conjunction = ",
     "<b>내합</b> — 지구에서 볼 때 금성이 해와 지구 사이, 해와 거의 같은 방향을 지나는 때. 이 무렵의 금성은 보통 햇빛에 묻혀 맨눈으로 보기 어렵다.",
     "<b>Inferior conjunction</b> — the time when Venus, seen from the Earth, passes between the Sun and the Earth, in nearly the same direction as the Sun; around it the planet is usually lost in the Sun's glare to the naked eye."),
    ("synodic", r"회합주기", r"(?i:synodic (?:period|cycle))",
     r"회합주기 = ", r"Synodic period = ",
     "<b>회합주기</b> — 지구에서 볼 때 금성이 해에 대해 같은 자리(예: 내합)로 돌아오는 데 걸리는 날수. 평균 583.92일이다(한 번 한 번은 며칠씩 다르다).",
     "<b>Synodic period</b> — the days Venus takes, seen from the Earth, to return to the same place relative to the Sun (inferior conjunction, for example): 583.92 days on average (single cycles vary by a few days)."),
    ("taebaek", r"太白晝見|太白經天|태백주현", r"太白晝見|太白經天",
     r"낮에 보였다는 太白晝見", None,
     "<b>태백주현 · 태백경천</b> — 금성(太白)을 낮에 보았다는 기록의 두 표현. 태백주현(太白晝見: 금성이 낮에 보였다), 태백경천(太白經天: 금성이 하늘을 지났다 — 『한서』 천문지에 붙은 진작(晉灼)의 주석은 낮에 남쪽 한가운데(午) 위에 보이는 것을 經天이라 했다).",
     "<b>太白晝見, 太白經天</b> — two ways the records say Venus (太白, taebaek) was seen by day: 太白晝見 (taebaek juhyeon), 'Venus appeared in daytime'; 太白經天 (taebaek gyeongcheon), 'Venus crossed the sky', which Jin Zhuo's note to the astronomy treatise of the Book of Han explains as being seen by day above the south point of the sky (午)."),
    ("elong", r"이각", r"\belongation\b",
     r"이각\(태양과의 각거리\)", None,
     "<b>이각</b> — 하늘에서 행성이 해로부터 떨어진 각도.",
     "<b>Elongation</b> — the angle in the sky between a planet and the Sun."),
    ("sep", r"각거리", r"(?:angular|minimum) separation",
     None, None,
     "<b>각거리</b> — 하늘에서 두 천체 사이를 잰 각도(°). 보름달의 지름이 0.5° 쯤이다.",
     "<b>Angular separation</b> — the angle (°) between two bodies in the sky; the full Moon is about 0.5° across."),
    ("beom", r"능범|凌犯|月犯", r"\bappulse|犯",
     None, None,
     "<b>능범(凌犯) · 犯</b> — 달이나 행성이 어떤 별(별자리의 별, 다른 행성 포함)에 바싹 다가갔다고 적은 말. 기록은 「月犯X」(달이 X 를 범했다)처럼 犯(범할 범) 자로 적는다. 이름을 가려낸 쌍에서 그날 밤의 가장 가까운 각거리를 계산해 보면 기록마다 크게 달라, 이 기록 전체를 하나의 각도 기준으로 읽기 어렵다.",
     "<b>犯 (beom, 'trespass')</b> — the records' word for the Moon or a planet coming close to a star (a star of a constellation, or another planet), as in 月犯X, 'the Moon trespassed on X'. The smallest separations computed for that night, for the pairs whose names can be identified, vary widely from record to record, so no single angle fits them all."),
    ("perihelion", r"근일점", r"perihel",
     None, None,
     "<b>근일점</b> — 혜성이나 행성이 궤도에서 해에 가장 가까워지는 자리(또는 그때). 혜성은 대개 이 무렵 가장 밝고 꼬리가 길다.",
     "<b>Perihelion</b> — the point (or moment) at which a comet or planet comes closest to the Sun in its orbit; comets are usually brightest, with the longest tails, around then."),
    ("guest", r"客星|객성", r"客星|[Gg]uest[- ]stars?",
     r"객성 =", r"Guest star =",
     "<b>객성(客星)</b> — 늘 보이던 별이 아닌데 잠시 나타났다 사라진 별을 두루 이르던 말. 오늘날의 신성 · 초신성 · 혜성 따위가 여기 든다.",
     "<b>客星 (gaekseong, 'guest star')</b> — the old name for any star that appeared for a while where none had been seen; today's novae, supernovae and comets among them."),
    ("median", r"중앙값", r"\b[Mm]edian\b",
     r"중앙값 =", r"Median =",
     "<b>중앙값</b> — 값을 크기순으로 늘어놓았을 때 한가운데 오는 값(값이 짝수 개면 가운데 두 값의 평균). 몇몇 아주 큰 값에 끌려가지 않는다.",
     "<b>Median</b> — the middle value when the values are put in order of size (with an even number of values, the mean of the middle two); a few very large values do not pull it."),
    ("se", r"표준오차", r"standard error",
     None, None,
     "<b>표준오차</b> — 같은 방법으로 거듭 추정한다면 추정값이 얼마나 흩어질지를 나타내는 값. 작을수록 추정이 덜 흔들리지만, 작아도 한쪽으로 치우쳐 있을 수는 있다.",
     "<b>Standard error</b> — how much an estimate would scatter if it were made again and again the same way; a small one means a steadier estimate, though it can still be off in one direction."),
    ("uniform", r"균등 분포|균등이면", r"uniform distribution",
     None, None,
     "<b>균등 분포</b> — 정한 범위 안에서 길이가 같은 구간이면 어디든 값이 들 확률이 같다고 칠 때의 분포. 금성 면에서는 기록일의 위상이 금성 주기 한 바퀴 안에 고르게 퍼진다고 가정할 때의 비율(±90일이면 180 ÷ 583.92 ≈ 30.8%)을 견주는 기준으로 쓴다.",
     "<b>Uniform distribution</b> — within a set range, any two stretches of the same length being equally likely to hold a value. On the Venus page it gives the share to expect if the phases of the record days were spread evenly over one turn of Venus's cycle (±90 days: 180 ÷ 583.92 ≈ 30.8%)."),
    ("version", r"(?<![/\w.])v[12](?![/\w])", r"(?<![/\w.])v[12](?![/\w])",
     None, None,
     "<b>v1 · v2(코드북의 판)</b> — 판정 기준의 판 번호. v1 은 1.0 의 기준이고, v2 는 1.2 에서 v1 으로 판정이 갈렸던 경계 사례를 미리 정해 둔 기준이다. 실록의 일식과 노비 표본은 같은 기사를 v2 로 다시 코딩했고, 다른 사료의 일식에는 v2 를 처음부터 적용했다.",
     "<b>v1, v2 (codebook versions)</b> — editions of the judging rules. v1 is the 1.0 codebook; v2 is the 1.2 codebook, which settles in advance the boundary cases on which v1 judgments split. The solar-eclipse articles of the Veritable Records and the slave sample were coded again under v2; the solar-eclipse articles of the other sources were coded under v2 from the start."),
    ("yesno", r"\byes\b|\bno 로", r"\byes\b|'no'",
     None, None,
     "<b>yes · no</b> — 코딩 표에 적힌 「해당한다」 · 「해당하지 않는다」 값. 판단을 유보한 기사를 no 로 센 표본이 있고, 편집 규칙(override)이 있는 표본은 최종값이 코더 판정과 다를 수 있다.",
     "<b>yes, no</b> — the 'applies' and 'does not apply' values of the coding tables. Some samples count undecided articles as no, and where an editing rule (override) exists the final value can differ from the coder's."),
    ("slaverule", r"형벌·추국·양도·신역", r"punishment, interrogation, transfer, labor duty",
     None, None,
     "<b>v2 의 네 경우</b> — 키워드 표본의 기사가 노비에 관한 것인지 가를 때, 노비 신분이 사안의 처리를 바꾸므로 yes 로 미리 정해 둔 경계 사례 네 가지. 형벌(노비라서 형량 · 절차가 달라지는 기사), 추국 · 심문(推鞫: 왕명으로 의금부 등이 중죄인을 신문하던 절차 — 신문 대상이 노비이고 그 신분이 쟁점인 기사), 양도 · 상속 · 증여(노비를 재산으로 주고받는 기사), 신역 · 군역 · 공납(身役: 몸에 지운 의무 — 노비가 몸으로 지거나 대신 바치는 역). 노비 신분의 변동(면천 · 속량 등)을 다루는 기사도 넷째에 든다.",
     "<b>The four contexts of v2</b> — the four boundary cases fixed in advance as yes when judging whether a keyword-sample article is about slaves, because slave status changes how the matter is handled: punishment (the penalty or procedure differs because the person is a slave), interrogation (chuguk, the interrogation of a suspect in a grave case by royal order, where the person questioned is a slave and that status is at issue), transfer (slaves given, inherited or granted as property) and labor duty (the service a slave owed in person or paid in its place). Articles on changes of slave status (manumission and the like) fall under the fourth."),
    ("override", r"override", r"override",
     None, None,
     "<b>편집 override</b> — 코딩이 끝난 뒤 편집자가 정해 둔 규칙이나 기사 목록으로 코더의 판정을 고친 것. 혜성 표본은 목록에 든 9건(혜성이 사라졌다는 보고 4건과 객성을 다시 보지 못했다는 보고 1건 포함)을 yes 로 두었고, 그 가운데 판정이 실제로 바뀐 것은 5건이다. 코더 판정 파일은 고치지 않고, 규칙과 목록은 overrides.json 에 공개한다.",
     "<b>Editorial override</b> — a coder's judgment changed by a rule or an article list the editors fixed after the coding. In the comet sample the 9 listed articles (including four reports of a comet disappearing and one of a guest star not being seen again) are set to yes; 5 of them changed a judgment. The coder files are not changed; the rules and lists are published in overrides.json."),
    ("falsehit", r"오탐", r"\b[Ff]alse hits?\b",
     None, None,
     "<b>오탐</b> — 키워드에는 걸렸으나 실제로는 그 지표가 찾는 뜻이 아닌 것(헛짚은 것). 키워드가 사람 이름의 일부로 나온 경우가 그 예다.",
     "<b>False hits</b> — articles the keyword caught that do not carry the meaning the metric looks for, such as a keyword that is part of a personal name."),
    ("main_ed", r"본실록", r"[Pp]rincipal editions?",
     r"본실록 = ", r"Principal editions = ",
     "<b>본실록</b> — 왕대마다 하나씩 세는 판본(수정 · 개수실록, 숙종실록보궐정오, 광해군일기 중초본, 순종실록부록을 뺀 27종).",
     "<b>Principal editions</b> — one edition counted per reign (27; the revised and supplemented editions, the Sukjong supplement-and-corrections volume, the second draft of the Gwanghaegun Diary and the Sunjong appendix are left out)."),
    ("nikh", r"국편", r"\bNIKH\b",
     None, None,
     "<b>국편</b> — 국사편찬위원회의 줄임말. 실록 · 승정원일기 · 고려사 원문 데이터를 공개한 기관이다.",
     "<b>NIKH</b> — the National Institute of Korean History, which releases the text data of the Veritable Records, the Seungjeongwon Ilgi and the Goryeosa."),
    ("kogl", r"공공누리", r"\bKOGL\b",
     None, None,
     "<b>공공누리</b> — 공공기관 저작물의 이용 조건을 밝히는 한국의 이용허락 표시. 제1유형은 출처만 밝히면 상업적 이용 · 변경도 되고, 제4유형은 출처를 밝히되 상업적 이용과 변경이 금지된다.",
     "<b>KOGL (Korea Open Government License)</b> — the Korean license marks for public-sector works. Type 1 allows commercial use and changes with attribution; Type 4 requires attribution and forbids commercial use and changes."),
    ("million", r"\d\.\dM\b", r"\d\.\dM\b",
     None, None,
     "<b>M</b> — 백만. 52.5M 은 약 5,250만이다.",
     "<b>M</b> — million: 52.5M is about 52,500,000."),
]


def terms(text: str, lang: str) -> list[str]:
    i, d = (1, 3) if lang == "ko" else (2, 4)
    out = []
    for g in TERMS:
        if g[i] and re.search(g[i], text) and not (g[d] and re.search(g[d], text)):
            out.append(g[0])
    return out


def note(keys, lang: str) -> str:
    j = 5 if lang == "ko" else 6
    return "<br>".join(g[j] for g in TERMS if g[0] in keys)


_REL_END = re.compile(r'(<div class="spec rel">.*?)(</dd></dl></div>)', re.S)


def add_terms(body: str, text: str, lang: str, where: str = "card") -> str:
    """text: the page text before any notes were added (so the notes do not trigger each other).
    where='card': into the card's words paragraph (rel_gloss put it there) or a new one at the card's end.
    where='end': into the terms section at the end of the page (rel_gloss may have made it) or a new one."""
    keys = terms(text, lang)
    if not keys:
        return body
    n = note(keys, lang)
    if where == "card":
        m = _REL_END.search(body)
        if not m:
            return body
        card = m.group(0)
        if '<p class="gl">' in card:
            i = m.start() + card.rindex("</p>")
            return body[:i] + "<br>" + n + body[i:]
        p = f'<p class="gl"><span class="glh">{HEAD[lang]}</span>{n}</p>'
        return body[:m.start(2)] + p + body[m.start(2):]
    i = body.find('<h2 id="terms">')
    if i >= 0:
        j = body.index("</p>", i)
        return body[:j] + "<br>" + n + body[j:]
    sec = f'<h2 id="terms">{HEAD_PAGE[lang]}</h2><p class="gl">{n}</p>'
    return body[:-6] + sec + "</div>" if body.endswith("</div>") else body + sec
