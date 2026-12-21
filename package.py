from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import pandas as pd,numpy as np
d=pd.read_csv('daily.csv')
s=pd.read_csv('sampling.csv')
a=d[d.wy==2024]
assert d.date.is_unique and len(s)==98 and len(d[d.split=='test'])==669
assert d[d.wy>2022].kg.count()==717
assert s[s.interval==7].bias_pct.abs().max()<3.4
assert abs(a.runoff10.sum()-131.89)<0.02
assert abs(a.nlargest(2,'runoff10').runoff10.sum()/a.runoff10.sum()-.687)<.001
print(a[['rain','runoff10','load10_1','load10_0.7']].sum())
print(d.groupby('wy')[['backup','missing']].sum())
print(s.groupby(['wy','interval']).bias_pct.agg(['min','max']))
for row in s.itertuples():
 assert np.isclose(row.bias_pct,100*(row.sampled_kg/row.reference_kg-1))
files='README.md requirements.txt package.py hydro.py refine.py quality.py figures.py template.html build.py sources.json data/rain.csv data/backup.csv data/nitrogen.json data/conductivity.json data/flow.json field.csv daily.csv metrics.csv sampling.csv Florida_Twin.html Florida_Field_and_River.pdf Florida_Preview.png 01_sampling.png 02_field.png 03_model.png'.split()
for ext in ['*.inp','*.rpt']:
 files.extend(Path('swmm').glob(ext))
name='Florida_Twin_Project.zip'
with ZipFile(name,'w',ZIP_DEFLATED) as z:
 for f in files:z.write(f)
with ZipFile(name) as z:
 assert z.testzip() is None
 print(len(z.namelist()),Path(name).stat().st_size)
