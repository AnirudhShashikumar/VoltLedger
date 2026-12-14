from pathlib import Path as P
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import math,shutil,hashlib,csv,pypdfium2 as pdf
for name,b in [('T',''),('B',' Bold')]:pm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/Times New Roman'+b+'.ttf'))
ink='#142f47';blue='#28577a';light='#eef4f8';teal='#145b57'
def start(i,h):
 global c
 c=Canvas(f'assets/final/3.{i}.pdf',pagesize=(432,h),invariant=True)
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
start(1,257)
box(155,230,302,44,'Presentation   /   Web browser','Public entry • administrator and consumer portals',True)
box(155,131,302,74,'','')
for y,t in [(154,'Application   /   Next.js on Node.js'),(137,'Authentication • authorisation • validation'),(123,'Billing services • PDF and CSV generation'),(109,'Parameterized mysql2 repositories')]:txt(155,y,t,11.5,y==154)
box(155,30,302,53,'Storage   /   MySQL 8.4.13 with InnoDB','Seven tables • constraints • indexes • procedures',True)
for y,u,t1,t2 in [(208,168,'Form data','Views or files'),(94,57,'Bound SQL','Rows or status')]:
 arrow(35,y,35,u);arrow(189,u,189,y);txt(89,(y+u)/2,t1);txt(244,(y+u)/2,t2)
box(375,200,106,48,'Local registry','File on disk')
box(375,62,106,48,'Session store','Server memory')
line(306,152,365,152);arrow(365,152,365,176);line(391,176,391,139);arrow(391,139,306,139)
line(306,124,391,124);arrow(391,124,391,86);line(365,86,365,110);arrow(365,110,306,110)
txt(375,242,'Identity services',11,True);txt(375,21,'Outside MySQL',10.5)
c.save()
for i,role,blocks in [(2,'Administrator sign-in   /   Dashboard and reports',[('Accounts','Consumers • meters'),('Billing','Readings • tariffs • bills'),('Service','Payments • complaints')]),(3,'Consumer sign-in   /   Personal dashboard',[('Profile','Meters • readings'),('Bills and payments','Authorised downloads'),('Complaints','File • track a case')])]:
 start(i,106);box(216,90,280,28,role,'',True);line(216,76,216,63);line(71,63,361,63)
 for x,(t,u) in zip([71,216,361],blocks):arrow(x,63,x,48);box(x,25,136,44,t,u)
 c.save()
start(4,212)
box(216,195,142,28,'Administrator')
box(216,17,142,28,'Consumer')
c.setFillColor(HexColor(light));c.setStrokeColor(HexColor(ink));c.ellipse(132,66,300,146,fill=1)
for y,t in [(128,'0'),(108,'Electricity Bill'),(92,'Management System')]:txt(216,y,t,12,True)
for y1,y2,t,u in [(181,141,'Consumer, meter, tariff,','reading, payment and case'),(31,71,'Account and bill requests,','complaint details')]:
 arrow(175,y1,175,y2);arrow(257,y2,257,y1)
 txt(93,(y1+y2)/2+6,t,10.5);txt(93,(y1+y2)/2-6,u,10.5)
for y,t in [(167,'Bills, balances,'),(155,'reports and case status'),(58,'Usage, statements,'),(46,'receipts and decisions')]:txt(343,y,t,10.5)
c.save()
for f in P('assets/final').glob('3.*.pdf'):
 d=pdf.PdfDocument(f);d[0].render(scale=4).to_pil().save(f.with_suffix('.png'))
