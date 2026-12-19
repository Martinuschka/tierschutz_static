"""Hilfsfunktionen: WordPress/Avada-Inhalt (aus wp-json) in sauberes HTML umwandeln."""
import re
from html import escape
from bs4 import BeautifulSoup, NavigableString, Tag

BLOCKS = ("h1", "h2", "h3", "h4", "h5", "p", "ul", "ol", "blockquote")


def _norm(t):
    return re.sub(r"\s+", " ", t).strip()


def _inline(el, link_map):
    """Inline-Inhalt eines Elements (Text, Links, Fett/Kursiv) als HTML."""
    out = []
    for c in el.children:
        if isinstance(c, NavigableString):
            out.append(escape(str(c), quote=False))
        elif isinstance(c, Tag):
            if c.name == "a" and c.get("href"):
                href = link_map(c["href"])
                ext = href.startswith("http")
                attrs = f' href="{escape(href)}"' + (' rel="noopener" target="_blank"' if ext else "")
                out.append(f"<a{attrs}>{_inline(c, link_map)}</a>")
            elif c.name in ("strong", "b"):
                out.append(f"<strong>{_inline(c, link_map)}</strong>")
            elif c.name in ("em", "i"):
                out.append(f"<em>{_inline(c, link_map)}</em>")
            elif c.name == "br":
                out.append("<br>")
            else:
                out.append(_inline(c, link_map))
    return "".join(out)


def clean_html(html, link_map=lambda h: h, img_map=lambda src, alt: None,
               skip_text=(), stop_at=None, start_after=None, min_heading=2):
    """Gibt bereinigtes HTML zurück.

    link_map  – schreibt Links um (absolute WP-URLs -> relative Pfade)
    img_map   – (src, alt) -> fertiges <img>-HTML oder None (Bild verwerfen)
    skip_text – Texte, die ausgelassen werden (Duplikate/Platzhalter)
    stop_at   – Überschrift, ab der abgeschnitten wird
    """
    s = BeautifulSoup(html, "html.parser")
    for t in s.find_all(["script", "style", "noscript"]):
        t.decompose()
    seen, out = set(), []
    started = start_after is None
    done = set()

    def inside_done(el):
        return any(id(p) in done for p in el.parents)

    for el in s.find_all(list(BLOCKS) + ["img"]):
        if inside_done(el):
            continue
        if el.name == "img":
            src = el.get("data-orig-src") or el.get("src") or ""
            h = img_map(src, el.get("alt", ""))
            if h and h not in seen:
                seen.add(h)
                out.append(h)
            continue
        text = _norm(el.get_text(" "))
        if not text:
            continue
        if stop_at and text.startswith(stop_at) and el.name.startswith("h"):
            break
        if not started:
            if text.startswith(start_after):
                started = True
            continue
        if any(text.startswith(x) for x in skip_text):
            continue
        key = (el.name if el.name.startswith("h") else "b", text)
        if key in seen:
            done.add(id(el))
            continue
        seen.add(key)
        done.add(id(el))
        if el.name.startswith("h"):
            lvl = max(int(el.name[1]), min_heading) if el.name != "h1" else min_heading
            out.append(f"<h{lvl}>{_inline(el, link_map)}</h{lvl}>")
        elif el.name in ("ul", "ol"):
            lis = []
            for li in el.find_all("li", recursive=False):
                lis.append(f"<li>{_inline(li, link_map)}</li>")
            out.append(f"<{el.name}>{''.join(lis)}</{el.name}>")
        elif el.name == "blockquote":
            out.append(f"<blockquote><p>{_inline(el, link_map)}</p></blockquote>")
        else:
            out.append(f"<p>{_inline(el, link_map)}</p>")
    return "\n".join(out)
