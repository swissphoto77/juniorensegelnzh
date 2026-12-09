// Karte der drei Clubs (Seite clubs.html)
var map = L.map('map-canvas').setView([47.3576382, 8.5421348], 14);

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);

[
    { pos: [47.3545622, 8.5523696], kurz: 'ZSC', name: 'Zürcher Segel Club', adresse: 'Bellerivestrasse 146, 8008 Zürich' },
    { pos: [47.3488226, 8.5353166], kurz: 'SCE', name: 'Segel-Club Enge', adresse: 'Mythenquai 317, 8038 Zürich' },
    { pos: [47.3642440, 8.5383252], kurz: 'ZYC', name: 'Zürcher Yacht Club', adresse: 'General-Guisan-Quai 17, 8002 Zürich' }
].forEach(function (c) {
    L.marker(c.pos, { title: c.name, alt: c.name })
        .bindTooltip(c.kurz, { permanent: true, direction: 'right', offset: [10, -20] })
        .bindPopup('<strong>' + c.name + '</strong><br>' + c.adresse)
        .addTo(map);
});
