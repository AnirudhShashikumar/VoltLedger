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
base='VoltLedger_Final_DBMS_Mini_Project_Report'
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
 tabs.append([no,t,pg]);para('Table '+no+'  '+t,12,True,1,sp=1.1,bef=4,aft=3).paragraph_format.keep_with_next=True;grid(*args,**kw)
def pic(pattern,crop=None):
 f=next(P('assets').glob(pattern+('.jpg' if pattern.endswith('Workbench-catalog') else '.png')))
 p=para(a=0 if crop else 1,sp=1.0,bef=2,aft=1);p.paragraph_format.keep_with_next=True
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
 figs.append([no,t,pg]);para('Fig. '+no+'  '+t,12,True,1,sp=1.05,aft=3)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
pdfmetrics.registerFont(TTFont('Times','/System/Library/Fonts/Supplemental/Times New Roman.ttf'))
def code(s):
 lines=[]
 for l in s.strip().splitlines():
  if not l.strip() or l.startswith('--'):continue
  l=' '*(len(l)-len(l.lstrip()))+l.strip()
  if lines and (pg==18 or l.startswith(('    REFERENCES','        REFERENCES','    ON ','    CHECK','    FOREIGN KEY','    UNIQUE KEY','    CONSTRAINT','    PRIMARY KEY','    KEY ')) or lines[-1].endswith(',') or l.startswith(('    FROM','FROM ','    WHERE ','WHERE ','  AND ','    AND ','    ON ','SET @','INTO ','    INTO ','ORDER BY ','GROUP BY ','        AS ','  ON ','    GROUP BY ','  WHERE '))) and not lines[-1].endswith(';') and pdfmetrics.stringWidth(lines[-1]+' '+l.strip(),'Times',10)<392:
   lines[-1]+=' '+l.strip()
  else:lines.append(l)
 s='\n'.join(lines)
 p=para('',a=0,sp=1.02,bef=3,aft=4);p.paragraph_format.left_indent=Pt(5);p.paragraph_format.right_indent=Pt(3)
 p._p.pPr.insert(0,elem('shd',fill='F4F4F4'))
 for i,v in enumerate(re.split(r'(\b(?:CREATE TABLE|INSERT INTO|UPDATE|DELETE FROM|WHERE|SELECT|FROM|GROUP BY|ORDER BY|LEFT JOIN|INNER JOIN|HAVING|PRIMARY KEY|FOREIGN KEY|UNIQUE KEY|CONSTRAINT|WITH|START TRANSACTION|COMMIT|ROLLBACK)\b)',s)):
  if v:fmt(p.add_run(v),10,i%2==1)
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
 if i==80:pp(i).clear();seg(pp(i),'We thank BMS Institute of Technology and Management for the facilities and academic support that made this project possible. We also acknowledge the work of our team in developing and testing VoltLedger.')
 if i==77:
  for row in Table(src[i],d).rows[1:]:row.height=Pt(48)
abstract=[
'A monthly electricity bill depends on two readings from the same meter and the tariff in force for that period. An incorrect reading can change the charges for two consecutive months. Applying the highest rate reached to every unit also overstates a progressive charge. When receipts and complaints are kept separately, staff may struggle to distinguish a partial payment from a missed payment or to explain the amount a consumer disputes.',
'The Electricity Bill Management System, implemented as VoltLedger, connects each charge to its supporting records. Seven entities map to seven MySQL tables in third normal form. Two composite foreign keys link each bill to its opening and closing readings. Stored procedures select the applicable tariff, divide consumption across slabs and round each charge before summation. The application uses Next.js, React and TypeScript to provide two portals. Administrators manage accounts, record readings, issue bills, post payments and resolve complaints. Consumers can inspect their own consumption, download statements and receipts, and follow a complaint to its resolution.',
'An independent calculation reproduced all 72 bills in a synthetic dataset of 300 records. At the close of 9 December 2026, payments of INR 44,104.63 against charges of INR 71,812.43 left INR 27,707.80 outstanding. Fourteen browser journeys exercised the application with an isolated MySQL database. They demonstrated account maintenance, partial and full settlement, complaint resolution and refusal of unauthorised access. Concurrent database tests also showed that competing requests could neither duplicate a monthly bill nor overpay a balance. These results demonstrate how linked records support a consistent explanation of charges and payments in a local academic setting.']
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
para('Meter readings and bill calculation are often wrong, and complaints aren’t tracked. Calculate bills from readings using slab-based tariffs and track payments and complaints.')
para('Separate registers make it difficult to retrieve one consumer’s records. An operator may select a later tariff, repeat a bill or overlook an earlier receipt when investigating a dispute.')
heading('1.4 Objectives')
points(['Identify the requirements of both roles and model seven entities in Chen notation with explicit cardinalities and participation.','Implement a third normal form (3NF) schema with primary and foreign keys, unique constraints and domain checks in MySQL.','Recalculate every sample bill by slab, reconcile receipts and test complaint ownership and status changes.','Demonstrate eight SQL operations and compare the access plans for the same date range before and after indexing.','Connect Create, Read, Update and Delete (CRUD) forms to MySQL. Verify safe deletion and rejection of a dependent record.','Test secure sign-in, role restrictions and account ownership through the browser.'],True)
heading('1.5 Scope and Limitations')
para('Administrators manage consumers, meters, readings, tariffs, bills, payments, complaints and reports. Consumers view usage, download bills and receipts and file cases. This local academic application uses synthetic records and simulated payments. It has no live utility connection, payment gateway or smart meter feed.')
heading('1.6 Relevance to SDG 9')
para('SDG 9 addresses industry, innovation and infrastructure [2]. A billing service supports reliable digital infrastructure when staff can trace a charge to its inputs and recover a consistent account after a failed transaction. The project evaluates those database properties without estimating wider social impact.')
chap(2,'Requirement Specification')
heading('2.1 Functional Requirements')
for i,t in enumerate([
'Access.* Authenticate administrators and consumers. Activate a consumer account only against an invitation bound to its owner.',
'Consumers.* Let administrators create, search and revise profiles. Permit deletion only for eligible unused accounts.',
'Meters.* Register each meter to one consumer and retain its history on retirement.',
'Readings.* Record one cumulative value per monthly boundary. Correct only unbilled values consistent with adjacent readings.',
'Tariffs.* Publish a complete schedule and simulate its progressive rates for a specified month without issuing a bill.',
'Billing.* Check eligibility, select consecutive readings and issue at most one charge per meter and month.',
'Payments.* Credit partial and full receipts, show the outstanding balance and reject excess payments or conflicting retries.',
'Complaints.* Let consumers file general or bill-specific cases. Require administrators to record a note on resolution.',
'Reporting.* Summarise monthly usage and collections. Let administrators export filtered records as CSV.',
'Self-service.* Show consumers only their own search results, profiles, meter histories, statements and complaint updates.',
'Documents.* Generate a bill or receipt PDF only after checking access to the selected record.',
'Keyboard search.* Search the latest 500 authorised candidates per record type and open matching details from the command palette.',
'Attention centre.* Derive overdue balances, unresolved cases and missing reading boundaries from current records.'],1):para(f'*F{i:02}  '+t,aft=3)
page()
heading('2.2 Non-Functional Requirements')
para('*Integrity and accuracy.* Reject invalid references and duplicate bills. Round each slab in exact decimal arithmetic and reconcile all 72 sample charges.')
para('*Reliability and security.* Roll back failed writes. Check the session, request origin, role and ownership before accepting changes. Keep SQL errors private.')
para('*Performance.* Target a local 95th percentile below three seconds for consumer search, bill detail and dashboard navigation. Section 6.3 reports the observations.')
para('*Usability and accessibility.* Support keyboard navigation, responsive layouts, persistent light and dark themes and table alternatives to charts.')
para('*Maintainability and reproducibility.* Pin dependencies, version SQL separately and repeat regression checks on an isolated fixture.')
heading('2.3 Hardware and Software Requirements')
para('Table 2.1 records the development computer. Its specifications are observations, not tested minima. Table 2.2 identifies the tools used.')
tab('2.1','Hardware Requirements',['Component|Observed configuration','Processor|Apple M5, ARM64 (Mac17,3)','Memory|16 GiB unified memory','Storage|218 GiB free at the development inspection'],[130,302],10.5,2)
tab('2.2','Software Requirements',['Purpose|Software and version','Host and runtime|macOS 27.2.1, Node.js 24.24.0, npm 11.21.3','Database and SQL client|MySQL 8.4.13 (InnoDB), MySQL Workbench 26.10.0','Web application|Next.js 16.5.1, React 19.3.1, TypeScript 6.0.3','Styles and icons|Tailwind CSS 4.3.5, Lucide React 1.89.0','Charts and PDF files|Recharts 3.11.3, pdf-lib 1.17.1, fontkit 1.1.1','Validation and SQL driver|Zod 4.6.7, mysql2 3.26.6','Tests and accessibility|Vitest 5.1.2, Playwright 1.65.2, axe-core 4.11.1','Diagrams and revisions|draw.io 32.8.0, Git 2.54.0'],[141,291],10.5,2)
chap(3,'System Analysis and Design')
heading('3.1 Existing System and Proposed System')
para('In a fragmented register, a clerk may copy an account name into each monthly statement. If the name changes, older copies disagree. A receipt entered in a second file can reduce the apparent debt twice when staff combine the files by account rather than by bill.')
para('VoltLedger keeps one account profile, links each meter to its owner and groups receipts by bill before computing balances. A bill retains its posted amount while the balance changes with each receipt. A complaint can therefore identify the disputed charge without copying account details.')
heading('3.2 System Architecture')
para('Fig. 3.1 separates browser interaction, server policy and database integrity. The server checks who made a request and which records that person may use before sending bound values to MySQL.')
figure('3.1','System Architecture of VoltLedger','final/3.1')
para('Only the server reads the private identity registry. Its session store associates an opaque cookie with the authenticated role. Neither store adds an entity to the academic schema. The server uses the same access checks for screen data and downloads.')
page()
heading('3.3 Module Description')
heading('3.3.1 Administrator Module')
para('In Fig. 3.2 the administrator follows exceptions from the dashboard to readings, bills or complaints. Reports distinguish billing months from receipt dates.')
figure('3.2','Administrator Module','final/3.2')
heading('3.3.2 Consumer Module')
para('Fig. 3.3 links a consumer’s own usage to statements, receipts and disputes.')
figure('3.3','Consumer Module','final/3.3')
heading('3.4 Data Flow Diagram')
para('Fig. 3.4 shows the data exchanged by each role with the system as process 0.')
figure('3.4','Level-0 Data Flow Diagram','final/3.4')
chap(4,'Database Design')
heading('4.1 Entity Relationship Diagram')
para('Fig. 4.1 uses Chen notation to distinguish six strong entities from one weak entity. Underlined attributes identify strong entities. Double lines mark total participation. Each endpoint gives the minimum and maximum number of related instances.')
figure('4.1','Entity Relationship Diagram of Electricity Bill Management System','01_*',[(104,95,3164,2292)])
para('A meter belongs to exactly one consumer, while a consumer may own several meters or none. The double rectangle identifies METER_READING. Its partial key, the reading month, becomes unique only in combination with the owner meter through the double diamond Records.')
para('Every bill requires both an opening and a closing observation. One boundary can close the preceding bill and open the next. A reading can participate at most once in each role. MySQL generates closing_month by adding one month to opening_month. Both references include meter_id to prevent a cross-meter match.')
page()
heading('4.2 Entities and Attributes')
para('Table 4.1 uses bold type for the primary key of each relation.')
relationships=['Owns meters and files general complaints.','Has one owner, many readings and bills.','Identified by its meter. Opens or closes bills.','Supplies one band of a derived schedule.','Links readings, receipts and disputes.','Credits exactly one bill.','Names either one consumer or one bill.']
entities=['Entity|Physical attributes|Relationships']
for (t,rs),rel in zip(cols.items(),relationships):
 pk=[r[5] for r in meta if r[0]=='INDEX' and r[1]==t and r[2]=='PRIMARY']
 entities.append([t.upper(),', '.join('*'+r[3]+'*' if r[3] in pk else r[3] for r in rs),rel])
tab('4.1','Entity Descriptions',entities,[100,211,121],10,1,1.0)
heading('4.3 Relational Schema')
para('Fig. 4.2 maps each foreign key to its parent, including both reading pairs.')
figure('4.2','Relational Schema of Electricity Bill Management System','02_*',[(115,95,3164,2292)])
page()
heading('4.4 Normalisation')
para('A functional dependency X → Y means that two rows agreeing on X must agree on Y. A prime attribute belongs to at least one candidate key [1]. Normalisation separates facts that would otherwise repeat. The sequence below is an explanatory ordinal within a bill.')
para('*Unnormalised form.* Statement(bill, meter, month, owner, name, issue, due, readings, charge, {sequence, receipt, amount, time, method}) contains a repeating group of receipts. Separate the repeating rates as Band(effective_month, lower_kwh, rate) first. Pairing every band with every receipt would multiply amounts.')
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
 tab('4.'+str(i+2),'Description of '+t+' Table',data,[104,102,112,114],10,1.3,1.01)
page()
para('Table 4.2 identifies each consumer. Table 4.3 fixes meter ownership. Table 4.4 records monthly boundaries. Table 4.5 groups bands by effective month.')
for i in range(4):dictionary(i)
para('The applicable schedule has the latest effective month on or before the opening month. A schedule contains several bands, so the bill has no foreign key to a single tariff row. Publication guards preserve the historical choice.')
para('For example, meter 4 rose from 1,400.004 to 1,550.004 kWh in September 2026. The first 100 kWh cost INR 300.00 and the next 50 cost INR 225.00. Charging all 150 at the second rate would overstate bill 4 by INR 150.00.')
page()
para('Table 4.6 preserves the charge. Table 4.7 records receipts. Table 4.8 links each case to either a consumer or a bill. The latter determines its owner through the meter.')
for i in range(4,7):dictionary(i)
para('Defaults for recording, posting and filing times use CURRENT_TIMESTAMP(6). Only RESOLVED permits and requires a resolution time and a nonblank note. A receipt must be positive. The procedure also checks the remaining balance.')
para('The method identifies CASH, UPI or BANK_TRANSFER in the simulated register. Each receipt references one bill. The balance changes with each receipt while posted_amount_inr preserves the original liability.')
chap(5,'Implementation')
heading('5.1 Database Tool (Back End)')
para('A clean MySQL 8.4.13 schema received seven InnoDB tables, indexes, procedures and 300 synthetic rows. Workbench displayed the results. Application tests used an isolated database, preserving the certified replay.')
heading('5.2 Front End and Connectivity')
para('The Next.js App Router serves React components with Tailwind CSS and shadcn/ui conventions [4], [5]. Strict TypeScript checks the application [6]. Server actions validate requests with Zod. The mysql2 driver binds values on pooled connections for the authorised role.')
code("""const [result] = await connection.execute<Row[]>(
  { sql, timeout: 15000 },
  values,
);""")
heading('5.3 Table Creation')
def create(*names):
 for name in names:code(ddlmap[name])
create('consumer','meter')
page()
sub('Monthly boundaries, progressive rates and bills')
create('meter_reading','tariff','bill')
sub('Applying the schedule in issue_bill')
para('The routine subtracts the opening register from the next reading on the same meter. LEAD supplies each upper limit. The last band ends at actual usage. The routine verifies the allocated quantity before storing the sum of rounded decimal charges.')
code('\n'.join(routine[247:259]))
page()
sub('Receipt identity and complaint ownership')
create('payment','complaint')
para('Under the bill lock, post_payment limits new receipts to the remaining balance.')
code('\n'.join(routine[333:344]))
page()
heading('5.4 SQL Queries and Query Optimisation')
heading('5.4.1 Data Manipulation (Insert, Update, Delete)')
para('Q01 creates a disposable consumer. Fig. 5.1 shows one inserted row with the default ACTIVE status. The Workbench figures reproduce result panels at page width.')
def shot(i,t,crops):
 figure('5.'+str(i),t,f'Q{i:02}*' if i<9 else f'O01_0{i-8}*',crops)
code(sql(1));shot(1,'Q01 — Inserted consumer',[(502,1306,1950,1405)])
para('Q02 changes the phone only for the ID and reference captured above. Fig. 5.2 confirms one update and the new suffix 0101.')
code(sql(2));shot(2,'Q02 — Updated contact',[(502,1306,1540,1405)])
sub('Q03 — Check the test consumer before deletion')
qcheck,qdelete=sql(3).split('DELETE FROM consumer')
code(qcheck)
page()
para('Fig. 5.3 confirms one deletion after Q03 checked dependencies. ROLLBACK undoes the entire demonstration. The final count was zero and the original data matched.')
code('DELETE FROM consumer'+qdelete)
shot(3,'Q03 — Deletion and remaining count',[(502,1380,1220,1480)])
heading('5.4.2 Join Queries')
para('Q04 joins both boundaries to each meter. Fig. 5.4 starts with zero use and zero charge.')
code(sql(4))
shot(4,'Q04 — Billing detail by meter and month',[(503,1306,1510,1401),(1510,1306,2600,1401)])
page()
para('Q05 retains unpaid bills with a LEFT JOIN. Fig. 5.5 shows the first of 39 balances, INR 596.25 less INR 268.31 in receipts, leaving INR 327.94.')
code(sql(5))
shot(5,'Q05 — Outstanding balances and overdue flags',[(503,1308,1515,1401),(1515,1308,2825,1401)])
heading('5.4.3 Subqueries (Nested Queries)')
para('Fig. 5.6 shows Q06 finding 11 bills above the November mean of 223.2504167 kWh.')
code(sql(6))
shot(6,'Q06 — November bills above mean usage',[(503,1307,1216,1401),(1216,1307,2260,1401)])
page()
sub('Q07 — Consumers with unresolved complaints')
para('Q07 tests both ownership paths. Fig. 5.7 shows part of the nine-account result. Six accounts qualified on each path and three occurred in both.')
code(sql(7))
shot(7,'Q07 — Correlated complaint search',[(502,1308,1315,1442)])
heading('5.4.4 Aggregate and Reporting Queries')
para('Fig. 5.8 shows four November totals over 500 kWh after grouping by consumer.')
code(sql(8))
shot(8,'Q08 — November totals above 500 kWh',[(502,1308,1620,1530)])
para('The EXISTS predicate tests for a match without repeating a consumer for each complaint. Q08 instead sums usage across meters and applies HAVING to that total. These operations answer different questions even for the same household.')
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
para('Table 5.1 follows the administrator’s Consumers screen. After invitation activation the server verifies salted scrypt hashes in a private file registry. A consumer’s account binding limits every read, including documents.')
tab('5.1','CRUD Operations',['Action|Screen|MySQL operation|Validation and observed result','Create|New consumer|app_create_consumer|Unique reference saved. A duplicate produced a conflict.','Read|Search and detail|Filtered SELECT|Checked role and scope. Search returned the saved reference.','Update|Edit details|app_update_consumer|Compared the revision under lock. The new name persisted.','Delete|Detail view|app_delete_consumer|Deleted an unused record. A linked account remained intact.'],[49,78,111,194],10,2,1.05)
para('Figures 7.6–7.12 show the results. The server checks origin, rejects stale changes and maps conflicts to safe messages. It withholds SQL details. Three application routines handle consumer writes. Two more, app_register_meter and app_retire_meter, manage meter service. The update routine compares the submitted revision with a digest of the locked row. A mismatch requires the operator to reload.')
heading('5.6 Triggers, Stored Procedures and Transactions')
heading('5.6.1 Stored Procedures')
para('Seven procedures enforce business rules without triggers. record_reading locks the meter and protects billed values. publish_tariff and issue_bill share a named lock. assert_tariff_schedule checks the bands. file_complaint verifies ownership and transition_complaint checks the current state before resolution.')
heading('5.6.2 Transaction Handling')
def lines(start,stop):return '\n'.join(routine[start-1:stop])
code(lines(310,313))
para('In post_payment the row lock serialises receipts [8]. An identical retry returns the existing receipt. A conflicting reference or excess amount fails. Success ends in COMMIT and error handlers use ROLLBACK.')
chap(6,'Testing')
heading('6.1 Unit Testing')
para('Table 6.1 separates Vitest input checks (U) from isolated SQL slab tests (SL). The latter include rounding half a paise in each of two bands.')
test=['Test ID|Module|Input or scenario|Expected|Actual|Status']
tw=[46,63,110,87,89,37]
tab('6.1','Unit Testing',test+['U1|Simulator|125.125 kWh, Oct 2026|Valid|Accepted|Pass','U2|Precision|10.1234 kWh|Reject|Rejected|Pass','U3|Calendar|Month 2026-13|Reject|Rejected|Pass','U4|Access|Wrong role|No query|Blocked|Pass','SL-03|Boundary|100 kWh at 3|INR 300.00|INR 300.00|Pass','SL-10|Rounding|0.005 kWh at 3|INR 0.02|INR 0.02|Pass','SL-12|Slabs|Two INR 0.005 fees|INR 0.02|INR 0.02|Pass'],tw,10,1.8,1.05)
heading('6.2 Integration and System Testing')
para('Table 6.2 follows transactions from Chromium to MySQL. The independent replay also passed 126 assertions, including recalculation of 72 bills across 288 bands.')
tab('6.2','Integration and System Testing',test+['J01|Admin|Sign in and out|End session|Signed out|Pass','J06|Activation|Two invitations|Own data|Scoped views|Pass','J02|Profile|Create, find, edit, delete|Persist changes|SQL matched|Pass','J03|Readings|New meter, two values|Difference|125.125 kWh|Pass','SQL|Tariffs|New schedule|Keep history|Unchanged|Pass','J03|Issue|October bill|INR 426.83|INR 426.83|Pass','J04|Receipt|Pay INR 100|326.83 due|326.83 due|Pass','J04|Settle|Pay remainder|Zero due|INR 0.00|Pass','J07|Service|File and resolve|Show outcome|Resolved|Pass','J10|Files|Own bill and receipt|PDF output|PDF headers|Pass','CSV|Reports|Apply filters|Scoped rows|CSV verified|Pass'],tw,10,1.7,1.03)
para('The release passed 54 unit tests, 3 smoke tests, 6 database profile checks, 14 live browser journeys and 58 SQL integration checks. The 40 permission denials and 7 production authentication and recovery probes are reported separately.')
page()
heading('6.3 Edge-Case Testing of Queries')
para('Table 6.3 reports database error numbers for reproducibility. The interface presents a short explanation to the operator.')
tab('6.3','Edge Case Testing',['Test ID|Input or condition|Expected result|Actual result|Status',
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
'CN-07|Blank consumer name|Reject|3819|Pass',
'TA-07|Invalid slab schedule|Reject|1644|Pass',
'TA-14|Backdated tariff|Preserve rates|1644|Pass',
'PY-06|Nonpositive payment|Reject|1644|Pass',
'J08|Another account’s data or document|Deny both|Both blocked|Pass',
'SQL|Dispute another owner’s bill|No case|1644|Pass'],[54,144,90,105,39],10,1.5,1.02)
para('Formatting, lint, strict type checks and the Webpack production build passed. In 20 local navigations per view after warm-up, the 95th percentile to a visible heading was 837 ms for consumer search, 838 ms for bill detail and 868 ms for the dashboard.')
para('Administrator viewport checks ranged from 360 to 1920 CSS pixels. The sampled dark mobile register returned zero axe-core violations. Coverage supports a classroom demonstration. Wider accessibility and multi-user performance require further testing.')
chap(7,'Results and Snapshots')
snaps=[]
def snap(key,t,s,rect):
 n='7.'+str(len(snaps)+1)
 f=next(P('assets/final').glob(key+'*.png')) if key!='catalog' else P('assets/final/Workbench-catalog.jpg')
 snaps.append([n,str(f),rect])
 figure(n,t,str(f.relative_to('assets').with_suffix('')),[rect])
 para('Fig. '+n+' '+s,aft=3)
snap('01-','Public entry to VoltLedger','offers separate entry links for administrators and consumers.',(0,170,1360,713))
snap('03-','Sign-in for both roles','uses the same sign-in form for both roles.',(0,298,1360,693))
snap('02-','Consumer registration by invitation','requires an invitation to activate an existing consumer account.',(0,243,1360,883))
page()
para('These dashboards include later synthetic bills and payments from browser tests. The original dataset is reconciled separately below.')
snap('04-','Administrator dashboard','shows INR 78,214.88 billed and INR 50,507.08 collected. The difference of INR 27,707.80 is the outstanding balance in this view.',(229,76,1355,473))
snap('05-','Consumer dashboard','limits the balance to one account. INR 10,912.67 less INR 8,973.08 gives INR 1,939.59 due.',(229,76,1355,568))
sub('Reconciliation of the original dataset')
para('The 300 records comprise 18 consumers, 24 meters, 96 readings, 16 tariff rows, 72 bills, 54 payments and 20 complaints. At the end of 9 December 2026 in Asia/Kolkata, 14,990.128 kWh produced INR 71,812.43 in bills. Receipts of INR 44,104.63 left INR 27,707.80 due. Collections divided by charges gave 61.4164%.')
page()
snap('06-','Create a consumer','confirms the save and lists the new account as ID 49.',(225,600,1347,1020))
snap('07-','Read the saved profile','retrieves Browser Workshop by its assigned identifier.',(225,86,1347,456))
snap('08-','Update the consumer name','retains ID 49 after the change to Browser Workshop Updated.',(225,86,1347,387))
snap('09-','Delete the unused account','confirms removal of the test profile after dependency checks.',(220,82,1354,247))
page()
snap('10-','Duplicate reference rejected','shows the conflict when a reference is already in use.',(235,609,1000,750))
snap('11-','Consumer search by reference','returns one matching account before the deletion.',(238,707,1330,999))
snap('24-','Deletion blocked by dependent records','keeps the linked profile and explains why deletion failed.',(785,505,1335,734))
snap('12-','Meter registration','confirms that the new meter was saved against its owner.',(230,286,1344,593))
page()
snap('13-','Monthly reading entry','confirms a saved cumulative reading. A billed boundary cannot be revised.',(230,346,1344,723))
snap('14-','Historical tariff schedule','lists October rates of INR 3.10, 4.65, 6.20 and 7.75. The September rates were INR 3.00, 4.50, 6.00 and 7.50.',(230,351,1344,761))
snap('apex-simulator','Tariff simulation without posting','estimates INR 426.83 for 125.125 kWh in October 2026.',(230,103,1344,722))
page()
snap('15-','Bill eligibility and generation','shows a successful issue. Eligibility tests detected an existing October bill and a missing November reading.',(211,193,1360,773))
snap('16-','Progressive charge on bill 88','uses 145.125 − 20.000 = 125.125 kWh. The first 100 units cost INR 310.00 and 25.125 × 4.65 rounds from INR 116.83125 to INR 116.83.',(234,472,1330,1038))
snap('17-','Payment register after the first receipt','records INR 100.00 against INR 426.83. A second payment of INR 326.83 settled the bill and a further attempt failed.',(229,1000,1345,1102))
page()
snap('19-','Resolution of a bill complaint','shows the consumer how the operator resolved case 38.',(228,83,1345,419))
snap('20-','Monthly operating reports','separates collections by receipt date from charges by billing month.',(230,349,1345,873))
snap('catalog','MySQL Workbench catalogue of the seven tables','lists the seven InnoDB tables in the test schema. Their 42 columns match the definitions in Tables 4.2–4.8.',(484,1266,1322,1672))
chap(8,'Conclusion and Future Enhancements')
heading('8.1 Conclusion')
para('A consumer who questions a bill needs to know what the meter recorded, which rates applied and which payments the account received. The Electricity Bill Management System translates those requirements into a seven-entity Chen model and seven relations in third normal form. MySQL constrains each bill to two readings from the same meter. Stored procedures apply historical slab rates, protect billed readings and serialise payments. A complaint can refer to the resulting bill without duplicating its owner.')
para('VoltLedger connects these rules to administrator and consumer portals. Browser tests demonstrated profile creation, retrieval, revision and deletion, protected downloads and the resolution of a bill dispute. Independent calculations reproduced all 72 sample charges. Eight assessed queries demonstrated data changes, joins, subqueries and aggregation. A temporary index reduced the rows accessed for one selective payment query while preserving the result. Together these checks show how to trace a displayed balance to the underlying database transactions.')
heading('8.2 Future Enhancements')
para('The existing deployment serves a local demonstration from one application process. Moving beyond it would require additional controls and evaluation.')
points(['Import automatic meter readings through a review queue that flags missing boundaries and unexpected register changes.','Add batch issuance with a separate outcome and safe retry for each meter.','Reconcile delayed gateway confirmations with receipt references before crediting real payments.','Support shared sessions and multi-factor authentication across server instances.','Retain complaint transitions for a status board and send optional reminders to consumers.','Compare two reporting periods side by side and export aggregate reports to PDF.'])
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
# Reference the actual headings and captions with page fields in the navigation tables.
targets={}
for group,data,prefix in [('toc',toc,''),('fig',figs,'Fig. '),('tab',tabs,'Table ')]:
 for no,name,num in data:
  key=group+str(len(targets))
  if prefix:target=next(p for p in d.paragraphs if p.text.startswith(prefix+no+'  '))
  elif no:target=next(p for p in d.paragraphs if p.text.startswith(('CHAPTER '+no+'\n') if '.' not in no else (no+' ')))
  elif name=='References':target=next(p for p in d.paragraphs if p.text=='REFERENCES')
  else:target=pp(301)
  ix=str(600+len(targets));target._p.insert(1,elem('bookmarkStart',id=ix,name=key));target._p.append(elem('bookmarkEnd',id=ix));targets[id(next(r for r in data if r==[no,name,num]))]=key
front=[['','Certificate','i'],['','CCA Evaluation Rubrics','ii'],['','CCA Marks Allotment','iii'],['','Declaration','iv'],['','Acknowledgement','v'],['','Abstract','vi'],['','List of Figures','ix'],['','List of Tables','xi']]
start=body[-2]
split=next(i for i,r in enumerate(toc) if r[0]=='5')
for k,(name,head,data) in enumerate([('TABLE OF CONTENTS','Chapter No.',front+toc[:split]),('TABLE OF CONTENTS (continued)','Chapter No.',toc[split:]),('LIST OF FIGURES','Figure No.',figs[:18]),('LIST OF FIGURES (continued)','Figure No.',figs[18:]),('LIST OF TABLES','Table No.',tabs)]):
 br=True;para(name,16,True,1,aft=10)
 g=grid([[head,'Title','Page No.']]+data,[76,298,58],11 if k<2 else 12,2 if k==0 else 4.5,1.06 if k<2 else 1.16,True)
 for j,row in enumerate(data,1):
  if id(row) not in targets:continue
  q=g.cell(j,2).paragraphs[0];q.clear()
  q.add_run()._r.append(elem('fldChar',fldCharType='begin'))
  codefield=elem('instrText');codefield.text=' PAGEREF '+targets[id(row)]+' \\h ';q.add_run()._r.append(codefield)
  q.add_run()._r.append(elem('fldChar',fldCharType='separate'));fmt(q.add_run(str(row[-1])),11 if k<2 else 12)
  q.add_run()._r.append(elem('fldChar',fldCharType='end'))
end(2)
entries=list(body)[body.index(start)+1:-1]
for ent in entries:anchor.addnext(ent);anchor=ent
for x in d._element.xpath('.//w:highlight'):x.getparent().remove(x)
for s in d.styles:
 if s.type in (1,2):s.font.name=F
d.core_properties.author='Team T05';d.core_properties.title=title;d.core_properties.subject='Electricity Bill Management System • T05, Batch 2';d.core_properties.last_modified_by='Team T05'
d.save('output/'+base+'.docx')
P('build/final/map.json').write_text(json.dumps(dict(snaps=snaps,front=front,toc=toc,figs=figs,tabs=tabs,abstract=abstract,sources=sources),indent=2))
print(len(' '.join(abstract).split()),'words',pg,'appendix')
