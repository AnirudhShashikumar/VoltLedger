from pathlib import Path as P
import json,re,hashlib,csv
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
screen=P('../docs/application/evidence/apex/screens')
ss=json.loads((screen/'manifest.json').read_text())
assert len(ss)==29
for r in ss:
 f=screen/r['filename']; assert digest(f)==r['sha256']
 (P('assets/final')/f.name).write_bytes(f.read_bytes())
for r in csv.DictReader(open('../docs/evidence/R9_FINAL_ARTIFACT_MANIFEST.tsv'),delimiter='\t'):
 f=next(P('../submission-staging').glob('T05_*System'))/r['relative_filename']
 assert digest(f)==r['sha256']
 if f.suffix=='.png' or f.name[:2] in ('01','02'):assert digest(P('assets')/f.name)==r['sha256']
for f in P('../docs/diagrams').glob('*.drawio'):assert digest(P('diagrams')/f.name)==digest(f)
p=P('../app');pk=json.loads((p/'package.json').read_text());lock=json.loads((p/'package-lock.json').read_text())['packages']
pins=pk['dependencies']|pk['devDependencies']
for k,v in pins.items():
 name='node_modules/'+k
 assert v==lock[name]['version']==json.loads((p/name/'package.json').read_text())['version']
P('build/final/pins.json').write_text(json.dumps(pins,indent=1))
# Each group starts with the first line of a printed checklist item
pages=P('build/DBM.txt').read_text().split('PAGE ')[1:]
starts=['Cover page:|Certificate:|CCA evaluation|Declaration:|Acknowledgement:|Abstract:|Table of contents:|List of figures|1.1 |1.2 |1.3 |1.4 |1.5 |1.6 ','2.1 |2.2 |2.3 |3.1 |3.2 |3.3 |3.4 |4.1 |4.2 |4.3 |4.4 |4.5 |5.1 |5.3 |5.4 |INSERT,|at least two JOIN|at least two sub','aggregate functions|query optimisation|5.5 |5.6 |Table 6.1 |Table 6.2 |Table 6.3 |Home,|One screenshot|At least one error|Search results|Every screenshot|8.1 |8.2 |References in|Appendix:','Times New Roman|1.5 line|A4 margins|Figures numbered|[Project Title]|25–35 |Same title|Instructions page|For a team|Table of contents']
data=[]
for j,pg in enumerate(pages):
 a=starts[j].split('|');i=0
 for ln in pg.splitlines():
  if not ln.strip() or ln.startswith(('Chapter ','References and appendix')) or re.match(r'^\d / 4',ln):continue
  if i<len(a) and ln.startswith(a[i]):i+=1;data.append([f'C{j+1}.{i:02}',ln])
  elif i:data[-1][1]+=' '+ln
 assert i==len(a),(j,i,a)
P('build/final/checklist.json').write_text(json.dumps(data,indent=1,ensure_ascii=False))
print(len(data),'requirements',len(pins),'package pins')
