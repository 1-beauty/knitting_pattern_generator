"""Deterministic R1 stress suite for hard-constraint robustness."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0,str((Path(__file__).resolve().parents[1]/'generator_one')))
from core import actions
from run_plangrid_csp import solve_projection
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/runs/baseline_comparison_internal/r1_stress_suite'; OUT.mkdir(parents=True,exist_ok=True)
F=actions.idx('f_knit'); B=actions.idx('b_knit'); T=actions.idx('f_tuck'); T2=actions.idx('b_tuck'); S=actions.idx('f_split'); XL=actions.idx('xfer_l1'); XR=actions.idx('xfer_r1'); XFB=actions.idx('xfer_f_b'); XBF=actions.idx('xfer_b_f'); DROP=actions.idx('carrier'); MISS=actions.idx('miss')
def base(): return np.full((40,40),F,dtype=int)
def cases():
 out=[]
 for k in range(4):
  g=base();
  for i in range(4+k): g[5+i,10]=T
  out.append((f'tuck_stack_{k+1}','tuck_stack',g))
 for k in range(4):
  g=base(); g[10,1]=XL; g[10,39]=XR; g[11,20]=XFB if k%2==0 else XBF; out.append((f'boundary_transfer_{k+1}','boundary_transfer',g))
 for k in range(4):
  g=base(); g[12,18]=XL; g[12,20]=XR; g[13,19]=XFB; out.append((f'transfer_collision_{k+1}','transfer_collision',g))
 for k in range(4):
  g=base(); g[20,15]=DROP; g[10:20,15]=F; g[19,15]=S; out.append((f'drop_support_{k+1}','drop_support',g))
 for k in range(4):
  g=base();
  for j in range(8,32,2): g[8,j]=T; g[9,j]=S
  g[10,20]=XL; g[10,21]=XR; out.append((f'nested_split_tuck_{k+1}','nested_split_tuck',g))
 for k in range(4):
  g=base();
  for j in range(5,35,3): g[6,j]=T; g[7,j]=T2; g[8,j]=T
  g[9,1]=XL; g[9,38]=XR; g[10,20]=XFB; g[11,20]=XBF; out.append((f'multi_defect_{k+1}','multi_defect',g))
 return out
def checker(g):
 # independent minimal H1-H8 audit via saved standalone checker
 from audit_r1_independent_checker import audit
 return len(audit(g))
def main():
 rows=[]
 for cid,cls,target in cases():
  for method in ('target','csp','greedy'):
   t=time.perf_counter()
   if method=='target': out=target.copy()
   elif method=='csp': out,_=solve_projection(target,time_limit=20)
   else:
    out=target.copy()
    # independent local conservative repair
    for i in range(40):
     for j in range(40):
      if checker(out)==0: break
      a=int(out[i,j]); sem=actions.semantic(a) if 0<=a<actions.NUM_ACTIONS else ''
      if sem in ('TRANSFER','TUCK','DROP'): out[i,j]=F
     if checker(out)==0: break
   rows.append({'case_id':cid,'defect_class':cls,'method':method,'hard_violations':checker(out),'cell_churn':int(np.count_nonzero(out!=target)),'runtime_s':time.perf_counter()-t})
 summary={}
 for m in ('target','csp','greedy'):
  rs=[r for r in rows if r['method']==m]; summary[m]={'n':len(rs),'zero_hard':sum(r['hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['hard_violations'] for r in rs])),'mean_churn':float(np.mean([r['cell_churn'] for r in rs])),'mean_runtime_s':float(np.mean([r['runtime_s'] for r in rs]))}
 byclass={}
 for cls in sorted({r['defect_class'] for r in rows}):
  byclass[cls]={}
  for m in ('target','csp','greedy'):
   rs=[r for r in rows if r['defect_class']==cls and r['method']==m]; byclass[cls][m]={'n':len(rs),'zero_hard':sum(r['hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['hard_violations'] for r in rs]))}
 result={'suite':'R1 deterministic stress suite','seed':0,'generation':'fixed handcrafted defect families, 24 cases','rows':rows,'summary':summary,'by_defect_class':byclass}
 (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps({'summary':summary,'by_class':byclass},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
