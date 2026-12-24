"""Audit v4 outputs against the original fixed inputs and unmodified event list."""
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
from core import actions


def inspect_case(cid):
    with zipfile.ZipFile(OUT/"records_before_c1_repair.zip") as old, zipfile.ZipFile(OUT/"records.zip") as new:
        name = f"plans/{cid}.json"
        data = new.read(name)
        assert data == old.read(name)
        record = json.loads(new.read(cid+".json"))
        assert record["events"] == json.loads(old.read(cid+".json"))["events"]
        with np.load(io.BytesIO(old.read(cid+".npz"))) as grids:
            original = grids["event"]
            baseline = grids["no_contract"]
        with np.load(io.BytesIO(new.read(cid+".npz"))) as grids:
            assert np.array_equal(baseline, grids["no_contract"])
            after = grids["event"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"plan.json"
        path.write_bytes(data)
        pipe = KnittingPipeline(None, config=PipelineConfig(fixed_plan_path=str(path),enable_llm_repair=False))
        _,spec = pipe._step1_design(cid)
        domains = prepare_output_domains(pipe._step2_realization(spec))
    assert np.array_equal(enforce_output_domains(after,domains)[0], after)
    events = [(r,c,a) for r,c,a,m in record["events"] if m=="main"]
    row = dict(case=cid, planned=len(events), changed=int((original!=after).sum()),
               c1_added=record["guard"]["scoped_c1_repair"]["c1_transitions_added"],
               selected_pass=record["guard"]["selected_pass"])
    for key,g in [('original',original),('no_contract',baseline),('v4',after)]:
        craft = check_craft_actions(g)
        assert not check_physical(g)
        row[key+'_craft'] = len(craft)
        row[key+'_rules'] = ','.join(sorted({v.rule for v in craft}))
        row[key+'_matched'] = sum(int(g[r,c]==a) for r,c,a in events)
        if json.loads(data)['motifs'][1]['effect']=='wave_tuck':
            split = g==actions.idx('f_split')
            tuck = g==actions.idx('f_tuck')
            pairs = int((split[:,:-1]&tuck[:,1:]).sum())
            row[key+'_pairs'] = pairs
            row[key+'_orphans'] = int(split.sum()+tuck.sum())-2*pairs
    return row


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(inspect_case, [f"case{i:03}" for i in range(1,201)]))
    with (OUT/"contract_trace.csv").open("w",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
