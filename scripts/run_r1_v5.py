"""Paired outline repair benchmark. Run from root with python scripts/run_r1_v5.py."""
import csv
import io
import json
import zipfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import run_r1_200 as bench
from generation.final_contract_guard import prepare_output_domains, enforce_output_domains

OUT = bench.OUT.parent / 'r1_v5'
NEW = [(16,19,11,5,5), (21,23,13,6,4), (19,16,15,4,6),
       (22,21,16,6,6), (20,19,14,5,5)]


HOLD = [(18,21,12,6,5), (23,18,13,4,4), (20,22,15,5,6),
        (17,20,16,5,4), (19,19,14,6,6)]


def run(path):
    row = dict(case=path.stem, texture=json.loads(path.read_text())['motifs'][1]['effect'])
    grids = {}
    records = {}
    for version in (['v4','v5'] if int(path.stem[-3:]) % 2 else ['v5','v4']):
        cfg = bench.PipelineConfig(fixed_plan_path=str(path), enable_llm_repair=False,
                                   bridge_outline=version == 'v5')
        res = bench.KnittingPipeline(None, config=cfg).generate(path.stem)
        g = grids[version] = res.action_grid_40x40
        events = sorted(set((int(e.row), int(e.col), bench.actions.idx(e.action_abbr), str(e.region_id))
                            for e in res.events))
        main = [(r,c,a) for r,c,a,m in events if m == 'main']
        guard = res.statistics['final_contract_guard']
        records[version] = dict(events=events, guard=guard)
        d = prepare_output_domains(res.realization_plan)
        assert np.array_equal(enforce_output_domains(g,d)[0], g)
        craft = bench.check_craft_actions(g)
        row[version+'_hard'] = len(bench.check_physical(g))
        row[version+'_independent'] = len(bench.audit(g))
        row[version+'_craft'] = len(craft)
        row[version+'_c1'] = sum(v.rule == 'C1' for v in craft)
        row[version+'_planned'] = len(main)
        row[version+'_matched'] = sum(int(g[r,c]==a) for r,c,a in main)
        row[version+'_seconds'] = round(res.execution_time, 6)
    assert records['v4']['events'] == records['v5']['events']
    if path.stem.startswith('case'):
        with zipfile.ZipFile(bench.OUT/'records.zip') as z:
            assert path.read_bytes() == z.read('plans/'+path.name)
            with np.load(io.BytesIO(z.read(path.stem+'.npz'))) as saved:
                assert np.array_equal(saved['event'], grids['v4'])
    changed = grids['v4'] != grids['v5']
    assert not np.any(changed & d.protected)
    assert not any(changed[r,c] for r,c,*_ in events)
    row['changed'] = int(changed.sum())
    assert row['changed'] == len(records['v5']['guard']['outline_bridges'])
    np.savez_compressed(OUT/(path.stem+'.npz'), **grids)
    (OUT/path.name).write_text(json.dumps(records))
    return row


if __name__ == '__main__':
    folder = OUT/'plans'
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    seen = set()
    for prefix, variants in [('case',bench.VARIANTS), ('new', NEW), ('hold', HOLD)]:
        bench.VARIANTS = variants
        for i, plan in enumerate(bench.plans(),1):
            data = json.dumps(plan, sort_keys=True)
            assert data not in seen
            seen.add(data)
            path = folder/f'{prefix}{i:03}.json'
            path.write_text(data)
            paths.append(path)
    assert len(seen) == 600
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(run, paths))
    with (OUT/'paired.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    with zipfile.ZipFile(OUT/'records.zip','w',zipfile.ZIP_DEFLATED) as z:
        for path in paths:
            for item in (path,OUT/path.name,OUT/(path.stem+'.npz')):
                z.write(item,item.relative_to(OUT))
