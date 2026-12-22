"""Build a public, reproducible approximate corridor index from Census TIGER/Line.
Usage: python3 tools/build_spatial.py /path/to/tl_2024_37051_roads.zip
Requires pyshp. No coordinates are assigned to historical house numbers.
"""
import collections, json, pathlib, re, sys
import shapefile
ROOT=pathlib.Path(__file__).resolve().parents[1]
BBOX=(-78.965,34.985,-78.83,35.13)
SUFFIX={'street':'st','st':'st','avenue':'ave','av':'ave','ave':'ave','road':'rd','rd':'rd','lane':'ln','la':'ln','ln':'ln','alley':'aly','al':'aly','aly':'aly','court':'ct','ct':'ct','boulevard':'blvd','blvd':'blvd','drive':'dr','dr':'dr','place':'pl','pl':'pl','terrace':'ter','ter':'ter','loop':'loop','way':'way','circle':'cir','cir':'cir','highway':'hwy','hwy':'hwy','extension':'exn','exd':'exn','exn':'exn','parkway':'pkwy','pkwy':'pkwy'}
DIRECTION={'north':'n','south':'s','east':'e','west':'w'}
def norm(s):
    t=re.sub(r'[^a-z0-9 ]','',s.lower()).replace('race path','racepath').split()
    if len(t)>1:
        if t[0] in DIRECTION and (len(t)>2 or t[-1] not in SUFFIX):t[0]=DIRECTION[t[0]]
        t[-1]=SUFFIX.get(t[-1],t[-1])
    return ' '.join(t)
def base(s):
    t=s.split()
    return ' '.join(t[:-1]) if len(t)>1 and t[-1] in SUFFIX.values() else s
def intersects(b):
    x,y,X,Y=BBOX
    return b[2]>=x and b[0]<=X and b[3]>=y and b[1]<=Y
def inside(p):
    return BBOX[0]-.01<=p[0]<=BBOX[2]+.01 and BBOX[1]-.01<=p[1]<=BBOX[3]+.01
roads=collections.defaultdict(list)
for sr in shapefile.Reader(sys.argv[1]).iterShapeRecords():
    nm=sr.record['FULLNAME']
    if not nm or not intersects(sr.shape.bbox):continue
    pts=sr.shape.points
    bounds=list(sr.shape.parts)+[len(pts)]
    for a,b in zip(bounds,bounds[1:]):
        line=[(round(y,5),round(x,5)) for x,y in pts[a:b] if inside((x,y))]
        if len(line)>1:roads[nm].append(line)
exact=collections.defaultdict(list); bare=collections.defaultdict(list)
for name in sorted(roads):
    exact[norm(name)].append(name)
    bare[base(norm(name))].append(name)
def match(s):
    n=norm(s)
    # The 1924 street guide, printed p. 110, confirms McIver (capital I,
    # often misread as lower-case l), and p. 107 confirms Barrett formerly Plant Ave.
    if n in ('mclver','mclver st') and 'McIver St' in roads:return 'McIver St','source-reviewed OCR correction (1924 guide p. 110)'
    if n in ('barrett formerly plant av','barrett formerly plant ave','plant av','plant ave') and 'Barrett St' in roads:return 'Barrett St','1924 guide historical alias (p. 107); confirm chronology'
    xs=exact[n]
    if len(xs)==1:return xs[0],'normalized full name'
    if not xs and base(n)==n and len(bare[n])==1:return bare[n][0],'unique base name in study window'
    return None,None
records=json.loads((ROOT/'data/records.json').read_text())
stats=collections.defaultdict(collections.Counter)
themes=collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for row in records:
    if row[4] and row[5]:
        stats[row[5]][row[0]]+=1
        themes[row[5]][row[7]][row[0]]+=1
        if row[9]:themes[row[5]]["Institution-related keyword"][row[0]]+=1
mapped=[]; unmapped=[]
for name,counts in sorted(stats.items()):
    road,method=match(name)
    target=mapped if road else unmapped
    target.append(dict(street=name,road=road,method=method,counts=counts,total=sum(counts.values()),themes=themes[name]))
guide=[]
for i,g in enumerate(json.loads((ROOT/'data/guide.json').read_text())):
    road,method=match(g[0])
    if road:guide.append(dict(index=i,street=g[0],road=road,description=g[1],page=g[2]))
out=dict(source='2024 Census TIGER/Line Roads, Cumberland County, North Carolina (FIPS 37051)',bbox=BBOX,roads=roads,mapped=mapped,unmapped=unmapped,guide=guide)
(ROOT/'data/spatial.js').write_text('window.BF_SPATIAL='+json.dumps(out,separators=(',',':'),ensure_ascii=True)+';\n')
import csv
with (ROOT/'data/street-matches.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['historical_ocr_street','modern_tiger_name','method','candidate_entries','status'])
    for x in mapped+unmapped:w.writerow([x['street'],x['road'],x['method'],x['total'],'candidate corridor' if x['road'] else 'unresolved'])
print('Modern road names:' ,len(roads),'Matched directory street strings:',len(mapped),'Matched candidate entries:',sum(x['total'] for x in mapped),'Unmapped:',sum(x['total'] for x in unmapped),'1924 street guide matches:',len(guide))
