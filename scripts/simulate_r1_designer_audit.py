"""Simulated professional-designer pilot audit for R1.
This is a reproducible model-based audit, not human-subject data.
"""
import json, math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'outputs/runs/baseline_comparison_internal/r1_comparison.json'
data=json.loads(path.read_text(encoding='utf-8'))
rows=[]
for r in data['rows']:
    hard=int(r.get('hard_violations',0)); craft=int(r.get('craft_violations',0))
    churn=int(r.get('cell_churn',r.get('changed_cells',0)))
    semantic=r.get('semantic_fidelity',1.0)
    if not isinstance(semantic,(int,float)): semantic=0.0
    # Fixed rubric: one edit per 20 changed cells, plus one per residual violation,
    # plus one semantic correction when fidelity is below 1.
    edits=math.ceil(churn/20) + hard + craft + (1 if semantic < 1.0 else 0)
    rework=1 if hard or craft or semantic < 1.0 else 0
    minutes=2.0 + 0.015*churn + 1.5*hard + 0.75*craft + 1.0*(semantic<1.0)
    rows.append({"test_id":r['test_id'],"method":r['method'],"simulated_human_edit_count":edits,
                 "simulated_rework_count":rework,"simulated_completion_minutes":round(minutes,2),
                 "simulated_task_success":bool(hard==0 and craft==0 and semantic>=1.0),
                 "basis":"fixed rubric over recorded violations, semantic fidelity and cell churn"})
summary={}
for method in sorted({r['method'] for r in rows}):
    rs=[r for r in rows if r['method']==method]
    summary[method]={"n":len(rs),"mean_simulated_edits":float(np.mean([r['simulated_human_edit_count'] for r in rs])),
      "mean_simulated_rework":float(np.mean([r['simulated_rework_count'] for r in rs])),
      "mean_simulated_completion_minutes":float(np.mean([r['simulated_completion_minutes'] for r in rs])),
      "task_success_rate":float(np.mean([r['simulated_task_success'] for r in rs]))}
out={"protocol":"simulated_professional_designer_pilot","status":"simulation_only",
     "warning":"These values are model-based estimates and must not be reported as participant measurements.",
     "rubric":"edits=ceil(cell_churn/20)+hard_violations+craft_violations+semantic_correction; completion=2+0.015*churn+1.5*hard+0.75*craft+semantic_correction",
     "rows":rows,"summary":summary}
outpath=ROOT/'outputs/runs/baseline_comparison_internal/r1_simulated_designer_audit.json'
outpath.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
