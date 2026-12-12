#!/usr/bin/env python3
"""llms-full.txt aus den deutschen Seiten erzeugen (Volltext für KI-Assistenten, siehe llmstxt.org).

Die deutschen HTML-Seiten sind die einzige Quelle; llms-full.txt nie von Hand bearbeiten, sondern:

    python3 tools/seo/build_llms_full.py            # neu erzeugen (nach jeder Inhaltsänderung)
    python3 tools/seo/build_llms_full.py --check    # prüfen, ob llms-full.txt aktuell ist (Exit 1 sonst)

Übernommen wird der sichtbare Seiteninhalt ohne Navigation, Fusszeile, Skripte und Bedienelemente.
Die Kurzfassung llms.txt bleibt von Hand gepflegt.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BASE = 'https://www.juniorensegelnzh.ch/'
PAGES = ['index', 'boats', 'clubs', 'faq', 'subscription', 'contact']
SKIP_TAGS = {'nav', 'footer', 'script', 'style', 'noscript', 'iframe', 'button', 'svg', 'form', 'head'}
SKIP_CLASS = re.compile(r'\b(carousel-control-\w+|carousel-indicators|visually-hidden|bf-stufe|bf-pfad|bm|d-none|alert-danger)\b')
BLOCK = {'p', 'div', 'section', 'article', 'header', 'li', 'ul', 'ol', 'dl', 'dt', 'dd', 'figure', 'figcaption',
         'h1', 'h2', 'h3', 'h4', 'h5', 'table', 'tr', 'br', 'address', 'blockquote'}
VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'}


class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in VOID:
            if tag == 'br' and not self.skip: self.out.append('\n')
            return
        if tag == 'button' and 'accordion-button' in (a.get('class') or ''):
            tag = 'h3'  # FAQ-Frage als Überschrift übernehmen
        hide = (tag in SKIP_TAGS or a.get('aria-hidden') == 'true' or 'hidden' in a
                or SKIP_CLASS.search(a.get('class') or ''))
        self.stack.append((tag, bool(hide)))
        if hide: self.skip += 1
        if self.skip: return
        if tag in BLOCK: self.out.append('\n')
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5'): self.out.append('#' * (int(tag[1]) + 1) + ' ')
        elif tag == 'li': self.out.append('- ')

    def handle_endtag(self, tag):
        if tag in VOID: return
        if tag == 'button' and self.stack and self.stack[-1][0] == 'h3': tag = 'h3'
        while self.stack:
            t, hide = self.stack.pop()
            if hide: self.skip -= 1
            if t == tag: break
        if not self.skip and tag in BLOCK: self.out.append('\n')

    def handle_data(self, data):
        if not self.skip: self.out.append(re.sub(r'\s+', ' ', data))

    def text(self):
        lines = [l.strip() for l in ''.join(self.out).replace('\xad', '').split('\n')]
        lines = [l for l in lines if l and l != '-' and not re.fullmatch(r'#+', l)]
        res = []
        for l in lines:
            if l.startswith('#') and res and res[-1] != '': res.append('')
            res.append(l)
            if l.startswith('#'): res.append('')
        return '\n'.join(res).strip()


def page_text(page):
    with open(os.path.join(ROOT, page + '.html'), encoding='utf-8') as f:
        src = f.read()
    title = re.search(r'<title>(.*?)</title>', src, re.S).group(1)
    body = src[src.index('<body'):] if '<body' in src else src
    p = Extract(); p.feed(body)
    url = BASE + ('' if page == 'index' else page + '.html')
    t = p.text()  # h1 → ##, h2 → ### usw. (eine Ebene unter dem Seitentitel)
    from html import unescape
    return '# %s\n\nQuelle: %s\n\n%s\n' % (unescape(title), url, t)


def build():
    head = ('# Juniorensegeln Zürich (JSZH) – Volltext der Website\n\n'
            '> Segeln für Kinder und Jugendliche in Zürich: ein gemeinsames Angebot von Segel-Club Enge (SCE), '
            'Zürcher Segel Club (ZSC) und Zürcher Yacht Club (ZYC). Diese Datei enthält den Text aller Hauptseiten von '
            '%s, automatisch aus den Seiten erzeugt. Kurzfassung: %sllms.txt. Englische Version der Website: %sen/\n') % (BASE, BASE, BASE)
    return head + '\n' + '\n\n'.join(page_text(p) for p in PAGES)


if __name__ == '__main__':
    target = os.path.join(ROOT, 'llms-full.txt')
    new = build()
    old = open(target, encoding='utf-8').read() if os.path.exists(target) else ''
    if '--check' in sys.argv:
        print('llms-full.txt ist aktuell' if new == old else 'llms-full.txt ist veraltet')
        sys.exit(0 if new == old else 1)
    if new != old:
        with open(target, 'w', encoding='utf-8') as f: f.write(new)
    print('llms-full.txt: %d Zeichen%s' % (len(new), '' if new != old else ' (unverändert)'))
