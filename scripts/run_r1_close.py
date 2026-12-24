"""Paired local projections on frozen v4 outputs. Run from repository root."""
import csv, io, json, sys, time, zipfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from ortools.sat.python import cp_model
from scipy.ndimage import label
from audit_r1_independent_checker import audit
sys.path.insert(0, 'generator_one')
sys.path.insert(0, 'outputs/runs/r1_close/frozen')
from core import actions
from rules import check_physical, check_craft_actions
from generation.final_contract_guard import OutputDomains, bridge_outline_gaps

OUT = Path('outputs/runs/r1_close')
F, B = actions.idx('f_knit'), actions.idx('b_knit')


def project(g, d, locked):
    """Minimum flips on the same outline gaps. Exclude alternating loop windows."""
    bad = {v.col for v in check_craft_actions(g) if v.rule == 'C1'}
    if not bad:
        return g.copy(), 'identity'
    model = cp_model.CpModel()
    variables = {}
    transitions = np.isin(g, list(actions.split_ids() | actions.transfer_ids()))
    loops = actions.loop_ids()
    for j in sorted(bad):
        for i in range(2, len(g)-2):
            if (not locked[i,j] and not d.protected[i,j] and d.protected[i-1,j]
                    and d.protected[i+1,j] and g[i,j] == d.base[i,j]
                    and g[i-1,j] == g[i+1,j] and {g[i-1,j], g[i,j]} == {F,B}):
                variables[i,j] = model.new_bool_var(f'x{i}_{j}')
        for start in range(len(g)-3):
            if transitions[max(0,start-1):start+5,max(0,j-2):j+3].any():
                continue
            if any(a not in loops for a in g[start:start+4,j]):
                continue
            for parity in (0,1):
                clause = []
                for i in range(start,start+4):
                    flip = variables.get((i,j))
                    equal = actions.bed(int(g[i,j])) == actions.bed((F,B)[(i+parity)%2])
                    if flip is None:
                        if not equal:
                            break
                    else:
                        clause.append(flip if equal else ~flip)
                else:
                    model.add_bool_or(clause)
    model.minimize(sum(variables.values()))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    if status != cp_model.OPTIMAL:
        raise RuntimeError(solver.status_name(status))
    t = g.copy()
    for pos, var in variables.items():
        if solver.value(var):
            t[pos] = B if g[pos] == F else F
    return t, 'optimal'


def run():
    rows, results = [], {}
    with np.load(OUT/'domains.npz') as masks, zipfile.ZipFile(OUT.parent/'r1_v5/records.zip') as z:
        for i in range(1,201):
            cid = f'hold{i:03}'
            base, protect, locked, owner = masks[cid]
            protected = protect.astype(bool)
            with np.load(io.BytesIO(z.read(cid+'.npz'))) as gs:
                g, expected = gs['v4'], gs['v5']
            plan = json.loads(z.read('plans/'+cid+'.json'))
            texture = plan['motifs'][1]['effect']
            events = json.loads(z.read(cid+'.json'))['v4']['events']
            main = [(r,c,a) for r,c,a,m in events if m == 'main']
            reserved = [SimpleNamespace(row=r,col=c) for r,c in np.argwhere(locked)]
            # All special actions are fixed, so owner and pair validity are invariant.
            d = OutputDomains(base,owner,protected,(),(),())
            assert not check_physical(g) and not audit(g)
            assert np.array_equal(g[protected], base[protected])
            methods = ['v5','cp','batch']
            methods = methods[i%3:] + methods[:i%3]
            for method in ['v4'] + methods:
                start = time.perf_counter()
                if method == 'cp':
                    t,status = project(g,d,locked)
                elif method in ('v5','batch'):
                    t,_ = bridge_outline_gaps(g,d,reserved,batch=method=='batch')
                    status = 'replayed'
                else:
                    t,status = g,'input'
                ms = (time.perf_counter()-start)*1000 if method!='v4' else ''
                if method in ('v5','batch'):
                    assert np.array_equal(t,expected)
                changed = t!=g
                assert not (changed & (protected | locked.astype(bool))).any()
                assert np.isin(t[changed],[F,B]).all() and np.isin(g[changed],[F,B]).all()
                hard, independent, craft = check_physical(t), audit(t), check_craft_actions(t)
                results[cid+method] = t
                rows.append(dict(case=cid,texture=texture,method=method,status=status,
                    ms=ms,hard=len(hard),independent=len(independent),craft=len(craft),
                    edits=int(changed.sum()),columns=int(changed.any(axis=0).sum()),
                    matched=sum(int(t[r,c]==a) for r,c,a in main),planned=len(main),
                    back_iou=np.sum((g==B)&(t==B))/np.sum((g==B)|(t==B)),
                    component_loss=label(g==B)[1]-label(t==B)[1],
                    same_v5=int(np.array_equal(t,expected))))
    with (OUT/'controlled.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(OUT/'grids.npz',**results)


if __name__ == '__main__':
    run()
