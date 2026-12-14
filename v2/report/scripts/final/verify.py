"""Audit the actual final export and certified files without contacting any server."""
from pathlib import Path as P
import csv,re,hashlib,json,zipfile,docx,pdfplumber,io,collections
from decimal import Decimal as D,ROUND_HALF_UP
from docx.oxml.ns import qn
from lxml import etree as E
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):return sha(f.read_bytes())
def norm(s):return re.sub(r'\s+','',s).lower()
def read(f):return list(csv.reader(open(ev/(f+'.tsv')),delimiter='\t'))
def text(e):return ''.join(e.xpath('.//w:t/text()'))
def manifest(f):
 z=zipfile.ZipFile(f);assert z.testzip()==None
 return {n: [len(z.read(n)),sha(z.read(n))] for n in z.namelist()}
ev=P('../docs/evidence');db=P('../database');stage=next(P('../submission-staging').glob('T05_*System'))
ref=next(P('references').glob('*.docx'));out=next(P('output').glob('VoltLedger_Final_DBMS_Mini_Project_Report.docx'));pdf=out.with_suffix('.pdf')
m=json.loads(P('build/final/map.json').read_text());d=docx.Document(out);r=docx.Document(ref)
d.save(io.BytesIO());assert len(d.sections)==12
a=manifest(ref);b=manifest(out)
P('build/final/parts.json').write_text(json.dumps(dict(original=a,report=b),indent=1))
assert not set(a)-set(b)
for name in a:
 if name.startswith('word/media/'):assert a[name]==b[name]
assert text(d.tables[2]._tbl)==text(r.tables[2]._tbl) and text(d.tables[3]._tbl)==text(r.tables[3]._tbl)
original=list(r._element.body)
assert [text(x) for x in original[301:328]]==[text(x) for x in list(d._element.body)[-28:-1]]
assert not d._element.xpath('.//w:highlight|.//w:shd[@w:fill="FFFF00"]')
for sec in d.sections:
 assert [getattr(sec,k).twips for k in ['left_margin','right_margin','top_margin','bottom_margin','page_width','page_height']]==[1800,1440,1440,1440,11906,16838]
for p in d.paragraphs:
 if p.style.name.startswith('Heading') and p.text and p.text[:1].isdigit():
  assert p.runs[0].font.size.pt==(14 if p.style.name=='Heading 2' else 12)
 if p.text.startswith('CHAPTER '):assert p.runs[0].font.size.pt==16 and p.alignment==1
for row in read('R9_FINAL_ARTIFACT_MANIFEST')[1:]:
 f=stage/row[0];assert digest(f)==row[3]
 if f.suffix=='.png':assert digest(P('assets')/f.name)==row[3] and row[3] in [v[1] for v in b.values()]
pages=P('build/final/pages.txt').read_text().split('\f')
assert len(pages)==47
roman='i ii iii iv v vi vii viii ix x xi'.split()
for i,label in enumerate(roman,1):assert pages[i].startswith('('+label+')')
main=pages[12:]
for i,t in enumerate(main,1):
 assert 'ELECTRICITY BILL MANAGEMENT SYSTEM' in t and re.search(r'\bPage '+str(i)+r'\b',t) and len(t)>180
alltext='\n'.join(pages)
assert not re.search(r'Guidance:|INSTRUCTIONS TO STUDENTS|project_db|CREATE TABLE users|/Users/|localhost|DB_PASSWORD|1BYXX|DD/MM|�',alltext)
assert set(re.findall(r'\[(.*?)\]',alltext))=={'','result','Online',*map(str,range(1,9))}
assert len(m['abstract'])==3 and norm(''.join(m['abstract'])) in norm(pages[6])
wc=len(' '.join(m['abstract']).split());assert 250<=wc<=300
for group,offset,label in [('toc',7,''),('figs',9,'Fig. '),('tabs',11,'Table ')]:
 index=norm(''.join(pages[offset:9] if offset==7 else pages[offset:11] if offset==9 else [pages[offset]]))
 for no,name,pg in m[group]:
  assert norm(no+name+str(pg)) in index,(no,name,pg)
  target=norm(main[pg-1]);needle=norm(label+no+name.replace('Appendix — ',''))
  assert needle in target,(needle,pg)
  if label:assert len(re.findall(re.escape(label+no)+r'(?!\d)','\n'.join(main)))>=2,(label,no)
for no,name,pg in m['front']:assert norm(name+pg) in norm(pages[7])
with pdfplumber.open(pdf) as book:
 for page in book.pages:
  assert abs(page.width-595.3)<.3 and abs(page.height-841.9)<.3
  assert all('TimesNewRoman' in c['fontname'] for c in page.chars)
  assert min(c['x0'] for c in page.chars)>=89 and max(c['x1'] for c in page.chars)<525
  if page.page_number>12:
   assert all(c['top']>=71 and c['bottom']<771 for c in page.chars if 55<c['top']<785 and c['text'].strip()),page.page_number
assert [int(i) for i in dict.fromkeys(re.findall(r'\[(\d)\]',''.join(main[:31])))]==list(range(1,9))
assert all(url in [x.target_ref for x in d.part.rels.values() if x.is_external] for name,url in m['sources'])
meta=read('R9_REPLAY_METADATA');assert meta==read('R3_METADATA_TEST')==read('R3_METADATA_DEV')
def kind(k):return [r for r in meta if r[0]==k]
assert len(kind('TABLE'))==7 and all(r[2]=='InnoDB' for r in kind('TABLE'))
assert len(kind('COLUMN'))==42 and len(kind('CHECK'))==23 and all(r[3]=='YES' for r in kind('CHECK'))
assert len({r[2] for r in kind('FK')})==8 and all(r[-2:]==['NO ACTION']*2 for r in kind('FK'))
ix={(r[1],r[2],r[3]) for r in kind('INDEX')}
assert (len(ix),sum(n=='PRIMARY' for _,n,_ in ix),sum(u=='0' for _,_,u in ix))==(17,7,13)
ddl=(db/'migrations/001_initial_schema.sql').read_text()
staged=norm(next(stage.glob('04*.sql')).read_text());body=norm(''.join(main))
for j,(table,stmt) in enumerate(re.findall(r'CREATE TABLE (\w+) (\(.*?;)',ddl,re.S)):
 sql=norm('CREATE TABLE '+table+stmt)
 assert sql in staged and sql in body,table
 assert [(row.cells[0].text,row.cells[1].text) for row in d.tables[13+j].rows[1:]]==[(r[3],r[4].upper()) for r in kind('COLUMN') if r[1]==table]
for q in sorted((db/'queries').glob('Q0*.sql')):
 sql=norm(re.sub(r'(?m)^--.*$','',q.read_text()))
 if q.stem.startswith("Q03"):
  fragments=sql.split("deletefromconsumer")
  assert fragments[0] in body and "deletefromconsumer"+fragments[1] in body and sql in staged,q
 else:assert sql in body and sql in staged,q
assert len(kind('ROUTINE'))==7 and not re.search('createtrigger',staged)
assert len(read('R3_CONSTRAINT_TEST_RESULTS'))==139 and all(r[2]=='PASS' for r in read('R3_CONSTRAINT_TEST_RESULTS')[1:])
def fixture(f):return [r for r in read('R4_'+f+'_COMPARISON') if r[0]=='test']
bills=fixture('BILLING');slabs=fixture('SLAB');assert (len(bills),len(slabs))==(72,288)
for bill in bills:
 usage=D(bill[6])-D(bill[5]);cost=D('0');assert usage==D(bill[7])
 for s in [r for r in slabs if r[1]==bill[1]]:
  qty=max(D(0),min(usage,usage if s[5]=='open' else D(s[5]))-D(s[4]))
  part=(qty*D(s[6])).quantize(D('.01'),rounding=ROUND_HALF_UP)
  assert qty==D(s[8]) and part==D(s[10]);cost+=part
 assert cost==D(bill[10])
total=sum(D(r[10]) for r in bills);units=sum(D(r[7]) for r in bills)
seed=(db/'seeds/001_demo_data.sql').read_text()
amounts=re.findall(r"\(\d+, \d+, 'VL-R4-R\d+', ([\d.]+), '([^']+)'",seed)
paid=sum(D(v) for v,date in amounts if date<'2026-12-09 18:30:00')
assert len(amounts)==54
nums=[units,total,paid,total-paid,round(100*paid/total,4)]
assert nums==[D(r[1]) for r in read('R9_REPLAY_FINANCIAL_RECONCILIATION')[1:6]]
for v in nums:assert f'{v:,}' in alltext
assert [int(r[1]) for r in read('R9_REPLAY_FINGERPRINTS')[1:]]==[18,24,96,16,72,54,20,300]
assert all(r[-1]=='PASS' and r[2]==r[3]==r[4] for r in read('R9_REPLAY_FINGERPRINTS')[1:])
ass=read('R9_REPLAY_ASSERTIONS')[1:];assert len(ass)==126 and all(r[3]=='0' and r[-1]=='PASS' for r in ass)
assert sum(r[2].endswith('inputs_bands_and_posted_total') for r in ass)==72
assert all(r[-1]=='PASS' and r[2]==r[3] for r in read('R7_ANALYTICAL_GRID_COMPARISON')[1:])
g=read('R9_REPLAY_QUERY_COMPARISON')[1:];assert all(r[3]=='PASS' for r in g)
assert [sum(r[1]==f'Q0{i}' for r in g) for i in range(1,9)]==[1,1,1,72,39,11,9,4]
assert [(r[1],r[4],r[7]) for r in read('R9_REPLAY_O01')[1:]]==[('ALL','54','3024.83'),('range','1','3024.83')]
print('PASS • template, render, navigation, evidence and SQL •',wc,'abstract words •',len(pages),'pages')
info='\n'.join(f'| [{f.suffix[1:].upper()}](../{f}) | {f.stat().st_size:,} | `{digest(f)}` |' for f in (out,pdf))
P('build/final/hashes.txt').write_text(info+'\n');print(info)
