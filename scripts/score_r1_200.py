"""Archive with --pack after generation. Default: rescore the saved archive."""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path
from statistics import mean
import numpy as np
from audit_r1_independent_checker import audit

root = Path(__file__).resolve().parents[1]
out = root / 'outputs/runs/r1_200'
archive = out / 'records.zip'
ids = [f'case{i:03}' for i in range(1,201)]
if '--pack' in sys.argv:
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for cid in ids:
            for file in (f'plans/{cid}.json', f'{cid}.json', f'{cid}.npz'):
                z.write(out/file, file)

rows = []
unique = {}
inputs = set()
with zipfile.ZipFile(archive) as z:
    for cid in ids:
        plan = z.read(f'plans/{cid}.json')
        inputs.add(plan)
        _, main, bg = json.loads(plan)['motifs']
        record = json.loads(z.read(cid+'.json'))
        events = [e for e in record['events'] if e[3]=='main']
        with np.load(io.BytesIO(z.read(cid+'.npz'))) as grids:
            assert len(grids.files)==7 and set(grids.files)==set(record['stats'])
            for method,stats in record['stats'].items():
                g = grids[method]
                assert g.shape==(40,40) and len(audit(g))==stats['independent']
                unique.setdefault(method,set()).add(g.tobytes())
                hits = sum(int(g[r,c]==a) for r,c,a,_ in events)
                rows.append(dict(case=cid,shape=main['motif_type'],texture=main['effect'],
                    background=bg['effect'],method=method,planned=len(events),matched=hits,
                    recall=hits/len(events) if events else None,
                    changed_vs_event=int(np.count_nonzero(g!=grids['event'])),
                    solver=stats.get('status',''), **{k:v for k,v in stats.items() if k!='status'}))
assert len(inputs)==200 and len(rows)==1400

def save(name, data):
    with (out/name).open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)

save('cases.csv', rows)
summary = []
for texture in ['all'] + sorted(set(r['texture'] for r in rows)):
    for method in unique:
        group = [r for r in rows if r['method']==method and texture in ('all', r['texture'])]
        recalls = [r['recall'] for r in group if r['planned']]
        summary.append(dict(texture=texture,method=method,n=len(group),
            independent_pass=sum(not r['independent'] for r in group),
            hard_pass=sum(not r['hard'] for r in group),
            joint_pass=sum(not(r['hard'] or r['craft']) for r in group),
            n_recall=len(recalls), recall=round(mean(recalls),5) if recalls else None,
            same_as_event=sum(not r['changed_vs_event'] for r in group),
            distinct_grids=len(unique[method]) if texture=='all' else '',
            seconds=round(mean(r['seconds'] for r in group),4)))
save('summary.csv',summary)
