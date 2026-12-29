"""Match rows to the saved photos and fetch them. python3 prepare.py ROWS.json   (a JSON list of building rows)
   Writes match.json and photos19/ photos21/ in OC_BATCH. Contacts only housing.crschmidt.net."""
import csv, json, re, sqlite3, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from common import B, W, SITE, SETS
curl=lambda url,out: subprocess.run(['curl','-fsSR','-m','300','-o',str(out),url]).returncode
for d in ('db','photos19','photos21','log','readings','ext'): (B/d).mkdir(parents=True,exist_ok=True)
if not (B/'db/cambridge.db').exists() and curl(f'{SITE}/cambridge.db',B/'db/cambridge.db'): sys.exit('Could not fetch cambridge.db')
have={}
for y,(_,u) in SETS.items():
    f=B/f'{u}.html'
    if not f.exists() and curl(f'{SITE}/{u}/',f): sys.exit(f'Could not list {u}')
    have[y]=set(re.findall(r'href="(\d+)\.jpg"',f.read_text()))
rows=[int(r) for r in json.load(open(sys.argv[1]))]; want=set(rows); ov={}
for r in csv.DictReader(open(W/'data/building-parcel-overlaps.csv')):
    if int(r['source_row']) in want: ov.setdefault(int(r['source_row']),[]).append(r)
par={r['parcel_globalid']:r for r in csv.DictReader(open(W/'data/cambridge-parcels-fy2027.csv'))}
db=sqlite3.connect(f"file:{B/'db/cambridge.db'}?mode=ro",uri=True)
# Never select the owner or sale columns.
q='select PID,"Map/Lot",address_only,BldgNum,PropertyClass,Exterior_NumStories from Properties where GISID=? or "Map/Lot"=?'
out=[]
for row in rows:
    o=sorted(ov.get(row,[]),key=lambda r:-float(r['intersection_sqft'])); ph,seen,addr=[],set(),''
    for x in o:
        if float(x['footprint_share_pct'])<5: continue
        addr=addr or par.get(x['parcel_globalid'],{}).get('cdd_address','')
        for p in db.execute(q,(x['ml'],x['ml'])):
            if p[0] in seen or not any(p[0] in have[y] for y in SETS): continue
            seen.add(p[0]); ph.append(dict(pid=p[0],ml=p[1],address=p[2],bldg=p[3],cls=p[4],stories=p[5],**{y:p[0] in have[y] for y in SETS}))
    out.append(dict(row=row,id=o[0]['building_id'] if o else None,peak=o[0]['peak_ft'] if o else None,ml=[x['ml'] for x in o][:3],sqft=round(sum(float(x['intersection_sqft']) for x in o)),addr=addr,photos=ph))
f=B/'match.json'; old=json.load(open(f)) if f.exists() else []
json.dump([r for r in old if r['row'] not in want]+out,open(f,'w'),indent=1)
# A lot with many condo accounts repeats one picture. Six accounts are plenty.
need=[(f'{SITE}/{u}/{p["pid"]}.jpg',B/d/f'{p["pid"]}.jpg') for r in out for p in r['photos'][:6] for y,(d,u) in SETS.items() if p[y] and not (B/d/f'{p["pid"]}.jpg').exists()]
with ThreadPoolExecutor(4) as e: bad=[n[0] for n,c in zip(need,e.map(lambda a:curl(*a),need)) if c]
print(len(out),'rows,',sum(bool(r['photos']) for r in out),'with photos;',len(need)-len(bad),'fetched; failed',bad)
print('no photo:',[r['row'] for r in out if not r['photos']])
