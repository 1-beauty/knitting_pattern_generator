"""Controlled 120-case grid-repair benchmark for R1.
Labels the available repair stack explicitly. It is not a claim about NL generation.
"""
import json,time,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'generator_one'))
from core import actions
from rules.physical_rules import check, auto_fix
from run_plangrid_csp import solve_projection
from audit_r1_independent_checker import audit
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'outputs/runs/baseline_comparison_internal/r1_stress_suite_120'; OUT=SRC/'repair_benchmark.json'
methods=['full_system_available_repair_stack','plan_grid','plan_grid_repair','plan_grid_csp','independent_greedy']
def greedy(g):
 out=g.copy()
 for _ in range(4):
  if not audit(out): break
  for i in range(40):
   for j in range(40):
    a=int(out[i,j]); sem=actions.semantic(a) if 0<=a<actions.NUM_ACTIONS else ''
    if sem in ('TRANSFER','TUCK','DROP'): out[i,j]=actions.idx('f_knit')
 return out
def full_stack(g):
 out=g.copy(); passes=0
 for _ in range(4):
  v=check(out)
  if not v: break
  out=auto_fix(out,v); passes+=1
 return out,passes
def main():
 rows=[]
 for n in range(1,121):
  case=next(SRC.glob(f'*_target.npy')) if False else None
  files=sorted(SRC.glob('*_target.npy')); target=np.load(files[n-1]); cid=files[n-1].stem[:-7]
  for m in methods:
   t=time.perf_counter(); passes=0
   if m=='plan_grid': out=target.copy()
   elif m=='plan_grid_repair': out,p=full_stack(target); passes=1 if p else 0
   elif m=='full_system_available_repair_stack': out,passes=full_stack(target)
   elif m=='plan_grid_csp': out,_=solve_projection(target,time_limit=15); passes=1 if np.any(out!=target) else 0
   else: out=greedy(target); passes=1 if np.any(out!=target) else 0
   dt=time.perf_counter()-t; v=audit(out)
   rows.append({'case_id':cid,'method':m,'independent_hard_violations':len(v),'cell_churn':int(np.count_nonzero(out!=target)),'repair_passes':passes,'runtime_s':dt})
 summary={}
 for m in methods:
  rs=[r for r in rows if r['method']==m]; summary[m]={'n':len(rs),'zero_hard':sum(r['independent_hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['independent_hard_violations'] for r in rs])),'mean_churn':float(np.mean([r['cell_churn'] for r in rs])),'mean_passes':float(np.mean([r['repair_passes'] for r in rs])),'mean_runtime_s':float(np.mean([r['runtime_s'] for r in rs]))}
 result={'protocol':'R1 controlled 120-case grid repair','scope':'repair subtask only','warning':'Full-system label uses available deterministic repair stages and does not represent the natural-language generation pipeline.','methods':methods,'rows':rows,'summary':summary}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
