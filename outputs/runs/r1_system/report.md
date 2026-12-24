# R1 主实验 — 同一批 PatternPlan 下的系统对比

选择 KnitForge 事件编译、预调度、范围与组保护、工艺修复和批量底针补偿，显式开启 bridge_outline，未修改程序默认配置。按联合通过率选择此配置。沿用已参与性能优化的 hold001–200，全部为 40×40 同模板合成输入。每种纹理 50 例，均关闭语言模型修复。每例校验六条路径的实现计划一致。600 次 CSP 求解均报告 OPTIMAL，优化目标是保留稠密网格特殊动作类别，其次保留精确动作。各方法统一按 H1–H8、独立硬规则检查和 C1–C3 评估。

|方法|硬规则通过|联合通过|工艺违例|主体事件匹配|稠密特殊动作类别保留|额外位置/例|秒/例|
|---|---:|---:|---:|---:|---:|---:|---:|
|Plan-Grid|199|52|441|82.68%|100%|5.32|0.697|
|Plan-Grid+Repair|200|95|534|75.06%|66.88%|2.37|0.444|
|CSP-Hard|200|52|441|82.68%|99.96%|5.31|1.380|
|CSP-Scope|200|47|707|79.07%|74.57%|0.44|1.276|
|CSP-Scope+Group|200|44|720|78.54%|73.55%|0|1.299|
|KnitForge|200|200|0|95.71%|64.73%|27.40|1.638|

主体事件匹配以事件规划器的 main 行、列、动作精确命中率逐例平均，偏向事件路线。稠密保留以 Plan-Grid 的特殊动作位置及语义类别为准，偏向网格路线。额外位置是原始全部事件坐标以外的特殊动作，可能包含移位，无法据此认定补充合理。时间为八进程并发下每条路径从加载方案至输出的单次观测。原始网格包含构建完整约束数据的时间，Repair 走稠密流水线，二者的差值不能解释为修复耗时。

对 CSP-Scope+Group 额外应用相同的底针补偿与事件锁，联合通过从 44 增至 95，残留 112 条工艺违例。此检查只共享末端补偿，未统一全部工艺目标。原始 CSP-Scope+Group 与 KnitForge 仅 12 例逐格一致。主体匹配差距主要来自麻花（32.27% 对 97.66%），蜂巢、蕾丝两者分别同为 97.15%、93.51%。视觉代价见 ../r1_close/report.md。该批数据无法独立估计自然语言理解、跨模板效果或实物可织性。

## Manuscript text

Across 200 fixed synthetic plans, KnitForge passed the joint hard and craft checks on all 200 inputs. The strongest baseline by this criterion passed 95. Applying the same final outline correction to CSP-Scope+Group increased its pass count from 44 to 95. KnitForge achieved the highest agreement with planned motif events (95.71%), with much of the difference attributable to cable encoding. It also retained the lowest proportion of dense target action families (64.73%) and took the longest to run. These results support rule compliance within the tested template family. Visual acceptability remains unverified.

## 复核

在仓库副本根目录解压 source_overlay.zip 覆盖实验时的本地依赖。按顺序运行 python scripts/run_r1_system.py、python scripts/score_r1_system.py 和 python scripts/check_r1_system.py。输入取自 ../r1_v5/records.zip，补充检查使用 ../r1_close/domains.npz。cases.csv 和 grids.zip 为主实验原始记录，summary.csv 分纹理汇总，sensitivity.csv 与 sensitivity.npz 为补充检查。环境沿用 r1_close。尚未在全新环境验证系统级重跑。
