// Bootsklassenfinder (boats.html)
// Fragebaum: Erfahrung → Alter → Gewicht → Interesse → D-Schein (ab 14) → Empfehlung; bei 19+ direkt D-Schein → Yacht/J/70.
// Die Empfehlungen folgen der Bootsklassen-Matrix auf derselben Seite.
(function () {
    var root = document.getElementById('bootsfinder');
    if (!root) { return; }

    var KLASSEN = {
        optiKurs:  { name: 'Optimist', sub: 'Kurs', href: '#optimist', text: 'Einstieg ins Segeln im Optimist-Kurs bzw. in der Kindersegelschule.' },
        opti:      { name: 'Optimist', sub: 'Training', href: '#optimist', text: 'Regelmässiges Training im Opti, vom Einsteiger bis zur Regatta.' },
        ilca:      { name: 'ILCA', sub: '1 Person pro Boot', href: '#laser', text: 'Die Einhand-Jolle ab 14 Jahren, für Einsteiger bis Regatta.' },
        j29:       { name: '29er', sub: '2 Personen pro Boot', href: '#29', text: 'Schneller Zweihand-Skiff mit Trapez und Gennaker für Fortgeschrittene.' },
        yachtEin:  { name: 'Yacht', sub: 'Anfängergruppe', href: '#yacht', text: 'Segeln im Team (3–6 Personen), mit dem Ziel D-Schein-Prüfung.' },
        yacht:     { name: 'Yacht', sub: 'Fortgeschrittene', href: '#yacht', text: 'Regattasegeln auf Yachten im Team (3–6 Personen).' },
        j70:       { name: 'J/70', sub: '3–4 Personen pro Boot', href: '#j70', text: 'Sportliches Kielboot fürs Team, z. B. für die Swiss Sailing League. Das Training organisiert jeder Club anders: Frag direkt beim Club nach.' }
    };

    var FRAGEN = {
        erfahrung: {
            titel: 'Wie viel Segelerfahrung hast du?',
            optionen: [
                { wert: 'ein', label: 'Keine oder wenig', hint: 'Ich möchte segeln lernen' },
                { wert: 'fort', label: 'Fortgeschritten', hint: 'Ich kann selbständig segeln' },
                { wert: 'reg', label: 'Regatta', hint: 'Ich segle schon Wettkämpfe' }
            ]
        },
        alter: {
            titel: 'Wie alt bist du?',
            optionen: [
                { wert: 'u13', label: '8–12 Jahre' },
                { wert: '13', label: '13 Jahre' },
                { wert: '14', label: '14–18 Jahre' },
                { wert: '19', label: '19+ Jahre' }
            ]
        },
        gewicht: {
            titel: 'Wie schwer bist du ungefähr?',
            optionen: [
                { wert: 'u40', label: 'Unter 40 kg' },
                { wert: 'leicht', label: '40–49 kg' },
                { wert: 'schwer', label: '50 kg oder mehr' }
            ]
        },
        interesse: {
            titel: 'Wie möchtest du segeln?',
            optionen: [
                { wert: 'allein', label: 'Alleine', hint: '1 Person pro Boot' },
                { wert: 'zweit', label: 'Zu zweit', hint: '2 Personen pro Boot' },
                { wert: 'team', label: 'Im Team', hint: '3–6 Personen pro Boot' }
            ]
        },
        dschein: {
            titel: 'Hast du den D-Schein?',
            info: 'Der D-Schein (Segelausweis) kann ab 14 Jahren erworben werden und erlaubt das Führen von Segelbooten auf Schweizer Seen.',
            optionen: [
                { wert: 'ja', label: 'Ja' },
                { wert: 'nein', label: 'Nein' }
            ]
        }
    };

    var KURZ = {
        erfahrung: { ein: 'Einsteiger', fort: 'Fortgeschritten', reg: 'Regatta' },
        alter: { u13: '8–12 J.', '13': '13 J.', '14': '14–18 J.', '19': '19+ J.' },
        gewicht: { u40: '< 40 kg', leicht: '40–49 kg', schwer: '≥ 50 kg' },
        interesse: { allein: 'Alleine', zweit: 'Zu zweit', team: 'Im Team' },
        dschein: { ja: 'D-Schein: ja', nein: 'D-Schein: nein' }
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
            if (reg19) { haupt.push(yacht19, KLASSEN.j70); } else { haupt.push(yacht19); alt.push(KLASSEN.j70); }
            hinweise.push('Ab 19 Jahren segelst du bei uns im Team auf der Yacht oder der J/70.');
            if (!reg19) { hinweise.push('Für die J/70 ist Regatta-Erfahrung Voraussetzung.'); }
            if (a.dschein === 'nein') {
                hinweise.push('Den D-Schein kannst du in der Yacht-Anfängergruppe vorbereiten. Damit darfst du sämtliche Segelboote auf Schweizer Seen führen.');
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
                    hinweise.push('Zu zweit segeln geht ab 13 Jahren im 29er, wenn du schon selbständig segeln kannst.');
                } else if (a.interesse === 'team' && a.gewicht === 'u40') {
                    hinweise.push('Teamsegeln auf Yacht und J/70 ist ab 14 Jahren möglich. Im Opti lernst du die Grundlagen dafür.');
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
            if (a.gewicht !== 'schwer') { alt.push(opti); hinweise.push('Unter 50 kg kannst du bis etwa 15 Jahre auch noch Opti segeln.'); }
        } else if (a.interesse === 'zweit') {
            if (einsteiger) {
                haupt.push(KLASSEN.ilca);
                alt.push(KLASSEN.yachtEin);
                hinweise.push('Der 29er ist für Fortgeschrittene. Mit etwas Erfahrung im ILCA oder auf der Yacht steigst du später gut um.');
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
                hinweise.push('Für die J/70 ist Regatta-Erfahrung Voraussetzung.');
            }
        }

        if (a.dschein === 'nein') {
            hinweise.push('Den D-Schein kannst du in der Yacht-Anfängergruppe vorbereiten. Damit darfst du sämtliche Segelboote auf Schweizer Seen führen.');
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
            b.title = 'Antwort ändern';
            b.addEventListener('click', function () { zurueckZu(i); });
            li.appendChild(b);
            elPfad.appendChild(li);
        });
        var offen = naechsteFrage();
        var li2 = el('li', 'bf-knoten');
        li2.appendChild(el('span', offen ? 'bf-knoten-aktiv' : 'bf-knoten-ziel', offen ? '?' : 'Empfehlung'));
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
        var schritt = el('p', 'bf-schritt', 'Frage ' + (verlauf.length + 1));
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
            var zur = el('button', 'btn btn-info bf-zurueck', 'Zurück');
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
        a.appendChild(el('span', 'bf-karte-link', 'Mehr zur Klasse →'));
        return a;
    }

    function renderErgebnis() {
        var r = empfehlung(antworten);
        var box = el('div', 'bf-frage bf-ergebnis');
        var h = el('h3', 'bf-titel', r.haupt.length > 1 ? 'Diese Klassen passen zu dir' : 'Diese Klasse passt zu dir');
        h.tabIndex = -1;
        box.appendChild(h);
        var grid = el('div', 'bf-karten');
        r.haupt.forEach(function (k) { grid.appendChild(karte(k, 'bf-karte-haupt')); });
        box.appendChild(grid);
        if (r.alt.length) {
            box.appendChild(el('p', 'bf-alt-titel', 'Auch möglich'));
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
        var an = el('a', 'btn btn-accent', 'Jetzt anmelden');
        an.href = 'subscription.html';
        var neu = el('button', 'btn btn-info', 'Neu starten');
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
})();
