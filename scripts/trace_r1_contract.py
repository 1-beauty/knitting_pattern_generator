"""Compare the archived pair with the first domain filter and replay the final pass."""
import csv
import io
import json
import logging
import sys
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/runs/r1_200"
sys.path.insert(0, str(ROOT / "generator_one"))
logging.disable(logging.CRITICAL)
from pipeline import KnittingPipeline, PipelineConfig
from generation.final_contract_guard import prepare_output_domains, enforce_output_domains
from rules import check_craft_actions, check_physical


def inspect_case(cid):
    with zipfile.ZipFile(OUT / "records.zip") as archive:
        data = archive.read(f"plans/{cid}.json")
        record = json.loads(archive.read(cid + ".json"))
        with np.load(io.BytesIO(archive.read(cid + ".npz"))) as grids:
            before, after = grids["no_contract"], grids["event"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "plan.json"
        path.write_bytes(data)
        pipe = KnittingPipeline(None, config=PipelineConfig(
            fixed_plan_path=str(path), enable_llm_repair=False))
        _, spec = pipe._step1_design(cid)
        plan = pipe._step2_realization(spec)
        events = pipe._step3_events(plan)
    domains = prepare_output_domains(plan)
    first, _ = enforce_output_domains(before, domains)
    replay, trace = pipe._final_contract_pass(before.copy(), plan, events)
    assert np.array_equal(replay, after), cid
    diff = before != after
    counts = dict(protected=0, outside=0, orphan=0, later=0, gained=0)
    planned = [e for e in record["events"] if e[3] == "main"]
    for r,c,a,_ in planned:
        if before[r,c] == a and after[r,c] != a:
            key = ("later" if first[r,c] == a else "protected" if domains.protected[r,c]
                   else "outside" if domains.owner[r,c] < 0 else "orphan")
            counts[key] += 1
        if before[r,c] != a and after[r,c] == a:
            counts["gained"] += 1
    stats = record["stats"]
    final_craft = check_craft_actions(replay)
    final_hard = check_physical(replay)
    row = dict(case=cid, planned=len(planned), **counts, changed=int(diff.sum()),
               first_changes=int((before!=first).sum()), later_net=int((first!=after).sum()),
               stop=trace["stop_reason"], craft_before=stats["no_contract"]["craft"],
               craft_after=stats["event"]["craft"],
               final_hard_rules=";".join(sorted({str(v.rule) for v in final_hard})),
               final_craft_rules=";".join(sorted({str(v.rule) for v in final_craft})),
               c1_added=trace.get("scoped_c1_repair",{}).get("c1_transitions_added",0),
               c1_repair_stop=trace.get("scoped_c1_repair",{}).get("stop_reason",""))
    if not row["craft_before"] and row["craft_after"]:
        print(cid, [(int(r),int(c),int(before[r,c]),int(after[r,c]),bool(domains.protected[r,c]))
                    for r,c in np.argwhere(diff)], check_craft_actions(first),trace["passes"][:2],flush=True)
    return row


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(inspect_case, [f"case{i:03}" for i in range(1,201)]))
    with (OUT/"contract_trace.csv").open("w",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
