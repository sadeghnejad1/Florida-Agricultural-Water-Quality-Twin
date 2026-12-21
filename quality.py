"""Fixed temporal split. No concentration lags or post-test tuning."""
import pandas as pd,numpy as np,json
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error,r2_score,mean_squared_error
def get(f):
 d=pd.DataFrame([x['properties'] for x in json.load(open('data/'+f+'.json'))['features']])
 if f=='conductivity':d=d[d.time_series_id=='fa469f9b93f6496e871ea15393dde01a']
 d=d[d.approval_status=='Approved'].copy();d.index=pd.to_datetime(d.time)
 assert d.index.is_unique
 return pd.to_numeric(d.value).sort_index()
def run():
 d=pd.read_csv('field.csv',index_col=0,parse_dates=True)
 d['q']=get('flow')*.028316846592
 d['n']=get('nitrogen')
 d['ec']=get('conductivity')
 d['kg']=86.4*d.q*d.n
 d['sin']=np.sin(2*np.pi*d.index.dayofyear/365.25);d['cos']=np.cos(2*np.pi*d.index.dayofyear/365.25)
 d['q7']=d.q.rolling(7).mean();d['q30']=d.q.rolling(30).mean()
 d['ec7']=d.ec.rolling(7,min_periods=5).mean()
 d['rain7']=d.rain.rolling(7).sum()
 d['run7']=d.runoff10.rolling(7).sum()
 d['rain_ok']=d.missing.rolling(7).sum()==0
 d=d.loc['2019-10-01':].copy()
 d['wy']=d.index.year+(d.index.month>=10).astype(int)
 base=['sin','cos','q','q7','q30','ec','ec7','rain','rain7'];full=base+['runoff10','run7']
 ok=d[full+['n']].notna().all(axis=1)&d.rain_ok
 train=ok&(d.wy<=2022);test=ok&(d.wy>2022)
 print('training, test',train.sum(),test.sum())
 print(d.groupby('wy')[['n','q','kg','ec']].count(),d.groupby('wy')[['backup','missing','rain','runoff10','load10_1']].sum().round(2))
 d['month']=d.index.month
 d.loc[test,'season']=d.month[test].map(d.loc[train].groupby('month').n.mean())
 for name,features in [('no_swmm',base),('rf',full)]:
  model=RandomForestRegressor(n_estimators=300,min_samples_leaf=5,max_features=.8,n_jobs=2,random_state=42)
  model.fit(d.loc[train,features],d.loc[train,'n'])
  d.loc[test,name]=model.predict(d.loc[test,features])
 d['split']=np.where(train,'train',np.where(test,'test','excluded'))
 scores=[]
 for wy,v in [('all',d[test]),('2023',d[test&(d.wy==2023)]),('2024',d[test&(d.wy==2024)])]:
  for n in ['season','no_swmm','rf']:
   scores.append([wy,n,len(v),mean_absolute_error(v.n,v[n]),np.sqrt(mean_squared_error(v.n,v[n])),r2_score(v.n,v[n]),100*((v[n]*v.q*86.4).sum()/v.kg.sum()-1)])
 scores=pd.DataFrame(scores,columns=['water_year','model','days','mae','rmse','r2','load_bias_pct']);print(scores.round(4));scores.to_csv('metrics.csv',index=False)
 # Retrospective calendar sampling. Full approved daily-pair record, including days with missing ancillary predictors.
 paired=d[d.wy>2022].dropna(subset=['kg'])
 print('pairs, tonnes, top decile share',len(paired),paired.kg.sum()/1000,paired.kg.nlargest(int(np.ceil(.1*len(paired)))).sum()/paired.kg.sum())
 out=[]
 for wy in (2023,2024):
  a=d[d.wy==wy];ref=a.kg.sum()
  for k in (7,14,28):
   for start in range(k):
    p=a.n.iloc[start::k].dropna()
    est=p.reindex(a.index).interpolate(method='time',limit_direction='both')
    q=a.q.where(a.n.notna())
    out.append([wy,k,start,len(p),ref,(est*q*86.4).sum(),100*((est*q*86.4).sum()/ref-1)])
 t=pd.DataFrame(out,columns='wy interval phase samples reference_kg sampled_kg bias_pct'.split())
 print(t.groupby(['wy','interval']).bias_pct.agg(['min','median','max']).round(2))
 t.to_csv('sampling.csv',index=False)
 d.to_csv('daily.csv',index_label='date')
if __name__=='__main__':run()
