"""Proxy intent-retention metrics for the 120-case repair benchmark.
The initial stress grid is the reference for this proxy. This is not a substitute
for independently authored clean intent annotations.
"""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; suite=ROOT/'outputs/runs/baseline_comparison_internal/r1_stress_suite_120'; bench=json.loads((suite/'repair_benchmark.json').read_text(encoding='utf8'))
methods=bench['methods']; rows=[]
def family(a):
    # action index families from the frozen instruction table
    try:
        d=json.loads((ROOT/'generator_one/data/instruction_info.json').read_text(encoding='utf8'))['instructions'][int(a)]
        return d.get('semantic','OTHER')
    except Exception:return 'OTHER'
def load(case, suffix): return np.load(suite/f'{case}_{suffix}.npy')
def metrics(ref,out):
    occ_ref=ref!=0; occ_out=out!=0
    inter=np.logical_and(occ_ref,occ_out).sum(); union=np.logical_or(occ_ref,occ_out).sum()
    iou=float(inter/union) if union else 1.0
    active=occ_ref
    fam_ref=np.array([family(x) for x in ref.ravel()]).reshape(ref.shape)
    fam_out=np.array([family(x) for x in out.ravel()]).reshape(out.shape)
    fam_recall=float(np.mean(fam_ref[active]==fam_out[active])) if active.any() else 1.0
    changed=np.count_nonzero(ref!=out)
    destructive=np.count_nonzero(np.logical_and(active,ref!=out))
    return {'occupancy_iou':iou,'action_family_recall':fam_recall,'texture_retention':1.0-destructive/max(int(active.sum()),1),'cell_churn':int(changed),'intent_damaging_edits':int(destructive)}
for r in bench['rows']:
    if r['method']=='plan_grid': suffix='target'
    elif r['method']=='plan_grid_csp': suffix='csp'
    else: continue
    ref=load(r['case_id'],'target'); out=load(r['case_id'],suffix); m=metrics(ref,out)
    rows.append({**r,**m,'metric_status':'proxy_reference_initial_stress_grid'})
summary={}
for method in ('plan_grid','plan_grid_csp'):
    rs=[x for x in rows if x['method']==method]
    summary[method]={k:float(np.mean([x[k] for x in rs])) for k in ('occupancy_iou','action_family_recall','texture_retention','cell_churn','intent_damaging_edits')}
out={'benchmark':'R1 proxy intent retention','warning':'Initial stress grids are defective references. Formal paper claims require independently authored clean intent annotations.','rows':rows,'summary':summary}
(suite/'proxy_intent_metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps(summary,ensure_ascii=False,indent=2))

