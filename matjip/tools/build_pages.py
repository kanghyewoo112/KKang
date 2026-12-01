#!/usr/bin/env python3
"""data.js / data_i18n.js 로 맛집별 고정 HTML 페이지(한국어·영어)를 만듭니다.

사용:  python3 tools/build_pages.py        (matjip 폴더에서)

만드는 것
  ko/<id>.html, en/<id>.html   맛집 상세 페이지 (자바스크립트 없이도 본문이 보임)
  en/index.html                영어 목록
  pages.js                     고정 페이지가 있는 맛집 목록 (app.js, r.js 가 사용)
  sitemap.xml
  index.html                   STATIC-LIST 표시 사이에 한국어 목록을 채움
표준 라이브러리만 씁니다. 영어 번역이 없는 맛집은 영어 페이지를 만들지 않습니다.
"""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

SITE = Path(__file__).resolve().parent.parent
BASE = "https://kanghyewoo112.github.io/KKang/matjip/"
# 애드센스 게시자 ID(예: "ca-pub-1234...")를 넣고 다시 실행하면 생성 페이지에 광고 코드가 들어갑니다.
ADSENSE_CLIENT = "ca-pub-1467743788134339"

T = {
    "ko": dict(site="나만의 맛집 아카이브", back="← 오늘은 어디서 먹지?", aired="{d} 방송", intro="식당 소개",
               menuwhat="어떤 메뉴를 파나요", menu="메뉴판", checked="{d} 확인한 메뉴와 가격이에요. 가격은 바뀔 수 있어요.",
               th_menu="메뉴", th_price="가격", tips="메뉴 선택 시 참고사항", hist="방송 소개 이력", around="주변 가볼 만한 곳",
               visit="방문 정보", src="출처", addr="주소", hours="영업시간", off="휴무", tel="전화", park="주차",
               r_checked="확인일", chk="확인 필요", naver="네이버 지도", google="구글 지도", alt_hero="{n} 대표 이미지",
               alt_menu="{n} 메뉴판", about="소개·문의", privacy="개인정보처리방침",
               footer="정보는 방송·영상 소개 당시 기준이에요. 방문 전에 영업시간과 휴무일을 꼭 확인하세요."),
    "en": dict(site="My restaurant archive", back="← Where to eat today?", aired="Aired {d}", intro="About the restaurant",
               menuwhat="What do they serve?", menu="Menu", checked="Menu and prices checked on {d}. Prices may change.",
               th_menu="Dish", th_price="Price", tips="Ordering tips", hist="TV features", around="Nearby spots",
               visit="Visit info", src="Sources (in Korean)", addr="Address (Korean, for map apps)", hours="Hours",
               off="Closed", tel="Phone", park="Parking", r_checked="Checked on", chk="To be checked",
               naver="Naver Map", google="Google Maps", alt_hero="{n} cover image", alt_menu="{n} menu (in Korean)",
               about="About & contact", privacy="Privacy policy",
               footer="Info is as of when the place was featured. Please check opening hours and days off before you go."),
}
REGION_EN = dict(zip("서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 충북 충남 전북 전남 경북 경남 제주".split(),
                     ["Seoul", "Busan", "Daegu", "Incheon", "Gwangju", "Daejeon", "Ulsan", "Sejong", "Gyeonggi",
                      "Gangwon", "N. Chungcheong", "S. Chungcheong", "N. Jeolla", "S. Jeolla", "N. Gyeongsang",
                      "S. Gyeongsang", "Jeju"]))


def load_js(path: Path, pattern: str):
    s = path.read_text(encoding="utf-8")
    m = re.search(pattern, s)
    if not m:
        raise ValueError(f"{path.name} 에서 데이터를 찾지 못했어요.")
    return json.JSONDecoder().raw_decode(s, m.end())[0]


def localize(d: dict, tr: dict) -> dict:
    """i18n.js 의 loc() 와 같은 규칙으로 영어 사본을 만든다."""
    r, dish = tr["r"][d["id"]], tr.get("dish", {})
    o = dict(d)
    for k in ("name", "program", "episode", "title", "pill", "heroText", "note", "menuWhat", "intro", "tips",
              "hist", "around"):
        if k in r:
            o[k] = r[k]
    o["info"] = {**d.get("info", {}), **r.get("info", {})}
    o["menu"] = [dish.get(m, m) for m in d.get("menu", [])]
    o["menuTable"] = [[dish.get(n, n), dish.get(p, p.replace("원", tr.get("unit", "원"))) if p else p]
                      for n, p in d.get("menuTable", [])]
    o["tags"] = []
    o["address"] = re.sub(r"\([^()]*기준\)", "(per a single or unofficial source)", d.get("address", ""))
    return o


def head(lang, title, desc, url, alts, depth, extra=""):
    up = "../" * depth
    links = "".join(f'<link rel="alternate" hreflang="{l}" href="{u}">\n' for l, u in alts)
    ad = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" '
          'crossorigin="anonymous"></script>\n') if ADSENSE_CLIENT else ""
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
{links}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Jua&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">
{extra}{ad}</head>
'''


def footer(lang, prefix):
    t = T[lang]
    return (f'<footer>\n  <p>{t["footer"]}</p>\n  <nav class="foot-nav"><a href="{prefix}about.html">{t["about"]}</a>'
            f'<a href="{prefix}privacy.html">{t["privacy"]}</a></nav>\n</footer>')


def rich(s, lang):
    return escape(str(s or "")).replace("\n", "<br>").replace("{확인}", f'<mark class="chk">{T[lang]["chk"]}</mark>')


def section(title, inner):
    return f"<section><h2>{title}</h2>{inner}</section>\n" if inner else ""


def paras(lines, lang):
    return "".join(f"<p>{rich(l, lang)}</p>" for l in (lines or []) if l)


def link(u, label):
    return f'<a href="{escape(u)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def detail_page(d, orig, lang, langs):
    t, rid = T[lang], orig["id"]
    url = f"{BASE}{lang}/{rid}.html"
    alts = [(l, f"{BASE}{l}/{rid}.html") for l in langs]
    desc = " ".join(d.get("intro", [])[:2]).replace("{확인}", "")[:160]
    img = orig.get("img") or {}
    og = (f'<meta property="og:type" content="article">\n<meta property="og:title" content="{escape(d.get("title") or d["name"])}">\n'
          f'<meta property="og:description" content="{escape(desc)}">\n<meta property="og:url" content="{url}">\n'
          + (f'<meta property="og:image" content="{BASE}{img["hero"]}">\n' if img.get("hero") else ""))

    pill = d.get("pill", "")
    body = ('<header class="post-head">'
            + (f'<span class="sticker">{escape(d["program"])}</span>' if d.get("program") else "")
            + f'<h1>{escape(d.get("title") or d["name"])}</h1><p class="meta">'
            + (f'<span class="region">{escape(pill)}</span>' if pill else "")
            + (f'<span>{t["aired"].format(d=escape(d["date"]))}</span>' if d.get("date") else "")
            + "</p></header>\n")
    if d.get("warn") and lang == "ko":
        body += f'<p class="warn">{rich(d["warn"], lang)}</p>\n'
    if img.get("hero"):
        body += (f'<img class="hero-img" src="../{img["hero"]}" width="1000" height="1000" '
                 f'alt="{escape(t["alt_hero"].format(n=d["name"]))}: {escape(d.get("heroText", ""))}">\n')

    intro = paras(d.get("intro"), lang)
    if d.get("menuWhat"):
        intro += f'<p class="sub">{t["menuwhat"]}</p><p>{rich(d["menuWhat"], lang)}</p>'
    body += section(t["intro"], intro)

    menu = f'<p>{t["checked"].format(d=escape(d["checked"]))}</p>' if d.get("checked") else ""
    if img.get("menu"):
        menu += (f'<img class="menu-img" src="../{img["menu"]}" width="966" loading="lazy" '
                 f'alt="{escape(t["alt_menu"].format(n=d["name"]))}: {escape(", ".join(d.get("menu", [])))}">')
    rows = "".join(
        f'<tr><td>{rich(n, lang)}</td><td class="price">'
        + (rich(p, lang) if p else f'<mark class="chk">{t["chk"]}</mark>') + "</td></tr>"
        for n, p in d.get("menuTable", []))
    if rows:
        menu += (f'<div class="table-wrap"><table class="price-table"><thead><tr><th scope="col">{t["th_menu"]}</th>'
                 f'<th scope="col">{t["th_price"]}</th></tr></thead><tbody>{rows}</tbody></table></div>')
    body += section(t["menu"], menu)

    body += section(t["tips"], "".join(
        f'<p class="sub">{escape(h)}</p><p>{rich(b, lang)}</p>' for h, b in d.get("tips", [])))
    body += section((lang == "ko" and d.get("histTitle")) or t["hist"], paras(d.get("hist"), lang))
    if d.get("around"):
        inner = f'<p>{rich(d["aroundNote"], lang)}</p>' if d.get("aroundNote") and lang == "ko" else ""
        inner += '<ul class="around">' + "".join(
            f"<li><strong>{escape(n)}</strong><span>{rich(x, lang)}</span></li>" for n, x in d["around"]) + "</ul>"
        body += section(t["around"], inner)

    info = d.get("info", {})
    rows = [("addr", d.get("address")), ("hours", info.get("hours")), ("off", info.get("off")),
            ("tel", info.get("tel")), ("park", info.get("park")), ("r_checked", d.get("checked"))]
    q = quote(f'{orig["name"]} {orig.get("address", "")}')
    body += section(t["visit"], '<dl class="info">' + "".join(
        f"<div><dt>{t[k]}</dt><dd>{rich(v, lang)}</dd></div>" for k, v in rows if v)
        + '</dl><div class="actions">' + link(f"https://map.naver.com/p/search/{q}", t["naver"])
        + link(f"https://www.google.com/maps/search/?api=1&query={q}", t["google"]) + "</div>")
    srcs = "".join(f"<li>{link(u, n)}</li>" for n, u in d.get("src", []) if re.match(r"https?://", u))
    body += section(t["src"], f'<ol class="src">{srcs}</ol>' if srcs else "")
    if d.get("tags"):
        body += '<p class="tags">' + "".join(f"<span>{escape(x)}</span>" for x in d["tags"]) + "</p>\n"

    names = {"ko": "한국어", "en": "English"}
    switch = "".join(
        f'<a href="../{l}/{rid}.html" lang="{l}"' + (' class="on" aria-current="page"' if l == lang else "")
        + f">{names[l]}</a>" for l in langs)
    # 목록으로 돌아갔을 때 같은 언어가 보이도록 저장
    remember = f"<script>try{{localStorage.setItem('matjip.lang','{lang}')}}catch(e){{}}</script>"
    return (head(lang, f'{d["name"]} | {t["site"]}', desc, url, alts, 1, og)
            + f'''<body>
<header class="topbar">
  <a class="back" href="../">{t["back"]}</a>
  <nav class="lang" aria-label="Language">{switch}</nav>
</header>

<main class="post-wrap">
<article class="post">
{body}</article>
</main>

{footer(lang, "../" if lang == "ko" else "")}
{remember}
</body>
</html>
''')


def card(d, lang, href, img_prefix):
    img = d.get("img") or {}
    thumb = (f'<a class="thumb" href="{href}" tabindex="-1" aria-hidden="true"><img src="{img_prefix}{img["thumb"]}" '
             'width="480" height="480" alt="" loading="lazy"></a>') if img.get("thumb") else ""
    region = REGION_EN.get(d.get("region"), d.get("region")) if lang == "en" else d.get("region")
    return ('<article class="card">' + (f'<span class="sticker">{escape(d["program"])}</span>' if d.get("program") else "")
            + thumb + f'<h2><a class="name" href="{href}">{escape(d["name"])}</a></h2>'
            + (f'<span class="region">{escape(region)}</span>' if region else "")
            + f'<p>{escape(", ".join(d.get("menu", [])))}</p></article>')


def en_index(items):
    desc = "Restaurants in Korea featured on TV and YouTube, with menus, prices and visit info."
    cards = "\n".join(card(d, "en", f'{o["id"]}.html', "../") for d, o in items)
    return (head("en", "Where to eat today? Korean restaurants featured on TV", desc, f"{BASE}en/",
                 [("ko", BASE), ("en", f"{BASE}en/")], 1)
            + f'''<body>
<header class="hero">
  <h1 class="caption"><span>Where shall</span><span>we eat today?</span></h1>
  <p class="subtitle">Every spot from the shows, all in one place</p>
  <p class="count">{len(items)} places · <a href="../" onclick="try{{localStorage.setItem('matjip.lang','en')}}catch(e){{}}">Search &amp; filter</a></p>
</header>
<main>
  <section class="grid">
{cards}
  </section>
</main>
{footer("en", "")}
</body>
</html>
''')


def main():
    data = load_js(SITE / "data.js", r"window\.RESTAURANTS\s*=\s*")
    en = load_js(SITE / "data_i18n.js", r'window\.TR\["en"\]\s*=\s*')
    data = sorted((d for d in data if not d.get("sample")), key=lambda d: (d.get("date", ""), d["id"]), reverse=True)
    for lang in ("ko", "en"):
        (SITE / lang).mkdir(exist_ok=True)
    pages, en_items, urls = {"ko": [], "en": []}, [], ["", "en/", "about.html", "privacy.html",
                                                       "en/about.html", "en/privacy.html"]
    for d in data:
        rid = d["id"]
        if not re.fullmatch(r"[0-9A-Za-z_-]+", rid):
            raise ValueError(f"파일 이름으로 쓸 수 없는 id: {rid}")
        langs = ["ko", "en"] if rid in en["r"] else ["ko"]
        for lang in langs:
            loc = d if lang == "ko" else localize(d, en)
            (SITE / lang / f"{rid}.html").write_text(detail_page(loc, d, lang, langs), encoding="utf-8")
            pages[lang].append(rid)
            urls.append(f"{lang}/{rid}.html")
            if lang == "en":
                en_items.append((loc, d))
    # 데이터에서 빠진 맛집의 옛 페이지 삭제
    for lang in ("ko", "en"):
        for f in (SITE / lang).glob("*.html"):
            if re.fullmatch(r"\d{8}-\d+", f.stem) and f.stem not in pages[lang]:
                f.unlink()
    (SITE / "en" / "index.html").write_text(en_index(en_items), encoding="utf-8")
    (SITE / "pages.js").write_text(
        "// tools/build_pages.py 가 만듭니다. 직접 고치지 마세요.\nwindow.STATIC_PAGES = "
        + json.dumps(pages) + ";\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    index = SITE / "index.html"
    cards = "\n".join(card(d, "ko", f'ko/{d["id"]}.html', "") for d in data)
    s, n = re.subn(r"(<!-- STATIC-LIST -->).*?(<!-- /STATIC-LIST -->)",
                   lambda m: f"{m[1]}\n{cards}\n{m[2]}", index.read_text(encoding="utf-8"), flags=re.S)
    if n != 1:
        raise ValueError("index.html 에 STATIC-LIST 표시가 없어요.")
    index.write_text(s, encoding="utf-8")
    print(f"고정 페이지: 한국어 {len(pages['ko'])}개, 영어 {len(pages['en'])}개")


if __name__ == "__main__":
    main()
