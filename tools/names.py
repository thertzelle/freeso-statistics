"""Resolve IDs to names from a local TSO install + FreeSO content folder.
usage: python3 -I names.py <TSOClient dir> <FreeSO Content dir> <output json>
Only names and prices are read; no artwork is extracted."""
import sys, os, re, json, struct, html
tso, fso, out = sys.argv[1:4]

def far1(path):
    b = open(path, 'rb').read(); assert b[:8] == b'FAR!byAZ'
    p = struct.unpack_from('<I', b, 12)[0]; n = struct.unpack_from('<I', b, p)[0]; p += 4
    for _ in range(n):
        ln, _, off, fl = struct.unpack_from('<iiih', b, p); p += 14
        yield b[p:p+fl].decode('latin1'), b[off:off+ln]; p += fl

def far3_names(path):
    b = open(path, 'rb').read(); assert b[:8] == b'FAR!byAZ'
    p = struct.unpack_from('<I', b, 12)[0]; n = struct.unpack_from('<I', b, p)[0]; p += 4
    for _ in range(n):
        fl, ty, fid = struct.unpack_from('<HII', b, p+14); p += 24
        yield (fid << 32) | ty, b[p:p+fl].decode('latin1'); p += fl

def strings(iff, want):
    p = 64
    while p + 76 <= len(iff):
        t, size, cid = struct.unpack_from('>4sIH', iff, p)
        if size < 76: break
        if t == b'STR#' and cid == want: return decode(iff[p+76:p+size])
        p += size
    return []

def decode(d):
    f = struct.unpack_from('<h', d)[0]; p = 2; r = []
    def z(p):
        e = d.index(0, p); return d[p:e].decode('cp1252', 'replace'), e+1
    def pas(p):
        n = d[p]; p += 1
        if n > 127: n = (n & 127) | d[p] << 7; p += 1
        return d[p:p+n].decode('cp1252', 'replace'), p+n
    if f == -4:
        p += 1; n = struct.unpack_from('<H', d, p)[0]; p += 2       # first language set only
        for _ in range(n):
            p += 1; s, p = pas(p); _, p = pas(p); r.append(s)
        return r
    n = struct.unpack_from('<H', d, p)[0]; p += 2
    for _ in range(n):
        if f == 0: s, p = pas(p)
        elif f == -1: s, p = z(p)
        elif f == -2: s, p = z(p); _, p = z(p)
        elif f == -3:
            lang = d[p]; p += 1; s, p = z(p); _, p = z(p)
            if lang not in (0, 1): continue
        else: raise ValueError(f)
        r.append(s)
    return r

num = lambda s: int(re.sub(r'\D', '', s) or 0)
def surfaces(kind, table, chunk):
    res, first = {}, strings(open(f'{tso}/objectdata/globals/build.iff', 'rb').read(), table)
    for i in range(len(first)//3): res[f'#{i+1}'] = dict(name=first[i*3+1], price=num(first[i*3]))
    i = 256
    for s in ('', '2', '3', '4'):
        for name, iff in far1(f'{tso}/housedata/{kind}{s}/{kind}{s}.far'):
            st = strings(iff, 0); e = dict(name=st[0] if st else name, price=num(st[1]) if len(st) > 1 else 0)
            res[f'#{i}'] = res[name.split('.')[0].lower()] = e; i += 1
    return res

floors, walls = surfaces('floors', 0x82, 0), surfaces('walls', 0x83, 0)
floors['#65535'], floors['#65534'] = dict(name='Pool water', price=0), dict(name='Pond water', price=0)

obj = {}
for m in re.finditer(r'<I g="0x(\w+)" n="([^"]*)" o="([^"]*)"', open(f'{tso}/packingslips/objecttable.xml', encoding='latin1').read()):
    obj[int(m[1], 16)] = dict(name=html.unescape(m[3]), cat=-1, price=0, src='object table')
for path, src in ((f'{tso}/packingslips/catalog.xml', 'TSO'), (f'{fso}/Objects/catalog_downloads.xml', 'FreeSO')):
    for tag in re.findall(r'<P\s[^>]*>', open(path, encoding='utf-8-sig', errors='replace').read()):
        a = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        if 'g' in a: obj[int(a['g'], 16)] = dict(name=html.unescape(a['n']), cat=int(a['s']), price=int(a['p']), src=src)

outfits = {}
for root, _, fs in os.walk(f'{tso}'):
    if 'outfits' not in root.lower(): continue
    for f in fs:
        if f.endswith('.dat'):
            for k, n in far3_names(os.path.join(root, f)): outfits[str(k)] = n.rsplit('.', 1)[0]
json.dump(dict(floors=floors, walls=walls, objects=obj, outfits=outfits), open(out, 'w'))
print(len(floors), 'floors', len(walls), 'walls', len(obj), 'objects', len(outfits), 'outfits')
print([floors[k] for k in ('#1', '#2', '#256')], [walls[k] for k in ('#1', '#256')], list(outfits.items())[:3])
