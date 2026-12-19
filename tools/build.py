#!/usr/bin/env python3
"""Erzeugt die statische Seite von Tierschutz im Kiez e.V.

Aufruf:  python3 tools/build.py            (aus dem Repo-Root)
Benötigt: Python 3, beautifulsoup4 (nur für die Übernahme von Impressum/Datenschutz)

Die Texte von Impressum und Datenschutz stammen aus dem WordPress-Export
(tools/content/*.html). Alle anderen Seiten sind hier im Code gepflegt.
"""
import json
import os
import re
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from wpclean import clean_html  # noqa: E402

SITE = "Tierschutz im Kiez e.V."
MAIL = "tierschutz.im.kiez|gmail.com"
IBAN = "DE95 8306 5408 0004 2921 38"
BIC = "GENODEF1SLR"
PAYPAL = "https://www.paypal.com/donate/?hosted_button_id=9DFBLQPWSZ4YG"
BETTERPLACE = ("https://www.betterplace.org/de/donate/platform/projects/112127-"
               "kleintiere-in-not-von-tierschutz-im-kiez-e-v-brauchen-dringend-hilfe")
BETTERPLACE_PROJ = ("https://www.betterplace.org/de/projects/112127-kleintiere-in-not-von-"
                    "tierschutz-im-kiez-e-v-brauchen-dringend-hilfe")
WISH_BIRDS = "https://amzn.eu/hfiVle2"
WISH_RABBITS = "https://amzn.eu/g3YDkxz"
INSTAGRAM = "https://www.instagram.com/tierschutzimkiez/"
FACEBOOK = "https://www.facebook.com/tierschutzimkiez/"
ORIG = "https://tierschutz-im-kiez.de/wp-content/uploads/"

IMG = json.load(open(os.path.join(HERE, "imgmeta.json")))

NAV = [
    ("Start", "", None),
    ("Adoption", "adoption/", None),
    ("Vermittlungsablauf", "vermittlungsablauf/", None),
    ("Helfen & Spenden", None, [
        ("Mitmachen", "mitmachen/"),
        ("Kooperation", "kooperation/"),
    ]),
    ("Über uns", None, [
        ("Über uns", "ueber-uns/"),
        ("Satzung & Beitragsordnung", "satzung/"),
    ]),
    ("Kontakt", "kontakt/", None),
]

written = []


# ---------------------------------------------------------------- Helfer
def a(href, text, cls="", extra=""):
    """Link; interne Pfade werden relativ zum Seiten-Root geschrieben (Token @@/)."""
    ext = href.startswith("http")
    href = href if ext else "@@/" + href
    c = f' class="{cls}"' if cls else ""
    e = ' rel="noopener" target="_blank"' if ext else ""
    return f'<a href="{href}"{c}{e} {extra}>{text}</a>'.replace(" >", ">")


def img(name, alt, sizes="(min-width:980px) 560px, 100vw", loading="lazy", attrs=""):
    m = IMG[name]
    ws = m["widths"]
    srcset = ", ".join(f"@@/assets/img/{name}-{w}.jpg {w}w" for w in ws)
    mid = min(ws, key=lambda w: abs(w - 960))
    width = mid
    height = round(m["h"] * mid / m["w"])
    return (f'<img src="@@/assets/img/{name}-{mid}.jpg" srcset="{srcset}" sizes="{sizes}" '
            f'width="{width}" height="{height}" alt="{escape(alt)}" loading="{loading}" decoding="async" {attrs}>'
            ).replace(" >", ">")


def mail(text=None, subject=None, show=False):
    t = text or "tierschutz.im.kiez(at)gmail.com"
    s = f' data-subject="{escape(subject)}"' if subject else ""
    sh = " data-show" if show else ""
    return f'<a href="@@/kontakt/" data-mail="{MAIL}"{s}{sh}>{t}</a>'


def pdf_href(rel_path, local_name):
    """Lokale PDF verwenden, falls vorhanden – sonst auf das Original verlinken."""
    if os.path.exists(os.path.join(ROOT, "assets", "pdf", local_name)):
        return "@@/assets/pdf/" + local_name, True
    return ORIG + rel_path, False


def nav_html(slug):
    slug = slug.strip("/")
    items = []
    for label, href, sub in NAV:
        if sub is None:
            cur = ' aria-current="page"' if href.strip("/") == slug else ""
            items.append(f'<li><a class="nav-link" href="@@/{href}"{cur}>{escape(label)}</a></li>')
        else:
            links = []
            for sl, sh in sub:
                cur = ' aria-current="page"' if sh.strip("/") == slug else ""
                links.append(f'<a href="@@/{sh}"{cur}>{escape(sl)}</a>')
            active = any(sh.strip("/") == slug for _, sh in sub)
            op = ""
            items.append(
                f'<li><details><summary{" aria-current=page" if active else ""}>{escape(label)}</summary>'
                f'<div class="dropdown">{"".join(links)}</div></details></li>')
    return "\n".join(items)


def layout(slug, title, desc, body, og_img="logo-512.png", head_class=""):
    full_title = SITE if not title else f"{title} – {SITE}"
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{escape(full_title)}">
<meta property="og:description" content="{escape(desc)}">
<meta name="theme-color" content="#1e5c45">
<link rel="icon" href="@@/favicon.ico" sizes="48x48">
<link rel="icon" href="@@/assets/img/logo-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="@@/assets/img/apple-touch-icon.png">
<link rel="preload" href="@@/assets/fonts/bricolage-grotesque-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="@@/assets/css/style.css">
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="@@/" aria-label="{SITE} – Startseite">
      <img src="@@/assets/img/logo-96.png" srcset="@@/assets/img/logo-96.png 1x, @@/assets/img/logo-192.png 2x" width="54" height="54" alt="">
      <span>Tierschutz<br>im Kiez e.V.</span>
    </a>
    <button class="nav-toggle" aria-controls="site-nav" aria-expanded="false">Menü</button>
    <nav class="nav" id="site-nav" aria-label="Hauptnavigation">
      <ul>
{nav_html(slug)}
      </ul>
      <a class="btn btn-butter" href="@@/mitmachen/#geld-spenden">Spenden</a>
    </nav>
  </div>
</header>
<main id="inhalt">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <div class="footer-brand">
          <img src="@@/assets/img/logo-96.png" srcset="@@/assets/img/logo-96.png 1x, @@/assets/img/logo-192.png 2x" width="72" height="72" alt="">
          <p><strong>Tierschutz im Kiez e.V.</strong><br>Marie-Curie-Allee 85<br>c/o Polina Anske<br>10315 Berlin</p>
        </div>
        <div class="social">
          <a href="{INSTAGRAM}" rel="noopener" target="_blank">Instagram</a>
          <a href="{FACEBOOK}" rel="noopener" target="_blank">Facebook</a>
        </div>
      </div>
      <div>
        <h2>Seiten</h2>
        <ul>
          <li><a href="@@/adoption/">Adoption</a></li>
          <li><a href="@@/vermittlungsablauf/">Vermittlungsablauf</a></li>
          <li><a href="@@/mitmachen/">Mitmachen</a></li>
          <li><a href="@@/ueber-uns/">Über uns</a></li>
          <li><a href="@@/satzung/">Satzung &amp; Beitragsordnung</a></li>
        </ul>
      </div>
      <div>
        <h2>Kontakt</h2>
        <ul>
          <li>{mail(show=False)}</li>
        </ul>
      </div>
    </div>
    <div class="legal-row">
      <span>&copy; Tierschutz im Kiez e.V.</span>
      <span><a href="@@/datenschutzerklaerung/">Datenschutzerklärung</a> &nbsp;|&nbsp; <a href="@@/impressum/">Impressum</a></span>
    </div>
  </div>
</footer>
<script src="@@/assets/js/main.js" defer></script>
</body>
</html>
"""


def write(slug, html):
    depth = 0 if slug == "" else slug.strip("/").count("/") + 1
    prefix = "./" if depth == 0 else "../" * depth
    html = html.replace('"@@/"', f'"{prefix}"').replace("@@/", prefix)
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    written.append(path)


def page_head(title, lead, art=None, crumb=None):
    art_html = f'<div class="ph round">{art}</div>' if art else ""
    cls = "" if art else " no-art"
    crumb_html = f'<p class="crumbs">{crumb}</p>' if crumb else ""
    return f"""<section class="page-head{cls}">
  <div class="wrap page-head-grid">
    <div>
      {crumb_html}
      <h1>{title}</h1>
      <p class="lead">{lead}</p>
    </div>
{art_html}
  </div>
</section>"""


def simple_page(slug, title, desc, lead, body, art=None, crumb_parent=None):
    crumb = None
    if crumb_parent:
        crumb = a(crumb_parent[1], escape(crumb_parent[0])) + " / " + escape(title)
    html = page_head(escape(title), lead, art, crumb)
    html += f'\n<section class="section"><div class="wrap">\n{body}\n</div></section>'
    write(slug, layout(slug, title, desc, html))


def faq_item(q, answer_html, open_=False):
    o = " open" if open_ else ""
    return f'<details{o}><summary>{q}</summary><div class="answer">{answer_html}</div></details>'


def bank_block():
    return f"""<div class="bank">
  <dl>
    <dt>Empfänger</dt><dd>Tierschutz im Kiez e.V.</dd>
    <dt>IBAN</dt><dd>{IBAN} <button class="copy-btn" type="button" data-copy="{IBAN}">Kopieren</button></dd>
    <dt>BIC</dt><dd>{BIC} <button class="copy-btn" type="button" data-copy="{BIC}">Kopieren</button></dd>
  </dl>
  <div class="btn-row" style="margin-top:0">
    <span class="paypal-with-fee">{a(PAYPAL, "Per PayPal spenden", "btn btn-butter")} <span class="fee-note">(mit Gebühr)</span></span>
    {a(BETTERPLACE, "Über betterplace.org", "btn btn-ghost")}
  </div>
  <p class="paypal-alt">Oder ohne Gebühr als Freunde direkt an die PayPal Adresse tierschutz.im.kiez@gmail.com</p>
</div>"""


def contact_cta(text="Schreib uns", subject=None):
    return f'<p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}"' \
           + (f' data-subject="{escape(subject)}"' if subject else "") + f'>{text}</a></p>'


# ---------------------------------------------------------------- Startseite
def build_home():
    body = f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1>Jedes Tier verdient das beste Zuhause.</h1>
      <p class="lead">Wir sind ein Tierschutzverein in Berlin-Lichtenberg. Wir nehmen Vögel, Kaninchen und andere Kleintiere in
      Not auf, päppeln sie auf und vermitteln sie in ein Für-immer-Zuhause.</p>
      <div class="btn-row">
        {a('adoption/', 'Tier adoptieren', 'btn btn-primary')}
        {a('mitmachen/#geld-spenden', 'Jetzt helfen', 'btn btn-ghost')}
      </div>
    </div>
    <div class="hero-art">
      <div class="photo">{img('nymphensittich-futter', 'Nymphensittich sitzt auf einem Ast neben frischen Kräutern in der Voliere', sizes='(min-width:980px) 520px, 90vw', loading='eager', attrs='fetchpriority="high"')}</div>
    </div>
  </div>
</section>

<section class="section" id="was-wir-tun">
  <div class="wrap">
    <div class="section-head">
      <h2>Tierschutz, so nah wie der eigene Kiez</h2>
      <p>Wir nehmen Kleintiere in Not auf, versorgen sie und vermitteln sie in ein artgerechtes Zuhause.</p>
    </div>
    <ul class="tasks">
      <li><h3>Aufnahme</h3><p>Wir reagieren auf Notfälle im Berliner Kiez, sehen uns die Situation vor Ort an und nehmen Tiere auf, bei denen jede Stunde zählt.</p></li>
      <li><h3>Tierarztbesuche</h3><p>Neuankömmlinge lassen wir direkt durchchecken. Medizinische Notfälle versorgen wir, Kastrationen gehören dazu.</p></li>
      <li><h3>Futterbeschaffung</h3><p>Frischfutter, Gemüse, Kräuter und Äste für Voliere und Gehege: Das ist jede Woche eine Aufgabe für sich.</p></li>
      <li><h3>Pflege</h3><p>Ehrenamtliche betreuen die Tiere vor Ort, reinigen und desinfizieren die Volieren und Gehege.</p></li>
      <li><h3>Aufklärung</h3><p>Wir geben Tierschutzwissen weiter, zum Beispiel zu artgerechter Haltung von Wellensittichen und Nymphensittichen.</p></li>
      <li><h3>Vermittlung</h3><p>Wir vermitteln nach klaren Kriterien in eine artgerechte Haltung mit genügend Platz und Freiflug.</p></li>
    </ul>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap strip" role="group" aria-label="Fotos aus unseren Projekten">
    <div class="ph">{img('nymphensittiche-voliere', 'Zwei Nymphensittiche auf einem Ast in der Außenvoliere', sizes='(min-width:980px) 600px, 100vw')}</div>
    <div class="ph">{img('meerschweinchen', 'Zwei adoptierte Meerschweinchen zwischen Gemüse und Heu', sizes='(min-width:980px) 300px, 50vw')}</div>
    <div class="ph">{img('kaninchen-baby', 'Junges Kaninchen auf Stroh neben Lavendel', sizes='(min-width:980px) 300px, 50vw')}</div>
  </div>
</section>

<section class="section section-mist" id="helfen">
  <div class="wrap">
    <div class="section-head">
      <h2>So kannst du helfen</h2>
      <p>Alle Möglichkeiten und die jeweiligen Details findest du gebündelt auf unserer Mitmachen-Seite.</p>
    </div>
    <ul class="ways">
      <li>{a('mitmachen/#ehrenamt', '<strong>Ehrenamt</strong><span>Vor Ort mit anpacken und Tiere versorgen.</span>')}</li>
      <li>{a('mitmachen/#geld-spenden', '<strong>Geld spenden</strong><span>Futter, Tierarztbesuche und Kastrationen ermöglichen.</span>')}</li>
      <li>{a('mitmachen/#patenschaften', '<strong>Patenschaft</strong><span>Ein Tier oder eine Tiergemeinschaft regelmäßig unterstützen.</span>')}</li>
      <li>{a('mitmachen/#sachspenden', '<strong>Sachspenden</strong><span>Aktuellen Bedarf und Abgabemöglichkeiten ansehen.</span>')}</li>
      <li>{a('mitmachen/#pflegestelle', '<strong>Pflegestelle</strong><span>Einem Tier vorübergehend ein Zuhause geben.</span>')}</li>
      <li>{a('kooperation/', '<strong>Kooperation</strong><span>Mit einer Einrichtung einen Platz für Tiere schaffen.</span>')}</li>
    </ul>
    <p class="btn-row">{a('mitmachen/', 'Alle Möglichkeiten ansehen', 'btn btn-primary')}</p>
  </div>
</section>
"""
    write("", layout("", "", "Tierschutzverein in Berlin-Lichtenberg: Wir nehmen Vögel, Kaninchen und andere Kleintiere in Not auf, pflegen sie und vermitteln sie in ein liebevolles Zuhause.", body))


# ---------------------------------------------------------------- Unterseiten
def build_pages():
    # Adoption
    w_href, w_local = pdf_href("2026/12/Stand-12.26-Wellis.pdf", "Wellis.pdf")
    n_href, n_local = pdf_href("2026/01/Stand-122025-Nymphen.pdf", "Nymphen.pdf")
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Du willst einem Tier aus dem Tierschutz eine zweite Chance geben?</h2>
    <p>Uns freut das jedes Mal aufs Neue, wenn Menschen Tieren aus dem Tierschutz eine zweite Chance geben wollen. Das ist leider immer noch nicht selbstverständlich.</p>
    <p>Bei der Adoption gibt es einiges zu beachten. Wir vermitteln unsere Vögel und Nager an verantwortungsbewusste Menschen. Jeder unserer Fell- oder Federlieblinge hat einen individuellen Charakter und Bedürfnisse. Wir geben dir natürlich alle Informationen und Hilfestellungen, die du benötigst.</p>
    <p>Wir freuen uns, wenn dir das bewusst ist und du gemeinsam mit uns in den Austausch gehen möchtest. Schreib uns gern, und wenn du Fragen hast, steht dir unser Team jederzeit zur Verfügung.</p>
    <p class="btn-row">
      <a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Adoption">Schreib uns direkt</a>
      {a('vermittlungsablauf/', 'So läuft die Vermittlung ab', 'btn btn-ghost')}
    </p>
  </div>
  <div class="ph wide">{img('kaninchen-paar', 'Zwei Kaninchen mit Schlappohren kuscheln auf einer Decke', sizes='(min-width:980px) 540px, 100vw')}</div>
</div>

<h2 id="steckbriefe" style="margin-top:3.5rem">Steckbriefe</h2>
<p>Hier findest du alle Tiere, die gerade ein Zuhause suchen. Die Steckbriefe aktualisieren wir regelmäßig.</p>
<ul class="pdf-list">
  <li><a href="{w_href}" {'' if w_local else 'rel="noopener" target="_blank"'}>Unsere Wellensittiche <span>Steckbriefe als PDF</span></a></li>
  <li><a href="{n_href}" {'' if n_local else 'rel="noopener" target="_blank"'}>Unsere Nymphensittiche <span>Steckbriefe als PDF</span></a></li>
</ul>

<div class="photo-row" style="margin-top:3rem">
  <div class="ph">{img('nymphensittich-stamm', 'Nymphensittich auf einem Holzstamm vor Gitter und Grün', sizes='(min-width:980px) 380px, 100vw')}</div>
  <div class="ph">{img('wellensittiche', 'Mehrere Wellensittiche in Grün und Blau sitzen nebeneinander auf einer Stange', sizes='(min-width:980px) 380px, 100vw', attrs='style="object-position:50% 40%"')}</div>
  <div class="ph">{img('meerschweinchen', 'Zwei Meerschweinchen fressen Gemüse', sizes='(min-width:980px) 380px, 100vw')}</div>
</div>
"""
    simple_page("adoption/", "Adoption", "Wellensittiche, Nymphensittiche, Kaninchen und andere Kleintiere aus dem Berliner Tierschutz adoptieren: So funktioniert die Vermittlung bei Tierschutz im Kiez e.V.",
                "Vögel und Nager, die ein Für-immer-Zuhause suchen.", body, art=img('nymphensittich-schaukel', 'Nymphensittich auf einer Holzschaukel in der Voliere', sizes='300px', loading='eager'))

    # Vermittlungsablauf
    docs = [
        ("Adoption", "2025/12/Tierschutz_Adoption.pdf", "Tierschutz_Adoption.pdf", "Ablauf der Adoption"),
        ("Wellensittiche", "2025/11/Wellensittich_Flyer.pdf", "Wellensittich_Flyer.pdf", "Artgerechte Haltung"),
        ("Nymphensittiche", "2025/11/Nymphensittich_Flyer.pdf", "Nymphensittich_Flyer.pdf", "Artgerechte Haltung"),
    ]
    items = ""
    for t, rel, loc, sub in docs:
        href, ok = pdf_href(rel, loc)
        items += f'<li><a href="{href}" {"" if ok else "rel=\"noopener\" target=\"_blank\""}>{t} <span>{sub}, PDF</span></a></li>\n'
    body = f"""
<div class="prose">
  <h2>Artgerechte Haltung</h2>
  <p>In den folgenden PDFs finden Sie die Voraussetzungen für eine artgerechte Haltung von Wellensittichen und Nymphensittichen. Diese wurden uns freundlicherweise von der {a('https://www.vetmed.uni-leipzig.de/klinik-fuer-voegel-und-reptilien', 'Klinik für Vögel und Reptilien, Veterinärmedizinische Fakultät, Universität Leipzig')} zur Verfügung gestellt!</p>
  <p>Wir vermitteln unsere Vögel ausschließlich in eine artgerechte Haltung, in der sie genügend Platz und Freiflugmöglichkeiten haben. Dabei orientieren wir uns an den Empfehlungen der oben genannten Klinik.</p>
  <p>Gerne können Sie uns Fotos des zukünftigen Zuhauses zusenden, damit wir die Haltungsbedingungen besser einschätzen können.</p>
</div>
<ul class="pdf-list" style="margin-top:2rem">
{items}</ul>
<p class="btn-row">{a('adoption/', 'Zu den Tieren', 'btn btn-primary')} <a class="btn btn-ghost" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Fotos vom zukünftigen Zuhause">Fotos des Zuhauses senden</a></p>
"""
    simple_page("vermittlungsablauf/", "Vermittlungsablauf", "Wie Tierschutz im Kiez e.V. Wellensittiche, Nymphensittiche und Kleintiere vermittelt: Voraussetzungen für artgerechte Haltung und Ablauf der Adoption.",
                "Wir vermitteln nach Kriterien, die sich an professionellen Tierheimen orientieren.", body,
                art=img('wellensittiche', 'Wellensittiche auf einer Stange', sizes='300px', loading='eager', attrs='style="object-position:50% 40%"'))

    # Alle Unterstützungsangebote stehen zentral auf der Mitmachen-Seite.
    body = f"""
<p>Wir bekommen keine staatliche Förderung. Ob du Zeit, Geld, Dinge oder ein vorübergehendes Zuhause gibst: Hier findest du alle Wege, Tiere in Berlin zu unterstützen.</p>
<ul class="ways support-nav">
  <li>{a('mitmachen/#ehrenamt', '<strong>Ehrenamt</strong><span>Vor Ort mithelfen</span>')}</li>
  <li>{a('mitmachen/#geld-spenden', '<strong>Geldspenden</strong><span>Futter und medizinische Versorgung ermöglichen</span>')}</li>
  <li>{a('mitmachen/#sachspenden', '<strong>Sachspenden</strong><span>Aktuellen Bedarf und Abgabe ansehen</span>')}</li>
  <li>{a('mitmachen/#pflegestelle', '<strong>Pflegestelle</strong><span>Ein Tier vorübergehend aufnehmen</span>')}</li>
  <li>{a('mitmachen/#patenschaften', '<strong>Patenschaften</strong><span>Ein Tier einmalig oder regelmäßig unterstützen</span>')}</li>
  <li>{a('kooperation/', '<strong>Kooperation</strong><span>Platz für eine Voliere anbieten</span>')}</li>
</ul>

<section class="support-section" id="geld-spenden">
  <h2>Geld spenden</h2>
  <div class="donate-grid">
    <div class="prose">
      <p>Deine Spende kommt direkt den Tieren zugute. Wir finanzieren damit Futter und Versorgung für rund 100 Kleintiere, Tierarztbesuche bei medizinischen Notfällen, Kastrationen und den Ausbau unserer Unterbringungsmöglichkeiten.</p>
      <ul class="checks">
        <li>Wir sind als gemeinnütziger Verein anerkannt und werden regelmäßig geprüft.</li>
        <li>Alle arbeiten ehrenamtlich; es fallen keine Verwaltungskosten an.</li>
      </ul>
      <p>Spenden sind steuerlich absetzbar. Fragen zum Spendennachweis beantwortet dir {mail('unser Team', 'Spendennachweis')}.</p>
    </div>
    {bank_block()}
  </div>
</section>

<section class="support-section" id="sachspenden">
  <h2>Sachspenden</h2>
  <div class="prose">
    <p>Für die tägliche Versorgung brauchen wir Futter, Gemüse und Kräuter, Äste (zum Beispiel Haselnuss oder Apfelbaum) sowie Reinigungs-, Wasch- und Hygienematerial. Auch Handschuhe, Küchenrolle, Küchenschwämme und Händedesinfektion nehmen wir gern an.</p>
    <h3>Wunschlisten und weitere Hilfe</h3>
    <ul>
      <li>{a(WISH_RABBITS, 'Amazon-Wunschliste für Kaninchen')}</li>
      <li>{a(WISH_BIRDS, 'Amazon-Wunschliste für Vögel')}</li>
      <li>{a(BETTERPLACE_PROJ, 'Arztrechnungen und mehr über betterplace.org unterstützen')}</li>
    </ul>
  </div>
</section>

<section class="support-section" id="ehrenamt">
  <h2>Ehrenamtlich helfen</h2>
  <div class="prose">
    <p>Wir suchen zuverlässige und flexible Unterstützung für unsere Wellensittiche, Nymphensittiche, andere Ziervögel und Kaninchen. Besonders gut passt es, wenn du in Berlin 10315/10317 oder in der Nähe wohnst.</p>
    <p>Zu den Aufgaben gehören Fütterung, Futterbeschaffung, Betreuung vor Ort, Reinigung und Desinfektion sowie gelegentliche Tierarztbesuche. Was davon passt, besprechen wir individuell.</p>
    <p>Du wohnst nicht in Berlin? Eine Patenschaft ist eine Möglichkeit, aus der Ferne zu helfen.</p>
    {contact_cta('Ehrenamt anfragen', 'Ehrenamtlich helfen')}
  </div>
</section>

<section class="support-section" id="pflegestelle">
  <h2>Pflegestelle werden</h2>
  <div class="prose">
    <p>Eine Pflegestelle gibt einem Tier Zeit, anzukommen, bis sein endgültiges Zuhause gefunden ist. Du nimmst ein Tier vorübergehend bei dir auf; wir unterstützen dich dabei. So wird die spätere Vermittlung erleichtert.</p>
    {contact_cta('Pflegestelle anfragen', 'Pflegestelle werden')}
  </div>
</section>

<section class="support-section" id="patenschaften">
  <h2>Patenschaften</h2>
  <div class="prose">
    <p>Du kannst eine Patenschaft für ein bestimmtes Tier oder eine ganze Tiergemeinschaft übernehmen. Wir unterscheiden zwischen Vogel- und Kaninchenpatenschaften.</p>
    <h3 id="namenspatenschaft">Namenspatenschaft</h3>
    <p>Für einmalig 25 € gibst du einem Tier deiner Wahl einen Wunschnamen. Bitte warte mit der Überweisung, bis wir die Namenspatenschaft bestätigt haben.</p>
    <ol class="steps">
      <li>Wähle ein Tier und fülle die Anfrage mit deinem Wunschnamen aus.</li>
      <li>Wir prüfen, ob der Name noch verfügbar ist, und bestätigen deine Anfrage.</li>
      <li>Nach der Bestätigung überweist du die 25 €.</li>
    </ol>
    <h3>Futter-, Medizin- und Kastrationspatenschaften</h3>
    <p>Mit einem regelmäßigen Beitrag deiner Wahl – zum Beispiel ab 1 € im Monat – unterstützt du Futter, notwendige Tierarztbesuche und Kastrationen. Als Dankeschön für regelmäßige Unterstützung erhältst du eine Urkunde.</p>
    <p class="btn-row">
      <a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Patenschaft">Patenschaft anfragen</a>
      <a class="btn btn-ghost" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Namenspatenschaft: Mein Wunschname">Wunschnamen anfragen</a>
    </p>
  </div>
</section>
"""
    simple_page("mitmachen/", "Mitmachen", "Alle Möglichkeiten, Tierschutz im Kiez e.V. zu unterstützen: Geld- und Sachspenden, Ehrenamt, Pflegestelle und Patenschaften.",
                "Finde den Weg, der zu dir passt – alle Informationen gebündelt an einem Ort.", body)

    def support_alias(slug, title, anchor, description, lead):
        if slug == "geld-spenden/":
            target = "mitmachen/#geld-spenden"
            html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE}</title>
<meta http-equiv="refresh" content="0; url=@@/{target}">
<link rel="canonical" href="@@/{target}">
</head>
<body>
<p>Weiter zu <a href="@@/{target}">Geld spenden auf der Mitmachen-Seite</a>.</p>
</body>
</html>
"""
            write(slug, html)
            return

        body = f"""
<div class="prose">
  <p>Die Informationen zu {title.lower()} findest du jetzt zentral auf unserer Mitmachen-Seite.</p>
  <p class="btn-row">{a(f'mitmachen/#{anchor}', 'Zu den Informationen', 'btn btn-primary')}</p>
</div>
"""
        simple_page(slug, title, description, lead, body, crumb_parent=("Mitmachen", "mitmachen/"))

    support_alias("geld-spenden/", "Geld spenden", "geld-spenden",
                  "Informationen zu Geldspenden für Tierschutz im Kiez e.V.",
                  "Deine Spende unterstützt die Versorgung unserer Tiere.")
    support_alias("sachspenden/", "Sachspenden", "sachspenden",
                  "Informationen zu Sachspenden für Tierschutz im Kiez e.V.",
                  "Hier findest du unseren aktuellen Bedarf und die Abgabemöglichkeiten.")
    support_alias("ehrenamtlich-helfen/", "Ehrenamtlich helfen", "ehrenamt",
                  "Informationen zum Ehrenamt bei Tierschutz im Kiez e.V.",
                  "Hilf vor Ort bei der Versorgung unserer Tiere.")
    support_alias("pflegestelle/", "Pflegestelle werden", "pflegestelle",
                  "Informationen zu Pflegestellen bei Tierschutz im Kiez e.V.",
                  "Gib einem Tier Zeit, anzukommen.")
    support_alias("patenschaften/", "Patenschaften im Tierschutzverein", "patenschaften",
                  "Informationen zu Patenschaften bei Tierschutz im Kiez e.V.",
                  "Unterstütze ein Tier oder eine Tiergemeinschaft.")
    support_alias("namenspaten-gesucht-tierschutz-im-kiez/", "Namenspaten gesucht", "namenspatenschaft",
                  "Informationen zu Namenspatenschaften bei Tierschutz im Kiez e.V.",
                  "Gib einem Tier deinen Wunschnamen.")

    # Kooperation
    body = f"""
<div class="split top">
  <div class="prose">
    <p>Du bist eine öffentliche oder soziale Einrichtung und möchtest mit uns eine Kooperation eingehen? Wir sind offen für Vorschläge und Partnerschaften, die eine fruchtbare Symbiose für alle ergeben. Ohne Mehraufwand einen Mehrwert in deiner Nachbarschaft erschaffen. Als Team überwinden Mensch und Tier jedes Hindernis.</p>
    <p>Wir arbeiten mit öffentlichen und/oder sozialen Institutionen zusammen. Dabei befassen wir uns täglich mit der Weitergabe von relevantem Tierschutzwissen sowie der Betreuung, Versorgung und Pflege der Tiere in den Projekten. Zu unseren Standorten zählt beispielsweise eine Kindertagesstätte, in der wir mehrere Volieren aufstellen durften.</p>
    <h3>Was wir benötigen</h3>
    <ul class="checks">
      <li>Platz für die Voliere, im Freien oder in einer Räumlichkeit</li>
      <li>Zugang zu Leitungswasser für die Pflege und Reinigung</li>
      <li>Stromanschluss, zum Beispiel für die Beleuchtung und Reinigungsgeräte</li>
      <li>Zugang rund um die Uhr zu den Tieren</li>
    </ul>
    <h3>Was wir bieten</h3>
    <ul class="checks">
      <li>Eine artgerechte Vogelvoliere</li>
      <li>Pflege und Betreuung der Vögel und Kleintiere in den Volieren, die in Not geraten sind, durch unsere ehrenamtlichen Helfer</li>
      <li>Die Haftung für die Tiere übernehmen wir</li>
    </ul>
    <p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Kooperation">Kooperation anfragen</a></p>
  </div>
  <div class="ph wide">{img('nymphensittiche-voliere', 'Nymphensittiche in der Außenvoliere', sizes='(min-width:980px) 540px, 100vw')}</div>
</div>
"""
    simple_page("kooperation/", "Kooperation mit dem Tierschutzverein", "Kooperation mit Tierschutz im Kiez e.V.: Wir suchen Stellplätze für Gartenvolieren bei öffentlichen und sozialen Einrichtungen in Berlin.",
                "Wir suchen Einrichtungen mit Platz für eine Voliere.", body, crumb_parent=("Helfen & Spenden", "mitmachen/"))

    # Über uns
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Das ist unser Ziel</h2>
    <p>Wir setzen Tierschutzprojekte im öffentlichen Raum um und möchten Wissen über artgerechte Tierhaltung direkt im Kiez vermitteln. In einer Kindertagesstätte konnten wir bereits mehrere Volieren für aufgenommene Tiere einrichten.</p>
    <p>Mehr über unsere Zusammenarbeit mit Einrichtungen erfährst du auf der Seite Kooperation.</p>
    <p class="btn-row">{a('kooperation/', 'Zur Kooperation', 'btn btn-primary')} {a('satzung/', 'Satzung & Beitragsordnung', 'btn btn-ghost')}</p>
  </div>
  <div class="ph tall">{img('kaninchen-baby', 'Kaninchen auf Stroh, für das ein Namenspate gesucht wird', sizes='(min-width:980px) 480px, 100vw')}</div>
</div>
"""
    simple_page("ueber-uns/", "Über uns", "Tierschutz im Kiez e.V. ist ein gemeinnütziger Tierschutzverein in Berlin-Lichtenberg: Unsere Ziele, Standorte und was wir bieten.",
                "Tierschutz im öffentlichen Raum, im Kiez und für den Kiez.", body)

    # Satzung
    sat, _ = pdf_href("2022/09/Vereinssatzung_TierschutzImKiez_Unterschriften.pdf", "Vereinssatzung_TierschutzImKiez_Unterschriften.pdf")
    beit, _ = pdf_href("2025/05/Beitragsordnung-Tierschutz-im-Kiez.pdf", "Beitragsordnung-Tierschutz-im-Kiez.pdf")
    body = f"""
<ul class="pdf-list">
  <li><a href="{sat}">Vereinssatzung Tierschutz im Kiez e.V. <span>PDF</span></a></li>
  <li><a href="{beit}">Beitragsordnung Tierschutz im Kiez e.V. <span>PDF</span></a></li>
</ul>
"""
    simple_page("satzung/", "Vereinssatzung & Beitragsordnung", "Vereinssatzung und Beitragsordnung von Tierschutz im Kiez e.V. als PDF.",
                "Die Grundlagen unseres Vereins zum Nachlesen.", body, crumb_parent=("Über uns", "ueber-uns/"))

    # Kontakt
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Nimm Kontakt zu uns auf</h2>
    <p>Du hast eine Frage an uns, interessierst dich für ein Tier oder möchtest gern Teil unseres Teams werden? Wir freuen uns auf deine Nachricht.</p>
    <p>Du kannst uns unter der angegebenen E-Mail-Adresse erreichen. Wir freuen uns auf deine Nachricht :)</p>
    <h3>Informationen</h3>
    <p><strong>E-Mail</strong><br>{mail(show=False)}</p>
    <p><strong>Sachspenden</strong><br>Wir nehmen gerne Sachspenden an. Bitte kontaktiere uns vorab per E-Mail.</p>
    <p><strong>Vereinssitz</strong><br>Tierschutz im Kiez e.V., Marie-Curie-Allee 85, c/o Polina Anske, 10315 Berlin</p>
    <p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Anfrage an Tierschutz im Kiez">E-Mail schreiben</a></p>
  </div>
  <div>
    <div class="ph wide">{img('kaninchen-gehege', 'Kaninchen auf einer Holzplattform im Gehege', sizes='(min-width:980px) 540px, 100vw')}</div>
    <h2 style="margin-top:2rem">Du willst uns unterstützen?</h2>
    <p>{a(BETTERPLACE_PROJ, 'Spenden über betterplace.org')}<br>{a(PAYPAL, 'Spenden per PayPal')}<br>{a(WISH_BIRDS, 'Amazon-Wunschliste für Vögel')}<br>{a(WISH_RABBITS, 'Amazon-Wunschliste für Kaninchen')}</p>
    <p>Mehr Möglichkeiten findest du unter {a('mitmachen/', 'Mitmachen')}.</p>
  </div>
</div>
"""
    simple_page("kontakt/", "Kontakt", "Kontakt zu Tierschutz im Kiez e.V. in Berlin-Lichtenberg: E-Mail und Sachspenden.",
                "Fragen, ein Tier im Blick oder Lust mitzumachen? Schreib uns.", body)


# ---------------------------------------------------------------- Inhalte aus WordPress
SLUG_MAP = {
    "namenspaten-gesucht-tierschutz-im-kiez": "namenspaten-gesucht-tierschutz-im-kiez/",
    "kontakt": "kontakt/", "mitmachen": "mitmachen/", "adoption": "adoption/",
    "impressum": "impressum/", "datenschutzerklaerung": "datenschutzerklaerung/",
}


def link_map(href):
    m = re.match(r"https?://(?:www\.)?tierschutz-im-kiez\.de/?(.*)$", href)
    if not m:
        return href
    path = m.group(1).split("#")[0].strip("/")
    if path.startswith("wp-content/uploads/"):
        return "@@/assets/pdf/" + os.path.basename(path)
    if path == "":
        return "@@/"
    return "@@/" + SLUG_MAP.get(path, path + "/")


def load_content(name):
    with open(os.path.join(HERE, "content", name), encoding="utf-8") as f:
        return f.read()


def build_content_pages():
    # Impressum
    html = clean_html(load_content("impressum.html"), link_map=link_map, skip_text=("Impressum",), min_heading=2)
    html = html.replace("tierschutz.im.kiez(at)gmail.com", mail())
    body = f'<div class="prose legal">{html}</div>'
    simple_page("impressum/", "Impressum", "Impressum von Tierschutz im Kiez e.V., Marie-Curie-Allee 85, 10315 Berlin.",
                "Angaben gemäß § 5 TMG.", body)

    # Datenschutz
    html = clean_html(load_content("datenschutzerklaerung.html"), link_map=link_map,
                      skip_text=("Datenschutz­erklärung", "Datenschutzerklärung"), min_heading=2)
    html = html.replace("tierschutz.im.kiez(at)gmail.com", mail())
    body = f'<div class="prose legal">{html}</div>'
    simple_page("datenschutzerklaerung/", "Datenschutzerklärung", "Datenschutzerklärung von Tierschutz im Kiez e.V.",
                "Informationen zum Umgang mit personenbezogenen Daten.", body)


def build_404():
    body = f"""<section class="section"><div class="wrap prose">
<h1>Diese Seite gibt es nicht.</h1>
<p>Vielleicht hat sich die Adresse geändert. Von der Startseite kommst du zu allen Bereichen.</p>
<p class="btn-row">{a('', 'Zur Startseite', 'btn btn-primary')} {a('adoption/', 'Tiere ansehen', 'btn btn-ghost')}</p>
</div></section>"""
    html = layout("404", "Seite nicht gefunden", "Diese Seite wurde nicht gefunden.", body)
    # 404.html liegt im Root, nutzt absolute Pfade relativ zum Root
    # 404.html wird von beliebiger Tiefe ausgeliefert, daher absolute Pfade.
    # Standard: Seite liegt im Root der Domain. Für GitHub Pages ohne eigene Domain:
    #   SITE_BASE=/tierschutz_static/ python3 tools/build.py
    base = os.environ.get("SITE_BASE", "/")
    html = html.replace('"@@/"', f'"{base}"').replace("@@/", base)
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(html)
    written.append(os.path.join(ROOT, "404.html"))


if __name__ == "__main__":
    build_home()
    build_pages()
    build_content_pages()
    build_404()
    print(f"{len(written)} Seiten geschrieben")
