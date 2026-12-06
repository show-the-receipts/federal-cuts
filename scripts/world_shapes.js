// Country outlines for the USAID map: Natural Earth 1:110m via the world-atlas package.
// Usage: npm install world-atlas@2 topojson-client@3 && node scripts/world_shapes.js data/clean/world_110m.json
const fs = require('fs');
const topojson = require('topojson-client');
const world = require('world-atlas/countries-110m.json');
const fc = topojson.feature(world, world.objects.countries);
const round = (x) => (Array.isArray(x) ? x.map(round) : Math.round(x * 100) / 100);
fc.features = fc.features.map((f) => ({ type: 'Feature', id: f.id, properties: { name: f.properties.name },
  geometry: { type: f.geometry.type, coordinates: round(f.geometry.coordinates) } }));
fs.writeFileSync(process.argv[2], JSON.stringify(fc));
console.log(fc.features.length, 'countries');
