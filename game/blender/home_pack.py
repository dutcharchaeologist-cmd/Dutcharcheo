"""Leaves the picture coordinates out of home.glb where a material has no picture (a tenth of the file). Usage: python home_pack.py <packed.glb>"""
import sys, json, struct
from home_kit import FLAT
f = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; j = json.loads(f[20:20 + n]); B = f[28 + n:]; out = bytearray(); acc = []; CT = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; views = []
def put(a, idx):
    """Copies one row of numbers to the new file; numbers of a point start at multiples of four."""
    x = dict(j['accessors'][a]); v = j['bufferViews'][x['bufferView']]; e = CT[x['componentType']] * NC[x['type']]; st = v.get('byteStride') or e; o = v.get('byteOffset', 0) + x.get('byteOffset', 0); to = e if idx else (e + 3) // 4 * 4
    while len(out) % 4: out.append(0)
    w = dict(buffer=0, byteOffset=len(out), target=34963 if idx else 34962)
    for i in range(x['count']): out.extend(B[o + i * st:o + i * st + e]); out.extend(b'\0' * (to - e))
    w['byteLength'] = len(out) - w['byteOffset']
    if not idx: w['byteStride'] = to
    x.pop('byteOffset', None); x['bufferView'] = len(views); views.append(w); acc.append(x); return len(acc) - 1
for m in j['meshes']:
    m.pop('name', None)
    for p in m['primitives']:
        if j['materials'][p['material']]['name'] in FLAT: p['attributes'].pop('TEXCOORD_0', None)
        p['attributes'] = {k: put(a, False) for k, a in p['attributes'].items()}; p['indices'] = put(p['indices'], True)
j['accessors'], j['bufferViews'], j['buffers'] = acc, views, [dict(byteLength=len(out))]; j['materials'] = [dict(name=m['name']) for m in j['materials']]
for a in acc:
    if a['type'] != 'VEC3' or a['componentType'] != 5122: a.pop('min', None); a.pop('max', None)
while len(out) % 4: out.append(0)
s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); open(sys.argv[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(out)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)); print(len(f) // 1024, '->', (28 + len(s) + len(out)) // 1024, 'KB')
