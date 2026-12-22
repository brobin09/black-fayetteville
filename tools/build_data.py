"""Build public-facing data from extracted local OCR. Run from project directory.
No newspaper full text is copied into the website. Only brief snippets and indexed keywords.
"""
from pathlib import Path
from collections import Counter,defaultdict
import re,json,csv,sys
base=Path(__file__).resolve().parents[1]
work=Path(sys.argv[1]) if len(sys.argv)>1 else base.parent.parent/'work'
out=base/'data';out.mkdir(exist_ok=True)
def save(name,v): (out/name).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def norm(s):return re.sub(r'\s+',' ',s).strip()
def nkey(s):return re.sub(r'[^a-z0-9]','',s.lower())
def short(s):return norm(s)[:180]
ranges={'1924':(113,300),'1937':(21,289),'1939':(25,286),'1941':(21,491),'1943':(21,512),'1946':(21,477),'1948-49':(25,532),'1951':(17,522),'1953':(22,535),'1954':(21,389)}
markers=re.compile(r'\([cC]\s*(?:[;,][^)]{0,65})?\)')
start=re.compile(r'^([A-Z][A-Za-z’\'-]{1,30})(?:\s+|$)')
dash=re.compile(r'^[-—–]{1,3}\s*')
adwords={'tel','phone','dial','inc','co','insurance','store','fayetteville','service','department','the','company','supply','market','laundry','new','complete'}
inst=re.compile(r'\b(church|baptist|bapt|methodist|ame|a m e|zion|school|college|hospital|lodge|funeral|undertaker|barber|beauty|grocery|grocer|caf[eé]|restaurant|mkt|market|insurance|ins|bank|cleaner|laundry|tailor|drug|pharmacy|hotel|club|ymca|ywca|association|assn|library|academy|chapel|mission|center|society)\b',re.I)
groups={'Education':r'\b(?:tchr|teacher|instr|prof|student|school|college|principal|sch)\b','Domestic & care':r'\b(?:maid|dom|domestic|cook|laundress|indrs|lndrs|laundry|nurse|nurs|hsekpr)\b','Skilled trades':r'\b(?:carp|carpenter|brklyr|bricklayer|mech|pntr|painter|plmbr|tailor|seamstress|smstrs|barber|beautician|beauty)\b','Service & transport':r'\b(?:driver|porter|janitor|jan|waiter|waitress|chauffeur|chauf|delivery|delmn|cook)\b','Industry & labor':r'\b(?:lab|laborer|mill|textile|wvr|weaver|hlpr|helper|fnshr|carder|emp|mfg)\b','Military':r'\b(?:USA|USAF|USN|army|sldr|soldier|Ft Bragg)\b','Business & professions':r'\b(?:propr|mgr|manager|elk|clerk|attorney|atty|physician|phys|dentist|agent|agt|grocer|merchant|real estate|salesman|slsmn)\b'}
def cat(s):
 for k,v in groups.items():
  if re.search(v,s,re.I):return k
 return 'Other / unclear'
def address(s):
 m=re.search(r'(?<![\w])([hr])\s*([0-9Il]{1,5}[A-Za-z½]?)\s*\(?([0-9Il]{2,5}\))?\s+([A-Za-z][A-Za-z .’\'-]{1,45})',s)
 if not m:return '', '', ''
 number=m[2].translate(str.maketrans('Il','11'))
 street=m[4];street=re.split(r'\s+(?:h|r|tel|apt|rear|city|bey|nc|rd\s+rd|wid|usa|room|rms|bds|clos|extd)\b',street,flags=re.I)[0]
 # Strip very likely trailing advertisement/occupation or OCR junk.
 street=re.split(r'\s+(?:TEL|DIAL|PHONE|INC|CO|STORAGE|SALES|SERVICE|AGENTS|WAREHOUSE|INSURANCE)\b',street)[0].strip(' .')
 if len(street.split())>5 or len(street)<2:return '', '', ''
 if street.lower() in {'do','rd','nc','usa','house','mrs'}:return '', '', ''
 street=street.replace('Racepath','Race Path').replace('racepath','Race Path').replace('Wilmington Rd','Wilmington rd')
 return number,norm(street).title(),m[1]
def splitline(l):return [norm(t) for t in re.split(r'\s{5,}',l.strip()) if t.strip()]
def choose(l,mark=None):
 parts=splitline(l)
 if mark:
  i=next((i for i,p in enumerate(parts) if mark.search(p)),None)
  if i is None:return ''
  if i>0 and (parts[i].startswith('(') or len(parts[i].split())<3) and len(parts[i-1].split())<=5:
   return norm(parts[i-1]+' '+parts[i])
  return parts[i]
 # ignore uppercase advertisements and tiny fragments
 p=[x for x in parts if len(x.split())>=2 and (dash.match(x) or re.match(r'^[A-Z][a-z][A-Za-z’\'-]+\s+[A-Z]',x))]
 return p[-1] if p else ''
rows=[];editions=[];later_candidates=[];audit=Counter()
# 1953/54 have no explicit (c) designation in person entries; hold apart.
for f in sorted((work/'dirtext').glob('*.txt')):
 year=f.stem.split('_')[0]; rawfile=work/'rawdir'/f.name; use_raw=year not in ('1924','1953','1954') and rawfile.exists(); pages=(rawfile if use_raw else f).read_text().split('\f');a,b=ranges[year];surname=''
 editions.append(dict(year=year,file=f.stem+'.pdf',archive=f.stem.split('_',1)[1],pages=len(pages)-1,first=a,last=b,mode='Asterisk candidates' if year=='1924' else 'Unmarked; source coverage only' if year in ('1953','1954') else 'Explicit (c) marker candidates'))
 for pg in range(a,b+1):
  lines=pages[pg-1].splitlines()
  for li,l in enumerate(lines):
   if year=='1924':
    m=re.search(r'(?:^|\s)[*•]\s*(?=[A-Z][a-z])',l)
    if not m:continue
    s=norm(l[m.end():]); prefix=re.split(r',',s,1)[0];name=prefix if len(prefix.split())<=7 else ' '.join(prefix.split()[:4])
    if not re.match(r'^[A-Z][a-z]+\s+',name):continue
    raw='*'+s
   elif year not in ('1953','1954'):
    s=norm(l) if use_raw and markers.search(l) else choose(l,markers)
    if not s:
     plain=norm(l) if use_raw else choose(l)
     if plain and not dash.match(plain):
      m=start.match(plain)
      # Update surname only on plausible alphabetical listing or a surname continuation header.
      if m and m[1].lower() not in adwords:
       is_record=re.search(r'\([^)]*\)|\b[hr]\s*(?:[0-9Il]|do\b)|\b(?:emp|wkr|lab|elk|mgr|slswn|slsmn|student|USA|Mrs|Rev|opr|driver|jan|wid|tchr|hlpr|pres|phys|r RD)\b',plain)
       second=re.match(r'^[A-Za-z][\w’\'-]+\s+[A-Z][a-zA-Z]*\b',plain)
       header=re.fullmatch(r'(?:[A-Z][A-Za-z’\'-]{2,30}\s*(?:[—–-]\s*)?(?:Contd|Cont.d|[\^*])|[A-Z]{3,30})',plain)
       continuation_header = re.fullmatch(r'[A-Z][A-Za-z’\'-]{2,30}',plain) and li+1<len(lines) and dash.match(norm(lines[li+1])) and not (li>0 and re.search(r'(?:-|\b[1-9]\s*[nsew]|\b[hr]\s*\d+)\s*$',norm(lines[li-1]),re.I))
       if (is_record and second) or header or continuation_header: surname=m[1]
     continue
    m=markers.search(s);prefix=s[:m.start()].strip()
    if not prefix:continue
    if dash.match(prefix):
     name=(surname+' '+dash.sub('',prefix)).strip()
     if not surname:name='[surname unclear] '+dash.sub('',prefix)
    else:
     name=prefix
     mm=start.match(prefix)
     if mm:surname=mm[1]
    if len(name.split())>9 or len(name)<3 or not re.search('[A-Za-z]{2}',name):continue
    raw=s
   else:continue
   # append nearby line continuation only if record ends with hyphen, or address missing and line starts indented.
   data=raw
   if raw.endswith('-') and li+1<len(lines):
    data=raw[:-1]+norm(lines[li+1])[:80]
   elif use_raw and li+1<len(lines):
    # Continuation line containing only address/street is a candidate; keep conservative.
    nxt=norm(lines[li+1])
    if re.search(r'\b[hr]\s*[0-9Il]{1,5}$',raw) and re.match(r'^[A-Z][a-z]+(?:\s+(?:[A-Z][a-z]+|rd|av|la|dr|ct|st|extd))?$',nxt):data=raw+' '+nxt
   no,street,tenure=address(data)
   kind=cat(data)
   if year=='1943' and pg==208 and 'Moore Street Cafe' in raw:name='Harrison Jos' # visually checked PDF page 208.
   rows.append([year,pg,name[:100],short(raw),no,street,tenure,kind, 'asterisk' if year=='1924' else 'c',bool(inst.search(data))])
# remove duplicates, order by provenance
u={tuple(r):r for r in rows};rows=list(u.values())
# Index explicit source records; not persons or households
counts=Counter(r[0] for r in rows)
# exact name + number/street matches bounded to later editions, not assignments of race.
known=defaultdict(list)
for i,r in enumerate(rows):
 if r[0]=='1951' and r[4] and r[5] and r[2] and not r[2].startswith('['):
  key=(nkey(r[2]),r[4],nkey(r[5])); known[key].append(i)
# use reconstructed names in later directory single-column entries; 1954 columns treated conservatively.
for y in ('1953','1954'):
 f=next((work/'dirtext').glob(y+'*.txt'));pages=f.read_text().split('\f');sur=''
 for pg in range(ranges[y][0],ranges[y][1]+1):
  for l in pages[pg-1].splitlines():
   for p in splitline(l):
    if len(p.split())<3:continue
    m=re.search(r'\s*\(',p)
    if not m:continue
    prefix=p[:m.start()].strip()
    if dash.match(prefix):name=sur+' '+dash.sub('',prefix)
    else:
     name=prefix
     mm=start.match(prefix)
     if mm:sur=mm[1]
    no,st,_=address(p); key=nkey(name),no,nkey(st)
    if key in known:
     for i in known[key]:
      later_candidates.append([y,pg,i,short(p)])
# Press page topics
topic_patterns={
 'Education & campus':r'\b(?:college|university|school|students?|faculty|classroom|curriculum|education|teachers?|graduation)\b',
 'Civil rights & politics':r'\b(?:civil rights|segregation|integration|discrimination|registration|voting|naacp|demonstration|protest|election|freedom)\b',
 'Arts & culture':r'\b(?:music|choir|concert|drama|theat(?:er|re)|poetry|literature|dance|art|band|orchestra|festival)\b',
 'Community & institutions':r'\b(?:church|community|neighborhood|hospital|library|alumni|association|civic|club)\b',
 'Military & work':r'\b(?:fort bragg|army|veteran|employment|military|industry|workers?|labor|business|career|job)\b',
 'Sport & student life':r'\b(?:football|basketball|athletics|broncos|student government|homecoming|campus life|sports|team)\b',
 'Housing & city':r'\b(?:housing|downtown|murchison|urban renewal|city council|public housing|city planning|hay street|fayetteville|cumberland)\b'}
issues=[];press=[];terms=Counter(); meta=json.loads((work/'pressmeta.json').read_text()) if (work/'pressmeta.json').exists() else {}
stop=set('the and for that with this from are was were has have had but not all will can you your their they them our one two may who his her she him its how what when where which more than there been said also such into other over about out some many most each any only must very through new would could should then these those'.split())
for f in sorted((work/'presstext').glob('*.txt')):
 t=f.read_text();pages=t.split('\f');pages=pages[:-1] if pages and not pages[-1].strip() else pages
 issue=len(issues);issue_topics=Counter(); before=len(press)
 for pg,p in enumerate(pages,1):
  clean=norm(p)
  if len(clean)<25:continue
  scores={k:len(re.findall(v,clean,re.I)) for k,v in topic_patterns.items()}
  tags=[k for k,v in scores.items() if v>0];issue_topics.update(tags)
  # capture a small OCR window around a distinctive topical match, not full newspaper text
  priority=sorted(scores,key=lambda k: (-int(k=='Civil rights & politics' and scores[k]>0),-scores[k]))
  snippet=''
  for k in priority:
   if scores[k]:
    m=re.search(topic_patterns[k],clean,re.I);snippet=clean[max(0,m.start()-46):m.end()+95];break
  # compact page keyword index, not text reproduction
  words=Counter(w for w in re.findall(r"[a-z][a-z'-]{3,}",clean.lower()) if w not in stop and len(w)<26)
  keys=' '.join(w for w,n in words.most_common(125))
  press.append([issue,pg,tags,short(snippet),keys])
 issues.append(dict(id=f.stem,date=f.stem[:10],edition=f.stem.split('_')[-1],pages=sum(bool(p.strip()) for p in pages),indexed=len(press)-before,topics=dict(issue_topics),file=f.stem+'.pdf' if meta.get(f.stem)!='sequence' else f.stem+'/seq-N.pdf',source_type=meta.get(f.stem,'combined')))
save('records.json',rows);save('editions.json',editions);save('issues.json',issues);save('press.json',press);save('later.json',later_candidates)
with (out/'directory-candidates.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['edition','pdf_page','candidate_name','ocr_line','number','candidate_street','h_or_r','occupation_group','marker','institution_keyword']);w.writerows(rows)
with (out/'newspaper-issues.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['issue','date','edition','nonblank_ocr_pages','indexed_pages']);w.writerows([[i['id'],i['date'],i['edition'],i['pages'],i['indexed']] for i in issues])
print('Rows',len(rows),counts,'addresses',sum(bool(r[5]) for r in rows),'later',len(later_candidates),'issues',len(issues),'press pages',len(press))
print('top streets',Counter(r[5] for r in rows if r[5]).most_common(35))
print('sample',rows[500:510]);print('later examples',later_candidates[:5])
