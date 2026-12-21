from pathlib import Path
from swmm.toolkit import solver
from contextlib import redirect_stdout
import re
p=Path('swmm/field_10_1.inp')
f='swmm/refine'
Path(f+'.inp').write_text(p.read_text().replace('00:05:00','00:01:00'))
solver.swmm_run(f+'.inp',f+'.rpt',f+'.out')
Path(f+'.out').unlink()
