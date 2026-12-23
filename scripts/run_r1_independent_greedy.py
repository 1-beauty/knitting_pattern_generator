"""Independent greedy projection baseline for R1.
Uses only frozen instruction_info.json and local checks. It does not import project rules,
constraint_model, or repair operators.
"""
import json, time
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; RUN=ROOT/'outputs/runs/baseline_comparison_internal'
INFO=json.loads((ROOT/'generator_one/data/instruction_info.json').read_text(encoding='utf-8'))
INS=INFO['instructions']; SEM=INFO['semantic_layer']; ABBR={x['abbr']:i for i,x in enumerate(INS)}
F=ABBR['f_knit']; B=ABBR['b_knit']; MISS=ABBR['miss']

def project(grid):
    out=grid.copy(); edits=0; violations=0; rows,cols=out.shape
    for i in range(rows):
      targets=set(); beds=set()
      for j in range(cols):
        a=int(out[i,j]); item=INS[a] if 0<=a<len(INS) else {}
        sem=item.get('semantic',''); bad=False
        if not item: bad=True
        off=int(item.get('offset',0));
        if sem=='TRANSFER':
          if abs(off)>int(SEM.get('TRANSFER',{}).get('max_offset',2)) or not (0<=j+off<cols) or j+off in targets: bad=True
          if item.get('from_bed'): beds.add(item['from_bed'])
          targets.add(j+off)
        if len(beds)>1: bad=True
        if sem=='TUCK':
          limit=3; k=i-1
          run=1
          while k>=0 and int(out[k,j]) in [x for x in range(len(INS)) if INS[x].get('semantic')=='TUCK']:
            run+=1; k-=1
          if run>limit: bad=True
        if bad:
          violations+=1
          if out[i,j]!=F: out[i,j]=F; edits+=1
    return out,violations,edits

def main():
 rows=[]
 for n in range(1,11):
  case=f'test_{n:02d}'; target=np.asarray(Image.open(RUN/case/'plan_grid'/'output.bmp')).astype(int)
  t=time.perf_counter(); out,v,e=project(target); dt=time.perf_counter()-t
  rows.append({'test_id':case,'method':'independent_greedy','method_name':'Independent Greedy Projection',
    'hard_violations':v,'craft_violations':None,'execution_time':dt,'cell_churn':e,
    'cell_churn_fraction':e/target.size,'repair_passes':1 if e else 0,
    'human_edit_count':None,'human_edit_count_status':'not_measured_no_human_edit_protocol'})
  od=RUN/case/'independent_greedy'; od.mkdir(exist_ok=True); Image.fromarray(out.astype('uint8')).save(od/'output.bmp')
 out={'protocol':'A','independence':'standalone frozen instruction_info checks; no project checker/model/repair imports','rows':rows,
      'summary':{'n':len(rows),'zero_hard':sum(x['hard_violations']==0 for x in rows),
      'mean_hard':float(np.mean([x['hard_violations'] for x in rows])),
      'mean_runtime_s':float(np.mean([x['execution_time'] for x in rows])),
      'mean_cell_churn':float(np.mean([x['cell_churn'] for x in rows]))}}
 (RUN/'r1_independent_greedy.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(out['summary'],ensure_ascii=False,indent=2))
if __name__=='__main__': main()
