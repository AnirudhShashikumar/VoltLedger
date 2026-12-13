import pypdfium2 as pdf,glob
from pathlib import Path as P
d=pdf.PdfDocument(glob.glob('output/*Draft.pdf')[0]);texts=[]
for j,p in enumerate(d):
 t=p.get_textpage().get_text_bounded().replace('\r','').strip()
 texts.append(t);lines=t.splitlines();print(j+1,' '.join(lines[1:3])[:52],len(t),t[-63:].replace('\n',' '))
 p.render(scale=1).to_pil().save(f'build/p{j+1}.png')
P('build/pages.txt').write_text('\f'.join(texts))
