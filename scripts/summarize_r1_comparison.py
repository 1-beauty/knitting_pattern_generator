"""Build the reproducible R1 comparison from the archived protocol-A grids."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "outputs" / "runs" / "baseline_comparison_internal"
CASES = [f"test_{i:02d}" for i in range(1, 11)]

def load_grid(path):
    return np.asarray(Image.open(path)).astype(int)

def main():
    baseline = json.loads((RUN / "baseline_comparison.json").read_text(encoding="utf-8"))
    csp = {r["test_id"]: r for r in json.loads((RUN / "plangrid_csp.json").read_text(encoding="utf-8"))}
    rows = []
    for case in CASES:
        target = load_grid(RUN / case / "plan_grid" / "output.bmp")
        for method in ("plan_grid", "plan_grid_repair"):
            rec = next(r for r in baseline if r["test_id"] == case and r["method"] == method)
            out = load_grid(RUN / case / method / "output.bmp")
            rows.append({**rec, "cell_churn": int(np.count_nonzero(out != target)),
                         "cell_churn_fraction": float(np.count_nonzero(out != target) / target.size),
                         "repair_passes": None, "human_edit_count": None,
                         "human_edit_count_status": "not_measured_no_human_edit_protocol"})
        rec = csp[case]
        rows.append({**rec, "method": "plan_grid_csp", "method_name": "Plan-Grid+CSP",
                     "cell_churn": rec["changed_cells"],
                     "cell_churn_fraction": rec["cell_churn_fraction"],
                     "repair_passes": rec["repair_passes"]})
    summary = {}
    for method in ("plan_grid", "plan_grid_repair", "plan_grid_csp"):
        rs = [r for r in rows if r["method"] == method]
        summary[method] = {"n": len(rs), "zero_hard": sum(r["hard_violations"] == 0 for r in rs),
                           "mean_hard": float(np.mean([r["hard_violations"] for r in rs])),
                           "mean_runtime_s": float(np.mean([r["execution_time"] for r in rs])),
                           "mean_cell_churn": float(np.mean([r["cell_churn"] for r in rs])),
                           "mean_cell_churn_fraction": float(np.mean([r["cell_churn_fraction"] for r in rs])),
                           "mean_craft_violations": float(np.mean([r["craft_violations"] for r in rs]))}
    (RUN / "r1_comparison.json").write_text(json.dumps({"protocol": "A", "same_target": True,
        "target_method": "plan_grid", "rows": rows, "summary": summary,
        "human_edit_count": "not measured"}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
