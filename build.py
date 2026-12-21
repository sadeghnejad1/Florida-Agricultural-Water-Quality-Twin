import pandas as pd
from pathlib import Path
d=pd.read_csv('daily.csv')
s=Path('template.html').read_text(encoding='utf-8-sig')
Path('Florida_Twin.html').write_text(s.replace('__DATA__',d[d.wy>2022].to_json(orient='records',double_precision=10)),encoding='utf8')
