# Zermatt-Serie: Übersicht und Folgen auf Deutsch (/zermatt/) und Englisch (/en/zermatt/).
# Eine Folge erscheint erst ab ihrem Datum, 06.50 Uhr Zürcher Zeit (LinkedIn um 07.00 Uhr).
# Vorher wird ihre Seite nicht gebaut und eine schon vorhandene gelöscht.
# Testen mit einem anderen Zeitpunkt: ZERMATT_JETZT="2027-01-06 07:00" python3 _quelle/zermatt.py
# Kopf und Fuss stammen aus einer bestehenden Tagebuchseite, damit Stil und Navigation gleich bleiben.
import os, re, html, shutil
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_quelle", "zermatt")
BASE = "https://www.romanhaller.com"
TZ = ZoneInfo("Europe/Zurich")
FREIGABE = (6, 50)  # Uhrzeit, ab der eine Folge am Erscheinungstag online ist

FOLGEN = [  # Nummer, Datum, Titel DE, Titel EN
    (1, "2026-12-24", "Das Dorf, das sich selbst kaufte", "The village that bought itself"),
    (2, "2026-12-26", "Drei Betten", "Three beds"),
    (3, "2026-12-28", "Der 14. Juli 1865", "14 July 1865"),
    (4, "2026-12-30", "Der Aussenseiter", "The outsider"),
    (5, "2027-01-02", "Licht für Weihnachten", "Light for Christmas"),
    (6, "2027-01-03", "Fünfzig Schlitten", "Fifty sledges"),
    (7, "2027-01-04", "Die Italiener auf dem Gletscher", "The Italians on the glacier"),
    (8, "2027-01-05", "Das Wasser", "The water"),
    (9, "2027-01-06", "937 zu 497", "937 to 497"),
]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

# Bild pro Folge: Dateiname in /img/ (ohne -800/-1600), Legende DE, Legende EN
BILDER = {
    1: ("dill-zermatt", "Johann Rudolf Dill, Une partie du village de Zermatt, Lithografie um 1856. Schweizerische Nationalbibliothek, Graphische Sammlung",
        "Johann Rudolf Dill, Une partie du village de Zermatt, lithograph, c. 1856. Swiss National Library, Prints and Drawings"),
}
try:  # weitere Bilder stehen in zermatt_bilder.py, damit Bildwechsel den Generator nicht berühren
    from zermatt_bilder import BILDER as _B
    BILDER.update(_B)
except ImportError:
    pass

SPRACHEN = {
    "de": {"pfad": "/zermatt/", "serie": "Zermatt. Vom Bauerndorf zur Weltmarke", "folge": "Folge", "von": "von 9",
           "uebersicht": "Übersicht", "folgt": "erscheint am", "quellen": "Quellen:", "anderes": "English", "andere": "en",
           "liste": "Die Folgen",
           "intro": ("Über die Festtage erzähle ich in neun Folgen, wie aus einem armen Bergdorf im Wallis eine Weltmarke wurde. "
                     "Jede Folge stützt sich auf Bücher von Menschen aus dem Tal, die meisten in kleinen Auflagen gedruckt und ausserhalb kaum zu finden. "
                     "Erfunden ist nichts. Wo die Quellen schweigen oder sich widersprechen, steht das im Text."),
           "hinweis": 'Die deutsche Fassung ist das Original. Auf <a href="https://www.linkedin.com/in/romanhaller/" rel="noopener">LinkedIn</a> erscheinen die Folgen auf Englisch, die englische Fassung steht auch <a href="{andere}">hier</a>.',
           "desc": "Neun Folgen über die Geschichte von Zermatt, vom Loskauf 1538 bis zum Nein zur Strasse 1972. Nach den Büchern der Zermatter Zeitzeugen."},
    "en": {"pfad": "/en/zermatt/", "serie": "Zermatt. From farming village to world brand", "folge": "Part", "von": "of 9",
           "uebersicht": "Overview", "folgt": "appears on", "quellen": "Sources:", "anderes": "Deutsch", "andere": "de-CH",
           "liste": "The parts",
           "intro": ("Over the holidays I am telling, in nine parts, how a poor mountain village in the Valais became a world brand. "
                     "Each part rests on books written by people from the valley, most of them printed in small runs and hard to find outside it. "
                     "Nothing is invented. Where the sources are silent or contradict each other, the text says so."),
           "hinweis": 'The German version is the original, <a href="{andere}">here on this site</a>. The English version also appears as articles on <a href="https://www.linkedin.com/in/romanhaller/" rel="noopener">LinkedIn</a>.',
           "desc": "Nine parts on the history of Zermatt, from the farmers buying their freedom in 1538 to the vote against the road in 1972. Based on books by people from the valley."},
}

TPL = open(os.path.join(ROOT, "124-paesse", "tag-01", "index.html"), encoding="utf-8").read()
HEAD_TPL = TPL[:TPL.index("<main")]
FOOT_TPL = TPL[TPL.index("<footer"):]
NAV_DE = [("zermatt", "Zermatt"), ("herkunft", "Herkunft"), ("arbeiten", "Arbeiten"), ("werdegang", "Werdegang"), ("velo", "Velo"), ("kontakt", "Kontakt")]
NAV_EN = [("zermatt", "Zermatt"), ("origins", "Origins"), ("work", "Work"), ("career", "Career"), ("cycling", "Cycling"), ("contact", "Contact")]


def jetzt():
    t = os.environ.get("ZERMATT_JETZT")
    return datetime.strptime(t, "%Y-%m-%d %H:%M").replace(tzinfo=TZ) if t else datetime.now(TZ)


def erschienen(now=None):
    now = now or jetzt()
    out = []
    for n, d, _, _ in FOLGEN:
        y, m, t = map(int, d.split("-"))
        if now >= datetime(y, m, t, *FREIGABE, tzinfo=TZ):
            out.append(n)
    return out


def datum(d, lang):
    y, m, t = map(int, d.split("-"))
    return f"{t}. {MONATE[m-1]} {y}" if lang == "de" else f"{t} {MONTHS[m-1]} {y}"


def seite(lang, n=None):
    p = SPRACHEN[lang]["pfad"]
    return p if n is None else f"{p}folge-{n}/"


def head(lang, title, desc, path, other_path, depth):
    s = HEAD_TPL
    s = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", s)
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + html.escape(desc), s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), s)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + BASE + path, s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + BASE + path, s)
    s = s.replace('<meta property="og:type" content="profile">', '<meta property="og:type" content="article">')
    de, en = (path, other_path) if lang == "de" else (other_path, path)
    s = re.sub(r'<link rel="alternate" hreflang="de-CH" href="[^"]*">', f'<link rel="alternate" hreflang="de-CH" href="{BASE}{de}">', s)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', f'<link rel="alternate" hreflang="en" href="{BASE}{en}">', s)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', f'<link rel="alternate" hreflang="x-default" href="{BASE}{de}">', s)
    up = "../" * depth
    s = s.replace("../../", up)
    # Sprachumschalter zeigt auf dieselbe Folge in der anderen Sprache
    s = s.replace(f'<a class="lang" href="{up}en/" hreflang="en" lang="en" title="English">EN</a>',
                  f'<a class="lang" href="{other_path}" hreflang="{"en" if lang == "de" else "de-CH"}" lang="{"en" if lang == "de" else "de-CH"}" title="{SPRACHEN[lang]["anderes"]}">{"EN" if lang == "de" else "DE"}</a>')
    s = s.replace(f'<a href="{up}en/" hreflang="en">English</a>', f'<a href="{other_path}" hreflang="{"en" if lang == "de" else "de-CH"}">{SPRACHEN[lang]["anderes"]}</a>')
    if lang == "en":
        s = s.replace('<html lang="de-CH">', '<html lang="en">')
        for (a, la), (b, lb) in zip(NAV_DE, NAV_EN):
            s = s.replace(f'<a href="{up}#{a}">{la}</a>', f'<a href="/en/#{b}">{lb}</a>')
        s = s.replace(f'<a class="brand" href="{up}">', '<a class="brand" href="/en/">')
        s = s.replace('aria-label="Hauptnavigation"', 'aria-label="Main navigation"')
        s = s.replace('<span class="m-open">Menü</span><span class="m-close">Schliessen</span>', '<span class="m-open">Menu</span><span class="m-close">Close</span>')
    return s


def foot(lang, depth):
    s = FOOT_TPL.replace("../../", "../" * depth)
    if lang == "en":
        s = s.replace(f'<a href="{"../" * depth}impressum/">Impressum und Datenschutz</a>', '<a href="/en/legal/">Legal notice and privacy</a>')
    return s


def img(name, alt, sizes, depth):
    p = "../" * depth
    avail = [w for w in (800, 1600, 2400) if os.path.exists(f"{ROOT}/img/{name}-{w}.jpg")]
    w, h = Image.open(f"{ROOT}/img/{name}-{avail[0]}.jpg").size
    srcset = ", ".join(f"{p}img/{name}-{x}.jpg {x}w" for x in avail)
    return (f'<img src="{p}img/{name}-{avail[min(1, len(avail)-1)]}.jpg" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{html.escape(alt)}" fetchpriority="high">')


def write(path, content):
    full = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)


def remove(path):
    full = os.path.join(ROOT, path.strip("/"))
    if os.path.isdir(full):
        shutil.rmtree(full)


def text(lang, n):
    f = os.path.join(SRC, f"folge-{n}.txt") if lang == "de" else os.path.join(SRC, "en", f"folge-{n}.txt")
    lines = [l.strip() for l in open(f, encoding="utf-8").read().strip().split("\n\n")]
    return lines[0], [l for l in lines[1:] if not l.startswith("[OFFEN")]  # offene Stellen nie veröffentlichen


def build(done):
    for lang in ("de", "en"):
        L = SPRACHEN[lang]
        other = "en" if lang == "de" else "de"
        if not done:
            remove(L["pfad"])
            continue
        # Übersicht
        items = ""
        for n, d, tde, ten in FOLGEN:
            t = tde if lang == "de" else ten
            if n in done:
                items += f'<li><span class="year">{datum(d, lang)}</span><span class="cv-what"><strong><a href="{seite(lang, n)}">{L["folge"]} {n}: {html.escape(t)}</a></strong></span></li>'
            else:
                items += f'<li><span class="year">{datum(d, lang)}</span><span class="cv-what"><strong>{L["folge"]} {n}: {html.escape(t)}</strong>{L["folgt"]} {datum(d, lang)}</span></li>'
        s = head(lang, f'{L["serie"]} · Roman Haller', L["desc"], seite(lang), seite(other), 1 if lang == "de" else 2)
        s += '<main class="diary">\n'
        home = "/" if lang == "de" else "/en/"
        h1, sub = L["serie"].split(". ", 1)
        hb = ("Anton Reckziegel, Plakat für die Bahnen Visp–Zermatt und Zermatt–Gornergrat und die Hotels Seiler, 1898 (Ausschnitt)" if lang == "de"
              else "Anton Reckziegel, poster for the Visp–Zermatt and Zermatt–Gornergrat railways and the Seiler hotels, 1898 (detail)")
        s += f'<section class="origin z-origin z-serie-hero"><figure class="origin-img">{img("zermatt-reckziegel", hb, "(min-width: 900px) 55vw, 100vw", 1 if lang == "de" else 2)}<figcaption>{html.escape(hb)}</figcaption></figure>'
        s += f'<div class="origin-text"><p class="back"><a href="{home}">Roman Haller</a></p><h1>{html.escape(h1)}</h1><p class="z-sub">{html.escape(sub)}</p><p class="z-origin-lead">{L["intro"]}</p>'
        s += f'<p class="note">{L["hinweis"].format(andere=seite(other))}</p></div></section>\n'
        s += f'<section class="cv-sec"><h2 class="sec-h">{L["liste"]}</h2><ol class="cv">{items}</ol></section>\n</main>\n'
        s += foot(lang, 1 if lang == "de" else 2)
        write(seite(lang), s)
        # Folgen
        for n, d, _, _ in FOLGEN:
            if n not in done:
                remove(seite(lang, n))
                continue
            depth = 2 if lang == "de" else 3
            title, paras = text(lang, n)
            body = ""
            for p in paras:
                body += f'<p class="note">{html.escape(p)}</p>' if p.startswith(L["quellen"]) else f"<p>{html.escape(p)}</p>"
            prev = f'<a href="{seite(lang, n-1)}">{L["folge"]} {n-1}</a>' if n - 1 in done else "<span></span>"
            nxt = f'<a href="{seite(lang, n+1)}">{L["folge"]} {n+1}</a>' if n + 1 in done else "<span></span>"
            desc = f'{L["serie"]}, {L["folge"]} {n}: {title}. {paras[1][:120]}'
            s = head(lang, f'{L["folge"]} {n}: {title} · Zermatt · Roman Haller', desc, seite(lang, n), seite(other, n), depth)
            s += '<main class="day">\n'
            if n in BILDER:
                name, cde, cen = BILDER[n]
                alt = cde if lang == "de" else cen
                s += f'<figure class="day-img">{img(name, alt, "(min-width: 900px) 42vw, 100vw", depth)}<figcaption class="note">{html.escape(alt)}</figcaption></figure>\n'
            else:
                s += f'<figure class="day-img">{img("matterhorn", "Matterhorn", "(min-width: 900px) 42vw, 100vw", depth)}</figure>\n'
            s += f'<article class="day-text"><p class="back"><a href="{seite(lang)}">{L["serie"]}</a>, {L["folge"]} {n} {L["von"]}, {datum(d, lang)}</p><h1>{html.escape(title)}</h1>\n'
            s += f'<div class="prose">{body}</div>\n<nav class="day-nav">{prev}<a href="{seite(lang)}">{L["uebersicht"]}</a>{nxt}</nav></article>\n</main>\n'
            s += foot(lang, depth)
            write(seite(lang, n), s)


def sitemap(done):
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"<url><loc>[^<]*/zermatt/[^<]*</loc></url>\n", "", s)
    urls = ""
    if done:
        urls = f"<url><loc>{BASE}/zermatt/</loc></url>\n<url><loc>{BASE}/en/zermatt/</loc></url>\n"
        for n in done:
            urls += f"<url><loc>{BASE}{seite('de', n)}</loc></url>\n<url><loc>{BASE}{seite('en', n)}</loc></url>\n"
    s = s.replace("</urlset>", urls + "</urlset>")
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    done = erschienen()
    build(done)
    sitemap(done)
    print(jetzt().strftime("%Y-%m-%d %H:%M"), "erschienen:", done)
