"""Summarize the paired fixed-plan experiment without rerunning the compiler."""
import csv
from pathlib import Path
from statistics import mean

out = Path(__file__).resolve().parents[1] / 'outputs/runs/r1_v5'
with (out/'paired.csv').open() as f:
    rows = list(csv.DictReader(f))
assert len({r['case'] for r in rows}) == len(rows) == 600
lines = ['# R1 轮廓间底针修复配对实验', '',
         '每批 200 例。case 和 new 用于开发，hold 是最后冻结的参数留出集。三批共用相同的 40×40 带框模板、五种形状、四种主体纹理与两种背景。每批只有五组位置、尺寸和周期组合。', '',
         '|批次|版本|联合通过|工艺违例|C1 列数合计|主体事件精确匹配|平均秒数|',
         '|---|---|---:|---:|---:|---:|---:|']
costs = []
for prefix in ['case', 'new', 'hold']:
    batch = [r for r in rows if r['case'].startswith(prefix)]
    assert len(batch) == 200
    for v in ['v4_', 'v5_']:
        assert all(int(r[v+'hard']) == int(r[v+'independent']) == 0 for r in batch)
        passed = sum(int(r[v+'craft']) == 0 for r in batch)
        craft = sum(int(r[v+'craft']) for r in batch)
        c1 = sum(int(r[v+'c1']) for r in batch)
        match = mean(int(r[v+'matched']) / int(r[v+'planned']) for r in batch)
        sec = mean(float(r[v+'seconds']) for r in batch)
        lines.append(f'|{prefix}|{v[:2]}|{passed}/200|{craft}|{c1}|{match:.2%}|{sec:.3f}|')
    changes = [int(r['changed']) for r in batch]
    assert all(int(r['v5_craft']) <= int(r['v4_craft']) for r in batch)
    costs.append(f"- {prefix} 共 {sum(x>0 for x in changes)} 例改变底针方向，合计 {sum(changes)} 格，单例最多 {max(changes)} 格。")
lines += ['', *costs, '',
          '两版均通过 H1–H8 和独立硬规则检查。工艺规则沿用编译器检查器。C1 每列只计一次，v5 作为显式实验开关，在同列依次尝试闭合两条同针床轮廓间的单格反向底针，整列消除 C1 且总违例减少才提交。bridge_outline 默认关闭，因为改变底针方向有视觉代价。',
          '逐例核对两版原始事件一致，差异未触及原始事件或保护格。主体匹配按原始 main 事件的行、列、动作精确命中率逐例平均。底针改变可能使相邻轮廓在视觉上相连，该指标不反映这一代价。未验证真实用户偏好或实物可织性。', '',
          '运行 python scripts/run_r1_v5.py 再运行 python scripts/score_r1_v5.py。八进程，按编号奇偶交替两版顺序。case 逐例对照 r1_200/records.zip。records.zip 保存输入、网格及审计，paired.csv 保存计数和时间。single_gap.csv 是早期单格试验，未纳入上表。依赖原本地工作树，干净检出复现尚未验证。']
(out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
