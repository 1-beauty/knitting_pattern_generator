# R1 编译比较与审稿回复草稿

## 建议替换 Table I 的比较

A 组使用原开发集 200 个冻结 PatternPlan。数据来自 ../r1_200/summary.csv 和 ../r1_v5/paired.csv。通过要求 H1–H8 与 C1–C3 同时满足。主体匹配率按规划器 main 事件的行、列、动作精确匹配，逐例等权。秒数是不同批次的八进程观测，不能据此比较微小时间差。

|编译路径|硬规则通过|联合通过|主体匹配|秒/例|
|---|---:|---:|---:|---:|
|Plan-Grid|100|63|76.28%|0.337|
|Plan-Grid 加后处理|200|120|75.24%|0.375|
|Plan-Grid 加 H1–H8 CSP|200|63|76.28%|0.610|
|事件编译关闭预调度与保护|200|122|99.17%|0.493|
|事件编译 v4 默认|200|156|94.91%|1.380|
|事件编译 v5 可选，逐列版|200|200|94.91%|1.418|

各路线的目标、可用动作不同。尤其麻花纹理的网格基线与事件规划器编码不同，精确匹配偏向事件路线。旧 CSP 不优化 C1。旧表共享投影实现的行应合并，避免将相同输出当作独立证据。

## B 组控制实验

沿用 200 个 hold 输入，冻结 v4 输出。该参数留出集已用于本次性能优化，沿用同一模板。每类 50 例，v4 麻花、蜂巢、蕾丝、波浪通过数依次为 35、30、36、35。其余三种处理均各通过 50 例。

|末端操作|联合通过|改格总数|改列总数|平均毫秒|仅需修复的 64 例平均毫秒|
|---|---:|---:|---:|---:|---:|
|保留 v4 输入|136|0|0|—|—|
|最少改格 CP-SAT|200|474|324|7.12|10.21|
|v5 逐列|200|474|324|30.36|81.61|
|v5 批量复查|200|474|324|10.13|18.91|

固定特殊动作、保护格和原始及调度事件，仅允许在两条同床轮廓间翻转一格底针。独立 CP-SAT 对 C1 异常列枚举四个连续 loop 的交替床位禁式，排除有邻近过渡的窗口，最小化翻转数。136 例直接通过，64 例求得最优。两种 v5 在全部案例上与其逐格一致。最优性限于该局部候选集合。独立硬规则检查和统一 H/C 复核均通过。各方法轮换执行顺序，各测一次，计时包含内部检查，排除读取、公共复核、掩膜准备和编译。v5 内部还执行物理规则和范围复查，计时反映本次实现。改列按每例发生变化的列计数，不代表人工作业次数。

三种修复均保留主体事件匹配率 95.71%，未改保护格，未新增特殊动作。相对 v4 的后床平针掩膜平均 IoU 为 99.37%。64 例共改变 474 格，46 例后床平针四邻域连通分量减少。局部连接可能影响轮廓辨识。不能由这些指标推断视觉偏好、人工成本或实物可织性。

## Response to reviewer R1 (draft)

The identical rows in the original comparison do not establish an advantage over constrained projection. We propose consolidating those rows and reporting two comparisons with distinct scopes. Panel A describes fixed-plan compilation under each method’s own objectives. Panel B isolates the final repair step on 200 frozen action maps. An independently implemented CP-SAT model minimizes bed changes within the same eligible outline gaps. Both repair implementations reproduced the solver output on every map. Joint compliance increased from 136 to 200 maps after 474 bed changes across 64 maps. Batched validation reduced mean repair time from 30.36 to 10.13 ms. CP-SAT took 7.12 ms. These timings include method-specific checks. We make no claim of solver superiority or lower manual editing effort. Although event agreement was unchanged, 46 maps had fewer connected back-knit components. The visual acceptability of these changes remains unverified.

## 复现及盲评

从仓库根目录依次运行 python scripts/run_r1_close.py 和 python scripts/review_r1_close.py。会重写本目录结果，建议在副本中执行。已用干净 Git 归档验证。Python 3.10.22，NumPy 2.2.5，SciPy 1.15.3，OR-Tools 9.15.6755，Pillow 12.3.0。实验固定使用 frozen/rules 下当时的工作树规则。domains.npz 保存底纹、保护区、事件锁和归属，网格来自 ../r1_v5/records.zip。原始掩膜提取脚本 freeze_r1_domains.py 依赖历史工作树，复测使用已归档掩膜。干净复测覆盖 B 组。

仅向独立评审提供 blind.zip，单独保存 key.csv。每人独立评 64 对动作图，提交后再解盲。分开报告轮廓区分、纹理清晰度、连接可接受性、平局与无法判断数。记录评审背景与缺失，不将多位评审对同一图的评分视作独立案例。尚未收集真人评分。
