#!/usr/bin/env python3
"""Bouwt GameWijzer (gamewijzer.netlify.app) naar public/.
Gebruik: python3 build/gen.py   (Netlify voert dit uit bij elke deploy)."""
import html, json, re, shutil, sys, pathlib, urllib.request
from email.utils import format_datetime
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import CATS, ARTIKELEN, MAIN

SITE = "https://gamewijzer.netlify.app"
NAAM = "GameWijzer"
SUB = "Gratis browsergames uitgelegd"
DATUM = "2026-12-15"
DATUM_NL = "15 december 2026"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public"
e = html.escape
CATNAAM = {c["slug"]: c["naam"] for c in CATS}
NETWERK = [("SpelletjesHiHi.com", MAIN + "/")]


def fetch(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "GameWijzer-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        dest.write_bytes(r.read())


def dt(a):
    return a.get("datum", DATUM)


def dnl(a):
    return a.get("datum_nl", DATUM_NL)


def minuten(a):
    woorden = len(re.sub(r"<[^>]+>", " ", a["body"]).split())
    return max(2, round(woorden / 200))


def toc(body):
    return re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)


def chips(a):
    c = f'<span class="chip c-{a["cat"]}">{e(CATNAAM[a["cat"]])}</span>'
    if a.get("trending"):
        c += '<span class="chip c-trend">Trending</span>'
    return c


def page(path, title, desc, body, nav="", ld=None, noindex=False):
    canon = SITE + path
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    items = [("/", "Home"), ("/artikelen/", "Artikelen"), ("/trending/", "Trending"),
             ("/categorie/", "Categorieën"), ("/zoeken/", "Zoeken"), ("/over/", "Over ons")]
    menu = "".join(f'<a href="{h}"{" class=on" if nav == h else ""}>{t}</a>' for h, t in items)
    og = SITE + "/img/mahjong-solitaire.png"
    m = re.search(r'data-og="([^"]+)"', body)
    if m:
        og = SITE + m.group(1)
    foot_cats = "".join(f'<li><a href="/categorie/{c["slug"]}/">{e(c["naam"])}</a></li>' for c in CATS)
    foot_net = "".join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in NETWERK)
    doc = f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="-JyXyZjWs-YRNwjS3K1kxHBBuSD-Rz-8KpZtuqVB9gc">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{'article' if path.startswith('/artikel/') else 'website'}">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="{NAAM}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10231c">
<link rel="icon" href="/img/logo.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{NAAM}" href="/rss.xml">
<link rel="stylesheet" href="/css/style.css?v=1">
{lds}
</head>
<body>
<a class="skip" href="#inhoud">Naar de inhoud</a>
<header class="top"><div class="wrap topin">
<a class="brand" href="/"><img src="/img/logo.svg" alt="" width="34" height="34"><span><b>{NAAM}</b><small>{SUB}</small></span></a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu">Menu</button>
<nav class="menu" id="menu" aria-label="Hoofdmenu">{menu}</nav>
</div></header>
<main id="inhoud">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="fgrid">
<div><h2>{NAAM}</h2><p>{NAAM} legt gratis browsergames uit: hoe ze werken, waar ze vandaan komen en waar je ze speelt. We controleren de feiten eerst en zetten onze bronnen onder elk artikel.</p></div>
<div><h2>Categorieën</h2><ul>{foot_cats}</ul></div>
<div><h2>Info</h2><ul><li><a href="/over/">Over ons</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/sitemap.xml">Sitemap</a></li><li><a href="/rss.xml">RSS</a></li></ul></div>
<div><h2>Netwerk</h2><ul>{foot_net}</ul></div>
</div>
<p class="copy">© 2026 {NAAM}. Alle merk- en spelnamen zijn eigendom van hun respectieve eigenaren.</p>
</div></footer>
<script src="/js/main.js?v=1" defer></script>
</body>
</html>
'''
    f = OUT / path.lstrip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def card(a):
    return (f'<a class="card" href="/artikel/{a["slug"]}/"><img src="/img/{a["game"]}.png" alt="" width="1200" height="630" loading="lazy">'
            f'<div class="cbody"><div class="chips">{chips(a)}<span class="date">{dnl(a)}</span></div>'
            f'<h3>{e(a["titel"])}</h3><p>{e(a["desc"])}</p></div></a>')


def trend_list(limit=None):
    rij = sorted(ARTIKELEN, key=lambda a: a["trending"])[:limit]
    return '<ol class="trend">' + "".join(
        f'<li><a href="/artikel/{a["slug"]}/"><span class="n">{a["trending"]}</span><span><b>{e(a["kort"])}</b><small>{e(a["platform"])}</small></span></a></li>'
        for a in rij) + "</ol>"


CTA = f'''<aside class="cta" aria-label="Gratis spelletjes">
<a class="cta-logo" href="{MAIN}/"><img src="/img/spelletjeshihi-180.png" alt="" width="40" height="40"><span>SpelletjesHiHi</span></a>
<span class="pill">GRATIS ONLINE SPELLETJES</span>
<p class="cta-h">Klik. Speel. Klaar!</p>
<p>Direct spelen in je browser, zonder download.</p>
<a class="btn lime" href="{MAIN}/">Nu gratis spelen <span aria-hidden="true">→</span></a>
<a class="ulink" href="{MAIN}/">Naar SpelletjesHiHi <span aria-hidden="true">↗</span></a>
</aside>'''


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    # afbeeldingen van SpelletjesHiHi (eigen site)
    for a in ARTIKELEN:
        fetch(f"{MAIN}/assets/og/{a['game']}.png", OUT / "img" / f"{a['game']}.png")
    fetch(f"{MAIN}/assets/brand/apple-touch-icon.png", OUT / "img" / "spelletjeshihi-180.png")

    org = {"@type": "Organization", "name": NAAM, "url": SITE + "/", "logo": SITE + "/img/logo.svg"}
    nieuw = ARTIKELEN  # zelfde datum: volgorde zoals in content.py

    catcards = "".join(f'<a class="cat" href="/categorie/{c["slug"]}/"><b>{e(c["naam"])}</b><span>{e(c["intro"])}</span></a>' for c in CATS)
    # home
    chiprow = "".join(f'<a class="chip big" href="/categorie/{c["slug"]}/">{e(c["naam"])}</a>' for c in CATS)
    top = sorted(ARTIKELEN, key=lambda a: a["trending"])[0]
    home = f'''<section class="hero"><div class="wrap hgrid">
<div><h1>Gratis browsergames uitgelegd, van patience tot dammen</h1>
<p>Wij checken eerst de feiten en de bronnen, pas dan schrijven we. Eerlijke uitleg, praktische tips en een bronnenlijst die je zelf kunt nakijken.</p>
<form class="search" action="/zoeken/" role="search"><label class="sr" for="q">Zoek een spel</label><input id="q" name="q" type="search" placeholder="Zoek een spel, bijvoorbeeld: freecell"><button class="btn">Zoeken</button></form>
<div class="chiprow">{chiprow}</div></div>
{CTA}
</div></section>
<div class="wrap">
<section class="sec"><h2>Uitgelicht deze week</h2>
<a class="feat" href="/artikel/{top["slug"]}/"><img src="/img/{top["game"]}.png" alt="" width="1200" height="630">
<div><div class="chips">{chips(top)}<span class="date">{dnl(top)}</span></div><h3>{e(top["titel"])}</h3><p>{e(top["desc"])}</p></div></a></section>
<section class="sec"><div class="sh"><h2>Nieuwste artikelen</h2><a href="/artikelen/">Alles bekijken →</a></div>
<div class="grid">{"".join(card(a) for a in nieuw if a is not top)}</div></section>
<section class="sec"><div class="sh"><h2>Trending games</h2><a href="/trending/">Meer →</a></div>{trend_list(5)}</section>
<section class="sec"><h2>Ontdek categorieën</h2><div class="cgrid">{catcards}</div></section>
</div>'''
    page("/", f"{NAAM} – Gratis browsergames uitgelegd, met bronnen",
         "GameWijzer legt gratis browsergames uit: patience, FreeCell, Mahjong, sudoku, 2048 en dammen. Regels, geschiedenis, tips en een eerlijke bronnenlijst.",
         home, "/", [{"@context": "https://schema.org", "@type": "WebSite", "name": NAAM, "url": SITE + "/",
                      "inLanguage": "nl", "publisher": org,
                      "potentialAction": {"@type": "SearchAction", "target": SITE + "/zoeken/?q={q}", "query-input": "required name=q"}}])

    # artikelen-overzicht
    page("/artikelen/", f"Alle artikelen – {NAAM}", "Alle artikelen van GameWijzer over gratis browsergames: regels, geschiedenis en tips, elk met bronnen.",
         f'<div class="wrap"><nav class="crumb"><a href="/">Home</a> › Artikelen</nav><h1>Alle artikelen</h1><p class="lead">Uitleg over gratis spellen die je direct in je browser speelt. Elk artikel heeft een bronnenlijst.</p><div class="grid">{"".join(card(a) for a in nieuw)}</div></div>', "/artikelen/")

    # trending
    page("/trending/", f"Trending games – {NAAM}", "De spellen waar GameWijzer-lezers nu het meest over lezen: Mahjong, FreeCell, Patience, sudoku, dammen en 2048.",
         f'<div class="wrap narrow"><nav class="crumb"><a href="/">Home</a> › Trending</nav><h1>Trending games</h1><p class="lead">De spellen die nu het meest gelezen worden op {NAAM}.</p>{trend_list()}</div>', "/trending/")

    # categorieën
    page("/categorie/", f"Categorieën – {NAAM}", "Ontdek de categorieën van GameWijzer: kaartspellen, puzzels en bordspellen.",
         f'<div class="wrap"><nav class="crumb"><a href="/">Home</a> › Categorieën</nav><h1>Categorieën</h1><div class="cgrid">{catcards}</div></div>', "/categorie/")
    for c in CATS:
        lijst = [a for a in ARTIKELEN if a["cat"] == c["slug"]]
        page(f"/categorie/{c['slug']}/", f"{c['naam']}: uitleg en tips – {NAAM}",
             f"Artikelen over {c['naam'].lower()} op GameWijzer. {c['intro']}",
             f'<div class="wrap"><nav class="crumb"><a href="/">Home</a> › <a href="/categorie/">Categorieën</a> › {e(c["naam"])}</nav><h1>{e(c["naam"])}</h1><p class="lead">{e(c["intro"])}</p><div class="grid">{"".join(card(a) for a in lijst)}</div></div>',
             "/categorie/")

    # artikelen
    for i, a in enumerate(ARTIKELEN):
        t = "".join(f'<li><a href="#{h}">{re.sub("<[^>]+>", "", n)}</a></li>' for h, n in toc(a["body"]))
        speel = "".join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in a["speel"])
        bron = "".join(f'<li><a href="{u}" rel="nofollow noopener">{e(n)}</a></li>' for n, u in a["bronnen"])
        rel = [x for x in ARTIKELEN if x is not a and x["cat"] == a["cat"]] + [x for x in ARTIKELEN if x is not a and x["cat"] != a["cat"]]
        body = f'''<article class="wrap narrow art" data-og="/img/{a["game"]}.png">
<nav class="crumb"><a href="/">Home</a> › <a href="/categorie/{a["cat"]}/">{e(CATNAAM[a["cat"]])}</a> › {e(a["kort"])}</nav>
<div class="chips">{chips(a)}</div>
<h1>{e(a["titel"])}</h1>
<p class="lead">{e(a["desc"])}</p>
<p class="meta">Door de redactie van {NAAM} · Gepubliceerd {dnl(a)} · {minuten(a)} min lezen</p>
<img class="cover" src="/img/{a["game"]}.png" alt="{e(a["kort"])}" width="1200" height="630">
<dl class="facts"><div><dt>Spel</dt><dd>{e(a["kort"])}</dd></div><div><dt>Platform</dt><dd>{e(a["platform"])}</dd></div><div><dt>Bedenker</dt><dd>{e(a["maker"])}</dd></div><div><dt>Feiten gecheckt</dt><dd>{dnl(a)}</dd></div></dl>
<aside class="play"><p>{a.get("play") or f'<b>Zin in een potje {e(a["kort"])}?</b> Speel het gratis bij SpelletjesHiHi, direct in je browser en zonder download.'}</p><a class="btn" href="{a["speel"][0][1]}">▶ Nu spelen</a></aside>
<details class="toc" open><summary>Inhoud</summary><ol>{t}<li><a href="#waar-spelen">Waar speel je {e(a["kort"])} gratis?</a></li><li><a href="#bronnen">Bronnen</a></li></ol></details>
<div class="prose">{a["body"]}
<h2 id="waar-spelen">Waar speel je {e(a["kort"])} gratis?</h2><ul>{speel}</ul>
<h2 id="bronnen">Bronnen</h2><p class="small">Gecontroleerd op {dnl(a)}. Klopt er iets niet? <a href="/contact/">Laat het ons weten</a>.</p><ol class="bronnen">{bron}</ol>
</div>
<section class="sec"><h2>Lees ook</h2><div class="grid three">{"".join(card(x) for x in rel[:3])}</div></section>
</article>'''
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["titel"], "description": a["desc"],
               "image": SITE + f"/img/{a['game']}.png", "datePublished": dt(a), "dateModified": dt(a), "inLanguage": "nl",
               "author": {"@type": "Organization", "name": f"Redactie {NAAM}", "url": SITE + "/over/"}, "publisher": org,
               "mainEntityOfPage": SITE + f"/artikel/{a['slug']}/",
               "citation": [u for _, u in a["bronnen"]]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                  {"@type": "ListItem", "position": 2, "name": CATNAAM[a["cat"]], "item": SITE + f"/categorie/{a['cat']}/"},
                  {"@type": "ListItem", "position": 3, "name": a["kort"], "item": SITE + f"/artikel/{a['slug']}/"}]}]
        page(f"/artikel/{a['slug']}/", a["titel"], a["desc"], body, "/artikelen/", ld)

    # zoeken
    idx = [{"t": a["titel"], "k": a["kort"], "d": a["desc"], "c": CATNAAM[a["cat"]], "u": f"/artikel/{a['slug']}/",
            "x": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", a["body"]))[:1500]} for a in ARTIKELEN]
    (OUT / "zoekindex.json").write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
    page("/zoeken/", f"Zoeken – {NAAM}", "Zoek in de artikelen van GameWijzer.",
         '<div class="wrap narrow"><nav class="crumb"><a href="/">Home</a> › Zoeken</nav><h1>Zoeken</h1><form class="search" action="/zoeken/" role="search"><label class="sr" for="q2">Zoekterm</label><input id="q2" name="q" type="search" placeholder="Bijvoorbeeld: sudoku" autofocus><button class="btn">Zoeken</button></form><p id="zstatus" class="small" aria-live="polite"></p><div id="zres" class="grid"></div></div>',
         "/zoeken/", noindex=True)

    # vaste pagina's
    page("/over/", f"Over ons – {NAAM}", "Wie is GameWijzer en hoe controleren we onze artikelen over gratis browsergames?",
         f'''<div class="wrap narrow prose"><nav class="crumb"><a href="/">Home</a> › Over ons</nav><h1>Over {NAAM}</h1>
<p>{NAAM} schrijft over gratis spellen die je direct in je browser speelt: kaartspellen, puzzels en bordspellen. We leggen uit hoe een spel werkt, waar het vandaan komt en hoe je er beter in wordt.</p>
<h2>Zo werken we</h2><ol><li>We zoeken eerst de feiten op bij betrouwbare bronnen, zoals officiële spelregels, encyclopedieën en de makers zelf.</li><li>Pas daarna schrijven we het artikel, in gewone taal.</li><li>Onder elk artikel staat een bronnenlijst, zodat je alles zelf kunt nakijken.</li><li>Vinden we een fout, dan passen we het artikel aan.</li></ol>
<h2>Waar spelen?</h2><p>{NAAM} hoort bij het netwerk van <a href="{MAIN}/">SpelletjesHiHi</a>, waar je de besproken spellen gratis kunt spelen. Dat staat altijd duidelijk in het artikel, zodat je weet waar een link naartoe gaat.</p></div>''', "/over/")
    page("/contact/", f"Contact – {NAAM}", "Neem contact op met GameWijzer over een artikel, een fout of een tip.",
         f'''<div class="wrap narrow prose"><nav class="crumb"><a href="/">Home</a> › Contact</nav><h1>Contact</h1>
<p>Heb je een vraag, een tip voor een spel of zie je een fout in een artikel? Laat het ons weten via de contactpagina van ons netwerk: <a href="{MAIN}/contact/">SpelletjesHiHi – Contact</a>.</p>
<p>Noem bij een fout de titel van het artikel en, als je die hebt, de bron die laat zien wat er wel klopt.</p></div>''', "/contact/")
    page("/privacy/", f"Privacy – {NAAM}", "Hoe GameWijzer met je gegevens omgaat: geen cookies, geen tracking.",
         f'''<div class="wrap narrow prose"><nav class="crumb"><a href="/">Home</a> › Privacy</nav><h1>Privacy</h1>
<p>Bijgewerkt op {DATUM_NL}.</p>
<h2>Geen cookies, geen tracking</h2><p>{NAAM} plaatst geen cookies en gebruikt geen advertenties of analysediensten. Ook de lettertypen komen van onze eigen server.</p>
<h2>Hosting</h2><p>De site wordt gehost door Netlify. Zoals elke webserver verwerkt Netlify technische gegevens, zoals je IP-adres, om de pagina's te kunnen leveren en misbruik te voorkomen.</p>
<h2>Zoeken</h2><p>De zoekfunctie werkt helemaal in je eigen browser. Je zoekterm wordt niet naar ons verstuurd.</p>
<h2>Links naar andere sites</h2><p>Klik je op een link naar een spel of een bron, dan geldt het privacybeleid van die site.</p></div>''', "/privacy/")

    # 404
    page("/404.html", f"Pagina niet gevonden – {NAAM}", "Deze pagina bestaat niet.",
         '<div class="wrap narrow prose center"><h1>Deze pagina bestaat niet</h1><p>Misschien is hij verplaatst. Zoek het spel dat je zocht of ga terug naar de homepage.</p><p><a class="btn" href="/">Naar de homepage</a> <a class="btn ghost" href="/zoeken/">Zoeken</a></p></div>', "", noindex=True)

    # sitemap, rss, robots
    paths = ["/", "/artikelen/", "/trending/", "/categorie/"] + [f"/categorie/{c['slug']}/" for c in CATS] + \
            [f"/artikel/{a['slug']}/" for a in ARTIKELEN] + ["/over/", "/contact/", "/privacy/"]
    LASTMOD = {f"/artikel/{a['slug']}/": dt(a) for a in ARTIKELEN}
    LASTMOD["/"] = LASTMOD["/artikelen/"] = max(dt(a) for a in ARTIKELEN)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{LASTMOD.get(p, DATUM)}</lastmod></url>\n" for p in paths) + "</urlset>\n", encoding="utf-8")
    items = "".join(f"<item><title>{e(a['titel'])}</title><link>{SITE}/artikel/{a['slug']}/</link><guid>{SITE}/artikel/{a['slug']}/</guid><pubDate>{format_datetime(datetime.fromisoformat(dt(a)).replace(hour=9, tzinfo=timezone.utc))}</pubDate><description>{e(a['desc'])}</description></item>" for a in ARTIKELEN)
    (OUT / "rss.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NAAM}</title><link>{SITE}/</link><description>{SUB}</description><language>nl</language>{items}</channel></rss>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /zoeken/?\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print("OK:", len(paths), "pagina's in sitemap,", len(ARTIKELEN), "artikelen")


if __name__ == "__main__":
    build()
