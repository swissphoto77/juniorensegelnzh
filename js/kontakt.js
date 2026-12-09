// Kontaktformular (contact.html)
// Mit data-endpoint: normales POST an server/kontakt.php (Empfänger werden serverseitig gewählt).
// Ohne data-endpoint: Fallback, öffnet das E-Mail-Programm mit der passenden Adresse.
(function () {
    // Nur für den Fallback ohne Server und für den Hinweis "Geht an". Die verbindliche
    // Zuordnung steht in server/kontakt-config.php.
    var EMPFAENGER = {
        optimist:  { mail: 'optimist@juniorensegelnzh.ch', wer: 'Segel-Club Enge (Optimist)' },
        ilca:      { mail: 'ilca@juniorensegelnzh.ch', wer: 'Zürcher Segel Club (ILCA)' },
        '29er':    { mail: '29er@juniorensegelnzh.ch', wer: 'Zürcher Yacht Club (29er)' },
        yacht:     { mail: 'yacht@juniorensegelnzh.ch', wer: 'Zürcher Yacht Club (Yacht)' },
        j70:       { mail: 'j70@juniorensegelnzh.ch', wer: 'Junioren Segeln Zürich (J/70)' },
        sce:       { mail: 'sce@juniorensegelnzh.ch', wer: 'Segel-Club Enge' },
        zsc:       { mail: 'zsc@juniorensegelnzh.ch', wer: 'Zürcher Segel Club' },
        zyc:       { mail: 'zyc@juniorensegelnzh.ch', wer: 'Zürcher Yacht Club' },
        allgemein: { mail: 'segeln@juniorensegelnzh.ch', wer: 'Junioren Segeln Zürich' }
    };

    var form = document.getElementById('kontaktformular');
    var thema = document.getElementById('thema');
    var hinweis = document.getElementById('empfaenger');
    var endpoint = (form.getAttribute('data-endpoint') || '').trim();

    if (window.location.hash === '#fehler') {
        document.getElementById('kontakt-fehler').classList.remove('d-none');
    }

    document.getElementById('ts').value = Math.floor(Date.now() / 1000);
    if (endpoint) {
        form.setAttribute('action', endpoint);
    } else {
        document.getElementById('senden').textContent = 'E-Mail vorbereiten';
        document.getElementById('senden-hinweis').textContent =
            'Beim Absenden öffnet sich dein E-Mail-Programm mit der fertigen Nachricht.';
    }

    // Vorauswahl über contact.html?thema=sce usw.
    var vorwahl = new URLSearchParams(window.location.search).get('thema');
    if (vorwahl && EMPFAENGER[vorwahl]) {
        thema.value = vorwahl;
        hinweis.textContent = 'Geht an: ' + EMPFAENGER[vorwahl].wer;
    }

    thema.addEventListener('change', function () {
        var e = EMPFAENGER[thema.value];
        hinweis.textContent = e ? 'Geht an: ' + e.wer : '';
    });

    form.addEventListener('submit', function (ev) {
        if (!form.checkValidity()) {
            ev.preventDefault();
            form.classList.add('was-validated');
            return;
        }
        if (endpoint) {
            document.getElementById('senden').disabled = true; // Doppelklick verhindern
            return; // normales Absenden an den Server
        }
        ev.preventDefault();
        var e = EMPFAENGER[thema.value];
        var themaText = thema.options[thema.selectedIndex].text;
        var name = document.getElementById('name').value.trim();
        var alter = document.getElementById('alter').value.trim();
        var nachricht = document.getElementById('nachricht').value.trim();
        var body = nachricht + '\n\n--\n' + name + (alter ? '\nAlter des Kindes: ' + alter : '') +
            '\n(gesendet über juniorensegelnzh.ch)';
        window.location.href = 'mailto:' + e.mail +
            '?subject=' + encodeURIComponent('Anfrage ' + themaText + ' – juniorensegelnzh.ch') +
            '&body=' + encodeURIComponent(body);
    });
})();
