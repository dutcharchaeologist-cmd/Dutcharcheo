// Wave Function Collapse: every square of a hamlet can still be anything. Pick the square with the fewest options, choose one,
// and strike out what no longer fits next to it. Paths always meet paths, and every front door ends up on a path.
// Sides are listed as north, east, south, west: p = path, g = green.
const TILES = [
  { n: 'green', s: 'gggg', w: 3.0 }, { n: 'path', s: 'pgpg', w: 1.0 }, { n: 'path', s: 'ppgg', w: .34 }, { n: 'path', s: 'pppg', w: .20 }, { n: 'path', s: 'pppp', w: .02 },
  { n: 'house', s: 'ggpg', w: 1.9 }, { n: 'well', s: 'pppp', w: .04 }, { n: 'well', s: 'pppg', w: .06 }, { n: 'garden', s: 'gggg', w: 2.0 }, { n: 'hay', s: 'gggg', w: .55 }, { n: 'rack', s: 'gggg', w: .8 }, { n: 'tree', s: 'gggg', w: 1.0 }, { n: 'wood', s: 'gggg', w: .45 }
];
const ROT = []; for (const t of TILES) { const seen = new Set(); for (let r = 0; r < 4; r++) { const s = t.s.slice(4 - r) + t.s.slice(0, 4 - r); if (t.n !== 'house' && seen.has(s)) continue; seen.add(s); ROT.push({ n: t.n, s, r, w: t.w / (t.n === 'house' ? 4 : 1) }); } }
const NB = [[0, -1], [1, 0], [0, 1], [-1, 0]];
/** cols x rows squares. r = random numbers, exit = [column, row, side] where the path leaves to the beach. */
function collapse(cols, rows, r, exit) {
  const all = ROT.map((_, i) => i), cell = Array.from({ length: cols * rows }, () => all), at = (x, y) => y * cols + x, inside = (x, y) => x >= 0 && y >= 0 && x < cols && y < rows, todo = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { let o = all; for (let d = 0; d < 4; d++) if (!inside(x + NB[d][0], y + NB[d][1])) { const want = exit[0] === x && exit[1] === y && exit[2] === d ? 'p' : 'g'; o = o.filter(i => ROT[i].s[d] === want && !(want === 'p' && ROT[i].n === 'house')); } cell[at(x, y)] = o; todo.push([x, y]); }
  const spread = () => { while (todo.length) { const [x, y] = todo.pop(), here = cell[at(x, y)]; if (!here.length) return false; for (let d = 0; d < 4; d++) { const u = x + NB[d][0], v = y + NB[d][1]; if (!inside(u, v)) continue; const ok = new Set(here.map(i => ROT[i].s[d])), old = cell[at(u, v)], left = old.filter(i => ok.has(ROT[i].s[(d + 2) % 4])); if (left.length < old.length) { cell[at(u, v)] = left; if (!left.length) return false; todo.push([u, v]); } } } return true; };
  if (!spread()) return null; for (;;) { let best = null, m = 1e9; for (let i = 0; i < cell.length; i++) { const n = cell[i].length; if (n > 1) { const q = n + r() * .5; if (q < m) { m = q; best = i; } } } if (best == null) break; const o = cell[best]; let sum = 0; for (const i of o) sum += ROT[i].w; let q = r() * sum, pick = o[0]; for (const i of o) { q -= ROT[i].w; if (q <= 0) { pick = i; break; } } cell[best] = [pick]; todo.push([best % cols, best / cols | 0]); if (!spread()) return null; }
  return cell.map((c, i) => ({ ...ROT[c[0]], x: i % cols, y: i / cols | 0 }));
}
/** Keeps trying until all paths hang together and there are enough houses. The same seed always gives the same hamlet. */
export function hamlet(cols, rows, r, [lo, hi], side = 2) {
  let best = null; for (let k = 0; k < 400; k++) { const exit = side % 2 ? [side === 1 ? cols - 1 : 0, 1 + (r() * (rows - 2) | 0), side] : [1 + (r() * (cols - 2) | 0), side === 2 ? rows - 1 : 0, side], c = collapse(cols, rows, r, exit); if (!c) continue; const houses = c.filter(t => t.n === 'house').length, roads = c.filter(t => t.s.includes('p')); const seen = new Set(), go = [roads.find(t => t.x === exit[0] && t.y === exit[1])]; while (go.length) { const t = go.pop(); if (!t || seen.has(t)) continue; seen.add(t); for (let d = 0; d < 4; d++) if (t.s[d] === 'p') go.push(c.find(q => q.x === t.x + NB[d][0] && q.y === t.y + NB[d][1])); }
    const wells = c.filter(t => t.n === 'well').length, bad = (roads.length - seen.size) * 3 + Math.max(0, lo - houses) * 2 + Math.max(0, houses - hi) * 2 + Math.max(0, wells - 1) + Math.max(0, roads.length - houses * 2 - 4) * .6; if (!best || bad < best.bad) best = { tiles: c, exit, bad, tries: k + 1 }; if (!bad) break; }
  return best;
}
