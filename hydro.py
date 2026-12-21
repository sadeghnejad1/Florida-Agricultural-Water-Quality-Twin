"""Run from this directory. Offline public data extracts in data/."""
import numpy as np,pandas as pd, re, json
from pathlib import Path
from swmm.toolkit import solver,output,shared_enum as e
def rainfile(name):
 d=pd.read_csv('data/'+name+'.csv',parse_dates=['valid'])
 d=d[d.valid.dt.minute>=40].copy()
 d=d.assign(delta=(d.valid.dt.minute-53).abs()).sort_values('delta')
 d=d[~d.valid.dt.floor('h').duplicated()]
 # Report at :53 represents the preceding hour. Snap end to nearest hour.
 v=pd.to_numeric(d.p01i.replace({'T':'0','M':np.nan}),errors='raise')*25.4
 v.index=d.valid.dt.round('h')-pd.Timedelta(hours=6)
 return v.groupby(level=0).sum(min_count=1)
def run():
 idx=pd.date_range('2019-01-01','2024-10-01',freq='h',inclusive='left')
 a=rainfile('rain').reindex(idx);b=rainfile('backup').reindex(idx)
 x=a.fillna(b);print('rain gap counts',len(x),a.isna().sum(),x.isna().sum())
 d=pd.DataFrame({'rain':x.fillna(0),'backup':(a.isna()&b.notna()).astype(int),'missing':x.isna().astype(int)}).resample('D').sum()
 Path('swmm').mkdir(exist_ok=True)
 ts='\n'.join(f'R {t:%m/%d/%Y %H:%M} {v:.4f}' for t,v in x[x>0].items())
 for k,emc in [(3,1),(10,1),(30,1),(10,.7)]:
  f=f'swmm/field_{k}_{emc}'
  model=f"""[TITLE]
Illustrative one hectare pervious field, water quality sensitivity only
[OPTIONS]
FLOW_UNITS CMS
INFILTRATION GREEN_AMPT
FLOW_ROUTING KINWAVE
START_DATE 01/01/2019
START_TIME 00:00:00
REPORT_START_DATE 01/01/2019
REPORT_START_TIME 00:00:00
END_DATE 10/01/2024
END_TIME 00:00:00
REPORT_STEP 00:05:00
WET_STEP 00:05:00
DRY_STEP 00:05:00
ROUTING_STEP 00:05:00
[EVAPORATION]
CONSTANT 4
[RAINGAGES]
G VOLUME 1:00 1.0 TIMESERIES R
[SUBCATCHMENTS]
Field G Outlet 1 0 100 0.3 0
[SUBAREAS]
Field 0.015 0.2 1 4 0 OUTLET
[INFILTRATION]
Field 110 {k} 0.25
[OUTFALLS]
Outlet 0 FREE NO
[POLLUTANTS]
NOxN MG/L 0 0 0 0 NO
[LANDUSES]
Crop 0 0 0
[COVERAGES]
Field Crop 100
[WASHOFF]
Crop NOxN EMC {emc} 0 0 0
[TIMESERIES]
{ts}
[REPORT]
SUBCATCHMENTS ALL
NODES ALL
[COORDINATES]
Outlet 50 0
[POLYGONS]
Field 0 1
Field 100 1
Field 100 101
Field 0 101
"""
  Path(f+'.inp').write_text(model)
  solver.swmm_run(f+'.inp',f+'.rpt',f+'.out')
  report=Path(f+'.rpt').read_text()
  assert 'ERROR ' not in report
  o=output.init();output.open(o,f+'.out');n=output.get_times(o,e.Time.NUM_PERIODS)
  def get(what):return np.array(output.get_subcatch_series(o,0,what,0,n-1)).reshape(-1,288)
  q=get(e.SubcatchAttribute.RUNOFF_RATE)
  c=get(e.SubcatchAttribute.POLLUT_CONC_0)
  output.close(o);Path(f+'.out').unlink()
  d['runoff'+str(k)]=q.sum(1)*300/10
  d['load'+str(k)+'_'+str(emc)]=(q*c).sum(1)*.3
  print(k,emc,q.sum()*300/10,c.max(),(q*c).sum()*.3,flush=True)
 d.to_csv('field.csv',index_label='date')
if __name__=='__main__':run()
