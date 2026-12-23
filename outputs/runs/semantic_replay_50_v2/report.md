# 50-case semantic template replay (R1 supplemental experiment)

> Scope: This is a parameterized replay of 8 frozen PatternPlans expanded to 50 cases. It evaluates compilation and constraint behavior after the plan is fixed. It does not measure online natural-language parsing or human judgement.

## Methods

| method | zero hard | zero craft | mean hard after | mean special cells | mean planned events (full denominator) | event retention | mean time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_event | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.513 |
| event_no_layer_clip | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.502 |
| event_no_wave_guard | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.501 |
| event_raw | 38/50 | 50/50 | 0.380 | 61.46 | 70.58 | 0.955 | 0.212 |
| plan_grid | 38/50 | 45/50 | 0.460 | 49.64 | 70.58 | 0.780 | 0.147 |
| plan_grid_repair | 39/50 | 50/50 | 0.300 | 46.80 | 70.58 | 0.718 | 0.162 |

## Interpretation

- The full event pipeline retains the largest number of planned special-action cells among the compared methods, with an event-retention proxy of 0.950.
- Plan-Grid has lower mean hard violations in this replay, but its event-retention proxy is 0.780 versus 0.950 for the full event pipeline.
- Region IoU is not dominated by the full pipeline in this replay. This metric should be reported as a trade-off, not used to claim universal superiority.
- The experiment supports a narrower claim about preserving sparse intended texture events and paired wave operations. It does not yet support claims about semantic parsing quality or human preference.

## Required next experiment

Run the same manifest with a real parser or blinded human annotations. Store the parsed PatternPlan, annotator agreement, and reference intent masks separately from this replay.