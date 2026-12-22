"""Write REPORT.md from the computed summary. usage: python3 -I report.py <site data dir> <out.md>"""
import json, sys
s = json.load(open(sys.argv[1]+'/summary.json')); w, c, b, h, cm = s['wealth'], s['counts'], s['boards'], s['hidden'], s['community']
esc = lambda x: str(x).replace('|', '\\|').replace('[', '\\[').replace('<', '&lt;')
f = lambda x: f'{x:,.0f}'
def T(head, rows): return '| '+' | '.join(head)+' |\n|'+'---|'*len(head)+'\n'+'\n'.join('| '+' | '.join(esc(x) for x in r)+' |' for r in rows)+'\n'
def R(rows, n, unit): return T(['Rank', 'Sim', unit], [[i+1, r[1], f'{r[2]:,}'] for i, r in enumerate(rows[:n])])
P, A = w['players'], w['all']
yr = {}
for r in s['timeline']:
    y = yr.setdefault(r[0][:4], [0]*6)
    for i, v in enumerate(r[1:]): y[i] += v
o = f"""# Sunrise Crater statistical report

Computed from the FreeSO archive, release v1. Server data runs to December 2024.

## Source

- Client manifest: `Content/ArchiveCities/FreeSO Archive/archive.ini`, key `ZipLocation` = `http://freeso.org/redirect/SunriseCraterArchive`
- That address returns signed JSON, read by `RequestZipManifest` in `tso.client/Utils/ArchiveServerFactory.cs`
- Direct download: https://github.com/riperiperi/FSO.Archive/releases/download/v1/archive_v1.zip (1,714,276,190 bytes)
- SHA-256 (base64): `0R/2NVevLIzmDL9wL7VdjNaZYk7oHoUwsyrHd2rKckg=`. Hash, size and RSA signature all verified.
- The game was not launched. The database was opened read-only and immutable. An installed copy that has been played is not pristine, so it was not used.

## Format

- `fsoarchive.db`: SQLite, 943,546,368 bytes. Main tables: `fso_avatars`, `fso_lots`, `fso_objects`, `fso_relationships`, `fso_roommates`, `fso_joblevels`, `fso_outfits`, `fso_object_attributes`.
- `Lots/<hex id>/state_N.fsov`: gzip-compressed binary property saves (`FSOv`, versions 17 to 39) holding terrain, walls, floors, roofs and object state. All {f(c['lots'])} current saves parsed. `hollow.fsoh`, `thumb.fsof` and `thumb.png` sit beside them.
- `Objects/<hex id>/*.dat`: object plugin data, such as signs. Not analyzed, because it can contain private text.
- Avatars: ordinary columns, plus a 32-byte `motive_data` blob.
- Historical leaderboards: `fso_archive_top100` (visitor minutes per lot) and `fso_archive_top100_avatar` (minutes per Sim), rebuilt from server logs by the archivists. The original `fso_lot_top_100` is empty.

## Totals

{T(['Measure', 'Value'], [['Characters', f(c['sims'])], ['of which staff', c['staff']], ['Properties', f(c['lots'])], ['Objects', f(c['objects'])], ['Distinct item types', f(c['kinds'])], ['Floor tiles', f(c['floor'])], ['Finished wall faces', f(c['wall'])], ['Relationship records', f(c['rels'])]])}
## Wealth

Staff are Sims with `moderation_level` of 1 or more, plus three `[SERVO]` Sims without a level. They hold {100*w['staff_total']/A['total']:.1f}% of all Simoleons.

{T(['Measure', 'Players', 'Everyone'], [['Sims', f(P['n']), f(A['n'])], ['Currency held by Sims', '§'+f(P['total']), '§'+f(A['total'])], ['Mean', '§'+f(P['mean']), '§'+f(A['mean'])], ['Median', '§'+f(P['median']), '§'+f(A['median'])], *[[f'{p}th percentile', '§'+f(P['pct'][p]), '§'+f(A['pct'][p])] for p in P['pct']], ['Millionaires', P['millionaires'], A['millionaires']], ['Gini coefficient', P['gini'], A['gini']], ['Share held by top 1%', f"{P['top1']}%", f"{A['top1']}%"], ['Share held by top 10%', f"{P['top10']}%", f"{A['top10']}%"], ['Sims with §0', f(P['zero']), f(A['zero'])]])}
Another §{f(sum(w['object_budgets'].values()))} sits inside objects. Adding it gives a total currency supply of §{f(A['total']+sum(w['object_budgets'].values()))}.

{T(['Balance', 'Players', 'Everyone'], [[x[0], f(x[1]), f(y[1])] for x, y in zip(P['hist'], A['hist'])])}
### 100 richest players

{R(b['richest']['players'], 100, 'Simoleons')}
### 10 richest including staff

{R(b['richest']['all'], 10, 'Simoleons')}
## Most valuable properties

Stored value of placed objects plus catalog price of floors and wallpaper. Land is not included.

{T(['Rank', 'Property', 'Owner', 'Value'], [[i+1, l[1], l[3] or 'none', '§'+f(l[5])] for i, l in enumerate(s['lotboards']['value'][:25])])}
## Highest-skilled players

{R(b['skilled']['players'], 25, 'Total skill points')}
## Jobs

Restaurant and robot factory rounds award 2 XP each. Nightclub pay per round was not confirmed.

{R(cm['jobboards']['All jobs']['players'], 25, 'Career XP, all jobs')}
## Friends and enemies

{R(b['friends']['players'], 10, 'Friends (60 or higher)')}
{R(b['enemies']['players'], 10, 'Enemies (below 0)')}
## History

All columns count surviving records, so earlier years are understated.

{T(['Year', 'Sims created', 'Lots created', 'Bulletin posts', 'Sims last seen', 'Lots last saved'], [[y, f(v[0]), f(v[1]), f(v[2]), f(v[4]), f(v[5])] for y, v in yr.items()])}
## Limitations

- **Accounts:** every Sim was moved to user 1. Multi-Sim ownership cannot be recovered. {cm['households']['three']} lots house exactly three Sims created within a day of each other, which is suggestive but not proof.
- **Bans:** ban tables were emptied. No banned Sim or account can be identified.
- **Cleared tables:** transactions, lot visits, visit totals, daily top 100, bonuses, inbox, bookmarks, election votes and candidates, admit lists, login records.
- **Concurrent population:** not recorded. Activity is inferred from creation dates, relationship dates, save dates and total visitor minutes.
- **Visitor minutes** leave out roommates on their own lot, except on community lots, and depend on the logs available.
- **Deleted Sims:** {f(cm['deleted'])} issued ID numbers have no Sim. {f(c['objects']-c['owned'])} objects have no owner.
- **Relationships** between -5 and 5 were trimmed.
- **Edited record:** Véliocasse (staff) has an April 2026 creation date. Neighboring IDs were created on April 16, 2022.
- **Job outliers:** {len(cm['jobodd'])} records of 30,000 XP or more sit near the 16-bit limit and are left out.
- **Job lots:** visits to specific job lots were not kept. Per-lot XP is estimated from promotion thresholds.
- **Lot dates:** 19 lots have no valid creation date. {f(c['lots']-sum(v[5] for v in yr.values()))} lots have only post-shutdown saves, so their last use is unknown.
- **Tiles:** saves do not record who placed them. Credit goes to the lot.
"""
open(sys.argv[2], 'w').write(o)
