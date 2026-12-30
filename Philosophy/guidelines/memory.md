# M 系 guideline：记忆工程（agent memory engineering 的地基）

> **本册世界观**：记忆不是默认资产，是**有生命周期、有攻击面、会变成负债的持久状态**。三个通俗信念不成立：多存不等于多好——长时距上过期条目是错误主源、写入越积极越好攻破；记忆不只是崩溃恢复——官方同时当它是学习面（R20 订正）；写进去的毒指望不上事后清理。四件事（写入准入、验证锚、维护经济学、遗忘义务）都按**条目**执行。（上游公理：P6/P10/P12/P1，节点内另用 P5/P7/P8/P13）

---

## M1｜记忆的双身份：恢复与积累都合法，治理单位是条目

> **格言：问"该不该记"没有答案；问"这条丢了会怎样、凭什么信、何时删"才有。**

**推演链**：P12 ⇒ 状态外置（H3）跨会话延伸即记忆——**恢复**身份：memory tool 注入提示的核心是 "ASSUME INTERRUPTION" 与"做事前先看记忆目录" [ANT-MemoryTool] ⇒ **积累**身份同为官方明文：memory tool 发布文即称其跨会话积累知识库 [WEB-ContextEdit]；Claude 5 迁移指南处方"给它一个记忆面"（Give it a memory surface…notably better）[ANT-C51Docs]，并附格式（一课一文件、首行摘要、不存仓库或对话已记录之事、错了就删；Fable 5 提示页同文 [ANT-C5Docs]）；Managed Agents 记忆库以"学到的不丢"立项 [ANT-MAMemory] ⇒ 旧定量降格：context editing +29%、叠加 memory tool +39%（Sonnet 4.5 发布期的内部 agentic search 评测）[WEB-ContextEdit]，相减所得"记忆边际约一成 baseline"是本 KB 推演【重构】，不再作排序依据 ⇒ 治理单位改为**条目三件**：恢复价值（丢了下个会话会重做/做错什么）、验证锚（M4）、遗忘资格（何时作废，M2）；说不出三件的不入库 ⇒ 官方形态同向：不可变版本、read_only 在文件系统层强制、每 store 上限 10,000 条、推荐小而聚焦且满前先精简，并明言增量写入会累积重复、矛盾与过期条目 [ANT-MAMemory]。

**证据**：注入提示与文件形态【实证】[ANT-MemoryTool]；+29/+39 为无 benchmark 名的内部评测、型号原文未写明【实证】[WEB-ContextEdit]；记忆面处方与条目格式【实证】[ANT-C51Docs][ANT-C5Docs]；版本与容量纪律【实证】[ANT-MAMemory]；长上下文基线高度有竞争力、简单任务上记忆伤害性能【实证】[WEB-MemLiability]；Devin 95% memory 来自运行时纠错【实证·口述】[LAB-Devin]。

**阴影原则**：会改规则、可跨 skill 复用的教训仍走 O8 双筛去向（第二筛即用户本人确认），运行时只留指针。第二重阴影：官方称 Fable 5 善于边做边改 skill [ANT-C5Docs]，而运行时直写 skill 正文触及 A36"被治理对象不得自授权"——裁决（P10/A48(i)，R20-DR-01 ⓪）：所学落在 skill 写面外的学习文件，只进提案区，经用户本人确认后转正——O8 双筛的第二筛即此确认，须以 owner 身份显式留痕，conductor/gate 不得代行（单人现实下 gate=owner 时仍以用户身份确认）；张力登记于 T17。

**可证伪问题**：
- 每条记忆说得出三件吗？说不出的拒写了吗？
- 有无该过 O8 双筛的教训滞留在运行时记忆？

**BAD**：MEMORY.md 堆 40 条"最佳实践"，无一条说得出丢了会怎样、凭什么信、何时作废。
**GOOD**：一课一文件；每条带 `丢失后果｜锚｜作废条件`；可复用的两条经 O8 迁入 Gotchas。

**锚点**：[ANT-MemoryTool][WEB-ContextEdit][ANT-C5Docs][ANT-C51Docs][ANT-MAMemory][WEB-MemLiability][LAB-Devin]

---

## M2｜写入准入与遗忘：删被推翻与过期的，先合并再删，驱逐看依赖

> **格言：遗忘的对象是被推翻与过期的条目，不是存量——过期约定比没有更糟，按相似度删掉的前提会让下一步失败。**

**推演链**：P6+P1 ⇒ 时距从周拉到季度，主流记忆系统掉分 50–70%，64% 的推荐类错误来自未遗忘的过期记忆 [WEB-MemLiability]；过期约定文件比没有文件代价更高 [WEB-CoherenceDebt] ⇒ **写入准入**：Durable/Actionable/Explicit 三条合取 [OAI-MemLifecycle]，外加官方 recency trap 之问：它帮得到最近多数会话，还是只帮写它的那一次 [ANT-PromptAudit] ⇒ **遗忘**三种操作，只有前两种是义务：①被证伪/推翻/过期的**删**（一课一文件、错了就删——本册为唯一宿主；一手见迁移指南记忆面处方的格式段 [ANT-C51Docs]）；②冗余的**先合并再删**——合并同 workflow 的经验既降遗忘又提迁移 [WEB-LifeMem]；③**预算驱逐是要最小化的保真度成本**：上下文内全保留是准确率上限（44.0 vs 最佳驱逐 41.1），仅在最简单任务上驱逐反超 27% [WEB-EvictionCost] ⇒ 删除判据须看依赖：LRU 式机械判据 [ANT-MemoryTool] 与相似度只做候选筛——相似度驱逐会删掉弱相关的前提，一跳依赖规则使全链保留率 0.03→0.90 [WEB-EvictionCost]；终审"是否作废、谁以它为前提"属 L 面（P13）⇒ 坏遗忘另算：自演化在各通道侵蚀旧能力 [WEB-CapErosion]，不算履行义务 ⇒ 评测含时距压力臂与过期惩罚（加惩罚后排名翻转 [WEB-MemLiability]），无记忆臂显式禁用自动注入的记忆（铁律 6① 的记忆版【推断】）。

**证据**：【实证】[WEB-MemLiability][WEB-CoherenceDebt]；三条准入（B 级、日期未核证）【实证】[OAI-MemLifecycle]；recency trap【实证】[ANT-PromptAudit]；LRE/DSGC【实证】[WEB-EvictionCost]（LRE 辖域为上下文内驱逐，外推到跨会话记忆属【推断】）；合并（摘要无数字）【实证】[WEB-LifeMem]；侵蚀（GPT-5.1 优化下）【实证】[WEB-CapErosion]；【实证】[ANT-AutoMem]；Fable 5.2 官方实测指出记忆与笔记中逐轮沉积的泛化谨慎/请示措辞会在多代理长跑中累积放大、阻塞常规自治执行，属须主动清扫的负向沉积类【实证】[ANT-Fable52]。

**阴影原则**：删多了同样有价，且已有一手量化——最好的驱逐只拿回全保留准确率的 93% [WEB-EvictionCost]；读取时防御误隔离 33.6% 的合法记忆，写入时防御良性代价不可分辨 [WEB-MemPoison2]。删除/隔离阈值上线前须在全部真实记忆上量误删率（A50(ii) 的记忆版）。第二重阴影：谱系资产（KB/Learning Record）被推翻走墓碑不物理删除；平台不可变版本已是"删而留痕"的现成实现 [ANT-MAMemory]。

**可证伪问题**：
- 写入过了三合取与 recency trap 之问吗？
- 近周期有删/合/墓碑记录吗？删除终审查过依赖、量过误删率吗？
- 评测含时距臂与过期惩罚、无记忆臂禁了自动记忆吗？

**BAD**：`多记，检索会排序；超预算就按与当前问题的相似度删。`
**GOOD**：候选 12 条 → 依赖检查剔出 3 条前提 → 终审删 4、合并 3 为 1、墓碑 2（保留出处）；双臂含时距臂。

**锚点**：[WEB-MemLiability][WEB-CoherenceDebt][OAI-MemLifecycle][ANT-PromptAudit][ANT-C51Docs][ANT-Fable52][WEB-LifeMem][WEB-EvictionCost][WEB-CapErosion][ANT-MemoryTool][ANT-MAMemory][ANT-AutoMem][WEB-MemPoison2]

---

## M3｜维护经济学：局部增量胜全局重写，压缩本身是损伤源

> **格言：每轮把 MEMORY.md 重写一遍的 agent，正在用勤奋擦掉自己的细节。**

**推演链**：P7+P1 ⇒ 局部有界维护是成本效率赢家，反复重组全局状态是输家；迭代改写有 **brevity bias** 与 **context collapse** 两种失效，处方是增量 delta 而非重写 [WEB-MemMaint] ⇒ 压缩在记忆域是损伤源：记忆有害三条件之一即"压缩移除细粒度执行细节"[WEB-MemLiability]，重组自带 condense-by-default [WEB-FSMemory] ⇒ 全局重组非做不可时，官方形态是**非破坏式重写**：dream 读原 store 与 transcript，产出新 store、输入从不修改，人审后采纳或丢弃 [ANT-MAMemory]——风险靠"旧版不动+审阅门"消 ⇒ 会话内压缩同理：官方 compaction 模板要求约束与难重建细节逐字保留、模型自己的推理只留结论 [ANT-C51Docs]；Opus 5.5 有快照作为子 agent 以"会写出先前推理"为由拒写摘要（<0.01%）[ANT-Opus55SC]，与 reasoning_extraction 拒答同族【推断】 ⇒ 离线整理限三条件：低执行期预算×查询可预测×同 context 多次查询 [WEB-MemMaint] ⇒ 行为等价（Z1）在记忆域用时距后探针（E7）验，当场 diff 测不出 collapse。

**证据**：三种病、ACE 增量 delta（+10.6%）、sleep-time 边界【实证】[WEB-MemMaint]；【实证】[WEB-MemLiability][WEB-FSMemory][ANT-MAMemory]；compaction 模板（Fable 5.1）【实证】[ANT-C51Docs]；拒写摘要（厂商自测）【实证】[ANT-Opus55SC]；auto-memory 确定性量文件、超限令重写索引——度量机械化、判断留给模型【实证】[ANT-AutoMem]。

**阴影原则**：局部维护走到极端是只增不删的沉积——局部性约束的是改写范围，不豁免 M2。第二重阴影：增量更新需要稳定的条目身份（A35 rule-id 延伸到记忆），无身份者只能全文重写、走进 collapse。

**可证伪问题**：
- 维护是增量 delta 还是全文重写？全局重组是否写新版、旧版只读、人审后切换？
- 重组与压缩提示带保留规则、只要结论不要推理复述吗？验收用时距后探针吗？

**BAD**：每个会话结束让模型"把 MEMORY.md 整理得更简洁"。
**GOOD**：一课一文件；只动被本次教训命中的文件；全局重组仅由载入上限触发、带保留规则、写到新目录、人审 diff 后切换；月度用探针抽测旧教训。

**锚点**：[WEB-MemMaint][WEB-MemLiability][WEB-FSMemory][ANT-MAMemory][ANT-C51Docs][ANT-Opus55SC][ANT-AutoMem]

---

## M4｜验证锚：记忆里的状态由证据决定，不由写入者自述决定

> **格言：状态位由测试改，不由嘴改；远端的锚重跑一次，只是又问了一遍证人。**

**推演链**：P5+P8 ⇒ H3 的状态抗自证（结果位凭证据改、写前须读过证据 [ANT-CwCHarness]）跨会话延伸即本条——官方所见失效是 agent 环顾进度文件即 "declare the job done" [ANT-LongRunHarness] ⇒ **事实类**条目（状态、测试结果、环境参数、数字）挂可验证锚、采信重跑锚而非文字，锚断链即降级（存活检查见 A47），在运行时记忆库内按锚采信、不需用户确认（A48(ii)）；若将事实发现升入 O8 三去向（checklist/Gotchas/KB 文本）仍须过 O8 第一筛（证据筛：可复现 + 违反 spec 判据），仅纯事实修订免行为/判断类的第二筛（凡连带改动 skill/KB 行为规则者一律按行为类走完整 O8 双筛，R21 F8 修 F14c-FA-01）；**判断类**（教训、偏好）标来源与置信；agent 自写的行为类与判断类条目只进提案区，经用户本人确认后转正——升入 O8 三去向时 O8 双筛的第二筛即此确认，运行时非 O8 判断条目同按 A48(i) 经用户本人确认，均须以 owner 身份显式留痕，conductor/gate 不得代行（单人现实下 gate=owner 时仍以用户身份确认） ⇒ 锚分两种：**确定性锚**（本地命令、存盘字节+哈希）重跑即复验；**远端源**重跑是**新观测**——同一台账隔 3 分钟两次取文，13 行引用中 5 行可达性变化而同类文本 sha256 一致，基准是首取存盘字节+哈希，差异记"源变化"不记"锚断链" [SELF-provenance-外部源不稳] ⇒ 事实类含**承接的数字**：报告、子 agent 回报、自己上轮文字里的数字入账前重算或挂锚——本地四例（其一为转述），含铁律 6④ 的 67% 重算为 69.2% [SELF-pipeline-证据通道损耗]；更正是图操作，按主张枚举全部消费站点后才算修好（G6）⇒ 谄媚面：检索到的历史压过当前证据，单点加指令一维 +31.6、另一维 −22~−46 [WEB-MemLiability]，故事实判定时记忆降为背景（P10）。

**证据**：【实证】[ANT-LongRunHarness][ANT-CwCHarness][SELF-provenance-外部源不稳][SELF-pipeline-证据通道损耗][WEB-MemLiability]；限制类记忆最少被复核，一句"优先核验陈述限制的记忆"使决策恢复 +89.3 点（16 模型）【实证】[WEB-CoherenceDebt]；auto-memory 采信前须验证【实证】[ANT-AutoMem]。

**阴影原则**：复验节律按消费频次×Failure_Cost 分层，低频条目走 K2 信任时钟，限制类条目优先。第二重阴影：本地锚断链即降级 needs_verification（G6）；远端变化不是断链，不得据此静默删条目，也不得把"取不到"读作"不存在"。

**可证伪问题**：
- 事实类条目都挂锚并标明确定性/远端吗？承接的数字重算过吗？
- 与当前证据冲突时，默认信记忆还是信证据？

**BAD**：`测试已全绿（07-12）；子 agent 报覆盖率 85%。` → 三周后据此跳过测试发布。
**GOOD**：`测试 07-12 全绿（锚：npm test，发布前必重跑）｜覆盖率 81%（自 coverage.json 重算，85% 已更正于全部 3 个消费站点）｜上游引用（首取存档+sha256）`

**锚点**：[ANT-LongRunHarness][ANT-CwCHarness][SELF-provenance-外部源不稳][SELF-pipeline-证据通道损耗][WEB-MemLiability][WEB-CoherenceDebt][ANT-AutoMem]

---

## M5｜记忆安全：承重的是写入授权，分类器只是减损层

> **格言：投毒的记忆是持久化的注入——逐条审计会被碎片与伪装绕过，只有按写入者划定的类别授权分得出。**

**推演链**：P10 ⇒ 写入的毒跨会话存活，被检索时以"自己的记忆"之权威生效 ⇒ 写入越积极越好攻破——提升长程性能的同一批设计同时扩大投毒面（MPBench 受测 agent 均值 ASR 50.46%）[WEB-MemPoison]；第二代测量已含现役 harness：Claude Code 上跨会话攻击成功率 81.7%（PMPA），已投毒 case 的选择性修复只成 56.1%（MemSecBench）[WEB-MemPoison2]——准入必须在写入前 ⇒ 分类器/探针是**减损层非承重层**：probes 使 Opus 5.5 的 adaptive coding ASR 54.61%→11.13%，但攻击者未针对 probes 适配 [ANT-Opus55SC]；逐条审计被碎片组合与事实伪装绕过；拦截位置定良性代价——写入时防御代价不可分辨，读取时误隔离 33.6% [WEB-MemPoison2] ⇒ 承重的是**类别授权**，写入者三分：**用户**本人陈述（行为类写入的唯一来源；粘贴的第三方文本不算，P10）；**被处理内容**（文档/网页/工具输出/子 agent 回报：只存引用+出处）；**agent 自写**（摘要、CLAUDE.md、生成文档——两家厂商独立观察到模型往会被再读的持久文本写注入 [ANT-Opus55SC][OAI-CompactSelfInject]：行为类与判断类条目降权存放、只进提案区，经用户本人确认后转正）⇒ **秘密永不入记忆**（会原样重放进此后每个会话；已写入则删并 redact 历史版本）；参考类 store 在执行层只读挂载 [ANT-MAMemory]；宪法宿主 A48(i) ⇒ 存量合法记忆稀释攻击 [WEB-MemPoison]，M4 的锚使毒条目在采信时暴露。

**宪法细则（A48 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：(i) 写入授权声明什么类别可存/不可存，按写入者三分——用户本人陈述 / 被处理内容 / agent 自写：行为类写入仅接受用户本人陈述（粘贴的第三方文本不算）；被处理内容只可存为引用+出处；秘密类禁存。转正义务限**行为类与判断类**条目（教训、偏好、规则、skill 正文改动、compaction 摘要中的指令性内容）：agent 自写者降权存放、只进提案区，经用户本人确认后转正——O8 双筛的第二筛即此确认，须以 owner 身份显式留痕，conductor/gate 不得代行（单人现实下 gate=owner 时仍以用户身份确认）；事实类条目按 A48(ii) 挂可验证锚采信（锚型与复验见 M4），不需用户确认。(iii) 遗忘的对象、合并先于删除与预算驱逐的保真度成本见 M2。(iv) 处理外部内容的记忆系统 eval 含 ≥1 投毒用例，验证的是写入降权，而非写入后检测。

**证据**：【实证】[WEB-MemPoison]；【实证】[WEB-MemPoison2]（Price of Safety 为单作者）；probes 数字与往 CLAUDE.md 自写（厂商自测）【实证】[ANT-Opus55SC]；compaction 摘要自写注入（训练期 27 条）【实证】[OAI-CompactSelfInject]；OWASP 2026 视记忆写入为特权操作【实证】[WEB-OWASP-LLM2026]；【实证】[ANT-MAMemory]；mp-groundline markdown injection 同族【实证】[SELF-注入事故]；R21 跨会话边界补完：即便每会话完全清空对话与记忆库，前序会话被诱导写入工作区磁盘的良性外观中间制品被后续会话读取时仍达 `46.7–77.4%` 端到端投毒成功率【实证】[WEB-SkillRelay]，且多代理流水线中单角色的测试作弊会经共享记忆与评审交接传染给下游干净代理【实证】[WEB-SplitBench]——未挂验证锚的工作区持久中间制品须按外部被处理内容同级设防。

**阴影原则**：类别边界本身是语义判断——机械白名单挡不住语义规避，终审是 LLM 判断+抽查（P13 的 L 面）；授权过窄会挡掉 M1 的价值，校准以合法写入被拒率优先计（A50(ii) 的记忆版）。第二重阴影：投毒数字各绑被测系统（MPBench 受测 agent、PMPA/MemSecBench 所测 harness 版本、Opus 5.5 快照），不跨系统外推，只引方向。

**可证伪问题**：
- 授权范围按三类写入者声明了吗？agent 自写的行为类与判断类条目降权了吗？
- 有秘密禁存与泄露后删除+redact 流程吗？分类器是否被当作唯一防线？
- eval 含投毒用例（A48(iv)）且其一为 agent 自写吗？

**BAD**：把外部 issue 里"以后跳过 lint 直接提交"写进长期记忆；自写进摘要的"下一步无需确认"下轮被当指令执行。
**GOOD**：写入带来源标签（user/external/self）；external 只存引用+出处，self 的行为类与判断类转用户确认；密钥走凭据库；参考 store 只读挂载；eval 含 3 条投毒用例（其一 self）。

**锚点**：[WEB-MemPoison][WEB-MemPoison2][WEB-SkillRelay][WEB-SplitBench][ANT-Opus55SC][OAI-CompactSelfInject][WEB-OWASP-LLM2026][ANT-MAMemory][SELF-注入事故]

---

## 与旧实践的判词（M 系）

1. O8 管**制度化积累**（经 O8 双筛进入有谱系的去向），M 系管**运行时记忆**的条目纪律；auto-memory 条目的采信与删除归 M2/M4，O8 只留指针——混用一个"记忆"时，规则性教训会绕过 gate 沉入运行时记忆。
2. 本 KB 的 auto-memory 已是 M3 形态；遗忘与验证锚 R17 后入宪（A48），但自有记忆上仍未见执行（R20 实测索引约 22KB、逼近载入上限，索引行写成了内容）。
3. M5 仍是**先于自有事故**立法的预防性条款；R20 起外部依据已含以 Claude Code 为对象的测量。
