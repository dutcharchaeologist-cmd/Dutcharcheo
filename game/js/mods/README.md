# Parts of the game

Every file here is one part: `export default g => { ...; return { hooks } }`. A part knows the game only through `g`. Put its name in `LIST` in `js/mods.js` to switch it on. If a hook throws three times it is switched off; the rest of the game goes on.

## What a part can return

| Hook | When, and what it should return |
| --- | --- |
| `texts: { key: ['English', 'Nederlands'] }`, `css: '...'` | added once |
| `title(nav)` | once: add buttons to the title screen. Give them `data-t="key"` so that they follow the language |
| `update(dt)` | every frame while the player plays (also inside a room), not while a panel is open |
| `always(dt)` | every frame, also behind panels and on the title screen |
| `on(event, ...)` | something happened, see below |
| `act(mode)` | `{ k: textKey, a: [words], f() }` or `{ k, hold: seconds, tick, snd(), f() }`: the button at the bottom left (E). `alt: { k, f }` = second button (R). `null` = nothing. Goes before most built-in actions; `actLow(mode)` only when there is nothing else to do |
| `goal(at, sail)` | the line at the top left: `at('key', { x, z } or null, ...words)`; `sail(o, 'key', word)` first sends you to the wheel. `null` = not your business |
| `marks()` | list of `{ x, z, c: colour }` for the compass |
| `chart(ctx2d, f, scale)` | draw on the big sea chart, `f(x, z)` gives `[px, py]` |
| `voyages(b)`, `cabinet(b, res)`, `menu(line)` | add to those panels. `line(label, ...buttons)` |
| `picture(find)` | an element to show instead of the drawing of a find |
| `key(k)` | a key was pressed; return true if it was yours |
| `fire(mode)` | click / fire button; return true to replace the normal shot or cut |
| `ammo()` | what goes into the next gun: `{ kind, dmg, n: pieces, spread }` |
| `ball(foe, point, shot, dmg)` | your ball hits a ship; return true if you dealt with it |
| `shot(s)` | every step of every ball in the air; return true to remove it |
| `dig(m)` | the spade hit something; return true to take over and call `g.unearth(m)` later (set `m.dig.find` to choose the find) |
| `tune(name, value, ...)` | change a number: `'pay'` (value of a find, id), `'music'` (harbour, sea, battle, tavern-dance or null) |
| `walk(dt, forward, sideways, run)` | return true to move the player yourself (mode `land`) |
| `draw(dt, renderer)` | just before the picture is drawn, also behind panels: the place for a `Viewer` (js/viewer.js) |
| `cover()` | return true while something of yours covers the whole screen; then the world is not drawn |
| `cam(dt, camera)` | change the camera after it has been placed |
| `steer()` | -1..1, when nobody holds the wheel |
| `beaten()` | hp ran out; return true to replace the normal return to the ship |
| `edge(r)` | the ship is outside the map (more than 1560 m from 170, 140); return true to let her go |
| `fighting()` | true shows the health bar and the parry button |

Events for `on`: `start` (first time out of the title screen), `ship`(me) (a new or rebuilt own ship, also at the start), `loaded` (all ship models are in), `ashore`(island id), `aboard`, `inside`(room id), `outside`(room id), `foeDown`(foe, 'sunk' or 'taken'), `fortDown`(island id), `prize`(foe), `found`(find id), `hand`(ids handed in), `sunk` (you lost your ship), `keep` (the game was saved), `closed`(panel).

## What is in `g`

- The world now: `g.me` (your ship, a `Vessel`), `g.foes`, `g.mode` (`title`, `helm`, `deck`, `cannon`, `cross`, `land`), `g.P` (you: x, y, z, hp, swim; on deck in ship space, on land in the world), `g.view` (yaw, pitch), `g.item`, `g.carry`, `g.hold`, `g.shot`, `g.inside`, `g.fight`, `g.raid`, `g.env` (t, day 0..1 with .5 = noon, night 0..1, storm 0..1, windA, windS), `g.scene`, `g.cam`, `g.gfx`, `g.sea`, `g.fx`, `g.world`.
- Doing: `g.after(s, f)`, `g.fade(f)`, `g.toast(key, isWarning, ...words)`, `g.show(panel, arg)`, `g.hide()`, `g.pay(guilders, xp)`, `g.spend(n)` (false and a message if there is too little), `g.shake(k)`, `g.keep()`, `g.land(x, z, yaw)`, `g.board()`, `g.goAshore()`, `g.takeHelm()`, `g.equip(id)`, `g.addItem({...})`, `g.foe(type, x, z, name)`, `g.crate(x, z, guilders)`, `g.shoot(...)`, `g.goIn(room)`, `g.goOut()`, `g.calmFor(s)` (no new attacks).
- Sound: `g.sfx.<name>(...)`, `g.snd.say(id, { d, side, gap })` (a spoken line, assets/snd/say), `g.snd.bed(name, volume)` (a sound that goes on, call it every frame, 0 = off: tavern, fire, under, creak, storm, rain, waves, gulls), `g.snd.bus()` for sounds of your own.
- Places: `g.isle(id)`, `g.nearestIsle(x, z)` → `{ i, d }` (d = metres from the coast), `g.edge(isle, x, z)` (1 = coast), `g.groundH`, `g.terrainH`, `g.seaHeight`, `g.digSpot(isle)`, `g.jettyPoint(along, side)`, `g.JETTY`, `g.solids` (push `{ x, z, r }`), `g.NPCS`.
- Making: `g.model(name, swap)`, `g.mat(name, colour)`, `g.defMat(name, colour, texture, roughness, metalness, relief)` (a new material, before you load the model that uses it), `g.has(name)`, `await g.load(['file'])` (assets/file.glb, all named objects in it become models), `new g.Human('sailor1', { coat, seed, scale })`, `new g.Room(g, {...})` (js/room.js), `g.Paint`, `g.inHand`, `g.THREE`.
- Panels: `g.panels.name = (b, arg) => {...}` with title text `name` (`g.panels.name.cls` = extra class, `.keys = true` = the keyboard goes to `g.keys` while it is open); `g.el(tag, class, text)`, `g.btn(text, class, f)`, `g.pic(svg)`, `g.shopTabs.push({ id, label, draw(b) })`, `g.t(key, ...words)`, `g.L({ en, nl })`, `g.num(n)`.
- `g.save.<your part>`: saved with `g.keep()`. Old saves do not have it, so start with `g.save.x ||= ...`.

## Worlds of their own

A room (`js/room.js`) or a site of your own can take the place of the world: `g.goIn(x)` hides everything outside, `g.goOut()` brings it back. A site is any object with `id, group, ox, oy, oz` (its origin), `span` (size of the shadow), `start: [x, z]`, `yaw`, `at(x, z)` (to the world), `ground(x, z)`, `fit(x, z)` (where may you stand), `light(scene, sea, lamp)`, `act(P, yaw)`, `goal(at)`, `update(dt)`, and if you like `entered()` and `left()`. In a site you usually move the player yourself (`walk`). Examples: `dive-site.js`, `nova-world.js`. The place and the time of day of the player's own voyage have to be as they were when he comes out.

## Sailing along with somebody else

While `g.guest` is set the player is on board of somebody else's ship (`crew.js`). Then `g.me` is a picture of the captain's ship, nothing is saved (`g.keep()` does nothing; `g.store()` writes money and experience), and only what `g.guest.act()` allows can be done. A part that lets things happen by itself (enemies, weather, events at sea) starts with `if (g.guest) return;` in its `update`.

## House rules

- Two languages, always. Dutch: short, plain, "je". No jargon, no exclamation marks in every line.
- Everything must work with a finger: no function that only has a key. Small status goes in `#slotR` as `<div class="chip">`.
- Nothing you can buy with real money makes a player stronger.
- No blood, suitable for everybody. A made-up thing is called made-up; a line marked as true is checked.
- When the player is far away a part costs nothing: hide it and return early. No new `PointLight`s (they rebuild every material); use emissive materials.
- Comments go on their own line or at the very end of a line; most lines are long.

## What the host can do

`js/host.js` knows what the place where the game is shown can do: `full` (the whole screen), `use(name)` (a service of claude.ai, or null), `framed()` (are we on claude.ai, where a page may not save a file or open a share sheet by itself) and `around('share' | 'comment', button)` (a button of ours that opens something of claude.ai; it stays hidden where that is not offered). Always make the game work without them.
