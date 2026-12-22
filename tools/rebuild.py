"""Re-extract the source corpus and rebuild the dataset. Requires pdftotext.
Usage: python3 tools/rebuild.py /path/to/directories /path/to/newspaper/issues /path/to/scratch
Original PDFs are not changed; this does not rebuild selected scan images.
"""
from pathlib import Path
import sys,subprocess,json,re,concurrent.futures
if len(sys.argv)!=4: raise SystemExit(__doc__)
dirsrc,presssrc,work=map(Path,sys.argv[1:]);work=work.resolve()
root=Path(__file__).resolve().parents[1]
for n in ['dirtext','rawdir','presstext']:(work/n).mkdir(parents=True,exist_ok=True)
def readpdf(f,mode):return subprocess.run(['pdftotext',mode,str(f),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')
def getdir(f):
 for mode,target in [('-layout','dirtext'),('-raw','rawdir')]:
  (work/target/(f.stem+'.txt')).write_text(readpdf(f,mode))
def getpress(f):
 c=f/(f.name+'.pdf')
 if c.exists():t=readpdf(c,'-layout');kind='combined'
 else:
  seq=sorted((int(m.group(1)),p) for p in f.glob('seq-*.pdf') if (m:=re.fullmatch(r'seq-(\d+)',p.stem)))
  if not seq:return f.name,'unknown'
  parts=['']*max(n for n,p in seq)
  for n,p in seq:parts[n-1]=readpdf(p,'-layout').rstrip('\f')
  t='\f'.join(parts)+'\f';kind='sequence'
 (work/'presstext'/(f.name+'.txt')).write_text(t)
 return f.name,kind
with concurrent.futures.ThreadPoolExecutor(8) as pool:
 list(pool.map(getdir,sorted(dirsrc.glob('*.pdf'))))
 meta=dict(pool.map(getpress,sorted(p for p in presssrc.iterdir() if p.is_dir())))
(work/'pressmeta.json').write_text(json.dumps(meta))
subprocess.run([sys.executable,str(root/'tools/build_data.py'),str(work)],check=True)
data=root/'data'
(data/'bundle.js').write_text('window.BF_DATA='+json.dumps({n:json.loads((data/(n+'.json')).read_text()) for n in ['records','editions','issues','press','later']},ensure_ascii=False,separators=(',',':'))+';')
print('Updated data bundle. Recheck curated record IDs and source image references before publishing.')
