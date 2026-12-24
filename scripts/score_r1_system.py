import csv, io, zipfile
from statistics import mean
from pathlib import Path
import numpy as np
from audit_r1_independent_checker import audit
out = Path('outputs/runs/r1_system')
rows = list(csv.DictReader((out/'cases.csv').open()))
assert len(rows)==1200
with zipfile.ZipFile(out/'grids.zip') as z:
    for i in range(1,201):
        cid = f'hold{i:03}'
        subset = [r for r in rows if r['case']==cid]
        with np.load(io.BytesIO(z.read(cid+'.npz'))) as gs:
            assert len(subset)==len(gs.files)==6
            for r in subset:
                g = gs[r['method']]
                assert len(audit(g))==int(r['independent'])
                r['same'] = int(np.array_equal(g,gs['KnitForge']))
summary = []
for tex in ['all']+sorted({r['texture'] for r in rows}):
    for method in dict.fromkeys(r['method'] for r in rows):
        t = [r for r in rows if r['method']==method and tex in ('all',r['texture'])]
        def avg(k):
            a = [float(r[k]) for r in t if r[k]!='']
            return round(mean(a),6) if a else ''
        summary.append(dict(texture=tex,method=method,n=len(t),
            hard_pass=sum(not(int(r['hard']) or int(r['independent'])) for r in t),
            joint=sum(not any(int(r[k]) for k in ('hard','independent','craft')) for r in t),
            craft=sum(int(r['craft']) for r in t),event=avg('recall'),dense=avg('dense_recall'),
            extra=avg('extra'),changed=avg('changed'),seconds=avg('seconds'),same=sum(r['same'] for r in t)))
with (out/'summary.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=summary[0])
    writer.writeheader()
    writer.writerows(summary)
