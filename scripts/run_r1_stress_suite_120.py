"""Generate and evaluate a 120-case deterministic R1 stress suite."""
import json,time,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'generator_one'))
from core import actions
from run_plangrid_csp import solve_projection
from audit_r1_independent_checker import audit
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/runs/baseline_comparison_internal/r1_stress_suite_120'; OUT.mkdir(parents=True,exist_ok=True)
F=actions.idx('f_knit'); B=actions.idx('b_knit'); T=actions.idx('f_tuck'); T2=actions.idx('b_tuck'); S=actions.idx('f_split'); XL=actions.idx('xfer_l1'); XR=actions.idx('xfer_r1'); XFB=actions.idx('xfer_f_b'); XBF=actions.idx('xfer_b_f'); DROP=actions.idx('carrier'); MISS=actions.idx('miss')
def base(): return np.full((40,40),F,dtype=int)
def make(f,k):
 g=base(); p=k%12
 if f=='tuck_stack':
  for i in range(3+p%8): g[3+i,5+(p*3)%30]=T
 elif f=='boundary_transfer': g[4+p%20,0]=XL; g[8+p%20,39]=XR
 elif f=='transfer_collision':
  j=5+p%25; g[10,j]=XR; g[10,j+2]=XL
 elif f=='drop_support':
  j=4+p%30; g[20,j]=DROP; g[10:20,j]=F; g[19,j]=S
 elif f=='split_tuck':
  for j in range(4,36,2): g[5+p%5,j]=T; g[6+p%5,j]=S
 elif f=='bed_conflict': g[12,8+p%10]=XFB; g[12,25+p%10]=XBF
 elif f=='nested_scopes':
  for r in range(5,25,4):
   for j in range(5+r%8,35,5): g[r,j]=T; g[r+1,j]=S
 elif f=='multi_transfer':
  for j in range(2+p%4,38,4): g[15,j]=XL if (j//4)%2 else XR
 elif f=='mixed_defect':
  j=2+p%30; g[6,j]=T; g[7,j]=T; g[12,0]=XL; g[12,39]=XR; g[20,j]=DROP
 elif f=='dense_texture':
  for r in range(4,30,3):
   for j in range(3,38,3): g[r,j]=T if (r+j+p)%2 else S
 return g
families=['tuck_stack','boundary_transfer','transfer_collision','drop_support','split_tuck','bed_conflict','nested_scopes','multi_transfer','mixed_defect','dense_texture']
def main():
 rows=[]
 for f in families:
  for k in range(12):
   cid=f'{f}_{k+1:02d}'; target=make(f,k); np.save(OUT/f'{cid}_target.npy',target)
   for method in ('target','csp'):
    t=time.perf_counter(); out=target if method=='target' else solve_projection(target,time_limit=15)[0]; dt=time.perf_counter()-t
    v=audit(out); churn=int(np.count_nonzero(out!=target)); np.save(OUT/f'{cid}_{method}.npy',out)
    rows.append({'case_id':cid,'defect_class':f,'variant':k+1,'method':method,'hard_violations':len(v),'cell_churn':churn,'runtime_s':dt})
 summary={}
 for m in ('target','csp'):
  rs=[r for r in rows if r['method']==m]; summary[m]={'n':len(rs),'zero_hard':sum(r['hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['hard_violations'] for r in rs])),'total_hard':sum(r['hard_violations'] for r in rs),'mean_cell_churn':float(np.mean([r['cell_churn'] for r in rs])),'mean_runtime_s':float(np.mean([r['runtime_s'] for r in rs]))}
 by={}
 for f in families:
  by[f]={}
  for m in ('target','csp'):
   rs=[r for r in rows if r['defect_class']==f and r['method']==m]; by[f][m]={'n':len(rs),'zero_hard':sum(r['hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['hard_violations'] for r in rs]))}
 result={'suite':'R1 deterministic stress suite 120','case_count':120,'families':families,'generation':'10 fixed defect families x 12 parameterized variants','rows':rows,'summary':summary,'by_defect_class':by}
 (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps({'summary':summary,'by_class':by},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
