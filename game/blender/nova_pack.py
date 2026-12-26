"""Leaves the picture coordinates out of nova.glb where a material has no picture (a tenth of the file). Usage: python nova_pack.py <packed.glb>"""
import sys, json, struct
from nova_kit import FLAT
f = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; j = json.loads(f[20:20 + n]); B = f[28 + n:]; acc = []; CT = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; part = {}
def put(a, idx):
    """Copies one row of numbers. All rows with the same step share one block, which keeps the list of contents short."""
    x = dict(j['accessors'][a]); v = j['bufferViews'][x['bufferView']]; e = CT[x['componentType']] * NC[x['type']]; st = v.get('byteStride') or e; o = v.get('byteOffset', 0) + x.get('byteOffset', 0); to = e if idx else (e + 3) // 4 * 4; k = (idx, to); out = part.setdefault(k, bytearray())
    while len(out) % 4: out.append(0)
    x['byteOffset'] = len(out); x['bufferView'] = k
    for i in range(x['count']): out.extend(B[o + i * st:o + i * st + e]); out.extend(b'\0' * (to - e))
    acc.append(x); return len(acc) - 1
def half(a):
    """Picture coordinates between -1 and 1 in half the room."""
    x = j['accessors'][a]; v = j['bufferViews'][x['bufferView']]; st = v.get('byteStride') or 8; o = v.get('byteOffset', 0) + x.get('byteOffset', 0)
    if x['componentType'] != 5126: return put(a, False)
    q = [struct.unpack_from('<2f', B, o + i * st) for i in range(x['count'])]
    if max(abs(c) for w in q for c in w) > 1: return put(a, False)
    k = (False, 4); out = part.setdefault(k, bytearray()); x = dict(x, byteOffset=len(out), bufferView=k, componentType=5122, normalized=True); out.extend(b''.join(struct.pack('<2h', *(round(c * 32767) for c in w)) for w in q)); acc.append(x); return len(acc) - 1
for m in j['meshes']:
    m.pop('name', None)
    for p in m['primitives']:
        if j['materials'][p['material']]['name'] in FLAT: p['attributes'].pop('TEXCOORD_0', None)
        p['attributes'] = {k: half(a) if k == 'TEXCOORD_0' else put(a, False) for k, a in p['attributes'].items()}; p['indices'] = put(p['indices'], True)
out, views, at = bytearray(), [], {}
for (idx, to), b in sorted(part.items(), key=lambda q: str(q[0])):
    while len(out) % 4: out.append(0)
    at[(idx, to)] = len(views); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), target=34963) if idx else dict(buffer=0, byteOffset=len(out), byteLength=len(b), byteStride=to, target=34962)); out += b
for x in acc: x['bufferView'] = at[x['bufferView']]
j['accessors'], j['bufferViews'], j['buffers'] = acc, views, [dict(byteLength=len(out))]; j['materials'] = [dict(name=m['name']) for m in j['materials']]
for a in acc:
    if a['type'] != 'VEC3' or a['componentType'] != 5122: a.pop('min', None); a.pop('max', None)
while len(out) % 4: out.append(0)
s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); open(sys.argv[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(out)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)); print(len(f) // 1024, '->', (28 + len(s) + len(out)) // 1024, 'KB')
