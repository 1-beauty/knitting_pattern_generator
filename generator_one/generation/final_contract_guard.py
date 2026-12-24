"""Deterministic final-output guard; no solver, LLM, or clean reference.

Reuse the compiler's geometry predicates and stable writer precedence. Final
postprocessing must not place special actions outside the eligible owner's
scope, overwrite a declared outline, or leave one member of a wave pair.
Invalid marks are removed. Separate v3 helpers can add disclosed base support
and recover exact original planned wave groups; neither moves texture marks.
This is not a physical-feasibility or texture-completeness certificate.
"""
from __future__ import annotations
from dataclasses import dataclass
import copy
import numpy as np
from core import actions
from generation.action_builder import ActionBuilder
from generation.event_planner import EventPlanner
from generation.layer_utils import region_by_id
from dataclasses import replace

@dataclass
class OutputDomains:
    base: np.ndarray
    owner: np.ndarray
    protected: np.ndarray
    allowed_actions: tuple[frozenset[int], ...]
    pair_deltas: tuple[int | None, ...]
    region_ids: tuple[str, ...]


def prepare_output_domains(realization_plan):
    plan = copy.deepcopy(realization_plan)
    n = int(plan.grid_size)
    if n < 3:
        raise ValueError("Final contract guard requires a canvas with an interior")
    builder, planner = ActionBuilder(n), EventPlanner(n)
    registry = region_by_id(plan.regions)
    builder._regions_by_id = registry
    planner._regions_by_id = registry
    ordered = builder._sort_regions(plan.regions)
    base = np.full((n, n), actions.DEFAULT_BG, dtype=np.int16)
    protected = np.zeros((n, n), dtype=bool)
    border_outline = np.zeros((n, n), dtype=bool)
    for region in ordered:
        builder._fill_base(base, region)
        builder._draw_border(base, region)
        stencil = np.full((n, n), -1, dtype=np.int16)
        builder._draw_border(stencil, region)
        border_outline |= stencil >= 0
    protected |= border_outline
    protected[[0, -1], :] = True
    protected[:, [0, -1]] = True
    base[[0, -1], :] = actions.DEFAULT_BG
    base[:, [0, -1]] = actions.DEFAULT_BG
    active = [r for r in ordered if str(r.event_pattern or "none") not in {"none", ""}]
    raw_owner = np.full((n, n), -1, dtype=np.int16)
    eligible, allowed, deltas = [], [], []
    for k, region in enumerate(active):
        mask = np.zeros((n, n), dtype=bool)
        for row, col in np.ndindex((n, n)):
            if builder._dense_in_region(row, col, region):
                raw_owner[row, col] = k
            mask[row, col] = (planner._is_event_in_region(row, col, region)
                              and builder._event_in_region(row, col, region))
        eligible.append(mask & ~protected)
        stencil = np.full((n, n), -1, dtype=np.int16)
        builder._dense_fill_pattern(stencil, region)
        values = set(map(int, stencil[stencil >= 0]))
        delta = None
        if region.event_pattern == "diagonal_wave":
            params = region.event_params or {}
            period = int(params.get("period_x", 5))
            if period <= 0:
                period = 5
            split = int(params.get("split_col_offset", 2))
            tuck = int(params.get("tuck_col_offset", 3))
            if min(split, tuck) < 0 or max(split, tuck) >= period or split == tuck:
                split, tuck = max(0, period - 2), period - 1
                if split == tuck and period > 1:
                    split, tuck = 0, 1
            delta = tuck - split
            if delta == 0:
                raise ValueError(f"Wave owner {region.region_id!r} has no distinct pair offset")
            values |= {actions.idx("f_split"), actions.idx("f_tuck")}
        allowed.append(frozenset(values))
        deltas.append(delta)
    owner = np.full((n, n), -1, dtype=np.int16)
    for k, mask in enumerate(eligible):
        owner[mask & (raw_owner == k)] = k
    return OutputDomains(base, owner, protected, tuple(allowed), tuple(deltas),
                         tuple(str(r.region_id) for r in active))


def enforce_output_domains(grid, domains):
    """Restore common bases at invalid positions, retaining all other labels.

    Pair checking reads a snapshot after scope/border correction, so deletion
    does not depend on traversal order. A partner must have the same owner.
    """
    source = np.asarray(grid)
    if source.shape != domains.owner.shape:
        raise ValueError("Action grid and final contract dimensions differ")
    result = source.copy()
    ground = (actions.idx("f_knit"), actions.idx("b_knit"))
    special = ~np.isin(result, ground)
    outside = special & (domains.owner < 0)
    # Dense and event writers need not share an action vocabulary: lace's
    # event writer uses transfers and transition splits, while its dense
    # comparison target uses misses. Dense labels are never an event whitelist.
    inadmissible = np.zeros(result.shape, dtype=bool)
    border = domains.protected & (result != domains.base)
    restore = outside | inadmissible | border
    result[restore] = domains.base[restore]
    snapshot = result.copy()
    split, tuck = actions.idx("f_split"), actions.idx("f_tuck")
    orphan = np.zeros(result.shape, dtype=bool)
    for k, delta in enumerate(domains.pair_deltas):
        if delta is None:
            continue
        for row, col in np.argwhere((domains.owner == k) & np.isin(snapshot, [split, tuck])):
            action = int(snapshot[row, col])
            partner_col = int(col + delta if action == split else col - delta)
            expected = tuck if action == split else split
            if not (0 <= partner_col < result.shape[1]
                    and domains.owner[row, partner_col] == k
                    and int(snapshot[row, partner_col]) == expected):
                orphan[row, col] = True
    result[orphan] = domains.base[orphan]
    return result, {"scope_removed": int(outside.sum()),
                    "family_removed": int(inadmissible.sum()),
                    "protected_restored": int(border.sum()),
                    "unpaired_removed": int(orphan.sum()),
                    "changed_cells": int(np.count_nonzero(result != source))}


def close_empty_base_support(grid, domains):
    """Resolve H2 at protected knits by filling a nonprotected empty gap.

    Only replace EMPTY (miss) cells where the declared common base already
    supports a stitch. The previous generic H2 fixer instead deleted the upper
    knit, which the outline guard restored, causing a cycle. A front/back knit candidate is selected by final H/C residual counts,
    preferring the declared base on ties. This sacrifices a recorded empty
    texture cell and may adjust its knit bed; it never changes a declared empty
    base, DROP, protected pixel or other special action.
    """
    result = np.asarray(grid).copy()
    from rules import check_physical, check_craft_actions
    inserted = []
    bed_adjustments = []
    rows, cols = result.shape
    for row in range(rows - 1):
        for col in range(cols):
            if not actions.requires_support(int(result[row, col])):
                continue
            below = row + 1
            if (not actions.supports_above(int(result[below, col]))
                    and int(result[below, col]) in actions.miss_ids()
                    and not domains.protected[below, col]
                    and actions.supports_above(int(domains.base[below, col]))):
                declared = int(domains.base[below, col])
                candidates = []
                for value in dict.fromkeys([declared, actions.idx("f_knit"), actions.idx("b_knit")]):
                    trial = result.copy(); trial[below, col] = value
                    hard = len(check_physical(trial)); craft = len(check_craft_actions(trial))
                    candidates.append(((hard, craft, value != declared), value))
                _, chosen = min(candidates, key=lambda x: x[0])
                result[below, col] = chosen
                inserted.append([int(below), int(col)])
                if chosen != declared:
                    bed_adjustments.append({"row": int(below), "col": int(col),
                                            "declared": declared, "realized": chosen})
    return result, {"inserted_support_cells": len(inserted),
                    "support_coordinates": inserted,
                    "replaced_empty_texture_cells": len(inserted),
                    "knit_bed_adjustments": bed_adjustments,
                    "changes_declared_base_orientation": bool(bed_adjustments),
                    "changes_declared_empty_base": False}


def add_scoped_c1_transitions(grid, domains, max_edits: int = 20, events=()):
    """Try nearby in-scope transitions that reduce C1.

    Only base-knit cells owned by the same planned event region are eligible.
    Wave regions receive an atomic split/tuck pair. Each proposal must reduce
    C1 without increasing total hard or craft violations. No planned mark is
    overwritten, and the accepted coordinates are returned for audit.
    """
    from rules import check_physical, check_craft_actions

    current = np.asarray(grid).copy()
    edits = []
    base_ids = {actions.idx("f_knit"), actions.idx("b_knit")}
    reserved = {(e.row, e.col) for e in events}
    transitions = ([actions.idx("f_split"), actions.idx("b_split")]
                   + sorted(actions.transfer_ids()))
    tuck = actions.idx("f_tuck")

    for _ in range(max_edits):
        craft_before = check_craft_actions(current)
        c1_before = [v for v in craft_before if getattr(v, "rule", "") == "C1"]
        if not c1_before:
            break
        accepted = False
        for violation in c1_before:
            row, col = int(violation.row), int(violation.col)
            candidates = []
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    rr, cc = row + dr, col + dc
                    if not (0 <= rr < current.shape[0] and 0 <= cc < current.shape[1]):
                        continue
                    owner = int(domains.owner[rr, cc])
                    if (rr, cc) in reserved or owner < 0 or domains.protected[rr, cc] or int(current[rr, cc]) not in base_ids:
                        continue
                    delta = domains.pair_deltas[owner]
                    for transition in transitions:
                        if transition not in domains.allowed_actions[owner]:
                            continue
                        # Only split actions participate in a wave pair.
                        if delta is not None and transition != actions.idx("f_split"):
                            continue
                        placements = [(rr, cc, transition)]
                        if delta is not None:
                            partner = cc + delta
                            if not (0 <= partner < current.shape[1]
                                    and (rr, partner) not in reserved
                                    and domains.owner[rr, partner] == owner
                                    and not domains.protected[rr, partner]
                                    and int(current[rr, partner]) in base_ids
                                    and tuck in domains.allowed_actions[owner]):
                                continue
                            placements.append((rr, partner, tuck))
                        candidates.append((abs(dr) + abs(dc), transition != actions.idx("f_split"),
                                           rr, cc, owner, placements))
            for _, _, rr, cc, owner, placements in sorted(candidates):
                trial = current.copy()
                for pr, pc, action in placements:
                    trial[pr, pc] = action
                hard_after = check_physical(trial)
                craft_after = check_craft_actions(trial)
                c1_after = sum(getattr(v, "rule", "") == "C1" for v in craft_after)
                if (not hard_after and np.array_equal(enforce_output_domains(trial, domains)[0], trial)
                        and len(craft_after) < len(craft_before)
                        and c1_after < len(c1_before)):
                    current = trial
                    edits.append({"owner": domains.region_ids[owner],
                                  "from_violation": [row, col],
                                  "placements": [[r, c, a] for r, c, a in placements],
                                  "c1_before": len(c1_before),
                                  "c1_after": c1_after})
                    accepted = True
                    break
            if accepted:
                break
        if not accepted:
            break
    return current, {"accepted_edits": edits,
                     "c1_transitions_added": sum(len(x["placements"]) for x in edits),
                     "stop_reason": "resolved" if not any(getattr(v, "rule", "") == "C1"
                         for v in check_craft_actions(current)) else "no_safe_scoped_candidate"}


def recover_planned_wave_groups(grid, domains, events):
    """Recover only complete original planner pairs that pass all final rules.

    Candidates use exact coordinates and stable region ownership. No dense
    target, clean reference, coordinate search or overwrite of other textures.
    Every accepted proposal is immediately checked, so later proposals cannot
    silently invalidate earlier ones. A complete pair is atomic.
    """
    from rules import check_physical, check_craft_actions
    current = np.asarray(grid).copy()
    split, tuck = actions.idx("f_split"), actions.idx("f_tuck")
    by_id = {rid: k for k, rid in enumerate(domains.region_ids)}
    planned = set()
    for event in events:
        k = by_id.get(str(event.region_id))
        if k is not None and domains.pair_deltas[k] is not None:
            planned.add((k, int(event.row), int(event.col), str(event.action_abbr)))
    audit = {"proposed_groups": 0, "already_complete": 0,
             "recovered_groups": 0, "recovered_cells": 0,
             "rejected_scope": 0, "rejected_occupied": 0,
             "rejected_rules": 0, "skipped_invalid_input": False}
    if check_physical(current) or check_craft_actions(current):
        audit["skipped_invalid_input"] = True
        return current, audit
    for k, row, col, abbr in sorted(planned):
        if abbr != "f_split":
            continue
        partner = col + domains.pair_deltas[k]
        if (k, row, partner, "f_tuck") not in planned:
            continue
        audit["proposed_groups"] += 1
        coords = [(row, col, split), (row, partner, tuck)]
        if any(not (0 <= rr < current.shape[0] and 0 <= cc < current.shape[1])
               or domains.owner[rr, cc] != k or domains.protected[rr, cc]
               for rr, cc, _ in coords):
            audit["rejected_scope"] += 1
            continue
        if all(int(current[rr, cc]) == a for rr, cc, a in coords):
            audit["already_complete"] += 1
            continue
        if any(int(current[rr, cc]) not in {0, 1, a} for rr, cc, a in coords):
            audit["rejected_occupied"] += 1
            continue
        trial = current.copy()
        for rr, cc, a in coords:
            trial[rr, cc] = a
        # Do not let a cleanup hide the fact that a proposal was illegal.
        filtered, _ = enforce_output_domains(trial, domains)
        if (not np.array_equal(filtered, trial) or check_physical(trial)
                or check_craft_actions(trial)):
            audit["rejected_rules"] += 1
            continue
        audit["recovered_cells"] += int(np.count_nonzero(trial != current))
        audit["recovered_groups"] += 1
        current = trial
    return current, audit


def schedule_events(events, domains):
    """Keep exact groups first. Relocate blocked groups at most two cells."""
    owners = {rid: k for k, rid in enumerate(domains.region_ids)}
    groups = {}
    for e in events:
        k = owners.get(str(e.region_id))
        if k is None:
            continue
        delta = domains.pair_deltas[k]
        wave = delta is not None and e.action_abbr in ('f_split', 'f_tuck')
        anchor = e.col - delta if wave and e.action_abbr == 'f_tuck' else e.col
        key = (k, e.row, anchor, 'pair' if wave else e.action_abbr)
        groups.setdefault(key, {})[e.action_abbr] = e

    used = set()
    placed = []
    changes = []
    pending = []
    height, width = domains.owner.shape

    def reserve(key, members, dr, dc):
        k, row, col, kind = key
        proto = next(iter(members.values()))
        cells = [(row+dr, col+dc, kind)]
        if kind == 'pair':
            cells = [(row+dr, col+dc, 'f_split'),
                     (row+dr, col+dc+domains.pair_deltas[k], 'f_tuck')]
        if any(not (0 <= r < height and 0 <= c < width)
               or domains.protected[r,c] or domains.owner[r,c] != k
               or (r,c) in used for r,c,_ in cells):
            return False
        for r,c,a in cells:
            placed.append(replace(members.get(a, proto), row=r, col=c, action_abbr=a))
            used.add((r,c))
        if dr or dc or len(members) < len(cells):
            changes.append(dict(group=list(key), offset=[dr,dc], added=len(cells)-len(members)))
        return True

    for key, members in sorted(groups.items(), key=lambda item: -len(item[1])):
        if not reserve(key, members, 0, 0):
            pending.append((key, members))
    offsets = sorted((abs(r)+abs(c),abs(r),r,c) for r in range(-2,3)
                     for c in range(-2,3) if 0 < abs(r)+abs(c) <= 2)
    for key, members in pending:
        if key[-1] in ('f_knit','b_knit') or not any(
                reserve(key, members, dr, dc) for _,_,dr,dc in offsets):
            changes.append(dict(group=list(key), skipped=True))
    return placed, changes


def bridge_outline_gaps(grid, domains, events=(), *, batch=True):
    '''Close a single opposite-bed ground stitch between matching outlines.'''
    from rules import check_physical, check_craft_actions

    current = np.asarray(grid).copy()
    reserved = {(e.row, e.col) for e in events}
    knits = {actions.idx('f_knit'), actions.idx('b_knit')}
    craft = check_craft_actions(current)
    edits = []
    if batch and craft and all(v.rule == 'C1' for v in craft):
        # Fast path only for pure knit columns with unambiguous single gaps.
        # Nearby transfers can exempt individual runs. Exclude such windows.
        trial = current.copy()
        pending = []
        transitions = np.isin(current, list(actions.split_ids() | actions.transfer_ids()))
        for v in craft:
            col = int(v.col)
            line = current[:, col]
            switches = line[1:] != line[:-1]
            starts = np.flatnonzero(switches[:-2] & switches[1:-1] & switches[2:])
            for start in starts:
                if not set(map(int, line[start:start+4])) <= knits:
                    continue
                if transitions[max(0,start-1):start+5,max(0,col-2):col+3].any():
                    continue
                for row in (int(start)+1, int(start)+2):
                    if not (1 < row < len(line)-2 and 0 < col < current.shape[1]-1):
                        continue
                    if ((row,col) in reserved or domains.protected[row,col]
                            or not domains.protected[row-1,col] or not domains.protected[row+1,col]
                            or line[row] != domains.base[row,col] or trial[row,col] != line[row]):
                        continue
                    trial[row,col] = line[row-1]
                    pending.append(dict(row=row, col=col, declared=int(line[row]),
                                        realized=int(line[row-1])))
                    break
        if (pending and not check_craft_actions(trial) and not check_physical(trial)
                and np.array_equal(enforce_output_domains(trial, domains)[0], trial)):
            return trial, pending
    for violation in craft:
        if violation.rule != 'C1':
            continue
        col = int(violation.col)
        # C1 reports only the longest run per column. Resolve successive
        # runs transactionally, committing only if the whole column clears.
        trial = current.copy()
        pending = []
        active = violation
        while active is not None:
            for row in (int(active.row) + 1, int(active.row) + 2):
                if not (1 < row < current.shape[0] - 2 and 0 < col < current.shape[1] - 1):
                    continue
                if (row, col) in reserved or domains.protected[row, col]:
                    continue
                if not (domains.protected[row-1, col] and domains.protected[row+1, col]):
                    continue
                above, old, below = map(int, trial[row-1:row+2, col])
                if above != below or {above, old} != knits or old != domains.base[row, col]:
                    continue
                trial[row, col] = above
                pending.append(dict(row=row, col=col, declared=old, realized=above))
                remaining = check_craft_actions(trial)
                active = next((v for v in remaining if v.rule == 'C1' and v.col == col), None)
                break
            else:
                break
        if (active is None and len(remaining) < len(craft)
                and not check_physical(trial)
                and np.array_equal(enforce_output_domains(trial, domains)[0], trial)):
            current, craft = trial, remaining
            edits.extend(pending)
    return current, edits
