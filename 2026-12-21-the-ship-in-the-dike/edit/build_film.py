#!/usr/bin/env python3
"""Bouwt edit/build/index.html (HyperFrames + GSAP, 1920x1080, 24 fps) uit shots.py
en audio/words_master.json. Schrijft ook edit/Shotlijst.csv en edit/Placement.csv.

Gebruik:  python3 build_film.py [--assets] [--from S --to S]
  --assets   (her)maak beeld- en filmbestanden in build/assets
  --from/--to  bouw alleen een venster (voor proefrenders); tijden in filmseconden
"""
import json, os, re, sys, subprocess, html, csv, math
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
import shots as SH

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
B = os.path.join(HERE, 'build')
W, H, FPS = 1920, 1080, 24

words = json.load(open(os.path.join(EP, 'audio/words_master.json')))
sents = json.load(open(os.path.join(HERE, 'sentences.json')))
# woordindex per zin
sw = []
wi = 0
for s, e, t in sents:
    n = len(t.split())
    sw.append(words[wi:wi + n]); wi += n
OFF, TAIL = SH.OFF, SH.TAIL
VO_END = words[-1][1]
FILM_END = round(OFF + VO_END + TAIL, 3)


def cue(c, lead=0.10):
    """VO-cue -> filmseconde."""
    if isinstance(c, float):
        return OFF + c
    if isinstance(c, int):
        return OFF + sents[c][0] - lead
    i, k = c
    return OFF + sw[i][k][0] - lead


def fr(t):  # afronden op frame
    return round(round(t * FPS) / FPS, 4)


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- assets
def make_assets():
    os.makedirs(f'{B}/assets/img', exist_ok=True)
    os.makedirs(f'{B}/assets/clips', exist_ok=True)
    used_img = {s.get('img') for s in SH.S if s.get('img')}
    for a in sorted(used_img):
        if a not in SH.IMG:  # reconstructies (recon_*) staan al klaar in assets
            continue
        src = os.path.join(EP, 'media/raw', SH.IMG[a])
        im = Image.open(src)
        if a in getattr(SH, 'CROP', {}):
            l, t, r, b = SH.CROP[a]
            im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
        im = ImageOps.exif_transpose(im).convert('L' if im.mode in ('L', 'I;16', 'I') else 'RGB')
        im.thumbnail((2880, 2880), Image.LANCZOS)
        im.save(f'{B}/assets/img/{a}.jpg', quality=90)
    used_clip = {s.get('clip') for s in SH.S if s.get('clip')}
    for a in sorted(used_clip):
        f, i, o = SH.CLIP[a][:3]
        src = os.path.join(EP, 'media/footage', f)
        if a in getattr(SH, 'RECON_CLIP', {}):   # gegenereerde reconstructie: 16:9, eventueel vertraagd tot shotlengte
            f, slow = SH.RECON_CLIP[a]
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(EP, f),
                   '-vf', f'setpts={slow}*PTS,scale=1920:1080:flags=lanczos,setsar=1,fps=24',
                   '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-g', '1', '-pix_fmt', 'yuv420p',
                   '-movflags', '+faststart', f'{B}/assets/clips/{a}.mp4']
            subprocess.run(cmd, check=True)
            continue
        # 4:3-beeld, oorspronkelijke snelheid; 25->24 fps door frames te laten vallen, alle frames intra
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(i), '-to', str(o), '-i', src,
               '-vf', 'scale=1440:1080:flags=lanczos,setsar=1,unsharp=5:5:0.6,fps=24',
               '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-g', '1', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', f'{B}/assets/clips/{a}.mp4']
        subprocess.run(cmd, check=True)
    print('assets ok', len(used_img), 'stills', len(used_clip), 'clips')


def img_size(a):
    return Image.open(f'{B}/assets/img/{a}.jpg').size


# ---------------------------------------------------------------- kaart
MAP = json.load(open(os.path.join(B, 'map_nl.json')))
VIEWS = {  # centrum (x,y) in kaart-px en schaal
    'nl': (900, 560, 1.0), 'sw': (790, 660, 1.9), 'zoom': (884, 607, 7.5), 'randstad': (900, 540, 2.6)}
VIEW_FROM = {'sw': 'nl', 'zoom': 'sw', 'randstad': 'nl'}


def vt(view):
    cx, cy, s = VIEWS[view]
    return (W / 2 - cx * s, H / 2 - cy * s, s)


def map_pt(name, view):
    x, y = MAP['places'][name]
    tx, ty, s = vt(view)
    return x * s + tx, y * s + ty


# ---------------------------------------------------------------- layouts
class Scene:
    def __init__(s, i, sh, t0, t1):
        s.i, s.sh, s.t0, s.t1 = i, sh, t0, t1
        s.d = t1 - t0
        s.html = []
        s.js = []
        s.media = []   # (tag) los in de root

    def tw(s, code):
        s.js.append(code)

    def at(s, c):  # cue -> lokale tijd in scène (ten minste 0.2)
        return max(0.2, min(s.d - 0.3, cue(c, 0.05) - s.t0))


def cap_html(text, typ=None):
    if not text:
        return ''
    return f'<div class="cap"><i></i><span>{esc(text)}</span></div>'


def photo_layer(sc, img, f=(50, 50, 1.02, 1.10), dim=1.0, blur=0):
    fx, fy, s0, s1 = f
    style = f'transform-origin:{fx}% {fy}%;'
    filt = []
    if dim < 1: filt.append(f'brightness({dim})')
    if blur: filt.append(f'blur({blur}px)')
    if filt: style += 'filter:' + ' '.join(filt) + ';'
    sc.html.append(f'<div class="ph"><img class="kb" src="assets/img/{img}.jpg" style="{style}"></div>')
    sc.tw(f"tl.fromTo(q('.kb'),{{scale:{s0}}},{{scale:{s1},duration:D,ease:'sine.inOut',immediateRender:false}},T);")


def video_layer(sc, clip, dim=1.0, gate=True):
    f, i, o = SH.CLIP[clip]
    dur = min(sc.d, o - i)
    if sc.d > o - i + 0.05:
        print(f'  ! shot {sc.i}: clip {clip} ({o-i:.1f}s) korter dan shot ({sc.d:.1f}s) -> laatste frame blijft staan')
    vid = f'v{sc.i}'
    cin = sc.sh.get('cin', 0.0)
    sc.html.append(f'<video id="{vid}" class="clip vid{" gate" if gate else ""}" src="assets/clips/{clip}.mp4" '
                   f'data-start="{fr(sc.t0)}" data-duration="{fr(min(sc.d, o - i - cin))}" data-media-start="{cin}" '
                   f'data-track-index="2" muted playsinline></video>')
    if dim < 1:
        sc.html.append(f'<div class="dimmer" style="opacity:{1-dim:.2f}"></div>')


def L_photo(sc, p):
    photo_layer(sc, p['img'], p.get('f', (50, 50, 1.02, 1.10)))
    sc.html.append('<div class="shade-b"></div>' + cap_html(p.get('cap')))
    sc.tw("enter('.cap',{opacity:0,x:-20},.35);")


def L_stamp(sc, p):
    photo_layer(sc, p['img'], (30, 48, 1.18, 1.22), dim=0.55)
    sc.html.append(f'<div class="stampbox"><div class="stamp">{esc(p["word"])}</div><div class="stampsub">{esc(p["sub"])}</div></div>')
    sc.tw("tl.from(q('.stamp'),{scale:2.4,opacity:0,rotation:-14,duration:.22,ease:'power4.in',immediateRender:false},T+.05);"
          "tl.fromTo(q('.ph'),{x:0},{x:14,duration:.05,repeat:3,yoyo:true,immediateRender:false},T+.27);"
          "enter('.stampsub',{opacity:0,y:16},.45);")


def L_title(sc, p):
    if p.get('img'):
        photo_layer(sc, p['img'], p.get('f', (50, 50, 1.0, 1.06)), dim=0.42)
    elif p.get('clip'):
        video_layer(sc, p['clip'], dim=0.45)
    lines = ''.join(f'<div class="big tl{j}">{esc(l)}</div>' for j, l in enumerate(p['lines']))
    k = f'<div class="kicker">{esc(p["kicker"])}</div>' if p.get('kicker') else ''
    sc.html.append(f'<div class="shade-l"></div><div class="txt">{k}<div class="rule"></div>{lines}</div>')
    sc.tw("enter('.kicker',{opacity:0,y:18},.1);enter('.rule',{scaleX:0},.2);")
    if p.get('cue2'):
        sc.tw(f"enter('.tl0',{{opacity:0,y:40}},.18);enter('.tl1',{{opacity:0,y:40}},{sc.at(p['cue2'])});")
    else:
        sc.tw("enter('.big',{opacity:0,y:40,stagger:.14},.18);")


def L_name(sc, p):
    photo_layer(sc, p['img'], p.get('f', (50, 50, 1.05, 1.12)), dim=0.6)
    note = f'<div class="note">{esc(p["note"])}</div>' if p.get('note') else ''
    sc.html.append(f'<div class="shade-l"></div><div class="lower"><div class="kicker">{esc(p["role"])}</div>'
                   f'<div class="rule"></div><div class="big nm">{esc(p["name"])}</div>{note}</div>')
    sc.tw("enter('.nm',{opacity:0,x:-40},.15);enter('.kicker',{opacity:0,y:14},.3);enter('.rule',{scaleX:0},.25);enter('.note',{opacity:0},.6);")


def L_number(sc, p):
    photo_layer(sc, p['img'], p.get('f', (50, 50, 1.03, 1.10)), dim=0.38)
    sc.html.append(f'<div class="numbox"><div class="num">{esc(p["num"])}</div><div class="numlab">{esc(p["label"])}</div>'
                   f'<div class="numsub">{esc(p.get("sub",""))}</div></div>')
    digits = re.sub(r'[^0-9]', '', p['num'])
    if digits:
        sc.tw(f"(function(){{const el=q('.num')[0],o={{v:0}};tl.to(o,{{v:{int(digits)},duration:1.3,ease:'power2.out',"
              f"onUpdate(){{el.textContent=Math.round(o.v).toLocaleString('en-US')}},immediateRender:false}},T+.15);"
              f"tl.set(o,{{v:0,onComplete(){{el.textContent='0'}}}},T-.001);}})();")
    sc.tw("enter('.num',{opacity:0,scale:.92},.1);enter('.numlab',{opacity:0,y:20},.9);enter('.numsub',{opacity:0},1.3);")


def L_quote(sc, p):
    photo_layer(sc, p['img'], p.get('f', (50, 50, 1.04, 1.10)), dim=0.32, blur=3)
    sc.html.append(f'<div class="qbox"><div class="qtag">{esc(p.get("tag",""))}</div><div class="qmark">“</div>'
                   f'<div class="qt">{esc(p["text"])}</div><div class="rule"></div><div class="qwho">{esc(p["who"])}</div></div>')
    sc.tw("enter('.qtag',{opacity:0},.05);enter('.qmark',{opacity:0,y:-20},.08);enter('.qt',{opacity:0,y:24},.2);"
          "enter('.rule',{scaleX:0},.5);enter('.qwho',{opacity:0},.6);")


def L_doc(sc, p, news=False):
    items = ''.join(f'<div class="item it{j}"><div class="mark"></div><span>{esc(t)}</span></div>' for j, (t, c) in enumerate(p['items']))
    mast = 'EDITORIAL SUMMARY' if news else 'THE DUTCH ARCHAEOLOGIST'
    sc.html.append(f'<div class="paperbg"></div><div class="page{" news" if news else ""}"><div class="mast"><span>{mast}</span>'
                   f'<span>{esc(p["date"])}</span></div><h1>{esc(p["head"])}</h1>{items}<div class="footer">{esc(p["foot"])}</div></div>')
    sc.tw("enter('.page',{x:70,y:110,rotation:3.5,opacity:0,duration:.6});enter('.mast,h1,.footer',{opacity:0,y:12,stagger:.06},.12);")
    for j, (t, c) in enumerate(p['items']):
        a = sc.at(c)
        sc.tw(f"enter('.it{j}',{{opacity:0,y:14}},{a:.3f});tl.from(q('.it{j} .mark'),{{scaleX:0,duration:.5,ease:'power2.inOut',immediateRender:false}},T+{a+.15:.3f});")
    sc.tw("tl.fromTo(q('.page'),{scale:1},{scale:1.035,duration:D,ease:'none',immediateRender:false},T);")


def L_news(sc, p):
    L_doc(sc, p, news=True)


def L_split(sc, p):
    def col(c, cl):
        return f'<div class="col {cl}"><div class="yr">{esc(c[0])}</div><div class="ct">{esc(c[1])}</div><div class="cs">{esc(c[2])}</div></div>'
    sc.html.append(f'<div class="paperbg dark"></div><div class="split">{col(p["a"],"ca")}<div class="vdiv"></div>{col(p["b"],"cb")}</div>')
    b = sc.at(p['bat'])
    sc.tw(f"enter('.ca',{{opacity:0,x:-50}},.1);enter('.vdiv',{{scaleY:0}},.3);enter('.cb',{{opacity:0,x:50}},{b:.3f});"
          f"tl.to(q('.ca'),{{opacity:.45,duration:.4,immediateRender:false}},T+{b:.3f});")


def L_contrast(sc, p):
    if p.get('relief'):
        sc.html.append(f'<div class="ph"><img src="assets/img/relief_region.jpg" style="transform:scale(1.15)"><img src="assets/img/relief_region_below.png" style="opacity:.8;transform:scale(1.15)"></div><div class="dimmer" style="opacity:.55"></div>')
    else:
        sc.html.append('<div class="paperbg dark"></div>')
    sc.html.append(f'<div class="contr"><div class="c1"><div class="num">{esc(p["a"][0])}</div>'
                   f'<div class="numlab">{esc(p["a"][1])}</div></div><div class="neq">≠</div><div class="c2"><div class="num rust">{esc(p["b"][0])}</div>'
                   f'<div class="numlab">{esc(p["b"][1])}</div></div></div>')
    b = sc.at(p['bat'])
    sc.tw(f"enter('.c1',{{opacity:0,y:30}},.1);enter('.neq',{{opacity:0,scale:.5}},{b-.2:.3f});enter('.c2',{{opacity:0,y:30}},{b:.3f});")


def L_map(sc, p):
    view = p['view']
    fv = VIEW_FROM.get(view, view)
    tx0, ty0, s0 = vt(fv)
    tx1, ty1, s1 = vt(view)
    nl = MAP['paths']['Netherlands']
    others = ''.join(f'<path d="{d}" class="ctry"/>' for n, d in MAP['paths'].items() if n != 'Netherlands')
    rivers = ''.join(f'<path d="{d}" class="riv"/>' for d in MAP['rivers'])
    pins = ''
    for j, n in enumerate(p.get('pins', [])):
        x, y = map_pt(n, view)
        side = 'l' if (x > W * 0.62 or n in ('Rotterdam',)) else 'r'
        pins += (f'<div class="mpin mp{j}" style="left:{x-11:.0f}px;top:{y-11:.0f}px"></div>'
                 f'<div class="mlab ml{j} {side}" style="left:{x:.0f}px;top:{y:.0f}px">{esc(n)}</div>')
    region = f'<div class="region">{esc(p["region"])}</div>' if p.get('region') else ''
    big = (f'<div class="mapbig"><div class="num">{esc(p["big"])}</div><div class="numsub">{esc(p["bigsub"])}</div></div>'
           if p.get('big') else '')
    sc.html.append(f'<div class="sea"></div><svg class="mapsvg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                   f'<g class="cam" style="transform-origin:0 0">{others}<path d="{nl}" class="nl"/>{rivers}</g></svg>{pins}{region}{big}'
                   f'<div class="maphead">{esc(p["head"])}</div><div class="legend">MODERN BORDERS · LOCATIONS ONLY · NATURAL EARTH</div>')
    sc.tw(f"tl.fromTo(q('.cam'),{{x:{tx0:.1f},y:{ty0:.1f},scale:{s0}}},{{x:{tx1:.1f},y:{ty1:.1f},scale:{s1},duration:{min(2.2, sc.d*.5):.2f},ease:'power2.inOut',immediateRender:false}},T);")
    pa = min(2.0, sc.d * .5)
    sc.tw(f"enter('.maphead,.legend',{{opacity:0,y:16}},.1);enter('.mpin',{{opacity:0,scale:.3,stagger:.3}},{pa:.2f});"
          f"enter('.mlab',{{opacity:0,stagger:.3}},{pa+.1:.2f});enter('.region',{{opacity:0,y:20}},{pa:.2f});enter('.mapbig',{{opacity:0,y:30}},{pa+.4:.2f});")


def L_aerial(sc, p):
    a = p['img']
    iw, ih = img_size(a)
    dh = W * ih / iw
    oy = (H - dh) / 2
    labs = ''
    for j, (t, x, y) in enumerate(p['labels']):
        px, py = x / 100 * W, oy + y / 100 * dh
        pul = ' pulse' if p.get('pulse') == t else ''
        labs += f'<div class="apin ap{j}{pul}" style="left:{px-12:.0f}px;top:{py-12:.0f}px"></div><div class="alab al{j}" style="left:{px+24:.0f}px;top:{py-22:.0f}px">{esc(t)}</div>'
    arrow = ''
    if p.get('arrow'):
        (t0, x0, y0), (t1, x1, y1) = p['labels'][1], p['labels'][0]
        X0, Y0 = x0 / 100 * W - 60, oy + y0 / 100 * dh + 40
        X1, Y1 = x1 / 100 * W + 140, oy + y1 / 100 * dh + 70
        arrow = (f'<svg class="arr" width="{W}" height="{H}"><path d="M{X0:.0f} {Y0:.0f} Q{(X0+X1)/2:.0f} {min(Y0,Y1)+260:.0f} {X1:.0f} {Y1:.0f}" '
                 f'pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="110"/></svg>')
    big = (f'<div class="abig"><div class="num">{esc(p["big"])}</div><div class="numsub">{esc(p["bigsub"])}</div></div>' if p.get('big') else '')
    sc.html.append(f'<div class="aer"><img class="kb" src="assets/img/{a}.jpg" style="top:{oy:.0f}px;height:{dh:.0f}px;transform-origin:60% 45%">'
                   f'{labs}{arrow}</div><div class="shade-b"></div>{big}' + cap_html(p.get('cap')))
    sc.tw("tl.fromTo(q('.aer'),{scale:1.0},{scale:1.06,duration:D,ease:'sine.inOut',immediateRender:false,transformOrigin:'60% 45%'},T);"
          "enter('.apin',{opacity:0,scale:.3,stagger:.35},.4);enter('.alab',{opacity:0,x:-12,stagger:.35},.5);enter('.cap',{opacity:0},.3);"
          "enter('.abig',{opacity:0,y:30},1.1);")
    if arrow:
        sc.tw("tl.to(q('.arr path'),{strokeDashoffset:0,duration:1.6,ease:'power2.inOut'},T+1.2);")
    if p.get('pulse'):
        sc.tw("tl.fromTo(q('.pulse'),{boxShadow:'0 0 0 0px rgba(211,99,64,.9)'},{boxShadow:'0 0 0 46px rgba(211,99,64,0)',duration:1.1,repeat:Math.max(0,Math.floor(D/1.1)-1),ease:'power1.out',immediateRender:false},T+.9);")


def L_gauge(sc, p):
    drop = p.get('drop')
    photo_layer(sc, 'krimpen53' if not drop else 'oud_ijssel', (50, 50, 1.04, 1.1), dim=0.3)
    ticks = ''.join(f'<div class="tick" style="bottom:{j*60}px"><span>{"" if j%2 else j//2}</span></div>' for j in range(15))
    sc.html.append(f'<div class="gauge"><div class="water"></div>{ticks}<div class="hiline"><span>PREVIOUS HIGH TIDE</span></div></div>'
                   f'<div class="gtxt"><div class="kicker">{"1 FEBRUARY 1953 · MORNING" if drop else "31 JANUARY 1953 · 9 PM"}</div><div class="rule"></div>'
                   f'<div class="big">{"A FEW CENTIMETRES" if drop else "AT LOW TIDE"}</div><div class="gsub">{"The Ouderkerk breach lets water out of the river" if drop else "the river already stood higher than at the previous high tide"}</div>'
                   f'<div class="note">SCHEMATIC</div></div>')
    if drop:
        sc.tw("tl.fromTo(q('.water'),{height:700},{height:672,duration:2.2,ease:'power2.inOut',immediateRender:false},T+.8);")
    else:
        sc.tw("tl.fromTo(q('.water'),{height:300},{height:700,duration:Math.min(D-.5,4),ease:'power1.inOut',immediateRender:false},T+.2);")
    sc.tw("enter('.gauge',{opacity:0,x:-40},.0);enter('.gtxt>*',{opacity:0,y:18,stagger:.12},.3);")


def L_profile(sc, p):
    deep = p.get('deep')
    # rivier links, dijk midden, polder rechts tot -6,74; verticaal overdreven
    sea_y = 430
    sc.html.append(f'''<div class="paperbg dark"></div><svg class="prof" width="{W}" height="{H}">
<line x1="80" y1="{sea_y}" x2="1840" y2="{sea_y}" class="nap"/>
<path class="riv" d="M80 {sea_y-70} L620 {sea_y-70} L690 360 L80 360 Z" />
<path class="rivw" d="M80 {sea_y-70} L655 {sea_y-70} L 655 760 L80 760 Z"/>
<path class="dike" d="M560 760 L760 300 L860 300 L1060 760 Z"/>
<path class="land" d="M1000 640 L1840 900 L1840 1000 L1000 1000 Z"/>
<line x1="1500" y1="{sea_y}" x2="1500" y2="800" class="depth"/>
</svg>
<div class="plab" style="left:100px;top:270px">RIVER · STORM SURGE</div>
<div class="plab" style="left:900px;top:240px">THE DIKE</div>
<div class="plab" style="left:1590px;top:{sea_y-46}px">SEA LEVEL (NAP 0 m)</div>
<div class="pbig" style="left:1530px;top:590px">−6.74 m</div>
<div class="plab small" style="left:1530px;top:740px">{'ZUIDPLASPOLDER · THE LOWEST POINT IN THE NETHERLANDS' if deep else 'THE LOWEST LAND IN THE NETHERLANDS'}</div>
<div class="legend">SCHEMATIC · NOT TO SCALE</div>''')
    sc.tw("enter('.dike',{opacity:0,y:40},.05);enter('.rivw,.riv',{opacity:0},.2);enter('.land',{opacity:0,x:60},.45);"
          "enter('.nap',{opacity:0},.6);enter('.depth',{scaleY:0,transformOrigin:'50% 0%'},.9);enter('.plab,.pbig,.legend',{opacity:0,y:12,stagger:.12},.5);")
    if deep:
        sc.tw("tl.fromTo(q('.prof'),{x:0},{x:-60,duration:D,ease:'sine.inOut',immediateRender:false},T);")


def L_scale(sc, p):
    big = p['mode'] == 'big'
    k = 22 if big else 42
    ship, gap = 17.86 * k, 15 * k
    cx = W / 2
    gy = 640
    parts = [f'<div class="paperbg dark"></div><svg class="scl" width="{W}" height="{H}">',
             f'<line x1="80" y1="{gy}" x2="{cx-gap/2:.0f}" y2="{gy}" class="dk"/><line x1="{cx+gap/2:.0f}" y1="{gy}" x2="1840" y2="{gy}" class="dk"/>',
             f'<rect class="gapr" x="{cx-gap/2:.0f}" y="{gy-10}" width="{gap:.0f}" height="20"/>',
             f'<rect class="ship" x="{cx-ship/2:.0f}" y="{gy-230}" width="{ship:.0f}" height="{3.3*k:.0f}" rx="{1.6*k:.0f}"/>']
    if big:
        L = 38 * k
        parts.append(f'<rect class="bigs b1" x="{cx-L/2:.0f}" y="{gy-400}" width="{L:.0f}" height="{6.5*k:.0f}" rx="40"/>')
        parts.append(f'<rect class="bigs b2" x="{cx-L/2:.0f}" y="{gy-560}" width="{L:.0f}" height="{6.5*k:.0f}" rx="40"/>')
    parts.append('</svg>')
    parts.append(f'<div class="slab sl1" style="left:{cx-ship/2:.0f}px;top:{gy-285}px">TWEE GEBROEDERS · 17.86 m</div>')
    parts.append(f'<div class="slab sl2 rustc" style="left:{cx-gap/2:.0f}px;top:{gy+30}px">BREACH · ABOUT 15 m (MOST ACCOUNTS)</div>')
    if big:
        parts.append(f'<div class="slab sl3" style="left:{cx-19*k:.0f}px;top:{gy-610}px">TWO LARGER SHIPS · ABOUT 38 m EACH</div>')
    parts.append('<div class="legend">TOP VIEW · TO SCALE · OFFICIAL 1961 REPORT MEASURED THE GAP AT 6.75 m</div>')
    sc.html.append(''.join(parts))
    sc.tw("enter('.dk,.gapr',{opacity:0},.0);enter('.sl2',{opacity:0},.3);enter('.ship',{opacity:0,y:-60},.5);enter('.sl1',{opacity:0},.7);enter('.legend',{opacity:0},.9);")
    if big:
        sc.tw("enter('.bigs',{opacity:0,y:-40,stagger:.2},.1);enter('.sl3',{opacity:0},.4);")


def L_topview(sc, p):
    ph = p['phase']
    k = 20
    L, Wd = 17.86 * k, 3.3 * k
    gx0, gx1 = 960 - 7.5 * k, 960 + 7.5 * k
    dy = 600  # dijkteen buitenzijde
    bowx = gx0 - 1.4 * k
    pre = {1: -64, 2: -64, 3: 0}[ph]
    post = {1: -64, 2: 0, 3: 0}[ph]
    sc.html.append(f'''<div class="tvbg"></div><svg class="tv" width="{W}" height="{H}">
<defs><pattern id="wv{sc.i}" width="60" height="24" patternUnits="userSpaceOnUse"><path d="M0 12 Q15 4 30 12 T60 12" class="wave"/></pattern></defs>
<rect x="0" y="0" width="{W}" height="{dy}" class="river"/><rect class="waves" x="0" y="0" width="{W}" height="{dy}" fill="url(#wv{sc.i})"/>
<rect x="0" y="{dy}" width="{gx0}" height="120" class="dikeb"/><rect x="{gx1}" y="{dy}" width="{W-gx1}" height="120" class="dikeb"/>
<rect x="{gx0}" y="{dy}" width="{gx1-gx0}" height="120" class="gapw"/>
<rect x="0" y="{dy+120}" width="{W}" height="{H-dy-120}" class="polder"/>
<g class="flow">{''.join(f'<path d="M{gx0+30+j*55} {dy-40} L{gx0+30+j*55} {dy+260}" class="fl"/>' for j in range(6))}</g>
<g class="shipg" style="transform-origin:{bowx}px {dy-Wd/2-4}px"><rect x="{bowx}" y="{dy-Wd-4}" width="{L}" height="{Wd}" rx="{Wd/2}" class="hull"/>
<rect x="{bowx+L-70}" y="{dy-Wd+8}" width="40" height="{Wd-24}" class="wheel"/></g>
<line class="rope" x1="{bowx+4}" y1="{dy-Wd/2-4}" x2="{bowx-60}" y2="{dy+60}"/>
{'<g class="churn">' + ''.join(f'<circle cx="{bowx+L+12+j*16}" cy="{dy-40-((j*37)%60)}" r="{6+j%3*3}" class="foam"/>' for j in range(7)) + '</g>' if ph==3 else ''}
{'<rect class="row" x="'+str(bowx+L-40)+'" y="'+str(dy-Wd-70)+'" width="70" height="26" rx="13"/>' if ph==3 else ''}
{'<g class="bags">' + ''.join(f'<rect x="{gx0+12+(j%9)*30}" y="{dy+8+(j//9)*26}" width="26" height="20" rx="6" class="bag"/>' for j in range(36)) + '</g>' if ph==3 else ''}
</svg>
<div class="tvlab" style="left:80px;top:60px">HOLLANDSE IJSSEL</div>
<div class="tvlab" style="left:80px;top:{dy+140}px">POLDER · NIEUWERKERK SIDE</div>
<div class="tvlab rustc" style="left:{gx0}px;top:{dy+128}px">BREACH</div>
<div class="legend">RECONSTRUCTION · BASED ON EVEGROEN’S ACCOUNT · TOP VIEW</div>''')
    sc.tw("tl.fromTo(q('.waves'),{x:0},{x:-60*Math.ceil(D),duration:D,ease:'none',immediateRender:false},T);")
    sc.tw("tl.fromTo(q('.fl'),{strokeDashoffset:0},{strokeDashoffset:-%d,duration:D,ease:'none',immediateRender:false},T);" % int(120 * sc.d))
    sc.tw("enter('.tvlab,.legend',{opacity:0},.1);")
    if ph == 1:
        sc.tw(f"tl.fromTo(q('.shipg'),{{x:-520,y:-260,rotation:-40}},{{x:0,y:0,rotation:{pre},duration:Math.min(2.6,D-.6),ease:'power2.out',immediateRender:false}},T+.1);")
        sc.tw("enter('.rope',{opacity:0},Math.min(2.8,D-.4));")
    elif ph == 2:
        sc.tw(f"tl.fromTo(q('.shipg'),{{rotation:{pre}}},{{rotation:{post},duration:Math.min(3.0,D-.3),ease:'power3.in',immediateRender:false}},T+.3);")
        sc.tw("tl.to(q('.flow'),{opacity:.25,duration:.4},T+Math.min(3.0,D-.3));")
    else:
        sc.tw("tl.set(q('.flow'),{opacity:.15},T);")
        sc.tw("tl.fromTo(q('.foam'),{scale:.4,opacity:.9},{scale:1.6,opacity:0,duration:.6,stagger:.08,repeat:2,immediateRender:false,transformOrigin:'50% 50%'},T+.1);")
        sc.tw("tl.fromTo(q('.row'),{x:0,y:0},{x:-160,y:-120,duration:2.5,ease:'sine.out',immediateRender:false},T+.4);")
        sc.tw("enter('.bag',{opacity:0,scale:.5,stagger:.06},Math.max(.4,D-2.6));")


def L_clock(sc, p):
    if p.get('img'):
        photo_layer(sc, p['img'], p.get('f', (50, 50, 1.04, 1.12)), dim=0.38)
    elif p.get('clip'):
        sc.html.append('<div class="filmbg"></div>'); video_layer(sc, p['clip'], dim=0.4, gate=False)
    else:
        sc.html.append('<div class="paperbg dark"></div>')
    sc.html.append(f'<div class="clock"><div class="kicker">{esc(p["date"])}</div>'
                   f'<div class="ctime">{esc(p["time"])}</div><div class="rule"></div><div class="csub">{esc(p["sub"])}</div></div>')
    sc.tw("enter('.ctime',{opacity:0,scale:1.08},.05);enter('.kicker',{opacity:0},.2);enter('.rule',{scaleX:0},.3);enter('.csub',{opacity:0,y:14},.45);")


def L_black(sc, p):
    t = f'<div class="blk">{esc(p["text"])}</div>' if p.get('text') else ''
    sc.html.append(f'<div class="blackbg"></div>{t}')
    if t:
        sc.tw("enter('.blk',{opacity:0,letterSpacing:'30px'},.15);")


def L_book(sc, p):
    a = p['img']
    iw, ih = img_size(a)
    ph = 1000
    pw = ph * iw / ih
    left, top = (W - pw) / 2, 40
    mark = ''
    if p.get('mark'):
        x, y, w, h = p['mark']
        mark = f'<div class="bmark" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"></div>'
    sc.html.append(f'<div class="paperbg dark"></div><div class="bookpage" style="left:{left:.0f}px;top:{top}px;width:{pw:.0f}px;height:{ph}px">'
                   f'<img src="assets/img/{a}.jpg">{mark}</div><div class="shade-b"></div>' + cap_html(p.get('cap')))
    sc.tw("enter('.bookpage',{opacity:0,y:60,rotation:2},.0);enter('.cap',{opacity:0},.4);")
    if p.get('mark'):
        x, y, w, h = p['mark']
        ma = sc.at(p['markat'])
        sc.tw(f"tl.from(q('.bmark'),{{scaleX:0,transformOrigin:'0% 50%',duration:.6,ease:'power2.inOut',immediateRender:false}},T+{ma:.2f});"
              f"tl.to(q('.bookpage'),{{scale:1.55,transformOrigin:'{x+w/2}% {y+h/2}%',duration:{max(1.0, sc.d-ma-.2):.2f},ease:'sine.inOut'}},T+{max(.3, ma-.6):.2f});")
    else:
        sc.tw("tl.fromTo(q('.bookpage'),{scale:1},{scale:1.06,duration:D,ease:'sine.inOut',immediateRender:false},T);")


def L_film(sc, p):
    sc.html.append('<div class="filmbg"><div class="perf l"></div><div class="perf r"></div></div>')
    video_layer(sc, p['clip'])
    sc.html.append('<div class="shade-b"></div>' + cap_html(p.get('cap')))
    sc.tw("enter('.cap',{opacity:0},.35);tl.fromTo(q('.perf'),{backgroundPositionY:0},{backgroundPositionY:-240*Math.ceil(D),duration:D,ease:'none',immediateRender:false},T);")


def L_end(sc, p):
    cards = ''.join(f'<div class="ecard ec{j}"><div class="ename">{esc(n)}</div><div class="erole">{esc(r)}</div></div>'
                    for j, (n, r) in enumerate(zip(p['names'], p['roles'])))
    sc.html.append(f'<div class="paperbg dark"></div><div class="endq">{esc(p["q"])}</div><div class="egrid">{cards}</div>'
                   '<div class="ecta">Tell me in the comments</div>')
    sc.tw("enter('.endq',{opacity:0,y:20},.1);")
    for j, c in enumerate(p['cues']):
        sc.tw(f"enter('.ec{j}',{{opacity:0,y:30}},{sc.at(c):.2f});")
    sc.tw(f"enter('.ecta',{{opacity:0}},{sc.at((133,0)):.2f});")


def L_endscreen(sc, p):
    sc.html.append('<div class="paperbg dark"></div><div class="es"><div class="esk">For more stories from Dutch history</div>'
                   '<div class="big">THE DUTCH</div><div class="big">ARCHAEOLOGIST</div><div class="rule"></div>'
                   '<div class="esk">Subscribe · dutcharcheo.com</div></div>')
    sc.tw("enter('.es>*',{opacity:0,y:24,stagger:.12},.3);")


# ---------------------------------------------------------------- cinematografische uitleg (standaard TDA-Dijk-Visuals-V2)
def _ann_svg(sc, anns, cw, ch):
    """annotaties als vectoren in de camera-container (bewegen mee met het beeld)"""
    g = [f'<svg class="ann" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">']
    js = []
    for j, a in enumerate(anns):
        t = a['type']; cls = f'a{j}' + (' rust' if a.get('rust') else '')
        at = sc.at(a['at']) if 'at' in a else 0.4 + j * .5
        if t == 'dim':   # maatlijn met eindstrepen
            x1, x2, y = a['x1'], a['x2'], a['y']
            g.append(f'<g class="{cls}"><path d="M{x1} {y-30}v60M{x1} {y}H{x2}M{x2} {y-30}v60"/>'
                     + (f'<text x="{(x1+x2)/2}" y="{y + a.get("ty", -54)}">{esc(a["label"])}</text>' if a.get('label') else '')
                     + (f'<text class="bigt" x="{(x1+x2)/2}" y="{y + a.get("by", -120)}">{esc(a["big"])}</text>' if a.get('big') else '') + '</g>')
        elif t == 'hline':
            x1, x2, y = a['x1'], a['x2'], a['y']
            dash = ' class="dash"' if a.get('dashed') else ''
            g.append(f'<g class="{cls}"><path{dash} d="M{x1} {y}H{x2}"/><text class="lt" x="{x1+12}" y="{y-18}">{esc(a.get("label",""))}</text></g>')
            if a.get('to') is not None:
                js.append(f"tl.fromTo(q('.a{j}'),{{y:0}},{{y:{a['to']-y},duration:{a.get('dur',2.0)},ease:'power2.inOut',immediateRender:false}},T+{at+.9:.2f});")
        elif t == 'path':
            g.append(f'<g class="{cls}"><path d="{a["d"]}" stroke-linecap="round"/>'
                     + (f'<path d="{a["head"]}"/>' if a.get('head') else '') + '</g>')
        elif t == 'text':
            g.append(f'<g class="{cls}">' + (f'<text x="{a["x"]}" y="{a["y"]}">{esc(a["label"])}</text>' if a.get('label') else '')
                     + (f'<text class="bigt" x="{a["x"]}" y="{a["y"]+a.get("by",112)}">{esc(a["big"])}</text>' if a.get('big') else '') + '</g>')
        elif t == 'pin':
            g.append(f'<g class="{cls} pin"><circle cx="{a["x"]}" cy="{a["y"]}" r="{a.get("r",12)}"/>'
                     f'<text class="pt" x="{a["x"] + (24 if a.get("side","r")=="r" else -24)}" y="{a["y"]+12}" style="text-anchor:{"start" if a.get("side","r")=="r" else "end"}">{esc(a["label"])}</text></g>')
        js.append(f"(function(){{for(const p of q('.a{j} path')){{let l=p.getTotalLength()||1000;"
                  f"tl.fromTo(p,{{strokeDasharray:l,strokeDashoffset:l}},{{strokeDashoffset:0,duration:.85,ease:'power2.inOut',immediateRender:false}},T+{at:.2f});"
                  f"tl.set(p,{{strokeDasharray:p.classList.contains('dash')?'18 14':'none'}},T+{at+.86:.2f});}}}})();")
        js.append(f"enter('.a{j} text',{{opacity:0,y:18,duration:.55,stagger:.15}},{at+.33:.2f});enter('.a{j} circle',{{opacity:0,scale:.3,transformOrigin:'50% 50%'}},{at:.2f});")
    g.append('</svg>')
    sc.tw(''.join(js))
    return ''.join(g)


def L_recon(sc, p):
    img = p['img']
    fx, fy, s0, s1 = p.get('cam', (50, 50, 1.06, 1.0))
    bg = f'<div class="ph"><img src="assets/img/{img}_blur.jpg" style="filter:brightness(.28) blur(6px);transform:scale(1.1)"></div>' if min(s0, s1) < 1 else ''
    small = ' small' if min(s0, s1) < 1 else ''
    if p.get('clip'):
        f, i, o = SH.CLIP[p['clip']][:3]
        media = (f'<video id="v{sc.i}" class="clip rimg" src="assets/clips/{p["clip"]}.mp4" data-start="{fr(sc.t0)}" '
                 f'data-duration="{fr(min(sc.d, o - i))}" data-media-start="0" data-track-index="2" muted playsinline></video>')
    else:
        media = f'<img class="rimg" src="assets/img/{img}.jpg">'
    sc.html.append(f'{bg}<div class="cam{small}" style="transform-origin:{fx}% {fy}%">{media}'
                   f'<i class="grad"></i>{_ann_svg(sc, p["ann"], 1920, 1080)}</div>'
                   f'<div class="rfoot">{esc(p.get("foot", "RECONSTRUCTION · ILLUSTRATIVE · NOT AN ARCHIVE IMAGE"))}</div>')
    sc.tw(f"tl.fromTo(q('.cam'),{{scale:{s0}}},{{scale:{s1},duration:D,ease:'sine.inOut',immediateRender:false}},T);enter('.rfoot',{{opacity:0}},.3);")
    if p.get('annzoom'):   # maatlijnen volgen de camerabeweging in een gegenereerde video
        ox, oy, se = p['annzoom']
        sc.tw(f"tl.set(q('.ann'),{{transformOrigin:'{ox}% {oy}%'}},T);tl.fromTo(q('.ann'),{{scale:1}},{{scale:{se},duration:D,ease:'none',immediateRender:false}},T);")
    if p.get('shake'):
        a = sc.at(p['shake'])
        sc.tw(f"tl.fromTo(q('.cam'),{{x:0,y:0}},{{x:9,y:-6,duration:.05,repeat:5,yoyo:true,immediateRender:false}},T+{a:.2f});")


RELIEF = json.load(open(os.path.join(B, 'relief.json')))


def L_relief(sc, p):
    m = p['map']; meta = RELIEF[m]
    iw, ih = meta['size']
    cw = 1920 if m == 'region' else 1920
    ch = round(cw * ih / iw)
    def tf(v):
        cx, cy, s = v
        return (960 - cx * cw * s, 540 - cy * ch * s, s)
    (x0, y0, s0), (x1, y1, s1) = tf(p['from']), tf(p['to'])
    anns = []
    for j, pn in enumerate(p.get('pins', [])):
        n, side = (pn if isinstance(pn, (list, tuple)) else (pn, 'r'))[:2]
        at = pn[2] if isinstance(pn, (list, tuple)) and len(pn) > 2 else None
        px, py = meta['places'][n]
        a = dict(type='pin', x=round(px * cw), y=round(py * ch), label=n.replace(' (monument)', ''), side=side, r=round(11 / max(s1, .5)))
        if at is not None: a['at'] = at
        anns.append(a)
    for a in p.get('ann', []):
        anns.append(a)
    svg = _ann_svg(sc, anns, cw, ch)
    below = f'<img class="below" src="assets/img/relief_{m}_below.png" style="width:{cw}px;height:{ch}px">'
    sc.html.append(f'<div class="sea2"></div><div class="cam" style="width:{cw}px;height:{ch}px;transform-origin:0 0">'
                   f'<img class="rimg" src="assets/img/relief_{m}.jpg" style="width:{cw}px;height:{ch}px">{below}{svg}</div>'
                   f'<div class="haze"></div>'
                   + (f'<div class="maphead">{esc(p["head"])}</div>' if p.get('head') else '')
                   + (f'<div class="rbig"><div class="num">{esc(p["big"])}</div><div class="numsub">{esc(p.get("bigsub",""))}</div></div>' if p.get('big') else '')
                   + f'<div class="rfoot">{esc(p.get("foot", "ELEVATION: AHN (PDOK, CC0) · MODERN DATA · LOCATIONS ONLY"))}</div>')
    dur = p.get('camdur', None)
    sc.tw(f"tl.fromTo(q('.cam'),{{x:{x0:.1f},y:{y0:.1f},scale:{s0}}},{{x:{x1:.1f},y:{y1:.1f},scale:{s1},duration:{dur or 'D'},ease:'{p.get('ease','sine.inOut')}',immediateRender:false}},T);")
    if p.get('reveal') is not None:
        ra = sc.at(p['reveal'])
        sc.tw(f"tl.set(q('.below'),{{opacity:0}},T);tl.to(q('.below'),{{opacity:.9,duration:1.4,ease:'sine.inOut'}},T+{ra:.2f});")
        sc.html.append('<div class="key"><i></i>BELOW SEA LEVEL (NAP)</div>')
        sc.tw(f"enter('.key',{{opacity:0,x:-14}},{ra+.4:.2f});")
    elif p.get('below'):
        sc.tw("tl.set(q('.below'),{opacity:.85},T);")
        sc.html.append('<div class="key"><i></i>BELOW SEA LEVEL (NAP)</div>')
    else:
        sc.tw("tl.set(q('.below'),{opacity:0},T);")
    sc.tw("enter('.maphead,.rfoot',{opacity:0,y:14},.15);enter('.rbig',{opacity:0,y:26},%s);" % (sc.at(p['bigat']) if p.get('bigat') else 1.0))


LAYOUTS = {k[2:]: v for k, v in globals().items() if k.startswith('L_')}

CSS = open(os.path.join(HERE, 'film.css')).read()


def build(t_from=0.0, t_to=None):
    t_to = t_to or FILM_END
    starts = [fr(0.0 if i == 0 else cue(s['at'])) for i, s in enumerate(SH.S)]
    ends = starts[1:] + [FILM_END]
    scenes = []
    for i, (sh, t0, t1) in enumerate(zip(SH.S, starts, ends)):
        if t1 - t0 < 0.4:
            print(f'  ! shot {i} te kort: {t1-t0:.2f}s')
        sc = Scene(i, sh, t0, t1)
        LAYOUTS[sh['L']](sc, sh)
        scenes.append(sc)
    win = [s for s in scenes if s.t1 > t_from and s.t0 < t_to]
    body, media, js = [], [], []
    for sc in win:
        fx = sc.sh.get('fx', '')
        drift = sc.sh['L'] not in ('photo', 'aerial', 'film', 'map', 'topview', 'book', 'recon', 'relief')
        inner = ''.join(sc.html)
        if drift:
            inner = '<div class="drift">' + inner + '</div>'
        body.append(f'<section class="scene s-{sc.sh["L"]}" id="sc{sc.i}">' + inner +
                    ('<div class="leak"></div>' if fx == 'leak' else '') + '<div class="flash"></div></section>')
        media += sc.media
        dj = "tl.fromTo(q('.drift'),{scale:1},{scale:1.035,duration:D,ease:'none',immediateRender:false},T);" if drift else ''
        js.append(f"S({sc.t0},{sc.t1},'sc{sc.i}','{fx}',function(T,D,q,enter){{" + ''.join(sc.js) + dj + "});")
    dur = round(t_to - t_from, 3) if (t_from or t_to != FILM_END) else FILM_END
    shift = t_from
    out = f'''<!DOCTYPE html><html><head><meta charset="UTF-8"><script src="assets/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="stage" data-composition-id="film" data-width="{W}" data-height="{H}" data-start="0" data-duration="{dur}">
{''.join(body)}
{''.join(media)}
</div>
<script>
const SHIFT={shift};const tl=gsap.timeline({{paused:true}});
function S(t0,t1,id,fx,fn){{const a=document.getElementById(id),T=t0-SHIFT,D=t1-t0;
 const q=s=>[...a.querySelectorAll(s)];
 function enter(s,x,d=0){{const e=q(s);if(e.length)tl.from(e,{{ease:'power3.out',duration:.6,immediateRender:false,...x}},T+d)}}
 tl.set(a,{{visibility:'visible'}},Math.max(0,T)).set(a,{{visibility:'hidden'}},T+D);
 fn(T,D,q,enter);
 if(fx=='leak')tl.fromTo(q('.leak'),{{opacity:.75,x:0}},{{opacity:0,x:-260,duration:.45,ease:'power2.out',immediateRender:false}},T);
 if(fx=='flash')tl.fromTo(q('.flash'),{{opacity:.9}},{{opacity:0,duration:.18,immediateRender:false}},T);
 if(fx=='projector'){{tl.fromTo(q('.flash'),{{opacity:.8}},{{opacity:0,duration:.08,immediateRender:false}},T);
   tl.fromTo(q('.flash'),{{opacity:.35}},{{opacity:0,duration:.06,immediateRender:false}},T+.16);}}
}}
{chr(10).join(js)}
tl.set({{}},{{}},{dur});
window.__timelines=window.__timelines||{{}};window.__timelines['film']=tl;
</script></body></html>'''
    open(f'{B}/index.html', 'w').write(out)
    # media data-start corrigeren voor venster
    if shift:
        s = open(f'{B}/index.html').read()
        s = re.sub(r'data-start="([0-9.]+)" data-duration="([0-9.]+)" data-media-start="([0-9.]+)"',
                   lambda m: (lambda st, du, ms: f'data-start="{max(0,st-shift):.4f}" data-duration="{du - max(0, shift-st):.4f}" data-media-start="{ms + max(0, shift-st):.4f}"')(float(m[1]), float(m[2]), float(m[3])), s)
        open(f'{B}/index.html', 'w').write(s)
    return scenes


def tc(t):
    f = round(t * FPS)
    return f'{f//(FPS*60):02d}:{(f//FPS)%60:02d}:{f%FPS:02d}'


def write_lists(scenes):
    with open(os.path.join(HERE, 'Shotlijst.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['nr', 'film_in', 'film_uit_excl', 'duur_s', 'layout', 'gesproken_woorden', 'beeldbestand', 'bron_in', 'bron_uit', 'type', 'beweging', 'tekst_in_beeld', 'geluid', 'bronnr'])
        for sc in scenes:
            sh = sc.sh
            spoken = ' '.join(x[2] for x in words if sc.t0 - OFF <= x[0] < sc.t1 - OFF)
            f = ''
            bi = bo = ''
            if sh.get('img'):
                f = 'media/raw/' + SH.IMG.get(sh['img'], '../recon/' + sh['img'].replace('recon_', 'recon_') + '.png')
            if sh.get('clip'):
                cf, i, o = SH.CLIP[sh['clip']]
                cin = sh.get('cin', 0)
                f = 'media/footage/' + cf
                bi, bo = f'{i+cin:.2f}', f'{min(o, i+cin+sc.d):.2f}'
            mv = {'photo': 'zoom %s→%s naar %s%%,%s%%' % (sh.get('f', (50, 50, 1.02, 1.1))[2], sh.get('f', (50, 50, 1.02, 1.1))[3], sh.get('f', (50, 50))[0], sh.get('f', (50, 50))[1])}.get(sh['L'], 'GSAP-animatie')
            txt = ' / '.join(str(x) for x in [sh.get('cap'), sh.get('name'), sh.get('role'), sh.get('num'), sh.get('label'), sh.get('text'), sh.get('head'), sh.get('word')] + list(sh.get('lines', [])) if x)
            w.writerow([sc.i + 1, tc(sc.t0), tc(sc.t1), f'{sc.d:.2f}', sh['L'], spoken, f, bi, bo, sh.get('typ', ''), mv, txt, sh.get('sfx', ''), sh.get('src', '')])
    with open(os.path.join(HERE, 'Placement.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['Number', 'Film in (mm:ss:ff)', 'Film out exclusive', 'Layout', 'Text'])
        for sc in scenes:
            if sc.sh['L'] not in ('photo', 'film'):
                sh = sc.sh
                txt = ' / '.join(str(x) for x in [sh.get('name'), sh.get('num'), sh.get('head'), sh.get('text'), sh.get('time'), sh.get('word')] + list(sh.get('lines', [])) if x)
                w.writerow([sc.i + 1, tc(sc.t0), tc(sc.t1), sh['L'], txt])


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--assets' in a:
        make_assets()
    tf = float(a[a.index('--from') + 1]) if '--from' in a else 0.0
    tt = float(a[a.index('--to') + 1]) if '--to' in a else None
    sc = build(tf, tt)
    write_lists(sc)
    print(f'{len(sc)} shots, film {FILM_END:.2f}s ({FILM_END/60:.2f} min); venster {tf}–{tt or FILM_END}')
