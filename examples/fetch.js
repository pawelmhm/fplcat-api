// Next gameweek's top 20 projected players, from a browser or Node 18+. Free, no key, CORS open.
// Run: node examples/fetch.js
const res = await fetch("https://fplcat.com/api/v1/projections");
const { gameweek, deadline, players } = await res.json();
console.log(`Gameweek ${gameweek}, deadline ${deadline}`);
for (const p of players.sort((a, b) => b.xp - a.xp).slice(0, 20)) {
  console.log(`${p.name.padEnd(16)} ${p.team} £${p.price.toFixed(1)}m  xP ${p.xp.toFixed(2)}`);
}
console.log("Projections: FPL Cat model (https://fplcat.com)");
