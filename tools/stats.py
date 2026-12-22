"""Compute every statistic. usage: python3 -I stats.py <extracted dir> <build dir> <site data dir> <exports dir>"""
import sys, os, json, csv, sqlite3, time
from collections import Counter, defaultdict
base, build, site, exp = sys.argv[1:5]
os.makedirs(site, exist_ok=True); os.makedirs(exp, exist_ok=True)
T = time.time()
db = sqlite3.connect(f'file:{base}/fsoarchive.db?mode=ro&immutable=1', uri=True)
q = lambda s, *a: db.execute(s, a).fetchall()
N = json.load(open(f'{build}/names.json')); SAVES = {int(k): v for k, v in json.load(open(f'{build}/lots.json'))['lots'].items()}
CATS = {0:'Doors',1:'Windows',2:'Stairs',3:'Plants',4:'Fireplaces',5:'Water',7:'Walls & fences',12:'Seating',13:'Surfaces',14:'Appliances',15:'Entertainment',16:'Skills & jobs',17:'Decorative',18:'Miscellaneous',19:'Lighting',20:'Pets',29:'Special & event'}
LCAT = lambda c: 'Unlisted' if c == 'none' else c.title()
JOBS = {1:'Robot Factory',2:'Restaurant',3:'Type 3 (legacy)',4:'Nightclub DJ',5:'Nightclub Dancer'}
SK = ['mechanical','cooking','charisma','logic','body','creativity']
TAGS = ('[MOD]','[ADMIN]','[EVENT]','[SERVO]')
SERVER_END = 1733616000   # 2024-12-08 UTC; later dates are archive-era edits

# ---------- sims
sims = {}
for r in q(f"select avatar_id,name,gender,skin_tone,date,budget,moderation_level,head,body,is_ghost,current_job,{','.join('skill_'+s for s in SK)} from fso_avatars order by avatar_id"):
    sims[r[0]] = dict(id=r[0], name=r[1].strip(), gender=r[2], skin=r[3], date=r[4], budget=r[5], mod=r[6], head=r[7], body=r[8], ghost=r[9] > 0, job=r[10],
        sk=[x/100 for x in r[11:17]], staff=r[6] > 0 or r[1].startswith(TAGS), objs=0, oval=0, okinds=0, obud=0, mins=0, friends=0, admirers=0, enemies=0, haters=0, seen=0, upg=0, outfits=0, lot=None)
staff = {i for i, s in sims.items() if s['staff']}
for a, l in q('select avatar_id,lot_id from fso_roommates where is_pending=0'): sims[a]['lot'] = l
for a, m in q('select avatar_id,sum(minutes) from fso_archive_top100_avatar group by 1'):
    if a in sims: sims[a]['mins'] = m
for col, k in (('from_id', 'friends'), ('to_id', 'admirers')):
    for a, n in q(f'select {col},count(*) from fso_relationships r where "index"=1 and value>=60 and from_id<>to_id and exists(select 1 from fso_avatars where avatar_id=r.from_id) and exists(select 1 from fso_avatars where avatar_id=r.to_id) group by 1'): sims[a][k] = n

for col, k in (('from_id', 'enemies'), ('to_id', 'haters')):
    for a, n in q(f'select {col},count(*) from fso_relationships r where "index"=1 and value<0 and from_id<>to_id and exists(select 1 from fso_avatars where avatar_id=r.from_id) and exists(select 1 from fso_avatars where avatar_id=r.to_id) group by 1'): sims[a][k] = n
# a relationship row keeps the date it last changed, so the newest one is the last sign of life for a Sim
relm = Counter(); lastm = Counter()
for a, d in q('select from_id,max(date) from fso_relationships where date<? group by 1', SERVER_END):
    if a in sims: sims[a]['seen'] = d
for m, n in q("select strftime('%Y-%m',date,'unixepoch'),count(*) from fso_relationships where date<? group by 1", SERVER_END): relm[m] = n

# ---------- objects: one pass
kinds = {}; own = defaultdict(Counter); lotcount = defaultdict(Counter); lotval = Counter(); lotobj = Counter(); lotbud = Counter()
rar = Counter(); objbudget = [0, 0, 0]   # player, staff, unowned
for ty, o, l, n, v, b, up in q('select type,owner_id,lot_id,count(*),sum(value),sum(budget),sum(upgrade_level>0) from fso_objects group by 1,2,3'):
    k = kinds.setdefault(ty, dict(n=0, val=0, unowned=0, placed=0, up=0))
    k['n'] += n; k['val'] += v; k['up'] += up
    if o is None: k['unowned'] += n; objbudget[2] += b
    else:
        own[ty][o] += n; s = sims[o]; s['objs'] += n; s['oval'] += v; s['obud'] += b; s['upg'] += up; objbudget[s['staff']] += b
    if l is not None:
        k['placed'] += n; lotcount[ty][l] += n; lotval[l] += v; lotobj[l] += n; lotbud[l] += b
for ty, c in own.items():
    for o in c: sims[o]['okinds'] += 1
print('objects', round(time.time()-T, 1))

# ---------- lots
lots = {}
nh = {i: n for i, n in q('select neighborhood_id,name from fso_neighborhoods')}
rm = Counter(l for l, in q('select lot_id from fso_roommates where is_pending=0'))
def saved(l):
    d = f'{base}/Lots/{l:08x}'; t = [os.path.getmtime(f'{d}/{f}') for f in os.listdir(d) if f.endswith('.fsov')]
    return int(max((x for x in t if x < SERVER_END), default=0)) or None      # later saves were made while preparing the archive
mins = dict(q('select lot_id,sum(minutes) from fso_archive_top100 group by 1'))
P = lambda t, k: N[t].get(k, {}).get('price', 0)
for i, name, o, loc, nb, cr, cat, adm in q('select lot_id,name,owner_id,location,neighborhood_id,created_date,category,admit_mode from fso_lots'):
    S = SAVES[i]
    arch = sum(n*P('floors', k) for k, n in S['floor'].items()) + sum(n*P('walls', k) for k, n in S['wall'].items())
    lots[i] = dict(id=i, name=name.strip(), owner=o, x=loc >> 16, y=loc & 65535, hood=nh.get(nb), date=cr if cr > 1e9 else None, cat=LCAT(cat), staff=o in staff or cat == 'community',
        objs=lotobj[i], oval=lotval[i], arch=round(arch), value=round(lotval[i]+arch), mins=mins.get(i, 0), sims=rm[i], tiles=round(sum(S['floor'].values())), stories=S['stories'], roof=S['roof'], saved=saved(i))

# ---------- item records
def top(c, staffset, k=10):
    r = c.most_common(k+len(staffset)); a = r[:k]; p = [x for x in r if x[0] not in staffset][:k]; return p, a
def objname(ty): return N['objects'].get(str(ty))
items = []; full = []
for ty, k in kinds.items():
    d = objname(ty); nm = d['name'] if d else f'Unidentified 0x{ty:08X}'
    p, a = top(own[ty], staff)
    lt = lotcount[ty].most_common(3)
    items.append(dict(id=ty, name=nm, cat=CATS.get(d['cat'], 'Special & event') if d else 'Unidentified', price=d['price'] if d else None, src=d['src'] if d else None, n=k['n'], owners=len(own[ty]), placed=k['placed'], unowned=k['unowned'], upgraded=k['up'], value=k['val'],
        top=[[o, sims[o]['name'], n] for o, n in p], **({'all': [[o, sims[o]['name'], n] for o, n in a]} if a != p else {}), lots=[[l, lots[l]['name'], n] for l, n in lt]))
    ranked = [x for x in own[ty].most_common(100+len(staff))][:100]
    full += [[f'0x{ty:08X}', nm, r+1, o, sims[o]['name'], sims[o]['staff'], n] for r, (o, n) in enumerate(ranked)]
items.sort(key=lambda x: -x['n'])

surf = {}
for kind, t in (('floor', 'floors'), ('wall', 'walls')):
    tot, by = Counter(), defaultdict(Counter); canon = {}
    for l, S in SAVES.items():
        for k, n in S[kind].items():
            # '#id' and file-name keys can point to the same entry, so merge on resolved name+price
            d = N[t].get(k); key = (d['name'].strip(), d['price']) if d else (({'#248':'Picket fence','#249':'Privacy fence','#250':'Iron fence','#251':'Banister'}.get(k, k)), None)
            tot[key] += n; by[key][l] += n
    surf[kind] = [dict(name=k[0], price=k[1], n=round(n), nlots=len(by[k]), lots=[[l, lots[l]['name'], round(m), lots[l]['owner'], sims[lots[l]['owner']]['name'] if lots[l]['owner'] else None] for l, m in by[k].most_common(10)]) for k, n in tot.most_common()]
roofs = Counter(S['roof'] for S in SAVES.values() if S['roof'])

# ---------- wardrobe
def outfit(a): return N['outfits'].get(str(a), f'0x{a:x}')
OT = {0:'Daywear',2:'Swimwear',5:'Sleepwear',8:'Head accessory',9:'Back accessory',10:'Shoes',11:'Tail'}
ward = dict(heads=[], bodies=[])
for col, key in (('head', 'heads'), ('body', 'bodies')):
    c = Counter((s[col], s['gender']) for s in sims.values())
    ward[key] = [[outfit(a), g, n] for (a, g), n in c.most_common()]
ward['bought'] = [[outfit(a), OT.get(t, str(t)), n, u, p] for a, t, n, u, p in q("select asset_id,outfit_type,count(*),count(distinct avatar_owner),max(purchase_price) from fso_outfits where outfit_source='rack' group by 1,2 order by 3 desc")]
for a, n in q("select avatar_owner,count(*) from fso_outfits where avatar_owner is not null and outfit_source='rack' group by 1"): sims[a]['outfits'] = n

# ---------- wealth
def wealth(v):
    v = sorted(v); n = len(v); t = sum(v)
    pc = lambda p: v[min(n-1, max(0, -(-n*p//100)-1))] if p == int(p) else v[min(n-1, int(n*p/100))]
    g = 2*sum((i+1)*x for i, x in enumerate(v))/(n*t)-(n+1)/n
    lor, cum = [[0, 0]], 0; marks = {round(n*i/100): i for i in range(1, 101)}
    for i, x in enumerate(v, 1):
        cum += x
        if i in marks: lor.append([marks[i], round(100*cum/t, 3)])
    edges = [0, 1, 1e3, 5e3, 1e4, 25e3, 5e4, 1e5, 25e4, 5e5, 1e6, 1e7, float('inf')]
    lab = ['§0','§1–999','§1k–5k','§5k–10k','§10k–25k','§25k–50k','§50k–100k','§100k–250k','§250k–500k','§500k–1M','§1M–10M','§10M+']
    return dict(n=n, total=t, mean=round(t/n, 2), median=v[n//2] if n % 2 else (v[n//2-1]+v[n//2])/2, gini=round(g, 4), millionaires=sum(x >= 1e6 for x in v), zero=v.count(0),
        pct={str(p): pc(p) for p in (10, 25, 50, 75, 90, 95, 99, 99.9)}, hist=[[lab[i], sum(edges[i] <= x < edges[i+1] for x in v)] for i in range(12)],
        top1=round(100*sum(v[-(n//100):])/t, 2), top10=round(100*sum(v[-(n//10):])/t, 2), lorenz=lor)
pl = [s for s in sims.values() if not s['staff']]; al = list(sims.values())
W = dict(players=wealth([s['budget'] for s in pl]), all=wealth([s['budget'] for s in al]), players_nonzero=wealth([s['budget'] for s in pl if s['budget'] > 0]),
         networth=wealth([s['budget']+s['oval']+s['obud'] for s in pl]), staff_total=sum(sims[i]['budget'] for i in staff), staff_n=len(staff), object_budgets=dict(zip(('players', 'staff', 'unowned'), objbudget)))

# ---------- timelines
mo = lambda t: time.strftime('%Y-%m', time.gmtime(t))
simm = Counter(mo(s['date']) for s in al if s['date'] < SERVER_END); lotm = Counter(mo(l['date']) for l in lots.values() if l['date'] and l['date'] < SERVER_END)
bul = Counter(mo(d) for d, in q("select date from fso_bulletin_posts where type<>'system' and date<?", SERVER_END))
months = [f'{y}-{m:02d}' for y in range(2017, 2025) for m in range(1, 13)]
lastm = Counter(mo(s['seen']) for s in al if s['seen']); lsave = Counter(mo(l['saved']) for l in lots.values() if l['saved'])
timeline = [[m, simm[m], lotm[m], bul[m], relm[m], lastm[m], lsave[m]] for m in months]

# ---------- community
# XP is a running career total and level n needs 10*n*n. Each level plays on a fixed job lot (JobMatchmaker.JobGradeToLotGroup),
# so splitting a career total at the thresholds estimates XP earned on each lot. XP near the int16 ceiling is not real play.
XPCAP = 30000
GROUPS = {'Robot Factory':[0,1,2,3,4,5,6,7,8,9,10],'Restaurant':[0,1,2,3,3,4,4,7,7,8,8],'Nightclub':[0,0,0,1,1,1,1,2,2,2,2]}
VENUE = {1:'Robot Factory',2:'Restaurant',4:'Nightclub',5:'Nightclub'}
jx = defaultdict(dict); jl = defaultdict(dict); odd = []
for a, t, x, l in q('select avatar_id,job_type,job_experience,job_level from fso_joblevels'):
    if t not in VENUE: continue
    if x >= XPCAP: odd.append([a, sims[a]['name'], JOBS[t], l, x]); continue
    jx[t][a] = x; jl[t][a] = l
def jb(c, k=50):
    r = sorted(((a, n) for a, n in c.items() if n > 0), key=lambda z: (-z[1], z[0])); return dict(players=[[a, sims[a]['name'], n] for a, n in r if a not in staff][:k], all=[[a, sims[a]['name'], n] for a, n in r][:k])
jobboards = {JOBS[t]: jb(jx[t]) for t in VENUE}
totxp = Counter()
for t in VENUE: totxp.update(jx[t])
jobboards['All jobs'] = jb(totxp, 100)
venue = {}
for t, vn in VENUE.items():
    for a, x in jx[t].items():
        for lv in range(11):
            lo, hi = 10*lv*lv, 10*(lv+1)**2 if lv < 10 else 1e9
            if x > lo: venue.setdefault((vn, GROUPS[vn][lv]), Counter())[a] += min(x, hi)-lo
jobvenues = [dict(venue=vn, group=sorted(set(GROUPS[vn])).index(g)+1, final=10 in [i for i, z in enumerate(GROUPS[vn]) if z == g], levels=[i for i, z in enumerate(GROUPS[vn]) if z == g], xp=sum(c.values()), workers=len(c), top=jb(c, 10)['players']) for (vn, g), c in sorted(venue.items())]
jobdist = {JOBS[t]: [sum(l == i for l in jl[t].values()) for i in range(11)] for t in VENUE}
allmax = [[a, sims[a]['name'], totxp[a]] for a in totxp if all(jl[t].get(a) == 10 for t in VENUE)]
jobs = [dict(job=JOBS.get(t, str(t)), n=n, maxed=x, xp=xp) for t, n, x, xp in q('select job_type,count(*),sum(job_level=10),max(job_experience) from fso_joblevels group by 1')]
hood = defaultdict(lambda: [0, 0, 0, 0])
for l in lots.values(): h = hood[l['hood'] or 'None']; h[0] += 1; h[1] += l['sims']; h[2] += l['value']; h[3] += l['mins']
# Households that look like one player: 2-3 Sims, all created within 24h. Aggregate only, never named.
hh = defaultdict(list)
for s in pl:
    if s['lot']: hh[s['lot']].append(s)
full3 = [v for v in hh.values() if len(v) == 3 and max(x['date'] for x in v)-min(x['date'] for x in v) < 86400]
two = [v for v in hh.values() if len(v) == 2 and max(x['date'] for x in v)-min(x['date'] for x in v) < 86400]
low = lambda g: sum(sum(x['mins'] for x in v) < 60 for v in g)
names = Counter(s['name'].split()[0].lower() for s in al if s['name'].split())
gone = [i for i in range(1, max(sims)+1)]
community = dict(jobs=jobs, jobboards=jobboards, jobvenues=jobvenues, jobdist=jobdist, jobodd=odd, allmax=sorted(allmax, key=lambda r: -r[2]), jobxp=sum(totxp.values()), hoods=sorted([[k, *v] for k, v in hood.items()], key=lambda x: -x[1]), lotcats=Counter(l['cat'] for l in lots.values()).most_common(),
    households=dict(three=len(full3), three_low=low(full3), two=len(two), two_low=low(two), lots=len(hh), sizes=sorted(Counter(len(v) for v in hh.values()).items())),
    gender=Counter(s['gender'] for s in al), skin=[sum(s['skin'] == i for s in al) for i in range(3)], ghosts=sum(s['ghost'] for s in al), names=names.most_common(25),
    homeless=sum(s['lot'] is None for s in al), max_id=max(sims), deleted=max(sims)-len(sims), timed=sum(s['mins'] > 0 for s in al))
S = lambda s: [s['id'], s['name'], s['staff']]
def board(key, src=al, k=100):
    r = sorted((s for s in src if key(s)), key=lambda s: (-key(s), s['id'])); p = [s for s in r if not s['staff']][:k]; a = r[:k]
    f = lambda z: [[s['id'], s['name'], key(s)] for s in z]; return dict(players=f(p), all=f(a))
boards = dict(richest=board(lambda s: s['budget']), networth=board(lambda s: s['budget']+s['oval']+s['obud']), hoarders=board(lambda s: s['objs']), collectors=board(lambda s: s['okinds']), skilled=board(lambda s: round(sum(s['sk']), 2)),
    time=board(lambda s: s['mins']), enemies=board(lambda s: s['enemies']), haters=board(lambda s: s['haters']), upgraders=board(lambda s: s['upg']), stash=board(lambda s: s['obud']), friends=board(lambda s: s['friends']), admired=board(lambda s: s['admirers']), wardrobe=board(lambda s: s['outfits']), **{'skill_'+n: board(lambda s, i=i: s['sk'][i], k=25) for i, n in enumerate(SK)})
rec = Counter(); 
for it in items:
    if it['owners'] > 4 and it['top'] and it['cat'] != 'Unidentified': rec[it['top'][0][0]] += 1
boards['records'] = dict(players=[[i, sims[i]['name'], n] for i, n in rec.most_common(100)], all=[])
dated = sorted((s for s in al if s['date'] < SERVER_END), key=lambda s: (s['date'], s['id'])); f = lambda s: [s['id'], s['name'], s['date']]
def lb(key, k=100): return [[l['id'], l['name'], l['owner'], sims[l['owner']]['name'] if l['owner'] else None, l['staff'], key(l)] for l in sorted(lots.values(), key=lambda l: -key(l))[:k] if key(l)]
# ---------- hidden: event counters, pets, cash in objects. Counter 0 is the number shown to players (DbObject.has_db_attributes == 2)
tok = defaultdict(Counter)
for ty, o, v in q('select o.type,o.owner_id,sum(a.value) from fso_object_attributes a join fso_objects o using(object_id) where a."index"=0 and o.has_db_attributes=2 and o.owner_id is not null group by 1,2'): tok[ty][o] = v
tokens = [dict(name=(objname(t) or dict(name=f'0x{t:08X}'))['name'], total=sum(c.values()), holders=sum(v > 0 for v in c.values()), board=dict(players=[[a, sims[a]['name'], n] for a, n in c.most_common() if n > 0 and a not in staff][:10], all=[[a, sims[a]['name'], n] for a, n in c.most_common(10) if n > 0])) for t, c in tok.items() if sum(c.values()) > 0]
pets = {}
for t, nm in ((k, v) for k in kinds for v in [(objname(k) or {}).get('name', '')] if v in ('Pet Dog - Carrier', 'Pet Cat - Carrier')):
    c = Counter(x.strip().title() for x, in q("select dyn_obj_name from fso_objects where type=? and dyn_obj_name<>''", t)); k = 'dogs' if 'Dog' in nm else 'cats'; pets[k] = (Counter(pets.get(k, {}))+c)
hidden = dict(tokens=sorted(tokens, key=lambda t: -t['holders']), pets={k: dict(n=sum(c.values()), names=c.most_common(20)) for k, c in pets.items()},
    cash=[[t and (objname(t) or dict(name=hex(t)))['name'], t, o, sims[o]['name'], b, l, lots[l]['name'] if l else None] for t, o, b, l in q('select type,owner_id,budget,lot_id from fso_objects where owner_id is not null order by budget desc limit 40') if o not in staff][:20],
    private=q('select count(*) from fso_avatars where privacy_mode=1')[0][0], died=q('select count(*) from fso_avatars where ticker_death>0 or is_ghost>0')[0][0], bio=q("select count(*) from fso_avatars where description<>''")[0][0], candy=q('select count(*) from temp_candy_punish')[0][0],
    lostfriends=q('select count(*) from fso_relationships r where "index"=1 and value>=60 and to_id<10000000 and not exists(select 1 from fso_avatars where avatar_id=r.to_id)')[0][0],
    oneday=sum(1 for s in pl if s['seen'] and s['seen']-s['date'] < 86400), longest=[[s['id'], s['name'], (s['seen']-s['date'])//86400] for s in sorted((s for s in pl if s['seen']), key=lambda s: s['date']-s['seen'])[:25]])
lotboards = dict(value=lb(lambda l: l['value']), objects=lb(lambda l: l['objs']), time=lb(lambda l: l['mins']), tiles=lb(lambda l: l['tiles']))
summary = dict(counts=dict(sims=len(sims), players=len(pl), staff=len(staff), lots=len(lots), objects=sum(k['n'] for k in kinds.values()), kinds=len(kinds), owned=sum(k['n']-k['unowned'] for k in kinds.values()), placed=sum(k['placed'] for k in kinds.values()), objvalue=sum(k['val'] for k in kinds.values()),
    rels=q('select count(*) from fso_relationships')[0][0], outfits=q('select count(*) from fso_outfits')[0][0], floor=sum(x['n'] for x in surf['floor']), wall=sum(x['n'] for x in surf['wall'])),
    wealth=W, timeline=timeline, community=community, hidden=hidden, boards=boards, lotboards=lotboards, oldest=[f(s) for s in dated[:25]], newest=[f(s) for s in dated[::-1][:25]], stafflist=[[*S(sims[i]), sims[i]['mod'], sims[i]['budget']] for i in sorted(staff)])

J = lambda n, o: open(f'{site}/{n}.json', 'w').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
J('summary', summary); J('objects', items); J('surfaces', dict(floor=surf['floor'], wall=surf['wall'], roof=roofs.most_common())); J('wardrobe', ward)
cols = ['id','name','gender','date','budget','staff','objs','okinds','oval','mins','friends','admirers','enemies','haters','seen','upg','outfits','lot','job']
J('sims', dict(cols=cols+['sk'], rows=[[int(s[c]) if isinstance(s[c], bool) else s[c] for c in cols]+[[round(x, 2) if x % 1 else int(x) for x in s['sk']]] for s in al]))
lc = ['id','name','owner','x','y','hood','date','cat','staff','objs','value','mins','sims','tiles','saved']
J('lots', dict(cols=lc, rows=[[int(l[c]) if isinstance(l[c], bool) else l[c] for c in lc] for l in lots.values()]))

# ---------- exports
def out(name, head, rows):
    with open(f'{exp}/{name}.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh); w.writerow(head); w.writerows(rows)
    json.dump([dict(zip(head, r)) for r in rows], open(f'{exp}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t)) if t else None
out('sims', ['avatar_id','name','staff','moderation_level','gender','created','simoleons','objects_owned','distinct_items','object_value','object_budget','visit_minutes','ltr_friends','ltr_admirers','ltr_enemies','ltr_disliked_by','last_sign_of_life','upgraded_objects','clothes_bought','lot_id',*SK], [[s['id'], s['name'], s['staff'], s['mod'], s['gender'], iso(s['date']), s['budget'], s['objs'], s['okinds'], s['oval'], s['obud'], s['mins'], s['friends'], s['admirers'], s['enemies'], s['haters'], iso(s['seen']), s['upg'], s['outfits'], s['lot'], *s['sk']] for s in al])
out('lots', list(next(iter(lots.values()))), [[iso(v) if k in ('date', 'saved') else v for k, v in l.items()] for l in lots.values()])
for scope in ('players', 'all'): out(f'top100_richest_{scope}', ['rank','avatar_id','name','simoleons'], [[i+1, *r] for i, r in enumerate(boards['richest'][scope])])
out('objects', ['guid','name','category','catalog_price','total','owners','placed','unowned','upgraded','total_value'], [[f"0x{i['id']:08X}", i['name'], i['cat'], i['price'], i['n'], i['owners'], i['placed'], i['unowned'], i['upgraded'], i['value']] for i in items])
out('object_owners_top100', ['guid','item','rank','avatar_id','sim','staff','owned'], full)
for k in ('floor', 'wall'): out(f'{k}_patterns', ['name','price','placed','lots'], [[s['name'], s['price'], s['n'], s['nlots']] for s in surf[k]])
out('most_valuable_properties', ['lot_id','name','owner_id','owner','staff','value'], lotboards['value'])
out('highest_skilled_players', ['avatar_id','name','total_skill_points'], boards['skilled']['players'])
for k in ('friends','admired','enemies','haters'): out(f'top100_{k}', ['avatar_id','name','count'], boards[k]['players'])
out('monthly_history', ['month','surviving_sims_created','surviving_lots_created','bulletin_posts','relationships_last_changed','sims_last_seen','lots_last_saved'], timeline)
json.dump(W, open(f'{exp}/wealth_summary.json', 'w'), indent=1, ensure_ascii=False)

out('job_xp', ['avatar_id','name','staff','job','level','xp'], [[a, sims[a]['name'], sims[a]['staff'], JOBS[t], jl[t][a], x] for t in VENUE for a, x in sorted(jx[t].items(), key=lambda z: -z[1])])
out('job_lots_estimated', ['venue','lot_group','levels','estimated_xp','workers'], [[v['venue'], v['group'], ' '.join(map(str, v['levels'])), v['xp'], v['workers']] for v in jobvenues])

# ---------- reconciliation checks
one = lambda s: q(s)[0][0]
assert sum(s['budget'] for s in al) == one('select sum(budget) from fso_avatars') == W['all']['total']
assert summary['counts']['objects'] == one('select count(*) from fso_objects')
assert sum(s['objs'] for s in al) == one('select count(*) from fso_objects where owner_id is not null') == sum(i['n']-i['unowned'] for i in items)
assert summary['counts']['objvalue'] == one('select sum(value) from fso_objects')
assert sum(objbudget) == one('select sum(budget) from fso_objects')
assert all(sum(h[1] for h in w['hist']) == w['n'] for w in (W['players'], W['all']))
assert sum(v['xp'] for v in jobvenues) == sum(totxp.values())
print('checks passed', round(time.time()-T, 1))
