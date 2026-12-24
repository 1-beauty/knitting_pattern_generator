# 论文拒稿意见修订计划

## 使用说明

本文件只记录对论文质量、方法贡献、实验可信度、表达清晰度和后续投稿具有普适价值的修改事项。

针对单个会议的格式、篇幅、赛道定位、审稿流程或社区偏好的意见，不纳入长期修订计划，但会在逐条分析时单独标注。

## 待分析的审稿意见

| 编号 | 审稿意见摘要 | 普适性判断 | 处理结论 | 计划状态 |
| --- | --- | --- | --- | --- |
| R1 | Table I 中 Final event compiler 与 CSP-Scope+Group 在所有指标上完全相同，现有比较无法证明 proposed compiler 相对标准受约束投影的增益。需要加入非同构基线，或报告运行时间、修复次数、单元格变动量和人工编辑量。 | 高 | 重做主比较，加入独立于同一投影契约的基线，并补充效率与交互成本指标。 | 部分完成（已完成同输入算法比较、运行时间和 cell churn 汇总；已完成独立 H1–H8 checker 审计并加入独立贪心基线；新增 120-case deterministic stress suite（10 类缺陷 × 12 个参数化案例），覆盖边界移针、连续 tuck、drop 支撑、床间冲突、split/tuck、多缺陷和密集纹理；修复子任务实验显示 Full-system available repair stack 与 Plan-Grid+Repair 当前共享同一修复实现，不能作为独立方法宣称优势；已增加 proxy intent retention 指标，但正式意图保留结果需要独立无缺陷参考标注；学校内部设计学生部分仅为模拟 pilot，仍不替代真实人工研究）；已完成 50-case parameterized semantic template replay（8 个冻结 PatternPlan 扩展为 50 个案例），比较 full event、Plan-Grid、no-layer-clip、no-wave-guard、event-raw 与 Plan-Grid+Repair，并输出逐案例原始 CSV、Region-IoU/泄漏率和可用于论文的结果说明；该回放不等同于在线自然语言解析或真实人工研究，Region-IoU 未显示完整系统普遍占优，旧数量比不能解释为事件保留率。已完成 200 例固定方案 × 7 组最终网格复核，见 outputs/runs/r1_200/report.md。总体匹配率优势集中在麻花纹，独立意图评估仍待完成。 |
| R2 | H1–H8、C1–C3 及最终 guard 均来自驱动编译的同一规则库 L，90/90 等结果主要反映系统对自身规则的自洽性。需要加入不由 L 推导的外部有效性端点。 | 高 | 增加独立 checker 或外部专家评审，并将规则库内一致性与外部有效性分开报告。该项与 R1 相关，但不重复。 | 待实施 |
| R3 | 修订系统没有实际针织输出，历史案例中 F5 还出现了与目标周期不一致的失败。仅凭动作图和内部规则无法支持可制造性主张。 | 极高 | 至少针织三组 compiler replay，其中一组包含 split/tuck pairs，并报告实物相对目标设计的偏差。该项与 R2 相关，但属于物理执行验证。 | 待实施 |
| R4 | 层级表示与 flat control 产生完全相同的最优网格，现有结果没有证明 hierarchy 的实际价值。论文声称可检查性，却没有测量人工编辑成本。 | 高 | 运行受控 designer task，使用相同编辑任务比较 hierarchical 与 flat 表示的完成时间和错误率。若没有优势则撤回 hierarchy 作为独立贡献。该项复用 R1 的成本指标定义，但实验问题不同。 | 待实施 |
| R5 | 97.2% 的字段准确率主要来自默认值。19 个输入中只有 54/705 个 key 被显式给出，当前指标更接近验证器与默认规则的一致性，而非语言解析能力。还需要报告字段级默认率和历史模型配置。 | 高 | 将显式解析准确率与默认填充分开，报告每字段默认率和 100 条描述的字段级结果，并明确 DeepSeek-chat 离线回放不能代表当前在线性能。 | 待实施 |
| R7 | 规模和库覆盖不足以支撑标题中的一般性。当前仅有 40×40、15 labels、114 个 effect–shape entries、同床 ±1 transfer，且 H3 是永远不会触发的 inactive rule。 | 高 | 报告最大可处理网格和随规模变化的运行时间，明确能力边界，扩展或删除 inactive rule，并避免用包含死规则的分母计算 validity。 | 待实施 |
| R8 | 所有评估都是 library 内回归，没有 independent 或 held-out sample。36 个设计由论文作者为本文编写，按 pooled cells/groups 汇总也无法给出误差范围。 | 极高 | 构建由未接触 library 的针织人员编写的 held-out suite，预先固定评价端点，按 case 报告失败和不确定性，禁止只汇总 cells/groups。 | 待实施 |
| R10 | 标题、摘要和正文在 PatternPlan 与 KnitForge 之间切换，正文过长且限制性表述分散重复，读者难以识别核心贡献。 | 高 | 统一命名，集中整理 limitations，压缩正文并把可核查的核心表格放入主文。 | 待实施 |
| R11 | 目标用户和工作流层级没有明确区分。工业流程主导叙事，消费者或设计创作者的价值主要停留在主张层面，五个工厂案例也不能直接证明上游用户收益。 | 高 | 在引言中明确 upstream 与 downstream 两层，并将工厂案例限定为下游可行性证据，分别陈述各层可支持的 claim。 | 待实施 |
| R12 | 没有 designer 或 end-user study，离线 locality、recall 和 retention 不能单独证明编辑真的实现了用户意图且没有引入非预期变化。 | 高 | 进行 10–15 人的小规模编辑任务研究，报告任务完成率、非预期变化率和标准 usability score。若不可行，必须解释原因并论证离线指标的代理有效性。 | 待实施 |
| R13 | 相关工作中讨论的 KnitKit、KnitScape、knitout 和 knitting skeletons 没有进入实验或系统化比较，当前 baseline 主要是内部变体、LLM 和 text-to-image 系统。 | 中高 | 增加按具体功能维度组织的比较表，并明确哪些系统因输出类型不同而无法进行实验对比。 | 待实施 |
| R14 | TAP、Region-IoU、group completeness 和 action-transition strength 等自定义指标虽有公式，但主文没有解释数值对应的实际现象、可接受范围和不能捕获的内容。 | 高 | 在主文为每个指标补充现实现象解释、数值范围说明和边界条件，公式推导保留在补充材料。 | 待实施 |
| R16 | compliance 与 texture retention 的 trade-off 只被展示和断言，没有按 texture family、edit type 或 action transition 分层分析，也没有区分合法性约束的必然后果与 repair operator 的局限。 | 高 | 按 texture family、edit type 和 action transition 报告 retention loss，并通过消融或替代修复策略分析损失来源。 | 待实施 |
| R18 | Figure 1 在印刷尺寸下过密，子图标注过小，箭头没有区分数据流、约束和反馈，图注也不能独立解释工作流。 | 中高 | 重绘 Figure 1，减少每个 panel 的元素，放大标签，增加箭头图例，并使 caption 自包含。 | 待实施 |
| R19 | 当前 repository 仅承诺未来公开，评审阶段无法检查输入、逐 case 记录和指标脚本。还需要明确哪些文件因合作方保密而不公开。 | 高 | 提供匿名只读 snapshot，包含解析输入、逐 case records 和复现指标脚本，并列出 withheld artefacts 及其替代证据。 | 待实施 |
| R6 | repair challenge 的缺陷类型和修复操作来自同一规则集，174/174 validity 主要是构造结果。68 个合法但不同的输出和 71.9% exact recovery 才反映真实上限。需要使用真实网格或独立缺陷生成方式，并按缺陷类型报告。 | 极高 | 使用已有真实网格、历史交付图样或独立扰动器构造 held-out repair set，保留不可达缺陷并按 defect class 报告 validity、exact recovery 和人工修正成本。 | 待实施 |

## 后续修订计划

### 研究问题与贡献

- 明确区分 PatternPlan/Final event compiler 的独立贡献与 CSP projection、scope、grouping 约束本身的贡献。

### 方法与技术细节

- 设计至少一个非同构基线。优先考虑直接规则/模板驱动编译器、贪心局部修复器，或由描述直接生成动作网格的通用规划基线。基线必须使用相同输入、标签集合、网格尺寸和输出约束。
- 增加消融实验，分别移除 scope、grouping、repair ordering 和 rollback/versioning 对最终结果的影响，避免把约束合同本身当作方法增益。
- 将 hierarchy 的价值转化为可检验的人因假设。固定同一组编辑任务、初始网格和任务说明，只改变编辑者看到和操作的表示方式，比较 hierarchical 与 flat control。
- 将语言解析评估拆成 explicit extraction 和 default completion 两个阶段，避免默认规则把解析错误掩盖为正确。
- 将 repair evaluation 拆成缺陷生成、缺陷检测、修复和外部复核四个独立阶段，避免缺陷类型与修复操作由同一规则对象共同决定。
- 将“生成规则”和“评价规则”分离。为独立 checker 编写单独的约束表示、解析器和实现路径，避免直接调用编译器使用的规则对象、辅助函数或中间结果。
- 冻结 checker 的版本和规则清单后再运行实验，预先声明哪些条件属于外部有效性，哪些只属于内部一致性。
- 为物理执行验证选取至少三个具有代表性的 replay，覆盖普通结构、边界情况以及含 split/tuck pairs 的复杂结构。每个 replay 需要保存输入描述、PatternPlan、动作网格、机器或手工针织参数、实际样片和偏差记录。

### 实验与基线

- 重做 Table I，至少报告 intent fidelity、encoded compliance、texture retention，以及 runtime、repair-pass 数、cell churn 和 human-edit count。
- 对每个样本记录初始网格、每轮修复后的网格、最终网格和人工修改日志。定义 cell churn 为被编译器修改的网格单元数，可同时报告绝对值和占总单元比例。
- 报告人工编辑量时说明编辑者、任务、允许的操作和停止条件。若没有历史 partner workflow 数据，应在本地复现实验中按统一协议测量，并明确其属于模拟工作流。
- 为 designer task 预先定义完成时间、编辑错误率、遗漏错误数、返工次数和最终任务成功率。对同一参与者采用 counterbalanced order，避免熟悉效应偏向某一种表示。
- 记录参与者背景、培训内容、任务难度、允许的工具和停止条件。样本量有限时，应报告个体结果和效应量，不要只报告平均值。
- 如果 hierarchy 在时间、错误率或返工次数上没有可重复优势，应删除“hierarchy improves editing”之类的贡献表述，将其定位为组织和检查界面。
- 对 100 条描述逐字段统计显式出现率、默认填充率、显式字段准确率、默认字段占比和最终字段准确率。至少列出每个字段的分母、显式样本数、默认样本数和错误数。
- 单独报告 explicit-only accuracy，只在输入中存在明确语言证据时计分。对完全由默认值填充的字段，不能把其通过率作为 parser accuracy。
- 增加 macro-average、micro-average 和按字段的结果，说明字段不平衡如何影响总体 97.2% 数字。必要时补充仅包含显式字段的描述级准确率。
- 固定并记录解析器的模型名称、版本、prompt、temperature、调用日期和离线回放数据。历史 DeepSeek-chat 配置的结果应表述为离线 replay performance，不能外推为当前在线模型表现。
- 如果论文保留当前在线性能相关表述，应使用当前固定配置重新评估，并将历史 replay 与当前配置分开报告，不能混合比较。
- 从已有真实网格和历史交付图样中抽取 repair inputs，在不改变语义的前提下构造 hold-out 缺陷。若真实缺陷样本不足，可使用独立扰动器按网格位置、针法替换、周期错位、列配对破坏和跨 scope 移动等方式生成，扰动器不能调用 L 的 violation detector 或 repair operator。
- 保留 H1 和 H3 overflow 等不可达或无法自动修复的缺陷，单独报告可达集和全体缺陷集，不能将不可达类别直接排除后再汇报总体 100% validity。
- 按 defect class 报告检测率、修复后内部 validity、exact recovery rate、合法但不同的比例、剩余 cell difference、repair-pass 数和人工编辑数。明确每个类别的样本量和置信区间。
- 将 174/174 改写为“在规则库定义的可达测试集上的内部合规率”，把 71.9% exact recovery 和 68 个合法但不同的输出放在主结果中，避免用 validity 率替代恢复能力。
- 使用未参与规则设计的随机种子、扰动配置或人工抽样协议，并冻结测试集后再运行修复器，防止按失败案例调参后重新计分。
- 统计每个样本的均值、标准差或置信区间，并报告配对差异。若非同构基线仍无法获得显著质量提升，应将贡献表述为可审计性、修复稳定性或交互成本，而不是单纯的输出质量提升。
- 将内部规则合规率与外部有效性分成两组结果。内部指标可以保留 H1–H8、C1–C3，外部指标需要来自独立 checker、具备针织知识的评审者，或真实交付图样的对照数据。
- 在无法取得工厂交付图样时，优先实现独立 checker，并补充少量盲评。盲评材料只展示描述和生成图，不展示规则库判定结果，记录可执行性、结构合理性、纹理保持和需要修改的单元格。
- 不把独立 checker 的通过率直接称为真实物理可制造性。论文中应明确其测量的是独立约束一致性，若有专家或实物评审，再单独报告专家有效性或物理有效性。
- 对每个针织样片定义偏差指标，例如目标与实物的行列尺寸差、针法序列差异、split/tuck 配对错误数、纹理周期偏差和需要人工修正的动作数。报告原始目标、编译输出和实物结果的并列图示。
- 若 split/tuck 样片无法执行，必须记录失败发生的具体动作、机器约束或人工修正过程。不能把失败样片排除在结果之外。
- 如果当前条件无法完成任何实际针织，应收缩论文主张，把“manufacturable action maps”改为“rule-consistent or machine-interpretable action maps”，并把物理可制造性列为尚未验证的限制。该选择会降低论文的中心贡献强度，因此应优先寻找可控的小样片验证方案。

### 数据、统计与可复现性

- 待补充

### 写作、图表与论证

- 待补充

### 投稿定位

- 仅记录跨 venue 可迁移的定位问题

## 暂不纳入长期计划的意见

- R9：TCE 要求消费电子设备、部署或消费者研究，而当前工作是桌面设计工具。该意见主要针对 TCE 的 venue scope，不纳入长期实验计划。可迁移的提醒是，论文标题、摘要和贡献表述应与目标 venue 的核心主题一致，避免在正文中主动声明与 venue scope 无关。
- R10 的 extension statement：要求说明相对 ICLT 2026 conference paper 的新增内容，属于具体投稿版本和出版规范，后续按目标 venue 的重复投稿与扩展论文政策处理。
- R19 的主文与 supplementary PDF 必须作为两个文件提交，属于具体会议的投稿格式，不纳入长期 reproducibility 计划。长期要求是明确主文与补充材料边界，并确保两者中的代码、数据和指标可以追踪。

## 汇总执行路线

### P0：先修复证据有效性

1. 建立 development set 与 held-out set。held-out set 不能参与规则调优、schema 调整、阈值选择或失败案例筛选。
2. 设计独立 checker，分离生成规则与评价规则，并将内部一致性和外部有效性分开报告。
3. 完成至少三组 compiler replay 的实际针织验证，其中一组包含 split/tuck pairs。记录实物偏差和失败过程。
4. 重做 repair challenge。优先使用已有真实网格或历史交付图样，使用独立扰动器，保留不可达缺陷，按 defect class 报告结果。
5. 将 97.2% 解析准确率拆成 explicit-only accuracy、default rate 和 per-field breakdown。

### P1：补足用户和方法价值证据

1. 进行 10–15 人的 designer editing study，报告 task completion、intended-change success、unintended-change rate 和 SUS。
2. 在同一研究或独立子实验中比较 hierarchical 与 flat 表示的完成时间、错误率和返工次数。
3. 将 compliance–texture trade-off 按 texture family、edit type 和 action transition 分层，并通过 repair ablation 分析损失来源。
4. 增加非同构 baseline 和成本指标，包括 runtime、repair-pass 数、cell churn 和 human-edit count。

### P2：扩大范围并明确边界

1. 进行多种网格尺寸的规模基准，报告最大成功网格、runtime、memory 和失败原因。
2. 明确 transfer、bed、gauge、label vocabulary 和 effect–shape library 的覆盖范围。
3. 删除或重新定义不可触发的 H3，并从 validity denominator 中排除死规则，或提供可触发样例。
4. 将 upstream 用户层和 downstream 工业层分开叙述。工厂案例只作为下游 feasibility evidence。

### P3：统一比较、写作和复现

1. 增加 KnitKit、KnitScape、knitout、knitting skeletons 等系统的功能维度比较表，并说明哪些系统无法直接实验比较。
2. 统一 KnitForge、PatternPlan、action map 和 machine program 的命名与层级关系。
3. 在摘要中明确 action map 不能直接驱动设备，生成 machine program 需要 map-to-program conversion workflow。
4. 为 TAP、Region-IoU、group completeness 和 action-transition strength 补充直观含义、范围和边界说明。
5. 按“每个 evaluation question 一张 primary table”的原则压缩主文，把其余 ablations 和 stress tests 放入补充材料。
6. 重绘 Figure 1，增加箭头图例并使 caption 自包含。
7. 提供匿名只读 repository snapshot、逐 case records、指标脚本、环境说明和保密材料清单。

### P4：目标 venue 适配

- 根据目标 venue 重新调整标题、摘要、贡献和实验重点。TCE 的消费电子设备部署要求、extension statement 和 PDF 文件拆分不作为长期科研计划，但投稿前需要单独核对。

## 汇总后的论文主张边界

- 可以主张系统提供可编辑、可检查、可追踪的 knitwear action-map workflow，前提是完成独立验证和用户任务研究。
- 只有完成实际针织验证后，才适合继续使用 manufacturable 或 machine-ready 等强表述。
- 不能用内部规则通过率代表外部有效性，不能用历史工厂案例代表消费者或设计师收益，也不能用 library 内回归代表泛化性能。

## R7 补充执行项

- 建立规模基准，至少测试多个边长或长宽组合，记录最大成功网格、编译时间、修复时间、内存占用和失败原因。报告 runtime 随 cell 数量、label 数量和规则数量的变化，必要时给出经验复杂度曲线。
- 明确当前支持的 transfer 范围、bed 范围、gauge 范围和 label vocabulary。若暂不支持 multi-gauge 或更大 transfer，应收缩标题和摘要中的一般性表述。
- 对 114 个 effect–shape entries 给出 effect 类型、shape 类型、组合数量和未覆盖结构的统计，不能只报告总条目数。
- 检查 H3 是否在任何合法输入上能够触发。如果确实不可达，应从 hard-rule validity denominator 中删除，或重新定义为具有可观察触发条件的规则并增加专门测试样例。
- 对删除、重定义或保留 H3 分别报告 validity 结果，避免死规则人为提高通过率。

## R8 补充执行项

- 招募未参与规则库设计、没有查看 effect–shape library 的针织人员编写 held-out descriptions。记录其背景、编写流程和是否接受过系统培训。
- 在生成和编译前冻结 held-out suite，避免根据失败案例修改样本后重新评估。保存原始描述、作者信息、时间戳和版本哈希。
- 预先固定 endpoints、评分规则、缺失值处理、失败定义和统计分析方式。预注册文件可以放在仓库的实验目录，并在论文中引用 commit hash。
- 以 description/case 为统计单位，报告每个 case 的 parsing、compilation、validity、repair 和 physical review 结果。提供失败案例清单和失败原因，而不是只报告 pooled cell/group counts。
- 使用 case-level confidence interval、bootstrap 或 binomial interval。若样本量很小，报告每个 case 的完整结果和效应范围，不把 cell 数量当作独立样本数。
- 将作者自建的 36 designs 标记为 development or regression set，与 held-out suite 分开。禁止用 development set 的 pooled success rate 代表泛化性能。
- 如果无法找到外部针织人员，应明确说明 held-out suite 无法完成，并收缩泛化结论，不能把 library 内回归结果表述为 population performance。
- held-out library 在最终评估前不得用于规则调优、semantic schema 调整、阈值选择或失败案例筛选。所有调整必须在 development set 完成，并记录冻结时间和版本哈希。
- 在 held-out 上复现同一组 primary metrics，单独报告相对 development set 的降幅、失败案例和每个 case 的结果。性能下降本身应作为泛化发现保留，不能用重新调参后的结果替代。

## R10 补充执行项

- 明确 KnitForge 与 PatternPlan 的层级关系。全文只保留一个主系统名称，并在首次出现时定义另一个名称是产品、模块、表示或编译器，之后按固定规则使用。
- 建立术语表，检查标题、摘要、图表、章节标题、代码仓库和补充材料中的名称是否一致。
- 将所有限制性说明集中到一个 limitations section。正文首次出现时只保留理解结果所必需的一句，避免每个贡献段落重复“not claimed”“does not equate”等防御性表述。
- 压缩主文到读者能够核查关键表格和实验协议的长度。把完整日志、额外案例和逐单元结果移入补充材料，并在主文保留汇总表、统计单位、误差范围和失败案例。
- 对每条核心 claim 建立 claim–evidence 对照表，确认主文中每个结论都能在对应实验、图表或代码中找到直接证据。
- 采用统一的主文组织规则：每个 evaluation question 只保留一张 primary table，并在表后用一至两句话写出结论。其余 ablations、stress tests、逐案例结果和完整统计表全部放入 supplementary material。
- 按该规则检查三个 evaluation questions，确保每个问题恰好有一个 main-table result，避免同一问题在正文中分散多个表格。

## R11 补充执行项

- 在引言中明确 upstream layer 面向普通用户和设计导向创作者，核心价值是可编辑、可检查的中间表示和设计修改流程。
- 明确 downstream layer 面向工厂或针织专业人员，核心价值是将 action map 转换为机器程序或生产准备数据，并说明该层需要的额外工具、专业判断和人工步骤。
- 将五个历史工厂案例放在 downstream feasibility 小节，只用于说明工业流程中的接口可行性，不把它们当作普通用户收益、designer benefit 或独立 preview-quality 证据。
- 为 upstream 和 downstream 分别建立 claim–evidence 表，避免用下游案例支持上游用户价值，也避免用界面功能直接推断用户效率提升。
- 如果没有用户研究，使用“supports”“enables inspection”等机制性表述，避免使用需要实证支持的“improves designer productivity”或“benefits consumers”。
- 在摘要中明确写出 action map 是供检查、编辑和后续转换的中间表示，不能直接驱动针织设备。说明生成机器程序还需要专业的 map-to-program conversion workflow。
- 全文固定使用 action map、machine program 和 map-to-program conversion 三个术语，检查摘要、引言、图注、结论和补充材料，避免将 action map 写成 executable program。

## R12 补充执行项

- 设计 10–15 名参与者的编辑任务研究。每名参与者对若干初始设计提出或执行 edit instruction，由系统应用修改后，参与者判断目标变化是否发生，以及是否出现非预期变化。
- 预先定义 task completion、intended-change success、unintended-change rate、返工次数和停止条件。报告参与者数量、背景、培训、任务顺序和完整 protocol。
- 采用标准 usability questionnaire，例如 SUS，并报告总分、分布和缺失值处理方式。若参与者不是专业设计师，应明确其结果只代表目标用户的代理群体。
- 将 R4 的 hierarchy-versus-flat comparison 作为该研究中的独立条件或独立子实验，避免把两个问题混成一个总体分数。
- 如果研究确实不可行，limitations section 需要说明具体原因，并逐项论证 offline locality、recall 和 retention 如何代理 intended-change success 与 unintended-change rate，不能只写“future work”。

## R13 补充执行项

- 为 KnitKit、KnitScape、knitout、knitting skeletons、Plan-Grid、LLM-Direct 和 text-to-image diagnostics 建立统一比较表。
- 至少比较 input modality、output granularity、可编辑对象、是否检查 process rules、非专家是否可使用 interface 五个维度。
- 对每个系统注明证据来源、版本或论文年份，避免把不同层级的工具当成同类算法比较。
- 如果输出类型、输入接口或目标任务不一致，明确标注“无法进行直接实验比较”，并说明保留该系统作为功能或工作流参照的理由。
- 将能够复现且输出类型相容的系统列入实验基线候选，将仅能做功能定位的系统保留在 related-work comparison table 中。
- 在实验章节解释 Plan-Grid 家族与外部系统的比较关系，避免只在 Section II 讨论外部工作、实验中完全消失。

## R14 补充执行项

- 对 TAP、Region-IoU、group completeness 和 action-transition strength score，分别在主文写出高值和低值对应的实际设计或编织现象。
- 对每个指标说明数值范围、是否存在经验可接受区间，以及该区间来自人工标注、任务要求、历史样本还是仅用于相对比较。没有外部依据时，不要虚构 universal threshold。
- 对每个指标写明边界，例如无法反映物理可制造性、无法判断语义意图、对网格尺寸或类别不平衡敏感，或无法区分合法但不同的输出。
- 在主文保留一句定义、直观解释和边界说明，详细公式推导、证明和额外例子放入补充材料。
- 增加一个小型数值示例或可视化，让读者能理解 0.71 这类数值在具体网格和编辑任务中代表什么。

## R16 补充执行项

- 按 texture family 报告 retention、compliance 和 intent fidelity，列出每类的样本量、均值、离散程度和失败案例。
- 按 edit type 报告纹理损失，例如局部修改、周期修改、group 修改、scope 修改和 split/tuck 相关修改。
- 对关键 action transitions 统计发生频率、平均 retention loss 和违规修复次数，定位损失是否集中在少数 transition。
- 通过 repair operator ablation、不同 repair ordering 或不执行 repair 的对照，区分 legality checking 本身造成的损失与当前 repair operator 引入的损失。
- 如果约束检查本身会不可避免地改变纹理，应明确说明这是 legality–appearance trade-off，并报告代价分布。如果替代 repair operator 能降低损失，则应将问题归因于当前修复策略，而不是规则合法性本身。
- 在主文增加 trade-off 图或分组表，避免只给总体 retention 平均值。

## R18 补充执行项

- 按印刷尺寸检查 Figure 1，减少每个 panel 的模块数量，拆分过密流程或将次要细节移到补充图。
- 统一并放大字体、节点标签和关键注释，确保缩印后仍可辨认。
- 为箭头建立图例，明确区分 data flow、constraint relation、feedback/repair 和 optional path。不同箭头类型应有稳定的线型、颜色或箭头头部，并考虑灰度打印可读性。
- 让 caption 自包含，至少说明输入、解析、编译、检查、修复、编辑和输出的顺序，以及每类箭头的含义。读者只看图和图注时应能理解工作流。
- 检查图中术语与正文的 action map、machine program、PatternPlan 和 KnitForge 命名保持一致。

## R19 补充执行项

- 在评审阶段提供匿名、只读、固定版本的 repository snapshot，至少包含 semantic-parsing inputs、每个 case 的中间结果和最终结果、配置文件、随机种子、环境说明以及计算主文指标的脚本。
- 为每个报告数字提供从原始输入到最终表格的可追踪路径，明确文件名、脚本入口和运行命令。
- 提供脱敏后的 per-case records。涉及合作方机密的字段可替换为稳定匿名 ID、区间值或结构化摘要，但要保持指标可复算。
- 单独列出因 partner confidentiality withheld 的 artefacts，并说明无法公开的原因、对复现造成的影响和可提供的替代证据，例如 hash、统计摘要、脱敏样例或审计脚本。
- 固定依赖版本、操作系统、模型配置和数据版本，提供一键运行或最小复现实验说明。

## 待核查材料

- 检查代码是否能导出每个编译样本的运行时间、修复轮数、网格差异和人工编辑记录。
- 核查 Table I 中 Final event compiler 与 CSP-Scope+Group 是否确实调用了相同的投影实现，以及两者是否仅在命名上不同。
- 检查 H1–H8、C1–C3 和 final guard 是否直接复用编译器规则对象、验证函数或生成过程中的中间状态。
- 确认是否能获得不参与规则库设计的针织技术人员或具备针织知识的评审者。若不能，优先采用独立实现的 checker，并在局限性中说明其边界。
- 核查当前是否具备针织机、手工针织或可执行编织指令的实验条件，至少完成三个 replay。重点确认 split/tuck pairs 的指令能否映射到实际设备或人工操作。









### R1 编译器 v4 复测

已完成边框预留、邻域调度、波浪补全、C1 补偿及回退。原始 200 例联合通过由 120 增至 156，主体匹配率 94.91%。44 例仍有 C1。详见 outputs/runs/r1_200/report.md。独立意图评估仍待完成。

### R1 编译器 v5 配对复测

- [x] 同列多段 C1 整列验证与回退。原 200 例和新增开发 200 例均通过，最后 200 例参数留出集联合通过从 136 提至 200，主体事件匹配率保持 95.71%。64 例共改变 474 格底针方向，可能使轮廓相连。详见 outputs/runs/r1_v5/report.md。
- [x] R1 离线收尾。原 200 例主表与 200 例 hold 末端修复分开报告。独立最少改格 CP-SAT 和批量 v5 逐格一致，平均分别为 7.12 和 10.13 毫秒。已复核改格与连通性并完成干净归档回放。见 [报告及英文审稿回复草稿](../outputs/runs/r1_close/report.md)。
- [ ] 64 对图的真人盲评未开展。局部最优不能外推为完整编译器优于 CSP-Scope+Group。

### R1 系统级主实验

- [x] 单一 KnitForge 配置对五条基线，200 个已有固定方案共 1200 次输出。联合通过 200/200，最高基线 95/200。已补充 CSP-Scope+Group 共享末端补偿检查、双参照保留率和耗时。正文优先采用[系统对照表](../outputs/runs/r1_system/report.md)，局部修复对照用于补充材料。
- [x] R1 [跨模板验证](../outputs/runs/r1_cross/report.md)。新增五类布局共 200 例，六种方法共 1200 张网格。KnitForge 联合通过 200/200，同时各主体均命中 175/200。真人盲评仍待开展。
