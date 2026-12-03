
from pathlib import Path
import argparse, json, re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

parser = argparse.ArgumentParser(description='Build the official report DOCX from Markdown and PNG assets.')
parser.add_argument('output', type=Path)
tmp = parser.parse_args().output.resolve()
tmp.mkdir(parents=True, exist_ok=True)
root = Path(__file__).resolve().parents[1]
src = next(root.glob('*Report_Final.md'))
current=src.read_text(encoding='utf-8-sig')
pages_file=tmp/'pages.json'
actual=json.loads(pages_file.read_text(encoding='utf8')) if pages_file.exists() else {}
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Cm(2.5)
sec.header_distance=sec.footer_distance=Cm(1.15)
sec.different_first_page_header_footer=True
navy='173550'
def xml(tag,**attrs):
 e=OxmlElement('w:'+tag)
 for k,v in attrs.items(): e.set(qn('w:'+k),str(v))
 return e
def color(s): return RGBColor.from_string(s)
def setup(name,size,spacing=1.5,before=0,after=6,bold=False):
 if name not in doc.styles:doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
 s=doc.styles[name]
 s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.bold=bold; s.font.color.rgb=color('20252B')
 p=s.paragraph_format
 p.line_spacing=spacing; p.space_before=Pt(before); p.space_after=Pt(after)
 return s
setup('Normal',11,1.5)
setup('List Bullet',11,1.5,0,3)
for n,size in [(1,16),(2,13),(3,11.5)]:
 s=setup('Heading '+str(n),size,1.2,9,7,True)
 s.font.color.rgb=color(navy)
 s.paragraph_format.keep_with_next=True
setup('Cover main',22,1.2,0,12,True)
setup('Cover sub',17,1.35,0,14,True)
setup('Front title',16,1.2,0,13,True)
setup('Report index',10.5,1.04,0,1)
setup('Report cell',10.5,1.12,0,0)
setup('Report code',10,1.15,0,4)
setup('Report header',9,1,0,0)
setup('Picture',11,1,5,4)
setup('Figure Caption',10.5,1.15,0,9,True)
setup('Table Caption',10.5,1.15,5,9,True)
for name in ['Figure Caption','Table Caption']:
 doc.styles[name].font.color.rgb=color(navy)
def field(p,instr,cache=None):
 p.add_run()._r.append(xml('fldChar',fldCharType='begin'))
 r=p.add_run(); i=xml('instrText'); i.set(qn('xml:space'),'preserve'); i.text=' '+instr+' ';r._r.append(i)
 p.add_run()._r.append(xml('fldChar',fldCharType='separate'))
 if cache is not None: p.add_run(cache)
def endfield(p):p.add_run()._r.append(xml('fldChar',fldCharType='end'))
h=sec.header.paragraphs[0];h.style='Report header'
h.add_run('CEMENT FACTORY SIMULATOR  /  BÁO CÁO KỸ THUẬT').font.color.rgb=color(navy)
f=sec.footer.paragraphs[0];f.style='Report header';f.alignment=WD_ALIGN_PARAGRAPH.RIGHT
f.add_run('Trang ');field(f,'PAGE','1');endfield(f)
lang=xml('lang',val='vi-VN')
doc.styles['Normal'].element.get_or_add_rPr().append(lang)
doc.core_properties.title='Cement Factory Simulator – Technical Report'
doc.core_properties.subject='Báo cáo kỹ thuật xây dựng và mô phỏng hệ thống vận hành nhà máy xi măng'
doc.core_properties.keywords='Cement Factory, Industrial Simulation, IIoT, SCADA, OPC UA'
doc.core_properties.author='Võ Anh Nhật'
doc.core_properties.last_modified_by='Võ Anh Nhật'
doc.core_properties.comments=''
for sty in doc.styles:
 rpr=sty.element.find(qn('w:rPr'))
 if rpr is None:continue
 fonts=rpr.find(qn('w:rFonts'))
 if fonts is None:continue
 for name in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
  fonts.attrib.pop(qn('w:'+name),None)
def href(p,text,key,anchor=True):
 e=xml('hyperlink')
 if anchor:e.set(qn('w:anchor'),key)
 else:
  rid=p.part.relate_to(key,RT.HYPERLINK,is_external=True)
  e.set(qn('r:id'),rid)
 r=xml('r'); prop=xml('rPr');prop.append(xml('color',val=navy));r.append(prop)
 t=xml('t');t.text=text;r.append(t);e.append(r);p._p.append(e)
def runs(p,s):
 for chunk in re.split(r'(\*\*.+?\*\*|§[^§]+§|<sub>.+?</sub>|\[[^\]]+\]\([^)]+\))',s):
  if not chunk:continue
  if chunk.startswith('**') and chunk.endswith('**'):p.add_run(chunk[2:-2]).bold=True
  elif chunk.startswith('<sub>'):p.add_run(chunk[5:-6]).font.subscript=True
  elif chunk.startswith('§') and chunk.endswith('§'):
   r=p.add_run(chunk[1:-1]);r.font.name='Consolas';r.font.size=Pt(9.5)
  elif re.fullmatch(r'\[[^\]]+\]\([^)]+\)',chunk):
   title,key=re.fullmatch(r'\[([^\]]+)\]\(([^)]+)\)',chunk).groups()
   href(p,title,key,False)
  else:p.add_run(chunk)
# Markdown inline code delimiters are replaced for the shared parser.
current=current.replace(chr(96),'§')
ls=re.sub(r'<!-- md-index-start -->.*?<!-- md-index-end -->','',current,flags=re.S).splitlines()
plan=1
entries={}; indexes={'toc':[],'figures':[],'tables':[]}
for j,l in enumerate(ls):
 if l=='<!-- pagebreak -->':plan+=1
 match=re.match(r'^(#{1,2}) ((?:(?:CHƯƠNG [1-6]\. |[1-6]\.\d |Phụ lục )[^\n]+|Tài liệu tham khảo))$',l)
 group='toc' if match else None
 label=match[2] if match else l
 if re.match(r'^Hình [A-Z0-9]+\.[0-9]+\.',l):group='figures'
 if re.match(r'^Bảng [A-Z0-9]+\.[0-9]+\.',l):group='tables'
 if group:
  item=(label,actual.get(label,plan),str(j),'item_'+str(j), bool(match and match[1]=='##'))
  indexes[group].append(item);entries[j]=item
def mark(p,j):
 if j not in entries:return
 k=entries[j][3]
 p._p.insert(1 if p._p.pPr is not None else 0,xml('bookmarkStart',id=j+1,name=k))
 p._p.append(xml('bookmarkEnd',id=j+1))
def index(kind):
 rows=indexes[kind]
 commands={'toc':r'TOC \o "1-2" \h \z','figures':r'TOC \t "Figure Caption,1" \h \z','tables':r'TOC \t "Table Caption,1" \h \z'}
 for idx,(name,pageno,_,anchor,indent) in enumerate(rows):
  p=doc.add_paragraph(style='Report index')
  if indent:p.paragraph_format.left_indent=Cm(.45)
  p.paragraph_format.tab_stops.add_tab_stop(Cm(15.9),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
  if idx==0:field(p,commands[kind])
  href(p,name,anchor);p.add_run('\t'+str(pageno))
  if idx==len(rows)-1:endfield(p)
# Widths in centimetres for the 16 cm text area.
TABLE_WIDTHS = {
 "1.1": (3.7, 5.6, 6.7),
 "2.1": (2.0, 4.2, 5.4, 4.4),
 "2.2": (2.0, 4.2, 5.4, 4.4),
 "2.3": (2.2, 4.3, 5.0, 4.5),
 "2.4": (2.2, 4.3, 5.0, 4.5),
 "2.5": (2.5, 3.0, 3.6, 6.9),
 "2.6": (2.25, 4.0, 2.0, 1.55, 6.2),
 "3.1": (2.4, 6.2, 7.4),
 "3.2": (3.7, 3.0, 9.3),
 "4.1": (1.65, 6.1, 1.55, 3.35, 3.35),
 "4.2": (4.15, 3.0, 2.5, 6.35),
 "4.3": (2.5, 4.1, 9.4),
 "4.4": (4.7, 2.65, 2.65, 6.0),
 "4.5": (5.2, 10.8),
 "4.6": (2.15, 6.85, 7.0),
 "4.7": (3.15, 3.15, 3.3, 2.15, 4.25),
 "5.1": (3.3, 5.2, 7.5),
 "5.2": (2.4, 3.6, 4.1, 2.3, 3.6),
 "5.3": (3.2, 4.35, 4.75, 3.7),
 "6.1": (3.1, 6.65, 6.25),
 "A.1": (2.0, 6.8, 7.2),
 "A.2": (2.7, 3.4, 3.2, 4.0, 2.7),
 "B.1": (3.9, 12.1),
 "C.1": (3.5, 6.2, 6.3),
 "D.1": (4.4, 11.6),
}


def tbl(rows, table_number):
 n=len(rows[0]); t=doc.add_table(rows=0,cols=n); t.autofit=False
 borders=xml('tblBorders')
 for side in ('top','left','bottom','right','insideH','insideV'):
  borders.append(xml(side,val='single',sz='4',space='0',color='859BAA'))
 t._tbl.tblPr.insert_element_before(borders,'w:shd','w:tblLayout','w:tblCellMar','w:tblLook')
 widths=TABLE_WIDTHS[table_number]
 assert len(widths)==n and abs(sum(widths)-16)<1e-8, table_number
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for j,row in enumerate(rows):
  rr=t.add_row()
  rr._tr.get_or_add_trPr().append(xml('cantSplit'))
  if j==0:rr._tr.get_or_add_trPr().append(xml('tblHeader',val='1'))
  for k,(c,s) in enumerate(zip(rr.cells,row)):
   c.width=Cm(widths[k])
   bg=navy if j==0 else ('EDF2F6' if j%2 else 'F8FAFC')
   c._tc.get_or_add_tcPr().append(xml('shd',fill=bg))
   p=c.paragraphs[0];p.style='Report cell';runs(p,s)
   if n==4 and len(rows)>2 and rows[1][0] in {'SL-301','WF-401A'}:
    p.paragraph_format.line_spacing=1.0
    p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.space_after=Pt(0)
   if j==0:
    for r in p.runs:r.bold=True;r.font.color.rgb=color('FFFFFF')
def para(s,style=None,j=None):
 p=doc.add_paragraph(style=style);runs(p,s)
 if j is not None:mark(p,j)
 return p



def equation(number):
 def math(tag):
  return OxmlElement('m:'+tag)
 def atom(text):
  if isinstance(text,tuple):
   typ,base,value=text
   obj=math('sSub' if typ=='sub' else 'f')
   for tag,parts in zip(('e','sub') if typ=='sub' else ('num','den'),(base,value)):
    el=math(tag)
    for part in parts:el.append(atom(part))
    obj.append(el)
   return obj
  r=math('r');t=math('t');t.set(qn('xml:space'),'preserve');t.text=text;r.append(t)
  return r
 def sub(a,b):return ('sub',[a],[b])
 def fraction(a,b):return ('frac',a,b)
 formulas={
  '2.1':['Δm = ',fraction(['q × Δt'],['3600'])],
  '2.2':[sub('M','k+1'),' = ',sub('M','k'),' − ',sub('m','xuất'),' + ',sub('m','nhập')],
  '2.3':[sub('q','tổng'),' = ',fraction([sub('q','mịn')],['f']),',   ',sub('q','hồi'),' = ',sub('q','tổng'),' − ',sub('q','mịn')],
  '2.4':['E = ',sub('E','max'),' × min(h, ',fraction(['Q'],[sub('Q','ref')]),', 1)'],
  '2.5':[sub('e','nước'),' = max(0, ',fraction(['w − ',sub('w','đích')],['1 − ',sub('w','đích')]),')']
 }
 p=doc.add_paragraph()
 p.paragraph_format.space_before=Pt(2)
 p.paragraph_format.space_after=Pt(5)
 p.paragraph_format.keep_with_next=True
 tabs=p.paragraph_format.tab_stops
 tabs.add_tab_stop(Cm(8),WD_TAB_ALIGNMENT.CENTER)
 tabs.add_tab_stop(Cm(15.9),WD_TAB_ALIGNMENT.RIGHT)
 p.add_run('\t')
 obj=math('oMath')
 for token in formulas[number]:obj.append(atom(token))
 p._p.append(obj)
 p.add_run('\t('+number+')').font.size=Pt(10)

i=0; cover=True; break_next=False
while i<len(ls):
 l=ls[i]; j=i; i+=1
 if not l.strip():continue
 if l=='<!-- pagebreak -->':break_next=True;cover=False;continue
 if l in {'<!-- toc -->','<!-- figures -->','<!-- tables -->'}:
  tag=l.split()[1]
  if tag in ('figures','tables'):para('Hình' if tag=='figures' else 'Bảng','Heading 3')
  index(tag);continue
 if l=='$$':
  content=ls[i];i+=2
  equation(re.search(r'\((2\.\d)\)\s*$',content)[1])
  continue
 if l.startswith('~~~'):
  code=[]
  while i<len(ls) and not ls[i].startswith('~~~'):code.append(ls[i]);i+=1
  i+=1
  p=doc.add_paragraph(style='Report code')
  r=p.add_run('\n'.join(code));r.font.name='Consolas'
  p.paragraph_format.keep_with_next=True
  continue
 if l.startswith('|'):
  rows=[l]
  while i<len(ls) and ls[i].startswith('|'):rows.append(ls[i]);i+=1
  parsed=[[q.strip() for q in row.strip('| ').split('|')] for row in rows]
  caption=next(line for line in ls[i:] if line.strip())
  number=re.match(r'^Bảng ([A-Z0-9]+[.][0-9]+)[.]',caption)
  if not number:
   raise ValueError(f"Missing table caption after {rows[0]}")
  tbl([r for r in parsed if not all(re.fullmatch(r':?-+:?',q) for q in r)],number[1])
  continue
 if l.startswith('!['):
  alt,path=re.fullmatch(r'!\[(.+)\]\((.+)\)',l).groups()
  path = str(Path(path).with_suffix('.png')) if path.endswith('.svg') else path
  p=doc.add_paragraph(style='Picture');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  shape=p.add_run().add_picture(str(root/path),width=Cm({'overview.png':14,'z01.png':14.5,'z02.png':13,'z34.png':12.6,'gas.png':15.3,'architecture.png':16,'baseline_inventory.png':15.9}.get(Path(path).name,16)))
  shape._inline.docPr.set('descr',alt)
  p.paragraph_format.keep_with_next=True
  continue
 m=re.match(r'^(#{1,3}) (.*)',l)
 if m:
  if cover:
   p=para(m[2],'Cover main' if len(m[1])==1 else 'Cover sub')
   p.alignment=WD_ALIGN_PARAGRAPH.CENTER
   if len(m[1])==1: p.paragraph_format.space_before=Pt(110)
  else:
   style='Heading '+str(len(m[1])) if j in entries or len(m[1])>1 else 'Front title'
   p=para(m[2],style,j)
   if break_next:p.paragraph_format.page_break_before=True;break_next=False
  continue
 if l.startswith('- '):para(l[2:],'List Bullet');continue
 p=para(l,'Figure Caption' if l.startswith('Hình ') else 'Table Caption' if l.startswith('Bảng ') else None,j)
 if l.startswith(('**Trao đổi nhiệt','Bộ giải biến đổi vật liệu')) or (l.startswith('**') and l.endswith('**')):p.paragraph_format.keep_together=True
 if cover:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.save(tmp / src.with_suffix('.docx').name)
(tmp/'entries.json').write_text(json.dumps([x[0] for x in entries.values()],ensure_ascii=False),encoding='utf8')
