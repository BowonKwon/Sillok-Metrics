# -*- coding: utf-8 -*-
"""Plain-language notes for every chart (1.2.13).

Each chart gets a one-line introduction above it and, below it, short named paragraphs: in short / how the chart works /
reading one value / the numbers / easy to misread / terms. One function per chart template; every number in the notes
is computed here from the same tables the chart is drawn from, so a rebuild with new data rewrites the sentences too.

Color words name the hue only (blue, brown, gray-green): the series colors keep their hue in the light and the dark
theme, while which of two colors looks lighter changes between the themes.
"""
from __future__ import annotations

import html
import re

LAB = {"ko": dict(glance="한눈에", how="그림 보는 법", one="숫자 하나 읽어 보기", nums="수로 보면", mis="잘못 읽기 쉬운 것", terms="낱말 풀이"),
       "en": dict(glance="In short", how="How the chart works", one="Reading one value", nums="The numbers", mis="Easy to misread", terms="Terms")}

NOTE_CSS = (".fi{font-size:.92rem;color:var(--fg);margin:1.1rem 0 .45rem;line-height:1.55;max-width:none}"
            "figure .fi{margin-top:0}"
            ".cp{margin:.45rem 0;max-width:none;word-break:keep-all;overflow-wrap:anywhere}"
            ".cp b{color:var(--fg);font-weight:700;margin-right:.35rem}")


def _e(s) -> str:
    return html.escape(str(s), quote=False)


_BATCHIM_DIGIT = {"0": True, "2": False, "3": True, "4": False, "5": False, "6": True, "9": False}
_JOSA = re.compile(r"(\d[\d,]*(?:\.\d+)?)(%?)(이다|으로|은|는|이|가|을|를|과|와|로|다)(?![가-힣])")
_PAIRS = {"은": ("은", "는"), "는": ("은", "는"), "이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "과": ("과", "와"), "와": ("과", "와")}


def _num_batchim(num: str, pct: str):
    """Whether a number read aloud in Korean ends in a final consonant: True, False, or None for ㄹ (일 · 칠 · 팔, which take 로)."""
    if pct:
        return False   # 퍼센트
    d = num.replace(",", "")
    if "." not in d and d.rstrip("0") != d:
        return True   # 십 · 백 · 천 · 만
    last = d[-1]
    return None if last in "178" else _BATCHIM_DIGIT[last]


def fix_josa(text: str) -> str:
    """Korean particles after numbers follow how the number is read (123,142는, 1,451은, 0.68이다, 9건으로)."""
    def one(m):
        num, pct, j = m.groups()
        b = _num_batchim(num, pct)
        if j == "이다":
            return m.group(0)
        if j == "다":
            return num + pct + ("이다" if b in (True, None) else "다")
        if j in ("으로", "로"):
            return num + pct + ("으로" if b is True else "로")
        a, c = _PAIRS[j]
        return num + pct + (a if b in (True, None) else c)
    text = re.sub(r"(\d)(건|일|년|명|종|권)다(?![가-힣])", r"\1\2이다", _JOSA.sub(one, text))
    return re.sub(r"건로(?![가-힣])", "건으로", text)


def caption(parts, lang) -> str:
    L = LAB[lang]
    fx = fix_josa if lang == "ko" else (lambda x: x)
    return "".join(f'<p class="cp"><b>{L[k]}</b>{_e(fx(t))}</p>' for k, t in parts if t)


def figx(svg: str, note: dict, legend: str = "") -> str:
    """Introduction above the chart, the chart, the named paragraphs below it."""
    if not svg:
        return ""
    lang = note["lang"]
    tail = note.get("raw", "")   # html kept from the old caption (a gloss-skip marker)
    intro = fix_josa(note["intro"]) if lang == "ko" else note["intro"]
    return (f'<p class="fi">{_e(intro)}</p><figure>{legend}{svg}<figcaption>{caption(note["parts"], lang)}{tail}</figcaption></figure>')


def legend_html(entries) -> str:
    """entries: [(css color, label)] — a key above the chart, outside the SVG."""
    return '<div class="legend">' + "".join(f'<span style="--c:{c}">{_e(n)}</span>' for c, n in entries) + "</div>"


# ----------------------------------------------------------------- small helpers
def n0(v) -> str:
    return f"{v:,.0f}"


def pc(v, d=1) -> str:
    return f"{v * 100:.{d}f}%"


def _batchim(word: str) -> bool:
    ch = str(word).strip()[-1:]
    return bool(ch) and "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 != 0


def jo(word, a: str, b: str) -> str:
    """Korean particle after a word: a after a final consonant (은/이/을/과), b after a vowel (는/가/를/와)."""
    return f"{word}{a if _batchim(word) else b}"


YEAR = {"ko": "가로의 해는 음력 해를 서기 연도로 적은 것이다(1896년부터는 양력 해). 그래서 음력 11·12월 기사 가운데 일부는 양력으로는 다음 해에 든다.",
        "en": "Years are lunar years labeled with their Western year number (solar years from 1896), so some articles of the 11th and 12th lunar months fall in the next year by the solar calendar."}
MAIN = {"ko": "본실록 = 왕대마다 하나씩 세는 판본(수정 · 개수실록, 숙종실록보궐정오, 광해군일기 중초본, 순종실록부록을 뺀 27종).",
        "en": "Principal editions = one edition counted per reign (27; the revised and supplemented editions, the Sukjong supplement-and-corrections volume, the second draft of the Gwanghaegun Diary and the Sunjong appendix are left out)."}
KEYWORD = {"ko": "키워드 기사 = 정해 둔 표현이 하나라도 나오는 기사. 그 일이 실제로 있었는지는 따지지 않고 낱말만 보고 센다.",
           "en": "Keyword article = an article in which at least one of the listed expressions occurs; it is counted on the words alone, whether or not the event took place."}


def note(lang, intro, parts, raw=""):
    return dict(lang=lang, intro=intro, parts=parts, raw=raw)


# ----------------------------------------------------------------- home and reign list: the year strip
def strip(D, lang):
    y = D.yearly.set_index("year_ce").n_han
    top_y = int(y.idxmax()); top_v = float(y.max())
    ed = D.ed.set_index("edition")
    jj, ss, hh, cc = (float(ed.loc[e, "han_per_year"]) for e in ("wva", "wwa", "wxa", "wya"))
    nd = len(band_line_differ(D))   # reigns whose band ends differ from the bars' lunar years
    if lang == "ko":
        return note(lang, "1392년부터 1910년까지 해마다 실록 기사에 적힌 한자 수를 세로 막대로 늘어놓은 그림이다.", [
            ("glance", f"가장 높은 막대는 {top_y}년({n0(top_v)}자)이다. 정조 뒤로 막대가 낮아진다 — 재위 1년당 글자 수가 정조 {n0(jj)}자에서 순조 {n0(ss)}자, 헌종 {n0(hh)}자, 철종 {n0(cc)}자다."),
            ("how", "막대 하나가 한 해이고, 막대가 높을수록 그해 본실록 기사의 한자가 많다. 세로 눈금은 없다(가장 높은 막대가 위 수다). 막대 위에 커서를 두면 그해의 수가 보인다. 바탕에 두 색을 번갈아 칠한 띠 하나가 왕대 하나이고, 열다섯 해 이상에 걸친 왕대만 띠 아래에 이름을 적었다(이름 둘이 겹칠 자리면 아랫줄로 내리고, 두 줄 모두 찼으면 뺐다)."),
            ("mis", "막대 높이는 그해에 적힌 글자의 양이지 그해에 일어난 일의 양이 아니다. 왕이 바뀐 해는 앞뒤 왕대의 기사가 한 막대에 함께 든다. " + YEAR["ko"]
                    + f" 바탕의 왕대 띠는 첫 기사와 마지막 기사의 양력 해로 칠해서, 음력 해(1896년부터는 양력 해)로 센 막대와 왕대의 시작이나 끝이 한 해 어긋나는 왕대가 {nd}대 있다."),
            ("terms", MAIN["ko"])])
    return note(lang, "The number of Chinese characters in each year's Sillok articles, 1392–1910, as a row of bars.", [
        ("glance", f"The tallest bar is {top_y} ({n0(top_v)} characters). Bars are lower after Jeongjo: characters per reign-year fall from {n0(jj)} under Jeongjo to {n0(ss)} (Sunjo), {n0(hh)} (Heonjong) and {n0(cc)} (Cheoljong)."),
        ("how", "Each bar is one year; a taller bar means more characters in that year's articles in the principal editions. There is no vertical scale (the tallest bar is the value above); hover over a bar for that year's count. Each shaded band behind the bars is one reign (two shades alternate), and only reigns spanning fifteen years or more are named below the bands (a name that would overlap the one before drops to a second row, and is left out when both rows are taken)."),
        ("mis", "Bar height is the amount written about a year, not the amount that happened in it. In a year when the throne passed, the articles of both reigns share one bar. " + YEAR["en"]
                + f" The reign bands behind the bars run between the solar years of a reign's first and last articles, so for {nd} reigns the start or end of a band sits one year off the bars, which count lunar years (solar years from 1896)."),
        ("terms", MAIN["en"])])


def home_reign_bars(D, lang, kc):
    M = D.main_ed()
    top = M.loc[M.n_articles.idxmax()]; low = M.loc[M.n_articles.idxmin()]
    sj = M[M.edition == "wda"].iloc[0]
    if lang == "ko":
        return note(lang, "왕대마다 본실록에 실린 기사 수를 막대로 견준 그림이다.", [
            ("glance", f"기사가 가장 많은 왕대는 {top[kc]}({n0(top.n_articles)}건), 가장 적은 왕대는 {low[kc]}({n0(low.n_articles)}건)이다."),
            ("how", "막대 하나가 왕대 하나이고, 위에서 아래로 즉위한 차례다. 가로는 기사 수(건)이고 막대가 길수록 기사가 많다."),
            ("one", f"세종 막대의 {n0(sj.n_articles)}은 세종실록에 기사가 {n0(sj.n_articles)}건 실려 있다는 뜻이다."),
            ("mis", "재위가 길면 기사도 많아지기 쉽지만 늘 그렇지는 않다(영조는 중종보다 재위가 길어도 기사가 적다). 기록이 얼마나 촘촘했는지는 재위 1년당 값(왕대 목록 면의 그림)으로 본다. 고종 · 순종실록은 원문을 싣지 않고 수만 셌지만 세는 방법은 같다."),
            ("terms", MAIN["ko"])])
    return note(lang, "Articles per reign in the principal editions, as bars.", [
        ("glance", f"The reign with the most articles is {top[kc]} ({n0(top.n_articles)}); the one with the fewest is {low[kc]} ({n0(low.n_articles)})."),
        ("how", "Each bar is one reign, in order of accession from top to bottom. Left to right: number of articles; a longer bar means more articles."),
        ("one", f"The Sejong bar, {n0(sj.n_articles)}, means the Veritable Records of King Sejong hold {n0(sj.n_articles)} articles."),
        ("mis", "Longer reigns tend to have more articles, but not always (Yeongjo reigned longer than Jungjong and has fewer). How dense the record was is shown per reign-year (the chart on the Reigns page). The Gojong and Sunjong records are counted the same way, though their text is not published."),
        ("terms", MAIN["en"])])


def kings_han_bars(D, lang, kc, short_note):
    M = D.main_ed()
    top = M.loc[M.han_per_year.idxmax()]; low = M.loc[M.han_per_year.idxmin()]
    sj = M[M.edition == "wda"].iloc[0]
    if lang == "ko":
        return note(lang, "왕대마다 본실록 글자 수를 재위 햇수로 나눈 값, 곧 1년에 평균 몇 자를 적었는지를 견준 그림이다.", [
            ("glance", f"가장 큰 왕대는 {top[kc]}({n0(top.han_per_year)}자), 가장 작은 왕대는 {low[kc]}({n0(low.han_per_year)}자)이다."),
            ("how", "막대 하나가 왕대 하나이고, 위에서 아래로 즉위한 차례다. 가로는 재위 1년당 한자 수이고 막대가 길수록 기록이 촘촘하다."),
            ("one", f"세종 막대의 {n0(sj.han_per_year)}은 세종실록 글자 {n0(sj.n_han)}자를 재위 햇수 약 {sj.reign_years:.1f}년({n0(sj.reign_days)}일)으로 나눈 값이다."),
            ("mis", (REIGN_LEN["ko"] + short_note).strip()),
            ("terms", MAIN["ko"])])
    return note(lang, "Characters per reign-year: each reign's characters in the principal editions divided by the length of the reign, that is, how many characters were written on average in a year.", [
        ("glance", f"The highest is {top[kc]} ({n0(top.han_per_year)}); the lowest is {low[kc]} ({n0(low.han_per_year)})."),
        ("how", "Each bar is one reign, in order of accession from top to bottom. Left to right: characters per reign-year; a longer bar means a denser record."),
        ("one", f"The Sejong bar, {n0(sj.han_per_year)}, is the {n0(sj.n_han)} characters of the Veritable Records of King Sejong divided by a reign of about {sj.reign_years:.1f} years ({n0(sj.reign_days)} days)."),
        ("mis", (REIGN_LEN["en"] + short_note).strip()),
        ("terms", MAIN["en"])])


REIGN_LEN = {"ko": "재위 햇수 = 날짜 있는 첫 기사부터 마지막 기사까지의 날수(두 날 모두 넣는다)를 365.2422로 나눈 것.",
             "en": "Reign length = the days from the first to the last dated article, both days included, divided by 365.2422."}


def band_line_differ(D):
    """Principal editions whose band (solar years of the first and last dated article) and line (lunar years) end in different years."""
    out = []
    for _, r in D.main_ed().iterrows():
        y = D.yearly_ed[D.yearly_ed.edition == r.edition].year_ce
        a, b = int(r.first_solar[:4]), int(r.last_solar[:4])
        if len(y) and (a != int(y.min()) or b != int(y.max())):
            out.append((r, a, b, int(y.min()), int(y.max())))
    return out


def ribbon(D, r, lang):
    """Note under the reign ribbon. The blocks run between the solar years of the first and last dated article; the line
    below counts lunar years, so the two can end a year apart (1.2.13 v1 review)."""
    y = D.yearly_ed[D.yearly_ed.edition == r.edition].year_ce
    a, b = int(r.first_solar[:4]), int(r.last_solar[:4]); la, lb = int(y.min()), int(y.max())
    if lang == "ko":
        d = "" if (a, b) == (la, lb) else f" 이 왕대는 칸이 {a}~{b}년, 아래 선은 {la}~{lb}년이다."
        return ('<p class="cp"><b>그림 보는 법</b>가로가 1392~1910년이고, 칸 하나가 본실록 왕대 하나다. 칸은 날짜 있는 첫 기사의 양력 해부터 마지막 기사의 양력 해까지 칠해서, 음력 해(1896년부터는 양력 해)로 센 아래 선과 시작이나 끝이 한 해 어긋날 수 있다.'
                + d + ' 갈색 칸이 이 면의 왕대다. 칸 위에 커서를 두면 왕대 이름과 해가 보인다.</p>')
    d = "" if (a, b) == (la, lb) else f" For this reign the block runs {a}–{b} and the line below {la}–{lb}."
    return ('<p class="cp"><b>How the chart works</b>Left to right: 1392–1910. Each block is one reign of the principal editions, drawn between the solar years of its first and last dated articles, so its start or end can differ by one year from the line below, which counts lunar years (solar years from 1896).'
            + d + ' The brown block is the reign of this page. Hover over a block for its name and years.</p>')


def king_line(r, y, D, lang, ec):
    eds = D.ed[D.ed.king_no == r.king_no]
    others = [x for _, x in eds.iterrows() if x.edition != r.edition]
    top = y.loc[y.n_articles.idxmax()]
    few = len(y) <= 2
    yrs = [(int(v.year_ce), int(v.n_articles)) for _, v in y.sort_values("year_ce").iterrows()]
    if lang == "ko":
        oth = (" 이 왕대의 다른 판본(" + ", ".join(o[ec] for o in others) + ")은 그리지 않았다(위 판본 표).") if others else ""
        if few:
            glance = f"기사가 있는 해가 {'하나뿐이다' if len(yrs) == 1 else '둘뿐이다'}(" + ", ".join(f"{a}년 {b:,}건" for a, b in yrs) + "). 점이 적어 해마다의 흐름을 읽을 그림이 아니다."
            one = ""
        else:
            glance = f"기사가 가장 많은 해는 {int(top.year_ce)}년({n0(top.n_articles)}건)이다."
            first = y.sort_values("year_ce").iloc[0]
            one = f"선의 왼쪽 끝은 {int(first.year_ce)}년에 {r[ec]} 기사가 {n0(first.n_articles)}건이라는 뜻이다. 선 위에 커서를 두면 해마다의 수가 보인다."
        mark = ("점 하나가 그해" if len(yrs) == 1 else "두 해의 값을 선분 하나로 이었다. 선분의 양끝이 각 해" if len(yrs) == 2 else "선이 꺾이는 마디 하나가 한 해")
        return note(lang, f"{r[ec]}의 기사 수를 해마다 세어 {'점으로 찍은' if len(yrs) == 1 else '선으로 이은'} 그림이다.", [
            ("glance", glance),
            ("how", f"{mark}다. 가로는 해, 세로는 그해 {r[ec]} 기사의 수(건)이고, 높을수록 그해 기사가 많다.{oth}"),
            ("one", one),
            ("mis", "재위 첫해와 끝해는 앞뒤 왕대와 나뉘어 한 해 전체를 담지 않을 수 있다(그래도 기사가 많은 경우가 있다). " + YEAR["ko"])])
    oth = (" Other editions of this reign (" + ", ".join(o[ec] for o in others) + ") are not drawn (see the editions table above).") if others else ""
    if few:
        glance = f"Only {'one year has' if len(yrs) == 1 else 'two years have'} articles (" + ", ".join(f"{a}: {b:,}" for a, b in yrs) + "), too few points to show a course over time."
        one = ""
    else:
        glance = f"The year with the most articles is {int(top.year_ce)} ({n0(top.n_articles)})."
        first = y.sort_values("year_ce").iloc[0]
        one = f"The left end of the line means the {r[ec]} has {n0(first.n_articles)} articles in {int(first.year_ce)}. Hover over the line for the count of each year."
    mark = ("A single dot is that year" if len(yrs) == 1 else "One line segment joins the two years; each end is one year" if len(yrs) == 2 else "Each bend of the line is one year")
    return note(lang, f"Articles per year in the {r[ec]}, {'as a single dot' if len(yrs) == 1 else 'joined by a line'}.", [
        ("glance", glance),
        ("how", f"{mark}. Left to right: year; up: articles of the {r[ec]} in that year. Higher means more articles.{oth}"),
        ("one", one),
        ("mis", "The first and last years of a reign are shared with the adjoining reigns and may not cover a whole year (some still have many articles). " + YEAR["en"])])


# ----------------------------------------------------------------- metric pages
EDITION_UNIT = {"n_articles": ("건", ""), "n_han": ("자", " characters"), "han_per_year": ("자", " characters a year"), "median_len": ("자", " characters"),
                "saron_share": ("", ""), "empty_month_share": ("", "")}


def edition_bars(m, D, lang, ed, col, short_note):
    """Bars by edition (n_articles, n_han, han_per_year, median_len, saron_share, empty_month_share)."""
    mid = m["id"]; ec = "edition_ko" if lang == "ko" else "edition_en"; name = m[lang]["name"]
    share = mid in ("saron_share", "empty_month_share")
    f = (lambda v: pc(v)) if share else (lambda v: n0(v))
    uk, ue = EDITION_UNIT[mid]
    top = ed.loc[ed[col].idxmax()]
    low_v = float(ed[col].min()); lows = ed[ed[col] == low_v]
    n_main = int(ed.is_main.sum()); n_other = len(ed) - n_main
    sj = ed[ed.edition == "wda"].iloc[0]
    M = ed[ed.is_main]
    nz = int((ed[col] == 0).sum())
    nr = int((ed[col].map(f) == f(float(ed[col].min()))).sum())   # editions that show the lowest value once rounded
    zero_ko = f" 값이 0인 판본({nz}종)도 커서를 올릴 수 있게 아주 가는 막대로 남겼다." if nz else ""
    zero_en = f" Editions with a value of 0 ({nz}) keep a hairline bar so that they can be hovered." if nz else ""
    if lang == "ko":
        low_txt = (f"가장 작은 것은 {lows.iloc[0][ec]}({f(low_v)}{uk})" if len(lows) == 1 else f"값이 {'0' if low_v == 0 else f(low_v)}{uk}인 판본이 {len(lows)}종" + (f"(반올림해 {f(low_v)}{uk}로 보이는 것까지 {nr}종)" if nr > len(lows) else ""))
        glance = f"가장 큰 것은 {top[ec]}({f(top[col])}{uk}), {low_txt}이다."
        how = (f"막대 하나가 판본 하나이고, 위에서 아래로 왕대 차례다(한 왕대에 판본이 둘이면 이어서 놓았다). 가로는 {name}{'(' + uk + ')' if uk else ''}이고 막대가 길수록 값이 크다.{zero_ko} "
               f"파란 막대 {n_main}개는 본실록, 회녹색 막대 {n_other}개는 뒤에 다시 엮었거나 따로 전하는 판본이다 — 수정실록 · 개수실록(뒤에 고쳐 다시 펴낸 것), 보궐정오(빠진 것을 깁고 틀린 것을 바로잡은 보충본), 광해군일기 중초본(초고를 고치고 덧붙인 중간 교정본으로, 정초본의 앞 단계), 순종실록부록(1910년 8월 29일부터의 기록을 붙인 부록).")
        if mid == "n_articles":
            one = f"세종실록 막대의 {n0(sj.n_articles)}은 세종실록에 기사가 {n0(sj.n_articles)}건 실려 있다는 뜻이다(날짜 없는 기사 포함, 날짜 있는 기사는 {n0(sj.n_dated)}건 — 아래 표)."
            mis = "재위가 길면 기사도 많아지기 쉽지만 늘 그렇지는 않다. 기록이 얼마나 촘촘했는지는 「재위 1년당 글자 수」 지표로 본다. 기사 한 건의 길이도 판본마다 다르다."
            terms = MAIN["ko"] + " 기사 = 국편 원문 XML 의 기사 단위 하나."
        elif mid == "n_han":
            one = f"세종실록 막대의 {n0(sj.n_han)}은 세종실록 기사 본문의 한자를 모두 세면 {n0(sj.n_han)}자라는 뜻이다."
            mis = "재위가 길면 글자도 많아지기 쉽지만 늘 그렇지는 않다. 기록이 얼마나 촘촘했는지는 「재위 1년당 글자 수」 지표로 본다. 원주 · 교감주 · 사론의 한자도 들어 있다(제목 · 서지는 뺐다)."
            terms = MAIN["ko"]
        elif mid == "han_per_year":
            wnb = ed[ed.edition == "wnb"].iloc[0]
            wna = ed[ed.edition == "wna"].iloc[0]
            one = f"세종실록 막대의 {n0(sj.han_per_year)}은 세종실록 글자 {n0(sj.n_han)}자를 재위 햇수 약 {sj.reign_years:.1f}년({n0(sj.reign_days)}일)으로 나눈 값이다."
            mis = (f"수정 · 개수 판본도 같은 공식으로 나누었지만, 날수는 그 판본 자신의 첫 · 마지막 기사로 센다(선조실록 {n0(wna.reign_days)}일, 선조수정실록 {n0(wnb.reign_days)}일 — 선조수정실록 {n0(wnb.han_per_year)}자). " + REIGN_LEN["ko"] + short_note).strip()
            terms = MAIN["ko"]
        elif mid == "median_len":
            one = f"세종실록 막대의 {n0(sj.median_len)}은 세종실록 기사를 한자 수 차례로 세웠을 때 한가운데 오는 기사가 {n0(sj.median_len)}자라는 뜻이다."
            mis = "가운데 값이라, 아주 긴 기사가 몇 건 있어도 가운데 자리에 오는 기사가 그대로면 바뀌지 않는다. 평균과 다르다(분포는 아래 둘째 표)."
            terms = MAIN["ko"] + " 중앙값 = 값을 크기 차례로 세웠을 때 한가운데 오는 값(개수가 짝수면 가운데 두 값의 평균)."
        elif mid == "saron_share":
            t2 = M.loc[M.saron_share.idxmax()]
            zero = int((ed.saron_share == 0).sum())
            one = f"{t2[ec]} 막대의 {pc(t2.saron_share)}는 {t2[ec]} 기사 {n0(t2.n_articles)}건 가운데 사론이 붙은 기사가 {n0(t2.n_saron_articles)}건이라는 뜻이다(본실록 가운데 가장 크다)."
            tiny = ed[(ed.saron_share > 0) & (ed.saron_share < 0.0005)]
            tk = "".join(f" {x[ec]}은 기사 {n0(x.n_articles)}건 가운데 {n0(x.n_saron_articles)}건이라 반올림해 0.0%로 보인다." for _, x in tiny.iterrows())
            mis = f"사론이 붙은 기사가 하나도 없는 판본은 {zero}종이다.{tk} 국편 원문 XML 의 사론 요소로 셌으므로 「史臣曰」 글자를 센 수와 다를 수 있다(아래 차장섭 표와 견준 표)."
            terms = MAIN["ko"] + " 사론 = 사관이 기사 끝에 붙인 논평(대개 「史臣曰」로 시작한다)."
        else:   # empty_month_share
            t2 = M.loc[M.empty_month_share.idxmax()]
            one = f"{t2[ec]} 막대의 {pc(t2.empty_month_share)}는 재위 {n0(t2.reign_months)}개월 가운데 기사가 한 건도 없는 달이 {n0(t2.empty_months)}개월이라는 뜻이다(본실록 가운데 가장 크다)."
            mis = "다시 엮은 판본 가운데는 원본보다 기사가 훨씬 적고 빈 달이 많은 것이 있다(선조 · 경종 수정실록, 숙종실록보궐정오). 현종개수실록은 원본보다 기사가 많고 둘 다 빈 달이 없다. 재위 개월은 첫 기사의 달부터 마지막 기사의 달까지(두 달 모두 넣는다), 1895년 12월까지는 음력 달(윤달 포함), 1896년 1월부터는 양력 달로 센다."
            terms = MAIN["ko"] + " 빈 달 = 기사가 한 건도 없는 달."
        return note(lang, f"판본 {len(ed)}종마다 {jo(name, '을', '를')} 막대 하나로 그린 그림이다.", [("glance", glance), ("how", how), ("one", one), ("mis", mis), ("terms", terms)])
    low_txt = (f"the lowest is the {lows.iloc[0][ec]} ({f(low_v)}{ue})" if len(lows) == 1 else f"{len(lows)} editions are exactly {'0' if low_v == 0 else f(low_v)}{ue}" + (f" ({nr} show as {f(low_v)}{ue} once rounded)" if nr > len(lows) else ""))
    glance = f"The highest is the {top[ec]} ({f(top[col])}{ue}); {low_txt}."
    how = (f"Each bar is one edition, in reign order from top to bottom (two editions of one reign sit next to each other). Left to right: {name[:1].lower() + name[1:]}; a longer bar means a larger value.{zero_en} "
           f"The {n_main} blue bars are the principal editions; the {n_other} gray-green bars are editions compiled again later or surviving separately: revised and supplemented editions (rewritten and issued again), a supplement-and-corrections volume, the second draft of the Gwanghaegun Diary (the corrected intermediate draft, one stage before the final draft), and the appendix to the Sunjong records (entries from August 29, 1910).")
    if mid == "n_articles":
        one = f"The bar of the Veritable Records of King Sejong, {n0(sj.n_articles)}, means that edition holds {n0(sj.n_articles)} articles (undated ones included; {n0(sj.n_dated)} are dated, see the table below)."
        mis = "Longer reigns tend to have more articles, but not always; how dense the record was is shown by the characters-per-reign-year metric. Article length also differs between editions."
        terms = MAIN["en"] + " Article = one article unit of the NIKH source XML."
    elif mid == "n_han":
        one = f"The bar of the Veritable Records of King Sejong, {n0(sj.n_han)}, means the article texts of that edition hold {n0(sj.n_han)} Chinese characters."
        mis = "Longer reigns tend to have more characters, but not always; how dense the record was is shown by the characters-per-reign-year metric. Characters of the original notes, collation notes and historians' comments are included (titles and bibliographic lines are not)."
        terms = MAIN["en"]
    elif mid == "han_per_year":
        wnb = ed[ed.edition == "wnb"].iloc[0]
        wna = ed[ed.edition == "wna"].iloc[0]
        one = f"The Sejong bar, {n0(sj.han_per_year)}, is the {n0(sj.n_han)} characters of the Veritable Records of King Sejong divided by a reign of about {sj.reign_years:.1f} years ({n0(sj.reign_days)} days)."
        mis = (f"Revised and supplemented editions use the same formula, but the days are counted from that edition's own first and last articles (Seonjo {n0(wna.reign_days)} days, Revised Seonjo {n0(wnb.reign_days)}; Revised Seonjo {n0(wnb.han_per_year)} a year). " + REIGN_LEN["en"] + short_note).strip()
        terms = MAIN["en"]
    elif mid == "median_len":
        one = f"The Sejong bar, {n0(sj.median_len)}, means that when the articles of the Veritable Records of King Sejong are lined up by length, the one in the middle has {n0(sj.median_len)} characters."
        mis = "Being the middle value, it does not change when a few articles are very long, as long as the article in the middle stays the same. It is not the mean (the distribution is in the second table below)."
        terms = MAIN["en"] + " Median = the value in the middle when the values are lined up by size (the mean of the middle two when their number is even)."
    elif mid == "saron_share":
        t2 = M.loc[M.saron_share.idxmax()]
        zero = int((ed.saron_share == 0).sum())
        one = f"The bar of the {t2[ec]}, {pc(t2.saron_share)}, means {n0(t2.n_saron_articles)} of its {n0(t2.n_articles)} articles carry a historian's comment (the highest among the principal editions)."
        tiny = ed[(ed.saron_share > 0) & (ed.saron_share < 0.0005)]
        tk = "".join(f" The {x[ec]} has {n0(x.n_saron_articles)} of {n0(x.n_articles)}, which rounds to 0.0%." for _, x in tiny.iterrows())
        mis = f"{zero} editions have no article with a comment at all.{tk} Comments are counted by the comment element of the NIKH source XML, so the count can differ from a count of the words 史臣曰 (see the comparison with Cha below)."
        terms = MAIN["en"] + " Historian's comment = a remark a historian added at the end of an article (it usually opens with 史臣曰, 'the historian says')."
    else:
        t2 = M.loc[M.empty_month_share.idxmax()]
        one = f"The bar of the {t2[ec]}, {pc(t2.empty_month_share)}, means {n0(t2.empty_months)} of the {n0(t2.reign_months)} months of the reign have no article at all (the highest among the principal editions)."
        mis = "Some editions compiled again later have far fewer articles than the original and many more empty months (the revised Seonjo and Gyeongjong records, the Sukjong supplement and corrections); the Supplemented Hyeonjong records have more articles than the original and neither has an empty month. Reign months run from the month of the first article to that of the last, both included; they are lunar months (leap months included) up to December 1895 and solar months from January 1896."
        terms = MAIN["en"] + " Empty month = a month without a single article."
    return note(lang, f"{name} for each of the {len(ed)} editions, one bar each.", [("glance", glance), ("how", how), ("one", one), ("mis", mis), ("terms", terms)])


def yearly_line(m, D, lang):
    mid = m["id"]; y = D.yearly.set_index("year_ce")
    col = "n_articles" if mid == "n_articles" else "n_han"
    s = y[col]
    top_y = int(s.idxmax()); top_v = float(s.max())
    war = s.loc[1592:1598]; pre = s.loc[1587:1591]
    jj = s.loc[1777:1800].mean(); after = s.loc[1801:1863].mean()
    if lang == "ko":
        u = "건" if col == "n_articles" else "자"; w = "기사 수" if col == "n_articles" else "한자 수"
        return note(lang, ("본실록 기사 수를" if col == "n_articles" else "본실록 기사의 한자 수를") + " 해마다 세어 선으로 이은 그림이다.", [
            ("glance", f"가장 많은 해는 {top_y}년({n0(top_v)}{u})이다. 임진왜란 동안(1592~1598) 해마다 {n0(war.min())}~{n0(war.max())}{u}로, 바로 앞 다섯 해(1587~1591)의 {n0(pre.min())}~{n0(pre.max())}{u}보다 많다. 한 해 평균은 1777~1800년(정조, 즉위한 해 제외) {n0(jj)}{u}에서 1801~1863년 {n0(after)}{u}로 줄었다."),
            ("how", f"선이 꺾이는 마디 하나가 한 해다. 가로는 해(1392~1910년), 세로는 그해 {'본실록 기사 수' if col == 'n_articles' else '본실록 기사의 한자 수'}({u})다. 선이 높을수록 그해 기록이 많다. 선 위에 커서를 두면 해마다의 수가 보인다."),
            ("one", f"{top_y}년의 봉우리 {n0(top_v)}은 그해 본실록에 {'기사가 ' + n0(top_v) + '건' if col == 'n_articles' else '기사의 한자가 모두 ' + n0(top_v) + '자'} 있다는 뜻이다."),
            ("mis", "선의 높낮이는 기록의 양이지 일어난 일의 양이 아니다. 왜 늘고 줄었는지는 이 그림으로 알 수 없다. 왕이 바뀐 해는 앞뒤 왕대의 기사를 함께 센다. " + ("1864년부터의 고종 · 순종 기사도 들어 있다(원문은 싣지 않고 수만 셌다). " if col == "n_articles" else "1864년부터의 고종 · 순종 기사의 한자 수도 셌다(원문은 싣지 않는다). ") + YEAR["ko"]),
            ("terms", MAIN["ko"])])
    u = "" if col == "n_articles" else " characters"; w = "articles" if col == "n_articles" else "characters"
    upw = "the number of that year's articles" if col == "n_articles" else "the characters in that year's articles"
    return note(lang, f"{'Articles' if col == 'n_articles' else 'Chinese characters'} in the principal editions, counted year by year and joined by a line.", [
        ("glance", f"The highest year is {top_y} ({n0(top_v)}{u}). During the Imjin War (1592–1598) each year has {n0(war.min())}–{n0(war.max())}{u}, more than the {n0(pre.min())}–{n0(pre.max())} of the five years before (1587–1591). The yearly mean falls from {n0(jj)} in 1777–1800 (Jeongjo, accession year left out) to {n0(after)} in 1801–1863."),
        ("how", f"Each bend of the line is one year. Left to right: year (1392–1910); up: {upw} in the principal editions. A higher line means more record. Hover over the line for the count of each year."),
        ("one", f"The {top_y} peak, {n0(top_v)}, means the principal editions hold {n0(top_v)} {w} for that year."),
        ("mis", "The line shows how much was written, not how much happened; why it rises and falls cannot be read from this chart. In a year when the throne passed, both reigns are counted. " + ("Articles from 1864 on (Gojong, Sunjong) are included; their text is not published, only counted. " if col == "n_articles" else "The characters of the Gojong and Sunjong articles from 1864 on are counted too; their text is not published. ") + YEAR["en"]),
        ("terms", MAIN["en"])])


def pair_bars(D, lang, P):
    lab = "original_ko" if lang == "ko" else "original_en"; lab2 = "revised_ko" if lang == "ko" else "revised_en"
    over = P[P.han_ratio > 1]
    r0 = P.iloc[0]
    gw = P[P.original == "woa"]
    if lang == "ko":
        return note(lang, "원 판본(A)과 그것과 짝지은 판본(B — 수정 · 개수 · 보궐정오본. 광해군일기는 중초본이 A, 정초본이 B)의 글자 수를 B ÷ A 비율로 견준 그림이다.", [
            ("glance", f"1보다 큰 것은 {', '.join(over[lab2])}({', '.join(f'{v:.2f}' for v in over.han_ratio)}) 하나이고, 나머지 넷은 원본보다 짧다."),
            ("how", "막대 하나가 판본 짝 하나(A → B)다. 가로는 B의 글자 수를 A의 글자 수로 나눈 값이다. 1이면 두 판본의 글자 수가 같고, 1보다 작으면 B가 짧고, 1보다 크면 B가 길다. 막대 색은 모두 같다(색에 뜻이 없다)."),
            ("one", f"맨 위 막대의 {r0.han_ratio:.2f}는 {r0[lab2]}의 글자 수({n0(r0.n_han_revised)}자)가 {r0[lab]}({n0(r0.n_han_original)}자)의 {pc(r0.han_ratio)}라는 뜻이다."),
            ("mis", "글자 수만 견준 것이라, B가 A의 어느 부분을 고쳤는지는 보이지 않는다(공유 날짜 비율은 다른 지표). " + (f"광해군일기 짝은 중초본 → 정초본({gw.iloc[0].han_ratio:.2f})으로, 다시 엮은 판본이 아니라 같은 일기의 다음 단계 원고다." if len(gw) else "")),
            ("terms", "수정 · 개수실록 = 앞선 실록을 뒤에 고쳐 다시 펴낸 것. 보궐정오 = 빠진 것을 깁고 틀린 것을 바로잡은 보충본.")])
    return note(lang, "Character count of an edition paired with an original (B: the revised, supplemented or supplement-and-corrections edition, or for the Gwanghaegun Diary the final draft, with the second draft as A) against that original (A), as the ratio B ÷ A.", [
        ("glance", f"Only the {', '.join(over[lab2])} is above 1 ({', '.join(f'{v:.2f}' for v in over.han_ratio)}); the other four are shorter than their originals."),
        ("how", "Each bar is one pair of editions (A → B). Left to right: B's characters divided by A's. At 1 the two have the same number of characters; below 1 B is shorter, above 1 B is longer. All bars have one color (the color carries no meaning)."),
        ("one", f"The top bar, {r0.han_ratio:.2f}, means the {r0[lab2]} ({n0(r0.n_han_revised)} characters) is {pc(r0.han_ratio)} the length of the {r0[lab]} ({n0(r0.n_han_original)})."),
        ("mis", "Only the length is compared; which parts B changed does not show here (the shared-day share is a separate metric). " + (f"The Gwanghaegun pair is second draft → final draft ({gw.iloc[0].han_ratio:.2f}): not a later recompilation but the next stage of the same diary." if len(gw) else "")),
        ("terms", "Revised or supplemented records = an earlier Sillok rewritten and issued again. Supplement and corrections = a volume adding what was missing and correcting what was wrong.")])


def gwanghae_line(D, lang):
    Y = D.gwy.set_index("year_ce")
    d = (Y.han_drop - Y.marked_deleted_share) * 100
    dm, dh = Y.marked_deleted_share.diff().iloc[1:], Y.han_drop.diff().iloc[1:]
    same = (dm * dh) > 0; ns, nsame = len(same), int(same.sum())
    opp = ", ".join(f"{int(y)}" for y in same.index[~same.values]); opp_e = "in " + opp if opp else "never"
    t = Y.marked_deleted_share.idxmax(); last = Y.iloc[-1]; ly = int(Y.index[-1])
    if lang == "ko":
        return note(lang, "광해군일기 중초본에서 해마다 산삭(삭제) 표시가 붙은 글자의 비율과, 정초본에 이르기까지 실제로 줄어든 글자의 비율을 함께 그린 그림이다.", [
            ("glance", f"두 선은 대체로 함께 오르내린다(앞해와 견준 {ns}번 가운데 {nsame}번은 같은 방향, {opp}년만 반대). 글자 수 감소율이 해마다 산삭 표시 비율보다 {d.min():.1f}~{d.max():.1f}퍼센트포인트 높다. 둘 다 {int(t)}년에 가장 높다(산삭 표시 {pc(Y.loc[t, 'marked_deleted_share'])}, 감소 {pc(Y.loc[t, 'han_drop'])})."),
            ("how", "선이 꺾이는 마디 하나가 한 해다. 가로는 해(1608~1623년), 세로는 비율이다. 갈색 선(「산삭 표시 비율」)은 중초본 글자 가운데 削 표지 안에 든 글자의 몫, 파란 선(「글자 수 감소율」)은 중초본에서 정초본으로 가며 줄어든 글자의 몫이다. 선 끝에 이름을 적었다."),
            ("one", f"{int(t)}년의 갈색 선 값 {pc(Y.loc[t, 'marked_deleted_share'])}는 그해 중초본 글자 {n0(Y.loc[t, 'n_han'])}자 가운데 {n0(Y.loc[t, 'n_del'])}자에 산삭 표시가 있다는 뜻이다."),
            ("mis", f"두 비율은 같은 것이 아니다 — 하나는 중초본에 표시된 몫, 하나는 정초본까지 실제로 줄어든 몫이다. 표시 없이 빠진 글자나 정초본에서 고쳐 쓴 글자가 있으면 둘이 달라지는데, 이 그림으로는 어느 쪽인지 가를 수 없다. {ly}년은 기사가 {n0(last.n_articles)}건뿐인 짧은 해라(광해군 폐위) 비율이 크게 흔들릴 수 있다. " + YEAR["ko"]),
            ("terms", "중초본 = 초고를 고치고 덧붙인 중간 교정본. 정초본 = 그것을 다시 깨끗이 옮겨 적은 최종본. 산삭 표시(削) = 중초본에서 지울 곳을 표시한 표지.")])
    return note(lang, "For each year of the Gwanghaegun Diary: the share of second-draft characters inside deletion marks, and the share of characters actually dropped on the way to the final draft.", [
        ("glance", f"The two lines mostly rise and fall together (in {nsame} of {ns} year-to-year steps they move the same way; {opp_e} they do not), the character drop running {d.min():.1f}–{d.max():.1f} percentage points above the marked share every year. Both peak in {int(t)} (marked {pc(Y.loc[t, 'marked_deleted_share'])}, dropped {pc(Y.loc[t, 'han_drop'])})."),
        ("how", "Each bend of a line is one year. Left to right: year (1608–1623); up: share. The brown line ('Marked deleted') is the share of second-draft characters inside 削 deletion marks; the blue line ('Character drop') is the share of characters lost between the second and the final draft. Names are at the line ends."),
        ("one", f"The brown line's value for {int(t)}, {pc(Y.loc[t, 'marked_deleted_share'])}, means {n0(Y.loc[t, 'n_del'])} of that year's {n0(Y.loc[t, 'n_han'])} second-draft characters lie inside deletion marks."),
        ("mis", f"The two shares are not the same thing: one is what the second draft marks, the other what was actually lost by the final draft. Characters dropped without a mark, or rewritten in the final draft, make them differ; this chart cannot tell which. {ly} is a short year with only {n0(last.n_articles)} articles (the king was deposed), so its shares can swing widely. " + YEAR["en"]),
        ("terms", "Second draft = the corrected intermediate draft. Final draft = its clean copy. Deletion mark (削) = the sign marking passages to be cut in the second draft.")])


def solar_bars(D, lang, w1):
    o = w1[w1.type == "observed"].iloc[0]; a = w1[w1.type == "all"].iloc[0]
    n_rit = int(w1[w1.type == "ritual"].n.iloc[0]); n_not = int(w1[w1.type == "not_occurred"].n.iloc[0])
    if lang == "ko":
        return note(lang, "「日食」이 나오는 실록 기사 가운데 날짜 있는 것을 유형별로 나누어, 기사 날짜 ±1일 안에 서울에서 보이는 계산 일식이 있는 기사의 비율을 견준 그림이다.", [
            ("glance", f"관측 보고 {n0(o.n)}건 가운데 {n0(o.matched)}건({pc(o.rate)})이 계산 일식과 맞는다. 유형을 가리지 않으면 {n0(a.n)}건 가운데 {pc(a.rate)}다."),
            ("how", "막대 하나가 기사 유형 하나이고, 이름 뒤 n은 그 유형의 기사 수다. 가로는 일치율이고 막대가 길수록 계산 일식과 맞는 기사의 비율이 크다(건수가 아니다). 갈색 막대가 관측 보고(이 지표의 대표 수치), 회녹색 막대가 나머지 유형과 맨 아래 「전체」다. 막대 위의 가로 선은 윌슨 95% 구간으로, 관측한 건수에서 추정한 참 일치율이 있을 법한 범위다(같은 방법으로 표본을 거듭 뽑아 구간을 만들면 100번에 95번꼴로 참값을 품는다). 비율이 같다면 건수가 적을수록 선이 길다."),
            ("one", f"관측 보고 막대의 {pc(o.rate, 0)}는 「일식이 있었다」고 적은 기사 {n0(o.n)}건 가운데 {n0(o.matched)}건의 날짜 ±1일 안에 서울에서 보였을 일식이 계산된다는 뜻이다(가로 선 {pc(o.ci_lo)}~{pc(o.ci_hi)})."),
            ("mis", f"유형마다 기사의 뜻이 달라 일치율을 정확도로 견줄 수 없다 — 기록의 정확도를 보는 것은 관측 보고뿐이다. 예보 · 논의 기사는 일식 당일의 일을 적은 기사가 아니라서 그 일치율을 기록의 정확도로 읽을 수 없다. 구식 의례({pc(w1[w1.type == 'ritual'].rate.iloc[0])})가 관측 보고보다 높아도 대표 수치가 아니다 — 구식 의례 · 불식·구름은 건수가 적고(각 {n_rit}건 · {n_not}건) 가로 선이 길다. 이 면의 유형은 코드북 v1 이라, 지평선 아래라 보지 못했다고 보고한 기사(8건)도 관측 보고에 들어 있다. 코드북 v2 의 「사료별 일식」 면은 그 8건을 예보로 옮기고 구식 의례 1건을 관측 보고로 옮겨, 실록의 날짜 있는 관측 보고가 77건(84 − 8 + 1)이다."),
            ("terms", "계산 일식 = DE406(미국 제트추진연구소 JPL 이 펴낸 해 · 달 · 행성 위치 계산표)으로 합삭(달이 해와 같은 방향에 오는 때)마다 서울 지평선 위에서 해와 달이 겹치는지 계산한 것. ±1일 = 음력 날짜를 양력으로 옮길 때의 하루 안팎 불확실성을 받아 주는 폭. 구식 의례 = 일식 때 해를 구하는 의식(救食). 불식·구름 = 예보된 일식이 일어나지 않았거나 구름으로 보지 못했다는 기사. 표의 「95% 구간 아래 끝 · 위 끝」 = 윌슨 95% 구간의 두 끝.")], raw="<!--gloss-skip:interval-->")
    return note(lang, "Dated Sillok articles mentioning 日食, split by type: the share of articles with a computed eclipse visible from Seoul within ±1 day of the article's date.", [
        ("glance", f"Of {n0(o.n)} observation reports, {n0(o.matched)} ({pc(o.rate)}) match a computed eclipse; across all types it is {pc(a.rate)} of {n0(a.n)}."),
        ("how", "Each bar is one article type; n after the name is the number of articles of that type. Left to right: match rate; a longer bar means a larger share of articles matching a computed eclipse (not a larger number). The brown bar is observation reports (the headline value); gray-green bars are the other types and, at the bottom, 'all'. The horizontal line across a bar is the Wilson 95% interval: the range in which the true match rate plausibly lies, given the observed counts (intervals built this way from repeated samples contain the true value about 95 times in 100). At the same rate, a smaller count gives a longer line."),
        ("one", f"The observation-report bar, {pc(o.rate, 0)}, means that for {n0(o.matched)} of the {n0(o.n)} articles reporting an eclipse, an eclipse visible from Seoul is computed within ±1 day of the date (line: {pc(o.ci_lo)}–{pc(o.ci_hi)})."),
        ("mis", f"The types mean different things, so their rates are not accuracies to be compared; only observation reports test the accuracy of the record. Forecasts and discussions do not record the eclipse day itself, so their rates cannot be read as the accuracy of the record. The rescue-ritual bar ({pc(w1[w1.type == 'ritual'].rate.iloc[0])}) is longer than the observation bar but is not the headline: rescue rituals and 'did not occur / cloud' are few ({n_rit} and {n_not} articles), and their lines are long. The types on this page follow codebook v1, whose observation reports include 8 articles reporting an eclipse below the horizon as unseen. Codebook v2, on the eclipses-by-source page, moves those 8 to forecasts and moves 1 rescue-ritual article to observation reports, giving 77 dated Sillok observation reports (84 − 8 + 1)."),
        ("terms", "Computed eclipse = for every new moon, whether the Sun and the Moon overlap above the Seoul horizon, computed with DE406 (the table of computed positions of the Sun, Moon and planets published by NASA's Jet Propulsion Laboratory). ±1 day = the window allowing for the one-day uncertainty of converting lunar dates. Rescue ritual = the rite performed to rescue the Sun during an eclipse (救食). Did not occur / cloud = an article saying a forecast eclipse did not happen or was hidden by cloud. 95% lo · hi in the table = the lower and upper ends of the Wilson 95% interval.")], raw="<!--gloss-skip:interval-->")


def venus_z(D, lang):
    pg = D.venus_pg; v = D.venus.iloc[0]
    pk = pg.loc[pg.Z.idxmax()]
    if lang == "ko":
        return note(lang, f"낮에 금성을 보았다는 기록이 있는 날 {n0(v.n_days)}일(같은 날 기사 여럿은 하루로)이 어떤 주기로 되풀이되는지 300~900일의 주기마다 시험해 본 그림이다.", [
            ("glance", f"봉우리는 {pk.period:.0f}일 자리에 하나 우뚝 서 있다(Z {pk.Z:,.0f}). 금성이 해와 지구에 대해 같은 자리로 돌아오는 주기 583.92일과 거의 같다."),
            ("how", "가로는 시험해 본 주기(300~900일, 1일 간격 601개), 세로는 레일리 Z다. Z는 기록일을 그 주기 길이의 둥근 시계판에 찍었을 때 점이 한쪽으로 얼마나 쏠리는지를 나타내고, 봉우리가 높을수록 기록이 그 주기로 되풀이된다. 갈색 띠는 금성의 회합주기 583.92일을 둘러싼 580~588일을 칠한 것이다(띠의 한가운데는 584일). 띠는 그 자리가 눈에 띄도록 앞뒤로 넓게 칠한 것이고, 폭에는 뜻이 없다."),
            ("one", f"583.92일에서 Z는 {v.rayleigh_Z_at_583_92:,.1f}이다(아래 표). 주기 하나를 정해 두고 시계판 둘레 어디에나 고르게, 서로 따로 날짜를 뽑기를 거듭하면 Z는 평균 1 안팎이다."),
            ("nums", f"그림은 1일 간격이라 봉우리가 {pk.period:.0f}일에 서지만, 0.1일 간격으로 다시 찾은 최적 주기는 {v.best_period_days:.1f}일(Z {v.rayleigh_Z_best:,.0f}, 면 머리의 값)로, 583.92일과 {abs(v.best_period_days - 583.92) / 583.92:.2%} 차이다."),
            ("mis", "Z가 크다는 것은 날짜가 주기에 맞춰 몰린다는 뜻이지 기록 하나하나가 맞다는 뜻이 아니다. 주기를 600개 넘게 훑으면 우연으로도 1보다 꽤 큰 값이 몇 번 나온다 — 그래서 한 자리에 홀로 솟은 봉우리를 본다."),
            ("terms", "회합주기 = 지구에서 볼 때 금성이 해에 대해 같은 자리(예: 내합)로 돌아오는 데 걸리는 날수. 레일리 Z = 둥글게 접은 날짜들의 쏠림을 재는 수(면 머리 「쉽게 말하면」).")])
    return note(lang, f"For each trial period from 300 to 900 days: how strongly the {n0(v.n_days)} days with a recorded daytime sighting of Venus (several articles on one day count once) recur at that period.", [
        ("glance", f"A single peak stands out at {pk.period:.0f} days (Z {pk.Z:,.0f}), almost exactly the 583.92 days Venus takes to return to the same position relative to the Sun and the Earth."),
        ("how", "Left to right: the trial period (300–900 days, 601 periods one day apart); up: Rayleigh Z, which says how far the record days lean to one side when marked on a round clock face one period long. A higher peak means the records recur at that period. The brown band shades 580 to 588 days, around Venus's synodic period of 583.92 days (its exact middle is 584); the band is drawn wide only so that the spot can be seen, and its width means nothing."),
        ("one", f"At 583.92 days Z is {v.rayleigh_Z_at_583_92:,.1f} (table below). For a fixed period, dates drawn again and again evenly around the whole clock face, each independently, give about 1 on average."),
        ("nums", f"The chart steps one day at a time, so its peak stands at {pk.period:.0f} days; a finer search at 0.1-day steps puts the best period at {v.best_period_days:.1f} days (Z {v.rayleigh_Z_best:,.0f}, the value at the top of the page), {abs(v.best_period_days - 583.92) / 583.92:.2%} from 583.92."),
        ("mis", "A large Z says the dates bunch at that period, not that each record is right. Scanning more than 600 periods turns up a few values well above 1 by chance alone, which is why what counts is one peak standing alone."),
        ("terms", "Synodic period = the days Venus takes, seen from the Earth, to return to the same position relative to the Sun (for instance, inferior conjunction). Rayleigh Z = a measure of how far dates folded onto a circle lean to one side (see 'In everyday terms' at the top of the page).")])


def bin_ko(a: int) -> str:
    """A 12-day bin [a, a+12) in words."""
    b = a + 12
    if b <= 0:
        return f"내합 {-a}일 전부터 {-b}일 전이 되기 전까지" if b < 0 else f"내합 {-a}일 전부터 내합 직전까지"
    if a >= 0:
        return f"내합 {a}일 뒤부터 {b}일 뒤가 되기 전까지"
    return f"내합 {-a}일 전부터 {b}일 뒤가 되기 전까지"


def bin_en(a: int) -> str:
    b = a + 12
    if b <= 0:
        return f"from {-a} days before the conjunction up to, but not including, {-b} days before" if b < 0 else f"from {-a} days before the conjunction up to the conjunction"
    if a >= 0:
        return f"from {a} days after the conjunction up to, but not including, {b} days after"
    return f"from {-a} days before the conjunction up to, but not including, {b} days after"


def venus_hist(D, lang, bins, hist):
    v = D.venus.iloc[0]; ph = D.venus_days.phase_days
    lo, hi = bins[0], bins[-1]
    out = int(((ph < lo) | (ph >= hi)).sum())
    pairs = list(zip(bins[:-1], hist))
    zb = next((a, h) for a, h in pairs if a <= 0 < a + 12)
    tb = max(pairs, key=lambda x: x[1])
    col = [a for a, h in pairs if abs(a + 6) <= 90]
    c_lo, c_hi = min(col), max(col) + 12
    m = lambda x: f"{x:+d}".replace("-", "−")
    leg_ko = legend_html([("var(--s2)", f"갈색: 가운데 값이 내합 ±90일 안인 12일 묶음({m(c_lo)}일부터 {m(c_hi)}일이 되기 전까지)"), ("var(--s3)", "회녹색: 그 밖")])
    leg_en = legend_html([("var(--s2)", f"Brown: 12-day bins centered within ±90 days ({m(c_lo)} up to, not including, {m(c_hi)} days)"), ("var(--s3)", "Gray-green: other 12-day bins")])
    if lang == "ko":
        return note(lang, "기록일마다 금성 내합에서 며칠 떨어져 있었는지를 12일씩 묶어 센 그림이다.", [
            ("glance", f"내합 ±90일 안에 기록일의 {pc(v.within_90d)}가 몰리고(날짜가 고르게 흩어졌다면 {pc(v.within_90d_uniform)}), 내합을 품은 묶음({m(zb[0])}…{m(zb[0] + 12)})은 {zb[1]}일로 거의 비어 있다."),
            ("how", f"막대 하나가 12일 묶음 하나다. 위에서 아래로 내합에서 떨어진 날수이고(−는 내합 전, +는 내합 뒤), 가로는 그 묶음에 든 기록 일수다. 「−4…+8」은 내합 4일 전부터 8일 뒤 직전까지를 뜻한다. 갈색 막대는 가운데 값이 내합 ±90일 안인 묶음이고(모두 합쳐 {m(c_lo)}일부터 {m(c_hi)}일이 되기 전까지를 덮는다), 회녹색은 그 밖이다."),
            ("one", f"가장 긴 막대 {m(tb[0])}…{m(tb[0] + 12)}의 {tb[1]}은 기록일 {tb[1]}일이 {bin_ko(tb[0])}에 있다는 뜻이다."),
            ("mis", f"갈색 막대가 덮는 범위({m(c_lo)}일부터 {m(c_hi)}일이 되기 전까지)는 위 비율의 「내합 ±90일 안」(−90~+90일)과 조금 다르다. 그림은 {m(lo)}일부터 {m(hi)}일이 되기 전까지만 그려 그 밖의 {out}일은 막대에 없다(위 비율에는 들어 있다)."),
            ("terms", "내합 = 금성이 해와 지구 사이에 와서 해와 거의 같은 방향에 놓이는 때. 이 무렵의 금성은 보통 햇빛에 묻혀 맨눈으로 보기 어렵다.")]), leg_ko
    return note(lang, "For each record day: how many days it lay from Venus's inferior conjunction, counted in 12-day bins.", [
        ("glance", f"{pc(v.within_90d)} of the record days fall within ±90 days of inferior conjunction (dates spread evenly would give {pc(v.within_90d_uniform)}), and the bin containing the conjunction ({m(zb[0])}…{m(zb[0] + 12)}) holds only {zb[1]} days."),
        ("how", f"Each bar is one 12-day bin. Top to bottom: days from inferior conjunction (− before it, + after it); left to right: record days in the bin. '−4…+8' means from four days before the conjunction up to, but not including, eight days after it. Brown bars are bins whose middle lies within ±90 days (together from {m(c_lo)} days up to, but not including, {m(c_hi)} days); gray-green bars are the rest."),
        ("one", f"The longest bar, {m(tb[0])}…{m(tb[0] + 12)}, holds {tb[1]} record days lying {bin_en(tb[0])}."),
        ("mis", f"The brown bars span {m(c_lo)} up to, not including, {m(c_hi)} days, not quite the ±90 days (−90 to +90) of the shares above. The chart covers {m(lo)} up to, not including, {m(hi)} days only; the {out} days outside are not in the bars (they are in the shares above)."),
        ("terms", "Inferior conjunction = the moment Venus passes between the Sun and the Earth and lies in nearly the Sun's direction; around it Venus is usually lost in the glare to the naked eye.")]), leg_en


def sky_line(m, D, lang, Y, lo, hi, prec):
    mid = m["id"]; s = Y.set_index("year_ce").n_articles
    top_y = int(s.idxmax()); top_v = int(s.max()); tot = int(s.sum())
    pv = f"{prec:.2f}" if prec == prec else "?"
    if mid == "comet_years":
        hal = [(y, int(s.get(y, 0))) for y in (1456, 1531, 1607, 1682, 1759, 1835)]
        if lang == "ko":
            return note(lang, "혜성 · 패성 · 객성 · 장성 표현이 나오는 본실록 기사를 해마다 세어 선으로 이은 그림이다.", [
                ("glance", f"기사가 가장 많은 해는 {top_y}년({top_v}건)이다. 핼리 혜성이 돌아온 해의 기사 수는 " + ", ".join(f"{a}년 {b}건" for a, b in hal) + "로, 해마다 봉우리가 서지는 않는다."),
                ("how", f"선이 꺾이는 마디 하나가 한 해다. 가로는 해({lo}~{hi}년), 세로는 그해 키워드 기사 수(건)다. 갈색 띠 여섯 개는 핼리 혜성이 돌아온 해다. 집계 범위는 태조~철종실록이고, 그 안에서 해당 기사가 없는 해는 0으로 그렸다."),
                ("one", f"{top_y}년의 봉우리 {top_v}은 그해 본실록에 이 표현이 나오는 기사가 {top_v}건이라는 뜻이다(모두 {n0(tot)}건)."),
                ("mis", f"키워드 기사 수는 하늘에 나타난 혜성의 수가 아니다. 한 혜성을 여러 날 적으면 여러 건이 되고, 논의 · 회고 기사도 들어 있다 — 표본에서 실제 관측 보고인 기사의 몫(정밀도)은 {pv}다. 0은 기사가 없다는 뜻이지 혜성이 없었다는 뜻이 아니다. " + YEAR["ko"]),
                ("terms", KEYWORD["ko"] + " 객성 = 전에 없던 자리에 잠시 나타난 별(신성 · 초신성이나 혜성).")])
        return note(lang, "Articles in the principal editions with the words for comets and guest stars (彗星 · 孛星 · 客星 · 長星), counted year by year and joined by a line.", [
            ("glance", f"The highest year is {top_y} ({top_v} articles). In the years of Halley's returns the counts are " + ", ".join(f"{b} ({a})" for a, b in hal) + ", so not every return makes a peak."),
            ("how", f"Each bend of the line is one year. Left to right: year ({lo}–{hi}); up: keyword articles in that year. The six brown bands are the years of Halley's returns. The count covers the Veritable Records of Taejo to Cheoljong; within that span a year with no such article is drawn as 0."),
            ("one", f"The {top_y} peak, {top_v}, means {top_v} articles of the principal editions use one of these words in that year ({n0(tot)} in all)."),
            ("mis", f"Keyword articles are not the number of comets in the sky: one comet recorded on many days gives many articles, and discussions and retrospects are included. In a sample, the share that are real observation reports (precision) is {pv}. A 0 means no article, not no comet. " + YEAR["en"]),
            ("terms", KEYWORD["en"] + " Guest star = a star appearing for a while where none was before (a nova, a supernova or a comet).")])
    if lang == "ko":
        return note(lang, "「地震」이 나오는 본실록 기사를 해마다 세어 선으로 이은 그림이다.", [
            ("glance", f"기사가 가장 많은 해는 {top_y}년({top_v}건)이다."),
            ("how", f"선이 꺾이는 마디 하나가 한 해다. 가로는 해({lo}~{hi}년), 세로는 그해 「地震」 기사 수(건)다. 집계 범위는 태조~철종실록이고, 그 안에서 해당 기사가 없는 해는 0으로 그렸다."),
            ("one", f"{top_y}년의 봉우리 {top_v}은 그해 본실록에 「地震」이 나오는 기사가 {top_v}건이라는 뜻이다(모두 {n0(tot)}건)."),
            ("mis", f"기사 수는 지진의 수도 세기도 아니다. 한 지진을 여러 고을이 알리면 여러 건이 된다. 표본에서 실제 지진 보고인 기사의 몫(정밀도)은 {pv}다. 0은 기사가 없다는 뜻이지 지진이 없었다는 뜻이 아니다. " + YEAR["ko"]),
            ("terms", KEYWORD["ko"])])
    return note(lang, "Articles in the principal editions with the word 地震 (earthquake), counted year by year and joined by a line.", [
        ("glance", f"The highest year is {top_y} ({top_v} articles)."),
        ("how", f"Each bend of the line is one year. Left to right: year ({lo}–{hi}); up: 地震 articles in that year. The count covers the Veritable Records of Taejo to Cheoljong; within that span a year with no such article is drawn as 0."),
        ("one", f"The {top_y} peak, {top_v}, means {top_v} articles of the principal editions use 地震 in that year ({n0(tot)} in all)."),
        ("mis", f"Article counts are neither the number nor the strength of earthquakes: one earthquake reported by several counties gives several articles. In a sample, the share that are real earthquake reports (precision) is {pv}. A 0 means no article, not no earthquake. " + YEAR["en"]),
        ("terms", KEYWORD["en"])])


def summer_cold(D, lang, ratio):
    W = D.weather; R = W[W.reliable]
    drop = [int(d) for d in W[~W.reliable].decade]
    a = R[R.decade == 1640].iloc[0]
    small = R[R.weather_class_articles < 120]
    have = set(int(d) for d in R.decade)
    lone = [d for d in sorted(have) if d - 10 not in have and d + 10 not in have]
    lone_k = ", ".join(f"{d}년대" for d in lone); lone_e = ", ".join(f"the {d}s" for d in lone)
    if lang == "ko":
        dk = ", ".join(f"{d}년대" for d in drop)
        sm = ", ".join(f"{int(x.decade)}년대 {x.frost_snow_per_1000:.1f}(천기 기사 {int(x.weather_class_articles)}건)" for _, x in small.iterrows())
        return note(lang, "음력 5~7월에 서리 · 눈 · 우박이 기록된 날의 수를, 같은 10년의 천기 분류 기사 1,000건당으로 바꾸어 그린 그림이다.", [
            ("glance", f"1640~1719년의 서리 · 눈 기록률은 1500~1639년의 {ratio:.1f}배다(면 머리의 값 — 천기 기사 100건 이상인 연대만 남겨, 기간마다 서리 · 눈 기록일의 합을 천기 기사 수의 합으로 나눈 비)."),
            ("how", f"선이 꺾이는 마디 하나가 10년이고(1640은 1640~1649년), 가로는 그 10년의 첫 해, 세로는 천기 분류 기사 1,000건당 기록일이다. 파란 선이 서리 · 눈, 갈색 선이 우박이다(선 끝에 이름). 갈색 띠는 1640~1719년이다. 천기 기사가 100건 미만인 연대({dk})는 빼고, 그 자리에서 선을 끊었다. 앞뒤가 모두 빠진 10년({lone_k})은 선 없이 두 선마다 점 하나씩 찍었다."),
            ("one", f"1640년대의 파란 선 값 {a.frost_snow_per_1000:.1f}은 그 10년의 천기 기사 {n0(a.weather_class_articles)}건에 견주어 여름 서리 기록일 {int(a.frost_days)}일과 눈 기록일 {int(a.snow_days)}일을 더한 {int(a.frost_days + a.snow_days)}이라는 뜻이다."),
            ("mis", f"기록된 날의 수이지 실제로 추웠던 정도가 아니다. 천기 기사가 적은 연대는 몇 건의 차이로 값이 크게 바뀐다 — {sm}. 서리와 눈이 같은 날 함께 적히면 두 번 센다."),
            ("terms", "천기 분류 = 국편이 날씨 · 하늘 현상 기사에 붙인 「과학-천기」 분류. 기록일 = 그 현상이 적힌 서로 다른 날의 수.")])
    dk = ", ".join(f"{d}s" for d in drop)
    sm = "; ".join(f"the {int(x.decade)}s, {x.frost_snow_per_1000:.1f} ({int(x.weather_class_articles)} weather articles)" for _, x in small.iterrows())
    return note(lang, "Days with frost, snow or hail recorded in the 5th to 7th lunar months, per 1,000 weather-class articles of the same decade.", [
        ("glance", f"The frost-and-snow rate of 1640–1719 is {ratio:.1f} times that of 1500–1639 (the value at the top of the page: keeping only decades with 100 or more weather-class articles, the sum of frost and snow days over the sum of those articles in each span)."),
        ("how", f"Each bend of a line is a decade (1640 stands for 1640–1649); left to right: the first year of the decade; up: record days per 1,000 weather-class articles. The blue line is frost and snow, the brown line hail (names at the line ends). The brown band is 1640–1719. Decades with fewer than 100 weather-class articles ({dk}) are left out and the lines break there; a decade with both neighbors left out ({lone_e}) is a lone dot on each line."),
        ("one", f"The blue line's value for the 1640s, {a.frost_snow_per_1000:.1f}, means {int(a.frost_days)} frost days plus {int(a.snow_days)} snow days, {int(a.frost_days + a.snow_days)}, against {n0(a.weather_class_articles)} weather-class articles in that decade."),
        ("mis", f"These are days recorded, not how cold it was. Where weather articles are few, a few days move the value a lot: {sm}. A day with both frost and snow is counted twice."),
        ("terms", "Weather class = the NIKH classification 'science – weather' given to articles on weather and the sky. Record days = the number of distinct days on which the phenomenon is written down.")])


def clan_lines(D, lang):
    C = D.clan; Mk = D.clan_mk; rn = int(C.resample_n.iloc[0])
    a, b = C.iloc[0], C.iloc[-1]
    pk = C.loc[C.top10_resampled.idxmax()]
    x = C.iloc[7]
    if lang == "ko":
        return note(lang, "50년 안팎으로 나눈 구간마다 고위직에 처음 오른 사람과 문과 급제자 가운데 상위 10개 성관이 차지한 몫을 이은 그림이다.", [
            ("glance", f"고위직 첫 임명자의 상위 10개 성관 몫은 {a.period}년 {a.top10_resampled:.2f}에서 {pk.period}년 {pk.top10_resampled:.2f}까지 오르고, 마지막 구간({b.period}년)은 {b.top10_resampled:.2f}다. 문과 급제자는 같은 구간에 {Mk.iloc[0].top10_resampled:.2f}에서 {Mk[Mk.period == pk.period].top10_resampled.iloc[0]:.2f}(마지막 구간은 {Mk.iloc[-1].top10_resampled:.2f})이다."),
            ("how", f"선이 꺾이는 마디 하나가 구간 하나이고 구간의 가운데 해에 놓았다(구간은 대개 50년이고, 첫 구간 {a.period}년은 58년, 마지막 {b.period}년은 61년이다 — 양 끝 해 포함). 세로는 상위 10개 성관(본관 + 성)이 차지하는 몫이다. 파란 선이 고위직 첫 임명자, 갈색 선이 문과 급제자, 회녹색 선이 고위직 첫 임명자의 「하한」이다(선 끝에 이름). 구간마다 사람 수가 달라 두 집단의 선은 같은 수({rn}명)를 다시 뽑아 1,000번 계산한 평균을 그렸다. 「하한」 선은 성관을 알 수 없는 사람을 저마다 다른 성관으로 쳤을 때의 값이다."),
            ("one", f"{x.period}년의 파란 선 값 {x.top10_resampled:.3f}은 그 구간 고위직 첫 임명자 {n0(x.n)}명에서 {rn}명씩 1,000번 뽑았을 때 상위 10개 성관이 평균 {pc(x.top10_resampled)}를 차지했다는 뜻이다."),
            ("mis", f"표의 「95% 구간 아래 끝 · 위 끝」은 신뢰구간이 아니라, 지금 목록에서 {rn}명씩 1,000번 다시 뽑았을 때 상위 10 몫이 놓인 가운데 95% 범위다(구간마다 사람 수가 다른 탓에 생기는 흔들림). 뽑을 때마다 같은 사람은 한 번만 뽑고 상위 10개 성관을 다시 정한다. 사람이 {rn}명뿐인 고위직 첫 임명자의 첫 구간({a.period}년)은 매번 모두가 뽑혀 범위의 폭이 0이다. 몫이 올랐다는 것만 보이고, 왜 올랐는지는 이 그림으로 알 수 없다."),
            ("terms", "성관 = 본관과 성을 함께 본 집안 단위(예: 安東 權). 고위직 = 정승 · 판서 · 참판 · 대사헌 · 대사간 · 도승지 · 관찰사 · 대제학. 첫 임명자 = 그 가운데 어느 자리에 처음 오른 사람(한 사람을 한 번만 센다).")], raw="<!--gloss-skip:interval,wilson-->")
    return note(lang, "For each period of about 50 years, the share held by the ten largest clans among first appointees to high office and among civil-examination passers.", [
        ("glance", f"Among first appointees the top-10 share rises from {a.top10_resampled:.2f} in {a.period} to {pk.top10_resampled:.2f} in {pk.period}; the last period ({b.period}) is {b.top10_resampled:.2f}. Among examination passers over the same periods it goes from {Mk.iloc[0].top10_resampled:.2f} to {Mk[Mk.period == pk.period].top10_resampled.iloc[0]:.2f} (last period: {Mk.iloc[-1].top10_resampled:.2f})."),
        ("how", f"Each bend of a line is one period, placed at its middle year (periods are mostly 50 years; the first, {a.period}, is 58 and the last, {b.period}, 61, both end years included). Up: the share of the ten largest clans (ancestral seat + surname). The blue line is first appointees, the brown line examination passers, the gray-green line the 'lower bound' for first appointees (names at the line ends). Periods differ in size, so both group lines are means of 1,000 redraws of {rn} people per period; the 'lower bound' line counts each person of unknown clan as a clan of their own."),
        ("one", f"The blue line's value for {x.period}, {x.top10_resampled:.3f}, means that drawing {rn} of that period's {n0(x.n)} first appointees 1,000 times, the ten largest clans held {pc(x.top10_resampled)} on average."),
        ("mis", f"The table's '95% lo · hi' are not confidence intervals: they are the middle 95% of the top-10 share over 1,000 redraws of {rn} people from the present list (the spread that comes from periods of different size). Each draw takes a person at most once and picks the ten largest clans afresh. The first period of first appointees ({a.period}), with only {rn} people, is drawn whole every time, so its range has no width. The chart shows that the share rose, not why."),
        ("terms", "Clan = a lineage identified by ancestral seat and surname (for example 安東 權, the Andong Gwon). High office = chief state councillors, ministers, vice-ministers, the inspector-general, the censor-general, the royal secretary, provincial governors and the chief of the academy. First appointee = a person counted once, on first reaching any of these posts.")], raw="<!--gloss-skip:interval,wilson-->")


REIGN_TXT = {
    "royal_lecture_share": ("경연 · 조강 · 주강 · 석강 · 야대 표현이 나오는 기사의 비율", "articles with a royal-lecture expression (經筵 and the morning, noon, evening and night sessions)", "royal_lecture"),
    "memorial_share": ("상소 · 차자 표현이 나오는 기사의 비율", "articles with a memorial expression (上疏 · 箚子)", None),
    "justice_share": ("국편 분류 「사법」이 붙은 기사의 비율", "articles classified by NIKH under justice", None),
    "relief_share": ("진휼 · 기근 · 흉년 표현이 나오는 기사의 비율", "articles with a relief or famine expression", "relief"),
    "eonmun_articles": ("언문 · 언서 · 언해 · 훈민정음 표현이 나오는 기사의 수", "articles mentioning the vernacular script (諺文 · 諺書 · 諺解 · 訓民正音)", None),
    "slave_share": ("노비 · 공천 · 사천 표현이 나오는 기사의 비율", "articles with a slave expression (奴婢 · 公賤 · 私賤)", "slaves"),
}


def reign_bars(m, D, lang, R, col, kc):
    mid = m["id"]; ko_d, en_d, pkey = REIGN_TXT[mid]
    cnt = mid == "eonmun_articles"
    f = (lambda v: n0(v)) if cnt else (lambda v: pc(v, 1))   # the chart's own rounding (hover text)
    R = R.sort_values("king_no")
    top = R.loc[R[col].idxmax()]
    lv = float(R[col].min()); lows = R[R[col] == lv]
    med = float(R[col].median())
    p = D.precision.get(pkey) if pkey else None
    if lang == "ko":
        u = "건" if cnt else ""
        low_txt = (f"가장 작은 것은 {lows.iloc[0][kc]}({f(lv)}{u})" if len(lows) == 1 else f"{f(lv)}{u}인 왕대가 {len(lows)}대({', '.join(lows[kc])})")
        if cnt:
            one = f"{top[kc]} 막대의 {f(top[col])}은 {top[kc]}대 날짜 있는 기사 {n0(top.n_dated_articles)}건 가운데 언문 표현이 나오는 기사가 {f(top[col])}건이라는 뜻이다."
            mis = "건수라 재위가 길고 기록이 많은 왕대일수록 커진다. 낱말이 나온 기사이지 한글로 쓴 문서의 수가 아니다."
        else:
            num = int(top.n_justice) if mid == "justice_share" else int(top.n_keyword)
            one = f"{top[kc]} 막대의 {f(top[col])}는 {top[kc]}대 날짜 있는 기사 {n0(top.n_dated_articles)}건 가운데 {n0(num)}건이 해당한다는 뜻이다."
            if mid == "justice_share":
                mis = "국편이 기사에 붙인 분류를 센 것이라, 분류를 붙인 방식이 왕대마다 같다고 보는 셈이다. 사법 분류 기사의 비율이지 재판이나 범죄의 수가 아니다."
            else:
                mis = "키워드가 나온 기사의 비율이지 그 일이 그만큼 일어났다는 뜻이 아니다. 왕대 사이의 차이는 먼저 「무엇을 적었나」의 차이로 읽는다." + (f" 표본에서 잰 정밀도는 {p['precision']:.2f}다(신뢰도 카드)." if p else "")
        return note(lang, f"왕대마다 {jo(ko_d, '을', '를')} 막대로 견준 그림이다(본실록의 날짜 있는 기사).", [
            ("glance", f"가장 큰 것은 {top[kc]}({f(top[col])}{u}), {low_txt}이다. {len(R)}대의 중앙값은 {f(med)}{u}다."),
            ("how", f"막대 하나가 왕대 하나이고, 위에서 아래로 즉위한 차례다. 가로는 {ko_d}{'(건)' if cnt else ''}이고 막대가 길수록 값이 크다. 막대 색은 모두 같다."),
            ("one", one),
            ("mis", mis + " 고종 · 순종실록도 같은 방법으로 셌다."),
            ("terms", (KEYWORD["ko"] if mid != "justice_share" else "사법 분류 = 국편 분류 「사법」 6종(탄핵 · 행형 · 재판 · 치안 · 법제 · 사법 일반) 가운데 하나라도 붙은 기사.") + " " + MAIN["ko"])])
    u = "" if not cnt else ""
    low_txt = (f"the lowest is {lows.iloc[0][kc]} ({f(lv)})" if len(lows) == 1 else f"{len(lows)} reigns ({', '.join(lows[kc])}) have {f(lv)}")
    if cnt:
        one = f"The {top[kc]} bar, {f(top[col])}, means {f(top[col])} of the {n0(top.n_dated_articles)} dated articles of that reign mention the script."
        mis = "A count grows with the length and the volume of a reign's record. It counts articles with the words, not documents written in Hangul."
    else:
        num = int(top.n_justice) if mid == "justice_share" else int(top.n_keyword)
        one = f"The {top[kc]} bar, {f(top[col])}, means {n0(num)} of the {n0(top.n_dated_articles)} dated articles of that reign qualify."
        if mid == "justice_share":
            mis = "These are NIKH's classifications, so the count assumes they were assigned the same way in every reign. It is a share of justice-classified articles, not a number of trials or crimes."
        else:
            mis = "This is the share of articles in which a keyword occurs, not how often the thing happened; read differences between reigns first as differences in what was written down." + (f" Precision measured on a sample: {p['precision']:.2f} (reliability card)." if p else "")
    return note(lang, f"For each reign, the {'number' if cnt else 'share'} of {en_d} among the dated articles of the principal editions.", [
        ("glance", f"The highest is {top[kc]} ({f(top[col])}); {low_txt}. The median of the {len(R)} reigns is {f(med)}."),
        ("how", f"Each bar is one reign, in order of accession from top to bottom. Left to right: {'number' if cnt else 'share'} of {en_d}; a longer bar means a larger value. All bars have one color."),
        ("one", one),
        ("mis", mis + " The Gojong and Sunjong records are counted the same way."),
        ("terms", (KEYWORD["en"] if mid != "justice_share" else "Justice-classified = carrying at least one of the six NIKH justice classes (impeachment, punishment, trials, policing, legislation, justice in general).") + " " + MAIN["en"])])


def justice_decade(D, lang):
    J = D.justice_dec
    top = J.loc[J.justice_share.idxmax()]; low = J.loc[J.justice_share.idxmin()]
    f0, f1 = J.iloc[0], J.iloc[-1]
    if lang == "ko":
        return note(lang, "10년마다 본실록의 날짜 있는 기사 가운데 국편 분류 「사법」이 붙은 기사의 비율을 이은 그림이다.", [
            ("glance", f"가장 높은 10년은 {int(top.decade)}년대({pc(top.justice_share)}), 가장 낮은 10년은 {int(low.decade)}년대({pc(low.justice_share)})다."),
            ("how", "선이 꺾이는 마디 하나가 10년이고 그 10년의 첫 해에 놓았다. 세로는 사법 분류 기사의 비율이다. 선 위에 커서를 두면 10년마다의 값이 보인다."),
            ("one", f"{int(top.decade)}년대의 값 {pc(top.justice_share)}는 그 10년의 날짜 있는 기사 {n0(top.n_dated_articles)}건 가운데 {n0(top.n_justice)}건에 사법 분류가 붙었다는 뜻이다."),
            ("mis", f"처음과 끝의 점은 10년이 차지 않는다 — {int(f0.decade)}년대는 1392~1399년(기사 {n0(f0.n_dated_articles)}건), {int(f1.decade)}년대는 1910년뿐(기사 {n0(f1.n_dated_articles)}건)이다. 분류를 붙인 방식이 시기마다 같다고 보는 셈이고, 재판이나 범죄의 수가 아니다."),
            ("terms", "사법 분류 = 국편 분류 「사법」 6종(탄핵 · 행형 · 재판 · 치안 · 법제 · 사법 일반) 가운데 하나라도 붙은 기사.")])
    return note(lang, "For each decade, the share of dated articles of the principal editions that NIKH classified under justice.", [
        ("glance", f"The highest decade is the {int(top.decade)}s ({pc(top.justice_share)}); the lowest, the {int(low.decade)}s ({pc(low.justice_share)})."),
        ("how", "Each bend of the line is a decade, placed at its first year. Up: the share of justice-classified articles. Hover over the line for each decade's value."),
        ("one", f"The value for the {int(top.decade)}s, {pc(top.justice_share)}, means {n0(top.n_justice)} of that decade's {n0(top.n_dated_articles)} dated articles carry a justice class."),
        ("mis", f"The first and last points are not full decades: the {int(f0.decade)}s are 1392–1399 ({n0(f0.n_dated_articles)} articles), the {int(f1.decade)}s only 1910 ({n0(f1.n_dated_articles)}). The share assumes the classes were assigned the same way throughout, and it is not a number of trials or crimes."),
        ("terms", "Justice-classified = carrying at least one of the six NIKH justice classes (impeachment, punishment, trials, policing, legislation, justice in general).")])


def relief_line(D, lang):
    Yr = D.relief_y.set_index("year_ce")
    top_y = int(Yr.keyword_share.idxmax()); t = Yr.loc[top_y]
    z = int((Yr.keyword_share == 0).sum()); zs = int(((Yr.keyword_share > 0) & (Yr.keyword_share < 0.005)).sum())
    b1, b2 = Yr.loc[1670:1671].keyword_share, Yr.loc[1695:1696].keyword_share
    p = D.precision.get("relief", {}).get("precision", float("nan"))
    if lang == "ko":
        return note(lang, "해마다 본실록의 날짜 있는 기사 가운데 진휼 · 기근 · 흉년 표현이 나오는 기사의 비율을 이은 그림이다.", [
            ("glance", f"가장 높은 해는 {top_y}년({pc(t.keyword_share)})이다. 갈색 띠의 두 대기근 가운데 경신 대기근(1670~1671)은 {pc(b1.min())} · {pc(b1.max())}, 을병 대기근(1695~1696)은 {pc(b2.min())} · {pc(b2.max())}다."),
            ("how", "선이 꺾이는 마디 하나가 한 해다. 가로는 해(1392~1910년), 세로는 그해 키워드 기사의 비율이다. 갈색 띠 둘은 경신(1670~1671) · 을병(1695~1696) 대기근의 해다. 선 위에 커서를 두면 해마다의 값이 보인다."),
            ("one", f"{top_y}년의 봉우리 {pc(t.keyword_share)}는 그해 날짜 있는 기사 {n0(t.n_dated_articles)}건 가운데 {n0(t.n_keyword)}건에 이 표현이 나온다는 뜻이다."),
            ("mis", f"대기근의 해라고 비율이 늘 높게 나오지는 않는다(을병 대기근). 키워드가 나온 기사의 비율이지 굶주림의 크기가 아니다 — 표본에서 잰 정밀도는 {p:.2f}다. 기사가 적은 해는 몇 건으로 값이 크게 흔들린다. 키워드 기사가 없는 해 {z}개는 0으로 그렸다. 커서를 두면 보이는 값은 정수 퍼센트로 반올림해, 기사가 있어도 0.5% 미만인 해 {zs}개는 「0%」로 보인다. " + YEAR["ko"]),
            ("terms", KEYWORD["ko"] + " 진휼 = 나라가 굶주린 백성에게 곡식을 나누어 구하는 일.")])
    return note(lang, "For each year, the share of dated articles of the principal editions with a relief or famine expression.", [
        ("glance", f"The highest year is {top_y} ({pc(t.keyword_share)}). Of the two great famines marked by brown bands, 1670–1671 gives {pc(b1.min())} and {pc(b1.max())}, 1695–1696 gives {pc(b2.min())} and {pc(b2.max())}."),
        ("how", "Each bend of the line is one year. Left to right: year (1392–1910); up: the share of keyword articles in that year. The two brown bands are the years of the great famines of 1670–1671 and 1695–1696. Hover over the line for each year's value."),
        ("one", f"The {top_y} peak, {pc(t.keyword_share)}, means {n0(t.n_keyword)} of that year's {n0(t.n_dated_articles)} dated articles use one of these expressions."),
        ("mis", f"A famine year does not always come out high (1695–1696). It is the share of articles in which a keyword occurs, not the size of a famine; precision measured on a sample is {p:.2f}. In years with few articles a handful of hits moves the value a lot. The {z} years without a keyword article are drawn as 0. The hover values are rounded to whole percent, so the {zs} years with hits but under 0.5% also show '0%'. " + YEAR["en"]),
        ("terms", KEYWORD["en"] + " Relief = the state handing out grain to the starving.")])


def death_line(D, lang):
    E = D.death
    pre = E[E.period.str[:4].astype(int) < 1900]
    pk = pre.loc[pre.mentions_per_1000.idxmax()]; last = E.iloc[-1]; first = E.iloc[0]
    if lang == "ko":
        return note(lang, "50년 안팎으로 나눈 구간마다 본실록 기사 1,000건에 사형 표현이 나오는 「사법-행형」 기사가 몇 건인지와, 그 가운데 기사 안에서 집행이 확인될 몫을 곱해 낮춘 값을 함께 그린 그림이다.", [
            ("glance", f"1900년 전 구간 가운데 언급이 가장 많은 것은 {pk.period}년({pk.mentions_per_1000:.1f})이지만, 집행 확인율로 낮추면 {pk.mentions_x_exec_rate_per_1000:.1f}이다. 마지막 구간 {last.period}년(11년)은 {last.mentions_per_1000:.1f}이다."),
            ("how", f"선이 꺾이는 마디 하나가 구간 하나이고 구간의 가운데 해에 놓았다(처음 {first.period}년과 끝 {last.period}년은 50년이 아니다). 그래서 마디는 눈금(1400 · 1450 …) 사이에 놓인다. 세로는 날짜 있는 기사 1,000건당 건수다. 회녹색 선(「언급 기사/1,000」)은 사형 표현이 나오는 기사, 파란 선(「집행 확인율 보정」)은 거기에 그 구간 표본에서 잰 「기사 안에서 집행이 확인되는」 비율을 곱한 값이다(선 끝에 이름)."),
            ("one", f"{pk.period}년의 회녹색 선 값 {pk.mentions_per_1000:.1f}은 그 구간 날짜 있는 기사 {n0(pk.n_dated_articles)}건 가운데 {n0(pk.n_mentions)}건(1,000건에 {pk.mentions_per_1000:.1f}건)에 사형 표현이 나온다는 뜻이고, 파란 선 값 {pk.mentions_x_exec_rate_per_1000:.1f}은 거기에 표본의 집행 확인율 {pk.exec_rate:.2f}를 곱한 값이다."),
            ("mis", f"사형 표현이 나온다고 사형이 집행된 것은 아니다 — 표본에서 기사 안에서 집행이 확인된 몫은 구간마다 {E.exec_rate.min():.2f}~{E.exec_rate.max():.2f}다. 파란 선도 집행 건수의 흐름이 아니라, 기사 안에서 집행이 확인되는 기사가 1,000건에 몇 건일지 어림한 값이다. 구간마다 표본이 20건이라 집행 확인율이 크게 흔들린다(표의 「95% 구간 아래 끝 · 위 끝」). 선은 구간 사이를 곧게 이었을 뿐 그 사이의 해를 잰 것이 아니다."),
            ("terms", "집행 확인율 = 그 구간 표본 20건(사형 사건을 다루지 않는 기사까지 모두) 가운데, 그 기사가 다루는 사형 사건(범주 「사건」)에서 집행이 확인된(executed = yes) 기사의 몫. 지난 집행을 곁들여 말한 기사(범주 「언급」)의 yes 는 세지 않는다. 1850년 뒤 두 구간의 표본에는 1.0 범위 밖(고종 · 순종 연간)의 기사가 들어 있어 그 보정치는 참고값이다(신뢰도 카드). 언급 기사 = 「사법-행형」 분류이면서 사형 표현이 나오는 기사. 사법-행형 = 국편 분류 가운데 형벌을 집행하는 일(행형 行刑)에 관한 것. 사형 표현 = 참(斬, 목을 벰) · 교(絞, 목을 졸라 죽임) · 능지(凌遲, 몸을 찢어 죽이는 극형) · 사사(賜死, 임금이 독약을 내려 죽게 함) · 복주(伏誅, 형을 받아 죽음) 등. 표의 「95% 구간 아래 끝 · 위 끝」 = 집행 확인율 구간의 두 끝.")])
    return note(lang, "For each period of about 50 years: per 1,000 dated articles, how many are 'justice–punishment' articles using a death-penalty expression, and that rate lowered by the share in which the article itself confirms an execution.", [
        ("glance", f"Before 1900 the most mentions are in {pk.period} ({pk.mentions_per_1000:.1f}), but lowered by the execution-confirmed rate it is {pk.mentions_x_exec_rate_per_1000:.1f}. The last period, {last.period} (11 years), gives {last.mentions_per_1000:.1f}."),
        ("how", f"Each bend of a line is a period, placed at its middle year (the first, {first.period}, and the last, {last.period}, are not 50 years long), so the bends fall between the ticks (1400, 1450 …). Up: per 1,000 dated articles. The gray-green line ('Mentions per 1,000') counts articles with a death-penalty expression; the blue line ('× execution-confirmed rate') multiplies that by the share of the period's sample in which the article confirms an execution (names at the line ends)."),
        ("one", f"The gray-green line's value for {pk.period}, {pk.mentions_per_1000:.1f}, means {n0(pk.n_mentions)} of that period's {n0(pk.n_dated_articles)} dated articles ({pk.mentions_per_1000:.1f} per 1,000) use such an expression; the blue line's value, {pk.mentions_x_exec_rate_per_1000:.1f}, multiplies it by the sample's confirmed rate of {pk.exec_rate:.2f}."),
        ("mis", f"A death-penalty expression does not mean an execution: in the sample, the share of articles confirming one is {E.exec_rate.min():.2f}–{E.exec_rate.max():.2f} by period. The blue line is not a trend in executions either, but an estimate of how many articles per 1,000 confirm one. With 20 sampled articles per period the confirmed rate swings widely (95% lo · hi in the table). The lines only join the periods; the years between are not measured."),
        ("terms", "Execution-confirmed rate = of the period's 20 sampled articles (including those not about a death-penalty case), the share in which the case the article deals with (category 사건, event) is confirmed executed (executed = yes); a yes on an article that only mentions a past execution (category 언급) is not counted. The samples of the two periods after 1850 contain articles outside the 1.0 range (the Gojong and Sunjong years), so their corrected values are indicative only (reliability card). Mention = an article classified justice–punishment that uses a death-penalty expression. Justice–punishment = the NIKH class for carrying out punishments. Death-penalty expressions = 斬 (beheading), 絞 (strangling), 凌遲 (slow slicing), 賜死 (death by poison sent by the king), 伏誅 (put to death) and the like. 95% lo · hi in the table = the lower and upper ends of the interval of the confirmed rate.")])


def source_bars(m, D, lang, items_src, tbl, S):
    """g1 (solar) and g2 (lunar): match rate of observation reports by source."""
    sol = m["id"] == "g1_solar_match"
    rows = [tbl[(tbl.source == s) & (tbl.type == "observed")].iloc[0] for s in items_src]
    top = max(rows, key=lambda r: r.rate_pm1); low = min(rows, key=lambda r: r.rate_pm1)
    sl = next(r for r in rows if r.source == "sillok")
    if lang == "ko":
        ev = "일식" if sol else "월식"
        return note(lang, f"사료마다 날짜 있는 {ev} 「관측 보고」 기사 가운데 기사 날짜 ±1일 안에 그 사료의 관측지에서 보이는 계산 {ev}{"" if sol else "(본영식)"}이 있는 기사의 비율을 견준 그림이다.", [
            ("glance", f"가장 높은 것은 {S[top.source]}({pc(top.rate_pm1)}), 가장 낮은 것은 {S[low.source]}({pc(low.rate_pm1)})이다."),
            ("how", f"막대 하나가 사료 하나다. 가로는 날짜 있는 관측 보고 가운데 맞는 것의 비율이고, 막대가 길수록 그 비율이 크다(건수가 아니다). 관측지는 고려 사료가 개경, 조선 사료가 서울이다. 막대 색은 모두 같고, 이 그림에는 구간 선이 없다(아래 표의 「95% 구간 아래 끝 · 위 끝」 = 95% 구간의 두 끝)."),
            ("one", f"실록 막대의 {pc(sl.rate_pm1, 0)}는 날짜 있는 관측 보고 {n0(sl.n_dated)}건 가운데 {n0(sl.match_pm1)}건이 맞는다는 뜻이다."),
            ("mis", ("사료마다 다루는 시기와 기사의 성격이 달라, 같은 잣대로 잰 값이지만 차이의 까닭은 이 그림으로 알 수 없다. " +
                     ("실록 관측 보고는 코드북 v2 로 다시 분류한 것이라, 「일식 기사의 계산 일식 일치율」 면(코드북 v1, 84건)과 건수 · 비율이 다르다." if sol else f"같은 날(±0일)로 맞춘 비율은 {pc(min(r.rate_pm0 for r in rows), 0)}~{pc(max(r.rate_pm0 for r in rows), 0)}로 크게 낮다(표)."))),
            ("terms", f"계산 {ev} = DE406(미국 제트추진연구소 JPL 의 천체 위치 계산표) 등으로 계산해 그 관측지에서 보였을 {ev}. 관측 보고 = 「{ev}이 있었다」고 그날의 일로 적은 기사(코드북으로 분류).")])
    ev = "solar" if sol else "lunar"
    return note(lang, f"For each source, the share of dated {ev}-eclipse observation reports with a computed {'eclipse' if sol else 'umbral eclipse'} visible at that source's observing site within ±1 day of the article's date.", [
        ("glance", f"The highest is {S[top.source]} ({pc(top.rate_pm1)}); the lowest, {S[low.source]} ({pc(low.rate_pm1)})."),
        ("how", f"Each bar is one source. Left to right: the share of dated observation reports that match; a longer bar means a higher share (not a larger number). The observing site is Gaeseong for the Goryeo sources and Seoul for the Joseon ones. All bars have one color, and this chart has no interval lines (95% lo · hi in the table = the lower and upper ends of the 95% interval)."),
        ("one", f"The Sillok bar, {pc(sl.rate_pm1, 0)}, means {n0(sl.match_pm1)} of its {n0(sl.n_dated)} dated observation reports match."),
        ("mis", ("The sources cover different periods and kinds of article, so although the yardstick is the same, the chart does not say why they differ. " +
                 ("The Sillok reports here were reclassified with codebook v2, so their count and rate differ from the page 'Solar-eclipse articles vs computed eclipses' (codebook v1, 84 articles)." if sol else f"Matched on the same day (±0), the rates are much lower, {pc(min(r.rate_pm0 for r in rows), 0)}–{pc(max(r.rate_pm0 for r in rows), 0)} (table)."))),
        ("terms", "Computed eclipse = an eclipse computed (with DE406, the NASA Jet Propulsion Laboratory table of planetary positions, and the like) to have been visible at that site. Observation report = an article recording the eclipse as an event of that day (classified with the codebook).")])


def weather_bars(m, D, lang, r, kc):
    mid = m["id"]
    if mid == "f1_weather_tokens":
        top = r.loc[r.clear_only.idxmax()]; low = r.loc[r.clear_only.idxmin()]
        if lang == "ko":
            return note(lang, "왕대마다 승정원일기 날 노드 가운데 날씨 갈래가 맑음(晴) 하나뿐인 것의 비율을 막대로 견준 그림이다.", [
                ("glance", f"가장 높은 왕대는 {top[kc]}({pc(top.clear_only)}), 가장 낮은 왕대는 {low[kc]}({pc(low.clear_only)})이다."),
                ("how", "막대 하나가 왕대 하나(인조~순종, 승정원일기가 남은 시기)이고 위에서 아래로 차례대로다. 가로는 날씨가 적힌 날 노드 가운데 「晴」 단독인 노드의 비율이고, 막대가 길수록 그 비율이 높다(건수가 아니다)."),
                ("one", f"{top[kc]} 막대의 {pc(top.clear_only, 0)}는 날씨가 적힌 날 노드 {n0(top.n_days_weather)}개 가운데 그만큼이 날씨 갈래가 맑음뿐이라는 뜻이다."),
                ("mis", "맑은 날의 실제 비율이 아니다. 비 · 눈이 온 날에도 「晴」만 적힌 경우가 있다(측우기 · 근대 관측과 견준 F2 · F3 면). 한 날짜에 날 노드가 둘이면 둘 다 센다."),
                ("terms", "날 노드 = 국편 원문 XML 에서 하루치 기록을 묶는 단위. 「晴」 단독 = 토큰 규칙으로 나누었을 때 날씨 갈래가 맑음 하나뿐인 날(朝晴 처럼 때를 꾸미는 말은 붙어 있어도 된다).")])
        return note(lang, "For each reign, the share of Seungjeongwon Ilgi day nodes whose weather falls in the clear (晴) class alone.", [
            ("glance", f"The highest is {top[kc]} ({pc(top.clear_only)}); the lowest, {low[kc]} ({pc(low.clear_only)})."),
            ("how", "Each bar is one reign (Injo to Sunjong, the years the Ilgi survives), in order from top to bottom. Left to right: of the day nodes with a weather entry, the share that are 晴 only; a longer bar means a higher share (not a larger number)."),
            ("one", f"The {top[kc]} bar, {pc(top.clear_only, 0)}, means that share of its {n0(top.n_days_weather)} weather day nodes fall in the clear class alone."),
            ("mis", "This is not the true share of clear days: days with rain or snow can carry only 晴 too (the F2 and F3 pages compare with the rain gauge and modern observation). A date with two day nodes counts twice."),
            ("terms", "Day node = the unit that groups one day's record in the NIKH source XML. 晴 only = a day whose weather, split by the token rule, falls in the clear class alone (a qualifier such as 朝 'morning' in 朝晴 may be attached).")])
    v = r.missing_days + r.blank_cells
    top = r.loc[v.idxmax()]
    if lang == "ko":
        return note(lang, "왕대마다 승정원일기에서 날 기록이 없는 날과 날씨 칸이 빈 노드를 더한 수를 막대로 견준 그림이다.", [
            ("glance", f"가장 큰 왕대는 {top[kc]}({n0(top.missing_days + top.blank_cells)} — 없는 날 {n0(top.missing_days)}, 빈 칸 {n0(top.blank_cells)})이다."),
            ("how", "막대 하나가 왕대 하나(인조~순종)다. 가로는 「날 노드가 없는 날」과 「날씨 칸이 빈 노드」의 수를 더한 값이고, 막대가 길수록 결측이 많다."),
            ("one", f"{top[kc]} 막대의 {n0(top.missing_days + top.blank_cells)}은 달력 {n0(top.calendar_days)}일 가운데 기록이 없는 날 {n0(top.missing_days)}일과, 날씨 칸이 빈 노드 {n0(top.blank_cells)}개를 더한 수다."),
            ("mis", "날(달력의 하루)과 노드(기록 단위)를 더한 수라, 두 가지를 나누어 보려면 아래 표를 본다. 재위가 길면 커진다. 표의 「결측 비율」은 날 노드가 없는 날만 달력 일수로 나눈 것이다(빈 칸은 들지 않는다)."),
            ("terms", "없는 날 = 달력 일수에서 기록이 있는 서로 다른 날짜의 수를 뺀 것. 빈 칸 = 날 노드는 있으나 날씨 칸이 비었거나 「-」인 것.")])
    return note(lang, "For each reign of the Seungjeongwon Ilgi, days without a day record plus day nodes with an empty weather cell.", [
        ("glance", f"The largest is {top[kc]} ({n0(top.missing_days + top.blank_cells)}: {n0(top.missing_days)} missing days, {n0(top.blank_cells)} empty cells)."),
        ("how", "Each bar is one reign (Injo to Sunjong). Left to right: days without a day node plus day nodes with an empty weather cell; a longer bar means more gaps."),
        ("one", f"The {top[kc]} bar, {n0(top.missing_days + top.blank_cells)}, adds the {n0(top.missing_days)} days of its {n0(top.calendar_days)} calendar days with no record and the {n0(top.blank_cells)} nodes with an empty weather cell."),
        ("mis", "The bar adds days (calendar days) and nodes (record units); the table below keeps them apart. Longer reigns give larger values. The table's missing share is the missing days alone over the calendar days (empty cells are not in it)."),
        ("terms", "Missing day = calendar days minus distinct dates with a record. Empty cell = a day node whose weather cell is empty or '-'.")])
