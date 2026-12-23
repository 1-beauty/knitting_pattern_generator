import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; RUN=ROOT/'outputs/runs/baseline_comparison_internal'
CASES=[f'test_{i:02d}' for i in range(1,11)]
def grid(p): return np.asarray(Image.open(p)).astype(int)
def main():
 b=json.loads((RUN/'baseline_comparison.json').read_text(encoding='utf8'))
 c={r['test_id']:r for r in json.loads((RUN/'plangrid_csp.json').read_text(encoding='utf8'))}
 g={r['test_id']:r for r in json.loads((RUN/'r1_independent_greedy.json').read_text(encoding='utf8'))['rows']}
 rows=[]
 for case in CASES:
  target=grid(RUN/case/'plan_grid'/'output.bmp')
  for method in ('plan_grid','plan_grid_repair'):
   r=next(x for x in b if x['test_id']==case and x['method']==method); out=grid(RUN/case/method/'output.bmp'); churn=int(np.count_nonzero(out!=target))
   rows.append({**r,'cell_churn':churn,'cell_churn_fraction':churn/target.size,'human_edit_count':None,'human_edit_count_status':'not_measured_no_human_edit_protocol'})
  r=c[case]; rows.append({**r,'method':'plan_grid_csp','method_name':'Plan-Grid+CSP','cell_churn':r['changed_cells']})
  rows.append({**g[case],'prompt':next(x['prompt'] for x in b if x['test_id']==case),'success':True})
 summary={}
 for method in ('plan_grid','plan_grid_repair','plan_grid_csp','independent_greedy'):
  rs=[r for r in rows if r['method']==method]
  summary[method]={'n':len(rs),'zero_hard':sum(r['hard_violations']==0 for r in rs),'mean_hard':float(np.mean([r['hard_violations'] for r in rs])),'mean_runtime_s':float(np.mean([r['execution_time'] for r in rs])),'mean_cell_churn':float(np.mean([r['cell_churn'] for r in rs])),'mean_cell_churn_fraction':float(np.mean([r['cell_churn_fraction'] for r in rs]))}
 out={'protocol':'A','same_target':True,'independent_baseline':'independent_greedy','rows':rows,'summary':summary,'human_edit_count':'not measured'}
 (RUN/'r1_comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8'); print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
