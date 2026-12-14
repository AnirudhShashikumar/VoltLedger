"""Package the reviewed report in place, without contacting the application or database."""
from verify import *
import html,base64,subprocess,os
from PIL import Image
from collections import Counter
R=P('evidence');B=P('build/final');app=P('../app');A=P('../docs/application');X=A/'apex';Evd=A/'evidence/apex'
def get(p):return json.loads(p.read_text())
def res(stem):return get(Evd/(stem+'.json'))
def save(s,v): (R/('FINAL_REPORT_'+s+'.md')).write_text(v.strip()+'\n')
def tsv(path,data):
 with path.open('w') as dest:csv.writer(dest,delimiter='\t',lineterminator='\n').writerows(data)
def link(p):
 return str(p)
def mdtable(head,rr):
 return '\n'.join('| '+' | '.join(str(x).replace('|','&#124;') for x in line)+' |' for line in [head,['---']*len(head)]+list(rr))
for ln in P('scripts/final/reviewed-pages.sha256').read_text().splitlines():
 key,path=ln.split();assert digest(P(path))==key,'Inspect changed page '+path
assert not (X/'SIGNATURE_FINAL_RELEASE_REPORT.md').exists()
for p in P('output').glob('*Draft.*'):assert digest(p) in (R/'REPORT_COMPLETION_REPORT.md').read_text()
for p in P('references').glob('*.*'):
 if p.suffix in ('.pdf','.docx'):assert digest(p)==digest(P.home()/'Downloads'/p.name)
assert len(d._element.xpath('.//w:instrText[contains(.,"PAGEREF")]'))==102
assert len(m['snaps'])==22
assert all(len(s)>220 for s in pages)
ss=res('screens/manifest');scr={r['filename']:r for r in ss}
for row in ss:
 assert digest(Evd/'screens'/row['filename'])==row['sha256']==digest(P('assets/final')/row['filename'])
before,after=res('database-before'),res('database-after')
assert [k for k in before if before[k]!=after[k]]==['checked_at']
for key in ('dev','test'):
 reg=after['voltledger_v2_app_'+key];assert (reg['tables'],reg['columns'],reg['canonical_rows'],reg['version'])==(7,42,300,'8.4.13')
 assert reg['certified_catalog_sha256']==res('mysql-integration')['catalog_sha256']
assert len(res('mysql-integration')['checks'])==58 and len(res('runtime-denials')['checks'])==40 and len(res('production-auth')['checks'])==7
journeys=res('browser-results')['journeys']
assert len(journeys)==14 and all(j['status']=='passed' for j in journeys)
assert [(j['samples'],j['p95Ms']) for j in res('performance')['timings']]==[(20,837),(20,838),(20,868)]
assert res('apex-accessibility')['issues']==[]
for z in res('documents/manifest')['artifacts']:
 for typ in ('pdf','png'):assert digest(Evd/'documents'/z[typ]['name'])==z[typ]['sha256']
assert all(D(v)-D(w)==D(y) for v,w,y in [('78214.88','50507.08','27707.80'),('10912.67','8973.08','1939.59'),('426.83','100','326.83'),('326.83','326.83','0')])
assert (D('145.125')-D('20.000')-100)*D('4.65')==D('116.83125')
assert D('116.83125').quantize(D('0.01'),rounding=ROUND_HALF_UP)+310==D(res('mysql-integration')['bill_inr'])==D('426.83')
assert all(x in seed for x in ["'2026-10-01', 0.000, 3.1000","'2026-10-01', 100.000, 4.6500","'2026-09-01', 0.000, 3.0000"])
for f in (db/'optimization').glob('*.sql'):assert norm(re.sub(r'(?m)^--.*$','',f.read_text())) in body
for row in kind('CHECK')+kind('FK'):assert row[2] in ddl
for tab,key,un in ix:assert key=='PRIMARY' or key in ddl
for row in kind('ROUTINE'):assert 'createprocedure'+row[1] in staged
routines=(db/'migrations/002_guarded_operations.sql').read_text().splitlines()
for lo,hi in [(248,259),(310,313),(334,344)]:assert norm(''.join(routines[lo-1:hi])) in body
for row in read('R7_SCREENSHOT_MANIFEST')[1:]:assert digest(P('assets')/row[0])==row[4]
assert set(re.findall(r'CREATE PROCEDURE (\w+)',(app/'database/001_app_operations.sql').read_text()))=={'app_'+v for v in ['create_consumer','update_consumer','delete_consumer','register_meter','retire_meter']}
for t in ['54 unit tests','14 live Chromium journeys','58 SQL integration checks','7 production authentication']:assert t in (X/'APEX_FINAL_RELEASE_REPORT.md').read_text()
# Include only documented inputs. Never traverse local state or live connection configuration.
files=[p for p in P('references').glob('*') if p.suffix in ['.pdf','.docx']]+[P('../../docs/references/problem-statement.png'),P('../../docs/references/assessment-rubric.png'),P('../../docs/references/project-requirements.png')]
files+=list(P('output').glob('*Draft.*'))+[P('scripts/report.py'),P('scripts/verify.py'),R/'REPORT_COMPLETION_REPORT.md',R/'REPORT_PERSONAL_DETAILS_CHECKLIST.md']
for pattern in ['R0*.md','R1*.md','academic/*docx','database/*.md','diagrams/*.drawio','evidence/R[1-9]*.md','evidence/R[1-9]*.tsv','evidence/V2_FINAL_SUBMISSION_REPORT.md']:
 files+=list(P('../docs').glob(pattern))
files+=[stage/row[0] for row in read('R9_FINAL_ARTIFACT_MANIFEST')[1:]]
for pattern in ['migrations/*.sql','seeds/*.sql','queries/*.sql','optimization/*.sql']:files+=list(db.glob(pattern))
files+=[A/'VOLTLEDGER_FINAL_RELEASE_REPORT.md',A/'evidence/final/REPORT_APPLICATION_HANDOFF.md',A/'evidence/final/WORKBENCH_CATALOG.md']+list(X.glob('APEX*.md'))+list(Evd.glob('*.md'))+list(Evd.glob('*.json'))+list((Evd/'screens').glob('*.*'))+list((Evd/'documents').glob('*.*'))
for pattern in ['package*.json','src/app/**/page.tsx','src/app/api/**/route.ts','src/server/operations/*.ts','src/server/db/client.ts','database/001_app_operations.sql','tests/unit/apex.test.ts','tests/unit/ledger.test.ts','tests/browser-db/journeys.spec.ts','tests/integration/mysql.py']:
 files+=list(app.glob(pattern))
files.extend([A/'M7_1_COMPLETION_REPORT.md',P('assets/final/Workbench-catalog.jpg')])
files=sorted(set(files));tsv(B/'inputs.tsv',[['path_from_report','bytes','sha256']]+[[p,p.stat().st_size,digest(p)] for p in files])
inventory=[['kind','number','title','printed_page','pdf_page','source_from_report','source_sha256','date_or_IST_timestamp','release','evidence_type','asset_or_table_xml_sha256','additional_basis']]
nav=[];viewer=[]
for no,name,pg in m['figs']:
 section,i=map(int,no.split('.'))
 if section==3:
  source=P('assets/final')/(no+'.pdf');asset=source.with_suffix('.png');date='2026-12-14';release='APEX';typ='Original vector diagram';note='scripts/final/art.py and APEX_FEATURE_MATRIX.md'
 elif section==4:
  source=next(stage.glob(f'0{i}*.pdf'));asset=P('assets')/(source.stem+'.png');date='2026-12-09';release='R2 / R9';typ='Certified draw.io export';note='Native drawing in ../docs/diagrams'
 elif no=='7.22':
  source=asset=P('assets/final/Workbench-catalog.jpg');date='2026-12-14';release='V2 test schema • report capture';typ='Native MySQL Workbench result';note='Already open catalogue and expanded Tables node, Workbench 26.10.0. Transfer verified by length and Adler-32. No query run.'
  assert digest(asset)=='fe5e242d5e9ce49d8b93fec1daf7e6798e457f25101a61037dc67b425b7fb606'
 elif section==5:
  asset=next(P('assets').glob((f'Q{i:02}' if i<9 else f'O01_0{i-8}')+'*.png'))
  source=next(stage.rglob(asset.name));date='2026-12-10';release='R7 / R9';typ='Native Workbench capture';note='R7_SCREENSHOT_MANIFEST.tsv • '+'result panel'
 else:
  _,path,box=m['snaps'][i-1];asset=P(path);source=Evd/'screens'/asset.name;date=scr[asset.name]['timestamp'];release='APEX';typ='Playwright • isolated synthetic records';note=scr[asset.name]['test']+' • panel '+str(box)
 assert digest(asset) in [v[1] for v in b.values()]
 if source.suffix=='.png':assert digest(asset)==digest(source)
 with Image.open(asset) as im:im.verify()
 inventory.append(['Figure',no,name,pg,pg+12,source,digest(source),date,release,typ,digest(asset),note])
 key='F'+no.replace('.','_');caption=html.escape('Fig. '+no+'   '+name)
 nav.append(f'<a href="#{key}">{caption}</a>')
 mime='jpeg' if asset.suffix=='.jpg' else 'png'
 data=base64.b64encode(asset.read_bytes()).decode()
 viewer.append(f'<article id="{key}"><h2>{caption}</h2><p>Report p. {pg} · {release} · {date} · {asset.name}</p><a href="#top">Return to index</a><label><input type="checkbox"> Native size<div><img loading="lazy" src="data:image/{mime};base64,{data}" alt="{caption}"></div></label></article>')
for j,(no,name,pg) in enumerate(m['tabs']):
 src=([R/'REPORT_SOURCE_MANIFEST.md',app/'package.json',P('../docs/R1_SEVEN_ENTITY_ARCHITECTURE.md')]+[ev/'R9_REPLAY_METADATA.tsv']*7+[app/'database/001_app_operations.sql',app/'tests/unit/apex.test.ts',Evd/'browser-results.json',ev/'R3_CONSTRAINT_TEST_RESULTS.tsv'])[j]
 extra=['M7.1 host observations','Lockfile, installed packages, release and host tools','Replay catalogue']+['001_initial_schema.sql + DATA_DICTIONARY.md']*7+['J02, J05 and SQL checks','ledger.test.ts + R3 SL checks','mysql-integration.json and replay','J08 + mysql-integration.json']
 table=d.tables[10+j];assert table.rows[0]._tr.xpath('.//w:tblHeader')
 assert all(r._tr.xpath('.//w:cantSplit') for r in table.rows)
 inventory.append(['Table',no,name,pg,pg+12,src,digest(src),'2026-12-14','R0–R9 + APEX','Editable synthesis',sha(table._tbl.xml.encode()),extra[j]])
tsv(R/'FINAL_REPORT_FIGURE_TABLE_MANIFEST.tsv',inventory)
view=R/'FINAL_REPORT_FULL_FIGURES.html'
view.write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VoltLedger | Original figures</title>
<style>body{max-width:1150px;margin:auto;padding:4vw;background:#f5f6f5;color:#152824;font:16px/1.5 system-ui}nav{columns:2 360px}nav a{display:block;break-inside:avoid;padding:4px}a{color:#125153}h1,h2{font-family:Georgia,serif}article{margin:32px auto;padding:2vw;background:white;border-top:2px solid #154440}label{margin-left:30px;cursor:pointer}label div{overflow:auto;max-height:82vh;margin-top:18px}img{display:block;width:100%}input:checked+div img{width:auto}input{accent-color:#154440}</style><main id="top"><h1>Electricity Bill Management System</h1><p>Full figures for technical review · T05 · 14 December 2026</p><p>Choose a figure to see its complete source image. Select Native size to inspect fine labels and scroll within the image. Workbench uses the certified fixture. Browser captures include later test activity.</p><nav>'''+''.join(nav)+'</nav>'+''.join(viewer)+'</main></html>')
assert len(viewer)==40 and view.read_text().count('data:image/')==40
print('Integrity and figure inventory passed')
# Checklist IDs preserve PDF page and original order, including subordinate SQL bullets.
matrix="""Cover|Template and project identity|Check title, year, four rules and guide fields|Names, USNs, guide and designation
Certificate i|Template certificate|Compare title and editable rules with original|Roster, guide and division head. Obtain genuine signatures
CCA ii–iii|Original evaluation and marks forms|Compare both tables by XML text and inspect blank assessment fields
Declaration iv|Original declaration|Check narrative, date and four editable photo rows|Complete roster, guide, date, photographs and signatures
Acknowledgement v|Template personnel fields|Read revised text and inspect closing lines|Confirm faculty names, designation and student names
Abstract vi|Word paragraphs and PDF|263 words in three paragraphs, keywords separate. No citations, figures or lists
Contents vii–viii|Navigation map and final PDF|Match all 48 entries to headings, sections and end matter
Lists ix–xi|Figure and table register|Match 40 figures and 14 tables with unique titles and pages
1.1 p. 1|Reference 1 and R1|Two DBMS and two domain paragraphs
1.2 p. 1|Problem statement|Six distinct reasons
1.3 p. 2|Topic 21 problem statement|Match assigned wording and account retrieval problem
1.4 p. 2|R1, R3, R5, J01–J08|Six measurable objectives checked against evidence
1.5 p. 2|APEX release boundaries|Both roles and external exclusions
1.6 p. 2|Reference 2|Three sentences with no measured impact claim
2.1 p. 3|Feature matrix and source|F01–F13 in bold with roles and acceptance behaviour
2.2 p. 4|Security and performance reports|Verify quality properties against sections 5 and 6
2.3 p. 4|Host observations, installed packages|Compare host and application versions to Tables 2.1 and 2.2
3.1 p. 5|R1 and app write paths|Trace manual duplication through corrected bill joins
3.2 p. 5|Server client and security review|Inspect Fig. 3.1 tiers, return paths and external identity
3.3 p. 6|Feature matrix|Inspect both role paragraphs and Figs. 3.2–3.3
3.4 p. 6|Operations and reports|Inspect process 0 and both external actors with labelled inputs and outputs
4.1 p. 7|R2 Chen PDF and native drawing|Check keys, weak reading, double diamond and 18 endpoints
4.2 p. 8|R1 and replay metadata|Compare seven rows, attributes, bold PKs and relationship text
4.3 p. 8|R2 relational PDF|Follow eight FK arrows, both reading pairs and generated date
4.4 pp. 9–10|R8 normalisation and key analysis|Check paid projection, determinants, dependencies and prime months
4.5 pp. 10–12|Catalogue and migration 001|Compare all 42 column names and types in seven tables
5.1–5.2 p. 13|Client, package pins, replay|Read layers and compare the bound execution excerpt
5.3 pp. 13–15|Migration 001 and staged SQL|Match all seven CREATE TABLE statements ignoring whitespace
5.4 pp. 16–20|R5, R6, R7, R9|Check descriptions, statements and twelve original result captures
5.4.1 pp. 16–17|Q01–Q03|Compare affected rows, guard and rollback across the page break
5.4.2 pp. 17–18|Q04–Q05|Compare INNER and LEFT joins and 72 and 39 result rows
5.4.3 pp. 18–19|Q06–Q07|Compare scalar mean and correlated EXISTS, 11 and 9 results
5.4.4 p. 19|Q08|Verify the four grouped results over 500 kWh
5.4.5 p. 20|O01 and replay|Check trial index, both EXPLAIN panels, result and removal
5.5 p. 21|App SQL, J02 and J05|Check CRUD mappings, validation and safe conflicts
5.6 p. 21 and pp. 14–15|Migration 002|Match procedures and transaction excerpts. No trigger implemented
6.1 p. 22|Unit definitions and R3|Check expected and actual results for seven cases
6.2 p. 22|Browser and SQL evidence|Check eleven representative results against retained runs
6.3 p. 23|R3 and J08|Check empty result, duplicate, NULL, invalid data and FK coverage
Figs. 7.1–7.5 pp. 24–25|APEX manifest, J01 and J06|Check home, sign-in, invitation-based registration and two dashboards
Figs. 7.6–7.9 p. 26|J02|Trace disposable consumer 49 through all four actions
Figs. 7.10 and 7.12 p. 27|J05|Inspect duplicate and protected-delete messages
Figs. 7.11, 7.21–7.22 pp. 27, 30|APEX, Workbench-catalog.jpg and WORKBENCH_CATALOG.md|Check reference match, report and all seven real InnoDB catalogue rows against 42 columns
Figs. 5.1–5.12 and 7.1–7.22 pp. 16–20, 24–30|DOCX, PDF and source register|Inspect full-width result panels, captions, references and adjacent explanations. Full originals are embedded and available in the viewer
8.1 p. 31|Requirements and results|Two paragraphs tied to observed outcomes
8.2 p. 31|APEX deferred list|Separate future work from working features
References p. 32|Bibliography crosswalk|Eight ordered first citations and eight matching external links
Appendix pp. 33–35|Original template nodes 301–327|Compare wording and inspect five institutional components
Throughout|DOCX styles and PDF text runs|Check Times New Roman and 16, 14 and 12 pt hierarchy. Technical listings use compact type
Body pp. 1–32|Paragraph properties and page images|Inspect justified 1.5 body spacing, compact grids, captions and listings
All sections|Word page settings and PDF geometry|Measure 1800 and 1440 twips and A4 media boxes
Lists and body|Map and page images|Compare 54 captions, number sequences, positions and text mentions
Cover to p. 35|Section properties and extracted PDF|Cover unnumbered, i–xi and 1–35. Check project title in every chapter
pp. 1–35|PDF page count|31 chapter pages plus references and three appendix pages
Cover, i, iv, v and headers|Institutional template and owner checklist|Check title, department and year|Confirm the same guide name and designation everywhere
All pages|Word XML and PDF text|No yellow guidance or sample fields. Citation brackets and executable TypeScript syntax retained
Cover, i, iv and v|Four template slots|Team size unconfirmed. Preserve editable rows|Confirm team size and remove fourth student fields if three
vii–xi|Final PDF and page fields|Validate 102 page references after final layout and compare all index entries""".splitlines()
check=get(B/'checklist.json');matrixrows=[]
for (key,original),line in zip(check,matrix,strict=True):
 loc,source,method,*todo=line.split('|')
 status='PASS' if not todo else 'MANUAL OWNER ENTRY REQUIRED'
 matrixrows.append([key,original,loc,source,method,status,todo[0] if todo else '—'])
stats=Counter(row[5] for row in matrixrows);summary=', '.join(f'{v} {k}' for k,v in stats.items())
save('CHECKLIST_AUDIT',f"""# Faculty checklist audit

14 December 2026 · T05 · 58 items · {summary}

Each ID identifies the original PDF page and the position on that page. The matrix starts with the extracted checklist in `build/final/checklist.json`. Printed pages use the labels in the report. Add 12 to an Arabic number for the physical PDF page. Evidence names resolve through [the source manifest](FINAL_REPORT_SOURCE_MANIFEST.md). PASS describes the inspected item only.

{mdtable(['ID','Original requirement','Location','Evidence','Verification','Status','Remaining action'],matrixrows)}

The separate owner brief also requested a dedicated bill eligibility view. Fig. 7.17 shows the entry link and successful generation. APEX02 verified the two rejection states. No retained image shows the eligibility response itself. This remains a separate evidence gap outside the 58 checklist items.
""")
save('PERSONAL_DETAILS_CHECKLIST',(R/'REPORT_PERSONAL_DETAILS_CHECKLIST.md').read_text().replace('correction copy','review copy').replace('13 December','14 December')+"""
## Final review

Start from VoltLedger_Final_DBMS_Mini_Project_Report.docx. Save under a separate filename before editing. Use the original department spelling on institutional pages. Preserve all four blank evaluation rows for faculty unless directed otherwise. Confirm whether the signatory under the guide line is also the course coordinator. No names have been inferred from the computer account or synthetic data.

In desktop Word select the report and update fields with F9 (Fn–F9 on some keyboards). Page references in the numbered contents and figure and table lists follow their bookmarks. Recheck the eight preliminary labels manually. Revised headings or new captions require matching edits to the index rows. Export to PDF and inspect page wrapping, the 35-page limit, photo sizes, signatures and fine print before binding. The owner should review the declaration and any departmental authorship and disclosure requirements before signing.
""")
save('FACULTY_CORRECTIONS_LOG',"""# Faculty correction register

14 December 2026 · T05 · Review issue

No faculty annotations, correction sheet, signed acceptance or owner-filled roster was identified in the supplied material. The unchanged 13 December DOCX and PDF match the earlier completion hashes. No approved correction is recorded.

| Origin | Change | Report location | Verification |
|---|---|---|---|
| Owner brief and release evidence | Replaced the application startup description with verified portal workflows | Abstract, Chapters 1–3 and 5–8 | APEX release, journeys and result files |
| Owner brief | Kept the academic title and version-independent text. Replaced preliminary screenshots | Cover, Chapters 3 and 7 | Figure and table manifest |
| Faculty template and checklist | Retained institutional wording and blank CCA forms. Rebuilt the navigation with page fields | Cover through xi and pp. 33–35 | Render verification |
| Evidence review | Recovered the expanded Workbench catalogue from its open result grid. A dedicated eligibility response capture remains unavailable | pp. 29–30 and checklist audit | Workbench capture and APEX02 |

For a future faculty correction, record the date, source and exact wording, affected page, before and after text, new file hash and reviewer disposition. Keep original feedback with its revised copy. The printed certificate remains an unsigned template.
""")
save('ACADEMIC_TRACEABILITY',"""# Course outcome evidence

T05 · 1BCS303 · 14 December 2026 · Arabic numbers are printed pages. This mapping carries no award of marks.

| Outcome | Report evidence | Verification basis | Limit |
|---|---|---|---|
| CO1 · Requirements and documentation | pp. 1–6, §§1.1–3.4, F01–F13, Tables 2.1–2.2, Figs. 3.1–3.4 | Topic 21, host and package checks, APEX feature matrix, performance and accessibility reports | Local measurements and synthetic data |
| CO2 · Conceptual modelling | pp. 7–8, Fig. 4.1 and Table 4.1 | R1 and R2 verification, original Chen diagram, six strong entities and weak reading, 18 endpoint bounds and identifying relationship | Tariff selection is derived |
| CO3 · SQL and optimisation | pp. 13–23, §§5.3–6.3, Figs. 5.1–5.12, Tables 6.1–6.3 | Q01–03 guarded DML with rollback, Q04–05 joins, Q06–07 scalar and correlated tests, Q08 grouped filter, R7 grids and R9 replay, O01 ALL to range | One selective interval on a small fixture |
| CO4 · Relational design and normalisation | pp. 8–15, Fig. 4.2 and Tables 4.1–4.8 | R8 paid-statement projection, key analysis, R3 and R9 metadata, 42-column dictionary, seven full DDL statements | 3NF under documented dependencies. Month equivalence prevents universal BCNF |
| CO5 · Application integration | pp. 5–6, 13, 21–30, Figs. 3.1–3.4 and 7.1–7.22, Tables 5.1 and 6.2–6.3 | mysql2 client, five application guards, seven certified routines, J01–J10, APEX01–04 and SQL integration. Profile 49, bill 88, payment 85 and complaint 38 illustrate persistence, validation and access | Seven tables visible in Fig. 7.22. Eligibility response verified in the browser test only |

The [figure register](FINAL_REPORT_FIGURE_TABLE_MANIFEST.tsv) gives hashes and source paths. The [checklist](FINAL_REPORT_CHECKLIST_AUDIT.md) separates pending personal, faculty and evidence items.
""")
print(summary)
def listkeys(t,mode):
 vals=[]
 for table,k,u in sorted(ix):
  if t==table and (('PK' if k=='PRIMARY' else 'AK' if u=='0' else 'IX')==mode):
   vals.append('(' + ', '.join(r[5] for r in kind('INDEX') if r[1]==table and r[2]==k) + ')')
 return ', '.join(vals) or '—'
def keys(t):return [t,sum(r[1]==t for r in kind('COLUMN')),listkeys(t,'PK'),listkeys(t,'AK'),listkeys(t,'IX'),', '.join(r[2] for r in kind('CHECK') if r[1]==t)]
assert len(files)>200 and len(set(row[0] for row in inventory[1:]))==2
assert all(digest(p) in (B/'inputs.tsv').read_text() for p in files)
save('SOURCE_MANIFEST',f"""# Sources and release selection

**Electricity Bill Management System · T05 · 14 December 2026**

Selected release **Project APEX**, verified for an isolated local demonstration. No Signature release report, handoff or certified capture set was present on the final check. This selection follows the dated release evidence, not the unchanged application package number. The original V2 report describes the earlier release. The application tree is a working copy with pre-existing changes. This review makes no assertion that a clean Git revision exactly reproduces that tree.

The [input inventory](../build/final/inputs.tsv) records {len(files)} file paths, byte counts and SHA-256 hashes. Paths in registers start at `v2/report/`. The [figure and table register](FINAL_REPORT_FIGURE_TABLE_MANIFEST.tsv) gives the actual indices, primary basis for each table, source hashes, dates and embedded asset hashes. The asset hash for a table covers its serialised Word XML. A date for a derived table refers to compilation. Native PNG and JPEG records retain their own capture dates.

## Authorities and decisions

| Authority | Use and verification |
|---|---|
| [Checklist](../references/DBMS%20Mini%20Project%20-%20Report%20Preparation%20Checklist.pdf) | All four pages. Page-by-page extraction and 58-item matrix. |
| [Faculty Word template](../references/Final%20DBMS_Mini_Project_Report_Format.docx) | Base package, two institutional logos, forms, rubric, marks, blanks, chapter structure and department text. |
| [Faculty reference PDF](../references/Final%20DBMS_Mini_Project_Report_Format.pdf) | 33 pages including removable directions. Inspected against the Word sequence. All three originals in Downloads match the reference copies by hash. |
| Topic 21 and rubric | Project root docs/references/problem-statement.png, project-requirements.png and assessment-rubric.png. Official title, T05, Batch 2 and roster policy follow owner instructions. |
| Prior correction copy | Earlier DOCX and PDF retained under output. Both match REPORT_COMPLETION_REPORT.md. Their implementation status was superseded. No owner-filled roster or faculty correction found. |

The template controls the chapter names, even where the brief uses a shorter heading. It places the certificate before the CCA forms. The unsig​ned certificate notice keeps preprinted approval wording conditional. The cover is unnumbered. Navigation expands to accommodate 40 figures. The 35-page budget includes references and the departmental appendix. The whole certified DDL and all eight query modules fit. Technical listings omit comments and reflow whitespace. The two monthly references, programme wording, marks and student table structures remain intact.

## Certified data and evidence

| Source area under v2 | Actual basis |
|---|---|
| R0–R1 | docs/R0_REQUIREMENTS_AND_PRESERVATION.md, docs/R1_SEVEN_ENTITY_ARCHITECTURE.md, docs/database/KEYS_AND_CONSTRAINTS.md and R1_1 probes. |
| R2 | docs/diagrams/VoltLedger_V2_Chen_ER.drawio and VoltLedger_V2_Relational_Schema.drawio. Certified 01 and 02 PDF exports dated 9 December. |
| R3 | database/migrations/001_initial_schema.sql, 002_guarded_operations.sql, docs/database/DATA_DICTIONARY.md and R3 metadata and constraint outcomes. |
| R4 | database/seeds/001_demo_data.sql and R4_BILLING_COMPARISON.tsv, R4_SLAB_COMPARISON.tsv, R4_SEED_VERIFICATION.md. |
| R5–R6 | database/queries/assessed_queries.sql and Q01–08 modules, database/optimization/O01*.sql, R5 execution and R6 plan evidence. |
| R7 | [Workbench report](../../docs/evidence/R7_SCREENSHOT_VERIFICATION.md), manifest, query grids and twelve original 10 December screenshots under staging. |
| R8 | docs/academic/VoltLedger_V2_Normalization_and_Table_Descriptions.docx, certified 03 PDF and R8 audit. Paid projection and month dependency proof. |
| R9 | [Final database report](../../docs/evidence/V2_FINAL_SUBMISSION_REPORT.md), R9_FINAL_FACULTY_AUDIT.tsv, [artifact manifest](../../docs/evidence/R9_FINAL_ARTIFACT_MANIFEST.tsv), replay grid, O01, assertions and financial evidence. Staging folder {stage.name} includes 04_Complete_SQL_Script.sql. The database audit is distinct from faculty acceptance of this report. |

## Application and report capture

The [original release](../../docs/application/VOLTLEDGER_FINAL_RELEASE_REPORT.md) and [handoff](../../docs/application/evidence/final/REPORT_APPLICATION_HANDOFF.md) were checked against the [APEX release](../../docs/application/apex/APEX_FINAL_RELEASE_REPORT.md) and [handoff](../../docs/application/evidence/apex/APEX_REPORT_HANDOFF.md). The input register includes the APEX feature matrix, academic traceability, design, security, accessibility, performance, visual review, demo and viva guides. Verification used the public routes, role workspaces, server database client, operation modules, app-only SQL, Vitest, SQL and Playwright definitions plus retained run evidence. Sources include package.json and package-lock.json. M7.1 supplies historical free storage only. The earlier host manifest and current app bundle version checks support Table 2.2.

The [capture manifest](../../docs/application/evidence/apex/screens/manifest.json) covers 29 original browser captures. Twenty-one appear in the report. The browser suite ran against separate synthetic records. The two generated financial PDFs are evidence for the download workflow. No application test ran during report compilation.

**Figure 7.22** uses a [new Workbench capture](../assets/final/Workbench-catalog.jpg) of the already-open test schema on 14 December. The original application [catalogue note](../../docs/application/evidence/final/WORKBENCH_CATALOG.md) documented a thumbnail-only capture. Raising the actual Workbench window and switching its presentation recovered the full image. It shows the existing expanded tree, metadata SELECT and seven-row result without another SQL execution. The original 2940 × 1846 JPEG was transferred byte-for-byte through a local text encoding, with 346,700 bytes and Adler-32 4209693102 checked before and after transfer. Its SHA-256 is recorded in the figure register. This is a separate report capture, outside the twelve certified query images. No credential files, session records or invitation values were needed.

## Bibliography

{(R/'REPORT_SOURCE_MANIFEST.md').read_text().split('## Bibliography crosswalk')[-1].strip()}

## Reproduction

Use a separate local copy for a rebuild after editing personal fields. The generation path targets the two fixed filenames. From v2/report, run `sh scripts/final/render.sh` using the bundled Python environment, Times New Roman, the system font paths and the LibreOffice soffice override. The build uses the three references, the retained database assets, the new catalogue JPEG and the unchanged project inputs. It needs no live database or application. Review new page images before replacing scripts/final/reviewed-pages.sha256 if rendering changes. The audit script rejects changed page hashes. DOCX package timestamps and PDF metadata can change file hashes across builds.
""".replace('\u200b',''))
save('TECHNICAL_ACCURACY_AUDIT',f"""# Technical accuracy review

14 December 2026 · Source inspection and independent arithmetic on preserved evidence. No new database replay, mutation, authentication or browser test was performed.

## Seven-relation catalogue

The two R3 metadata exports and the R9 catalogue are equal. The physical model has six strong entities and the one weak reading. The R2 sources account for all nine conceptual relationships, including the derived tariff and two distinct observation roles. The original and staged diagrams agree. The report maps 42 names and types in declaration order. Each DDL statement matches the migration and consolidated script under whitespace normalisation. Exact CHECK and key definitions are in the listings and [replay metadata](../../docs/evidence/R9_REPLAY_METADATA.tsv).

{mdtable(['Table','Columns','PK','Alternate keys','Other indexes','Enforced checks'],[keys(r[1]) for r in kind('TABLE')])}

Seven primary plus six alternate keys give 13 unconditional candidate keys. Four additional indexes bring the count to 17. All 23 checks are enforced. Eight foreign keys use NO ACTION on update and delete. The two composite boundary constraints each have two metadata rows. Each references meter_reading(meter_id, reading_month). The other paths are meter to consumer, reading and bill to meter, payment to bill and complaint to either consumer or bill. A CHECK enforces the exclusive complaint context. A procedural check verifies the actual complainant.

The paid statement decomposition removes the repeating tariff and receipt groups separately. The explanatory ordinal is absent from the physical table. The 2NF split removes partial dependencies on bill and meter keys. Separating the consumer removes the transitive profile dependency. Reading and tariff facts need their whole composite candidate keys. Bill dates determine each other on valid monthly boundaries and are prime through the two alternate keys. Therefore this dependency satisfies 3NF without establishing BCNF. The lossless argument applies to the worked projection. An unpaid bill requires an outer join to survive a receipt report.

The seven routine names match the consolidation and the displayed extracts agree with migration 002. Reading corrections, tariff selection and publication, period conflicts, receipt retries, settlement under a bill lock and case transitions are procedural rules. Five application-only routines cover three consumer writes and register/retire meter. No trigger or eighth academic entity is asserted.

## Independent calculations

| Check | Observed result |
|---|---|
| R4 and R9 canonical fingerprints | 18 consumers, 24 meters, 96 readings, 16 tariff bands, 72 bills, 54 payments, 20 complaints. All 300 match the replay and repeated fingerprints. |
| Repricing | Subtract each opening from closing. Cap each allocation by the next boundary, subtract the lower limit and floor at zero. Round each product to cents using decimal half-up. All 288 quantities and amounts and 72 charges agree. |
| Cutoff | End of 9 December 2026 Asia/Kolkata. Use UTC timestamps strictly before 18:30 that day. 14,990.128 kWh, INR 71,812.43 billed less INR 44,104.63 paid equals INR 27,707.80. 100 × receipts / charges gives 61.4164%. |
| September meter 4 | 1,550.004 − 1,400.004 gives 150.000 kWh, charged 300 + 225 = INR 525.00. Rates are 3.00, 4.50, 6.00, 7.50. |
| October browser bill 88 | Rates effective 1 October are 3.10, 4.65, 6.20, 7.75. 145.125 − 20.000 gives 125.125 kWh. 100 × 3.10 + round(25.125 × 4.65, 2) gives INR 426.83. The other bands are zero. |
| Receipt 85 and settlement | INR 100.00 leaves 326.83. The second payment leaves zero. J04 rejected an additional payment with HTTP 409. The downloadable receipt records 100.00 and shows zero at its later reporting cutoff, consistent with full settlement. |
| Two independent dashboard views | INR 78,214.88 − 50,507.08 = 27,707.80 and 10,912.67 − 8,973.08 = 1,939.59. The first balance coincides with the canonical balance. Gross activity differs. October reporting distinguishes receipts posted in the month from charges issued for that month. |

## SQL and application checks

Q01–Q03 each affected one disposable row in one rolled-back session. The assigned ID may differ across executions. Q03 spans two pages with the preliminary dependency query at the end of p. 16. Q04–Q08 returned 72, 39, 11, 9 and 4 rows. Recorded grids match R7 and R9 comparisons. O01 selected the same receipt VL-R4-R021 and INR 3,024.83 before and after the temporary index. ALL examined 54 rows and range examined one, a 98.15% reduction for this interval only. Cleanup restored the original 17. R3 records 138 passing cases and R9 records 126 passing assertions.

The [installed version comparison](../build/final/pins.json) covers all 27 direct pins from the manifest, lock and installed package metadata. APEX uses Next.js App Router and React with strict TypeScript, Tailwind and local shadcn/ui conventions. The pool binds values on the server. Identity storage remains separate and the session store is single-process. The APEX report records 54 unit tests, 3 smoke tests, 6 profile checks and a successful Webpack build, formatting, lint and types. The structured files give 14 successful Chromium journeys, 58 MySQL checks, 40 permission denials and 7 production recovery and authentication probes. The earlier six-probe count was superseded. Categories overlap.

{mdtable(['Saved browser journey','Outcome'],[(k['journey'],k['status']) for k in journeys])}

The two release preservation snapshots differ only in their timestamp. Both application catalogues match the release database checks. The local production heading-visible p95 values over 20 samples per route after warm-up are 837, 838 and 868 ms for search, bill detail and dashboard respectively. The dark mobile register at 360 CSS pixels had no reported axe issue. Neither result is a general guarantee.

**Limits.** APEX02 asserts an existing October bill and missing November boundary on the eligibility page. The screenshots cover the eligibility control and successful issuance, not a standalone response. No such separate capture was available or recreated. Batch billing, comparison across two independent ranges, aggregate PDF reports, saved report filters, a complaint board, shared sessions and real gateway processing remain deferred. The 29 browser hashes, 12 original Workbench hashes, new catalogue image, two financial PDFs and two associated previews were verified. The report and viewer contain only reviewed evidence.
""")
page_notes="""Cover title, logos, T05 and Batch 2, year and blank roster
Certificate, unsigned notice and both signature spaces
CCA rubric and five assessment components
Marks table, remarks and coordinator line
Declaration, editable date, photographs and signatures
Acknowledgement, guide fields and student lines
Three abstract paragraphs and separate keywords
Contents through Chapter 4
Remaining contents including end matter
Design, schema and SQL figures
Twenty-two results figures including the new catalogue
Fourteen numbered tables
Chapter 1 overview and six motives
Problem, six objectives, scope and SDG 9
Chapter 2 functional requirements F01–F13
Quality requirements, hardware and software
Chapter 3 identity separation and three tiers
Role modules and Level-0 arrows
Chapter 4 certified Chen drawing and weak entity
Entity inventory and certified FK schema
Worked normalisation and paid projection
Seven 3NF arguments and constraints
Four dictionary tables and September calculation
Three dictionary tables and complaint exclusivity
Chapter 5 bound execution and two DDL statements
Three DDL statements and exact allocation excerpt
Two DDL statements and payment procedure excerpt
Q01 and Q02 grids, Q03 dependency query
Q03 deletion, rollback and Q04 paired result
Q05 and Q06 paired result columns
Q07 and Q08 output, grouping and filter
Four O01 panels, comparison and index cleanup
CRUD table, procedures and locked read
Chapter 6 unit and integration cases
Edge cases, local measurements and sampling scope
Chapter 7 home, login and activation forms
Role dashboards and separate canonical reconciliation
Four CRUD results for profile 49
Validation, search, protected deletion and registration
Reading, October rates and exact estimate
Issue confirmation, allocations and first payment
Case resolution, October reporting and seven catalogue rows
Chapter 8 conclusion and future work
Eight references and live link targets
Vision, Mission, educational and specific outcomes
Programme outcomes 1 through 9
Programme outcomes 10 and 11, original final spacing""".splitlines()
assert len(page_notes)==47
pgl=['Cover']+roman+list(map(str,range(1,36)))
with pdfplumber.open(pdf) as bk:
 assert {v[1] for v in m['sources']}=={h['uri'] for h in bk.pages[43].hyperlinks}
 sh=iter(list(d.inline_shapes)[3:])
 for i,pp in enumerate(bk.pages,1):
  if i>=13:
   for im in pp.images:
    # Writer embeds the complete original behind each clipping rectangle.
    shape=next(sh);rects=shape._inline.xpath('.//a:srcRect');rect=rects[0].attrib if rects else {}
    left=im['x0']+int(rect.get('l',0))*im['width']/100000
    top=im['top']+int(rect.get('t',0))*im['height']/100000
    assert left>=89 and left+shape.width.pt<=525 and top>=70 and top+shape.height.pt<772,(i,left,top)
    assert abs(im['width']*(1-(int(rect.get('l',0))+int(rect.get('r',0)))/100000)-shape.width.pt)<1
   assert len(pp.images)>=sum(num==i-12 for _,_,num in m['figs'])
for group in ('figs','tabs'):
 for chapter in set(n.split('.')[0] for n,t,g in m[group]):
  nums=[int(x.split('.')[1]) for x,t,g in m[group] if x.split('.')[0]==chapter]
  assert nums==list(range(1,len(nums)+1))
import pypdfium2 as pdfium
for fname,checks in [('bill',['₹426.83','₹116.83','₹310.00','₹0.00']),('receipt',['₹100.00','₹0.00'])]:
 doc=pdfium.PdfDocument(Evd/'documents'/(fname+'.pdf'))
 assert len(doc)==1 and all(v in doc[0].get_textpage().get_text_bounded() for v in checks)
assert all(q not in alltext for q in ('APEX','Signature release','M7.1','scaffold','pending verification','13 entities','13 tables'))
save('RENDER_VERIFICATION',f"""# DOCX and PDF review

14 December 2026 · T05 · final review copy

**Result.** Both files open successfully. The export has 47 portrait A4 pages. Physical page 1 has no printed number, pages 2–12 show i–xi and pages 13–47 show 1–35. The 12 Word sections retain 1.25-inch left and 1-inch top, bottom and right margins. Chapter headers carry the project title. All footer numbers are continuous within each sequence.

The base DOCX opens as an editable package and round-trips in memory. Original institution images match the template, both CCA tables match by text, and the 27 departmental appendix elements match in order. Blank lines and roster tables are editable. No form is signed. The 48 chapter, section and end-matter entries, 40 figure captions and 14 table captions use 102 bookmarked PAGEREF fields. The eight preliminary rows have fixed Roman labels. All headings, page numbers, list values, chapter-based sequences and first-citation order were compared after rendering. Table headers repeat and generated rows disallow splitting.

LibreOffice Writer exported losslessly with image reduction disabled. PDFium rendered every page at one pixel per point. Each page was inspected individually. The page hashes in [the review record](../scripts/final/reviewed-pages.sha256) identify those images. Earlier layout passes exposed detached diagrams, result panels and payment lines. SQL wrapping and page allocation were corrected. The last replacement of the Workbench figure changed only physical pages 11 and 42. Both were inspected again and all 45 other rendered image hashes agreed.

PDF text is selectable on each page. The extracted typeset text uses Times New Roman. Section and chapter sizes were checked against Word XML. Captions, compact grids and 10 pt technical listings use tighter spacing than the 12 pt, 1.5-spaced prose. Source artwork retains its own typography. The eight bibliography hyperlinks resolve to the intended URL strings. Brackets occur in citations, online references and the TypeScript example only. No highlighted template guidance, broken glyph in extracted text, outdated implementation status or visible secret was found. The exporter reported embedded colour-profile warnings on legacy PNGs. Page inspection found no missing or corrupted illustrations.

Every report screenshot uses a full-width native Word view of the relevant panel. This focuses on the evidence within tall browser captures and large Workbench windows. Complete original images are embedded, with unaltered source bytes checked against their hashes. A [standalone figure viewer](FINAL_REPORT_FULL_FIGURES.html) provides native-size access to the entire images, including the design drawings. The smallest diagram labels and Workbench headers warrant zoom or a full-size proof. The original appendix ends with two outcomes and intentional white space. No extra page was added.

## Page inspection log

{mdtable(['Physical page','Printed label','Inspection focus','Result'],[(str(i),pgl[i-1],note,'Reviewed') for i,note in enumerate(page_notes,1)])}

## Export identity

| File | Bytes | SHA-256 |
|---|---:|---|
{info}

Desktop Microsoft Word and a physical printer were not run. The reviewed PDF fixes the inspected appearance. New personal entries or a different layout engine can change wrapping. Review the filled version before printing.
""")
save('COMPLETION_REPORT',f"""# Electricity Bill Management System

**DBMS mini-project · 1BCS303 · T05 · Batch 2 · 2026–2027 · 14 December 2026**

**Ready for owner review and faculty correction.** The report uses the verified Project APEX local release and the certified V2 R0–R9 database. No verified Signature handoff was present. The editable report and printable PDF remain unsigned. No faculty approval, marks, final external submission or physical print test is claimed.

## Deliverables

The paths are `v2/report/{out}` and `v2/report/{pdf}`.

| Format | Bytes | SHA-256 |
|---|---:|---|
{info}

| Measure | Verified result |
|---|---|
| Physical length | 47 A4 pages, including 12 preliminary pages and 35 numbered pages after them |
| Distribution | 31 pages in eight chapters, references on p. 32 and three departmental appendix pages on pp. 33–35 |
| Navigation | 48 numbered and end-matter entries, 40 figures, 14 academic tables, eight IEEE-style references and 102 page reference fields |
| Abstract | 263 words, three paragraphs and keywords |
| Original screenshots used | 34 distinct images. 21 APEX browser views, 12 certified R7 query and plan images, one additional full-resolution Workbench catalogue capture |
| Other figures | Four reproducible design diagrams and two certified draw.io exports |
| Database evidence | Seven DDL statements, all eight assessed SQL modules, four O01 panels, seven certified routines, 42 dictionary columns and explicit 3NF analysis |
| Checklist | {summary}. No faculty scoring is inferred. |
| Outcomes | CO1 requirements, CO2 ER, CO3 SQL and index plans, CO4 normalisation and schema, CO5 application integration all mapped to evidence |
| Technical checks | All 72 charges and 288 band allocations agreed. INR 71,812.43 less INR 44,104.63 leaves INR 27,707.80. October browser bill 88 and the two payments reconcile separately. |
| Application evidence | Retained results include 54 unit tests, 58 SQL checks and 14 live Chromium journeys. Counts are separate populations. |
| Visual review | All 47 pages rendered and inspected. PDF text, navigation, dimensions, margins, captions, institutional forms and appendix checked. Desktop Word and physical print output remain untested. |

## Review and binding

1. Complete the [personal details checklist](FINAL_REPORT_PERSONAL_DETAILS_CHECKLIST.md) on a copy of the DOCX. Confirm team size. For three students remove the fourth roster entries from the relevant pages. Complete names, USNs, guide and designation, personnel, date, photographs and authentic signatures. Leave CCA fields for faculty.
2. The slide-out Tables view and catalogue result were recovered from the open Workbench window. Fig. 7.22 now shows all seven rows. For the separate eligibility request, Fig. 7.17 shows the link and successful issue. APEX02 verifies both rejection messages. No standalone response screenshot was retained and no authenticated administrator session was available for a new one. Obtain that view if a separate screenshot is required for final submission. The [full figures](FINAL_REPORT_FULL_FIGURES.html) preserve the complete captures behind the page-width panels.
3. No faculty correction sheet was supplied. Record actual corrections in the [register](FINAL_REPORT_FACULTY_CORRECTIONS_LOG.md), update the page fields and inspect the revised PDF before printing or binding. Confirm the certificate signatory and remove the unsigned notice only when authorised. No authorisation to commit or distribute was assumed.

## Supporting records

[Checklist matrix](FINAL_REPORT_CHECKLIST_AUDIT.md) · [CO1–CO5](FINAL_REPORT_ACADEMIC_TRACEABILITY.md) · [Technical audit](FINAL_REPORT_TECHNICAL_ACCURACY_AUDIT.md) · [Sources](FINAL_REPORT_SOURCE_MANIFEST.md) · [Rendering and per-page log](FINAL_REPORT_RENDER_VERIFICATION.md) · [Figure and table register](FINAL_REPORT_FIGURE_TABLE_MANIFEST.tsv) · [Artifact hashes](FINAL_REPORT_ARTIFACT_MANIFEST.tsv)

Earlier report versions match their original hashes. All generated project files remain under v2/report. The application, protected records, certified diagrams, SQL and staged submission were unchanged by this work.
""".replace('The slide-out Tables view','The expanded Tables view'))
# The inventory excludes its own bytes to avoid a circular digest.
index=R/'FINAL_REPORT_ARTIFACT_MANIFEST.tsv'
items=[out,pdf]+sorted(p for p in R.glob('FINAL_REPORT_*') if p!=index)+sorted(p for fld in [P('scripts/final'),P('assets/final')] for p in fld.iterdir() if p.is_file())+[B/n for n in ['inputs.tsv','checklist.json','map.json','pages.txt','parts.json','pins.json','hashes.txt']]+[B/f'p{i}.png' for i in range(1,48)]
assert all(p.is_file() for p in items)
tsv(index,[['path_from_report','size_bytes','sha256']]+[[str(z),z.stat().st_size,digest(z)] for z in items])
assert len(list(R.glob('FINAL_REPORT_*.md')))==8 and len(list(R.glob('FINAL_REPORT_*.tsv')))==2
for row in list(csv.reader(index.open(),delimiter='\t'))[1:]:assert digest(P(row[0]))==row[2]
print('Verified',len(items),'artifact hashes, excluding the manifest itself')
