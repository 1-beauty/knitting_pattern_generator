from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generator_one"))
from core import actions
from generation.final_contract_guard import (OutputDomains, enforce_output_domains,
    prepare_output_domains, add_scoped_c1_transitions)
from generation.action_builder import ActionBuilder
from generation.visual_types import RealizationPlan, RealizationRegion
from generation.visual_types import EventPoint


def test_event_overlay_uses_the_same_role_priority_as_region_ownership():
    placement = {"shape": "rectangle", "center": [4, 4], "size": 4}
    border = RealizationRegion("border", layout_role="border", placement=placement,
        event_pattern="staggered_tuck", transition_policy="none")
    center = RealizationRegion("center", layout_role="center", placement=placement,
        event_pattern="staggered_tuck", transition_policy="none")
    plan = RealizationPlan(grid_size=10, regions=[border, center])
    events = [EventPoint(4, 4, "b_tuck", "border"), EventPoint(4, 4, "f_tuck", "center")]

    grid = ActionBuilder(10).build(plan, events)

    assert grid[4, 4] == actions.idx("b_tuck")


def domains():
    owner = np.full((8, 8), -1, dtype=np.int16)
    owner[2:6, 2:6] = 0
    return OutputDomains(np.zeros((8, 8), dtype=np.int16), owner,
        np.zeros((8, 8), dtype=bool),
        (frozenset([actions.idx("f_split"), actions.idx("f_tuck")]),), (1,), ("wave",))


def test_scope_cleanup_preserves_complete_pair_and_is_idempotent():
    d = domains(); g = d.base.copy()
    g[3, 2], g[3, 3] = actions.idx("f_split"), actions.idx("f_tuck")
    g[0, 0] = actions.idx("f_tuck")
    out, audit = enforce_output_domains(g, d)
    assert out[3, 2] == g[3, 2] and out[3, 3] == g[3, 3]
    assert out[0, 0] == 0 and audit["scope_removed"] == 1
    assert np.array_equal(enforce_output_domains(out, d)[0], out)
    assert g[0, 0] == actions.idx("f_tuck")


def test_pair_partner_of_another_owner_does_not_count():
    d = domains(); d.owner[3, 3] = 1
    d.allowed_actions += (frozenset([actions.idx("f_tuck")]),)
    d.pair_deltas += (None,)
    g = d.base.copy(); g[3, 2] = actions.idx("f_split"); g[3, 3] = actions.idx("f_tuck")
    out, audit = enforce_output_domains(g, d)
    assert out[3, 2] == 0 and out[3, 3] == g[3, 3]
    assert audit["unpaired_removed"] == 1


def test_restoring_protected_pixel_also_removes_orphan_partner():
    d = domains(); d.protected[3, 3] = True; d.owner[3, 3] = -1
    d.base[3, 3] = actions.idx("b_knit")
    g = d.base.copy(); g[3, 2] = actions.idx("f_split"); g[3, 3] = actions.idx("f_tuck")
    out, audit = enforce_output_domains(g, d)
    assert out[3, 3] == actions.idx("b_knit") and out[3, 2] == 0
    assert audit["protected_restored"] == 1 and audit["unpaired_removed"] == 1


def test_nonwave_tuck_is_not_deleted_by_wave_pair_check():
    d = domains(); d.pair_deltas = (None,)
    g = d.base.copy(); g[3, 2] = actions.idx("f_tuck")
    assert np.array_equal(enforce_output_domains(g, d)[0], g)


def test_triangle_wave_is_checked_including_shape_boundary():
    plan = RealizationPlan(regions=[RealizationRegion("triangle", placement={
        "shape": "triangle", "mask_shape": "triangle", "center": [20, 20], "size": 9},
        event_pattern="diagonal_wave", event_params={"period_x": 5, "period_y": 4})])
    d = prepare_output_domains(plan); g = d.base.copy()
    row, col = np.argwhere(d.owner == 0)[0]
    g[row, col] = actions.idx("f_tuck")
    out, audit = enforce_output_domains(g, d)
    assert out[row, col] == d.base[row, col] and audit["unpaired_removed"] == 1


def test_dense_lace_labels_do_not_delete_event_transfer_or_transition_actions():
    d = domains(); d.pair_deltas = (None,)
    # A dense lattice target may register misses while its event lowering uses
    # bed transfers and transition splits. Geometry, not dense target labels,
    # defines the permitted event scope.
    d.allowed_actions = (frozenset([actions.idx("miss")]),)
    g = d.base.copy(); g[3, 2] = actions.idx("xfer_f_b"); g[3, 3] = actions.idx("b_split")
    out, audit = enforce_output_domains(g, d)
    assert np.array_equal(out, g) and audit["family_removed"] == 0


from generation.final_contract_guard import close_empty_base_support, recover_planned_wave_groups
from generation.visual_types import EventPoint
from rules import check_physical, check_craft_actions


def test_empty_base_support_preserves_protected_margin_and_exposes_adjustment():
    d = domains(); d.owner[:] = -1; d.protected[[0, -1], :] = True
    d.base[1:-1, 3] = actions.idx("miss")
    g = d.base.copy(); g[1:-1, 3] = actions.idx("miss"); d.base[1:-1, 3] = 0
    assert check_physical(g)
    out, audit = close_empty_base_support(g, d)
    assert not check_physical(out)
    assert audit["inserted_support_cells"] == 6
    assert not audit["changes_declared_empty_base"]
    assert np.array_equal(out[d.protected], g[d.protected])
    assert np.count_nonzero(g != d.base) == 6
    assert close_empty_base_support(out, d)[1]["inserted_support_cells"] == 0


def test_support_closure_does_not_overwrite_protected_empty_or_other_texture():
    d = domains(); d.owner[:] = -1
    g = d.base.copy(); g[2:6, 3] = actions.idx("miss")
    d.protected[2, 3] = True
    out, audit = close_empty_base_support(g, d)
    assert out[2, 3] == g[2, 3] and audit["inserted_support_cells"] == 0
    d.protected[:] = False; d.base[2:6, 3] = actions.idx("miss")
    assert np.array_equal(close_empty_base_support(g, d)[0], g)
    g = domains().base.copy();g[2, 3] = actions.idx("carrier")
    assert np.array_equal(close_empty_base_support(g, domains())[0], g)


def test_planned_wave_recovery_atomic_owned_and_rule_valid():
    d = domains(); g = d.base.copy()
    events = [EventPoint(3, 2, "f_split", "wave"), EventPoint(3, 3, "f_tuck", "wave")]
    out, audit = recover_planned_wave_groups(g, d, events)
    assert audit["recovered_groups"] == 1 and audit["recovered_cells"] == 2
    assert out[3, 2] == actions.idx("f_split") and out[3, 3] == actions.idx("f_tuck")
    assert not check_physical(out) and not check_craft_actions(out)
    assert np.array_equal(g, d.base)
    again, audit = recover_planned_wave_groups(out, d, events)
    assert np.array_equal(out, again) and audit["already_complete"] == 1
    d.owner[3, 3] = -1
    assert np.array_equal(recover_planned_wave_groups(g, d, events)[0], g)
    assert np.array_equal(recover_planned_wave_groups(g, domains(), events[:1])[0], g)


def test_wave_recovery_rejects_occupied_or_unsupported_pair():
    d = domains(); events = [EventPoint(3, 2, "f_split", "wave"), EventPoint(3, 3, "f_tuck", "wave")]
    g = d.base.copy(); g[3, 3] = actions.idx("b_split")
    assert np.array_equal(recover_planned_wave_groups(g, d, events)[0], g)
    g = d.base.copy(); g[4:, 2:4] = actions.idx("miss");g[:4, 2:4] = actions.idx("miss")
    assert not check_physical(g)
    out, audit = recover_planned_wave_groups(g, d, events)
    assert audit["rejected_occupied"] == 1 or audit["rejected_rules"] == 1
    assert np.array_equal(g, out)


def test_pipeline_resolves_residual_support_cycle_without_removing_other_transfers():
    from pipeline import KnittingPipeline, PipelineConfig
    plan = RealizationPlan(regions=[RealizationRegion("lace", placement={
        "type": "full"}, event_pattern="lattice_miss")])
    g = np.zeros((40, 40), dtype=np.uint8)
    g[1, 21] = actions.idx("miss")
    g[1, 16] = actions.idx("xfer_f_b")
    g[1, 15] = actions.idx("b_knit")  # independent craft support for the transfer
    pipeline = KnittingPipeline(None, config=PipelineConfig(enable_llm_repair=False))
    out, audit = pipeline._final_contract_pass(g, plan)
    assert audit["version"] == "final-contract-guard/v5"
    assert not check_physical(out) and not check_craft_actions(out)
    assert out[0, 21] == 0 and out[1, 21] == 0
    assert out[1, 16] == actions.idx("xfer_f_b")
    assert audit["base_realization_adjustment"]["inserted_support_cells"] == 1
    assert audit["joint_rule_valid"] and audit["stop_reason"] == "valid"


def test_pipeline_preserves_transfer_craft_support_with_disclosed_back_knit():
    from pipeline import KnittingPipeline, PipelineConfig
    plan = RealizationPlan(regions=[RealizationRegion("lace", placement={
        "type": "full"}, event_pattern="lattice_miss")])
    g = np.zeros((40, 40), dtype=np.uint8)
    g[1, 21] = actions.idx("miss"); g[1, 16] = actions.idx("xfer_f_b")
    out, audit = KnittingPipeline(None, config=PipelineConfig(enable_llm_repair=False))._final_contract_pass(g, plan)
    assert not check_physical(out)
    assert not check_craft_actions(out) and audit["joint_rule_valid"]
    assert out[1, 21] == actions.idx("b_knit")
    assert out[1, 16] == actions.idx("xfer_f_b")
    assert audit["base_realization_adjustment"]["changes_declared_base_orientation"]
    assert audit["base_realization_adjustment"]["knit_bed_adjustments"] == [{"row":1,"col":21,"declared":0,"realized":1}]


def test_scoped_c1_repair_adds_only_safe_in_scope_transition():
    d = domains()
    d.pair_deltas = (None,)
    d.allowed_actions = (frozenset([actions.idx("f_split")]),)
    g = d.base.copy()
    # Three consecutive front/back changes in one owned column trigger C1.
    g[2:6, 3] = [actions.idx("f_knit"), actions.idx("b_knit"),
                 actions.idx("f_knit"), actions.idx("b_knit")]
    out, audit = add_scoped_c1_transitions(g, d)
    assert audit["accepted_edits"]
    assert not check_craft_actions(out)
    assert not check_physical(out)
    assert np.all(d.owner[out == actions.idx("f_split")] == 0)
    assert not np.any(out[d.protected] == actions.idx("f_split"))


def test_schedule_reserves_outline_and_moves_both_partners():
    from generation.final_contract_guard import schedule_events
    d = domains()
    d.protected[3,2] = True
    events = [EventPoint(3,2,"f_split","wave"), EventPoint(3,3,"f_tuck","wave")]
    out, changes = schedule_events(events,d)
    assert len(out)==2 and changes and events[0].col==2
    assert out[1].row==out[0].row and out[1].col==out[0].col+1
    assert all(not d.protected[e.row,e.col] for e in out)


def test_schedule_completes_wave_or_skips_whole_group():
    from generation.final_contract_guard import schedule_events
    d = domains()
    events = [EventPoint(3,3,"f_tuck","wave")]
    out, changes = schedule_events(events,d)
    assert [(e.col,e.action_abbr) for e in out]==[(2,"f_split"),(3,"f_tuck")]
    assert changes[0]["added"]==1
    d.owner[:]=-1
    assert not schedule_events(events,d)[0]


def test_outline_bridge_preserves_protected_stitches_and_reserved_gap():
    from generation.final_contract_guard import bridge_outline_gaps
    d = domains()
    d.base[[2, 4], 3] = actions.idx('b_knit')
    d.protected[[2, 4], 3] = True
    g = d.base.copy()
    assert any(v.rule == 'C1' for v in check_craft_actions(g))
    out, edits = bridge_outline_gaps(g, d)
    assert edits == [dict(row=3, col=3, declared=0, realized=1)]
    assert np.argwhere(g != out).tolist() == [[3, 3]]
    assert not check_craft_actions(out) and not check_physical(out)
    assert not bridge_outline_gaps(out, d)[1]
    assert not bridge_outline_gaps(g, d, [EventPoint(3,3,'f_knit','wave')])[1]
    d.protected[3,3] = True
    assert not bridge_outline_gaps(g, d)[1]
    d.protected[:,:] = False
    assert not bridge_outline_gaps(g, d)[1]


def test_two_gaps_in_one_column_commit_or_roll_back_together():
    from generation.final_contract_guard import bridge_outline_gaps
    d = OutputDomains(np.zeros((14,14), dtype=np.int16),
                      np.full((14,14), -1), np.zeros((14,14), dtype=bool),
                      (), (), ())
    d.protected[[2,4,9,11], 6] = True
    d.base[d.protected] = actions.idx('b_knit')
    g = d.base.copy()
    assert len([v for v in check_craft_actions(g) if v.rule == 'C1']) == 1
    out, edits = bridge_outline_gaps(g, d)
    assert len(edits) == 2 and not check_craft_actions(out)
    blocked, edits = bridge_outline_gaps(g, d, [EventPoint(10,6,'f_knit','ground')])
    assert not edits and np.array_equal(blocked, g)
