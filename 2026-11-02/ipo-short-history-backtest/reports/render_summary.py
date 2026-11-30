from pathlib import Path
import argparse,html,io,re
from fontTools.ttLib import TTFont as FF
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak
parser=argparse.ArgumentParser(description='Render the frozen pilot summary as a three-page PDF.')
parser.add_argument('font',type=Path,help='Noto Sans SC variable font (TTF)')
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();p=Path(__file__).resolve().parent;text=(p/'summary.md').read_text(encoding='utf-8');n=args.output
for name,weight in [('reg',400),('bold',650)]:
 ff=FF(args.font);ss=subset.Subsetter();ss.populate(text=text+Path(__file__).read_text(encoding='utf-8')+''.join(chr(i) for i in range(32,127)));ss.subset(ff);ff=instantiateVariableFont(ff,{'wght':weight},inplace=True);font=io.BytesIO();ff.save(font);font.seek(0);pdfmetrics.registerFont(TTFont(name,font))
a=[];table=[]
def tab():
 if not table:return
 w=[102,54,117,116,101] if table[0][0].startswith('预测') else [167,84,80,83,76];t=Table(table,colWidths=w,hAlign='LEFT');t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'reg'),('FONTNAME',(0,0),(-1,0),'bold'),('FONTSIZE',(0,0),(-1,-1),9.4),('ALIGN',(1,0),(-1,-1),'RIGHT'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7f3ef')),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#bbcfc9'))]));a.extend([t,Spacer(0,8)]);table.clear()
for l in text.splitlines():
 if l.startswith('|'):table.append([s.strip() for s in l.strip('|').split('|')]);continue
 tab();
 if l=='---':a.append(PageBreak());continue
 if not l.strip():continue
 sty=(21,29,8,'bold','#142e3a') if l.startswith('# ') else (11.3,18,12,'reg','#4b656b') if l.startswith('## ') else (14,20,5,'bold','#176459') if l.startswith('### ') else (11.1,18.2,9,'reg','#203943');s=re.sub(r'^#+ ','',l);s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a color="#146d68" href="\2">\1</a>',html.escape(s));size,lead,gap,font,color=sty;a.append(Paragraph(s,ParagraphStyle('p',fontName=font,fontSize=size,leading=lead,wordWrap='CJK',textColor=colors.HexColor(color),spaceAfter=gap)))
def footer(c,d):c.setTitle('IPO 短历史预测：三组公开数据的实测结果');c.setFont('reg',8.6);c.setFillColor(colors.HexColor('#475d62'));c.drawString(48,30,'美国 IPO 配对试验  /  公开数据研究报告');c.drawRightString(A4[0]-48,30,str(d.page)+' / 3')
SimpleDocTemplate(str(n),pagesize=A4,leftMargin=43,rightMargin=43,topMargin=39,bottomMargin=54).build(a,onFirstPage=footer,onLaterPages=footer);print(n)
