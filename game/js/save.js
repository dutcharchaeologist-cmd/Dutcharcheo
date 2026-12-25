// Progress lives in this browser only. Works without storage too, just not between visits.
const KEY = 'kaper-save-1';
const fresh = () => ({
  lang: (navigator.language || 'en').toLowerCase().startsWith('nl') ? 'nl' : 'en',
  g: 100, xp: 0, finds: {}, ship: 'jacht', sound: true, gfx: 'auto', seenHelp: false,
  owned: ['sail:plain', 'flag:states', 'paint:green', 'stern:amsterdam'], sets: [],
  equip: { sail: 'plain', flag: 'states', paint: 'green', stern: 'amsterdam' }
});
export const save = fresh();
try { Object.assign(save, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch { /* storage blocked */ }
export function store() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* storage blocked */ } }
export function wipe() { const l = save.lang; for (const k in save) delete save[k]; Object.assign(save, fresh(), { lang: l }); store(); }
