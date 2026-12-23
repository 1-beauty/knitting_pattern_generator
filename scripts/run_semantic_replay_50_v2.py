from __future__ import annotations
import json, os, sys, copy, csv, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / 'generator_one'
sys.path.insert(0, str(GEN))
from pipeline import KnittingPipeline, PipelineConfig

BASE = ROOT / 'outputs' / 'runs' / 'ablation'
OUT = ROOT / 'outputs' / 'runs' / 'semantic_replay_50_v2'
PLANS = OUT / 'plans'
OUT.mkdir(parents=True, exist_ok=True); PLANS.mkdir(parents=True, exist_ok=True)

sources=[]
for i in range(1,9):
    p=BASE/f'abl_{i:02d}_full'/'color_map'/f'abl_{i:02d}_pattern_plan.json'
    if p.exists(): sources.append(p)
if len(sources)!=8: raise RuntimeError(f'expected 8 source plans, got {len(sources)}')

methods={
 'full_event': PipelineConfig(enable_refinement=True,enable_aesthetic=True,auto_fix_physical=True,enable_llm_repair=False,enforce_final_contract=True,recover_final_wave_pairs=True,compile_mode='event'),
 'event_no_layer_clip': PipelineConfig(enable_refinement=True,enable_aesthetic=True,auto_fix_physical=True,enable_llm_repair=False,enforce_final_contract=True,recover_final_wave_pairs=True,no_layer_clip=True,compile_mode='event'),
 'event_no_wave_guard': PipelineConfig(enable_refinement=True,enable_aesthetic=True,auto_fix_physical=True,enable_llm_repair=False,enforce_final_contract=True,recover_final_wave_pairs=True,no_wave_pair_guard=True,compile_mode='event'),
 'event_raw': PipelineConfig(enable_refinement=True,enable_aesthetic=True,auto_fix_physical=False,enable_llm_repair=False,enforce_final_contract=False,recover_final_wave_pairs=False,compile_mode='event'),
 'plan_grid': PipelineConfig(enable_refinement=False,enable_aesthetic=False,auto_fix_physical=False,enable_llm_repair=False,enforce_final_contract=False,recover_final_wave_pairs=False,compile_mode='dense'),
 'plan_grid_repair': PipelineConfig(enable_refinement=True,enable_aesthetic=True,auto_fix_physical=True,enable_llm_repair=False,enforce_final_contract=False,recover_final_wave_pairs=False,compile_mode='dense'),
}

# Each prompt is a natural-language description attached to a frozen, reproducible plan.
shapes=['圆形','菱形','六边形','三角形','波浪形']
textures=['波浪吊目','蜂巢纹','蕾丝纹','麻花纹','罗纹']

def make_variant(src, idx):
    d=copy.deepcopy(src)
    shift_r=((idx*3)%7)-3; shift_c=((idx*5)%7)-3
    scale=0.82+0.06*(idx%6)
    for m in d.get('motifs',[]):
        reg=m.get('region') or {}
        if 'center' in reg:
            cr,cc=reg['center']; reg['center']=[max(8,min(31,int(round(cr+shift_r)))),max(8,min(31,int(round(cc+shift_c))))]
        if 'size' in reg and m.get('motif_type') not in {'frame'}:
            reg['size']=max(5,min(18,int(round(reg['size']*scale))))
        if m.get('motif_type')=='frame' and 'size' in reg:
            reg['size']=max(14,min(18,int(round(reg['size']*scale))))
            reg['thickness']=max(2,min(4,int(reg.get('thickness',2))))
        params=m.get('params') or {}
        if 'period_x' in params: params['period_x']=3+(idx%4)
        if 'period_y' in params: params['period_y']=3+((idx+1)%4)
        m['params']=params
        m['motif_id']=f"{m.get('motif_id','motif')}_v{idx:02d}"
    d.setdefault('history',[]).append({'input': f'参数化语义回放案例 {idx:02d}', 'source':'frozen_template_replay'})
    return d

manifest=[]; rows=[]
for idx in range(1,51):
    src=sources[(idx-1)%len(sources)]
    d=json.load(src.open(encoding='utf-8'))
    d=make_variant(d,idx)
    plan_path=PLANS/f'case_{idx:02d}.json'; plan_path.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    prompt=f"设计一个{shapes[(idx-1)%5]}主体，采用{textures[(idx-1)%5]}，保留清晰边框与中心层次，背景使用平针。"
    manifest.append({'case_id':f'case_{idx:02d}','prompt':prompt,'source_template':src.stem,'plan_path':str(plan_path.relative_to(ROOT)),'status':'frozen_template_replay'})
    for name,cfg in methods.items():
        cdir=OUT/name/f'case_{idx:02d}'
        cm=cdir/'color_map'; inter=cm/'intermediate'; inter.mkdir(parents=True,exist_ok=True)
        cfg2=copy.deepcopy(cfg); cfg2.fixed_plan_path=str(plan_path); cfg2.save_intermediate=False
        pipe=KnittingPipeline(llm_client=None,config=cfg2)
        res=pipe.generate(prompt)
        np.save(inter/f'case_{idx:02d}_action.npy',res.action_grid_40x40)
        (cm/f'case_{idx:02d}_pattern_plan.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
        (cm/f'case_{idx:02d}_stats.json').write_text(json.dumps(res.statistics,ensure_ascii=False,indent=2),encoding='utf-8')
        v=res.statistics.get('violations',{}) or {}
        dist=res.statistics.get('distribution',{}) or {}
        rows.append({'case_id':f'case_{idx:02d}','method':name,'hard_before':v.get('hard_before',0),'craft_before':v.get('craft_before',0),'hard_after':v.get('hard_after',0),'craft_after':v.get('craft_after',0),'special_cells':sum(int(dist.get(k,0)) for k in ('f_tuck','f_split','b_tuck','b_split','f_miss','b_miss','f_xfer_l','f_xfer_r','b_xfer_l','b_xfer_r')),'events':res.statistics.get('total_events',0),'time_s':res.execution_time})

(OUT/'manifest.json').write_text(json.dumps({'experiment':'semantic_replay_50_v2','interpretation':'parameterized frozen PatternPlan replay; not online semantic parsing','cases':manifest,'methods':list(methods)},ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'raw_summary.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
summary={}
for name in methods:
    rs=[r for r in rows if r['method']==name]
    summary[name]={'n':len(rs),'zero_hard_after':sum(r['hard_after']==0 for r in rs),'zero_craft_after':sum(r['craft_after']==0 for r in rs),'mean_hard_after':float(np.mean([r['hard_after'] for r in rs])),'mean_craft_after':float(np.mean([r['craft_after'] for r in rs])),'mean_special_cells':float(np.mean([r['special_cells'] for r in rs])),'mean_events':float(np.mean([r['events'] for r in rs])),'mean_time_s':float(np.mean([r['time_s'] for r in rs]))}
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
