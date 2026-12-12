// Bootsklassenfinder (boats.html)
// Fragebaum: Erfahrung → Alter → Gewicht → Interesse → D-Schein (ab 14) → Empfehlung; bei 19+ direkt D-Schein → Yacht/J/70.
// Die Empfehlungen folgen der Bootsklassen-Matrix auf derselben Seite.
(function () {
    var root = document.getElementById('bootsfinder');
    if (!root) { return; }

    // Sprache: <html lang="en"> → englische Texte (Seite en/boats.html)
    var EN = (document.documentElement.lang || '').toLowerCase().indexOf('en') === 0;
    var TX = EN ? {
        'Kurs': 'Course', 'Training': 'Training', '1 Person pro Boot': '1 person per boat', '2 Personen pro Boot': '2 people per boat',
        'Anfängergruppe': "Beginners' group", 'Fortgeschrittene': 'Intermediate group', '3–4 Personen pro Boot': '3–4 people per boat',
        'Einstieg ins Segeln im Optimist-Kurs bzw. in der Kindersegelschule.': "Learn to sail in an Optimist course or at the children's sailing school.",
        'Regelmässiges Training im Opti, vom Einsteiger bis zur Regatta.': 'Regular Opti training, from beginner to racing.',
        'Die Einhand-Jolle ab 14 Jahren, für Einsteiger bis Regatta.': 'The single-handed dinghy from 14 years, for beginners to racing.',
        'Schneller Zweihand-Skiff mit Trapez und Gennaker für Fortgeschrittene.': 'Fast double-handed skiff with trapeze and gennaker for intermediate sailors.',
        'Segeln im Team (3–6 Personen), mit dem Ziel D-Schein-Prüfung.': 'Sailing as a team (3–6 people), working towards the D licence exam.',
        'Regattasegeln auf Yachten im Team (3–6 Personen).': 'Yacht racing as a team (3–6 people).',
        'Zusatzangebot einzelner Clubs, nicht im gemeinsamen Programm. Keine Anmeldung über diese Website: Frag direkt beim Club nach.': 'Additional offer from individual clubs, not part of the joint programme. No sign-up via this website: ask the club directly.',
        'Wie viel Segelerfahrung hast du?': 'How much sailing experience do you have?',
        'Keine oder wenig': 'None or little', 'Ich möchte segeln lernen': 'I want to learn to sail',
        'Fortgeschritten': 'Intermediate', 'Ich kann selbständig segeln': 'I can sail on my own',
        'Regatta': 'Racing', 'Ich segle schon Wettkämpfe': 'I already sail in races',
        'Wie alt bist du?': 'How old are you?', '8–12 Jahre': '8–12 years', '13 Jahre': '13 years', '14–18 Jahre': '14–18 years', '19+ Jahre': '19+ years',
        'Wie schwer bist du ungefähr?': 'Roughly how much do you weigh?', 'Unter 40 kg': 'Under 40 kg', '50 kg oder mehr': '50 kg or more',
        'Wie möchtest du segeln?': 'How would you like to sail?', 'Alleine': 'Single-handed', 'Zu zweit': 'Double-handed', 'Im Team': 'As a team',
        '3–6 Personen pro Boot': '3–6 people per boat',
        'Hast du den D-Schein?': 'Do you have the D licence?',
        'Der D-Schein (Segelausweis) kann ab 14 Jahren erworben werden und erlaubt das Führen von Segelbooten auf Schweizer Seen.':
            'The D licence (Swiss sailing licence) can be obtained from age 14 and allows you to skipper sailing boats on Swiss lakes.',
        'Ja': 'Yes', 'Nein': 'No',
        'Einsteiger': 'Beginner', '8–12 J.': '8–12 yrs', '13 J.': '13 yrs', '14–18 J.': '14–18 yrs', '19+ J.': '19+ yrs',
        'Ab 19 Jahren segelst du bei uns im Team auf der Yacht oder der J/70.': 'From 19, you sail with us as a team on a yacht or the J/70.',
        'D-Schein: ja': 'D licence: yes', 'D-Schein: nein': 'D licence: no',
        'Zu zweit segeln geht ab 13 Jahren im 29er, wenn du schon selbständig segeln kannst.': 'Double-handed sailing is possible from 13 in the 29er, if you can already sail on your own.',
        'Teamsegeln auf Yacht und J/70 ist ab 14 Jahren möglich. Im Opti lernst du die Grundlagen dafür.': 'Team sailing on yachts and the J/70 is possible from 14. In the Opti you learn the basics for it.',
        'Unter 50 kg kannst du bis etwa 15 Jahre auch noch Opti segeln.': 'Under 50 kg you can keep sailing the Opti until about 15.',
        'Der 29er ist für Fortgeschrittene. Mit etwas Erfahrung im ILCA oder auf der Yacht steigst du später gut um.': 'The 29er is for intermediate sailors. With some experience in the ILCA or on a yacht, you can switch later on.',
        'Für die J/70 ist Regatta-Erfahrung Voraussetzung.': 'Racing experience is required for the J/70.',
        'Den D-Schein kannst du in der Yacht-Anfängergruppe vorbereiten. Damit darfst du sämtliche Segelboote auf Schweizer Seen führen.': "You can prepare for the D licence in the yacht beginners' group. It allows you to skipper any sailing boat on Swiss lakes.",
        'Antwort ändern': 'Change answer', 'Empfehlung': 'Recommendation', 'Frage ': 'Question ', 'Zurück': 'Back',
        'Mehr zur Klasse →': 'More about the class →', 'Diese Klassen passen zu dir': 'These classes suit you',
        'Diese Klasse passt zu dir': 'This class suits you', 'Auch möglich': 'Also possible', 'Jetzt anmelden': 'Sign up now', 'Neu starten': 'Start again'
    } : {};
    function t(de) { return Object.prototype.hasOwnProperty.call(TX, de) ? TX[de] : de; }

    var KLASSEN = {
        optiKurs:  { name: 'Optimist', sub: t('Kurs'), href: '#optimist', text: t('Einstieg ins Segeln im Optimist-Kurs bzw. in der Kindersegelschule.') },
        opti:      { name: 'Optimist', sub: t('Training'), href: '#optimist', text: t('Regelmässiges Training im Opti, vom Einsteiger bis zur Regatta.') },
        ilca:      { name: 'ILCA', sub: t('1 Person pro Boot'), href: '#laser', text: t('Die Einhand-Jolle ab 14 Jahren, für Einsteiger bis Regatta.') },
        j29:       { name: '29er', sub: t('2 Personen pro Boot'), href: '#29', text: t('Schneller Zweihand-Skiff mit Trapez und Gennaker für Fortgeschrittene.') },
        yachtEin:  { name: 'Yacht', sub: t('Anfängergruppe'), href: '#yacht', text: t('Segeln im Team (3–6 Personen), mit dem Ziel D-Schein-Prüfung.') },
        yacht:     { name: 'Yacht', sub: t('Fortgeschrittene'), href: '#yacht', text: t('Regattasegeln auf Yachten im Team (3–6 Personen).') },
        j70:       { name: 'J/70', sub: t('3–4 Personen pro Boot'), href: '#j70', text: t('Zusatzangebot einzelner Clubs, nicht im gemeinsamen Programm. Keine Anmeldung über diese Website: Frag direkt beim Club nach.') }
    };

    var FRAGEN = {
        erfahrung: {
            titel: t('Wie viel Segelerfahrung hast du?'),
            optionen: [
                { wert: 'ein', label: t('Keine oder wenig'), hint: t('Ich möchte segeln lernen') },
                { wert: 'fort', label: t('Fortgeschritten'), hint: t('Ich kann selbständig segeln') },
                { wert: 'reg', label: t('Regatta'), hint: t('Ich segle schon Wettkämpfe') }
            ]
        },
        alter: {
            titel: t('Wie alt bist du?'),
            optionen: [
                { wert: 'u13', label: t('8–12 Jahre') },
                { wert: '13', label: t('13 Jahre') },
                { wert: '14', label: t('14–18 Jahre') },
                { wert: '19', label: t('19+ Jahre') }
            ]
        },
        gewicht: {
            titel: t('Wie schwer bist du ungefähr?'),
            optionen: [
                { wert: 'u40', label: t('Unter 40 kg') },
                { wert: 'leicht', label: t('40–49 kg') },
                { wert: 'schwer', label: t('50 kg oder mehr') }
            ]
        },
        interesse: {
            titel: t('Wie möchtest du segeln?'),
            optionen: [
                { wert: 'allein', label: t('Alleine'), hint: t('1 Person pro Boot') },
                { wert: 'zweit', label: t('Zu zweit'), hint: t('2 Personen pro Boot') },
                { wert: 'team', label: t('Im Team'), hint: t('3–6 Personen pro Boot') }
            ]
        },
        dschein: {
            titel: t('Hast du den D-Schein?'),
            info: t('Der D-Schein (Segelausweis) kann ab 14 Jahren erworben werden und erlaubt das Führen von Segelbooten auf Schweizer Seen.'),
            optionen: [
                { wert: 'ja', label: t('Ja') },
                { wert: 'nein', label: t('Nein') }
            ]
        }
    };

    var KURZ = {
        erfahrung: { ein: t('Einsteiger'), fort: t('Fortgeschritten'), reg: t('Regatta') },
        alter: { u13: t('8–12 J.'), '13': t('13 J.'), '14': t('14–18 J.'), '19': t('19+ J.') },
        gewicht: { u40: t('< 40 kg'), leicht: t('40–49 kg'), schwer: t('≥ 50 kg') },
        interesse: { allein: t('Alleine'), zweit: t('Zu zweit'), team: t('Im Team') },
        dschein: { ja: t('D-Schein: ja'), nein: t('D-Schein: nein') }
    };

    var antworten = {};
    var verlauf = [];

    var elPfad = root.querySelector('.bf-pfad');
    var elStufe = root.querySelector('.bf-stufe');

    function naechsteFrage() {
        if (!antworten.erfahrung) { return 'erfahrung'; }
        if (!antworten.alter) { return 'alter'; }
        // 19+: nur noch Yacht und J/70 (Fabian 2026-12-12), daher ohne Gewicht und Bootsart
        if (antworten.alter !== '19' && !antworten.gewicht) { return 'gewicht'; }
        if (antworten.alter !== '19' && !antworten.interesse) { return 'interesse'; }
        if ((antworten.alter === '14' || antworten.alter === '19') && !antworten.dschein) { return 'dschein'; }
        return null;
    }

    function empfehlung(a) {
        var haupt = [], alt = [], hinweise = [];
        var einsteiger = a.erfahrung === 'ein';
        var opti = einsteiger ? KLASSEN.optiKurs : KLASSEN.opti;

        if (a.alter === '19') {
            // 19+: Yacht und J/70; J/70 setzt Regatta-Erfahrung voraus
            var reg19 = a.erfahrung === 'reg';
            var yacht19 = (einsteiger || a.dschein === 'nein') ? KLASSEN.yachtEin : KLASSEN.yacht;
            if (reg19) { haupt.push(KLASSEN.j70, yacht19); } else { haupt.push(yacht19); alt.push(KLASSEN.j70); }
            hinweise.push(t('Ab 19 Jahren segelst du bei uns im Team auf der Yacht oder der J/70.'));
            if (!reg19) { hinweise.push(t('Für die J/70 ist Regatta-Erfahrung Voraussetzung.')); }
            if (a.dschein === 'nein') {
                hinweise.push(t('Den D-Schein kannst du in der Yacht-Anfängergruppe vorbereiten. Damit darfst du sämtliche Segelboote auf Schweizer Seen führen.'));
            }
            return { haupt: haupt, alt: alt, hinweise: hinweise };
        }

        if (a.alter !== '14') {
            // Unter 14: Optimist ist die Klasse. 29er ab 13 für Fortgeschrittene zu zweit.
            if (a.alter === '13' && a.interesse === 'zweit' && !einsteiger) {
                haupt.push(KLASSEN.j29);
                alt.push(opti);
            } else {
                haupt.push(opti);
                if (a.interesse === 'zweit') {
                    hinweise.push(t('Zu zweit segeln geht ab 13 Jahren im 29er, wenn du schon selbständig segeln kannst.'));
                } else if (a.interesse === 'team' && a.gewicht === 'u40') {
                    hinweise.push(t('Teamsegeln auf Yacht und J/70 ist ab 14 Jahren möglich. Im Opti lernst du die Grundlagen dafür.'));
                }
            }
            if (a.gewicht !== 'u40') {
                // Ab 40 kg: auch ILCA und Yacht-Anfänger anbieten (Wunsch Fabian 2026-12-11)
                [KLASSEN.ilca, KLASSEN.yachtEin].forEach(function (k) {
                    if (haupt.indexOf(k) < 0 && alt.indexOf(k) < 0) { alt.push(k); }
                });
            }
            return { haupt: haupt, alt: alt, hinweise: hinweise };
        }

        // 14–18 Jahre
        if (a.interesse === 'allein') {
            haupt.push(KLASSEN.ilca);
            if (a.gewicht !== 'schwer') { alt.push(opti); hinweise.push(t('Unter 50 kg kannst du bis etwa 15 Jahre auch noch Opti segeln.')); }
        } else if (a.interesse === 'zweit') {
            if (einsteiger) {
                haupt.push(KLASSEN.ilca);
                alt.push(KLASSEN.yachtEin);
                hinweise.push(t('Der 29er ist für Fortgeschrittene. Mit etwas Erfahrung im ILCA oder auf der Yacht steigst du später gut um.'));
            } else {
                haupt.push(KLASSEN.j29);
                alt.push(KLASSEN.ilca);
            }
        } else {
            // J/70 setzt Regatta-Erfahrung voraus (Fabian 2026-12-11)
            var regatta = a.erfahrung === 'reg';
            if (einsteiger || a.dschein === 'nein') {
                haupt.push(KLASSEN.yachtEin);
                if (regatta) { alt.push(KLASSEN.j70); }
            } else if (regatta) {
                haupt.push(KLASSEN.j70, KLASSEN.yacht);
            } else {
                haupt.push(KLASSEN.yacht);
            }
            if (!regatta) {
                hinweise.push(t('Für die J/70 ist Regatta-Erfahrung Voraussetzung.'));
            }
        }

        if (a.dschein === 'nein') {
            hinweise.push(t('Den D-Schein kannst du in der Yacht-Anfängergruppe vorbereiten. Damit darfst du sämtliche Segelboote auf Schweizer Seen führen.'));
        }
        return { haupt: haupt, alt: alt, hinweise: hinweise };
    }

    function el(tag, cls, text) {
        var e = document.createElement(tag);
        if (cls) { e.className = cls; }
        if (text) { e.textContent = text; }
        return e;
    }

    function renderPfad() {
        elPfad.innerHTML = '';
        verlauf.forEach(function (key, i) {
            var li = el('li', 'bf-knoten bf-knoten-fertig');
            var b = el('button', 'bf-knoten-btn', KURZ[key][antworten[key]]);
            b.type = 'button';
            b.title = t('Antwort ändern');
            b.addEventListener('click', function () { zurueckZu(i); });
            li.appendChild(b);
            elPfad.appendChild(li);
        });
        var offen = naechsteFrage();
        var li2 = el('li', 'bf-knoten');
        li2.appendChild(el('span', offen ? 'bf-knoten-aktiv' : 'bf-knoten-ziel', offen ? '?' : t('Empfehlung')));
        elPfad.appendChild(li2);
    }

    function zurueckZu(i) {
        verlauf.slice(i).forEach(function (k) { delete antworten[k]; });
        verlauf = verlauf.slice(0, i);
        render(true);
    }

    function renderFrage(key) {
        var f = FRAGEN[key];
        var box = el('div', 'bf-frage');
        var schritt = el('p', 'bf-schritt', t('Frage ') + (verlauf.length + 1));
        var h = el('h3', 'bf-titel', f.titel);
        h.tabIndex = -1;
        box.appendChild(schritt);
        box.appendChild(h);
        if (f.info) { box.appendChild(el('p', 'bf-info', f.info)); }
        var opts = el('div', 'bf-optionen');
        f.optionen.forEach(function (o) {
            var b = el('button', 'bf-option');
            b.type = 'button';
            b.appendChild(el('span', 'bf-option-label', o.label));
            if (o.hint) { b.appendChild(el('span', 'bf-option-hint', o.hint)); }
            b.addEventListener('click', function () {
                antworten[key] = o.wert;
                verlauf.push(key);
                render(true);
            });
            opts.appendChild(b);
        });
        box.appendChild(opts);
        if (verlauf.length) {
            var zur = el('button', 'btn btn-info bf-zurueck', t('Zurück'));
            zur.type = 'button';
            zur.addEventListener('click', function () { zurueckZu(verlauf.length - 1); });
            box.appendChild(zur);
        }
        return box;
    }

    function karte(k, klasse) {
        var a = el('a', 'bf-karte ' + klasse);
        a.href = k.href;
        a.appendChild(el('span', 'class-card-meta', k.sub));
        a.appendChild(el('span', 'bf-karte-name', k.name));
        a.appendChild(el('span', 'bf-karte-text', k.text));
        a.appendChild(el('span', 'bf-karte-link', t('Mehr zur Klasse →')));
        return a;
    }

    function renderErgebnis() {
        var r = empfehlung(antworten);
        var box = el('div', 'bf-frage bf-ergebnis');
        var h = el('h3', 'bf-titel', r.haupt.length > 1 ? t('Diese Klassen passen zu dir') : t('Diese Klasse passt zu dir'));
        h.tabIndex = -1;
        box.appendChild(h);
        var grid = el('div', 'bf-karten');
        r.haupt.forEach(function (k) { grid.appendChild(karte(k, 'bf-karte-haupt')); });
        box.appendChild(grid);
        if (r.alt.length) {
            box.appendChild(el('p', 'bf-alt-titel', t('Auch möglich')));
            var g2 = el('div', 'bf-karten');
            r.alt.forEach(function (k) { g2.appendChild(karte(k, 'bf-karte-alt')); });
            box.appendChild(g2);
        }
        if (r.hinweise.length) {
            var ul = el('ul', 'bf-hinweise');
            r.hinweise.forEach(function (t) { ul.appendChild(el('li', null, t)); });
            box.appendChild(ul);
        }
        var akt = el('div', 'bf-aktionen');
        var an = el('a', 'btn btn-accent', t('Jetzt anmelden'));
        an.href = 'subscription.html';
        var neu = el('button', 'btn btn-info', t('Neu starten'));
        neu.type = 'button';
        neu.addEventListener('click', function () { zurueckZu(0); });
        akt.appendChild(an);
        akt.appendChild(neu);
        box.appendChild(akt);
        return box;
    }

    function render(fokus) {
        renderPfad();
        var key = naechsteFrage();
        elStufe.innerHTML = '';
        elStufe.appendChild(key ? renderFrage(key) : renderErgebnis());
        if (fokus) {
            var t = elStufe.querySelector('.bf-titel');
            if (t) { t.focus({ preventScroll: true }); }
        }
    }

    root.classList.add('bf-bereit');
    render(false);

    // WebMCP (js/webmcp.js): derselbe Fragebaum als Werkzeug für KI-Agenten, nur lesend
    if (window.JSZH_WEBMCP) {
        var WERTE = {};
        Object.keys(FRAGEN).forEach(function (k) { WERTE[k] = FRAGEN[k].optionen.map(function (o) { return o.wert; }); });
        var seite = new URL('boats.html', window.JSZH_WEBMCP.site).href;
        var aus = function (k) { return { name: k.name, variant: k.sub, description: k.text, url: seite + k.href }; };
        window.JSZH_WEBMCP.register({
            name: 'jszh_recommend_boat_class',
            description: 'Boat class finder of Juniorensegeln Zürich: recommends the junior sailing class (Optimist, ILCA, 29er, yacht, J/70) ' +
                'for a child or teenager, using the same rules as the finder on the page. ' +
                'experience: ein = none or little, fort = can sail on their own, reg = already races. ' +
                'age: u13 = 8–12, 13 = 13, 14 = 14–18, 19 = 19 or older. weight (not needed for age 19): u40 = under 40 kg, leicht = 40–49 kg, schwer = 50 kg or more. ' +
                'style (not needed for age 19): allein = single-handed, zweit = double-handed, team = team of 3–6. ' +
                'd_licence (Swiss D sailing licence, only for age 14 or 19): ja / nein.',
            inputSchema: {
                type: 'object',
                properties: {
                    experience: { type: 'string', enum: WERTE.erfahrung },
                    age: { type: 'string', enum: WERTE.alter },
                    weight: { type: 'string', enum: WERTE.gewicht },
                    style: { type: 'string', enum: WERTE.interesse },
                    d_licence: { type: 'string', enum: WERTE.dschein }
                },
                required: ['experience', 'age']
            },
            annotations: { readOnlyHint: true },
            execute: function (input) {
                var i = input || {};
                var a = { erfahrung: i.experience, alter: i.age, gewicht: i.weight, interesse: i.style, dschein: i.d_licence };
                var feld = { erfahrung: 'experience', alter: 'age', gewicht: 'weight', interesse: 'style', dschein: 'd_licence' };
                var fehlt = [];
                Object.keys(feld).forEach(function (k) {
                    if (a[k] !== undefined && WERTE[k].indexOf(a[k]) < 0) { fehlt.push(feld[k] + ' (one of ' + WERTE[k].join(', ') + ')'); }
                });
                if (fehlt.length) { return JSON.stringify({ error: 'Invalid: ' + fehlt.join('; ') }); }
                // Pflichtfelder wie im Fragebaum ermitteln
                var probe = {}, k;
                Object.keys(a).forEach(function (x) { if (a[x] !== undefined) { probe[x] = a[x]; } });
                var sicherung = antworten;
                antworten = probe;
                while ((k = naechsteFrage()) && fehlt.length < 6) { fehlt.push(feld[k] + ' (one of ' + WERTE[k].join(', ') + ')'); antworten[k] = WERTE[k][0]; }
                antworten = sicherung;
                if (fehlt.length) { return JSON.stringify({ error: 'Missing: ' + fehlt.join('; ') }); }
                var r = empfehlung(probe);
                return JSON.stringify({
                    recommended: r.haupt.map(aus),
                    also_possible: r.alt.map(aus),
                    notes: r.hinweise,
                    sign_up: new URL('subscription.html', window.JSZH_WEBMCP.site).href
                });
            }
        });
    }
})();
