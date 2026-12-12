#!/usr/bin/env python3
"""Englische Version (en/) aus den deutschen Seiten erzeugen.

Regel (Fabian 2026-12-12): DE und EN haben immer denselben Inhalt; die Sprache ist nur UI.
Die deutschen Seiten sind die einzige Quelle. en/*.html nie von Hand bearbeiten, sondern:

    python3 tools/i18n/build_en.py            # en/ neu erzeugen (nach jeder Änderung an DE)
    python3 tools/i18n/build_en.py --check    # prüfen, ob en/ synchron ist (Exit 1 sonst)

Ändert sich ein deutscher Text, bricht das Skript mit «nicht gefunden» ab oder meldet
«Nicht übersetzt»: dann die Übersetzung unten anpassen bzw. ergänzen.
JS-Texte (bootsfinder.js, kontakt.js) haben ihre Übersetzung direkt im Skript (TX).
"""
import re, sys, os, json, html

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BASE = 'https://www.juniorensegelnzh.ch/'
PAGES = ['index', 'boats', 'clubs', 'faq', 'contact', 'subscription', 'danke', 'impressum', 'datenschutz']
NOINDEX = {'danke'}

def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(ROOT, p)) or '.', exist_ok=True)
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)

def rep(s, pairs, page, strict=True):
    for a, b in pairs:
        if a not in s:
            if strict: raise SystemExit(f'[{page}] nicht gefunden: {a[:90]!r}')
            continue
        s = s.replace(a, b)
    return s

def url(page, lang):
    p = '' if page == 'index' else page + '.html'
    return BASE + ('en/' if lang == 'en' else '') + p

def alternates(page):
    return ('\n    <link rel="alternate" hreflang="de-CH" href="%s">'
            '\n    <link rel="alternate" hreflang="en" href="%s">'
            '\n    <link rel="alternate" hreflang="x-default" href="%s">') % (url(page, 'de'), url(page, 'en'), url(page, 'de'))

def add_head(s, page, lang):
    if page in NOINDEX: return s
    m = re.search(r'    <link rel="canonical" href="[^"]*">', s)
    s = s[:m.end()] + alternates(page) + s[m.end():]
    alt = 'en_GB' if lang == 'de' else 'de_CH'
    s = re.sub(r'(<meta property="og:locale" content="[^"]*">)', r'\1\n    <meta property="og:locale:alternate" content="%s">' % alt, s)
    return s

def switcher(page, lang):
    if lang == 'de':
        return ('<li class="nav-item"><a class="nav-link nav-lang" href="en/%s.html" hreflang="en" lang="en" '
                'title="English version"><span aria-hidden="true">EN</span><span class="visually-hidden">English</span></a></li>') % page
    return ('<li class="nav-item"><a class="nav-link nav-lang" href="../%s.html" hreflang="de-CH" lang="de-CH" '
            'title="Deutsche Version"><span aria-hidden="true">DE</span><span class="visually-hidden">Deutsch</span></a></li>') % page

CTA = '                <li class="nav-item ms-lg-3"><a class="btn btn-accent btn-cta'

def add_switch(s, page, lang):
    if 'nav-lang' in s: raise SystemExit(f'[{page}] Umschalter existiert schon')
    i = s.index(CTA)
    return s[:i] + '                ' + switcher(page, lang) + '\n' + s[i:]

# ---------- gemeinsame Übersetzungen ----------
COMMON = [
    ('<html lang="de-CH">', '<html lang="en">'),
    ('aria-label="Navigation ein-/ausblenden"', 'aria-label="Toggle navigation"'),
    ('>Bootsklassen</a></li>', '>Boat classes</a></li>'),
    ('>Kontakt</a></li>', '>Contact</a></li>'),
    ('href="subscription.html">Jetzt anmelden</a>', 'href="subscription.html">Sign up now</a>'),
    ('<p>Ein gemeinsames Angebot von Segel-Club Enge, Zürcher Segel Club und Zürcher Yacht Club.</p>',
     '<p>A joint programme of Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club.</p>'),
    ('<li><a href="subscription.html">Anmeldung</a></li>', '<li><a href="subscription.html">Sign-up</a></li>'),
    ('<li><a href="faq.html">Fragen &amp; Antworten</a></li>', '<li><a href="faq.html">Questions &amp; answers</a></li>'),
    ('<p class="footer-title">Infos</p>', '<p class="footer-title">Info</p>'),
    ('<p class="footer-title">Rechtliches</p>', '<p class="footer-title">Legal</p>'),
    ('<li><a href="impressum.html">Impressum</a></li>', '<li><a href="impressum.html">Legal notice</a></li>'),
    ('<li><a href="datenschutz.html">Datenschutz</a></li>', '<li><a href="datenschutz.html">Privacy policy</a></li>'),
]
OPTIONAL = [  # Karussell/Modal-Elemente, nicht auf jeder Seite
    ('<meta property="og:locale" content="de_CH">', '<meta property="og:locale" content="en_GB">'),
    ('content="J/70 mit rotem Gennaker unter Segeln"', 'content="J/70 under sail with a red gennaker"'),
    ('<span class="visually-hidden">Zurück</span>', '<span class="visually-hidden">Previous</span>'),
    ('<span class="visually-hidden">Weiter</span>', '<span class="visually-hidden">Next</span>'),
    ('aria-label="Schliessen"', 'aria-label="Close"'),
    ('data-bs-dismiss="modal">Schliessen</button>', 'data-bs-dismiss="modal">Close</button>'),
    ('>Infos zur Klasse\n', '>About the class\n'),
    ('Infos zur Klasse', 'About the class'),
    ('>Zurück zur Übersicht</a>', '>Back to overview</a>'),
    ('>zur Klassenvereinigung</a>', '>Class association</a>'),
]

def meta(de_desc, en_desc, de_title, en_title, de_og=None, en_og=None):
    return [(f'content="{de_desc}"', f'content="{en_desc}"'),
            (f'<title>{de_title}</title>', f'<title>{en_title}</title>'),
            (f'content="{de_og or de_title}"', f'content="{en_og or en_title}"')]

T = {}

T['index'] = meta(
    'Segeln für Kinder und Jugendliche in Zürich: SCE, ZSC und ZYC bieten gemeinsam Training im Optimist, ILCA, 29er, J/70 und auf Yachten an.',
    'Sailing for children and young people in Zurich: SCE, ZSC and ZYC jointly offer training in the Optimist, ILCA, 29er, J/70 and on yachts.',
    'Kinder- und Jugendsegeln – Juniorensegeln Zürich', 'Youth sailing for children and teenagers – Juniorensegeln Zürich') + [
    ('"sport": "Segeln"', '"sport": "Sailing"'),
    ('"description": "Ein gemeinsames Angebot von Segel-Club Enge, Zürcher Segel Club und Zürcher Yacht Club: Segeltraining für Kinder und Jugendliche im Optimist, ILCA, 29er, J/70 und auf Yachten."',
     '"description": "A joint programme of Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club: sailing training for children and young people in the Optimist, ILCA, 29er, J/70 and on yachts."'),
    ('"@id": "https://www.juniorensegelnzh.ch/#website",\n      "url": "https://www.juniorensegelnzh.ch/",',
     '"@id": "https://www.juniorensegelnzh.ch/en/#website",\n      "url": "https://www.juniorensegelnzh.ch/en/",'),
    ('"inLanguage": "de-CH"', '"inLanguage": "en"'),
    ('<link rel="canonical" href="https://www.juniorensegelnzh.ch/">', '<link rel="canonical" href="https://www.juniorensegelnzh.ch/en/">'),
    ('<meta property="og:url" content="https://www.juniorensegelnzh.ch/">', '<meta property="og:url" content="https://www.juniorensegelnzh.ch/en/">'),
    ('<p class="eyebrow">Segeln für Kinder und Jugendliche in Zürich</p>', '<p class="eyebrow">Sailing for children and teenagers in Zurich</p>'),
    ('<h1>Wellen, Wind &amp; coole Leute!</h1>', '<h1>Waves, wind &amp; great people!</h1>'),
    ('<p class="hero-intro">Seit vielen Jahren bieten wir in Juniorensegeln Zürich ein Kinder- und Jugendsegelprogramm an. Jedes Jahr segeln bei uns über 120 Kinder und Jugendliche – von den ersten Schlägen in der Kindersegelschule bis zur Regatta.</p>',
     '<p class="hero-intro">For many years, Juniorensegeln Zürich has run a sailing programme for children and young people. Every year more than 120 children and teenagers sail with us, from their first tacks at the children\'s sailing school to racing.</p>'),
    ('<p class="lead">Bei uns ist auch der Kleinste ein Kapitän, auf dem grössten Sportplatz der Stadt.</p>',
     '<p class="lead">With us, even the smallest sailor is a skipper, on the biggest sports ground in town.</p>'),
    ('href="boats.html#bootsfinder">Bootsklasse finden</a>', 'href="boats.html#bootsfinder">Find your boat class</a>'),
    ('<h2 class="section-title">In vier Schritten aufs Wasser</h2>', '<h2 class="section-title">On the water in four steps</h2>'),
    ('<h3>Bootsklasse wählen</h3><p>Finde das passende Boot nach Alter und Erfahrung. <a href="boats.html">Zu den Bootsklassen</a></p>',
     '<h3>Choose a boat class</h3><p>Find the right boat for your age and experience. <a href="boats.html">See the boat classes</a></p>'),
    ('<h3>Club wählen</h3><p>SCE, ZSC oder ZYC: Du kannst bei allen drei mittrainieren. <a href="clubs.html">Zu den Clubs</a></p>',
     '<h3>Choose a club</h3><p>SCE, ZSC or ZYC: you can train with all three. <a href="clubs.html">See the clubs</a></p>'),
    ('<h3>Anmelden</h3><p>Formular ausfüllen, wir melden uns bei dir. <a href="subscription.html">Zur Anmeldung</a></p>',
     '<h3>Sign up</h3><p>Fill in the form and we will get back to you. <a href="subscription.html">Go to sign-up</a></p>'),
    ('<h3>Leinen los!</h3><p>Ab aufs Wasser mit erfahrenen Trainerinnen und Trainern.</p>',
     '<h3>Cast off!</h3><p>Out on the water with experienced coaches.</p>'),
    ('<h2 class="section-title">Unsere Bootsklassen</h2>', '<h2 class="section-title">Our boat classes</h2>'),
    ('<p class="section-lead">Vom ersten Schlag im Optimist bis zur Regatta im Team.</p>',
     '<p class="section-lead">From your first tack in an Optimist to racing as a team.</p>'),
    ('alt="Junioren im Optimist"', 'alt="Juniors sailing Optimists"'),
    ('<span class="class-card-meta">8–15 Jahre · 1 Person</span>', '<span class="class-card-meta">8–15 years · 1 person</span>'),
    ('<p>Der Einstieg: kleine, sichere Jolle für Kinder. Mit Kursen für Anfänger.</p>',
     '<p>The starting point: a small, safe dinghy for children. With courses for beginners.</p>'),
    ('alt="Juniorin im ILCA am Wind"', 'alt="Junior sailing an ILCA close-hauled"'),
    ('<span class="class-card-meta">ab 14 Jahren · 1 Person</span>', '<span class="class-card-meta">14 years and up · 1 person</span>'),
    ('<p>Die olympische Einhandjolle in drei Segelgrössen: ILCA 4, 6 und 7.</p>',
     '<p>The Olympic single-handed dinghy with three sail sizes: ILCA 4, 6 and 7.</p>'),
    ('alt="Zwei Junioren im 29er im Trapez"', 'alt="Two juniors on the trapeze in a 29er"'),
    ('<span class="class-card-meta">13–18 Jahre · 2 Personen</span>', '<span class="class-card-meta">13–18 years · 2 people</span>'),
    ('<p>Schnell, athletisch, modern: der Skiff mit Trapez und Gennaker.</p>',
     '<p>Fast, athletic, modern: the skiff with trapeze and gennaker.</p>'),
    ('alt="J/70 mit rotem Gennaker"', 'alt="J/70 with a red gennaker"'),
    ('<span class="class-card-meta">Club-Angebot · ab 14 Jahren · 3–4 Personen</span>', '<span class="class-card-meta">Club offer · 14 years and up · 3–4 people</span>'),
    ('<p>Kielboot fürs Team, auf dem auch die Swiss Sailing League segelt. Nicht Teil des gemeinsamen Programms: Jeder Club organisiert das Training selbst.</p>',
     '<p>A keelboat for teams, also sailed in the Swiss Sailing League. Not part of the joint programme: each club organises its own training.</p>'),
    ('alt="Yachten mit bunten Vorwindsegeln"', 'alt="Yachts with colourful spinnakers"'),
    ('<span class="class-card-meta">14–20 Jahre · 3–6 Personen</span>', '<span class="class-card-meta">14–20 years · 3–6 people</span>'),
    ('<p>Gemeinsam auf der Yacht: Teamwork, Manöver und Regatten.</p>', '<p>Together on a yacht: teamwork, manoeuvres and racing.</p>'),
    ('<h2 class="section-title">Drei Clubs, ein Angebot</h2>', '<h2 class="section-title">Three clubs, one programme</h2>'),
    ('''<p>Die drei Stadtzürcher Segelclubs SCE, ZSC und ZYC engagieren sich seit Jahrzehnten, um Kindern und Jugendlichen den Einstieg in den Segelsport zu ermöglichen.
                        Die Junioren können an allen Trainingsangeboten der drei Clubs teilnehmen. Dabei spielt es keine Rolle, in welchem Club sie Mitglied sind.</p>''',
     '''<p>For decades, the three Zurich city sailing clubs SCE, ZSC and ZYC have been helping children and young people get started in the sport of sailing.
                        Juniors can join every training programme of all three clubs, no matter which club they belong to.</p>'''),
    ('''<p>Die Ausbildung erfolgt mit bestens ausgebildeten Trainern, die mehrheitlich aus dem eigenen Nachwuchs stammen.
                        Entsprechend ihren Fähigkeiten werden die Junioren an den Segelsport herangeführt und auch an nationale wie internationale Regatten begleitet.</p>''',
     '''<p>Training is run by highly qualified coaches, most of whom came up through the clubs' own youth programmes.
                        Juniors are introduced to sailing according to their abilities and are also accompanied to national and international regattas.</p>'''),
    ('href="clubs.html">Clubs kennenlernen</a>', 'href="clubs.html">Meet the clubs</a>'),
    ('alt="Trainerin im Motorboot bespricht sich mit einer ILCA-Seglerin"', 'alt="Coach in a motorboat talking to an ILCA sailor"'),
    ('<h2>Bereit für die neue Saison?</h2>', '<h2>Ready for the new season?</h2>'),
    ('<p>Die Anmeldung ist für alle drei Clubs gleich.</p>', '<p>One sign-up for all three clubs.</p>'),
]

T['boats'] = meta(
    'Optimist, ILCA, 29er, J/70 und Yacht: Welche Bootsklasse passt zu Alter, Gewicht und Niveau? Übersicht der Junioren-Bootsklassen in Zürich.',
    'Optimist, ILCA, 29er, J/70 and yacht: which boat class suits your age, weight and level? Overview of the junior boat classes in Zurich.',
    'Bootsklassen – Juniorensegeln Zürich', 'Boat classes – Juniorensegeln Zürich') + [
    ('<h1>Bootsklassen</h1>', '<h1>Boat classes</h1>'),
    ('<p class="lead">Welches Boot passt zu dir? Vom Optimist für Einsteiger bis zur Yacht fürs Team.</p>',
     '<p class="lead">Which boat suits you? From the Optimist for beginners to the yacht for teams.</p>'),
    ('<h2 id="bf-h">Bootsklassenfinder</h2>', '<h2 id="bf-h">Boat class finder</h2>'),
    ('<h3>In wenigen Fragen zur passenden Klasse</h3>', '<h3>A few questions to find the right class</h3>'),
    ('aria-label="Deine Antworten"', 'aria-label="Your answers"'),
    ('<noscript><p>Der Bootsklassenfinder benötigt JavaScript. Die Übersicht unten zeigt alle Klassen nach Alter, Gewicht und Niveau.</p></noscript>',
     '<noscript><p>The boat class finder needs JavaScript. The overview below shows all classes by age, weight and level.</p></noscript>'),
    ('<h2>Welche Klasse passt?</h2>', '<h2>Which class suits you?</h2>'),
    ('<h3>Nach Alter / Gewicht und Niveau</h3>', '<h3>By age / weight and level</h3>'),
    ('Bootsklassen nach Alter/Gewicht und Niveau. Jedes Feld führt zur Beschreibung der Bootsklasse.',
     'Boat classes by age/weight and level. Each box links to the description of the boat class.'),
    ('aria-hidden="true">Niveau</div>', 'aria-hidden="true">Level</div>'),
    ('aria-hidden="true">Einsteiger</div>', 'aria-hidden="true">Beginner</div>'),
    ('aria-hidden="true">Fortge&shy;schrittene</div>', 'aria-hidden="true">Intermediate</div>'),
    ('aria-hidden="true">Wettkampf / Regatta</div>', 'aria-hidden="true">Competition / racing</div>'),
    ('aria-hidden="true">Alter / Gewicht</div>', 'aria-hidden="true">Age / weight</div>'),
    ('aria-hidden="true">14–20 Jahre / &gt; 50 kg</div>', 'aria-hidden="true">14–20 years / &gt; 50 kg</div>'),
    ('aria-hidden="true">14–18 Jahre / &gt; 50 kg</div>', 'aria-hidden="true">14–18 years / &gt; 50 kg</div>'),
    ('aria-hidden="true">8–14 Jahre / &lt; 50 kg</div>', 'aria-hidden="true">8–14 years / &lt; 50 kg</div>'),
    ('1 Person pro Boot – Einsteiger, 14–18 Jahre, über 50 kg', '1 person per boat – beginner, 14–18 years, over 50 kg'),
    ('3–6 Personen pro Boot – Einsteiger, 14–20 Jahre, über 50 kg', '3–6 people per boat – beginner, 14–20 years, over 50 kg'),
    ('1 Person pro Boot – Fortgeschrittene und Wettkampf/Regatta, 14–18 Jahre, über 50 kg', '1 person per boat – intermediate and competition/racing, 14–18 years, over 50 kg'),
    ('2 Personen pro Boot – Fortgeschrittene und Wettkampf/Regatta, 14–18 Jahre, über 50 kg', '2 people per boat – intermediate and competition/racing, 14–18 years, over 50 kg'),
    ('3–6 Personen pro Boot – Fortgeschrittene und Wettkampf/Regatta, 14–20 Jahre, über 50 kg', '3–6 people per boat – intermediate and competition/racing, 14–20 years, over 50 kg'),
    ('3–4 Personen pro Boot – Fortgeschrittene und Wettkampf/Regatta, 14–18 Jahre, über 50 kg', '3–4 people per boat – intermediate and competition/racing, 14–18 years, over 50 kg'),
    ('Optimist, Training – Einsteiger, 8–14 Jahre, unter 50 kg', 'Optimist, training – beginner, 8–14 years, under 50 kg'),
    ('Optimist, Kurs – Einsteiger, 8–14 Jahre, unter 50 kg', 'Optimist, course – beginner, 8–14 years, under 50 kg'),
    ('Optimist, Training – Fortgeschrittene und Wettkampf/Regatta, 8–14 Jahre, unter 50 kg', 'Optimist, training – intermediate and competition/racing, 8–14 years, under 50 kg'),
    ('<span class="bm-sub">(1 Person pro Boot)</span>', '<span class="bm-sub">(1 person per boat)</span>'),
    ('<span class="bm-sub">(2 Personen pro Boot)</span>', '<span class="bm-sub">(2 people per boat)</span>'),
    ('<span class="bm-sub">(3–6 Personen pro Boot)</span>', '<span class="bm-sub">(3–6 people per boat)</span>'),
    ('<span class="bm-sub">(3–4 Personen pro Boot)</span>', '<span class="bm-sub">(3–4 people per boat)</span>'),
    ('<span class="bm-sub">Kurs</span>', '<span class="bm-sub">Course</span>'),
    ('''Die Optimisten-Jolle (oft kurz Opti genannt) ist eine kleine und leichte Jolle für Kinder und Jugendliche bis etwa 15 Jahre.
                Das weltweit in hohen Stückzahlen verbreitete Segelboot führt nur ein Segel und dient neben Freizeitzwecken als Einstiegsklasse für den Regattasport.''',
     '''The Optimist dinghy (often just called "Opti") is a small, light dinghy for children and young people up to about 15 years of age.
                Sailed in huge numbers worldwide, the boat carries a single sail and, besides being sailed for fun, is the entry-level class for racing.'''),
    ('<th>Typ</th>', '<th>Type</th>'),
    ('<span id="optimist-typ">Jolle</span>', '<span id="optimist-typ">Dinghy</span>'),
    ('<span id="laser-typ">Jolle</span>', '<span id="laser-typ">Dinghy</span>'),
    ('<span id="j29-typ">Jolle</span>', '<span id="j29-typ">Dinghy (skiff)</span>'),
    ('<span id="j70-typ">Kielboot</span>', '<span id="j70-typ">Keelboat</span>'),
    ('<th>Segelfläche</th>', '<th>Sail area</th>'),
    ('<th>Länge</th>', '<th>Length</th>'),
    ('<th>Bootsgewicht</th>', '<th>Boat weight</th>'),
    ('<th>Alter</th>', '<th>Age</th>'),
    ('<span id="optimist-alter">8 bis 15</span>', '<span id="optimist-alter">8 to 15</span>'),
    ('<span id="laser-alter">ab 14</span>', '<span id="laser-alter">14 and up</span>'),
    ('<span id="j29-alter">von 13 bis 18 </span>', '<span id="j29-alter">13 to 18</span>'),
    ('<span id="j70-alter">ab 14</span>', '<span id="j70-alter">14 and up</span>'),
    ('<span id="yacht-alter">von 14 bis 20 </span>', '<span id="yacht-alter">14 to 20</span>'),
    ('<span id="yacht-crew">3 bis 6</span>', '<span id="yacht-crew">3 to 6</span>'),
    ('''                            Trainings (Anfänger bis Regatta)''', '''                            Training (beginners to racing)'''),
    ('''                            Kindersegelschule (Anfänger)''', '''                            Children's sailing school (beginners)'''),
    ('''                            Trainings
''', '''                            Training
'''),
    ('''                            Schulsportkurs
''', '''                            School sports course
'''),
    ('''                            Trainings bei den Clubs''', '''                            Training at the clubs'''),
    ('''Der Optimist ist die Seifenkiste der Segler. Das 2.3m lange Böötchen erfreut sich einer weltweiten Beliebtheit und wird auf der ganzen Welt regattamässig gesegelt.
                            Das Boot ist aufgrund seiner Formstabilität bestens für Anfänger geeignet, bietet dank verschiedener Trimmmöglichkeiten auch alles, was es braucht um Regattasport betreiben zu können.''',
     '''The Optimist is the soapbox car of sailing. The 2.3 m little boat is popular all over the world and is raced everywhere.
                            Thanks to its high initial stability it is ideal for beginners, and its many trim options give it everything needed for serious racing.'''),
    ('aria-label="Bild ', 'aria-label="Image '),
    ('alt="Junioren im Optimist bei viel Wind und Wellen"', 'alt="Juniors in Optimists in strong wind and waves"'),
    ('alt="Optimist-Feld vor einer hohen Felswand"', 'alt="Optimist fleet in front of a high rock face"'),
    ('alt="Grosses Optimist-Regattafeld"', 'alt="Large Optimist racing fleet"'),
    ('alt="Kind im Optimist mit Schwimmweste beim Segeln"', 'alt="Child sailing an Optimist, wearing a personal flotation device"'),
    ('alt="Optimist-Feld auf dem Zürichsee an der Bahnmarke"', 'alt="Optimist fleet at a mark on Lake Zurich"'),
    ('alt="Optimisten-Training auf dem Zürichsee im Abendlicht"', 'alt="Optimist training on Lake Zurich in the evening light"'),
    ('alt="Optimist unterwegs auf türkisem Wasser vor Felswänden"', 'alt="Optimist sailing on turquoise water in front of rock faces"'),
    ('alt="Mehrere Optimisten unterwegs auf dem Zürichsee"', 'alt="Several Optimists sailing on Lake Zurich"'),
    ('''Der ILCA (Laser) ist mit weltweit über 222'000 verkauften Booten die meistverbreitete Jolle.
                Durch die strikte Einheitsklasse ist die Leistung der Seglerin oder des Seglers entscheidend.
                Der ILCA (Laser) existiert in drei Klassen, die sich nur in der Segelgrösse unterscheiden und nur das Mastunterteil und Segel gewechselt werden muss.''',
     '''With more than 222,000 boats sold worldwide, the ILCA (Laser) is the most widespread dinghy.
                As a strict one-design class, it is the sailor's performance that makes the difference.
                The ILCA (Laser) comes in three rigs that differ only in sail size; only the lower mast section and the sail need to be changed.'''),
    ('<span id="laser-flaeche">4.7 / 5.7 / 7.06 m<sup>2</sup></span>', '<span id="laser-flaeche">4.7 / 5.7 / 7.06 m<sup>2</sup></span>'),
    ('''Der ILCA (früher Laser) ist 4.23 m lang und eine strikte Einheitsklasse.
                            Dadurch ist die Leistung der Seglerin oder des Seglers entscheidend für den Erfolg.
                            Der ILCA existiert in drei Klassen, die sich nur in der Segelgrösse unterscheiden und nur das Mastunterteil und Segel gewechselt werden muss.
                            Leichte, junge Segler/innen starten nach dem Opti auf dem ILCA 4 (4.7 m<sup>2</sup>). Der ILCA 6 (5.7 m<sup>2</sup>, früher Radial) ist für jugendliche Segler/innen das Juniorenboot.
                            Die Frauen bleiben auf dem ILCA 6, die Männer wechseln später auf den ILCA 7 (7.06 m<sup>2</sup>, früher Standard).
                            Der ILCA 7 ist seit 1996 für die Männer olympisch, der ILCA 6 seit 2008 für die Frauen.''',
     '''The ILCA (formerly Laser) is 4.23 m long and a strict one-design class.
                            This means the sailor's performance decides success.
                            The ILCA comes in three rigs that differ only in sail size; only the lower mast section and the sail need to be changed.
                            Light, young sailors move up from the Opti to the ILCA 4 (4.7 m<sup>2</sup>). The ILCA 6 (5.7 m<sup>2</sup>, formerly Radial) is the junior boat for teenage sailors.
                            Women stay in the ILCA 6, while men later move on to the ILCA 7 (7.06 m<sup>2</sup>, formerly Standard).
                            The ILCA 7 has been an Olympic class for men since 1996, the ILCA 6 for women since 2008.'''),
    ('alt="Juniorin im ILCA am Wind auf dem Zürichsee"', 'alt="Junior sailing an ILCA close-hauled on Lake Zurich"'),
    ('alt="Trainerin im Motorboot bespricht sich mit einer ILCA-Seglerin"', 'alt="Coach in a motorboat talking to an ILCA sailor"'),
    ('alt="Junior im ILCA beim Ausreiten, daneben ein zweites Boot"', 'alt="Junior hiking out in an ILCA, with a second boat alongside"'),
    ('alt="ILCA-Seglerinnen und -Segler hinter dem Trainerboot vor steilen Bergflanken"', 'alt="ILCA sailors behind the coach boat in front of steep mountainsides"'),
    ('alt="ILCA-Gruppe, vom Trainerboot aus gesehen"', 'alt="ILCA group seen from the coach boat"'),
    ('alt="Mehrere ILCA an einer Bahnmarke"', 'alt="Several ILCAs at a mark"'),
    ('''Der 29er ist ein schnelles, athletisches und sehr modernes Juniorenboot. Das Segeln auf dem 29er macht Riesenspass!''',
     '''The 29er is a fast, athletic and very modern junior boat. Sailing a 29er is huge fun!'''),
    ('<span id="j29-flaeche">13 m<sup>2</sup> + 17m<sup>2</sup> (Gennaker)</span>', '<span id="j29-flaeche">13 m<sup>2</sup> + 17 m<sup>2</sup> (gennaker)</span>'),
    ('''Das 29er-Training findet mittwochs ab 17 Uhr im ZYC statt.
                            Trainiert werden alle Elemente für eine erfolgreiche Regatta (Bootshandling, Taktik, Strategie, Fitness). Zielpublikum für den 29er sind Jugendliche, welche bereits Regattaerfahrung auf Jollen nachweisen können und gerne ein schnelles und herausforderndes Boot segeln möchten.''',
     '''29er training takes place on Wednesdays from 5 pm at the ZYC.
                            Training covers everything needed for a successful regatta (boat handling, tactics, strategy, fitness). The 29er is aimed at young people who already have racing experience in dinghies and want to sail a fast and challenging boat.'''),
    ('alt="Zwei Junioren im 29er im Trapez bei schneller Fahrt"', 'alt="Two juniors on the trapeze in a 29er at high speed"'),
    ('alt="Mehrere 29er unter Gennaker"', 'alt="Several 29ers under gennaker"'),
    ('alt="29er-Crew im Trapez am Wind"', 'alt="29er crew on the trapeze, sailing close-hauled"'),
    ('alt="29er mit gelbem Gennaker, Crew im Trapez"', 'alt="29er with a yellow gennaker, crew on the trapeze"'),
    ('alt="Theorie-Besprechung der 29er-Junioren am Flipchart"', 'alt="29er juniors in a theory session at the flipchart"'),
    ('<p class="club-offer-note"><strong>Zusatzangebot einzelner Clubs:</strong> Die J/70 gehört nicht zum gemeinsamen Jahresprogramm. Jeder Club organisiert das Training anders, eine Anmeldung über diese Website gibt es nicht. Frag direkt beim Club nach.</p>',
     '<p class="club-offer-note"><strong>Additional offer from individual clubs:</strong> The J/70 is not part of the joint annual programme. Each club organises its training differently, and there is no sign-up via this website. Ask the club directly.</p>'),
    ('''Die J/70 ist ein sportliches Kielboot mit Gennaker für eine Crew von drei bis vier Personen.
                Sie ist das Einheitsboot der Swiss Sailing League und eignet sich ideal, um als Team Regatten zu segeln.''',
     '''The J/70 is a sporty keelboat with a gennaker for a crew of three to four.
                It is the one-design boat of the Swiss Sailing League and ideal for racing as a team.'''),
    ('<span id="j70-flaeche">ca. 26 m<sup>2</sup> + ca. 45 m<sup>2</sup> (Gennaker)</span>', '<span id="j70-flaeche">approx. 26 m<sup>2</sup> + approx. 45 m<sup>2</sup> (gennaker)</span>'),
    ('<span id="j70-gewicht">ca. 800 kg</span>', '<span id="j70-gewicht">approx. 800 kg</span>'),
    ('''J/70-Training kann jeder der drei Clubs anbieten. Ob, wann und wo trainiert wird, erfährst du direkt beim Club.
                            Trainiert werden Bootshandling, Manöver im Team, Taktik und Strategie. Zielpublikum sind Jugendliche mit Jollen- oder Regattaerfahrung,
                            die gemeinsam als Crew segeln und an Team-Regatten wie der Swiss Sailing League teilnehmen möchten.''',
     '''Any of the three clubs can offer J/70 training. Ask the club directly whether, when and where training takes place.
                            Training covers boat handling, team manoeuvres, tactics and strategy. It is aimed at young people with dinghy or racing experience
                            who want to sail together as a crew and take part in team regattas such as the Swiss Sailing League.'''),
    ('>zur Swiss Sailing League</a>', '>Swiss Sailing League</a>'),
    ('alt="J/70 mit rotem Gennaker vor dunklen Wolken auf dem Zürichsee"', 'alt="J/70 with a red gennaker under dark clouds on Lake Zurich"'),
    ('alt="Junioren-Crew auf der J/70 unter Gennaker"', 'alt="Junior crew on the J/70 under gennaker"'),
    ('alt="J/70 unter Gennaker vor dem Ufer des Zürichsees"', 'alt="J/70 under gennaker off the shore of Lake Zurich"'),
    ('''Unsere Yachtgruppe verwendet sportliche Boote von etwa acht Metern Länge.
                Im Moment sind es Boote der Klasse mOcean, zusätzlich kann auch die J/70 eingesetzt werden.''',
     '''Our yacht group sails sporty boats about eight metres long.
                At the moment these are boats of the mOcean class; the J/70 can also be used.'''),
    ('<span id="yacht-flaeche">30 bis 40 m<sup>2</sup> und 50 bis 70 m<sup>2</sup> (Spi oder Gennaker)</span>',
     '<span id="yacht-flaeche">30 to 40 m<sup>2</sup> and 50 to 70 m<sup>2</sup> (spinnaker or gennaker)</span>'),
    ('<span id="yacht-laenge">ca. 8 m</span>', '<span id="yacht-laenge">approx. 8 m</span>'),
    ('''Das Yacht-Training findet mittwochs ab 17 Uhr im ZYC statt. In der Anfängergruppe wird das Basiswissen des Segelns vermittelt, mit dem Ziel die D-Schein-Prüfung erfolgreich zu absolvieren. Mit dem D-Schein darf man sämtliche Segelboote auf Schweizer Seen führen.
                            In der Gruppe der Fortgeschrittenen wird das Regattasegeln auf Yachten vertieft. Das Ziel ist es ein Team zu formen, welches fähig ist, an Yachtregatten teilzunehmen. Zielpublikum sind Jugendliche ab 14 Jahren.''',
     '''Yacht training takes place on Wednesdays from 5 pm at the ZYC. The beginners' group teaches the basics of sailing, with the aim of passing the D licence exam (the Swiss sailing licence). The D licence allows you to skipper any sailing boat on Swiss lakes.
                            The intermediate group focuses on racing yachts. The aim is to build a team that can compete in yacht regattas. The group is aimed at young people aged 14 and over.'''),
    ('Neben den Yachten kann im Yacht-Training auch die J/70 eingesetzt werden. Am Programm ändert das nichts: Im Mittelpunkt stehen weiterhin der Einstieg ins Teamsegeln, die D-Schein-Prüfung und Yachtregatten.',
     'Besides the yachts, the J/70 can also be used in yacht training. This does not change the programme: the focus remains on getting started in team sailing, the D licence exam and yacht regattas.'),
    ('Auch im Yacht-Training kann die J/70 eingesetzt werden. Die beiden Angebote ergänzen sich: Das Yacht-Training ist der Einstieg ins Segeln im Team, das J/70-Training baut darauf auf und bereitet gezielt auf Team-Regatten vor.',
     'The J/70 can also be used in yacht training. The two programmes complement each other: yacht training is the way into team sailing, and J/70 training builds on it and prepares you specifically for team regattas.'),
    ('alt="Yachten am Start, im Vordergrund eine orange Flagge"', 'alt="Yachts at the start, an orange flag in the foreground"'),
    ('alt="Yachten mit bunten Vorwindsegeln auf dem See"', 'alt="Yachts with colourful spinnakers on the lake"'),
    ('alt="Yachten beim Runden einer Bahnmarke"', 'alt="Yachts rounding a mark"'),
    ('alt="Junioren-Crew bei der Arbeit an Deck der Yacht"', 'alt="Junior crew at work on the deck of the yacht"'),
]

T['clubs'] = meta(
    'Segel-Club Enge, Zürcher Segel Club und Zürcher Yacht Club: die drei Stadtzürcher Clubs mit Junioren-Training, mit Karte.',
    'Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club: the three Zurich city clubs with junior training, with a map.',
    'Clubs SCE, ZSC und ZYC – Juniorensegeln Zürich', 'Clubs SCE, ZSC and ZYC – Juniorensegeln Zürich') + [
    ('"name": "Clubs mit Junioren-Training in der Stadt Zürich"', '"name": "Clubs with junior training in the city of Zurich"'),
    ('<p class="lead">Drei Stadtzürcher Clubs, ein gemeinsames Junioren-Angebot.</p>', '<p class="lead">Three Zurich city clubs, one joint junior programme.</p>'),
    ('''            Die Junioren können an allen Trainingsangeboten der drei Clubs teilnehmen. Dabei spielt es keine Rolle
            in welchem der drei Clubs sie Mitglied sind.''',
     '''            Juniors can join every training programme of all three clubs, no matter which
            of the three clubs they belong to.'''),
    ('<span class="club-label">Junioren-Training:</span>', '<span class="club-label">Junior training:</span>'),
    ('>Kontakt aufnehmen</a>', '>Get in touch</a>'),
]

T['faq'] = meta(
    'Häufige Fragen zum Junioren-Segeltraining in Zürich: Alter, Kosten, Ausrüstung, Anmeldung und J+S.',
    'Frequently asked questions about junior sailing training in Zurich: age, costs, equipment, sign-up and J+S.',
    'Fragen &amp; Antworten – Juniorensegeln Zürich', 'Questions &amp; answers – Juniorensegeln Zürich') + [
    ('<h1>Fragen &amp; Antworten</h1>', '<h1>Questions &amp; answers</h1>'),
    ('<p class="lead">Das Wichtigste für Kinder, Jugendliche und Eltern auf einen Blick.</p>', '<p class="lead">The key facts for children, teenagers and parents at a glance.</p>'),
    ('>Ab welchem Alter kann mein Kind mitmachen?<', '>From what age can my child take part?<'),
    ('>Der Einstieg ist ab etwa 8 Jahren im Optimist möglich. Welche Bootsklasse zu welchem Alter passt, zeigt die <a href="boats.html">Übersicht der Bootsklassen</a>.<',
     '>Children can start from about 8 years of age in the Optimist. The <a href="boats.html">boat class overview</a> shows which class suits which age.<'),
    ('>Muss mein Kind schwimmen können?<', '>Does my child need to be able to swim?<'),
    ('>Ja. Für neue Seglerinnen und Segler ist ein Schwimmnachweis im Hallenbad obligatorisch. Beim Training tragen alle Junioren eine Rettungsweste nach den gesetzlichen Vorschriften.<',
     '>Yes. New sailors must pass a swimming test at an indoor pool. During training, all juniors wear a personal flotation device that meets the legal requirements.<'),
    ('>Was kostet das Training?<', '>How much does training cost?<'),
    ('>Pro Saison kostet die Mitgliedschaft CHF 100.– und der Trainingsbeitrag CHF 150.–. Dazu kommt eine Bootsmiete, die je nach Bootsklasse unterschiedlich ist.<',
     '>Per season, membership costs CHF 100 and the training fee CHF 150. On top of that there is a boat rental fee, which varies by boat class.<'),
    ('>Muss mein Kind Clubmitglied sein?<', '>Does my child have to be a club member?<'),
    ('>Die Junioren können an allen Trainingsangeboten der drei Clubs teilnehmen, egal in welchem Club sie Mitglied sind. Eine Mitgliedschaft in einem der drei Clubs ist Pflicht. Sie verlängert sich jedes Jahr automatisch; für die Trainings muss man sich hingegen jedes Jahr neu anmelden.<',
     '>Juniors can join every training programme of all three clubs, no matter which club they belong to. Membership of one of the three clubs is required. It renews automatically every year, whereas training has to be signed up for again each year.<'),
    ('>Brauche ich ein eigenes Boot?<', '>Do I need my own boat?<'),
    ('>Für den Einstieg brauchst du kein eigenes Boot. Wir stellen in allen Klassen Boote zur Miete zur Verfügung und möchten, dass du unser Bootsmaterial nutzt. In einigen Klassen kann es vorteilhaft resp. notwendig sein, auf hohem Regatta-Niveau ein eigenes Boot zu kaufen.<',
     '>You do not need your own boat to get started. We provide boats for rent in all classes and would like you to use our boats and equipment. In some classes it can be an advantage or even necessary to buy your own boat for high-level racing.<'),
    ('>Gibt es ein Schnuppertraining?<', '>Is there a trial session?<'),
    ('>Wer zuerst reinschnuppern möchte: Die <a href="https://www.kindersegelschule.ch">Kindersegelschule Zürichsee</a> bietet Optimist-Kurse für 8- bis 14-Jährige an, und der ZSC führt Schulsportkurse durch (Anmeldung über das Schulsportamt der Stadt Zürich). Fragen beantworten wir gerne über das <a href="contact.html">Kontaktformular</a>.<',
     '>If you would like to try it out first: the <a href="https://www.kindersegelschule.ch">Kindersegelschule Zürichsee</a> (children\'s sailing school) offers Optimist courses for 8 to 14-year-olds, and the ZSC runs school sports courses (sign-up via the City of Zurich school sports office). We are happy to answer questions via the <a href="contact.html">contact form</a>.<'),
    ('>Wann und wo finden die Trainings statt?<', '>When and where does training take place?<'),
    ('>Die Saison dauert von März/April bis Oktober, trainiert wird an Schultagen. Die Adressen stehen auf der <a href="clubs.html">Clubs-Seite</a>.',
     '>The season runs from March/April to October, with training on school days. The addresses are on the <a href="clubs.html">clubs page</a>.'),
    ('(SCE): mittwochs 16:30–19:30 Uhr, für Fortgeschrittene zusätzlich montags', '(SCE): Wednesdays 4:30–7:30 pm, plus Mondays for intermediate sailors'),
    ('(ZSC): je nach Gruppe Mo, Mi, Fr ab 17 Uhr oder Sa am Vormittag', '(ZSC): depending on the group, Mon, Wed, Fri from 5 pm or Saturday mornings'),
    ('<strong>29er und Yacht</strong> (ZYC): mittwochs am Abend', '<strong>29er and yacht</strong> (ZYC): Wednesday evenings'),
    ('>Bis wann muss ich mich anmelden?<', '>When is the sign-up deadline?<'),
    ('>Die Anmeldung startet jeweils im November über das <a href="subscription.html">Anmeldeformular</a>, Anmeldeschluss ist im Januar. Die genauen Daten stehen im Formular. Die Bestätigungen folgen im Februar vor der Segelsaison.<',
     '>Sign-up opens each November via the <a href="subscription.html">sign-up form</a> and closes in January. The exact dates are given in the form. Confirmations are sent in February, before the sailing season.<'),
    ('>Ich habe die Anmeldefrist verpasst. Was nun?<', '>I missed the sign-up deadline. What now?<'),
    ('>Melde dich bei der zuständigen Person deiner Bootsklasse, am einfachsten über das <a href="contact.html">Kontaktformular</a>, und vereinbare das weitere Vorgehen. Danach kannst du dich im <a href="subscription.html">Anmeldeformular</a> eintragen.<',
     '>Get in touch with the person in charge of your boat class, most easily via the <a href="contact.html">contact form</a>, and agree on the next steps. You can then enter your details in the <a href="subscription.html">sign-up form</a>.<'),
    ('>Ich bin kein Junior mehr. Was mache ich?<', '>I am no longer a junior. What can I do?<'),
    ('>Die Clubs haben auch Angebote für Erwachsene. Melde dich direkt beim Club deiner Wahl: <a href="https://www.segelclubenge.ch">Segel-Club Enge</a>, <a href="https://www.z-s-c.ch">Zürcher Segel Club</a> oder <a href="https://www.zyc.ch">Zürcher Yacht Club</a>.<',
     '>The clubs also have programmes for adults. Contact the club of your choice directly: <a href="https://www.segelclubenge.ch">Segel-Club Enge</a>, <a href="https://www.z-s-c.ch">Zürcher Segel Club</a> or <a href="https://www.zyc.ch">Zürcher Yacht Club</a>.<'),
    ('>Was ist J+S, und wozu braucht ihr die AHV-Nummer?<', '>What is J+S, and why do you need the AHV number?<'),
    ('>Die Trainings laufen über Jugend+Sport (J+S), das Sportförderprogramm des Bundes; die Trainerinnen und Trainer sind ausgebildete J+S-Leiter. Dafür müssen die Teilnehmenden mit ihrer AHV-Nummer in der Nationalen Datenbank Sport erfasst werden. Mehr dazu in der <a href="datenschutz.html">Datenschutzerklärung</a>.<',
     '>Training runs under Jugend+Sport (J+S), the Swiss federal sports promotion programme; the coaches are qualified J+S instructors. For this, participants must be registered in the National Sports Database with their AHV number (Swiss social security number). More in the <a href="datenschutz.html">privacy policy</a>.<'),
    ('>Wie ist mein Kind versichert?<', '>How is my child insured?<'),
    ('>Die Versicherung ist Sache der Teilnehmenden, auch für die gemieteten Boote. Schäden an gemieteten Booten lassen sich bei den meisten Haftpflichtversicherungen einschliessen; frag am besten bei deiner Versicherung nach.<',
     '>Insurance is the responsibility of the participants, including for rented boats. Most liability insurance policies can be extended to cover damage to rented boats; it is best to check with your insurer.<'),
    ('<p class="mt-4">Noch eine Frage? <a href="contact.html">Schreib uns</a>.</p>', '<p class="mt-4">Any other questions? <a href="contact.html">Write to us</a>.</p>'),
]

T['contact'] = meta(
    'Kontakt zu den Juniorenverantwortlichen von Segel-Club Enge, Zürcher Segel Club und Zürcher Yacht Club.',
    'Contact the junior coordinators of Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club.',
    'Kontakt – Juniorensegeln Zürich', 'Contact – Juniorensegeln Zürich') + [
    ('"contactType": "Allgemeine Anfragen"', '"contactType": "General enquiries"'),
    ('"contactType": "Junioren Segel-Club Enge (Optimist)"', '"contactType": "Juniors Segel-Club Enge (Optimist)"'),
    ('"contactType": "Junioren Zürcher Yacht Club (29er, Yacht)"', '"contactType": "Juniors Zürcher Yacht Club (29er, yacht)"'),
    ('"contactType": "Junioren Zürcher Segel Club (ILCA)"', '"contactType": "Juniors Zürcher Segel Club (ILCA)"'),
    ('<h1>Kontakt</h1>', '<h1>Contact</h1>'),
    ('<p class="lead">Fragen? Die Juniorenverantwortlichen der Clubs helfen gerne weiter.</p>', '<p class="lead">Questions? The clubs\' junior coordinators are happy to help.</p>'),
    ('<h2 class="section-title">Schreib uns</h2>', '<h2 class="section-title">Write to us</h2>'),
    ('<p class="text-muted">Wähle, worum es geht. Deine Nachricht geht direkt an die zuständige Person.</p>',
     '<p class="text-muted">Choose a topic. Your message goes straight to the person in charge. You are welcome to write in English.</p>'),
    ('Deine Nachricht konnte leider nicht gesendet werden. Bitte versuche es später nochmals oder schreib direkt an eine der Ansprechpersonen.',
     'Sorry, your message could not be sent. Please try again later or write directly to one of the contacts.'),
    ('<form id="kontaktformular" class="contact-form" method="post" data-endpoint="" novalidate>',
     '<form id="kontaktformular" class="contact-form" method="post" data-endpoint="" novalidate>\n                <input type="hidden" name="lang" value="en">'),
    ('<label for="thema" class="form-label">Worum geht es?</label>', '<label for="thema" class="form-label">What is it about?</label>'),
    ('<option value="" selected disabled>Bitte auswählen</option>', '<option value="" selected disabled>Please choose</option>'),
    ('<optgroup label="Bootsklasse">', '<optgroup label="Boat class">'),
    ('<optgroup label="Allgemein">', '<optgroup label="General">'),
    ('<option value="allgemein">Allgemeine Frage</option>', '<option value="allgemein">General question</option>'),
    ('<div class="invalid-feedback">Bitte wähle ein Thema.</div>', '<div class="invalid-feedback">Please choose a topic.</div>'),
    ('<label for="name" class="form-label">Dein Name</label>', '<label for="name" class="form-label">Your name</label>'),
    ('<div class="invalid-feedback">Bitte gib deinen Namen an.</div>', '<div class="invalid-feedback">Please enter your name.</div>'),
    ('<label for="alter" class="form-label">Alter des Kindes <span class="text-muted">(optional)</span></label>',
     '<label for="alter" class="form-label">Child\'s age <span class="text-muted">(optional)</span></label>'),
    ('<label for="email" class="form-label">Deine E-Mail-Adresse</label>', '<label for="email" class="form-label">Your email address</label>'),
    ('<div class="invalid-feedback">Bitte gib eine gültige E-Mail-Adresse an, damit wir antworten können.</div>',
     '<div class="invalid-feedback">Please enter a valid email address so that we can reply.</div>'),
    ('<label for="website">Website (bitte leer lassen)</label>', '<label for="website">Website (please leave empty)</label>'),
    ('<label for="nachricht" class="form-label">Nachricht</label>', '<label for="nachricht" class="form-label">Message</label>'),
    ('<div class="invalid-feedback">Bitte schreib eine Nachricht.</div>', '<div class="invalid-feedback">Please write a message.</div>'),
    ('id="senden">Nachricht senden</button>', 'id="senden">Send message</button>'),
    ('Deine Angaben werden nur für die Beantwortung verwendet. Mehr dazu in der <a href="datenschutz.html">Datenschutzerklärung</a>.',
     'Your details are only used to answer your message. More in the <a href="datenschutz.html">privacy policy</a>.'),
    ('<h2 class="section-title">Ansprechpersonen</h2>', '<h2 class="section-title">Contacts</h2>'),
    ('<p>29er, Yacht<br />', '<p>29er, yacht<br />'),
]

T['subscription'] = meta(
    'Anmeldung zum Junioren-Segeltraining der Stadtzürcher Segelclubs SCE, ZSC und ZYC: ein Formular für alle drei Clubs und alle Bootsklassen.',
    'Sign up for junior sailing training with the Zurich city sailing clubs SCE, ZSC and ZYC: one form for all three clubs and all boat classes.',
    'Anmeldung Segeltraining – Juniorensegeln Zürich', 'Sign up for sailing training – Juniorensegeln Zürich') + [
    ('<h1>Anmeldung</h1>', '<h1>Sign-up</h1>'),
    ('<p class="lead">Melde dich für die neue Saison an. Das dauert nur wenige Minuten.</p>',
     '<p class="lead">Sign up for the new season. It only takes a few minutes.</p>'),
    ('    <section id="top">\n',
     '    <section id="top">\n        <p class="alert alert-info">The sign-up form is in German. If you need help filling it in, please use the <a href="contact.html">contact form</a>, we are happy to help in English.</p>\n'),
    ('title="Anmeldeformular JSZH"', 'title="JSZH sign-up form (in German)"'),
]

T['danke'] = [
    ('content="Danke für deine Nachricht."', 'content="Thank you for your message."'),
    ('<title>Danke – Juniorensegeln Zürich</title>', '<title>Thank you – Juniorensegeln Zürich</title>'),
    ('<h1>Danke!</h1>', '<h1>Thank you!</h1>'),
    ('<p class="lead">Deine Nachricht ist unterwegs.</p>', '<p class="lead">Your message is on its way.</p>'),
    ('<p>Die zuständige Person meldet sich so bald wie möglich bei dir, normalerweise innert weniger Tage.</p>',
     '<p>The person in charge will get back to you as soon as possible, usually within a few days.</p>'),
    ('href="index.html">Zur Startseite</a>', 'href="index.html">Back to home</a>'),
    ('href="boats.html">Bootsklassen ansehen</a>', 'href="boats.html">See the boat classes</a>'),
]

LEGAL_NOTE = ('<p class="alert alert-info">This English version is provided for convenience only. '
              'In case of any discrepancy or question of interpretation, the <a href="../%s.html" hreflang="de-CH" lang="de-CH">German version</a> prevails.</p>')

T['impressum'] = meta(
    'Impressum von juniorensegelnzh.ch, dem gemeinsamen Junioren-Angebot von Segel-Club Enge, Zürcher Segel Club und Zürcher Yacht Club.',
    'Legal notice of juniorensegelnzh.ch, the joint junior programme of Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club.',
    'Impressum – Juniorensegeln Zürich', 'Legal notice – Juniorensegeln Zürich') + [
    ('<h1>Impressum</h1>', '<h1>Legal notice</h1>\n    ' + LEGAL_NOTE % 'impressum'),
    ('<h3>Betreiber der Website</h3>', '<h3>Website operator</h3>'),
    ('<p>Juniorensegeln Zürich, ein gemeinsames Angebot von Segel-Club Enge (SCE), Zürcher Segel Club (ZSC) und Zürcher Yacht Club (ZYC)<br />',
     '<p>Juniorensegeln Zürich, a joint programme of Segel-Club Enge (SCE), Zürcher Segel Club (ZSC) and Zürcher Yacht Club (ZYC)<br />'),
    ('        E-Mail: <a', '        Email: <a'),
    ('<h3>Haftung</h3>', '<h3>Liability</h3>'),
    ('''<p>Wir prüfen die Inhalte dieser Website sorgfältig, übernehmen aber keine Gewähr für ihre Richtigkeit, Vollständigkeit und Aktualität.
        Für die Inhalte verlinkter Websites sind ausschliesslich deren Betreiber verantwortlich.</p>''',
     '''<p>We check the content of this website carefully but accept no liability for its accuracy, completeness or timeliness.
        The operators of linked websites are solely responsible for their content.</p>'''),
    ('<h3>Bilder</h3>', '<h3>Images</h3>'),
    ('<p>Die Bilder auf dieser Website stammen von den beteiligten Clubs und ihren Mitgliedern. Sie dürfen nicht ohne Zustimmung verwendet werden.</p>',
     '<p>The images on this website come from the participating clubs and their members. They may not be used without permission.</p>'),
    ('<p>Siehe auch die <a href="datenschutz.html">Datenschutzerklärung</a>.</p>', '<p>See also the <a href="datenschutz.html">privacy policy</a>.</p>'),
]

T['datenschutz'] = meta(
    'Datenschutzerklärung von juniorensegelnzh.ch: Website, Karte, Anmeldung, Kontaktformular, Weitergabe und Ihre Rechte.',
    'Privacy policy of juniorensegelnzh.ch: website, map, sign-up, contact form, disclosure and your rights.',
    'Datenschutz – Juniorensegeln Zürich', 'Privacy policy – Juniorensegeln Zürich') + [
    ('<h1>Datenschutzerklärung</h1>', '<h1>Privacy policy</h1>\n    ' + LEGAL_NOTE % 'datenschutz'),
    ('<h3>1. Verantwortlich</h3>', '<h3>1. Controller</h3>'),
    ('''<p>Für die Bearbeitung von Personendaten auf dieser Website sind der Segel-Club Enge (SCE), der Zürcher Segel Club (ZSC) und der Zürcher Yacht Club (ZYC) gemeinsam verantwortlich.
        Kontakt: <a href="mailto:segeln@juniorensegelnzh.ch">segeln@juniorensegelnzh.ch</a>. Es gilt das Schweizer Datenschutzgesetz (DSG).</p>''',
     '''<p>Segel-Club Enge (SCE), Zürcher Segel Club (ZSC) and Zürcher Yacht Club (ZYC) are jointly responsible for the processing of personal data on this website.
        Contact: <a href="mailto:segeln@juniorensegelnzh.ch">segeln@juniorensegelnzh.ch</a>. The Swiss Federal Act on Data Protection (FADP) applies.</p>'''),
    ('<h3>2. Besuch der Website</h3>', '<h3>2. Visiting the website</h3>'),
    ('<p>Wir setzen keine Cookies und keine Analyse- oder Tracking-Dienste ein. Unser Hosting-Anbieter Netlify (USA) speichert beim Aufruf technisch notwendige Daten wie IP-Adresse, Datum und Uhrzeit sowie die aufgerufene Seite, um die Website auszuliefern und abzusichern.</p>',
     '<p>We do not use cookies or any analytics or tracking services. When you visit the website, our hosting provider Netlify (USA) stores technically necessary data such as your IP address, the date and time and the page requested, in order to deliver and secure the website.</p>'),
    ('<h3>3. Karte</h3>', '<h3>3. Map</h3>'),
    ('<p>Die Karte auf der Seite «Clubs» lädt Kartendaten von OpenStreetMap und die Software Leaflet von unpkg.com. Dabei wird Ihre IP-Adresse an diese Anbieter übermittelt.</p>',
     '<p>The map on the "Clubs" page loads map data from OpenStreetMap and the Leaflet software from unpkg.com. In doing so, your IP address is transmitted to these providers.</p>'),
    ('<h3>4. Anmeldung</h3>', '<h3>4. Sign-up</h3>'),
    ('''<p>Für die Anmeldung zum Training nutzen wir ein Formular des Anbieters Jotform (USA). Wir bearbeiten die Angaben zu Segler:in und Eltern bzw. Notfallkontakten, darunter Kontaktdaten, Geburtsdatum, Grund- und Gesundheitsangaben (Gewicht, Grösse, Allergien) sowie die AHV-Nummer.
        Wir verwenden diese Daten ausschliesslich, um das Training, die Clubmitgliedschaft und die Sicherheit auf dem Wasser zu organisieren.</p>''',
     '''<p>For signing up for training we use a form provided by Jotform (USA). We process information about the sailor and their parents or emergency contacts, including contact details, date of birth, basic and health information (weight, height, allergies) and the AHV number (Swiss social security number).
        We use this data exclusively to organise training, club membership and safety on the water.</p>'''),
    ('<h3>5. Kontaktformular</h3>', '<h3>5. Contact form</h3>'),
    ('''<p>Wenn Sie uns über das Kontaktformular schreiben, bearbeiten wir Ihren Namen, Ihre E-Mail-Adresse, das gewählte Thema, optional das Alter des Kindes und Ihre Nachricht, um Ihre Anfrage zu beantworten.
        Das Formular wird über das Webhosting des Segel-Club Enge beim Schweizer Anbieter Green.ch AG verarbeitet und per E-Mail an die zuständige Person der Clubs weitergeleitet. Die Nachricht wird auf dem Server nicht gespeichert.
        Zum Schutz vor Missbrauch speichern wir die IP-Adresse höchstens eine Stunde lang und nur in verschlüsselter (gehashter) Form.</p>''',
     '''<p>If you write to us using the contact form, we process your name, your email address, the topic chosen, optionally the child's age and your message in order to answer your enquiry.
        The form is processed via the web hosting of Segel-Club Enge at the Swiss provider Green.ch AG and forwarded by email to the person in charge at the clubs. The message is not stored on the server.
        To prevent abuse, we store the IP address for no more than one hour and only in encrypted (hashed) form.</p>'''),
    ('<h3>6. Weitergabe</h3>', '<h3>6. Disclosure</h3>'),
    ('''<p>Die Daten erhalten nur die Juniorenverantwortlichen und Trainer:innen der drei Clubs. Für die Kursdurchführung über Jugend+Sport erfassen wir Name, Geburtsdatum und AHV-Nummer in der Nationalen Datenbank Sport (NDS) des Bundesamts für Sport (BASPO). Dafür ist die AHV-Nummer zwingend.
        Mit Ihrer Einwilligung geben wir die nötigen Daten zudem an die REGA (REGA4you) weiter. Wir verkaufen keine Daten.</p>''',
     '''<p>Only the junior coordinators and coaches of the three clubs receive the data. To run courses under Jugend+Sport, we record name, date of birth and AHV number in the National Sports Database (NDS) of the Federal Office of Sport (FOSPO/BASPO). The AHV number is mandatory for this.
        With your consent, we also pass the necessary data on to REGA (REGA4you). We do not sell any data.</p>'''),
    ('<h3>7. Ausland</h3>', '<h3>7. Transfers abroad</h3>'),
    ('<p>Jotform und Netlify können Daten in den USA bearbeiten. Beide Anbieter sind unter dem Swiss-U.S. Data Privacy Framework zertifiziert (Stand Dezember 2026); darauf stützt sich die Datenübermittlung.</p>',
     '<p>Jotform and Netlify may process data in the USA. Both providers are certified under the Swiss-U.S. Data Privacy Framework (as of December 2026); the data transfer is based on this.</p>'),
    ('<h3>8. Aufbewahrung</h3>', '<h3>8. Retention</h3>'),
    ('<p>Die Anmeldedaten werden für jede Saison neu erhoben. Wir löschen sie spätestens 1 Jahr nach Ende der Saison. Die Daten in der NDS bewahrt das BASPO nach seinen eigenen Vorgaben auf.</p>',
     '<p>Sign-up data is collected anew for each season. We delete it no later than 1 year after the end of the season. FOSPO retains the data in the NDS in accordance with its own rules.</p>'),
    ('<h3>9. Ihre Rechte</h3>', '<h3>9. Your rights</h3>'),
    ('''<p>Sie können jederzeit Auskunft über Ihre Daten verlangen und deren Berichtigung oder Löschung fordern. Eine Einwilligung können Sie widerrufen. Schreiben Sie dazu an <a href="mailto:segeln@juniorensegelnzh.ch">segeln@juniorensegelnzh.ch</a>.
        Sie können sich ausserdem beim Eidgenössischen Datenschutz- und Öffentlichkeitsbeauftragten (EDÖB) beschweren.</p>''',
     '''<p>You may request information about your data at any time and ask for it to be corrected or deleted. You may withdraw your consent. To do so, write to <a href="mailto:segeln@juniorensegelnzh.ch">segeln@juniorensegelnzh.ch</a>.
        You may also lodge a complaint with the Federal Data Protection and Information Commissioner (FDPIC/EDÖB).</p>'''),
    ('<p class="text-muted">Stand: Dezember 2026</p>', '<p class="text-muted">Last updated: December 2026</p>'),
]

def fix_paths(s):
    s = re.sub(r'(src|href)="(assets|css|js|fonts)/', r'\1="../\2/', s)
    s = s.replace('href="favicon.ico"', 'href="../favicon.ico"').replace('href="site.webmanifest"', 'href="../site.webmanifest"')
    return s

def fix_urls(s, page):
    # canonical/og:url/JSON-LD-Seiten-URLs der eigenen Site auf /en/ umstellen (ausser Organisation/Logo/Bilder)
    lines = s.split('\n')
    for i, line in enumerate(lines):
        if 'rel="alternate"' in line: continue  # hreflang-Links sind in DE und EN identisch
        for p in PAGES:
            if p != 'index': line = line.replace(BASE + p + '.html', BASE + 'en/' + p + '.html')
        lines[i] = line
    return '\n'.join(lines)

def faq_jsonld(s):
    items = re.findall(r'aria-controls="faq-\d+">(.*?)</button>.*?<div class="accordion-body">(.*?)</div>\n            </div>', s, re.S)
    ents = []
    for q, a in items:
        a = re.sub(r'\s+', ' ', a).strip()
        a = re.sub(r'href="(?!https?:)([^"]+)"', lambda m: 'href="%sen/%s"' % (BASE, m.group(1)), a)
        ents.append({'@type': 'Question', 'name': html.unescape(q),
                     'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(a)}})
    assert len(ents) == 12, len(ents)
    data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'url': BASE + 'en/faq.html', 'inLanguage': 'en', 'mainEntity': ents}
    js = json.dumps(data, ensure_ascii=False, indent=2).replace('</', '<\\/')
    return re.sub(r'(<script type="application/ld\+json">\n).*?(\n    </script>)', lambda m: m.group(1) + js + m.group(2), s, count=1, flags=re.S)

# Kurse pro Bootsklasse als JSON-LD (boats.html, DE und EN aus derselben Liste). J/70 fehlt bewusst:
# Zusatzangebot einzelner Clubs, keine Anmeldung über diese Website. Altersangaben erst nach Klärung (Fabian).
CLUBS = {
    'SCE': ('Segel-Club Enge', 'https://www.segelclubenge.ch/junioren', 'Mythenquai 317', '8038'),
    'ZSC': ('Zürcher Segel Club', 'https://www.z-s-c.ch/youth', 'Bellerivestrasse 146', '8008'),
    'ZYC': ('Zürcher Yacht Club', 'https://www.zyc.ch/de/juga-nachwuchs/die-juga-idee', 'General-Guisan-Quai 17', '8002'),
}
COURSES = [  # (Anker, Club, Name DE, Name EN, Beschreibung DE, Beschreibung EN)
    ('optimist', 'SCE', 'Optimist-Training', 'Optimist training',
     'Regelmässiges Training im Opti, vom Einsteiger bis zur Regatta. Für Anfänger gibt es Kurse bei der Kindersegelschule Zürichsee.',
     "Regular Opti training, from beginner to racing. Beginners can take courses at the Kindersegelschule Zürichsee children's sailing school."),
    ('laser', 'ZSC', 'ILCA-Training', 'ILCA training',
     'Die olympische Einhandjolle ab 14 Jahren, in drei Segelgrössen (ILCA 4, 6 und 7), für Einsteiger bis Regatta.',
     'The Olympic single-handed dinghy from 14 years, in three sail sizes (ILCA 4, 6 and 7), for beginners to racing.'),
    ('29', 'ZYC', '29er-Training', '29er training',
     'Schneller Zweihand-Skiff mit Trapez und Gennaker für Fortgeschrittene.',
     'Fast double-handed skiff with trapeze and gennaker for intermediate sailors.'),
    ('yacht', 'ZYC', 'Yacht-Training', 'Yacht training',
     'Segeln im Team (3–6 Personen) auf sportlichen Yachten von etwa 8 m: Anfängergruppe mit Ziel D-Schein, Fortgeschrittene für Yachtregatten.',
     "Sailing as a team (3–6 people) on sporty yachts of about 8 m: beginners' group working towards the D licence, intermediate group for yacht racing."),
]

def courses_jsonld(s, lang):
    en = lang == 'en'
    page = BASE + ('en/' if en else '') + 'boats.html'
    items = []
    for i, (anchor, club, n_de, n_en, d_de, d_en) in enumerate(COURSES, 1):
        cname, curl, street, plz = CLUBS[club]
        org = {'@type': 'SportsOrganization', 'name': cname, 'url': curl}
        items.append({'@type': 'ListItem', 'position': i, 'item': {
            '@type': 'Course', 'name': n_en if en else n_de, 'description': d_en if en else d_de,
            'url': page + '#' + anchor, 'inLanguage': 'de-CH', 'provider': org,
            'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Onsite', 'location': {
                '@type': 'Place', 'name': cname, 'address': {'@type': 'PostalAddress', 'streetAddress': street,
                'postalCode': plz, 'addressLocality': 'Zürich', 'addressCountry': 'CH'}}}}})
    data = {'@context': 'https://schema.org', '@type': 'ItemList',
            'name': 'Junior sailing training in Zurich by boat class' if en else 'Junioren-Segeltraining in Zürich nach Bootsklasse',
            'itemListElement': items}
    block = ('    <script type="application/ld+json" id="ld-courses">\n%s\n    </script>\n'
             % json.dumps(data, ensure_ascii=False, indent=2).replace('</', '<\\/'))
    if 'id="ld-courses"' in s:
        return re.sub(r'    <script type="application/ld\+json" id="ld-courses">\n.*?\n    </script>\n', lambda m: block, s, count=1, flags=re.S)
    return s.replace('</head>', block + '</head>', 1)

def ensure_de(de, page):
    """DE-Seite idempotent mit hreflang und Sprachumschalter versehen."""
    if 'hreflang="en"' not in de: de = add_head(de, page, 'de')
    if 'nav-lang' not in de: de = add_switch(de, page, 'de')
    if page == 'boats': de = courses_jsonld(de, 'de')
    return de

GERMAN = re.compile(r"[äöüÄÖÜß]|\b(und|oder|der|die|das|mit|für|nicht|ist|sind|bei|wir|du|dein|deine|Jahre|Uhr|bitte|Boot|Segel\w*|Trainings|Anmeld\w*)\b")
ALLOW = re.compile(r"Zürcher (Segel|Yacht) Club|Segel-Club Enge|Juniorensegeln( <strong>)? Zürich|Kindersegelschule( Zürichsee)?|Mythenquai|Bellerivestrasse|General-Guisan-Quai|Zürich|EDÖB|Deutsch\w*|de-CH|juniorensegelnzh|Jugend\+Sport")

def leftovers(en, de):
    """Sichtbare Texte/Attribute in EN, die unverändert aus DE stammen und deutsch aussehen."""
    body = re.sub(r"<script.*?</script>|<!--.*?-->", "", en, flags=re.S)
    chunks = re.findall(r">([^<>]+)<", body) + re.findall(r'(?:alt|title|aria-label|content|label)="([^"]+)"', body)
    out = []
    for c in chunks:
        c2 = ALLOW.sub("", html.unescape(c)).strip()
        if c2 and GERMAN.search(c2) and c.strip() in de:
            out.append(c.strip()[:100])
    return out

def build(check=False):
    problems, changed = [], []
    for page in PAGES:
        de0 = rd(page + '.html')
        de = ensure_de(de0, page)
        en = de.replace(switcher(page, 'de'), switcher(page, 'en'))
        en = en.replace('<meta property="og:locale:alternate" content="en_GB">', '<meta property="og:locale:alternate" content="de_CH">')
        en = rep(en, COMMON, page)
        en = rep(en, OPTIONAL, page, strict=False)
        en = rep(en, T[page], page)
        en = fix_urls(en, page)
        if page == 'faq': en = faq_jsonld(en)
        if page == 'boats': en = courses_jsonld(en, 'en')
        en = fix_paths(en)
        problems += ['%s: %s' % (page, x) for x in leftovers(en, de)]
        target = 'en/' + page + '.html'
        old = rd(target) if os.path.exists(os.path.join(ROOT, target)) else ''
        if de != de0: changed.append(page + '.html')
        if en != old: changed.append(target)
        if not check:
            if de != de0: wr(page + '.html', de)
            if en != old: wr(target, en)
    if problems:
        print('Nicht übersetzt (bitte in tools/i18n/build_en.py ergänzen):')
        print('\n'.join('  ' + x for x in problems))
    if check:
        print('Nicht synchron: ' + ', '.join(changed) if changed else 'en/ ist synchron')
        sys.exit(1 if (changed or problems) else 0)
    print('aktualisiert: ' + (', '.join(changed) or 'nichts'))
    sys.exit(1 if problems else 0)

build(check='--check' in sys.argv)
