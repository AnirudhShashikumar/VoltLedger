from pathlib import Path as P
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import math,shutil,hashlib,csv,pypdfium2 as pdf
a=P('assets');e=P('../docs/evidence');s=next(P('../submission-staging').glob('T05_*System'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for r in csv.DictReader(open(e/'R9_FINAL_ARTIFACT_MANIFEST.tsv'),delimiter='\t'):
 f=s/r['relative_filename']
 assert sha(f)==r['sha256']
 if f.suffix=='.png' or f.name[:2] in ('01','02'):shutil.copyfile(f,a/f.name)
assert (a/'smoke.png').is_file(), 'Retain the reviewed M7.1 capture in assets.'
for f in P('../docs/diagrams').glob('*.drawio'):shutil.copyfile(f,P('diagrams')/f.name)
for name,b in [('T',''),('B',' Bold')]:pm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/Times New Roman'+b+'.ttf'))
ink='#142f47';blue='#28577a';light='#eef4f8';teal='#145b57'
def start(i,h):
 global c
 c=Canvas(f'diagrams/3.{i}.pdf',pagesize=(432,h),invariant=True)
 c.setTitle(['','System Architecture','Admin Module','User Module','Data Flow Diagram'][i]);c.setAuthor('T05')
def txt(x,y,t,n=11,b=False,col=ink):
 c.setFillColor(HexColor(col));c.setFont('B' if b else 'T',n);c.drawCentredString(x,y-n*.32,t)
def box(x,y,w,h,t,sub='',dark=False):
 c.setFillColor(HexColor(ink if dark else light));c.setStrokeColor(HexColor(ink));c.rect(x-w/2,y-h/2,w,h,fill=1)
 txt(x,y+(7 if sub else 0),t,11.5,True,'#ffffff' if dark else ink)
 if sub:txt(x,y-8,sub,10.5,False,'#ffffff' if dark else ink)
def line(x,y,u,v):
 c.setStrokeColor(HexColor(teal));c.setLineWidth(1);c.line(x,y,u,v)
def arrow(x,y,u,v):
 line(x,y,u,v);t=math.atan2(v-y,u-x)
 for sign in [-1,1]:line(u,v,u-5*math.cos(t+sign*.48),v-5*math.sin(t+sign*.48))
start(1,235)
box(155,209,302,43,'Presentation  /  Browser','React and Tailwind shell • portal tests pending',True)
box(155,117,302,50,'Application  /  Next.js on Node.js','Zod configuration • sessions and pool unverified')
box(155,26,302,43,'Data  /  MySQL 8.4.13','Seven InnoDB tables and guarded procedures',True)
for y,a1,a2 in [(187,'Form input','Page or error'),(92,'Bound SQL','Rows or status')]:
 arrow(42,y,42,y-44);arrow(196,y-44,196,y);txt(91,y-21,a1);txt(251,y-21,a2)
box(375,175,103,44,'Identity','Separate registry')
line(306,129,368,129);arrow(368,129,368,153);txt(374,114,'Sign-in request',10)
line(390,153,390,141);arrow(390,141,306,141);txt(371,211,'Identity response',10)
c.save()
for i,role,blocks in [(2,'Administrator  /  proposed portal',[('Accounts','Consumers • meters'),('Billing','Readings • tariffs'),('Service','Receipts • complaints')]),(3,'Consumer  /  proposed portal',[('Own account','Profile • usage'),('Statements','Bills • receipts'),('Support','File • track a case')])]:
 start(i,112);box(216,95,244,29,role,'',True);line(216,80,216,65);line(71,65,361,65)
 for x,(t,u) in zip([71,216,361],blocks):arrow(x,65,x,49);box(x,26,136,45,t,u)
 c.save()
start(4,212)
box(216,195,142,28,'Administrator')
box(216,17,142,28,'Consumer')
c.setFillColor(HexColor(light));c.setStrokeColor(HexColor(ink));c.ellipse(132,66,300,146,fill=1)
for y,t in [(128,'0'),(108,'Electricity Bill'),(92,'Management System')]:txt(216,y,t,12,True)
for y1,y2,t,u in [(181,141,'Meter, reading, tariff,','payment and case action'),(31,71,'Account request,','bill selection and case')]:
 arrow(175,y1,175,y2);arrow(257,y2,257,y1)
 txt(93,(y1+y2)/2+6,t,10.5);txt(93,(y1+y2)/2-6,u,10.5)
for y,t in [(167,'Bills, balances,'),(155,'reports and case status'),(58,'Usage, statements,'),(46,'receipts and decisions')]:txt(343,y,t,10.5)
c.save()
for f in [*P('diagrams').glob('3.*.pdf'),*P('assets').glob('*.pdf')]:
 d=pdf.PdfDocument(f);d[0].render(scale=4 if f.name.startswith('3.') else 2.8).to_pil().save(P('assets')/(f.stem+'.png'))
