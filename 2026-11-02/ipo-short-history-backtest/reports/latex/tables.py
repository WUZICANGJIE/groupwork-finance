"""Generate TeX table bodies from the frozen aggregate results; Python standard library."""
import csv,pathlib
p=pathlib.Path(__file__).resolve().parent;out=p/'tables';out.mkdir(exist_ok=True)
read=lambda n:list(csv.DictReader((p/'aggregates'/n).open(encoding='utf-8-sig')))
rows=[];means=[];sensitivity=[]
def tab(s):return ' & '.join(s)+r' \\'+'\n'
for f,title in [('older_daily','2016--17'),('daily','2024--26')]:
 sc=read(f+'-scores.csv');cn=read(f+'-contrasts.csv');
 def val(g,task,model,col='loss'):
  return float(next(r[col] for r in sc if r['sample']=='full' and r['age']=='5' and r['context']=='5' and r['group']==g and r['task']==task and r['model']==model))
 for g,grp in [('IPO','新股'),('MATURE','成熟股')]:
  t=next(r for r in cn if r['sample']=='full' and r['age']=='5' and r['group']==g and r['task']=='risk');rows.append(tab([title,grp,t['n'],*[f'{val(g,"risk",mo):.3f}' for mo in ['persistence','har','fm','blend']],f"${float(t['gain']):+.3f}$"]));means.append(tab([title,grp,*[f'{val(g,"mean",mo,"rmse"):.2f}' for mo in ['zero','ar','fm','blend']]]));
 for k,c in [('1','1'),('5','5'),('10','10'),('22','22'),('22','5')]:
  t=next(r for r in cn if r['sample']=='full' and r['age']==k and r['context']==c and r['group']=='IPO_minus_MATURE' and r['task']=='risk');sensitivity.append((f,k,c,t))
for n,rr in [('risk',rows),('mean',means)]: (out/(n+'.tex')).write_text(''.join(rr))
rr=[]
for k,c in [('1','1'),('5','5'),('10','10'),('22','22'),('22','5')]:
 v=[r for h,a,b,r in sensitivity if (a,b)==(k,c)]; rr.append(tab([k,c,*[s for r in v for s in [r['n'],f"${float(r['gain']):+.3f}$",f"$[{float(r['lo']):+.3f}, {float(r['hi']):+.3f}]$"]]]))
(out/'age.tex').write_text(''.join(rr));sr=read('minute.csv');rr=[]
for g,grp in [('IPO','新股'),('MATURE','成熟股')]:
 bucket={r['model']:float(r['score']) for r in sr if r['group']==g and r['fit']=='fitted' and r['subset']=='first6'};rr.append(tab([grp,*[f'{bucket[m]:.3f}' for m in ['v_prev','v_mean5','v_har','v_fm','v_blend']]]))
(out/'minute.tex').write_text(''.join(rr))
