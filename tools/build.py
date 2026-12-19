#!/usr/bin/env python3
"""Erzeugt die statische Seite von Tierschutz im Kiez e.V.

Aufruf:  python3 tools/build.py            (aus dem Repo-Root)
Benötigt: Python 3, beautifulsoup4 (nur für die Übernahme von Impressum/Datenschutz)

Die Texte von Impressum, Datenschutz und News stammen aus dem WordPress-Export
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
PHONE_MARIA = ("+49 176 30496489", "+4917630496489")
WHATSAPP = ("0171 6189447", "491716189447")
ORIG = "https://tierschutz-im-kiez.de/wp-content/uploads/"

IMG = json.load(open(os.path.join(HERE, "imgmeta.json")))

NAV = [
    ("Start", "", None),
    ("Adoption", "adoption/", None),
    ("Vermittlungsablauf", "vermittlungsablauf/", None),
    ("Helfen & Spenden", None, [
        ("Mitmachen", "mitmachen/"),
        ("Geld spenden", "geld-spenden/"),
        ("Sachspenden", "sachspenden/"),
        ("Ehrenamtlich helfen", "ehrenamtlich-helfen/"),
        ("Pflegestelle werden", "pflegestelle/"),
        ("Patenschaften", "patenschaften/"),
        ("Namenspate werden", "namenspaten-gesucht-tierschutz-im-kiez/"),
        ("Kooperation", "kooperation/"),
    ]),
    ("Über uns", None, [
        ("Über uns", "ueber-uns/"),
        ("Satzung & Beitragsordnung", "satzung/"),
        ("Wichtige Informationen", "wichtige-informationen/"),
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
      <a class="btn btn-butter" href="@@/geld-spenden/">Spenden</a>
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
          <li>Ehrenamt: <a href="tel:{PHONE_MARIA[1]}">{PHONE_MARIA[0]}</a></li>
          <li>WhatsApp: <a href="https://wa.me/{WHATSAPP[1]}" rel="noopener" target="_blank">{WHATSAPP[0]}</a></li>
          <li><a href="{PAYPAL}" rel="noopener" target="_blank">Per PayPal spenden</a></li>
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
    {a(PAYPAL, "Per PayPal spenden", "btn btn-butter")}
    {a(BETTERPLACE, "Über betterplace.org", "btn btn-ghost")}
  </div>
</div>"""


def contact_cta(text="Schreib uns", subject=None):
    return f'<p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}"' \
           + (f' data-subject="{escape(subject)}"' if subject else "") + f'>{text}</a></p>'


# ---------------------------------------------------------------- Startseite
def build_home():
    faq = "".join([
        faq_item("Braucht ihr auch Sachspenden?",
                 "<p>Das Projekt finanziert sich ausschließlich durch Spenden und freut sich sehr über deine Unterstützung! "
                 "Für die tägliche Versorgung der Tiere brauchen wir neben Futter auch u.a. Reinigungsmittel, Waschmittel und "
                 "Hygienematerial. Welche Dinge in den Projekten besonders gebraucht werden, haben wir für dich in der "
                 f"{a(WISH_BIRDS, 'Amazon-Wunschliste')} zusammengefasst. Herzlichen Dank für deine Hilfe!</p>"),
        faq_item("Kann ich aktiv mithelfen und wenn ja, was fällt an?",
                 f"<p>Um bei uns mitzuhelfen, meldest du dich bei Maria unter der Telefonnummer "
                 f"<a href=\"tel:{PHONE_MARIA[1]}\">{PHONE_MARIA[0]}</a> (WhatsApp möglich). Im Allgemeinen fällt beispielsweise "
                 "die Betreuung vor Ort, die Versorgung sowie Instandhaltung durch Reinigung und Desinfektion an. Natürlich müssen "
                 "wir auch mit den Tieren zum Tierarzt, sodass auch Tierarztbesuche anstehen. Darüber können wir uns individuell mit dir unterhalten.</p>"),
        faq_item("Kann ich mit kleinen Spenden wie 1 € helfen?",
                 "<p>Klar! Du kannst 1 € pro Monat, aber auch 5 € oder einen anderen Betrag spenden. Unseren Tieren kommt das zugute, "
                 "denn wir können davon die Kosten der Grundversorgung wie Futter und lebensnotwendige Arztbesuche stemmen.</p>"
                 f"<p>{a(BETTERPLACE, 'Jetzt spenden bei betterplace.org', 'btn btn-primary')}</p>"),
        faq_item("Wie kann ich unterstützen außer durch Spenden?",
                 "<p>Wir brauchen beispielsweise immer wieder verschiedenste Äste für die Vogelvoliere, aber auch Gemüse und/oder "
                 "Kräuter können wir unseren Tieren geben. Wenn du etwas übrig hast, dann sag uns gern Bescheid. Wir und unsere Tiere "
                 f"freuen uns riesig über deine Nachricht! <a href=\"https://wa.me/{WHATSAPP[1]}\" rel=\"noopener\" target=\"_blank\">{WHATSAPP[0]}</a> (WhatsApp möglich)</p>"),
        faq_item("Kann man mit euch zusammenarbeiten?",
                 "<p>Wir arbeiten mit öffentlichen und/oder sozialen Institutionen zusammen. Dabei befassen wir uns täglich mit der "
                 "Weitergabe von relevantem Tierschutzwissen sowie der Betreuung, Versorgung und Pflege der Tiere in den Projekten. "
                 "Zusammenarbeiten können wir also, wenn du einen Stellplatz für Gartenvoliere/n oder Kombinationen aus Innen- und "
                 f"Außenbereichen hast. {mail('Melde dich gern bei uns!', 'Kooperation')}</p>"
                 f"<p>{a('kooperation/', 'Mehr zur Kooperation')}</p>"),
        faq_item("Welche Patenschaftsformen gibt es bei euch?",
                 "<p>Wir unterscheiden dabei zwischen Vogel und Kaninchen. Dann kannst du natürlich entscheiden, ob die Patenschaft "
                 "dauerhaft oder einmalig eingerichtet werden soll.</p><ul>"
                 "<li>Namenspatenschaft (einmalig)</li>"
                 "<li>Futter- und Medizinpatenschaft, etc. (öfter als einmal, hat eine gewisse Dauer, die du entscheidest)</li></ul>"
                 f"<p>{a('patenschaften/', 'Du möchtest direkt eine Patenschaft übernehmen? Hier geht es los.')}</p>"),
    ])

    body = f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1>Jedes Tier verdient das beste Zuhause.</h1>
      <p class="lead">Wir sind ein Tierschutzverein in Berlin-Lichtenberg. Wir nehmen Vögel, Kaninchen und andere Kleintiere in
      Not auf, päppeln sie auf und vermitteln sie in ein Für-immer-Zuhause.</p>
      <div class="btn-row">
        {a('adoption/', 'Tier adoptieren', 'btn btn-primary')}
        {a('geld-spenden/', 'Jetzt spenden', 'btn btn-ghost')}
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
      <p>Wir lieben Tiere und wünschen uns, dass jedes Tier das beste Zuhause hat. Wir wollen aufklären, Wissen weitervermitteln
      und sind die rettenden Hände der Tiere. Dabei kann jede und jeder einen noch so kleinen Beitrag leisten.</p>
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
      <p>Wir bekommen keine staatliche Förderung. Die Schutzgebühr, die du für ein Tier zahlst, fließt direkt zu den Tieren zurück.
      Hier siehst du, wie du dich einbringen kannst.</p>
    </div>
    <ul class="ways">
      <li>{a('ehrenamtlich-helfen/', '<strong>Ehrenamtlich helfen</strong><span>Vor Ort mit anpacken: Reinigung, Fütterung und Futterbeschaffung.</span>')}</li>
      <li>{a('geld-spenden/', '<strong>Geld spenden</strong><span>Schon 1 € im Monat deckt Futter und lebensnotwendige Arztbesuche mit ab.</span>')}</li>
      <li>{a('patenschaften/', '<strong>Patenschaft übernehmen</strong><span>Für ein bestimmtes Tier oder eine ganze Tiergemeinschaft, einmalig oder monatlich.</span>')}</li>
      <li>{a('sachspenden/', '<strong>Sachspenden</strong><span>Äste, Gemüse, Kräuter, Futter und Reinigungsmittel nehmen wir gern an.</span>')}</li>
      <li>{a('pflegestelle/', '<strong>Pflegestelle werden</strong><span>Ein Tier vorübergehend bei dir aufnehmen, wir unterstützen dich dabei.</span>')}</li>
      <li>{a('kooperation/', '<strong>Kooperation</strong><span>Du hast als Einrichtung Platz für eine Voliere? Dann lass uns sprechen.</span>')}</li>
    </ul>
  </div>
</section>

<section class="section section-green on-dark" id="spenden">
  <div class="wrap donate-grid">
    <div>
      <h2>Wir finanzieren uns ausschließlich aus Spenden</h2>
      <p>Wir versorgen aktuell etwa 100 Kleintiere wie Kaninchen, Wellensittiche, Nymphensittiche und andere Ziervögel, kümmern uns um medizinische Notfälle und führen Kastrationen durch. Unser großer Traum ist ein Grundstück im Kiez mit Volieren, Außengehegen und einer Quarantänestation.</p>
      <ul class="checks">
        <li>Gemeinnütziger Verein, regelmäßig vom Staat geprüft</li>
        <li>Alle arbeiten ehrenamtlich, es fallen keine Verwaltungskosten an</li>
        <li>Wir sind jeden Tag im Kiez, in den Pflegestellen und direkt vor Ort</li>
      </ul>
      <p>{a('geld-spenden/', 'Mehr dazu, wofür deine Spende gebraucht wird')}</p>
    </div>
    {bank_block()}
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="ph tall">{img('kaninchen-baby', 'Kaninchen auf Stroh, für das ein Namenspate gesucht wird', sizes='(min-width:980px) 520px, 100vw')}</div>
    <div>
      <h2>Gib einem Tier deinen Wunschnamen</h2>
      <p>Mit einer Namenspatenschaft suchst du einem Tier deiner Wahl einmalig für 25 € den Namen aus. Wer es dauerhaft machen möchte, wird Futter- oder Medizinpate, schon ab 1 € im Monat.</p>
      <p>Als Dankeschön für regelmäßige Unterstützung erhältst du eine Urkunde von uns.</p>
      <div class="btn-row">
        {a('namenspaten-gesucht-tierschutz-im-kiez/', 'Namenspate werden', 'btn btn-primary')}
        {a('patenschaften/', 'Alle Patenschaften', 'btn btn-ghost')}
      </div>
    </div>
  </div>
</section>

<section class="section section-mist" id="faq">
  <div class="wrap">
    <div class="section-head">
      <h2>Kurzes FAQ</h2>
      <p>Hier beantworten wir dir die meistgestellten Fragen. Weitere Antworten gibt es über {a('kontakt/', 'Kontakt')} und {a('wichtige-informationen/', 'Wichtige Informationen')}.</p>
    </div>
    <div class="faq">{faq}</div>
  </div>
</section>

<section class="section section-blush" id="voliere">
  <div class="wrap split top">
    <div>
      <h2>Du hast Platz für eine Voliere?</h2>
      <p>Wir stellen eine artgerechte Vogelvoliere zur Verfügung. Unsere ehrenamtlichen Helfer kümmern sich um Pflege und Betreuung der Vögel und Kleintiere in den Volieren, die in Not geraten sind. Die Haftung für die Tiere übernehmen wir.</p>
      {contact_cta('Kooperation anfragen', 'Kooperation')}
    </div>
    <div>
      <h3>Was wir benötigen</h3>
      <ul class="checks">
        <li>Platz für die Voliere, im Freien oder in einer Räumlichkeit</li>
        <li>Zugang zu Leitungswasser für Pflege und Reinigung</li>
        <li>Stromanschluss, zum Beispiel für Beleuchtung und Reinigungsgeräte</li>
        <li>Zugang rund um die Uhr zu den Tieren</li>
      </ul>
    </div>
  </div>
</section>

<section class="section" id="news">
  <div class="wrap">
    <div class="section-head"><h2>Neuigkeiten</h2></div>
    <article class="news-item">
      <div class="ph wide"><a href="@@/fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel/" tabindex="-1" aria-hidden="true">{img('news', 'Nymphensittich in der Voliere neben frischem Grün', sizes='(min-width:980px) 340px, 100vw')}</a></div>
      <div>
        <h3>{a('fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel/', 'Fundvogel, Futterbeschaffung, Ehrenamtler und Heizungen für unsere Vögel')}</h3>
        <p class="meta">7. August 2022</p>
        <p>Neuigkeiten von Tierschutz im Kiez e.V.: unsere neue Website, Glückskinder, die ein Zuhause gefunden haben, und wie du aktiv im Tierschutz helfen kannst.</p>
        <p>{a('fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel/', 'Beitrag lesen')}</p>
      </div>
    </article>
  </div>
</section>
"""
    write("", layout("", "", "Tierschutzverein in Berlin-Lichtenberg: Wir nehmen Vögel, Kaninchen und andere Kleintiere in Not auf, pflegen sie und vermitteln sie in ein liebevolles Zuhause.", body))


# ---------------------------------------------------------------- Unterseiten
def build_pages():
    # Adoption
    w_href, w_local = pdf_href("2026/12/Stand-12.26-Wellis.pdf", "Stand-12.26-Wellis.pdf")
    n_href, n_local = pdf_href("2026/01/Stand-122025-Nymphen.pdf", "Stand-122025-Nymphen.pdf")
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

    # Mitmachen
    body = f"""
<div class="prose">
  <h2>Ein Teil des Ganzen sein</h2>
  <p>Wir lieben Tiere und wünschen uns, dass jedes Tier das beste Zuhause hat. Mit unserem Tierschutzverein möchten wir in Berlin das Tierwohl schützen. So kümmern wir uns um Notfälle, päppeln diese auf und vermitteln sie bei vollkommener Genesung weiter.</p>
  <p>Unsere Vision ist es, den Tierschutz so kieznah an jeden heranzubringen wie es geht. Tiere schützen in seiner eigenen Berliner Nachbarschaft? Es gibt so viele Kleintiere, die unsere Unterstützung, unsere Expertise und vor allem Liebe benötigen. Dafür brauchen wir natürlich mehr Raum, um diese zu beherbergen und zu versorgen. Aktuell haben wir öffentliche Institutionen gefragt, ob wir dort Tierschutzarbeit leisten dürfen. Dabei haben wir aktuell einen Kooperationspartner.</p>
  {img('helfen-voliere', 'Zwei Nymphensittiche auf einem Zweig mit Blättern in der Voliere', sizes='(min-width:980px) 740px, 100vw')}
  <p>Unser großer Traum ist es, im Berliner Kiez auf einem Grundstück eine große Stellfläche zu haben, auf der wir Volieren und Außengehege haben. Dazu auch eine Quarantänestation, in der verletzte Tiere oder Neuankömmlinge ankommen können.</p>
  <p>Diese Ziele erreichen wir nur mit deiner Unterstützung und Hilfe. Die Schutzgebühr, die du für einen Wellensittich, Nymphensittich, ein Kaninchen oder anderes Kleintier zahlst, fließt direkt wieder zu den Tieren zurück. Als gemeinnütziger Tierschutzverein bekommen wir keinerlei staatliche Förderung, weshalb wir auf deine Hilfe und Spenden angewiesen sind.</p>
</div>
<ul class="ways" style="margin:3rem 0">
  <li>{a('ehrenamtlich-helfen/', '<strong>Ehrenamtlich helfen</strong><span>Du möchtest live vor Ort mithelfen und dich engagieren? Du kannst dich in unseren Projekten in Berlin-Brandenburg als freiwillige/r Mitarbeiter/in einbringen und einen Blick hinter die Kulissen werfen.</span>')}</li>
  <li>{a('geld-spenden/', '<strong>Geld spenden</strong><span>Wir finanzieren uns ausschließlich aus Spenden, da wir staatlich nicht gefördert werden. Hilf uns, helfen zu können.</span>')}</li>
  <li>{a('pflegestelle/', '<strong>Pflegestelle werden</strong><span>Durch Pflegestellen wird es Tieren erheblich erleichtert, adoptiert zu werden und ein endgültiges Zuhause zu finden.</span>')}</li>
  <li>{a('patenschaften/', '<strong>Patenschaft</strong><span>Einer der ersten und leichtesten Schritte, uns zu unterstützen: eine Patenschaft für ein bestimmtes Tier oder eine ganze Tiergemeinschaft.</span>')}</li>
  <li>{a('kooperation/', '<strong>Kooperation</strong><span>Du bist eine öffentliche oder soziale Einrichtung? Wir sind offen für Partnerschaften, die eine fruchtbare Symbiose für alle ergeben.</span>')}</li>
  <li>{a('sachspenden/', '<strong>Sachspenden und Ideen</strong><span>Du hast eine Idee oder eine Fähigkeit, die du bei uns einbringen möchtest? Dann kontaktiere uns.</span>')}</li>
</ul>
<div class="prose">
  <h2>So einfach geht helfen</h2>
  <p>Du möchtest uns unterstützen, indem du Tiere schützt? Ein paar Beispiele:</p>
  <ul>
    <li>Du hast Gemüse gekauft, es vergessen und würdest es jetzt wegwerfen? Denk an uns und melde dich per WhatsApp oder Anruf!</li>
    <li>Du hast einen Garten und kannst ein paar Äste oder Pflanzen an uns weitergeben?</li>
    <li>Du magst einen Berliner Tierschutzverein monatlich unterstützen? Spende doch gern x Euro pro Monat. Als Dankeschön erhältst du eine Urkunde von uns!</li>
  </ul>
</div>
<section class="section section-green on-dark" style="margin-top:3rem;border-radius:var(--radius)">
  <div class="donate-grid" style="padding-inline:clamp(1.2rem,4vw,3rem)">
    <div><h2>Spende jetzt</h2><p>Per Überweisung oder PayPal. Jeder Betrag hilft.</p></div>
    {bank_block()}
  </div>
</section>
"""
    simple_page("mitmachen/", "Mitmachen", "Spenden und helfen bei Tierschutz im Kiez e.V.: Ehrenamt, Geldspende, Pflegestelle, Patenschaft, Kooperation und Sachspenden.",
                "Werde jetzt aktiv im Tierschutz, in deiner eigenen Berliner Nachbarschaft.", body,
                art=img('helfen-voliere', 'Nymphensittiche in der Voliere', sizes='300px', loading='eager'))

    # Geld spenden
    body = f"""
<div class="prose">
  <h2>Wir sind abhängig von dir. Warum?</h2>
  <p>Da wir ein gemeinnütziger Verein sind, sind wir abhängig von Spenden! Wir sehen Nachrichten über Facebookgruppen, lesen auf nebenan.de Hilferufe oder werden angerufen: ein Notfall! Ein Vogel oder ein anderes Kleintier wurde im Berliner Kiez gesichtet, der nicht nach draußen gehört oder komplett hyperventiliert. Wir reagieren sofort und schauen uns die Situation vor Ort an. Da müssen wir immer sehr schnell reagieren, sonst könnte die Chance verpasst werden, das Tier aufzunehmen, oder es könnte zu spät sein.</p>
  <h2>Unsere Gemeinsamkeit: Tierliebe und Hilfe anbieten</h2>
  <p>Unsere Vision ist es, den Tierschutz so kieznah an jeden heranzubringen wie es geht. Tiere schützen in seiner eigenen Berliner Nachbarschaft? Es gibt so viele Kleintiere, die unsere Unterstützung, unsere Expertise und vor allem Liebe benötigen. Dafür brauchen wir natürlich mehr Raum, um diese zu beherbergen und zu versorgen. Unser großer Traum ist es, im Berliner Kiez auf einem Grundstück eine große Stellfläche zu haben, auf der wir Volieren und Außengehege haben. Dazu auch eine Quarantänestation, in der verletzte Tiere oder Neuankömmlinge ankommen können.</p>
  <h2>Wir brauchen finanzielle Hilfe, um</h2>
  <ul class="checks">
    <li>unsere ca. 100 Kleintiere wie Kaninchen, Wellensittiche, Nymphensittiche und andere Ziervögel zu versorgen</li>
    <li>unsere medizinischen Notfälle, unsere sogenannten Sorgenlieblinge, zu versorgen</li>
    <li>Kastrationen durchzuführen</li>
    <li>ein Heim für Tiere auf einem Grundstück zu bauen</li>
  </ul>
  <p>Wir brauchen deine Hilfe und sind unendlich dankbar, dass wir die Tiere mit deiner Hilfe retten und versorgen können! Deine Unterstützung kommt direkt unseren Tieren zugute. Du leistest damit einen Beitrag, der unverzichtbar ist! Bitte spende jetzt, um Leben zu retten!</p>
  <h3>Du spendest transparent, seriös und sicher</h3>
  <ul class="checks">
    <li>Wir, der Verein Tierschutz im Kiez e.V., sind ein gemeinnütziger deutscher Tierschutzverein und werden regelmäßig vom Staat geprüft.</li>
    <li>Wir arbeiten alle ehrenamtlich, somit haben wir keine Verwaltungskosten.</li>
    <li>Wir sind jeden Tag im Berliner Kiez, egal ob in den Pflegestellen oder direkt vor Ort, um uns einen Überblick zu verschaffen und sicherzustellen, dass unsere Hilfe dort ankommt, wo sie am dringendsten benötigt wird.</li>
  </ul>
</div>
<section class="section section-green on-dark" style="margin:3rem 0;border-radius:var(--radius)">
  <div class="donate-grid" style="padding-inline:clamp(1.2rem,4vw,3rem)">
    <div><h2>Spende jetzt</h2><p>Per Überweisung oder PayPal. Du kannst auch einen kleinen Betrag regelmäßig spenden, zum Beispiel 1 € im Monat.</p></div>
    {bank_block()}
  </div>
</section>
<div class="prose">
  <h2>Spendennachweis</h2>
  <p>Du hast dich entschieden, uns mit einer Spende zu unterstützen? Wir freuen uns sehr! Unser Verein Tierschutz im Kiez e.V. ist beim Finanzamt als gemeinnützige Organisation anerkannt. Daher sind wir von der Körperschaftsteuer befreit, und Spenden an unseren Verein können von der Steuer abgesetzt werden. Weitere Informationen zum Spendennachweis folgen.</p>
  <p>Fragen zum Spendennachweis? {mail('Schreib uns eine E-Mail.', 'Spendennachweis')}</p>
</div>
"""
    simple_page("geld-spenden/", "Geld spenden", "Mit deiner Geldspende versorgt Tierschutz im Kiez e.V. rund 100 Kleintiere in Berlin: Futter, Tierarzt, Kastrationen. Per Überweisung, PayPal oder betterplace.",
                "Deine Spende kommt direkt bei den Tieren an.", body,
                art=img('kaninchen-gehege', 'Kaninchen auf einer Holzplattform im Außengehege', sizes='300px', loading='eager', attrs='style="object-position:55% 50%"'))

    # Patenschaften
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Welche Patenschaftsformen gibt es?</h2>
    <p>Eine Patenschaft ist einer der ersten und leichtesten Schritte, uns zu unterstützen: für ein bestimmtes Tier oder gleich eine ganze Tiergemeinschaft, beispielsweise Wellensittiche oder Nymphensittiche. Wir unterscheiden dabei zwischen Vogel und Kaninchen. Du entscheidest, ob die Patenschaft dauerhaft oder einmalig eingerichtet werden soll.</p>
    <h3>Namenspatenschaft (einmalig)</h3>
    <p>Du gibst einem Tier deiner Wahl für einmalig 25 € deinen Wunschnamen. {a('namenspaten-gesucht-tierschutz-im-kiez/', 'So funktioniert die Namenspatenschaft')}.</p>
    <h3>Futter- und Medizinpatenschaft (regelmäßig)</h3>
    <p>Du beteiligst dich öfter als einmal, mit einer Dauer, die du entscheidest, zum Beispiel mit 1 €, 5 € oder einem anderen Beitrag monatlich. Davon bezahlen wir Futter und lebensnotwendige Arztbesuche. Auch Kastrationspatenschaften sind möglich.</p>
    <p>Als Dankeschön für regelmäßige Unterstützung erhältst du eine Urkunde von uns.</p>
    <p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Patenschaft">Patenschaft anfragen</a> {a('geld-spenden/', 'Direkt spenden', 'btn btn-ghost')}</p>
  </div>
  <div class="ph tall">{img('kaninchen-baby', 'Junges Kaninchen auf Stroh', sizes='(min-width:980px) 480px, 100vw')}</div>
</div>
"""
    simple_page("patenschaften/", "Patenschaften im Tierschutzverein", "Patenschaft bei Tierschutz im Kiez e.V.: Namenspatenschaft für 25 Euro einmalig oder Futter- und Medizinpatenschaft ab 1 Euro im Monat.",
                "Unterstütze ein Tier oder eine ganze Tiergemeinschaft, einmalig oder regelmäßig.", body, crumb_parent=("Helfen & Spenden", "mitmachen/"))

    # Namenspaten
    body = f"""
<div class="split top">
  <div>
    <ol class="steps">
      <li>Gehe auf ein Tier deiner Wahl.</li>
      <li>Lies dir das Formular gut durch und fülle es nach bestem Wissen und Gewissen aus.</li>
      <li>Überweise die 25 € noch nicht, da es sein kann, dass sich eine andere Person schon auf dieses Tier mit einem Namen gemeldet hat.</li>
      <li>Im Anschluss melden wir uns direkt bei dir zurück, um dir die Bestätigung zu geben.</li>
      <li>Wir freuen uns natürlich, wenn du nicht nur einmaliger Namenspate wirst, sondern unsere Tiere dauerhaft unterstützt!</li>
    </ol>
    <p style="margin-top:1.5rem">Wir danken dir ganz herzlich für deine Unterstützung! Ohne dich würde das alles nicht funktionieren.</p>
    <p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Namenspatenschaft: Mein Wunschname">Wunschnamen anfragen</a> {a('patenschaften/', 'Alle Patenschaften', 'btn btn-ghost')}</p>
  </div>
  <div class="ph tall">{img('kaninchen-baby', 'Kaninchen, für das ein Namenspate gesucht wird', sizes='(min-width:980px) 480px, 100vw')}</div>
</div>
"""
    simple_page("namenspaten-gesucht-tierschutz-im-kiez/", "Namenspaten gesucht", "Werde Namenspate: Gib einem Tier von Tierschutz im Kiez e.V. für einmalig 25 Euro deinen Wunschnamen.",
                "Wir suchen noch nach deinem Wunschnamen. Hier steht, wie es geht.", body, crumb_parent=("Patenschaften", "patenschaften/"))

    # Ehrenamt
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Mit anpacken, wo es gebraucht wird</h2>
    <p>Hinter den ganzen tollen Fotos steckt viel Arbeit: die Versorgung von Wellensittichen, Nymphensittichen, vielen anderen Ziervögeln und Kaninchen. Du möchtest mit Tieren zu tun haben, bist zuverlässig und kannst bei Nachfrage auch flexibel helfen? Am besten wohnst du in Berlin 10315/10317 oder im Umkreis. Dann suchen wir dich für:</p>
    <ul><li>Reinigung</li><li>Fütterung</li><li>Futterbeschaffung</li></ul>
    <p>Im Allgemeinen fällt außerdem die Betreuung vor Ort an, die Versorgung sowie Instandhaltung durch Reinigung und Desinfektion. Natürlich müssen wir auch mit den Tieren zum Tierarzt. Darüber sprechen wir individuell mit dir.</p>
    <p>Du wohnst nicht in Berlin und möchtest helfen? {a('patenschaften/', 'Übernimm eine Patenschaft')}!</p>
    <h3>So meldest du dich</h3>
    <p>Um bei uns mitzuhelfen, melde dich bei Maria unter <a href="tel:{PHONE_MARIA[1]}">{PHONE_MARIA[0]}</a> (WhatsApp möglich) oder per E-Mail.</p>
    <p class="btn-row"><a class="btn btn-primary" href="tel:{PHONE_MARIA[1]}">Maria anrufen</a><a class="btn btn-ghost" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Ehrenamtlich helfen">E-Mail schreiben</a></p>
  </div>
  <div class="ph wide">{img('helfen-voliere', 'Nymphensittiche in der Voliere zwischen frischen Zweigen', sizes='(min-width:980px) 540px, 100vw')}</div>
</div>
"""
    simple_page("ehrenamtlich-helfen/", "Ehrenamtlich helfen", "Ehrenamtlich im Tierschutz in Berlin-Lichtenberg helfen: Reinigung, Fütterung und Futterbeschaffung für Vögel und Kaninchen.",
                "Du möchtest live vor Ort mithelfen und dich engagieren? Nichts lieber als das!", body, crumb_parent=("Helfen & Spenden", "mitmachen/"))

    # Sachspenden
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Das brauchen wir</h2>
    <p>Das Projekt finanziert sich ausschließlich durch Spenden. Für die tägliche Versorgung der Tiere brauchen wir neben Futter auch Reinigungsmittel, Waschmittel und Hygienematerial. Außerdem brauchen wir immer wieder verschiedenste Äste für die Vogelvoliere, etwa Haselnuss oder Apfelbaum, und Gemüse oder Kräuter für unsere Tiere.</p>
    <h3>In Berlin vorbeibringen</h3>
    <p>In unser Spendenkörbchen in der Rummelsburger Str. 61, 10315 Berlin kannst du Gemüse, Kräuter und anderes Futter sowie Äste abgeben. Das verwenden wir direkt für die Futtergabe oder basteln daraus neues Spielzeug.</p>
    <p>Du hast Gemüse gekauft, es vergessen und würdest es jetzt wegwerfen? Dann denk an uns und melde dich per WhatsApp oder Anruf: <a href="https://wa.me/{WHATSAPP[1]}" rel="noopener" target="_blank">{WHATSAPP[0]}</a>.</p>
    <h3>Von weiter weg helfen</h3>
    <p>Auf unseren Amazon-Wunschlisten steht immer der aktuell größte Bedarf. Einiges gibt es leider nicht über Amazon zu bestellen. Dann hilft auch eine Spende für Arztrechnungen.</p>
    <ul>
      <li>{a(WISH_RABBITS, 'Amazon-Wunschliste: Kaninchen-Träume erfüllen')}</li>
      <li>{a(WISH_BIRDS, 'Amazon-Wunschliste: Wellensittich- und Nymphensittich-Träume')}</li>
      <li>{a(BETTERPLACE_PROJ, 'Arztrechnungen und mehr begleichen (betterplace.org)')}</li>
    </ul>
  </div>
  <div class="ph tall">{img('nymphensittich-stamm', 'Nymphensittich auf einem Stamm', sizes='(min-width:980px) 480px, 100vw')}</div>
</div>
"""
    simple_page("sachspenden/", "Sachspenden", "Sachspenden für Tierschutz im Kiez e.V.: Futter, Äste, Gemüse, Kräuter, Reinigungsmittel. Abgabe in Berlin-Lichtenberg oder per Amazon-Wunschliste.",
                "Futter, Äste, Gemüse und vieles mehr nehmen wir gern an.", body, crumb_parent=("Helfen & Spenden", "mitmachen/"))

    # Pflegestelle
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Warum Pflegestellen so wichtig sind</h2>
    <p>Durch Pflegestellen wird es Tieren erheblich erleichtert, adoptiert zu werden und ein endgültiges Zuhause zu finden. Aktuell haben wir einige private Pflegestellen, die Tiere beherbergen.</p>
    <p>Falls du dir vorstellen kannst, temporär ein Tier bei dir aufzunehmen und dabei von uns unterstützt zu werden, dann kannst du uns gerne kontaktieren.</p>
    <p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}" data-subject="Pflegestelle werden">Pflegestelle anfragen</a></p>
  </div>
  <div class="ph wide">{img('kaninchen-paar', 'Zwei Kaninchen auf einer Decke', sizes='(min-width:980px) 540px, 100vw')}</div>
</div>
"""
    simple_page("pflegestelle/", "Pflegestelle werden", "Pflegestelle für Vögel und Kaninchen werden: Tierschutz im Kiez e.V. in Berlin unterstützt dich bei der vorübergehenden Aufnahme.",
                "Gib einem Tier Zeit, anzukommen, bis sein Für-immer-Zuhause gefunden ist.", body, crumb_parent=("Helfen & Spenden", "mitmachen/"))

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
    <p>Wir haben uns darauf fokussiert, Tierschutzprojekte im öffentlichen Raum umzusetzen. Zu einem unserer Standorte zählt beispielsweise eine Kindertagesstätte. Dort haben wir mehrere Volieren aufstellen dürfen und konnten unsere aufgenommenen Tiere unterbringen. Uns ist es wichtig, dass wir noch mehr Stellplätze für Gartenvoliere/n oder Kombinationen aus Innen- und Außenbereichen erlangen. Zudem haben wir aktuell einige private Pflegestellen, die auch Tiere beherbergen.</p>
    <h3>Wichtig dabei ist, dass wir</h3>
    <ul class="checks">
      <li>Zugang zu Leitungswasser für die Pflege und Reinigung</li>
      <li>einen Stromanschluss, zum Beispiel für die Beleuchtung und Reinigungsgeräte</li>
      <li>24/7 Zugang zu den Tieren haben</li>
    </ul>
    <h3>Was wir dabei bieten</h3>
    <ul class="checks">
      <li>eine artgerechte Vogelvoliere</li>
      <li>Pflege und Betreuung in den Volieren für Tiere, die in Not geraten sind</li>
      <li>fleißige Helfer</li>
      <li>die Übernahme der Haftung für die Tiere</li>
    </ul>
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

    # Wichtige Informationen
    body = f"""
<div class="note">
  <p>Wir bereiten die Informationen für euch auf, sodass hier bald mehr Inhalt steht!</p>
</div>
<p style="margin-top:2rem">Bis dahin: {a('adoption/', 'Adoption')}, {a('vermittlungsablauf/', 'Vermittlungsablauf mit Haltungshinweisen')} und das {a('', 'Kurze FAQ auf der Startseite')} beantworten die häufigsten Fragen. Für alles andere {mail('schreib uns einfach.', 'Frage an Tierschutz im Kiez')}</p>
"""
    simple_page("wichtige-informationen/", "Wichtige Informationen", "Wichtige Informationen und FAQ von Tierschutz im Kiez e.V.: Inhalte werden gerade aufbereitet.",
                "Hier sammeln wir Antworten rund um Haltung, Adoption und Unterstützung.", body, crumb_parent=("Über uns", "ueber-uns/"))

    # Kontakt
    body = f"""
<div class="split top">
  <div class="prose">
    <h2>Nimm Kontakt zu uns auf</h2>
    <p>Du hast eine Frage an uns, interessierst dich für ein Tier von uns oder möchtest gern Teil unseres Teams werden? Gern kannst du uns auch schreiben, wenn du etwas wie Zweige, Futter und vieles mehr spenden möchtest.</p>
    <p>Du kannst uns unter der angegebenen E-Mail-Adresse erreichen. Wir freuen uns auf deine Nachricht :)</p>
    <h3>Informationen</h3>
    <p><strong>E-Mail</strong><br>{mail(show=False)}</p>
    <p><strong>Ehrenamt und Mithelfen</strong><br>Maria: <a href="tel:{PHONE_MARIA[1]}">{PHONE_MARIA[0]}</a> (WhatsApp möglich)</p>
    <p><strong>WhatsApp für Sachspenden und Tiere</strong><br><a href="https://wa.me/{WHATSAPP[1]}" rel="noopener" target="_blank">{WHATSAPP[0]}</a></p>
    <p><strong>Spendenkörbchen</strong><br>Rummelsburger Str. 61, 10315 Berlin</p>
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
    simple_page("kontakt/", "Kontakt", "Kontakt zu Tierschutz im Kiez e.V. in Berlin-Lichtenberg: E-Mail, Telefon, WhatsApp und Spendenkörbchen.",
                "Fragen, ein Tier im Blick oder Lust mitzumachen? Schreib uns.", body)


# ---------------------------------------------------------------- Inhalte aus WordPress
SLUG_MAP = {
    "fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel": "fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel/",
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

    # News-Beitrag
    known = {  # Dateiname im WordPress-Upload -> lokaler Bildname
        "neuigkeiten-berliner-tierschutz-im-kiez-.jpg": "news",
        "adoptierte-meerschweinchen-in-berlin-tierschutz-im-kiez-in-berlin.jpg": "meerschweinchen",
        "kaninchen-adoptieren-tierschutz-im-kiez-berliner-tierschutzverein.jpg": "kaninchen-paar",
        "tierschutz-im-kiez-vogel-sitzt-auf-ast-beim-fressen-scaled.jpg": "sittich-ast",
        "fundtier-kanarienvogel-in-berlin-12627-tierschutz-im-kiez-berlin.jpg": "kanarienvogel",
        "fundtier-halsbandsittich-in-berlin-10317-tierschutz-im-kiez-berlin.jpg": "halsbandsittich",
    }
    missing = []

    def img_map(src, alt):
        fn = os.path.basename(src.split("?")[0])
        if fn in known and fn != "neuigkeiten-berliner-tierschutz-im-kiez-.jpg":
            return img(known[fn], alt, sizes="(min-width:980px) 740px, 100vw")
        if fn.endswith(".jpg") or fn.endswith(".png"):
            if fn != "neuigkeiten-berliner-tierschutz-im-kiez-.jpg":
                missing.append(fn)
        return None

    html = clean_html(load_content("fundvogel.html"), link_map=link_map, img_map=img_map,
                      skip_text=("Neuigkeiten von Tierschutz im Kiez e.V.", "Gallerie", "Dein Tierschutz im Kiez"),
                      stop_at="Vergangene News", min_heading=2)
    body = f'<div class="prose">{html}<p class="btn-row"><a class="btn btn-primary" href="@@/kontakt/" data-mail="{MAIL}">Schreib uns</a>{a("", "Zur Startseite", "btn btn-ghost")}</p></div>'
    html_page = page_head("Neuigkeiten von Tierschutz im Kiez e.V.", "7. August 2022",
                          img('news', 'Nymphensittich in der Voliere', sizes='300px', loading='eager'),
                          a("", "Start") + " / Neuigkeiten")
    html_page += f'\n<section class="section"><div class="wrap">\n{body}\n</div></section>'
    slug = "fundvogel-futterbeschaffung-ehrenamtler-und-heizungen-fuer-unsere-voegel/"
    write(slug, layout(slug.strip("/"), "Fundvogel, Futterbeschaffung, Ehrenamtler und Heizungen für unsere Vögel",
                       "Neuigkeiten von Tierschutz im Kiez e.V.: neue Website, Glückskinder, Ehrenamt, Sachspenden und Fundvögel.", html_page))
    return missing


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
    missing = build_content_pages()
    build_404()
    print(f"{len(written)} Seiten geschrieben")
    if missing:
        print("Bilder im News-Beitrag ohne Datei im Export (weggelassen):", sorted(set(missing)))
