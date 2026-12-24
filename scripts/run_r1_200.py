"""Run from repo root. Synthetic fixed-plan compiler comparison."""
import itertools
import json
import logging
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/runs/r1_200'
sys.path.insert(0, str(ROOT / 'generator_one'))
logging.disable(logging.CRITICAL)
from pipeline import PipelineConfig, KnittingPipeline
from core import actions
from rules import check_physical, check_craft_actions
from audit_r1_independent_checker import audit
from run_plangrid_csp import solve_projection

METHODS = dict(event={}, no_clip=dict(no_layer_clip=True),
               no_pair=dict(no_wave_pair_guard=True),
               no_contract=dict(enforce_final_contract=False),
               grid=dict(compile_mode='dense', enable_refinement=False,
                         enable_aesthetic=False, auto_fix_physical=False),
               grid_post=dict(compile_mode='dense'))
VARIANTS = [(20,20,10,4,4),(17,22,12,5,4),(22,17,14,6,5),
            (20,20,16,5,6),(18,18,15,4,5)]


def plans():
    for shape, effect, bg, variant in itertools.product(
            ['circle','diamond','triangle','hexagon','rectangle'],
            ['wave_tuck','honeycomb','lace','cable'], ['plain','lace'], range(5)):
        r,c,size,x,y = VARIANTS[variant]
        params = dict(period_x=x, period_y=y)
        if effect == 'wave_tuck':
            params.update(split_col_offset=1, tuck_col_offset=2)
        if effect == 'cable':
            params.update(cable_period=x, cable_pairs=2)
        motifs = [
            dict(motif_id='frame', motif_type='frame', effect='plain', role='border',
                 region=dict(type='border', center=[20,20], size=18, thickness=2),
                 params=dict(border_thickness=2)),
            dict(motif_id='main', motif_type=shape, effect=effect, role='center',
                 region=dict(shape=shape, center=[r,c], size=size),
                 parent_id='frame', params=params),
            dict(motif_id='ground_bg', motif_type='panel', effect=bg, role='allover',
                 region=dict(type='full'), params=dict(period_x=6,period_y=6))]
        yield dict(schema_version='pattern_plan/v1', canvas=dict(width=40,height=40),
                   layout_type='framed', motifs=motifs, history=[])


def run(path):
    results = {}
    stats = {}
    for method, flags in METHODS.items():
        cfg = PipelineConfig(fixed_plan_path=str(path), enable_llm_repair=False, **flags)
        res = KnittingPipeline(None, config=cfg).generate(path.stem)
        results[method] = res.action_grid_40x40
        stats[method] = dict(seconds=res.execution_time)
        if method == 'event':
            schedule = res.statistics['event_schedule']
            guard = res.statistics['final_contract_guard']
            events = sorted(set((int(e.row),int(e.col),actions.idx(e.action_abbr),str(e.region_id))
                                for e in res.events))
            realized = [(str(z.region_id),str(z.event_pattern)) for z in res.realization_plan.regions]
    start = time.perf_counter()
    if not check_physical(results['grid']) and not audit(results['grid']):
        results['grid_csp'] = results['grid'].copy()
        status = 'identity_valid'
    else:
        results['grid_csp'], meta = solve_projection(results['grid'], time_limit=15)
        status = meta['status']
    stats['grid_csp'] = dict(seconds=stats['grid']['seconds'] + (time.perf_counter()-start),
                             status=status)
    for name,g in results.items():
        stats[name].update(hard=len(check_physical(g)), craft=len(check_craft_actions(g)),
                           independent=len(audit(g)))
    np.savez_compressed(OUT / (path.stem+'.npz'), **results)
    (OUT / (path.stem+'.json')).write_text(json.dumps(dict(
        stats=stats, events=events, realized=realized, schedule=schedule, guard=guard)), encoding='utf8')
    return path.stem


if __name__ == '__main__':
    folder = OUT / 'plans'
    folder.mkdir(parents=True, exist_ok=True)
    inputs = [json.dumps(p, sort_keys=True) for p in plans()]
    assert len(set(inputs)) == len(inputs) == 200
    paths = []
    for i, data in enumerate(inputs,1):
        path = folder / f'case{i:03}.json'
        path.write_text(data, encoding='utf8')
        paths.append(path)
    with ProcessPoolExecutor(8) as pool:
        for cid in pool.map(run, paths):
            print(cid, flush=True)
