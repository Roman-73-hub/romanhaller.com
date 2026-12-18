# Zermatt-Serie: Übersicht /zermatt/ und Folgen /zermatt/folge-N/
# Kopf und Fuss stammen aus einer bestehenden Tagebuchseite, damit Stil und Navigation gleich bleiben.
import os, re, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_quelle", "zermatt")
BASE = "https://www.romanhaller.com"
TPL = open(os.path.join(ROOT, "124-paesse", "tag-01", "index.html"), encoding="utf-8").read()
HEAD_TPL = TPL[:TPL.index("<main")]
FOOT_TPL = TPL[TPL.index("<footer"):]

SERIE = "Zermatt. Vom Bauerndorf zur Weltmarke"
FOLGEN = [  # Nummer, Datum, Titel
    (1, "24. Dezember 2026", "Das Dorf, das sich selbst kaufte"),
    (2, "26. Dezember 2026", "Drei Betten"),
    (3, "28. Dezember 2026", "Der 14. Juli 1865"),
    (4, "30. Dezember 2026", "Der Aussenseiter"),
    (5, "2. Januar 2027", "Schienen, Licht und eine verdorbene Aussicht"),
    (6, "3. Januar 2027", "Fünfzig Schlitten"),
    (7, "4. Januar 2027", "Die Italiener auf dem Gletscher"),
    (8, "5. Januar 2027", "Das Wasser"),
    (9, "6. Januar 2027", "937 zu 497"),
]

def head(title, desc, path, depth):
    s = HEAD_TPL
    s = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", s)
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + html.escape(desc), s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), s)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + BASE + path, s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + BASE + path, s)
    s = s.replace('<meta property="og:type" content="profile">', '<meta property="og:type" content="article">')
    s = re.sub(r'<link rel="alternate" hreflang="de-CH" href="[^"]*">', f'<link rel="alternate" hreflang="de-CH" href="{BASE}{path}">', s)
    return s.replace("../../", "../" * depth)

def foot(depth):
    return FOOT_TPL.replace("../../", "../" * depth)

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

done = [n for n, _, _ in FOLGEN if os.path.exists(os.path.join(SRC, f"folge-{n}.txt"))]

# Übersicht
items = ""
for n, d, t in FOLGEN:
    if n in done:
        items += f'<li><span class="year">{d}</span><span class="cv-what"><strong><a href="../zermatt/folge-{n}/">Folge {n}: {html.escape(t)}</a></strong></span></li>'
    else:
        items += f'<li><span class="year">{d}</span><span class="cv-what"><strong>Folge {n}: {html.escape(t)}</strong>folgt</span></li>'
intro = ("Über die Festtage erzähle ich in neun Folgen, wie aus einem armen Bergdorf im Wallis eine Weltmarke wurde. "
         "Jede Folge stützt sich auf Bücher von Menschen aus dem Tal, die meisten in kleinen Auflagen gedruckt und ausserhalb kaum zu finden. "
         "Erfunden ist nichts. Wo die Quellen schweigen oder sich widersprechen, steht das im Text.")
s = head(f"{SERIE} · Roman Haller", "Neun Folgen über die Geschichte von Zermatt, vom Loskauf 1538 bis zum Nein zur Strasse 1972. Nach den Büchern der Zermatter Zeitzeugen.", "/zermatt/", 1)
s += '<main class="diary">\n<section class="diary-hero">'
s += f'<p class="back"><a href="../">Roman Haller</a></p><h1>{SERIE}</h1><p class="velo-lead">{intro}</p>'
s += '<p class="note">Die Folgen erscheinen zuerst auf Englisch als Artikel auf <a href="https://www.linkedin.com/in/romanhaller/" rel="noopener">LinkedIn</a>. Hier steht die deutsche Fassung.</p></section>\n'
s += f'<section class="cv-sec"><h2 class="sec-h">Die Folgen</h2><ol class="cv">{items}</ol></section>\n</main>\n'
s += foot(1)
write("/zermatt/", s)

# Folgen
IMG = {1: ("dill-zermatt", "Johann Rudolf Dill, Une partie du village de Zermatt, Lithografie um 1856. Schweizerische Nationalbibliothek, Graphische Sammlung")}
for n in done:
    lines = [l.strip() for l in open(os.path.join(SRC, f"folge-{n}.txt"), encoding="utf-8").read().strip().split("\n\n")]
    title, paras = lines[0], [l for l in lines[1:] if not l.startswith("[OFFEN")]  # offene Stellen nie veröffentlichen
    d = next(x for x in FOLGEN if x[0] == n)[1]
    body = ""
    for p in paras:
        if p.startswith("Quellen:"):
            body += f'<p class="note">{html.escape(p)}</p>'
        else:
            body += f"<p>{html.escape(p)}</p>"
    prev = f'<a href="../folge-{n-1}/">Folge {n-1}</a>' if n - 1 in done else "<span></span>"
    nxt = f'<a href="../folge-{n+1}/">Folge {n+1}</a>' if n + 1 in done else "<span></span>"
    desc = f"{SERIE}, Folge {n}: {title}. {paras[1][:120]}"
    s = head(f"Folge {n}: {title} · Zermatt · Roman Haller", desc, f"/zermatt/folge-{n}/", 2)
    s += '<main class="day">\n'
    name, alt = IMG.get(n, ("matterhorn", "Das Matterhorn"))
    cap = f'<figcaption class="note">{html.escape(alt)}</figcaption>' if n in IMG else ""
    s += f'<figure class="day-img">{img(name, alt, "(min-width: 900px) 42vw, 100vw", 2)}{cap}</figure>\n'
    s += f'<article class="day-text"><p class="back"><a href="../">{SERIE}</a>, Folge {n} von 9, {d}</p><h1>{html.escape(title)}</h1>\n'
    s += f'<div class="prose">{body}</div>\n<nav class="day-nav">{prev}<a href="../">Übersicht</a>{nxt}</nav></article>\n</main>\n'
    s += foot(2)
    write(f"/zermatt/folge-{n}/", s)
print("gebaut:", ["/zermatt/"] + [f"/zermatt/folge-{n}/" for n in done])
