"""Parse floors, wallpaper and roofs out of every lot save (FSOv).
usage: python3 -I parse_lots.py <extracted archive dir> <output json>
Layouts follow VMMarshal / VMContextMarshal / VMArchitectureMarshal in riperiperi/FreeSO."""
import sys, os, gzip, struct, json, sqlite3
from array import array
from collections import Counter
from multiprocessing import Pool

class R:
    def __init__(s, b): s.b, s.p = b, 0
    def take(s, n):
        if n < 0 or s.p + n > len(s.b): raise ValueError('overrun')
        v = s.b[s.p:s.p+n]; s.p += n; return v
    def u(s, f):
        n = struct.calcsize('<'+f); return struct.unpack('<'+f, s.take(n))[0]
    def string(s):
        n = shift = 0
        while True:
            c = s.take(1)[0]; n |= (c & 127) << shift; shift += 7
            if c < 128: break
        return s.take(n).decode('utf8', 'replace')

def parse(path):
    raw = open(path, 'rb').read()
    if raw[:4] != b'FSOv': raise ValueError('magic')
    ver = struct.unpack_from('<i', raw, 4)[0]
    if raw[8]:
        n = struct.unpack_from('<i', raw, 9)[0]; r = R(gzip.decompress(raw[13:13+n]))
    else: r = R(raw[9:])
    if ver > 26: r.take(1)
    r.take(24 + (12 if ver > 28 else 0) + (4 if ver > 17 else 0) + (8 if ver > 20 else 0))
    w, h, st = r.u('i'), r.u('i'), r.u('i')
    if not (0 < w <= 256 and 0 < h <= 256 and 0 < st <= 10): raise ValueError(f'dims {w}x{h}x{st}')
    size = w*h
    if ver > 6: r.take(2); r.take(r.u('i')); r.take(r.u('i'))
    fl, wl, segs = Counter(), Counter(), 0
    for _ in range(st):
        d = r.take(size*13)
        seg = d[0::13]
        for i, s in enumerate(seg):
            if not s: continue
            tl, tr, bl, br, tls, trs = struct.unpack_from('<6H', d, i*13+1)
            if s & 48:                       # diagonal wall: two faces, two half floor tiles
                segs += 1
                if bl: wl[bl] += 1
                if br: wl[br] += 1
                if tl: fl[tl] += .5
                if tls: fl[tls] += .5
            else:
                for bit, pat in ((1, tl), (2, tr), (4, br), (8, bl)):
                    if s & bit:
                        segs += .5           # each straight wall is stored by both adjoining tiles
                        if pat: wl[pat] += 1
    for _ in range(st):
        a = array('H'); a.frombytes(r.take(size*2)); fl.update(a)
    fl.pop(0, None)
    r.take(2)
    roof = pitch = None
    if ver > 13: roof, pitch = r.u('I'), r.u('f')
    wn, fn, rn = {}, {}, ''
    if ver > 21 and r.u('B'):
        wn = {r.u('H'): r.string() for _ in range(r.u('i'))}
        fn = {r.u('H'): r.string() for _ in range(r.u('i'))}
        rn = r.string()
    if ver > 22 and r.u('B'): r.take(size)
    if ver > 25: r.take(1)
    if ver > 8: r.take(8)
    else: r.take(r.u('B'))
    r.take(8)
    ents = r.u('i')                          # alignment check: a garbage value means a bad parse
    if not 0 <= ents < 50000: raise ValueError(f'entity count {ents}')
    key = lambda k, names: names.get(k) or f'#{k}'
    return dict(v=ver, size=w, stories=st, ents=ents, walls=segs, roof=rn or (None if roof is None else f'#{roof}'),
                floor={key(k, fn): n for k, n in fl.items()}, wall={key(k, wn): n for k, n in wl.items()})

def job(a):
    lot, ring, base = a
    d = os.path.join(base, 'Lots', f'{lot:08x}')
    if not os.path.isdir(d): return lot, None, 'no save folder'
    fs = [f for f in os.listdir(d) if f.endswith('.fsov')]
    fs.sort(key=lambda f: (f == f'state_{ring}.fsov', os.path.getmtime(os.path.join(d, f))), reverse=True)
    err = 'no state file'
    for f in fs:
        try: return lot, dict(parse(os.path.join(d, f)), file=f, current=f == f'state_{ring}.fsov'), None
        except Exception as e: err = f'{f}: {type(e).__name__} {e}'
    return lot, None, err

if __name__ == '__main__':
    base, out = sys.argv[1:3]
    c = sqlite3.connect(f'file:{base}/fsoarchive.db?mode=ro&immutable=1', uri=True)
    todo = [(l, r, base) for l, r in c.execute('select lot_id, ring_backup_num from fso_lots')]
    ok, bad = {}, {}
    with Pool(8) as p:
        for lot, d, e in p.imap_unordered(job, todo, 64):
            if d: ok[lot] = d
            else: bad[lot] = e
    json.dump(dict(lots=ok, failed=bad), open(out, 'w'))
    print('parsed', len(ok), 'failed', len(bad), Counter(e.split(':')[-1][:40] for e in bad.values()).most_common(5))
    print('versions', sorted(Counter(d['v'] for d in ok.values()).items()))
    print('used current ring save:', sum(d['current'] for d in ok.values()))
