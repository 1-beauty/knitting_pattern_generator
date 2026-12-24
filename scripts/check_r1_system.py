"""Sensitivity check: give Scope+Group access to the same outline bridge."""
from run_r1_system import *
from generation.final_contract_guard import bridge_outline_gaps, OutputDomains
from types import SimpleNamespace
rows = []
outputs = {}
with zipfile.ZipFile(DEST/'grids.zip') as z, np.load(DEST.parent/'r1_close/domains.npz') as masks:
    for i in range(1,201):
        cid = f'hold{i:03}'
        with np.load(io.BytesIO(z.read(cid+'.npz'))) as gs:
            g = gs['CSP-Scope+Group']
        base,protect,locked,owner = masks[cid]
        d = OutputDomains(base,owner,protect.astype(bool),(),(),())
        reserved = [SimpleNamespace(row=r,col=c) for r,c in np.argwhere(locked)]
        t,_ = bridge_outline_gaps(g,d,reserved)
        assert np.isin(t[g!=t],[0,1]).all() and np.isin(g[g!=t],[0,1]).all()
        assert not np.any((g!=t)&((protect+locked)>0))
        assert not check_physical(t) and not audit(t)
        outputs[cid] = t
        rows.append(dict(case=cid,craft=len(check_craft_actions(t)),changed=int((g!=t).sum())))
np.savez_compressed(DEST/'sensitivity.npz',**outputs)
with (DEST/'sensitivity.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
print(sum(not r['craft'] for r in rows),sum(r['craft'] for r in rows))
