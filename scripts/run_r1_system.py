"""Single system configuration vs alternative compilers on archived plans."""
import csv, io, json, zipfile, time, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import numpy as np
from run_r1_200 import OUT, KnittingPipeline, PipelineConfig, check_physical, check_craft_actions, audit, actions
from semantic_constraints import build_semantic_contract, solve_semantic_projection

DEST = OUT.parent/'r1_system'
SOURCE = OUT.parent/'r1_v5/records.zip'
METHODS = ['Plan-Grid','Plan-Grid+Repair','CSP-Hard','CSP-Scope','CSP-Scope+Group','KnitForge']


def run(i):
    cid = f'hold{i:03}'
    grids, times, states = {}, {}, {}
    with zipfile.ZipFile(SOURCE) as z, tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/(cid+'.json')
        path.write_bytes(z.read('plans/'+path.name))
        texture = json.loads(path.read_bytes())['motifs'][1]['effect']
        with np.load(io.BytesIO(z.read(cid+'.npz'))) as saved:
            expected = saved['v5']
        for name in METHODS[i%6:] + METHODS[:i%6]:
            start = time.perf_counter()
            cfg = PipelineConfig(fixed_plan_path=str(path),enable_llm_repair=False,
                compile_mode='event' if name=='KnitForge' else 'dense',bridge_outline=name=='KnitForge')
            pipe = KnittingPipeline(None,config=cfg)
            if name.startswith('CSP') or name=='Plan-Grid':
                _,spec = pipe._step1_design(cid)
                plan = pipe._step2_realization(spec)
                contract = build_semantic_contract(plan)
                g = contract.dense_target.copy()
                if name.startswith('CSP'):
                    g,meta = solve_semantic_projection(g,contract,scope=name!='CSP-Hard',
                        groups=name=='CSP-Scope+Group',workers=1,time_limit=10,seed=42)
                    states[name] = meta['status']
                    if g is None:
                        raise ValueError((cid,name,meta))
            else:
                result = pipe.generate(cid)
                plan = result.realization_plan
                g = result.action_grid_40x40
                if name=='KnitForge':
                    events = sorted(set((e.row,e.col,actions.idx(e.action_abbr),str(e.region_id)) for e in result.events))
            times[name] = time.perf_counter()-start
            if grids:
                assert reference == asdict(plan), (cid,name)
            else:
                reference = asdict(plan)
            grids[name] = g
        assert np.array_equal(expected,grids['KnitForge'])
        assert events == list(map(tuple,json.loads(z.read(path.name))['v5']['events']))
    rows = []
    target = grids['Plan-Grid']
    main = [(r,c,a) for r,c,a,m in events if m=='main']
    planned = {(r,c) for r,c,a,m in events}
    dense = np.argwhere(~np.isin(target,[0,1]))
    for name in METHODS:
        g = grids[name]
        extra = {(int(r),int(c)) for r,c in np.argwhere(~np.isin(g,[0,1]))} - planned
        hits = sum(int(g[r,c]==a) for r,c,a in main)
        retained = sum(actions.semantic(int(g[r,c]))==actions.semantic(int(target[r,c])) for r,c in dense)
        rows.append(dict(case=cid,texture=texture,method=name,status=states.get(name,'ok'),
            hard=len(check_physical(g)),independent=len(audit(g)),craft=len(check_craft_actions(g)),
            planned=len(main),matched=hits,recall=hits/len(main),extra=len(extra),
            dense_n=len(dense),dense_hits=retained,dense_recall=retained/len(dense) if len(dense) else '',
            changed=int((target!=g).sum()),seconds=times[name]))
    np.savez_compressed(DEST/(cid+'.npz'),**grids)
    return rows


if __name__=='__main__':
    DEST.mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool, (DEST/'cases.csv').open('w',newline='') as f:
        for i,rows in enumerate(pool.map(run,range(1,201))):
            if not i:
                writer = csv.DictWriter(f,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            f.flush()
    with zipfile.ZipFile(DEST/'grids.zip','w',zipfile.ZIP_DEFLATED) as z:
        for i in range(1,201):
            p = DEST/f'hold{i:03}.npz'
            z.write(p,p.name)
