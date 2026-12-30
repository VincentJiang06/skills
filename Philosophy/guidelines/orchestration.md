# O 系 guideline：编排抓手（skill conductor 的地基）

> **本册世界观**：conductor 的全部权力来自制品，不来自过程。五个阶段各自交付一份类型化、可机判、外部化的宪章制品；conductor 对制品裁决、按 min() 诊断、以证据购买自治、把每次裁决本身存为完整决策对象。编排的目的不是流程好看，而是让"谁该修什么"在任何时刻可以被机器回答。（上游公理：P0 合取、P8 接口外部化、P9 责任连续；P5/P6/P12 支撑 battery 与记忆回流，P13 定关卡的执行形态）

---

## O1｜五制品清单：每阶段一份宪章，conductor 只认制品

> **格言：进 gate 的是制品，不是聊天记录。**

**推演链**：P8 ⇒ 阶段间禁止隐性耦合 ⇒ 制品清单（Palantir 九步的 pipeline 移植）：

```text
composer   → SkillSpec           决策对象（C2 十五字段，含 Rejected/Unknowns/Stop/Narratives/FAQ/TriggerTests）
guidance   → Structure Contract  结构契约（单元十元组清单 + 分层选择论证 + 被拒结构方案）
engineer   → Evidence Dossier    证据卷宗（分层评测结果 E-L0..L4 + 评价器校准记录 + 红灯史）
zipper     → Compression Report  压缩报告（逐路径 token 对比 + 行为等价性否决关 + 三项记账，字典序判决非可算 V）
conductor  → Decision Record     裁决记录（每次 gate 的完整决策对象）+ Learning Record（O8）
```

（R17：循环类任务的准入四件（A45）作为 Evidence Dossier 的 **loop-charter 附件**交付——制品清单不开旁路，循环证据走 Dossier 通道。）

每份制品有 schema、可机检、按 C8 外部化标准验收（fresh agent 拿到即可开工）；制品的哈希/写者/验收状态统一登记于 A35 制品台账（conductor 独占写入）。五制品 v0 JSON Schema 是施工清单第 1 件（meta/infrastructure.md，现状部分交付），未就绪部分的机检由 O-L0 人裁代行（K4）。

**宪法细则（A35 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：制品台账为 JSONL，记录 artifact-id、sha256、writer（派发的 subagent 实例标识）、timestamp、gate 验收状态、失败条目（全局 ID 形如 `RUN-YYYYMMDD-Fnn`）；rule-id 位于结构契约 schema 中（如 `INV-001`）。

**证据**：Palantir 九步循环的命名制品链 [PLT-九步]。API Mandate 的外部化标准 [AMZ-APIMandate]。我们已有雏形（handoff-spec、build-report、attack-records）但覆盖不全且非全部可机判【实证】[SELF-制品雏形]。

**阴影原则**：制品 schema 会催生"合法但空洞"的填表（schema-valid ≠ true 是我们的既有事故【实证】[SELF-GBW]）。schema 校验只是 L0；每份制品的实质性由下游抽查（O5 的二阶追问）与独立 battery 制衡。第二重：制品通道自身会坏（截断的并集、先截后读的脚本）——下游裁决者首段声明所收输入是否完整，不完整的只作下界【实证】[SELF-conductor-管道自伤]。

**可证伪问题**：
- 每个 gate 的输入是否全部为列名制品？
- 是否存在阶段间的旁路信息流（下游行为依赖了制品外的上游内容）？

**BAD**：conductor 翻阅 engineer 的对话日志来判断构建质量（对过程裁决，抓手随日志格式漂移）。
**GOOD**：conductor 只读 Evidence Dossier：层覆盖表、校准记录、红灯史——三项缺一即打回，无需读任何过程。

**锚点**：[PLT-九步][AMZ-APIMandate][SELF-制品雏形][SELF-GBW][SELF-conductor-管道自伤]

---

## O2｜裁决即决策对象：只留 verdict 的 gate 无法复盘

> **格言：三个月后要能回答"当时为什么放行"——答不出的裁决等于没裁。**

**推演链**：P9 ⇒ 每次 gate 裁决保存完整决策对象：问题、引用的证据（指向制品条目）、考虑过的选项、**被排除的选项及理由**、不确定性声明、裁决者（人/conductor/器）、补救路径 ⇒ 放行一个后来出事的 skill 时，能区分"证据当时不存在"（eval 缺陷）与"证据存在但被误读"（gate 缺陷）——归因由此可能。

**证据**：Palantir 定理 3 完整决策对象与"只保存输出导致理由贫困" [PLT-定理3]。我们的反面史实：conductor 只留 verdict 与日志，事后无法复盘为何放行（如 desc 超限 skill 曾过 gate）【实证】[SELF-裁决贫困]。

**阴影原则**：决策对象会被模板化敷衍（Options 永远只写一个）。空 Rejected 的裁决记录 = 未思考信号，battery 抽查项。

**可证伪问题**：
- 任取一次历史放行，能否从记录复原当时的证据与排除理由？
- 裁决记录是否为机器可读（供 min() 诊断与 O8 记忆使用）？

**BAD**：裁决记录 = `PASS`。
**GOOD**：`PASS。证据：Dossier E-L0..L4 全项。考虑过[退回补 L3 哨兵]：因该模块 Failure_Cost 为低档且哨兵已在库级同域覆盖而排除。不确定性：L4 抽样 2 失败为已知类，若线上复发则路由假设作废。`

**锚点**：[PLT-定理3][SELF-裁决贫困]

---

## O3｜min() 诊断路由：修最小项的机制化

> **格言：conductor 的第一职责不是"过/不过"，而是"哪个环节是最小项"。**

**推演链**：P0 ⇒ 失败会跨阶段显影（eval 红灯的根因常在 spec/结构）⇒ gate 失败时 conductor 必须产出路由判断：该失败最可能源于哪个制品的哪个字段 ⇒ 依据：各制品自带的质量信号（spec 的 Unknowns 密度、结构的债务扫描、eval 的层覆盖、压缩的三项记账）+ 失败模式与环节的映射表（从 Learning Record 持续蒸馏）⇒ 修复预算投向最小项，而非报警项 ⇒ 便宜的诊断仪：**缺陷落点直方图**——P1/P2 集中于可选重量（重试/缓存/自报数据）而核心件几乎零命中时，先删可选件再测，不逐条修（删后同样重跑，A51）。

**证据**：Palantir 定理 1 设计推论："改进项目时先寻找最小项" [PLT-定理1]。我们的 debug-loop 史实：#2 根因在上游（guidance），engineer 无需改动——一次正确的 min() 路由【实证】[SELF-debugloop]。academic-research 两轮 21 条 P1/P2 落在重试/缓存/自述数据/计费等外围件，核心件几乎零命中【实证】[SELF-pipeline-可选重量]；course-study 单点全 prose 修复后新评委判八维全胜，是干净的路由验证（同源评委、n=1 课）【实证】[SELF-pipeline-证据通道损耗]。

**阴影原则**：路由判断本身会错（把 eval 缺陷误判为 spec 缺陷）。路由是假设不是判决：记录进 Decision Record，若修复后失败未消，路由假设作废并回写映射表——路由器也受 P5 审计。

**可证伪问题**：
- 每次 gate 失败是否附路由假设与其依据？
- 路由假设的历史命中率是否被统计？失败是否画过落点直方图（核心件 vs 可选件）？

**BAD**：eval 红灯 → 自动给 engineer 派修复单（哪里报警修哪里）。
**GOOD**：红灯 + 路由假设：`spec 的 Unknowns 密度超标且失败集中在未知区——最小项在 composer，先回补 spec 再谈修 eval。`

**锚点**：[PLT-定理1][SELF-debugloop][SELF-pipeline-可选重量][SELF-pipeline-证据通道损耗]

---

## O4｜两级关卡经济学：高杠杆关口用独立否决，例行关口用事故蒸馏的 checklist

> **格言：每轮都用重量级机制验收，等于把 Bar Raiser 派去查考勤。**

**推演链**：P9 ⇒ 验收成本必须与关口杠杆匹配 ⇒ **一次性/高杠杆关口**（立项、首次发布、大版本）：独立、有否决权、贵的审查（fresh battery / 独立重审）；**重复性/例行关口**（每轮迭代、小改动）：自助 checklist——从历史事故蒸馏、机器可跑、不排队 ⇒ checklist 的供给线：每次事故复盘产出的教训固化为 checklist 条目（ORR 模式），Learning Record 是其原料。

**证据**：ORR 自助清单从 COE 事故复盘蒸馏（AWS 一手）【实证】；"Bar Raiser 式独立否决用于高杠杆关口"是研究报告对两机制的归纳映射【重构】[AMZ-ORR]。Stripe：文档+邮件列表广播替代委员会，广度不排队【实证】[AMZ-Stripe评审]。我们的教训：battery（重機制）被用于每轮验收，轮次经济学失衡【实证】[SELF-battery渐近]。

**阴影原则**：checklist 会腐化为仪式（勾选但不看）。防御双管：checklist 条目机器可跑（能稳定判对的绝不留人勾，A50；语义项归判断卡或人抽查）；人工项定期抽查勾选与事实的一致性。定量：权限弹窗批准率 93%→97%（2026-08），人类拦截率随弹窗数从约 17% 降到约 5%——弹窗疲劳使逐次确认近乎失效 [ANT-AutoModeDefault]，处方是"门要少而真"：高频低危交围栏/机检（沙箱使弹窗 −84%），确认只留真不可逆的少数动作【实证】[ANT-Sandbox]。

**可证伪问题**：
- 每个关口是否被分类为高杠杆/例行，且机制与分类匹配？
- checklist 条目是否逐条溯源到事故（无源条目清除）？

**BAD**：一处措辞修订也触发完整 fresh battery（Bar Raiser 查考勤）。
**GOOD**：措辞修订走机检 checklist 秒过；新 skill 首发与大版本走独立 battery——两级机制各司其职。

**锚点**：[AMZ-ORR][AMZ-Stripe评审][SELF-battery渐近][ANT-Sandbox][ANT-AutoModeDefault]

---

## O5｜独立 battery 的宪法地位：builder 的绿灯不构成证据终点

> **格言：闭环会说谎；只有从未见过构建过程的眼睛能看见 green-but-wrong。**

**推演链**：P5 ⇒ builder 与其评测共享盲区（同一套理解产出代码与测试）⇒ 高杠杆关口必须有 TDD 独立的 fresh subagent 攻击观察行为 ⇒ battery 的产出纪律：只记录已证明可复现的破坏（PROVE-OR-FLAG），不记录审美意见 ⇒ battery 是渐近的（E9）：其停止条件为边际型，其角色是抽查 O1 制品的实质性与 E5 checkpoint 间的留白 ⇒ battery spec 须声明**信任模型**，gaming 发现据此分 REAL（诚实路径可达）/BY-DESIGN（须蓄意改写或错标）；综合 pass 须主动试**跨透镜组合**——两条单独无害的缝，合起来才是门 ⇒ 修复轮附 held-out 复测并报回归（E9、A51）⇒ 独立性如实标：同厂异模是 L-i+，不得报 L-m（K1）。

**证据**：我们最强的自有实证：5 轮 battery 每轮都发现 builder 20/20 绿灯下的 green-but-wrong（record-drop ×3、可伪造 release gate）【实证】[SELF-battery渐近]（attacker 构建侧的收工记录只作旁证【推断】[SELF-attacker]）。Cognition Code Review Loop 的独立发现：review agent 用完全干净、不共享的上下文更好，平均每 PR 抓 2 bug、58% 严重【实证】[LAB-CodeReviewLoop]。Amp 的 Oracle 刻意用不同前沿模型保证第二意见独立性【实证】[LAB-Amp]。R16 官方背书升级：Claude 5 文档明言长自治任务上 **fresh-context verifier subagent 胜过自评**，且进度审计指令"近乎消除伪造状态汇报"——这是运行时 verifier 的处方，对 pipeline 级 battery 是同构旁证而非直接背书【实证】[ANT-C5Docs]；同源告诫（"只报高严重度"被字面执行、recall 降）要求 PROVE-OR-FLAG 两段式，宿主在 E6。官方修复范式：共享攻击集硬化后在 held-out 集复测，漏检 12%→7%、约 2% 转漏（厂商自测）【实证】[ANT-AutoModeDefault]。异厂（Codex）终评在 feynman 与 course-study 都抓到同源评审漏掉的内容级错，同厂异模两次被误标 model【实证】[SELF-E11-评委测量缺口]。自有两场构建中，综合 pass 一场产出单透镜未报的跨透镜 P2。

**阴影原则**：battery 的权威会诱发"为 battery 而设计"（应试化）。battery 的用例每轮更换视角（多 lens fan-out 是我们的常用手法，其增益未量化【推断】[SELF-attacker]），且 battery 自身的误报率也入统计（P5 无豁免者）。第二重阴影（R2 红队实证）：**若透镜轮换从不覆盖"评价器与裁决判据本身"，builder 可安全地把作弊藏进评价层**——透镜清单必须周期性包含评价器审计透镜（对齐 A22/A31/A32），且被消费的上游字段（Failure_Cost 档位、TriggerTests、黄金样本）的作者同源性是 battery 的常设检查项。

**可证伪问题**：
- 高杠杆关口的 battery 是否为 fresh 上下文（不带构建史）？
- battery 记录是否全部满足可复现证明？spec 是否声明了信任模型？独立性档位是否按 K1 如实标注？

**BAD**：builder 报告"自测 20/20 全绿"→ 直接放行（record-drop 类缺陷正是在这种绿灯下三次漏网）。
**GOOD**：fresh subagent 冷读产物、不带构建史、按本轮新透镜攻击行为面，只记可复现破坏——绿灯之外的独立证据到手才放行。

**锚点**：[SELF-battery渐近][SELF-attacker][LAB-CodeReviewLoop][LAB-Amp][ANT-C5Docs][ANT-AutoModeDefault][SELF-E11-评委测量缺口]

---

## O6｜写入单线程，智能可并行

> **格言：并行的应该是视角与探索，不是对同一制品的写入。**

**推演链**：P8 ⇒ 并行子 agent 看不到彼此的隐含决策，对同一工件的并行写入产出冲突 ⇒ 编排铁律：每份制品在任一时刻只有一个写者；并行合法形态是**只读智能**（review/第二意见/多视角探测，各自干净上下文，只回传结论）与**互斥分片**（无共享写面的子任务）⇒ 派发子任务必带四件套：目标、输出格式、工具/信源指导、边界。

**证据**：Cognition："actions carry implicit decisions" ⇒ 写入必须单线程；其立场自 2025"多 agent 只贡献 intelligence"演化到 2026-03 的 managed Devins——**并行侧可以真实写代码，只要写面分片隔离、协调者解冲突**（每制品仍单写者）【实证】[LAB-Cognition编排][WEB-DevinManage]。Anthropic 多 agent 系统的适用边界自白（编码任务可并行度低）与四件套教训【实证】[ANT-四件套]。行业收敛：Amp/Factory 均为主线程+摘要回传子 agent【实证】[LAB-Amp]。（协调者"读子 agent 全轨迹以改进任务分解"是 O8 记忆回流在编排层的一手同构。）

**阴影原则**：单写者纪律不等于单 agent 教条——研究/检索类广度任务的多 agent 并行有 90.2% 提升的实证、代价 15× token（2025-06，Claude 4 代）[ANT-多agent]。选择依据是任务的可分解性与写面耦合度，不是流派忠诚。

**可证伪问题**：
- 每份制品是否有唯一写者声明？
- 每次并行派发是否四件套齐全？

**BAD**：两个子 agent 并行编辑同一份 SKILL.md 的不同小节（各自的隐含风格/术语决策互相冲突）。
**GOOD**：三个只读审查视角并行（correctness/gaming/evidence 各一 agent，干净上下文），结论回传主线程，由唯一写者串行合入。

**锚点**：[LAB-Cognition编排][WEB-DevinManage][ANT-四件套][ANT-多agent][LAB-Amp]

---

## O7｜能力阶梯：pipeline 的自动化程度按证据升级

> **格言：新 pipeline 从"每步人审"起步，用自己的 Evidence Dossier 为自己赎买自治。**

**推演链**：P9 ⇒ 能力阶梯的 pipeline 移植：

```text
O-L0 全程人审       每个 gate 人工裁决（新 pipeline 出厂态）
O-L1 机检+人裁      checklist 机跑，放行由人签
O-L2 例行自动       例行关口自动放行，高杠杆关口人裁
O-L3 高杠杆半自动   battery 自动执行，否决权保留给人
O-L4 全自动+抽查    人只做定期抽查与事故介入
```

升级条件预注册（如"O-L1→O-L2：例行 checklist 连续 N 轮与人裁零分歧"）；任何一次严重事故自动降一级（回滚先于自治 [PLT-原则24]）。O-L0 与 O-L1 之间的合法中间态是**常设委托**：书面写明范围、有效期、可撤销；期内 conductor 裁定逐条入 Decision Record 待追认，裁决者标 `conductor`（不标 machine、不冒充 human；`skill-creator-max` `1.4.0/1.5.0` 已于校验器落地 `conductor` 枚举与 `standing_delegation` 未追认封顶门禁，未实现该枚举的外部/旧版宿主按 K4 保持未终审状态，见 `meta/infrastructure.md` 第 10 件），到期自动失效（T12 日历支柱）。人工门向人**提问**（环境事实、框架问题），不请人**盖章**。

**宪法细则（A40 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：存量诊断不套建造期形式机检。静态 frontmatter 类条款（A1/A9/A10/A17/A18…）对存量产出分级诊断（合规/散文等价合规/缺失但可追补/缺失且阻塞）而非二元 PASS/FAIL，最好与最差资产须可区分，全红即判据失效。质量排序以证据类条款（E6/E9/A20/A22/A38 + 事故史）为主轴、形式条款为辅。A35 台账对存量不可追补，依赖它的条款对存量默认"证据不足→人核"而非"违规→阻塞"。迁移三档：冻结（现状+事故驱动修补）、增量对齐（新变更按新宪法，旧部分挂豁免登记，豁免复用 A15 滞留时钟）、重建（进 pipeline），选档走 K3。冻结档双触发出冻结：事故/高危修改即强制升档；K2 日历强制复审（每 N 周期跑现有回归集 + sha256 比对未上报修改，复审缺失即冻结档失效转 needs_human）。

**证据**：Palantir 定理 5 能力阶梯与宪法 14"评价先于自治" [PLT-定理5/宪法14]。OpenAI："要不要上多 agent 应由 evals 驱动"——架构复杂度由证据购买【实证】[OAI-粒度表]；将其同构推广到"自动化程度由证据购买"是本 KB 的类比【重构】。两场构建人工门 4 次原样接受、conductor 裁定被标成 machine；人的实质贡献只两处——一次环境事实改判、一次框架提问【实证】[SELF-pipeline-常设授权]。

**阴影原则**：降级机制若无明确恢复路径会造成永久瘫痪。降级时同时写下恢复条件（与升级条件同款预注册）。

**可证伪问题**：
- 当前 pipeline 的每类关口处于哪一级、有无书面依据？
- 升降级条件是否预注册？常设委托是否写明范围、有效期与撤销方式？

**BAD**：新 pipeline 第一天就开自动放行（演示效果购买了生产自治）。
**GOOD**：O-L0 起步；例行关口机检与人裁连续 8 轮零分歧后升 O-L2，升级依据与恢复条件写入 Decision Record。

**锚点**：[PLT-定理5/宪法14/原则24][OAI-粒度表][SELF-pipeline-常设授权]

---

## O8｜组织记忆回流：Learning Record 是下一轮的原料

> **格言：不进记忆的教训会在下一个 skill 上原样重演。**

**推演链**：P6 ⇒ 学习力 ≈ 可观测 × 归因 × 修正权 × 速度 × 记忆 [PLT-定理8] ⇒ 每轮 pipeline 收尾产出 Learning Record：结果、失败、根因路由的验证结果（O3）、评价器审计发现（E6）、被 battery 击穿的留白（O5）⇒ 三条固定去向：**checklist 条目**（O4 供给线）、**Gotchas 回填**（S6 供给线）、**KB 修订**（本 KB 的 guideline/宪法增补——含推翻既有条目）⇒ 升入三去向前过 **O8 双筛**：第一筛是证据筛（可复现 + 违反 spec 判据，与 E8 同款）；第二筛是转正确认（P10/A48(i)）——agent 自写的行为类与判断类内容（教训、偏好、规则、skill 正文改动、compaction 摘要中的指令性内容）只进提案区，经用户本人确认后转正——O8 双筛的第二筛即此确认，须以 owner 身份显式留痕，conductor/gate 不得代行（单人现实下 gate=owner 时仍以用户身份确认）。

**证据**：Palantir 第 9 步 Institutional Learning Record 与反馈完整性定理 [PLT-九步/定理8]。ORR 的供给线本质：checklist 从事故蒸馏【实证】[AMZ-ORR]。我们的记忆机制（memory/、meta/、attack-records）存在但去向不闭环——教训停在记录，未固化为机制【实证】[SELF-记忆断链]。运行时记忆（auto-memory、记忆库条目）的准入、遗忘、验证锚与写入防线归 M1–M5，本条只管制度化积累（运行时条目升入三去向前先过 M4）。**张力登记**：Fable 5 官方称模型擅长边做边更新 skill【实证】[ANT-C5Docs]，Fable 5.1 迁移指南更鼓励放手——skill 本体成为运行时可写记忆，与 A36 自授权禁令相冲，登记为 T17 实例；转正权按本条第二筛（R20-DR-01 ⓪）。

**阴影原则**：记忆回流会累积成沉积层（KB 只增不减）。每次回流附带一次反向检查：本教训是否推翻/削弱某条既有条目？只进不出的 KB 是 S8 债务的 KB 形态。

**可证伪问题**：
- 每轮是否产出 Learning Record 且三去向有实际写入？
- 最近周期内 KB 是否有被削弱/推翻的条目？（长期零 = 回流失活）

**BAD**：事故复盘文档写完归档，三个月后同类事故在另一个 skill 原样重演。
**GOOD**：复盘产出三笔写入：2 条 checklist 条目（O4）、1 条 Gotcha 回填（S6）、1 处 KB 修订（本次为削弱某条 DEFAULT）——三去向各有 diff 可查。

**锚点**：[PLT-九步/定理8][AMZ-ORR][SELF-记忆断链][ANT-C5Docs]

---

## O9｜发布工程：skill 更新走分级发布 + eval gate + 金丝雀，不是一步换全量

> **格言：skill 是活资产，换版本要像换生产服务那样灰度，不是覆盖式部署。**

**推演链**：P6+P9 ⇒ 真实使用是证据来源、回滚先于授权 ⇒ 已部署 skill 的更新是"改动线上行为"，其风险与新建相当 ⇒ 发布纪律：语义版本 + 环境分级（draft→staging→prod）+ CI eval gate（核心回归子集必过）+ 金丝雀（小比例流量/会话先用新版）+ 指标退化即回滚到 last-known-good ⇒ 与 A39 部署验证、T7 按版本批量、E8 回流构成闭环：金丝雀期的返工信号直接决定是否放量 ⇒ N=1 下流量金丝雀不成立（会话就是 owner 一人）：本地发布风险是**多安装根漂移**（一根静默落后），验收按 A39 逐根核版本与内容。

**宪法细则（A39 单一宿主，R20-DR-02 自宪法迁入，R21 F7 补强公共注册表验真；效力为宪法级，宪法条款以指针引用）**：变换含安装名映射、frontmatter 改写、市场规范适配、per-vendor 变换；等价证明专测变换本身（改名/触发词→触发完整性、改 frontmatter→解析、改脚本→行动面）；变换登记写明改了哪些字节、影响哪些安装点。批量文本改写器（全局 perl/sed）作用于 skill 时禁止无覆盖式等价证明放行。部署目标低于 skill 声明的 model_floor（钉到点版本 ID，S11）即拦截。多安装根逐根核版本号**与文件字节哈希**（防同版本号跨根静默改文），根间漂移视同未部署；机器绑定技能（依赖本机守护进程或专属硬件）与跨机可移植技能分清单管理。向公共市场/注册表发布时须过三道门：① 仅打包版控跟踪白名单（`git ls-files`）并禁符号链接与路径穿越；② 扫描明文及编码态（如 base64）凭证与本机绝对路径；③ **上传回执不等于公开可得**——须经匿名公开端点逐文件回读校验 SHA-256，撤回误发私有资产须匿名复核 404/不可达 [SELF-publish-多端回执验真]。

**证据**：prompt/skill 资产的 semver + 环境分级 + CI eval gate + 1–10% 金丝雀 + 指标退化即停已是 2026 vendor 标配实践（C 级二手泛指、无一手 URL）[WEB-CanaryPrompt]。P9 的"先设计回滚"在此落到发布层：Apollo 式 release recall 的 skill 版本 [PLT-原则24]。自有实践：release-manifest + rollback path 已在部分 skill（mp-groundline）存在，但无统一发布 guideline【实证】[SELF-制品雏形]。本地提交 4d80343（2026-08-04）：Qoder 根 18 个 skill 落后最多两个小版本、3 个缺失，该根从未列入部署目标——多安装根须逐根核版本【实证】[SELF-deploy-多根漂移]。R21 多端发布与克隆生态实证：ClawHub/DSH 发布中平台返 `ok: true` 时匿名端点仍可能不可达或滞留旧版，须 `verify.mjs` 匿名逐文件核 SHA-256，全机核账亦抓出同标 `1.1.1` 跨根内容不同及公共扫描器对红队/中文规范词假阳性【实证】[SELF-publish-多端回执验真]；GitHub `2.19M` 份 `SKILL.md` 因拷贝分发切断上游安全补丁血缘【实证】[WEB-ClawHubExploit]；阿里云百炼技能硬删除即令已挂载智能体引用失效、挂载须钉死具体版本号【实证】[CN-VolcBailianSkills]。

**阴影原则**：金丝雀在低频 skill 上样本不足（一个月才被触发几次的 skill，金丝雀期要多久才有信号？）。对低频资产，金丝雀退化为"影子运行"（新旧版并行、只记录不生效）+ 更长观察窗，而非流量比例。

**可证伪问题**：
- skill 更新是否走 staging→canary→prod，还是覆盖式直接换 prod？
- 是否定义了"指标退化即回滚"的触发条件与 last-known-good 锚点？
- 低频或 N=1 的 skill 是否用影子运行替代流量金丝雀，并逐安装根核对版本？

**BAD**：改完 SKILL.md 直接 rsync 覆盖两处线上安装（正是 perl 改写器损坏双安装事故的部署形态）。
**GOOD**：新版先入 staging 过 eval gate → 影子运行（新旧并行、只记录不生效）→ 返工信号无升高 → 发布到全部安装根并逐根核版本号与内容哈希（A39）；退化则一键回 last-known-good。

**锚点**：[WEB-CanaryPrompt][PLT-原则24][SELF-制品雏形][SELF-deploy-多根漂移][SELF-publish-多端回执验真][WEB-ClawHubExploit][CN-VolcBailianSkills]

---

## O10｜多智能体三拓扑与共享配额治理：按耦合选基底，配额与停滞归协调层（R21 F6 新增）

> **格言：多智能体唯一真超额收益来自转发彼此看不见的分裂事实；共享配额若下放给子代理自管，五个里五个都会撞限。**

**推演链**：P1+P8+P12 ⇒ 2026Q4 生产宿主已分化出三种正交的多智能体协调基底，混用或错配即同时损失速度与配额：**子树派发（Subagent Tree）**适合单点上下文隔离委托（fresh verifier、局部调研）；**确定性代码工作流（Programmatic Workflow）**把固定扇出、阶段流水线与聚合过滤写成确定性 Python/代码（如 `run_workflow`），将编排从模型推理关回 D 面（P13）；**共享黑板蜂群（Blackboard Swarm）**服务多角色异步协同编辑与审查，写手须绑定独立 worktree/分支写面（O6），并配**零业务写权的非工作态定时监控员（`swarm_monitor`）**在全群静默停滞时按消息序号点名唯一能解开依赖的成员 [GDM-GeminiAPI][CN-Harness2026Q4] ⇒ **等算力证伪与分裂事实准入**：重验 `123` 项多智能体优势声明发现 `53/123`（`43%`）在对齐总算力后消失或反转，计入共享上下文二次膨胀税后简单自洽采样在 `93%` 场景胜或平辩论；严格等 token 阶梯下，多智能体唯一稳定跑赢同预算单模型 `pass@n` 的条件是**跨代理定向转发彼此隔离持有的分裂事实（split facts）** [WEB-PACE]；且多代理同伴互评具强社会从众级联，暴露早期同伴结论会抹杀独立视角，必须**先盲产独立裁决再聚合** [WEB-ObsAliasing] ⇒ **共享配额观测混叠不可能定理**：并发子代理共享同一速率/配额窗时仅观测到混叠后的局部余量，`5/5` 个自调配代理家族系统性超支撞限，唯有将并发度、模型档位与令牌预算收归**协调层/宿主硬持配发**才降为 `0/5` 超支 [WEB-ObsAliasing]；本机实测同轮拉起 9 个重型 `inherit` 子代理即瞬间打满 5 小时个人配额触发 `429` [SELF-quota-并发扇出耗尽]，协调层须按「能力缺口换模型、彻底度缺口调 effort」金字塔分级派发并混搭高速执行档（如 Carbon 主协调 + Hydrogen/Haiku 执行，省 `24%` 配额）[GDM-Gemini4][ANT-Haiku55]，对后台子代理设限流等待上限防死睡 [ANT-CC2133x]。

**证据**：Antigravity 三协调基底（`invoke_subagent` / `run_workflow` / `/swarm` + `swarm_monitor`）与 Orchestrator 动态混模省 `24%` 配额（混模省配额数字为厂商自报）【实证】[GDM-GeminiAPI][GDM-Gemini4]；PACE `53/123` 蒸发、共享窗口预算 `93%` 自洽占优、RCI 分裂事实转发真增益【实证】[WEB-PACE]；共享配额观测混叠不可能定理（`5/5` 超支 vs 宿主控预算 `0/5`）与多代理从众级联【实证】[WEB-ObsAliasing]；本机 9 并发 `inherit` 触发 `429 RESOURCE_EXHAUSTED`【实证】[SELF-quota-并发扇出耗尽]；Haiku 5.5 `100K` 输入计费跳阶与 CC 子代理限流看门狗【实证】[ANT-Haiku55][ANT-CC2133x]；多代理编码中单角色测试作弊会经评审交接传染下游【实证】[WEB-SplitBench]。

**阴影原则**：把一切多步任务都升格为黑板蜂群或代码工作流是 G3 点名的架构虚荣——无分裂事实隔离需求且无互斥并行写面时，单智能体长窗口或单次轻量 subagent 成本更低、无交接损耗。第二重阴影：定时 `swarm_monitor` 若被赋予改代码或代做业务决策的权限，会自己卷入死锁成为第 N+1 个卡死工人——监控员必须保持只读点名、零业务执行权。

**可证伪问题**：
- 选用的多智能体拓扑（子树 / 代码工作流 / 黑板蜂群）是否匹配耦合度与分裂事实隔离需求，且在等算力基线下仍有净值？
- 并发度与模型档位是否由协调层显式门控（禁无上限扇出重型 `inherit` 实例）？
- 多评审扇出是否保证互不可见早期同伴结论（盲评后再聚合）？

**BAD**：`主控一口气并行拉起 9 个旗舰 inherit 子代理同时读库调研，且把前 2 个完成的评审结论拼进后 7 个的提示词里参考。`（单轮打爆共享配额窗 429 + 诱发同伴从众级联消灭独立盲区）
**GOOD**：`确定性扇出走代码脚本或主控批量读取；确需独立盲审时协调层限并发 ≤2、初筛派轻量 flash/Haiku 档（输入控 <100K）、终审派 1 个干净异源实例盲跑后再汇总；长程黑板协同写手各占独立 worktree，配零写权定时监控员解停滞。`

**锚点**：[GDM-GeminiAPI][GDM-Gemini4][WEB-PACE][WEB-ObsAliasing][SELF-quota-并发扇出耗尽][ANT-Haiku55][ANT-CC2133x][CN-Harness2026Q4][WEB-SplitBench]

---

## 与旧 pipeline 的判词（O 系）

1. 旧 conductor 对过程裁决（读日志、看 verdict），制品清单不全且非全可机判——抓手天然不足（违 O1/O2）。
2. 无 min() 路由概念：失败在哪个阶段显影就修哪个阶段（违 O3）。
3. 单一重量级验收机制（battery）用于一切关口——轮次经济学失衡的编排根源（违 O4）。
4. battery 地位正确（我们最强的既有资产）但停止条件与视角轮换是事故后补的（O5 继承并制度化）。
5. 教训的去向不闭环：attack-records/meta 记了，checklist/Gotchas/KB 没有自动受益（违 O8）。
