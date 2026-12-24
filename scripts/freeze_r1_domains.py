"""Freeze protected pixels and reserved events from the existing hold split."""
import io
import json
import tempfile
import zipfile
import numpy as np
from run_r1_200 import OUT, KnittingPipeline, PipelineConfig, actions
from generation.final_contract_guard import prepare_output_domains, schedule_events

dest = OUT.parent/'r1_close'
dest.mkdir(exist_ok=True)
data = {}
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(OUT.parent/'r1_v5/records.zip') as z:
    for i in range(1,201):
        cid = f'hold{i:03}'
        p = __import__('pathlib').Path(tmp)/(cid+'.json')
        p.write_bytes(z.read('plans/'+p.name))
        pipe = KnittingPipeline(None,config=PipelineConfig(fixed_plan_path=str(p),enable_llm_repair=False))
        _,spec = pipe._step1_design(cid)
        plan = pipe._step2_realization(spec)
        events = pipe.event_planner.plan(plan)
        d = prepare_output_domains(plan)
        reserved = np.zeros_like(d.protected)
        for e in events + schedule_events(events,d)[0]:
            reserved[e.row,e.col] = True
        rec = json.loads(z.read(p.name))['v4']
        assert sorted(set((e.row,e.col,actions.idx(e.action_abbr),str(e.region_id)) for e in events)) == list(map(tuple,rec['events']))
        data[cid] = np.stack([d.base,d.protected,reserved,d.owner])
np.savez_compressed(dest/'domains.npz',**data)
