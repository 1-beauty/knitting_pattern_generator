"""Single system configuration vs alternative compilers on five new layout families."""
import csv, io, json, zipfile, time, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import numpy as np
from run_r1_200 import OUT, KnittingPipeline, PipelineConfig, check_physical, check_craft_actions, audit, actions
from semantic_constraints import build_semantic_contract, solve_semantic_projection

DEST = OUT.parent/'r1_cross'
from run_r1_200 import plans
METHODS = ['Plan-Grid','Plan-Grid+Repair','CSP-Hard','CSP-Scope','CSP-Scope+Group','KnitForge']



FAMILIES = ['offset','side','stack','trio','nested']


def inputs():
    base = list(plans())
    for shape in range(5):
        for effect in range(4):
            for v in range(2):
                for family in FAMILIES:
                    def motif(j, center, size, parent=None):
                        k = ((shape+j)%5*4+(effect+j)%4)*10+v
                        m = json.loads(json.dumps(base[k]['motifs'][1]))
                        m.update(motif_id=['main','second','third'][j],parent_id=parent)
                        m['region'].update(center=center,size=size)
                        return m
                    if family=='offset':
                        ms = [motif(0,[14,24] if v else [25,15],12+v)]
                    elif family=='side':
                        ms = [motif(0,[20,10],9),motif(1,[20,29],8+v)]
                    elif family=='stack':
                        ms = [base[0]['motifs'][0],motif(0,[12,20],7,'frame'),
                              motif(1,[28,20],7,'frame')]
                    elif family=='trio':
                        ms = [motif(0,[11,20],9),motif(1,[29,10],8),motif(2,[28,29],8)]
                    else:
                        ms = [motif(0,[20,20],17),motif(1,[20,20],6+v,'main')]
                    yield dict(base[0],layout_type='framed' if family=='stack' else 'free',motifs=ms)


def run(i):
    cid = f'cross{i:03}'
    family = FAMILIES[(i-1)%5]
    grids, times, states = {}, {}, {}
    path = DEST/'plans'/(cid+'.json')
    data = json.loads(path.read_bytes())
    texture = next(m['effect'] for m in data['motifs'] if m['motif_id']=='main')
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
    (DEST/(cid+'.json')).write_text(json.dumps(dict(plan=reference,events=events),default=str))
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
        rows.append(dict(case=cid,family=family,texture=texture,method=name,status=states.get(name,'ok'),
            hard=len(check_physical(g)),independent=len(audit(g)),craft=len(check_craft_actions(g)),
            planned=len(main),matched=hits,recall=hits/len(main) if main else '',extra=len(extra),
            dense_n=len(dense),dense_hits=retained,dense_recall=retained/len(dense) if len(dense) else '',
            changed=int((target!=g).sum()),seconds=times[name]))
    np.savez_compressed(DEST/(cid+'.npz'),**grids)
    return rows


if __name__=='__main__':
    (DEST/'plans').mkdir(parents=True,exist_ok=True)
    cases = [json.dumps(d,sort_keys=True) for d in inputs()]
    assert len(set(cases))==len(cases)==200
    for i,d in enumerate(cases,1):
        (DEST/'plans'/f'cross{i:03}.json').write_text(d)
    with ProcessPoolExecutor(8) as pool, (DEST/'cases.csv').open('w',newline='') as f:
        for i,rows in enumerate(pool.map(run,range(1,201))):
            if not i:
                writer = csv.DictWriter(f,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            f.flush()
    with zipfile.ZipFile(DEST/'grids.zip','w',zipfile.ZIP_DEFLATED) as z:
        for i in range(1,201):
            p = DEST/f'cross{i:03}.npz'
            z.write(p.with_suffix('.json'),p.stem+'.json')
            z.write(DEST/'plans'/(p.stem+'.json'),'plans/'+p.stem+'.json')
            z.write(p,p.name)
