// The finds as 3D models (assets/finds.glb, made by blender/finds.py), shared by the museum and the dig. Not a part by itself.
import { Viewer } from '../viewer.js';
/** The materials these models need: name, colour, texture, roughness, metal, relief. */
const MATS = [
  ['find_clay', '#e9e0cf', 'find_bone', .62, 0, .35], ['find_biscuit', '#d39a70', 'plaster', .95, 0, 1.2], ['find_bone', '#cdb592', 'find_bone', .5, 0, .35], ['find_wood', '#6b4a33', 'find_bone', .72, 0, 1.5],
  ['find_tile', '#eaeaea', 'find_tile', 1, 0, 1], ['find_comb', '#eaeaea', 'find_comb', 1, 0, 1], ['find_lead', '#eaeaea', 'find_badge', .9, .35, 1], ['find_leadback', '#7d7f80', 'find_bone', .62, .35, .5], ['find_silver', '#f4f2ee', 'find_coins', .85, .5, .75],
  ['find_jug', '#eaeaea', 'find_jug', 1, 0, 1], ['find_glaze', '#7a5534', 'find_bone', .4, 0, .5], ['find_astro', '#f4ead8', 'find_astro', 1, .55, 1], ['find_brass', '#b98f4e', 'find_bone', .5, .6, .8], ['find_print', '#eaeaea', 'find_print', 1, 0, 1],
  ['find_silk', '#e8cfae', 'find_silk', 1, 0, .8], ['find_linen', '#e8e0d0', 'cloth', .95, 0, .5], ['find_gold', '#ffb347', 'find_gild', .58, .85, 1.2], ['find_rock', '#8f8b83', 'find_bone', .9, 0, 1.2], ['find_stand', '#1c1b1a', null, .55, .3],
  ['find_soil', '#80664c', 'earth', .98, 0, 1.3], ['find_root', '#a58a63', null, .9]
];
let ready = null; const views = new Set();
/** Loads them once. Resolves to true when they are there. */
export const loadFinds = g => ready ||= (MATS.forEach(m => g.defMat(...m)), g.load(['finds']).then(() => g.has('find_pipe'), () => { ready = null; return false; }));
export const findModel = (g, id) => g.has('find_' + id) ? g.model('find_' + id) : null;
/** A window in which a find turns round; drag to turn it yourself. Until the model is there you see the drawing. */
export function window3d(g, id, still) {
  const box = g.el('div', 'v3'); if (still) box.append(still); loadFinds(g).then(ok => { const m = ok && findModel(g, id); if (!m) return; const c = document.createElement('canvas'); box.replaceChildren(c); const v = new Viewer(c); v.show(m, id === 'dress' ? .92 : .8); if (id === 'tile' || id === 'prints' || id === 'lion' || id === 'real' || id === 'badge') { v.yaw = -.5; v.spin = .5; } views.add(v); }); return box;
}
export function drawViews(g, dt) { for (const v of views) if (v.canvas.isConnected) { v.seen = true; v.draw(dt, g.R, g.scene.environment); } else if (v.seen) views.delete(v); }
export const VIEW_CSS = '.v3{position:relative;width:100%;aspect-ratio:1;border-radius:14px;overflow:hidden;background:#241d18;box-shadow:0 0 0 3px var(--ink);display:grid;place-items:center}.v3 canvas{position:absolute;inset:0;width:100%;height:100%;cursor:grab}.v3 svg{width:70%!important;background:none!important;box-shadow:none!important}';
