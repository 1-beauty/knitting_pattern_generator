# 50-case semantic template replay (R1 supplemental experiment)

> Scope: This is a parameterized replay of 8 frozen PatternPlans expanded to 50 cases. It evaluates compilation and constraint behavior after the plan is fixed. It does not measure online natural-language parsing or human judgement.

## Methods

| method | zero hard | zero craft | mean hard after | mean special cells | mean planned events (full denominator) | action count ratio | mean time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_event | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.513 |
| event_no_layer_clip | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.502 |
| event_no_wave_guard | 38/50 | 50/50 | 0.380 | 61.12 | 70.58 | 0.950 | 0.501 |
| event_raw | 38/50 | 50/50 | 0.380 | 61.46 | 70.58 | 0.955 | 0.212 |
| plan_grid | 38/50 | 45/50 | 0.460 | 49.64 | 70.58 | 0.780 | 0.147 |
| plan_grid_repair | 39/50 | 50/50 | 0.300 | 46.80 | 70.58 | 0.718 | 0.162 |

## Correction

The legacy retention field is a count ratio without location or action matching. Rule counts reflect an intermediate stage. Some synthetic captions and parent IDs disagree with the plans. Do not use this pilot for semantic or final compliance claims. See ../r1_200/report.md for a separate experiment.
