// Voronoi fracture: wood does not break into squares. A wall is divided into cells around random points; a cannonball knocks out
// the cells around the impact. The hole in the hull (shader) and the splinters that fly away (geometry) use the same points, so they fit.
export const CELL = [.62, .30]; // average size of a splinter: long with the grain, short across
const fr = x => x - Math.floor(x), hash = (a, b, k) => fr(Math.sin(a * 12.9898 + b * 78.233 + k * 37.719) * 43758.547);
const site = (a, b, k) => [(a + .12 + .76 * hash(a, b, k)) * CELL[0], (b + .12 + .76 * hash(a, b, k + 1)) * CELL[1]];
/** All cells whose point lies within r of (u, v), as convex outlines. */
export function cells(u, v, r, k) {
  const out = [], ca = Math.floor(u / CELL[0]), cb = Math.floor(v / CELL[1]), n = Math.ceil(r / CELL[1]) + 1; for (let b = cb - n; b <= cb + n; b++) for (let a = ca - 3; a <= ca + 3; a++) { const s = site(a, b, k); if (Math.hypot((s[0] - u) * .72, s[1] - v) > r) continue;
    let P = [[-2, -2], [2, -2], [2, 2], [-2, 2]].map(q => [s[0] + q[0], s[1] + q[1]]); // cut a big square with the middle line towards every neighbour
    for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) { if (!x && !y) continue; const t = site(a + x, b + y, k), nx = t[0] - s[0], ny = t[1] - s[1], m = (t[0] * t[0] + t[1] * t[1] - s[0] * s[0] - s[1] * s[1]) / 2, side = p => p[0] * nx + p[1] * ny - m, Q = []; for (let i = 0; i < P.length; i++) { const A = P[i], B = P[(i + 1) % P.length], da = side(A), db = side(B); if (da <= 0) Q.push(A); if (da * db < 0) { const q = da / (da - db); Q.push([A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q]); } } P = Q; if (P.length < 3) break; }
    if (P.length > 2) out.push({ at: s, pts: P }); }
  return out;
}
/** GLSL twin of cells(): how far inside a hole is this place? h = (u, v, r, seed). > 0 = inside. Second value: distance to the nearest edge. */
export const holeFn = `float hs(vec2 c,float k){ return fract(sin(c.x*12.9898+c.y*78.233+k*37.719)*43758.547); }
  vec2 hole(vec2 p,vec4 h){ if(distance(p,h.xy)>h.z*2.4+.5) return vec2(-1.,1.); vec2 C=vec2(${CELL[0]},${CELL[1]}), g=floor(p/C); float d1=9.,d2=9.; vec2 s1=vec2(0.); for(int y=-2;y<=2;y++) for(int x=-1;x<=1;x++){ vec2 c=g+vec2(x,y), s=(c+.12+.76*vec2(hs(c,h.w),hs(c,h.w+1.)))*C; float d=distance(p,s); if(d<d1){ d2=d1; d1=d; s1=s; } else if(d<d2) d2=d; }
    return vec2(length((s1-h.xy)*vec2(.72,1.))<=h.z?1.:-1.,d2-d1); }`;
