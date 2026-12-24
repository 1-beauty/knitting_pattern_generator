import json
from run_r1_cross import METHODS, inputs, check_physical, check_craft_actions
import csv, io, zipfile
from statistics import mean
from pathlib import Path
import numpy as np
from audit_r1_independent_checker import audit
out = Path('outputs/runs/r1_cross')
rows = list(csv.DictReader((out/'cases.csv').open()))
assert len(rows)==1200
with zipfile.ZipFile(out/'grids.zip') as z:
    for i,original in enumerate(inputs(),1):
        cid = f'cross{i:03}'
        subset = [r for r in rows if r['case']==cid]
        assert json.loads(z.read('plans/'+cid+'.json'))==original
        d=json.loads(z.read(cid+'.json'))
        regs={m['region_id']:m['placement'] for m in d['plan']['regions']}
        ids=set()
        resized=False
        for m in original['motifs']:
            k=m['motif_id']
            p=regs[k]
            assert p.get('parent_id')==m.get('parent_id')
            assert all(p[t]==m['region'][t] for t in ('center','shape') if t in m['region'])
            if p['size']!=m['region']['size']:
                resized=True
                if i<10: print(cid,k,m['region']['size'],p['size'])
            if k!='frame':
                ids.add(k)
        assert set(r['method'] for r in subset)==set(METHODS)
        with np.load(io.BytesIO(z.read(cid+'.npz'))) as gs:
            assert len(subset)==len(gs.files)==6
            for r in subset:
                g = gs[r['method']]
                assert len(audit(g))==int(r['independent'])
                assert g.shape==(40,40)
                assert len(check_physical(g))==int(r['hard'])
                assert len(check_craft_actions(g))==int(r['craft'])
                r['resized']=int(resized)
                r['complete']=int(ids<={k for y,x,a,k in d['events'] if g[y,x]==a})
                r['scheduled']=int(ids<={e[-1] for e in d['events']})
                r['same'] = int(np.array_equal(g,gs['KnitForge']))
summary = []
for tex in ['all']+sorted({r['family'] for r in rows}):
    for method in dict.fromkeys(r['method'] for r in rows):
        t = [r for r in rows if r['method']==method and tex in ('all',r['family'])]
        def avg(k):
            a = [float(r[k]) for r in t if r[k]!='']
            return round(mean(a),6) if a else ''
        summary.append(dict(family=tex,method=method,n=len(t),
            resized=sum(r['resized'] for r in t),scheduled=sum(r['scheduled'] for r in t),
            complete=sum(r['complete'] for r in t),
            strict=sum(r['complete'] and not any(int(r[k]) for k in ('hard','independent','craft')) for r in t),
            hard_pass=sum(not(int(r['hard']) or int(r['independent'])) for r in t),
            joint=sum(not any(int(r[k]) for k in ('hard','independent','craft')) for r in t),
            craft=sum(int(r['craft']) for r in t),event=avg('recall'),dense=avg('dense_recall'),
            extra=avg('extra'),changed=avg('changed'),seconds=avg('seconds'),same=sum(r['same'] for r in t)))
with (out/'summary.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=summary[0])
    writer.writeheader()
    writer.writerows(summary)

with (out/'verified.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
