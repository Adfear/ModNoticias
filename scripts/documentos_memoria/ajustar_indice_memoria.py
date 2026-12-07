from lxml import etree as E
from zipfile import ZipFile
from pathlib import Path
import re, collections
src=Path('C:/Users/adrian/Desktop/ModNoticias_memoria_final.odt')
z=ZipFile(src); c=E.fromstring(z.read('content.xml')); s=E.fromstring(z.read('styles.xml')); ns=c.nsmap
def q(n):
 a,b=n.split(':');return '{'+ns[a]+'}'+b
def xp(e,p):return e.xpath(p,namespaces=ns)
def txt(e):return ''.join(e.itertext()).strip()
body=xp(c,'//office:text')[0]
def ps(e):return e.get(q('text:style-name'),'')
nodes=xp(body,'.//text:p|.//text:h')
from copy import deepcopy
import sys
def el(n, **attrs):
 e=E.Element(q(n))
 for k,v in attrs.items():e.set(q(k),v)
 return e
def prop(e,tag):
 v=e.find(q(tag))
 if v is None:v=el(tag);e.append(v)
 return v
def setv(e,**attrs):
 for k,v in attrs.items():e.set(q(k),v)
styles={e.get(q('style:name')):e for e in xp(c,'//style:style')}
def fmt(name,group,**attrs):setv(prop(styles[name],'style:'+group+'-properties'),**attrs)
heading=[e for e in nodes[27:] if e.tag==q('text:h') and txt(e)]
for e in nodes[27:]:
 if e.tag==q('text:h') and not txt(e):
  e.tag=q('text:p');e.attrib.pop(q('text:outline-level'),None)
for e in heading:
 if txt(e)=='10. Líneas futuras':
  for child in e.iter():
   if child.tail and '10. Líneas futuras' in child.tail:child.tail=child.tail.replace('10. Líneas futuras','9. Líneas futuras')
 if re.match(r'^\d+\.\d+\.\d+',txt(e)):
  e.set(q('text:outline-level'),'3')
  fmt(ps(e),'text',**{'fo:color':'#9b5d83','fo:font-weight':'bold','style:font-name':'Arial'})
  for t in xp(e,'.//text:tab'):t.getparent().remove(t) if not t.tail else None
for name in set(ps(e) for e in nodes[27:] if txt(e) and e not in heading and not xp(e,'ancestor::table:table') and ps(e)!='P47'):
 fmt(name,'text',**{'fo:font-size':'12pt','style:font-name':'Arial'})
 fmt(name,'paragraph',**{'fo:line-height':'150%','fo:text-align':'justify'})
for e in nodes[7:27]:body.remove(e)
for idx in [44,248,257,261,402,405]:
 e=nodes[idx]
 if not txt(e) and not xp(e,'.//draw:frame|.//text:bookmark'):e.getparent().remove(e)
st=deepcopy(styles['P11']);st.set(q('style:name'),'ObjetivosInicio');styles['ObjetivosInicio']=st
styles['P11'].getparent().append(st);fmt('ObjetivosInicio','paragraph',**{'fo:break-before':'page'})
nodes[37].set(q('text:style-name'),'ObjetivosInicio')
nodes[6].tag=q('text:p');nodes[6].attrib.pop(q('text:outline-level'))
auto=xp(c,'//office:automatic-styles')[0]
for lev in range(1,4):
 name='IndiceNivel'+str(lev);st=el('style:style',**{'style:name':name,'style:family':'paragraph','style:parent-style-name':'Standard'})
 auto.append(st)
 setv(prop(st,'style:text-properties'),**{'style:font-name':'Arial','fo:font-size':'12pt','fo:font-weight':'bold' if lev==1 else 'normal','fo:color':'#57425a' if lev==1 else '#302a33'})
 pp=prop(st,'style:paragraph-properties');setv(pp,**{'fo:line-height':'125%','fo:margin-top':'0.1cm' if lev==1 else '0cm','fo:margin-bottom':'0cm','fo:margin-left':str((lev-1)*0.45)+'cm','fo:keep-with-next':'always' if lev==1 else 'auto'})
 stops=el('style:tab-stops');pp.append(stops);stops.append(el('style:tab-stop',**{'style:position':str(15.4-(lev-1)*0.45)+'cm','style:type':'right','style:leader-style':'dotted','style:leader-text':'.'}))
toc=el('text:table-of-content',**{'text:name':'IndiceModNoticias','text:protected':'true'})
body.insert(body.index(nodes[6])+1,toc)
source=el('text:table-of-content-source',**{'text:outline-level':'3','text:use-outline-level':'true'});toc.append(source)
for lev in range(1,4):
 templ=el('text:table-of-content-entry-template',**{'text:outline-level':str(lev),'text:style-name':'IndiceNivel'+str(lev)});source.append(templ)
 for n in ['link-start','text','tab-stop','page-number','link-end']:
  a=el('text:index-entry-'+n);templ.append(a)
  if n=='tab-stop':setv(a,**{'style:type':'right','style:leader-char':'.'})
cache=el('text:index-body');toc.append(cache)
st=deepcopy(next(e for e in auto if e.get(q('style:name'))=='IndiceNivel1'))
st.set(q('style:name'),'IndiceContinuacion')
prop(st,'style:paragraph-properties').set(q('fo:break-before'),'page');auto.append(st)
pages=Path('tmp/modindice-pages.txt')
nums=pages.read_text().split() if pages.exists() else ['00']*len(heading)
for e,num in zip(heading,nums,strict=True):
 lev=e.get(q('text:outline-level'));p=el('text:p',**{'text:style-name':'IndiceNivel'+lev});cache.append(p)
 if txt(e).startswith('5. Diseño'):p.set(q('text:style-name'),'IndiceContinuacion')
 mark=xp(e,'.//text:bookmark/@text:name')[0]
 a=el('text:a',**{'xlink:type':'simple','xlink:href':'#'+mark});p.append(a)
 span=el('text:span',**{'text:style-name':'IndiceEnlace'});a.append(span);span.text=txt(e)
 t=el('text:tab');span.append(t);t.tail=num
st=el('style:style',**{'style:name':'IndiceEnlace','style:family':'text'});auto.append(st)
setv(prop(st,'style:text-properties'),**{'fo:color':'#503c54','style:text-underline-style':'none'})
from zipfile import ZipFile
out=Path('output/ModNoticias_memoria_ajustada.odt')
with ZipFile(out,'w') as dest:
 for item in z.infolist():
  dest.writestr(item,E.tostring(c,encoding='UTF-8',xml_declaration=True) if item.filename=='content.xml' else z.read(item))
print(len(heading))

