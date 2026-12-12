// WebMCP: Werkzeuge für KI-Agenten im Browser (W3C-Entwurf, document.modelContext).
// Stand Dezember 2026 nur als Origin Trial in Chrome/Edge aktiv; ohne Unterstützung macht das Skript nichts.
// Für den Live-Betrieb braucht juniorensegelnzh.ch einen Origin-Trial-Token (meta http-equiv="origin-trial"),
// den der Domain-Inhaber registriert. Zum Testen: chrome://flags → WebMCP.
// Alle Werkzeuge lesen nur, sie senden nichts ab. Fakten kommen aus llms-full.txt (eine Quelle für alle).
(function () {
    var mc = document.modelContext || navigator.modelContext;
    var script = document.currentScript;
    var ROOT = new URL('../', script ? script.src : location.href);   // js/ liegt im Wurzelverzeichnis
    var EN = (document.documentElement.lang || '').toLowerCase().indexOf('en') === 0;
    var SITE = new URL(EN ? 'en/' : './', ROOT);

    function register(tool) {
        if (!mc || typeof mc.registerTool !== 'function') { return; }
        try {
            var r = mc.registerTool(tool);
            if (r && typeof r.catch === 'function') { r.catch(function () {}); }
        } catch (e) { /* Werkzeug schon registriert oder API geändert: Seite funktioniert trotzdem */ }
    }
    // Für bootsfinder.js (Bootsklassen-Seite)
    window.JSZH_WEBMCP = { register: register, site: SITE.href };
    if (!mc) { return; }

    register({
        name: 'jszh_get_programme',
        description: 'Juniorensegeln Zürich (JSZH): youth sailing for children and teenagers in Zurich, Switzerland, ' +
            'run jointly by Segel-Club Enge, Zürcher Segel Club and Zürcher Yacht Club. Returns all facts from the website ' +
            '(boat classes Optimist, ILCA, 29er, yacht, J/70; clubs and addresses; training days; costs; sign-up; FAQ; contact) ' +
            'as Markdown text, mostly in German.',
        inputSchema: { type: 'object', properties: {} },
        annotations: { readOnlyHint: true },
        execute: function (input, opts) {
            var signal = opts && opts.signal;
            return fetch(new URL('llms-full.txt', ROOT), { signal: signal })
                .then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.text(); })
                .catch(function () { return fetch(new URL('llms.txt', ROOT), { signal: signal }).then(function (r) { return r.text(); }); });
        }
    });

    var SEITEN = { home: '', boats: 'boats.html', clubs: 'clubs.html', faq: 'faq.html', contact: 'contact.html', signup: 'subscription.html' };
    register({
        name: 'jszh_open_page',
        description: 'Opens a page of the Juniorensegeln Zürich website in this tab: home, boats (boat classes and boat class finder), ' +
            'clubs (map and addresses), faq, contact (contact form) or signup (sign-up form for all clubs and classes). ' +
            'Only navigates; it does not fill in or send any form.',
        inputSchema: {
            type: 'object',
            properties: { page: { type: 'string', enum: Object.keys(SEITEN), description: 'Page to open' } },
            required: ['page']
        },
        execute: function (input) {
            var p = input && input.page;
            if (!Object.prototype.hasOwnProperty.call(SEITEN, p)) {
                return 'Unknown page. Use one of: ' + Object.keys(SEITEN).join(', ');
            }
            var ziel = new URL(SEITEN[p], SITE).href;
            setTimeout(function () { location.href = ziel; }, 0);
            return 'Opening ' + ziel;
        }
    });
})();
