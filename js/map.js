// Karte der drei Clubs (Seite clubs.html)
  const map = L.map('map-canvas').setView([47.3576382, 8.5421348], 15);

  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);

  L.marker([47.3545622, 8.5523696]).addTo(map); // zsc
  L.marker([47.3488226, 8.5353166]).addTo(map); // sce
  L.marker([47.3642440, 8.5383252]).addTo(map); // zyc
