from zipfile import ZipFile
from lxml import etree as E
from pathlib import Path
from copy import deepcopy
z=ZipFile('output/ModNoticias_indice_compacto.odt')
r=E.fromstring(z.read('content.xml'));ns=r.nsmap
def q(k):
 a,b=k.split(':');return '{'+ns[a]+'}'+b
def prop(e,k):
 t=e.find(q(k))
 if t is None:t=E.SubElement(e,q(k))
 return t
st={e.get(q('style:name')):e for e in r.iter(q('style:style'))}
for p in r.xpath('//office:text//text:p|//office:text//text:h',namespaces=ns):
 n=p.get(q('text:style-name'))
 if p.tag==q('text:h') or n in {'P1','P2','P3','P4','P5','P6'}:continue
 if n not in st or not ''.join(p.itertext()).strip():continue
 e=st[n];tp=prop(e,'style:text-properties')
 tp.set(q('style:font-name'),'Arial');tp.set(q('fo:font-size'),'12pt')
 pp=prop(e,'style:paragraph-properties')
 pp.set(q('fo:line-height'),'150%');pp.set(q('fo:text-align'),'justify')
 if n in ['P7','P8','P9']:
  for k,v in [('margin-left','-0.75cm' if n!='P8' else '-0.45cm'),('margin-right','-0.75cm'),('margin-top','0cm'),('margin-bottom','0cm')]:pp.set(q('fo:'+k),v)
 for sp in p.iter(q('text:span')):
  sty=st.get(sp.get(q('text:style-name')))
  if sty is not None:
   name='ArialTexto'+sty.get(q('style:name'))
   if name not in st:
    cp=deepcopy(sty);cp.set(q('style:name'),name);sty.getparent().append(cp);st[name]=cp
    t=prop(cp,'style:text-properties');t.set(q('style:font-name'),'Arial');t.set(q('fo:font-size'),'12pt')
   sp.set(q('text:style-name'),name)
out=Path('output/ModNoticias_Arial12.odt')
with ZipFile(out,'w') as w:
 for i in z.infolist():w.writestr(i,E.tostring(r,encoding='UTF-8',xml_declaration=True) if i.filename=='content.xml' else z.read(i))

