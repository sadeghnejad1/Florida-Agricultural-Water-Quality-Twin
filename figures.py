from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md, numpy as np, pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter
d=pd.read_csv('daily.csv',index_col='date',parse_dates=True)
s=pd.read_csv('sampling.csv')
metrics=pd.read_csv('metrics.csv')
navy='#112F43';teal='#007A71';orange='#CC542B';blue='#2967AB';muted='#486477';grid='#DBE5E7'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'text.color':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':grid,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0,'pdf.fonttype':42})
pdf=PdfPages('Florida_Field_and_River.pdf')
def page(i,title,sub):
 f=plt.figure(figsize=(13.5,8.25))
 f.text(.058,.945,'SOUTHWEST FLORIDA     /     AGRICULTURAL NUTRIENTS & WATER QUALITY',size=10.5,color=teal,weight='bold')
 f.text(.94,.945,'HISTORICAL PILOT      •      0'+str(i)+'   /   03',ha='right',color=teal,size=10,weight='bold')
 f.text(.058,.862,title,weight='bold',size=22)
 f.text(.058,.808,sub,color=muted,size=12)
 return f
def ax(box,title):
 a=f.add_axes(box);a.set_title(title,loc='left',size=12,weight='bold',pad=13);a.set_axisbelow(True);a.grid(axis='y',color=grid,lw=.75);a.tick_params(pad=7);return a
def end(name,headline,note):
 f.text(.058,.088,headline,size=11.5,weight='bold')
 f.text(.058,.043,note,size=9.6,color=muted)
 pdf.savefig(f);f.savefig(name+'.png',dpi=150);plt.close(f)
def monthly(a,index):
 a.set_xlim(index.min(),index.max());a.xaxis.set_major_locator(md.MonthLocator(interval=2));a.xaxis.set_major_formatter(md.DateFormatter('%b\n%Y'))
f=page(1,'How much does the sampling calendar matter?','Caloosahatchee River at S-79, near Olga   /   Daily USGS discharge and nitrate plus nitrite as nitrogen (NOₓ–N)')
v=d[d.wy>=2023]
a=ax([.087,.535,.845,.183],'Estimated daily NOₓ–N transport  /  metric tons per day')
a.fill_between(v.index,0,v.kg/1000,color='#a4dad1');a.plot(v.index,v.kg/1000,color=teal,lw=1.1);monthly(a,v.index)
a.set_ylim(0,8);a.axvline(pd.Timestamp('2023-10-01'),color=muted,ls='--',lw=1)
for date,t in [('2022-10-15','WY 2023    414.6 t   /   361 days'),('2023-10-15','WY 2024    501.6 t   /   356 days')]:a.text(pd.Timestamp(date),6.9,t,weight='bold')
for j,wy in enumerate([2023,2024]):
 a=ax([.087+j*.46,.211,.385,.174],f'WY {wy}    /    Error by sampling interval (%)')
 a.axhline(0,color=navy,lw=1)
 for k,interval in enumerate([7,14,28]):
  u=s[(s.wy==wy)&(s.interval==interval)].bias_pct.to_numpy()
  a.scatter(k+np.linspace(-.23,.23,len(u)),u,s=23,color=teal if interval==7 else blue if interval==14 else orange,ec='white',lw=.45,zorder=3)
  a.text(k,16.3,f'{u.min():+.1f} to {u.max():+.1f}%',ha='center',size=9.5,weight='bold')
 a.set(ylim=(-16,20),xlim=(-.5,2.5),yticks=[-10,0,10],xticks=[0,1,2],xticklabels=['7 days','14 days','28 days'])
end('01_sampling','Each dot is a different starting day. Weekly estimates stayed within 3.4% of the daily benchmark in both years.','USGS 02292900   •   Water years start October 1. Daily mean flow × concentration, paired days only. Gaps are blank. Scheduled samples are interpolated.')
f=page(2,'Two June days produced 69% of modeled annual runoff','A hypothetical 1 ha field driven by regional rainfall   /   EPA SWMM 5.2.4   /   Water year 2024')
v=d.loc['2024-06-09':'2024-06-18'];w=d[d.wy==2024]
for i,(title,values,color) in enumerate([('Airport rainfall  /  mm',v.rain,blue),('SWMM surface runoff  /  mm   •   K = 10 mm/h',v.runoff10,teal),('S-79 river transport  /  metric tons NOₓ–N per day',v.kg/1000,orange)]):
 a=ax([.085,.593-.198*i,.435,.124],title);a.bar(range(10),values,color=color,width=.7)
 a.set_xticks(range(10),[t.day for t in v.index] if i==2 else ['']*10);a.set_xlim(-.6,9.6)
 if i==2:a.set_xlabel('June 2024')
 a.axvspan(2.5,4.5,color='#EED993',alpha=.32,zorder=0)
a=ax([.61,.51,.31,.205],'Sensitivity to soil conductivity')
vals=[w['runoff'+str(k)].sum() for k in [3,10,30]];a.bar([0,1,2],vals,color=['#8FC7BE',teal,'#8FC7BE'],width=.55);a.set(ylim=(0,455),xticks=range(3),xticklabels=['3 mm/h','10 mm/h','30 mm/h']);a.set_ylabel('Runoff (mm/year)')
for i,r in enumerate(vals):a.text(i,r+12,f'{r:.1f}',ha='center',weight='bold')
f.text(.60,.40,'What the field simulation tells us',weight='bold',size=13)
f.text(.60,.356,'June 12–13 received 277.9 mm of rain. The middle\nscenario generated 90.6 mm of surface runoff,\nout of 131.9 mm for the year.\n\nAt an assumed 1 mg N/L, annual surface export\nwas 1.32 kg N/ha. The field is uncalibrated.',va='top',size=11,linespacing=1.42,color=muted)
end('02_field','The river series is a regional comparison. The model does not route field losses to S-79 or simulate lysimeter drainage.','Rainfall from IEM RSW with FMY backup. One missing hour in WY 2024 was zero-filled. K is assumed saturated hydraulic conductivity. No measured field chemistry.')
f=page(3,'What could the model estimate without a nutrient reading?','Same-day NOₓ–N concentration at S-79   /   Fit on 994 days in WY 2020–22   /   Tested on 669 later days in WY 2023–24')
a=ax([.093,.526,.838,.196],'Daily concentration  /  mg N/L')
v=d[d.wy>=2023];a.plot(v.index,v.n,color=navy,lw=1.1,label='USGS observations');a.plot(v.index,v.rf,color=orange,lw=1.25,label='Random forest with SWMM');monthly(a,v.index);a.legend(ncol=2,frameon=False,loc='upper left',fontsize=10);a.set_ylim(0,.68)
a=ax([.10,.185,.38,.185],'Mean absolute error  /  mg N/L   •   lower is better')
v=metrics.iloc[:3].mae.to_numpy();a.bar(range(3),v,color=['#9baeb7',teal,orange],width=.6);a.set(xticks=range(3),xticklabels=['Monthly mean','Forest','Forest + SWMM'],ylim=(0,.09))
for i,r in enumerate(v):a.text(i,r+.003,f'{r:.4f}',ha='center',weight='bold')
f.text(.553,.39,'The runoff feature added little',size=14,weight='bold')
f.text(.553,.34,'The forest without SWMM had the lowest error.\nAdding simulated runoff changed R² from 0.323 to\n0.312 and underestimated paired-day load by 23%.\n\nMeasured flow and conductivity are inputs. This is\na retrospective estimate, not a next-day forecast.',va='top',size=11,linespacing=1.4,color=muted)
end('03_model','Keep direct measurements during high flows. A low average concentration error can mask a large mass deficit.','The baseline uses training-period calendar-month means. Both forests use the same dates. Blank prediction intervals indicate insufficient data for evaluation.')
pdf.close()
