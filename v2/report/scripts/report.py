from pathlib import Path as P
from docx import Document
from docx.shared import Pt,RGBColor
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml import OxmlElement as O
from docx.oxml.ns import qn
from PIL import Image
from copy import deepcopy
import re,csv,json
F='Times New Roman'
title='ELECTRICITY BILL MANAGEMENT SYSTEM'
base='VoltLedger_DBMS_Mini_Project_Report_Correction_Draft'
ref=next(P('references').glob('*.docx'))
d=Document(ref);body=d._element.body;src=list(body);sections=[deepcopy(s._sectPr) for s in d.sections]
db=P('../database');ev=P('../docs/evidence')
def rows(f):return list(csv.reader(open(ev/f),delimiter='\t'))
meta=rows('R9_REPLAY_METADATA.tsv')
assert meta==rows('R3_METADATA_TEST.tsv')
ddl=(db/'migrations/001_initial_schema.sql').read_text()
routine=(db/'migrations/002_guarded_operations.sql').read_text().splitlines()
ddlmap=dict((m.group(1),m.group()) for m in re.finditer(r'CREATE TABLE (\w+) \(.*?;',ddl,re.S))
cols={t:[r for r in meta if r[0]=='COLUMN' and r[1]==t] for t in ddlmap}
assert len(cols)==7 and sum(map(len,cols.values()))==42
for i,s in enumerate(d.sections):
 if i>=3:
  for t in s.header._element.xpath('.//w:t'):t.text=t.text.replace('[Project Title]',title)
  for t in s.footer._element.xpath('.//w:t'):t.text=t.text.replace('BMSITM','BMSIT&M')
  for h in (s.header,s.footer):
   for x in h._element.xpath('.//w:highlight'):x.getparent().remove(x)
def elem(tag,**kwargs):
 x=O('w:'+tag)
 for k,v in kwargs.items():x.set(qn('w:'+k),str(v))
 return x
for s in sections:
 for num in s.xpath('w:pgNumType'):s.remove(num)
for idx,fmt in [(2,'lowerRoman'),(3,'decimal')]:
 s=sections[idx];s.insert(s.index(s.find(qn('w:pgMar')))+1,elem('pgNumType',fmt=fmt,start=1))
for x in src:body.remove(x)
body.append(sections[-1])
def add(e):body.insert(len(body)-1,e)
def pp(i):return Paragraph(src[i],d)
def orig(i):
 e=src[i];add(e)
 for t in e.xpath('.//w:t'):
  if '[' in t.text:
   t.text=re.sub(r'\[([^]]+)\]',lambda m:title if 'PROJECT TITLE' in m[1].upper() else '_'*(10 if 'USN' in m[1] or '1BY' in m[1] else 15 if i in (45,72,77) else 22),t.text)
  if '1/2/3/4/5' in t.text:t.text=t.text.replace('1/2/3/4/5','____')
 for x in e.xpath('.//w:highlight'):x.getparent().remove(x)
def fmt(r,n,b=False):
 r.font.name=F;r.font.size=Pt(n);r.bold=b;r.font.color.rgb=RGBColor(0,0,0)
 return r
def seg(p,s,n=12,b=False):
 for i,v in enumerate(s.split('*')):
  if v:fmt(p.add_run(v),n,b or i%2==1)
def setup(p,a=3,sp=1.5,bef=0,aft=4):
 f=p.paragraph_format;f.alignment=a;f.line_spacing=sp;f.space_before=Pt(bef);f.space_after=Pt(aft);f.widow_control=True
 f.left_indent=Pt(0);f.right_indent=Pt(0);f.first_line_indent=Pt(0)
br=False;pg=0;toc=[];figs=[];tabs=[]
def para(s='',n=12,b=False,a=3,sp=1.5,bef=0,aft=4,level=0):
 global br
 p=d.add_paragraph(style='Heading '+str(level) if level else None);setup(p,a,sp,bef,aft);seg(p,s,n,b)
 if br:p.paragraph_format.page_break_before=True;br=False
 if level:p.paragraph_format.keep_with_next=True
 return p
def end(i):
 e=body[-2]
 if e.tag!=qn('w:p'):
  p=para('',sp=Pt(1),aft=0);e=p._p
 pr=e.get_or_add_pPr()
 for x in pr.xpath('w:sectPr'):pr.remove(x)
 pr.append(sections[i])
def page():
 global br,pg
 pg+=1;br=True
def chap(i,t):
 global pg
 end(i+1);pg+=1;toc.append([str(i),t,pg])
 para('CHAPTER '+str(i)+'\n'+t.upper(),16,True,1,aft=7,level=1)
def heading(t):
 no,name=t.split(' ',1);toc.append([no,name,pg]);l=2 if no.count('.')==1 else 3
 para(t,14 if l==2 else 12,True,0,bef=4,aft=3,level=l)
def sub(t):para(t,12,True,0,bef=4,aft=3).paragraph_format.keep_with_next=True
def points(data,number=False):
 for i,s in enumerate(data):
  p=para((str(i+1)+'.' if number else '•')+'\t'+s,aft=3);f=p.paragraph_format;f.left_indent=Pt(20);f.first_line_indent=Pt(-20);f.tab_stops.add_tab_stop(Pt(20))
def grid(data,w,n=11,pad=3,sp=1.12,idx=False):
 t=d.add_table(rows=0,cols=len(w));t.autofit=False
 w=[v*432/sum(w) for v in w]
 for c,y in zip(t.columns,w):c.width=Pt(y)
 b=elem('tblBorders')
 for k in ['top','left','bottom','right','insideH','insideV']:b.append(elem(k,val='single',sz=5,color='4D4D4D'))
 prop=t._tbl.tblPr;prop.insert(2,b)
 mar=elem('tblCellMar')
 for z in ['left','right']:mar.append(elem(z,w=80,type='dxa'))
 prop.append(mar)
 for i,r in enumerate(data):
  if isinstance(r,str):r=r.split('|')
  assert len(r)==len(w),r
  row=t.add_row();pr=row._tr.get_or_add_trPr();pr.append(elem('cantSplit'))
  if not i:pr.append(elem('tblHeader'))
  for j,(cell,v) in enumerate(zip(row.cells,r)):
   cell.width=Pt(w[j]);cell.vertical_alignment=1
   if not i:cell._tc.get_or_add_tcPr().append(elem('shd',fill='E5E5E5'))
   p=cell.paragraphs[0];setup(p,1 if idx and j!=1 else 0,sp,pad,pad)
   seg(p,str(v),n,not i or idx and j==1 and '.' not in r[0])
 return t
def tab(no,t,*args,**kw):
 tabs.append([no,t,pg]);para('Table '+no+'  '+t,12,True,1,bef=5,aft=3).paragraph_format.keep_with_next=True;grid(*args,**kw)
def pic(pattern,crop=None):
 f=next(P('assets').glob(pattern+'.png'))
 p=para(a=0 if crop else 1,sp=1.0,bef=3,aft=2);p.paragraph_format.keep_with_next=True
 w,h=Image.open(f).size
 x,y,u,v=crop or (0,0,w,h)
 width={'3.2':366,'3.3':366,'3.4':395}.get(pattern,432);obj=p.add_run().add_picture(str(f),width=Pt(width),height=Pt(width*(v-y)/(u-x)))
 for side in 'TBLR':obj._inline.set('dist'+side,'0')
 if crop:
  b=obj._inline.xpath('.//pic:blipFill')[0];r=O('a:srcRect')
  for k,z in zip('ltrb',(x/w,y/h,1-u/w,1-v/h)):r.set(k,str(round(z*100000)))
  b.insert(1,r)
def figure(no,t,f,crops=None):
 for crop in crops or [None]:pic(f,crop)
 figs.append([no,t,pg]);para('Fig. '+no+'  '+t,12,True,1,aft=5)
def code(s):
 s='\n'.join(l.rstrip() for l in s.strip().splitlines() if l.strip() and not l.startswith('--'))
 p=para('',a=0,sp=1.27 if 15<=pg<=18 else 1.08,bef=4,aft=6);p.paragraph_format.left_indent=Pt(6);p.paragraph_format.right_indent=Pt(4)
 p._p.pPr.insert(0,elem('shd',fill='F4F4F4'))
 if 15<=pg<=18:
  s=s.replace(' REFERENCES ','\n        REFERENCES ').replace(' AS (DATE_ADD','\n        AS (DATE_ADD').replace("CHECK (method IN", "CHECK (method IN").replace("('CASH',", "\n        ('CASH',").replace("('OPEN', 'IN_PROGRESS', 'RESOLVED')","\n        ('OPEN', 'IN_PROGRESS', 'RESOLVED')").replace(' <> (bill_id','\n        <> (bill_id').replace('AND resolution_note IS NULL','\n            AND resolution_note IS NULL').replace('OR CHAR_LENGTH','\n        OR CHAR_LENGTH')
  s='\n'.join(l for l in s.splitlines() if l.strip())
 for i,v in enumerate(re.split(r'(\b(?:CREATE TABLE|INSERT INTO|UPDATE|DELETE FROM|WHERE|SELECT|FROM|GROUP BY|ORDER BY|LEFT JOIN|INNER JOIN|HAVING|PRIMARY KEY|FOREIGN KEY|UNIQUE KEY|CONSTRAINT|WITH|START TRANSACTION|COMMIT|ROLLBACK)\b)',s)):
  if v:fmt(p.add_run(v),10.5,i%2==1)
def sql(i):return next((db/'queries').glob(f'Q{i:02}*.sql')).read_text()
def op(key):return next((db/'optimization').glob('O01_'+key+'*.sql')).read_text()
for i in range(15,39):orig(i)
pp(27).add_run('   •   T05, Batch 2')
end(1)
for i in range(39,92):
 if i in [52,58,70,78,91]:continue
 orig(i)
 if i in (53,59,71,79):pp(i).paragraph_format.page_break_before=True
 if i==44:para('Unsigned form for faculty review. Certification and approval are pending.',12,False,1,aft=8).runs[0].italic=True
 if i==83:pp(i).clear();seg(pp(i),'We thank ______________________, Professor and Division Head, Department of Computer Science and Engineering, for coordinating the project work.')
 if i==80:pp(i).clear();seg(pp(i),'We thank the people who helped us develop VoltLedger and examine how an electricity bill can be traced to its meter readings, tariff and receipts.')
 if i==77:
  for row in Table(src[i],d).rows[1:]:row.height=Pt(48)
abstract=[
'A monthly electricity bill depends on two readings from the same meter and the tariff in force for that period. A transcription error can distort consumption for two consecutive months. Manual calculations can also charge every unit at the highest rate reached. When receipts and complaints are kept separately, staff may struggle to distinguish a partial payment from a missed payment or to reconstruct the charge a consumer disputes. A reliable billing record must therefore connect the original observations, the amount issued and the subsequent account activity.',
'VoltLedger implements the database for an Electricity Bill Management System and provides a tested web application scaffold. The intended administrator module manages consumers, meters, readings and tariff schedules, issues bills, records payments and resolves complaints. The consumer module will show individual statements and receipts and allow consumers to follow their complaints. The presentation layer uses React and Tailwind CSS within the Next.js App Router. TypeScript and Zod support server configuration checks. Later source adds a database client and session handling. Live database connectivity and authenticated portal operations await verification.',
'The MySQL design maps seven entities to seven relations in third normal form. Composite foreign keys bind each bill to its opening and closing readings. Stored procedures allocate consumption to progressive slabs, round each charge and prevent payments above the balance. An independent calculation reproduced all 72 bills in a synthetic dataset of 300 records. At the close of 9 December 2026, payments of INR 44,104.63 against charges of INR 71,812.43 left INR 27,707.80 outstanding. A separate replay passed 126 assertions. These results establish a reproducible basis for checking the future application against the database.']
orig(92);pp(92).paragraph_format.page_break_before=True
for t in abstract:para(t,aft=7)
para('*Keywords*   Electricity billing, progressive tariffs, MySQL, normalisation, transaction processing.')
anchor=body[-2]
chap(1,'Introduction')
heading('1.1 Overview')
para('A database organises related facts. A database management system (DBMS) lets several users define, retrieve and change those facts under common rules. It controls concurrent access and provides transactions so that an interrupted operation need not leave a partial change [1].')
para('In a relational database, a row represents one fact at a chosen level of detail. A candidate key identifies that row uniquely and minimally. Foreign keys connect related rows. Structured Query Language (SQL) expresses both the rules for storing data and the questions users ask of it.')
para('An electricity meter records a cumulative quantity. The difference between consecutive readings gives the energy consumed in a month. A progressive tariff divides that quantity into bands and prices only the units within each band at its rate.')
para('VoltLedger connects those observations to a bill. When a consumer disputes a balance, an operator can reconstruct the energy charge, find every receipt for the bill and follow the complaint to its resolution.')
heading('1.2 Motivation')
points(['A copied reading can change both the closing value of one month and the opening value of the next.','Manual slab calculations can apply the wrong rate at a boundary.','Two operators may issue the same monthly bill twice.','A payment date alone does not show whether a bill has been settled.','A general complaint and a disputed bill need different ownership checks.','One shared record lets staff answer a query without reconciling separate ledgers.'])
page()
heading('1.3 Problem Statement')
para('The assigned problem identifies errors in meter readings and bill calculations, together with complaints that go untracked. The system must calculate electricity bills from meter readings using slab-based tariffs and track both payments and complaints.')
para('A useful answer to a disputed charge must identify the meter, the billing month, both observations, the rates that applied and the receipts credited by a stated date.')
heading('1.4 Objectives')
points(['Model the seven entities in Chen notation with explicit cardinalities, participation and identification of weak readings.','Translate the model into third normal form (3NF) and implement its keys, checks and referential constraints in MySQL.','Calculate reproducible progressive charges, preserve posted facts and manage payments and complaints under concurrent access.','Develop joins, subqueries and grouped reports, then compare query plans before and after adding a trial index.','Connect forms for Create, Read, Update and Delete (CRUD) to the database and explain validation failures safely.','Provide secure sign-in and enforce administrator and consumer permissions on every protected operation.'],True)
heading('1.5 Scope and Limitations')
para('Administrators will maintain records and post transactions. Consumers will inspect their own accounts and raise complaints. The database supports monthly periods, fixed meter ownership and simulated receipts. The verified web page demonstrates startup only. All records are synthetic. Live payments, smart meter feeds and production deployment lie outside this demonstration.')
heading('1.6 Relevance to SDG 9')
para('SDG 9 addresses industry, innovation and infrastructure [2]. A billing service supports reliable digital infrastructure when staff can trace a charge to its inputs and recover a consistent account after a failed transaction. The project evaluates those database properties without estimating wider social impact.')
chap(2,'Requirement Specification')
heading('2.1 Functional Requirements')
para('These functions have database evidence. Browser verification is pending.')
for t in [
'*Consumer management.* Identify each account by a unique reference. Change contact details and delete only an unused profile.',
'*Meter management.* Associate each meter number with one consumer and retain its installation date and service state.',
'*Reading entry.* Record one cumulative value per meter and monthly boundary. Reject decreases and protect billed observations.',
'*Tariff schedules.* Publish a complete set of increasing breakpoints for a new effective month without changing prior charges.',
'*Bill calculation.* Subtract consecutive readings, price the units in each slab and post one amount per meter and month.',
'*Bill retrieval.* Join the consumer, meter and two readings to show the source of each charge.',
'*Payment recording.* Accept partial or full receipts, recognise an identical retry and reject a conflicting receipt or excess amount.',
'*Outstanding balances.* Sum receipts by bill at the cutoff and distinguish overdue balances from amounts still within term.',
'*Complaint registration.* Accept a general complaint or a dispute about a bill owned by the filing consumer.',
'*Complaint resolution.* Check the expected state before advancing a case and require a dated note on resolution.',
'*Search and reporting.* Filter bills by period and aggregate consumption by account. Interactive reports await verification.']:para(t,aft=1)
para('*Implemented.* Server checks and a status page work. *Pending access.* Administrators manage records. Consumers see only their own data.')
page()
heading('2.2 Non-Functional Requirements')
para('*Performance.* The local single-user target for filtering, bill detail and dashboard requests is a 95th percentile of at most three seconds. A query plan alone cannot verify this target.')
para('*Reliability and integrity.* A failed write must roll back. Missing parents, duplicate business keys and incompatible dates must fail even under concurrent requests.')
para('*Financial correctness.* Keep exact decimals, round by slab and reconcile billed amounts to receipts and outstanding balances at a fixed cutoff.')
para('*Security and usability.* Require verified sessions, ownership checks and protection against cross-site submissions. Provide keyboard access, visible focus and clear recovery messages.')
para('*Maintainability and reproducibility.* Keep SQL under version control, pin dependencies and repeat tests on an isolated fixture with known totals.')
heading('2.3 Hardware and Software Requirements')
para('Table 2.1 and Table 2.2 describe the observed development host and tested toolchain. Minimum hardware requirements have not been benchmarked.')
tab('2.1','Hardware Requirements',['Component|Observed configuration','Processor|Apple M5, ARM64 (Mac17,3)','Memory|16 GiB unified memory','Storage|218 GiB free at the M7.1 inspection'],[130,302])
tab('2.2','Software Requirements',['Component|Version or use','Operating system|macOS 27.2.1 (26B131)','Database and client|Homebrew MySQL 8.4.13, InnoDB, MySQL Workbench 26.10.0','Framework|Next.js 16.5.1, React 19.3.1, TypeScript 6.0.3','Runtime and styles|Node.js 24.24.0, npm 11.21.3, Tailwind CSS 4.3.5','Validation and driver|Zod 4.6.7, mysql2 3.26.6 (installed, connection pending)','Tests and browser|Vitest 5.1.2, Playwright 1.65.2, Chromium 159.0.8154.6'],[126,306])
chap(3,'System Analysis and Design')
heading('3.1 Existing System and Proposed System')
para('In a fragmented register, a clerk may copy an account name into each monthly statement. If the name changes, older copies disagree. A receipt entered in a second file can reduce the apparent debt twice when staff combine the files by account rather than by bill.')
para('VoltLedger keeps one account profile, links each meter to its owner and groups receipts by bill before computing balances. A bill retains its posted amount while the balance changes with each receipt. A complaint can therefore identify the disputed charge without copying account details.')
heading('3.2 System Architecture')
para('Fig. 3.1 separates what the browser displays, what the server must authorise and what MySQL enforces. Arrows describe the intended exchanges between tiers.')
figure('3.1','System Architecture','3.1')
para('The design places identity outside the seven billing tables. The initial proposal considered an external provider. Later source uses a separate local registry, password hashing and cookie sessions. End-to-end verification must still show that each authenticated request stays within its permitted scope.')
page()
heading('3.3 Module Description')
heading('3.3.1 Admin Module')
para('In Fig. 3.2 administrators register meters and readings, apply the published tariff and use the bill as a reference for receipts and disputes.')
figure('3.2','Admin Module','3.2')
heading('3.3.2 User Module')
para('In Fig. 3.3 consumers check their usage and dispute a charge on their own bill.')
figure('3.3','User Module','3.3')
heading('3.4 Data Flow Diagram')
para('Fig. 3.4 treats the whole service as process 0. Arrows name the inputs and outputs.')
figure('3.4','Data Flow Diagram (Level 0)','3.4')
chap(4,'Database Design')
heading('4.1 Entity Relationship Diagram')
para('Fig. 4.1 uses Chen notation to distinguish six strong entities from one weak entity. Underlined attributes identify strong entities. Double lines mark total participation. Each endpoint gives the minimum and maximum number of related instances.')
figure('4.1','Entity Relationship Diagram','01_*',[(104,95,3164,2292)])
para('A meter belongs to exactly one consumer, while a consumer may own several meters or none. The double rectangle identifies METER_READING. Its partial key, the reading month, becomes unique only in combination with the owner meter through the double diamond Records.')
para('Every bill requires both an opening and a closing observation. One boundary can close the preceding bill and open the next. A reading can participate at most once in each role. An unused baseline is valid before the first bill.')
page()
heading('4.2 Entities and Attributes')
para('Table 4.1 maps the conceptual names to the physical columns. Bold attributes form the primary key. A foreign key may also participate in a primary or alternate key.')
relationships=['Owns meters and files general complaints.','Has one owner, many readings and bills.','Identified by its meter. Opens or closes bills.','Supplies one band of a derived schedule.','Uses two readings. Receives payments and may be disputed.','Credits exactly one bill.','Names either one consumer or one bill.']
entities=['Entity|Physical attributes|Relationships']
for (t,rs),rel in zip(cols.items(),relationships):
 pk=[r[5] for r in meta if r[0]=='INDEX' and r[1]==t and r[2]=='PRIMARY']
 entities.append([t.upper(),', '.join('*'+r[3]+'*' if r[3] in pk else r[3] for r in rs),rel])
tab('4.1','Entities and Attributes',entities,[109,199,124],11,4,1.18)
sub('What a stored fact means')
para('The register value is a measurement at a boundary. Consumption is the difference between two such facts. A posted amount records the financial decision at issue. Later payments change the amount outstanding without rewriting either the observations or the original charge.')
para('A general complaint identifies the consumer directly. For a disputed bill, the owner follows from the bill and meter. Storing both identifiers would allow two conflicting owners for one case. The exclusive choice removes that ambiguity.')
page()
heading('4.3 Relational Schema')
para('The arrows in Fig. 4.2 point from each foreign key to its parent key. Two arrows carry pairs of columns. A date alone could match readings from many meters.')
figure('4.2','Relational Schema Diagram','02_*',[(115,95,3164,2292)])
para('*F1–F3.* The meter references its consumer. A reading and a bill each reference the meter. *F4–F5.* The opening and closing pairs each reference the full reading key. MySQL generates closing_month by adding one calendar month to opening_month.')
para('*F6–F8.* A payment references one bill. The two nullable complaint references lead to a consumer or a bill, with exactly one reference present.')
para('*Tariff applicability.* Select the greatest effective month no later than the opening month and use all breakpoints in that schedule. A single tariff row represents only one band. There is no bill-to-tariff foreign key. Publication rules protect previously billed months against retrospective rate changes.')
page()
heading('4.4 Normalisation')
para('A functional dependency X → Y means that two rows agreeing on X must agree on Y. A prime attribute belongs to at least one candidate key [1]. Consider a statement with two receipts. The sequence below is an explanatory ordinal within a bill.')
para('*Unnormalised form.* Statement(bill, meter, month, owner, name, issue, due, readings, charge, {sequence, receipt, amount, time, method}) contains a repeating group of receipts. Adding another payment changes the size of that group.')
para('*1NF.* Flatten the paid statements to one StatementReceipt row per receipt with separate opening and closing readings. Candidate keys are receipt_ref, (bill_id, sequence) and (meter_number, opening_month, sequence). Each field is atomic, but every payment repeats the header.')
para('*2NF.* bill_id → issue, due, charge and readings. The meter and month together also determine these facts. meter_number → consumer_id, consumer_ref and name. These determinants are proper subsets of composite keys. Split the projection into the following relations.')
points(['Statement(bill_id, meter_number, opening_month, issued_on, due_on, opening_kwh, closing_kwh, posted_amount).','Receipt(bill_id, sequence, receipt_ref, payment_amount, posted_at, method).','MeterProfile(meter_number, consumer_id, consumer_ref, consumer_name).'])
para('*3NF.* consumer_id → consumer_ref, consumer_name still holds in MeterProfile. Split it into Meter(meter_number, consumer_id) and Consumer(consumer_id, consumer_ref, consumer_name). Each join uses a shared determinant of one part, so the paid projection can be reconstructed without spurious receipts.')
para('The physical model shares boundary readings across statements, uses payment_id and receipt_ref instead of the temporary ordinal, and stores tariff and complaint facts separately. A bill can be inserted before payment. Editing a name changes one row, and removing a disposable receipt from the example cannot erase the statement. An outer join retains unpaid bills.')
page()
sub('Normal forms of the seven relations')
para('All columns hold scalar values. No nonprime fact depends on part of a candidate key. For 3NF, every nontrivial dependency X → A must have a superkey on the left or a prime attribute on the right.')
para('*Consumer and meter.* Either account identifier determines the profile. Either meter identifier determines its single owner and installation facts. Owner details stay in consumer.')
para('*Meter reading and tariff.* A reading needs both meter and month. A rate needs both effective month and lower bound, or its unique tariff ID. Neither component alone fixes the observed value or rate.')
para('*Payment and complaint.* The payment ID or receipt reference determines all receipt facts. A complaint ID determines its context, text and state. Many cases may concern the same bill, so the bill cannot determine a case outcome.')
para('*Bill.* Its candidate keys are bill_id, (meter_id, opening_month) and (meter_id, closing_month). On valid first-of-month dates each month determines the other. Neither month alone determines the meter, yet both months are prime. These dependencies satisfy 3NF and violate Boyce–Codd normal form. The due date is independently assignable.')
heading('4.5 Constraints')
para('The replay catalogue contains 13 candidate keys, comprising seven primary keys (PK) and six alternate keys (AK) enforced by UNIQUE. It also contains eight foreign keys (FK), 23 enforced CHECK constraints and 17 indexes. All foreign keys use NO ACTION on update and delete. InnoDB rejects a change that would orphan a child [3].')
para('Tables 4.2 to 4.8 describe all 42 columns. NN means NOT NULL, AI means AUTO_INCREMENT and nullable fields default to NULL. In bill, AK1 pairs the meter with opening_month and AK2 pairs it with closing_month. Times use UTC and billing dates use the local calendar.')
descs=[
['PK, AI|Internal identifier','AK, nonblank|Account reference','Nonblank|Account holder','Nonblank|Phone contact','If set, nonblank|Email contact','Nonblank|Service address','Default ACTIVE|ACTIVE or INACTIVE'],
['PK, AI|Meter identity','FK → consumer|Fixed owner','AK, nonblank|Device reference','Required|Installation date','Default ACTIVE|ACTIVE or RETIRED'],
['PK 1, FK → meter|Owner key','PK 2, day 1|Local boundary','≥ 0|Register in kWh','Default now|Entry time'],
['PK, AI|Band identity','AK 1, day 1|Schedule start','AK 2, ≥ 0|Inclusive threshold','> 0|Rupees per unit'],
['PK, AI|Statement identity','FK, both AKs|Meter in both pairs','AK1, opening FK|Billing month','AK2, closing FK|Stored next month','Required|Issue date','After issued_on|Payment deadline','≥ 0|Posted charge'],
['PK, AI|Payment identity','FK → bill|Credited bill','AK, nonblank|Retry reference','> 0|Receipt value','Default now|Posting time','Allowed method|Recorded channel'],
['PK, AI|Case identity','FK, exclusive|General case owner','FK, exclusive|Disputed bill','Nonblank|Short heading','Nonblank|Case narrative','Default now|Filing time','Default OPEN|Current state','If resolved|At or after opening','If resolved|Nonblank outcome']]
def dictionary(i):
 t=list(cols)[i];data=['Column|Data Type|Constraint|Description']
 for r,z in zip(cols[t],descs[i],strict=True):
  rule,meaning=z.split('|')
  data.append([r[3],r[4].upper(),('NN, ' if r[5]=='NO' else 'NULL, ')+rule,meaning])
 tab('4.'+str(i+2),'Description of '+t+' Table',data,[104,102,112,114],10.5,2.6,1.12)
page()
para('Table 4.2 identifies an account independently of its contact details. Table 4.3 assigns each meter to one such account.')
dictionary(0);dictionary(1)
para('Table 4.4 gives the weak reading key. A mid-month installation becomes eligible at the next monthly boundary.')
dictionary(2)
para('Register values may stay equal for zero use. A correction must preserve the order of neighbouring readings and cannot change a boundary used on a posted bill.')
page()
para('Table 4.5 stores one lower bound per band. Table 4.6 records the resulting charge. The last band has no finite upper bound.')
dictionary(3);dictionary(4)
para('Table 4.7 records each receipt separately. The permitted methods are CASH, UPI and BANK_TRANSFER. A method describes a simulated entry.')
dictionary(5)
para('The default time in Tables 4.4 and 4.7 and the filing time in Table 4.8 use CURRENT_TIMESTAMP(6). Monetary amounts retain two decimal places, readings three and rates four.')
page()
para('Table 4.8 stores the current complaint state and the outcome of a resolved case. The two possible references are individually nullable and jointly constrained.')
dictionary(6)
para('An OPEN or IN_PROGRESS case has no resolution note or time. RESOLVED requires both, with a nonblank note and a time no earlier than filing. The procedure checks that the caller saw the current state before changing it. This protects the terminal decision without a separate history table.')
sub('From observation to posted amount')
para('For September 2026, meter 4 moved from 1,400.004 to 1,550.004 kWh. The difference was 150.000 kWh. The first 100.000 units at INR 3.0000 cost INR 300.00. The next 50.000 at INR 4.5000 added INR 225.00. The remaining two bands contributed zero. Bill 4 therefore records INR 525.00.')
para('Charging all 150 units at the second rate would give INR 675.00, an excess of INR 150.00. This example explains why each breakpoint is a separate tariff fact and why the billing routine checks that the sum of the allocations equals the observed consumption.')
chap(5,'Implementation')
heading('5.1 Database Tool (Back End)')
para('MySQL 8.4.13 runs the seven InnoDB tables and stored procedures. The command-line client replayed the consolidated script in an empty schema. MySQL Workbench displayed the assessed SQL, result grids and execution plans.')
heading('5.2 Front End and Connectivity')
para('The Next.js App Router serves a React page styled with Tailwind CSS and a local shadcn/ui badge [4], [5]. Strict TypeScript checks the source [6]. Zod validates server settings. Later source adds mysql2 pools, invitation activation, sign-in and role-specific dashboards with Recharts 3.11.3. Live integration remains unverified.')
heading('5.3 Table Creation')
para('The following statements come from the verified schema migration. A unique reference distinguishes consumers who share a name. Explicit binary collations preserve exact comparisons for business identifiers and state codes.')
def create(*names):
 for name in names:code(ddlmap[name])
create('consumer')
page()
sub('Meters, monthly observations and tariff breakpoints')
para('The meter must exist before its first observation. A schedule can be published independently of any particular meter.')
create('meter','meter_reading','tariff')
page()
sub('Billing periods and receipts')
para('The opening and closing key pairs permit the same boundary to serve adjacent bills. Each receipt references one statement.')
create('bill','payment')
page()
sub('Complaint ownership and resolution')
para('The two IS NOT NULL predicates must have different truth values. The second compound check prevents a case from appearing resolved without an outcome.')
create('complaint')
para('The migration created all seven tables before installing the routines. Table creation commits implicitly in MySQL. The replay therefore checked for an empty schema before executing DDL. The later transaction around the assessed data changes has a separate rollback boundary.')
page()
heading('5.4 SQL Queries and Query Optimisation')
heading('5.4.1 Data Manipulation (Insert, Update, Delete)')
para('Q01 creates a disposable consumer. Fig. 5.1 shows one inserted row with the default ACTIVE status. The Workbench figures reproduce result panels at page width.')
def shot(i,t,crops):
 figure('5.'+str(i),t,f'Q{i:02}*' if i<9 else f'O01_0{i-8}*',crops)
code(sql(1));shot(1,'Q01 — Inserted consumer',[(502,1306,1950,1405)])
para('Q02 changes the phone only for the ID and reference captured above. Fig. 5.2 confirms one update and the new suffix 0101.')
code(sql(2));shot(2,'Q02 — Updated contact',[(502,1306,1540,1405)])
page()
sub('Q03 — Safe deletion and rollback')
para('Q03 counts the disposable profile’s dependencies before deleting it. Fig. 5.3 shows that the statement deleted one row and left no match.')
code(sql(3))
shot(3,'Q03 — Deletion and remaining count',[(502,1380,1220,1480)])
para('All three statements use the same owner session. Each mutation captures ROW_COUNT() immediately. The insert supplies the identifier for the update, and the delete requires exactly one previous update and no dependent meter or general complaint. A bill dispute would require a meter.')
para('The final rollback also removes the original insertion. A fresh count returned zero and the fixture fingerprints matched. An allocated identifier may still be consumed. A separate test rejected deletion of a consumer who owned a meter.')
page()
heading('5.4.2 Join Queries')
sub('Q04 — Reconstruct a bill from two readings')
para('Q04 returns one row per bill. Fig. 5.4 shows the two halves of the same leading rows, with identity at the top and measurements below.')
code(sql(4))
shot(4,'Q04 — Billing detail by meter and month',[(503,1255,1510,1575),(1510,1306,2600,1575)])
para('The first bill has identical readings of 987.501 kWh. Its zero charge is a valid observation. A missing reading would prevent issue. The two aliases match different dates on the same meter and therefore avoid multiplying rows across periods.')
para('The complete grid contained 72 bills covering 14,990.128 kWh. The sum of the posted amounts was INR 71,812.43.')
page()
sub('Q05 — Find amounts outstanding at the cutoff')
para('Q05 sums receipts before joining them to bills. Fig. 5.5 shows the leading results in matching row order across the two panels.')
code(sql(5))
shot(5,'Q05 — Outstanding balances and overdue flags',[(503,1308,1515,1487),(1515,1308,2825,1487)])
para('The UTC bound excludes midnight on 10 December in Bengaluru. LEFT JOIN retains bills without receipts and COALESCE supplies zero. Bill 16 has INR 596.25 billed and INR 268.31 paid, leaving INR 327.94. Of 39 positive balances, 21 were partial, 18 wholly unpaid and 30 overdue.')
page()
heading('5.4.3 Subqueries (Nested Queries)')
sub('Q06 — Compare a bill with the November mean')
para('Q06 computes a single average over all November bills. Fig. 5.6 shows the highest usage values above that benchmark. Both panels use the same row order.')
code(sql(6))
shot(6,'Q06 — November bills above mean usage',[(503,1307,1216,1443),(1216,1307,2260,1443)])
para('November usage was 5,358.010 kWh across 24 bills. The scalar subquery includes zero consumption in the denominator. Eleven bills exceeded 223.2504167 kWh. The comparison concerns individual bills, so a consumer with two meters can appear twice.')
page()
sub('Q07 — Consumers with unresolved complaints')
para('Q07 tests both ownership paths. Fig. 5.7 shows part of the nine-account result. Six accounts qualified on each path and three occurred in both.')
code(sql(7))
shot(7,'Q07 — Correlated complaint search',[(502,1308,1315,1442)])
heading('5.4.4 Aggregate and Reporting Queries')
para('Fig. 5.8 shows four November totals over 500 kWh after grouping by consumer.')
code(sql(8))
shot(8,'Q08 — November totals above 500 kWh',[(502,1308,1620,1530)])
page()
heading('5.4.5 Query Optimisation')
para('O01 totals collections for 19 November 2026 in Bengaluru. The same half-open UTC interval was used before and after indexing. EXPLAIN reports estimates and EXPLAIN ANALYZE measures the executed iterators [7].')
code('EXPLAIN FORMAT=TRADITIONAL\n'+op('payment'))
para('Fig. 5.9 shows ALL with 54 estimated rows. Each plan is shown in two strips.')
shot(9,'O01 — Baseline EXPLAIN',[(0,1305,1608,1414),(1608,1305,2940,1414)])
code(op('create'))
para('Fig. 5.10 confirms the trial index. Fig. 5.11 shows natural range access when the same EXPLAIN was repeated.')
shot(10,'O01 — Temporary payment index',[(0,1306,1730,1412)])
shot(11,'O01 — Indexed EXPLAIN',[(0,1355,1450,1455),(1450,1355,2740,1455)])
para('Fig. 5.12 confirms one receipt for INR 3,024.83 in both runs. Actual access fell from 54 rows to 1 in one loop each, a reduction of 53 ÷ 54 = 98.15%.')
shot(12,'O01 — Result comparison',[(0,1355,1310,1455)])
code(op('drop'))
para('Cleanup restored 17 indexes. The small warm fixture demonstrates selectivity. It cannot predict production latency or justify the extra storage and write cost by itself.')
page()
heading('5.5 Front-end Integration: CRUD and Error Handling')
para('Table 5.1 maps the administrator’s Consumers screen to its database operations. Pending means that the live screen and database result have yet to be verified together. The M7.1 smoke test covered only the status page.')
tab('5.1','CRUD Operations',['Operation|Screen and status|Database path|Validation and response','Create|Create consumer, pending|INSERT via create guard|Require a unique reference and contact fields. Explain conflicts beside the field.','Read|Consumer search and detail, pending|Scoped SELECT by ID or prefix|Check role, owner, filter and page size. Show an empty state for no matches.','Update|Update consumer, pending|UPDATE via edit guard|Check field length and record version. Prompt a reload after a stale edit.','Delete|Delete consumer, pending|DELETE via delete guard|Verify an unused, unbound account. Explain why a linked profile must be retained.'],[64,99,100,169],11,5,1.2)
sub('Connection and request handling')
para('Later server code defines separate mysql2 pools for the two roles, checks the database identity and uses execute with bound values. The server must verify the session, role and record ownership, validate the request, bind values and allow only approved sort columns. Consumer identifiers must come from the trusted account binding. These rules also apply to downloads.')
para('The server actions check request origin and use Zod for validation. The error handler maps invalid input to 400, duplicate keys and dependent deletes to 409, and unexpected failures to a generic 503 response. Browser tests must confirm that feedback is useful and contains no SQL or credentials.')
para('The application script defines app_create_consumer, app_update_consumer and app_delete_consumer separately from the certified schema. A live test must demonstrate both successful deletion and refusal for an existing meter owner.')
page()
heading('5.6 Triggers, Stored Procedures and Transactions')
para('Seven procedures enforce cross-row rules. The schema has no triggers.')
heading('5.6.1 Stored Procedures')
para('publish_tariff and issue_bill share a named lock. assert_tariff_schedule checks the bands. record_reading locks the meter to protect billed readings.')
def lines(start,stop):return '\n'.join(routine[start-1:stop])
code(lines(248,259))
para('In issue_bill, LEAD supplies the next threshold. The procedure checks the allocations, posts the sum of individually rounded charges and commits.')
heading('5.6.2 Transaction Handling')
code(lines(310,313))
para('post_payment locks the bill [8]. A matching retry reuses the receipt. A different amount on the same reference fails.')
code(lines(334,344))
para('Handlers roll back failures. file_complaint checks ownership. transition_complaint locks the case, permits progress or direct resolution and forbids reopening.')
chap(6,'Testing')
heading('6.1 Unit Testing')
para('Table 6.1 distinguishes MySQL rule checks from Vitest configuration tests. SL-12 tests rounding each band before summation.')
test=['Test ID|Module|Input or scenario|Expected|Actual|Status']
tw=[51,68,105,83,82,43]
tab('6.1','Unit Test Cases',test+['SL-01|Charge|0 kWh|No charge|INR 0.00|Pass','SL-03|Boundary|100 kWh|INR 300.00|INR 300.00|Pass','SL-10|Rounding|0.005 kWh at 3|INR 0.02|INR 0.02|Pass','SL-12|Two bands|Two INR 0.005 charges|INR 0.02|INR 0.02|Pass','U1|Target|Unexpected schema|Reject|Rejected|Pass','U2|Settings|Default startup|DB disabled|Smoke only|Pass','U3|Isolation|Test process with dev target|Reject|Rejected|Pass'],tw,10.5,2)
heading('6.2 Integration and System Testing')
para('Table 6.2 includes M7.1 startup tests. Live portal transactions remain unverified.')
tab('6.2','Integration and System Test Cases',test+['R3|Integrity|Constraint and routine suite|All checks pass|138 passed|Pass','R4|Repricing|Rebuild charges independently|Exact parity|72 bills, 288 bands|Pass','R5|Portfolio|8 queries × 4 runs|Same results|32 executions passed|Pass','R6|Index|Compare plans|Same sum|INR 3,024.83 both|Pass','R9|Replay|Empty target, full script|No violations|126 checks passed|Pass','M7.1|Build|Webpack and Vitest|Build and tests pass|Exit 0, 40 passed|Pass','M7.1a|Browser|Normal, narrow and blocked start|Render or refuse safely|3 passed|Pass'],tw,10.5,2)
page()
heading('6.3 Edge-Case Testing of Queries')
para('Table 6.3 gives representative observations. A rejection passes when it prevents the specified invalid state. Numeric codes identify database outcomes for testing, separate from the messages a user should see.')
tab('6.3','Edge-Case Test Cases',['Test ID|Input or condition|Expected result|Actual result|Status',
'Q03|Search for disposable reference after rollback|No match|COUNT returned 0|Pass',
'CN-02|Duplicate account reference|Unique key rejects|1062|Pass',
'CN-03|NULL full_name|Required field rejects|1048|Pass',
'RD-04|Negative register|Check fails|3819|Pass',
'MT-02|Meter without owner row|FK rejects|1452|Pass',
'MT-04|Delete meter owner|Keep parent|1451|Pass',
'BL-01|Closing reading belongs to another meter|Composite FK rejects|1452|Pass',
'BL-03|Missing closing reading|No bill|Guard rejected|Pass',
'BL-12|Issue same period twice|One bill only|Duplicate refused|Pass',
'PY-01|Pay 600 on 1,725|1,125 due|Partial, INR 1,125|Pass',
'PY-07|Offer 1,125.01 next|No overpayment|Rejected|Pass',
'CP-03/04|Both or neither context|Exclusive link|Both rejected|Pass',
'BL-23|Two issuers, same period|Single commit|One bill|Pass',
'PY-20|Two payments of 200 against 300|One succeeds|One posted, one refused|Pass',
'R9|Repeat on populated schema|Stop before DDL|3141, no change|Pass'],[58,127,99,100,48],10.5,3)
para('The clean replay independently matched 72 bills and 288 slab calculations. Its 126 assertions are reported once. Rehearsals and repeated executions of the same rule do not increase the number of distinct cases.')
chap(7,'Results and Snapshots')
para('The synthetic ledger contains 18 consumers, 24 meters, 96 readings, 16 tariff rows, 72 bills, 54 payments and 20 complaints. These 300 records cover September to November 2026 billing. At the end of 9 December in Asia/Kolkata, collections were INR 44,104.63 against INR 71,812.43 billed. The ratio was 61.4164% and the difference was INR 27,707.80.')
para('The Workbench results in Figs. 5.4 and 5.5 trace charges and balances. Six bills had zero value. Of the remaining 66, 27 were settled, 21 partly paid and 18 unpaid. Six complaints were open, six in progress and eight resolved.')
figure('7.1','Verified application scaffold at M7.1','smoke',[(247,204,1033,517)])
para('Fig. 7.1 shows the M7.1 page rendered by Chromium. Later dashboard and sign-in code has yet to produce verified portal results.')
sub('Evidence pending for the correction copy')
para('*Access and dashboards.* Home, sign-in and both dashboard views await capture. The source provides account activation by invitation. Faculty must confirm whether this satisfies the registration item.')
para('*Operations and results.* The four live CRUD views, an error state, search results, reports and a Workbench view of all seven stored tables are pending. An operator must also show a refused deletion of a linked profile.')
chap(8,'Conclusion and Future Enhancements')
heading('8.1 Conclusion')
para('The central design decision in VoltLedger is to preserve the evidence behind each bill. Seven relations in third normal form separate observations, rates, posted charges, payments and complaints while retaining their links to meters and consumers. Two composite references make the reading pair verifiable. A progressive calculation explains the amount due, and independent receipts explain how the balance changes. A disputed bill can be followed back to its owner without duplicating the account on the case.')
para('All 72 synthetic charges matched the independent calculation. Eight assessed queries demonstrated data changes, joins, subqueries and aggregation. The date index reduced the rows accessed for one selective report while preserving its result. The web scaffold passed its build and smoke checks. Completing authenticated database access, demonstrating safe CRUD and capturing the remaining screens are still required for application assessment.')
heading('8.2 Future Enhancements')
para('After the required workflows have been verified, the following extensions could be evaluated separately.')
points(['Reconcile a payment gateway reference with a posted receipt, including delayed and duplicate confirmations.','Import smart meter readings into a review queue so that a suspect register change can be checked before billing.','Offer optional reminders for due dates and complaint decisions with user-controlled notification preferences.','Provide a mobile view for statements and receipt downloads with the same ownership checks as the web application.','Benchmark larger datasets and simultaneous users before choosing permanent indexes or expanding deployment.','Compare seasonal usage across periods while accounting for missing readings and changes in meter coverage.'])
end(10);pg+=1;toc.append(['','References',pg]);para('REFERENCES',16,True,1,aft=13,level=1)
sources=[
('A. Silberschatz, H. F. Korth, and S. Sudarshan, Database System Concepts, 7th ed. McGraw-Hill, 2019.','https://www.db-book.com/'),
('United Nations, Department of Economic and Social Affairs, “Goal 9,” Sustainable Development Goals.','https://sdgs.un.org/goals/goal9'),
('Oracle, “FOREIGN KEY Constraints,” MySQL 8.4 Reference Manual, sec. 15.1.20.5.','https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html'),
('Vercel, “App Router,” Next.js Documentation.','https://nextjs.org/docs/app'),
('React, “Quick Start,” Learn React.','https://react.dev/learn'),
('Microsoft, “strict,” TypeScript TSConfig Reference.','https://www.typescriptlang.org/tsconfig/strict.html'),
('Oracle, “EXPLAIN Statement,” MySQL 8.4 Reference Manual, sec. 15.8.2.','https://dev.mysql.com/doc/refman/8.4/en/explain.html'),
('Oracle, “Locking Reads,” MySQL 8.4 Reference Manual, sec. 17.7.2.4.','https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html')]
from docx.opc.constants import RELATIONSHIP_TYPE as RT
for j,(name,url) in enumerate(sources,1):
 p=para(f'[{j}]\t{name} '+('' if j==1 else 'Accessed Dec. 13, 2026. [Online].')+'\n',a=0,aft=8)
 f=p.paragraph_format;f.left_indent=Pt(23);f.first_line_indent=Pt(-23);f.tab_stops.add_tab_stop(Pt(23))
 link=O('w:hyperlink');link.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True));link.append(fmt(p.add_run(url),12)._r);p._p.append(link)
end(11);pg+=1;toc.append(['','Appendix — Department Vision, Mission, PEOs, POs and PSOs',pg])
for i in range(301,328):add(src[i])
# Build the four navigation pages from the final page map.
front=[['','Certificate','i'],['','CCA Evaluation Rubrics','ii'],['','CCA Marks Allotment','iii'],['','Declaration','iv'],['','Acknowledgement','v'],['','Abstract','vi'],['','List of Figures','ix'],['','List of Tables','x']]
start=body[-2]
split=next(i for i,r in enumerate(toc) if r[0]=='5')
for k,(name,head,data) in enumerate([('TABLE OF CONTENTS','Chapter No.',front+toc[:split]),('TABLE OF CONTENTS (continued)','Chapter No.',toc[split:]),('LIST OF FIGURES','Figure No.',figs),('LIST OF TABLES','Table No.',tabs)]):
 br=True;para(name,16,True,1,aft=10)
 grid([[head,'Title','Page No.']]+data,[76,298,58],11 if k<2 else 12,2 if k==0 else 5,1.06 if k<2 else 1.16,True)
end(2)
entries=list(body)[body.index(start)+1:-1]
for ent in entries:anchor.addnext(ent);anchor=ent
for x in d._element.xpath('.//w:highlight'):x.getparent().remove(x)
for s in d.styles:
 if s.type in (1,2):s.font.name=F
d.core_properties.author='Team T05';d.core_properties.title=title;d.core_properties.subject='VoltLedger V2 • Correction draft';d.core_properties.last_modified_by='Team T05'
d.save('output/'+base+'.docx')
P('build/map.json').write_text(json.dumps(dict(front=front,toc=toc,figs=figs,tabs=tabs,abstract=abstract,sources=sources),indent=2))
print(len(' '.join(abstract).split()),'words',pg,'appendix')
