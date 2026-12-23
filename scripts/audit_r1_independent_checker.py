"""Frozen independent H1-H8 audit. No imports from generator rules or CSP model."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; RUN=ROOT/'outputs/runs/baseline_comparison_internal'
D=json.loads((ROOT/'generator_one/data/instruction_info.json').read_text(encoding='utf8')); INS=D['instructions']; SEM=D['semantic_layer']; N=len(INS); VALID=set(range(N))
def prop(a,k,default=False): return bool(SEM.get(INS[a].get('semantic',''),{}).get(k,default))
def sem(a): return INS[a].get('semantic','')
def audit(g):
 v=[]; rows,cols=g.shape; tuck={i for i in VALID if sem(i)=='TUCK'}; xfer={i for i in VALID if sem(i)=='TRANSFER'}; drop={i for i in VALID if sem(i)=='DROP'}; bed={i for i in VALID if INS[i].get('from_bed')}
 for i in range(rows):
  targets={}; beds=set()
  for j in range(cols):
   a=int(g[i,j])
   if a not in VALID: v.append(('H1',i,j)); continue
   if prop(a,'requires_support_below') and i<rows-1 and not prop(int(g[i+1,j]),'supports_above'): v.append(('H2',i,j))
   if a in xfer:
    off=int(INS[a].get('offset',0)); t=j+off
    if abs(off)>int(SEM['TRANSFER'].get('max_offset',2)): v.append(('H3',i,j))
    if not (0<=t<cols): v.append(('H4',i,j))
    elif t in targets: v.append(('H5',i,j))
    else: targets[t]=j
    if a in bed: beds.add(INS[a].get('from_bed'))
   if a in tuck and (i==0 or int(g[i-1,j]) not in tuck):
    k=i+1
    while k<rows and int(g[k,j]) in tuck: k+=1
    if k-i > int(SEM['TUCK'].get('max_vertical_stack',3)): v.append(('H6',i,j))
   if a in drop and any(prop(int(g[u,j]),'supports_above') for u in range(i)): v.append(('H7',i,j))
  if len(beds)>1: v.append(('H8',i,0))
 return v
def load(case,method): return np.asarray(Image.open(RUN/case/method/'output.bmp')).astype(int)
def main():
 methods=['plan_grid','plan_grid_repair','plan_grid_csp','independent_greedy']; out=[]
 for n in range(1,11):
  case=f'test_{n:02d}'
  for m in methods:
   v=audit(load(case,m)); out.append({'test_id':case,'method':m,'violations':len(v),'by_rule':{r:sum(x[0]==r for x in v) for r in ['H1','H2','H3','H4','H5','H6','H7','H8']}})
 summary={}
 for m in methods:
  rs=[x for x in out if x['method']==m]; summary[m]={'n':10,'zero_hard':sum(x['violations']==0 for x in rs),'mean_hard':float(np.mean([x['violations'] for x in rs])),'total_hard':sum(x['violations'] for x in rs)}
 result={'checker':'independent_frozen_h1_h8','checker_source':'generator_one/data/instruction_info.json','rows':out,'summary':summary}
 p=RUN/'r1_independent_checker_audit.json'; p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
