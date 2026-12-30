# C 系 guideline：spec 完整性（skill composer 的地基）

> **本册世界观**：composer 的职责是把模糊的用户需求变成一个**结构完整的决策对象**——不是预测一切，而是消灭一切隐式空洞。写 spec 的过程本身就是最便宜的淘汰关口：在这里被驳回的想法，省下的是整条 pipeline 的成本。（上游公理：P2 决策先行、P4 谱系、P8 接口外部化）

---

## C1｜从任务叙事开始，不从字段清单开始

> **格言：spec 的第一稿是一个故事——谁、在什么时刻、被什么卡住、失败的代价是什么。**

**推演链**：P2 ⇒ skill 服务于一个具体决定/任务 ⇒ 该任务必须先被叙述为带因果链的场景，才能判断"值不值得做、做成什么样算成"⇒ 字段清单允许填空式回避，叙事强迫暴露因果与相对重要性。

**证据**：Bezos 叙事体论证："叙事结构逼出更好的思考与对什么比什么重要的理解；PPT 允许掩盖思想的相互关联"（原话经 CNBC 转述，可溯至 2004 股东信，C 级）【实证】[AMZ-6pager]。Anthropic skill-creator："最常见错误是从文件结构而非 use case 开始"，要求先定 2–3 个具体使用场景【实证】[ANT-SkillCreator]。

**阴影原则**：叙事可以动人而失真——写得流畅的故事会掩盖未验证的假设。叙事必须随后被 C3 的强制反驳与 C4 的虚构压测拷问，不能以文笔通过评审。

**可证伪问题**：
- spec 能否用一句话回答"这个 skill 改善哪个具体任务、失败的真实代价是什么"？
- 使用场景是否≥2 个、且含真实口语细节（文件路径、公司名、具体值），而非抽象请求？

**BAD**：`目标：提供 PDF 处理能力。功能：提取文本、合并、拆分。`
**GOOD**：`老板周五发来 30 页扫描版合同 xlsx 附件混排的 PDF，用户要在周一前提取全部付款条款做成对照表；现状是手工逐页复制、平均 3 小时且漏抄率高。skill 失败的代价 = 错误条款进入合同审批。`

**锚点**：[AMZ-6pager][ANT-SkillCreator][PLT-九步第1步]

---

## C2｜决策对象的结构完整：每个字段显式填写或显式标注未知

> **格言：完整 = 无隐式空洞，≠ 无未知。**

**推演链**：P2 ⇒ 预见的完整不可能（现场实践先于完整需求 [PLT-原则21]）⇒ 但结构的完整可能：把"该问的维度"穷举为固定字段 ⇒ 每个字段三态：已填 / 显式未知（待现场发现，附发现计划）/ 显式争议（保留多个候选答案）⇒ 隐式空洞（该问没问）是唯一被禁止的状态。

**证据**：Palantir 定理 3 的 15 字段决策对象（State/Question/Purpose/Evidence/Context/Options/Criteria/Uncertainty/Authority/Recommendation/Action/Consequence/Review/Remedy/Trace）[PLT-定理3]；宪法第 5 条争议保留、第 6 条例外尊重 [PLT-宪法5/6]。Devin 播客口述"95% memory 来自运行时纠错"——"未知留给现场"必须是显式通道而非留白【实证·口述】[LAB-Devin]。

**skill spec 的最小决策对象**（本 KB 的移植版）：

```text
SkillSpec = <
  Task,            要改善的具体任务（C1 的叙事）
  Trigger,         触发条件与反触发条件（C6）
  Users,           谁用、专业水平、失败承受力
  Baseline,        现状流程与现状成本
  Success,         什么算成（可观测判据）+ 客观/主观分叉（C5）
  Failure_Cost,    失败模式与各自代价（含不可接受失败）
  Materials,       需要携带的文档/脚本/数据及其来源
  Dependencies,    外部依赖与假设（显式列出）
  Rejected,        被考虑并排除的方案 + 理由
  Unknowns,        显式未知清单 + 各自的发现计划
  Disputes,        显式争议清单（保留候选，不强行统一）
  Stop,            停止条件：何时算完 / 何时该放弃
  Narratives,      ≥2 份使用场景叙事，其中 ≥1 份刁钻/越界（C1/C4 产物）
  FAQ,             六问强制反驳的逐题回答（C3 产物）
  TriggerTests,    触发测试集：正例/近似失误负例/与近邻的分界句（C6 产物），
                   每条带 expected_frequency 档位（作者估计+gate 确认，E8 回流校正）
>
```

（主观维度的 rubric 与判例集按 C5 挂在 Success 字段下，不另设字段。）

**阴影原则**：字段完整可以沦为填空表演——每格都有字但没有一格经过思考。防御在 C3（强制反驳）与 O 系（gate 抽查 Rejected/Unknowns 的真实性：空的 Rejected 是强烈的未思考信号）。

**可证伪问题**：
- spec 的每个字段是否处于三态之一，无留白？
- Unknowns 是否每条附发现计划（何时、以何法补上）？
- Stop 是否同时含"完成判据"与"放弃判据"？

**BAD**：`依赖：无。风险：暂无。`（隐式空洞的典型形态）
**GOOD**：`依赖：假设用户已装 LibreOffice（未验证，UNKNOWN-2：首个 eval 用例中实测缺省环境）。争议：输出格式 Markdown vs xlsx 用户未表态（DISPUTE-1：两案并存，首轮试用后裁决）。`

**锚点**：[PLT-定理3/原则21/宪法5/6][LAB-Devin][SELF-spec空洞]

---

## C3｜Internal-FAQ 强制反驳：让 spec 现在就回答后续阶段最贵的问题

> **格言：评审者会问的问题，作者必须先问自己——写不出反驳的 spec 没有资格进入下一阶段。**

**推演链**：P2+P9 ⇒ 返工成本随阶段递增，立项期是最便宜的淘汰点 ⇒ 把"后续阶段最可能因缺信息而返工的问题类"固化为强制问题清单 ⇒ 作者逐题作答，答不出的转入 Unknowns（显式化），而非删题。

**证据**：Amazon Internal FAQ 强制回答竞对/TAM/技术难点/依赖/监管/单位经济/失败假设，"demonstrates mastery of every aspect"；多数 PR/FAQ 被驳回是 feature 不是 bug【实证】[AMZ-PRFAQ]。Stripe 设计文档强制"考虑过哪些选项、为何放弃"——审阅者的抓手是被暴露的论证链【实证】[AMZ-Stripe评审]。

**skill 版强制问题清单**（最小集，可增不可减）：
1. 为什么现有 skill / 裸模型 / 一段 prompt 做不到？（不做的方案是什么？）
2. 最难的 20% 是什么？哪个环节最可能做不出来？
3. 用户会拿它做我们没设计的什么事？（误用面）
4. 哪类输入会让它安静地出错（而非报错）？
5. 这个 skill 六个月后因什么而腐烂？（依赖漂移、模型更替、格式变化）
6. 验收时评价器怎么骗我们？（green-but-wrong 的本 skill 形态）

**阴影原则**：问题清单本身会僵化——只答固定题目会漏掉本 skill 特有的风险维度。清单是下限不是上限；O 系 gate 应抽查"是否存在清单外的显著风险未被提出"。

**可证伪问题**：
- 六问是否逐题有实质回答或转入 Unknowns？
- Rejected 小节是否非空且理由可检验？

**BAD**：`Q: 最难的部分? A: 都不难，整体可控。`
**GOOD**：`Q: 哪类输入会安静出错? A: 扫描版 PDF 的 OCR 置信度低于阈值时会输出看似完整实则错行的表格——设计上必须在此时拒绝并降级为"人工核对清单"模式（进入 Success 判据）。`

**锚点**：[AMZ-PRFAQ][AMZ-Stripe评审][SELF-返工史]

---

## C4｜虚构使用叙事压测：动手前先写一份刁钻场景的使用文档

> **格言：文档写不顺的地方，就是设计有坑的地方。**

**推演链**：P2 ⇒ spec 的漏洞在"被具体使用"时显影 ⇒ 与其等 build 后 eval 显影（贵），不如在 spec 期用写作模拟使用（便宜）⇒ 为最刁钻的 1–2 个场景（含一个故意越界的）写完整使用叙事，写作卡壳处 = spec 缺陷处。

**证据**：Stripe 在 API 定稿前"为每种支付方式——甚至虚构的'信鸽送现金'——写集成指南"，用写作压测概念是否经得起真实使用模式【实证】[AMZ-Stripe虚构指南]。Anthropic 测试用例标准："真实用户会说的话、含具体细节与不确定性"【实证】[ANT-SkillCreator]。

**阴影原则**：压测叙事可能被写成顺拐的 happy path——作者潜意识挑自己设计能过的场景。至少一个叙事必须由六问（C3）中"误用面/安静出错"的答案生成，且建议由非作者（另一 subagent）来写。

**可证伪问题**：
- 是否存在≥1 份越界/刁钻场景的使用叙事？
- 叙事中每个"此处 skill 应当 X"是否都能映射回 spec 的某字段？映射不回去的就是空洞。

**BAD**：叙事：`用户上传标准 PDF，skill 顺利提取，用户满意。`
**GOOD**：叙事：`用户上传的"PDF"实为改后缀的 PPT 导出图片集；skill 应在第一步嗅探真实格式并拒绝，给出改道指引——spec 现无"格式嗅探"字段 → 补入 Materials 与 Failure_Cost。`

**锚点**：[AMZ-Stripe虚构指南][ANT-SkillCreator]

---

## C5｜客观/主观分叉：输出的可验证性决定证据策略

> **格言：先判定输出客观还是主观，再决定测试形态——这个分叉写进 spec，不留给 engineering 猜。**

**推演链**：P5 ⇒ 评测策略依输出性质而异 ⇒ 客观可验证输出（转换、抽取、固定流程）必须配确定性测试用例；主观输出（文风、评论、设计）配 rubric + 判例集 + 定性反馈循环 ⇒ 该判定影响 spec 的 Success 字段写法，属于 composer 职责 ⇒ Success 每个维度同时声明判断平面（D/L/H，P13/S14）。

**证据**：Anthropic skill-creator 的客观性分叉规则（客观→evals.json；主观→跳过定量、走定性循环）【实证】[ANT-SkillCreator]。K2 官方哲学"rubric > 措辞"：显式 rubric（成功标准+预期模式+检查点）比行为散文更贴训练分布【实证】[CN-K2rubric]。

**阴影原则**：多数真实 skill 是混合体（客观骨架+主观表层）。强行归入单侧会导致要么测不到风格崩坏、要么用假精确的数值判主观质量（green-but-wrong 温床）。混合 skill 的 Success 必须按维度分列两种判据。第二重阴影（低基础率）：隐藏状态发生率低（约 0.1%）且仅凭一面之词时，任何分数的 PPV 都差出数量级（90%/90% 的工具也不足 1%）——删判定，只输出两种真相下都对的行动；分母须是来求助的富集人群，未测写"未测"【重构】[SELF-relation-低基础率去判定]。

**可证伪问题**：
- Success 字段是否显式声明每个维度的客观/主观归属与判断平面（D/L/H）？
- 主观维度是否配了 rubric 与判例（而非仅一句"质量要高"）？

**BAD**：`成功标准：输出的乐评质量达到专业水平。`
**GOOD**：`维度1（客观）：事实可溯源 = D 面骨架（引用存在性/哈希/逐字）+ L 面判断（引用是否支撑论断，判断卡）——linter 全绿不等于可溯源（反例出处 [SELF-GBW]：regex fact-linter 放过编造事实）。维度2（主观，L 面）：blind-judge（词表含 unsure）按 rubric v2 评分 ≥4.0，判例集含 3 正 2 负锚定样本。`

**锚点**：[ANT-SkillCreator][CN-K2rubric][SELF-humanizer判例][SELF-relation-低基础率去判定][SELF-GBW]

---

## C6｜触发是 spec 的一等公民：写进 description，按"欠触发"校准

> **格言：一个不在正确时刻醒来的 skill，内容再好也等于不存在。**

**推演链**：P1+P2 ⇒ skill 的入口是 description（常驻元数据），触发错误是最上游的失败 ⇒ 触发条件/反触发条件在 spec 期就要定义并可测 ⇒ 模型倾向欠触发，故 description 写法是 push 式（主动罗列触发词与场景），并以"近似失误"负例（共享关键词但该走别处）为最有价值的测试。

**证据**：Anthropic：欠触发倾向与 push 式 description；触发评测方法论（4.x 代 skill-creator，60/40 训练/保留切分）【实证】[ANT-Trigger]；2026-08 官方 prompt-audit 再确认欠触发、description 可带校准过的紧迫感（触发文本≠行为文本）【实证】[ANT-PromptAudit]。保留集是消耗品：读两次即在它上面调参【实证】[SELF-academic-留出集消耗]。触发探针须材料在场（空目录正例 8/14、夹具在场 11/14）、兄弟集须是真实安装的库级集合【实证】[SELF-E11-仪器效度]。我们的 description 标准化史（1024 截断事故、320 字符目标、兄弟 skill 过触发）【实证】[SELF-desc史]。Kimi 硬限 description ≤1024 字符——国产互通的红线 [CN-Kimi限制]。

**阴影原则**：push 式写法在 skill 库变大时制造兄弟间过触发（相邻 skill 抢同一批关键词）。触发设计是库级问题不是单 skill 问题：spec 必须列出"最近邻 skill 及分界句"。第二重阴影：description 里的诚实自限会被读成"你自己来"——加入"不比裸审计强"类定位语后正例 24/28→20/28（与 scope 收窄混杂，因果【推断】）[SELF-provenance-不劣验收]；诚实定位写进正文，description 只写何时该用。

**可证伪问题**：
- spec 是否含触发词表、反触发场景、以及与最近邻 skill 的分界？
- 触发测试集是否含"近似失误"负例？是否在材料在场与真实兄弟集下跑、保留集读取是否计次？

**BAD**：负例：`写一个斐波那契函数`（与 PDF skill 毫不相关，测不出任何东西 [ANT-Trigger]）。
**GOOD**：负例：`把这个 PDF 发给客户`（共享关键词"PDF"，但意图是发送而非处理——应不触发）。

**锚点**：[ANT-Trigger][ANT-PromptAudit][SELF-academic-留出集消耗][SELF-E11-仪器效度][SELF-provenance-不劣验收][SELF-desc史][CN-Kimi限制]

---

## C7｜"不该做成 skill"是合法产出：composer 必须有驳回出口

> **格言：最成熟的 spec 阶段，有时表现为拒绝立项。**

**推演链**：P0+P2 ⇒ 若任务用裸模型/一段 prompt/现有 skill 已可完成，新 skill 是负资产（永久 context 税 + 维护面）⇒ composer 的输出空间必须包含"驳回 + 理由 + 替代方案"，且驳回被视为成功产出而非失败 ⇒ 输出空间是三态不是二分：立项 / 驳回 / **立项但先跑最小双臂（夹具级）**——裸模型已到顶时，重件以小双臂通过为建造前提；偏好类 skill 仅在裸臂被要求交付同一制品仍达标时驳回（E11/A44）。

**证据**：Palantir 原则 29"不要解决不应被解决的问题"及其阴影："原则是否真实，看组织曾经停止过什么" [PLT-原则29]。Anthropic："复述默认行为的 skill 在增加 context 而不增加价值"【实证】[ANT-Gotchas]。Amazon：多数 PR/FAQ 被驳回是机制在工作【实证】[AMZ-PRFAQ]。自有：provenance-ledger 已测得裸模型夹具 5/5 仍建完整架构，v1 双臂触发放弃线；lean 版对审计式裸臂不劣 3W/0L/3T、成本 0.75×；被要求交付同一台账的裸臂是另一次 n=1 探针（哈希 2/2、逐字 3/3），两者不是同一实验【实证】[SELF-provenance-不劣验收]。

**阴影原则**：驳回出口可能被滥用为惰性借口（"都能用 prompt 解决"）。驳回必须附可复跑的替代方案演示（A6：3 取 2），不许口头驳回；裸模型臂须显式禁用本 skill（官方：fresh session 中可用、禁用各跑一次【实证】[ANT-SkillLifecycle]）。

**可证伪问题**：
- composer 的输出 schema 是否含 REJECT 分支？
- 驳回是否附带已验证的替代方案证据？裸臂是否显式禁用本 skill 并被要求交付同一制品？

**BAD**：`这个需求也可以做成 skill，先立项吧。`（一切想法都变成永久 context 税）
**GOOD**：`裸模型两轮 prompt 已稳定达标（附 3 次运行记录）——驳回立项，沉淀为一条 usage 备忘；若未来出现重复失败再重开。`

**锚点**：[PLT-原则29][ANT-Gotchas][AMZ-PRFAQ][SELF-provenance-不劣验收][ANT-SkillLifecycle]

---

## C8｜spec 即接口：交付物按 P8 外部化标准验收

> **格言：一份合格的 spec，新会话的陌生 agent 拿到即可开工，不需要回来问你。**

**推演链**：P8 ⇒ spec 是 composer→guidance 的契约制品 ⇒ 验收标准是外部化：不依赖作者在场、不依赖对话历史、不依赖"大家都懂" ⇒ 操作化测试：将 spec 交给一个无对话历史的 fresh subagent，让它复述任务并列出它还需要问的问题——需要问的问题数即外部化缺陷数。

**证据**：API Mandate "designed from the ground up to be externalizable" [AMZ-APIMandate]。Anthropic 四件套（目标/输出格式/工具指导/边界）缺失导致子 agent 重复劳动【实证】[ANT-四件套]。我们的 handoff-spec 实践已证明"富 spec ⇒ 可测试"，且 #2 根因在上游【实证】[SELF-debugloop]。

**阴影原则**：外部化验收可能催生防御性冗长（把一切都写进去以免被问）。外部化与 P7 压缩同时约束：陌生 agent 提问数为 0 且 spec 长度在预算内，二者都是验收项。

**可证伪问题**：
- fresh-reader 测试是否由 gate 方派发执行、未获正文回答的提问数是否 ≤ 附录一档位阈值（高档为 0）？
- spec 是否自含（引用的一切材料都在制品包内或有稳定锚点）？

**BAD**：spec 里写"输出格式按我们之前讨论的方案"（依赖对话历史，陌生 agent 无从开工）。
**GOOD**：fresh agent 冷读 spec 后复述任务并列出待问问题——0 个提问，直接开工。

**锚点**：[AMZ-APIMandate][ANT-四件套][SELF-debugloop]

---

## C9｜富引用规格：可执行引用优先于散文描述（R16 新增）

> **格言：最好的 spec 载体是能跑的引用——散文是引用之间的粘合剂，不是主体。**

**推演链**：P2+P8+P11 ⇒ spec 的功能是把意图无损传给下游，而散文是有损介质（歧义、不可执行、不可回归）⇒ 引用阶梯按保真度排序：**可执行引用**（测试套件、可跑判定脚本、rubric+verifier、真实源码"照此语义移植"）＞ **高保真制品**（HTML mockup、artifact 原型）＞ **结构化散文**（字段化 spec）＞ 裸散文 ⇒ spec 字段凡可由引用承载者优先引用承载（P0 边界条件 spec↔eval 可替代性的正式化）：Success 客观维度以可跑用例承载、主观维度以 rubric+判例承载（rubric 即"可执行品味"，verifier agent 按 rubric 攻验）、Baseline 以现状产物承载 ⇒ 未知域先勘探再写：blind-spot pass（暴露 unknown unknowns）、逐题访谈（优先"答案会改变架构"的问题）、原型先行（unknown knowns 只能对着东西认出来）、实现偏差日志（接住 spec 后发现的未知，回流 E8）。

**证据**：Anthropic 官方："Claude 能处理越来越复杂的引用——spec 可以是一份详细测试套件，或另一个代码库里待移植的函数；rubric 让 verifier agent 验证你的品味"；"HTML mockup 通常比设计描述或截图产出更好结果"【实证】[ANT-Unhobbling]。"绝对最好的引用是源码"；map/territory 四象限未知分类与八勘探手法【实证】[ANT-FableGuide]；"thin prompts · thick artifacts+context · thin skills"（个人推文，C·口述）【实证·口述】[ANT-FableGuide]。自有同构实践：humanizer 主观维度 rubric+判例集【实证】[SELF-humanizer判例]。

**阴影原则**：富引用会诱发引用堆积症——把整个代码库 @ 进来当 spec，回到 P1 的无差别堆积。引用也过 C8 外部化验收与 A34 预算：每个引用附"它回答 spec 哪个字段"的映射，映射不出的删除。第二重阴影：可执行引用会被当作全部真相——测试套件只覆盖它测的维度，套件之外的意图仍需散文声明（套件通过 ≠ spec 满足，E5 checkpoint 留白同款）。

**可证伪问题**：
- Success 的客观维度是否以可跑用例/脚本承载（而非散文描述）？
- 每个引用是否有到 spec 字段的映射？
- 对未知密度高的 spec，是否存在一次原型先行/blind-spot pass 的勘探记录？

**BAD**：`输出要美观大方，符合现代设计审美。`（散文承载主观维度，不可验）
**GOOD**：`视觉维度：见 rubric-v1.md（5 判据+3 正 2 负判例），fresh verifier 按 rubric 评分 ≥4；布局基准：mockup.html（用户已确认），diff 超容差即 FAIL。`

**锚点**：[ANT-FableGuide][ANT-Unhobbling][SELF-humanizer判例]

---

## C10｜spec 工程的边界：模板约束结构，判例证伪条款，天花板如实声明（R17 新增）

> **格言：一条没有挂对抗判例的原则不算 load-bearing；规格写到极致、训练进权重，剩下的遵从缺口是天花板不是笔误。**

**推演链**：P2+P5 ⇒ 2026 spec-driven 运动的可吸收机制有三，冒牌主张有二 ⇒ **吸收一：模板即约束器**——把 spec 模板当作对 LLM 的结构约束（强制 [NEEDS CLARIFICATION] 标记、禁过早实现细节、checklist="英文的单元测试"），其宪法门全部是结构性可数判断而无一条语义相似度判断 [WEB-SpecKit]——这正是 C2 三态纪律的工业化独立收敛，且反向印证 P13（语义判断不得机械化） ⇒ **吸收二：条款挂对抗判例**——OpenAI 给 Model Spec 每条款配专门攻击它的 prompt 集，规格同时是 eval 材料 [OAI-ModelSpecEvals]——A32 判例锚定的官方同构，升格为 spec 义务：核心条款无判例即不算 load-bearing（宿主分工：Success 主观维度判例已有 A4 宿主、INVARIANT 源判例走 A11 出生证明通道；全量条款化为修宪候选，现阶段其余部分为 guideline 级义务） ⇒ **吸收三：天花板如实**——规格写到极致且训练进权重仍有遵从缺口且版本非单调 [OAI-ModelSpecEvals]——spec 不是行为的充分条件，验证预算不因"规格写得好"而豁免 ⇒ **拒收一**："实现前写完整规格"的大批量形态——它内含"你不会在实现中学到任何足以改变规格的东西"的假设，与 P6/T4 直接冲突；SDD 归位为批量大小问题，Unknowns+现场发现仍是显式通道 [WEB-SpecCrit] ⇒ **拒收二**：让 agent 把 codebase 反写成 spec 的逆向机制——仓库级反写成绩很低、converge 类反向闭合不可靠 [WEB-SpecCrit] ⇒ **蒸馏类 spec 的出处纪律**：轶事导出的人格规则入 spec 前回一手原文核支持范围；试讲≠学会（功能出现≠学习发生，分属不同证据层）。

**证据**：Spec Kit 七类模板约束与结构性门【实证】[WEB-SpecKit]。判例挂载机制（596 prompts/225 focus areas）与遵从天花板（GPT-4o 72%→GPT-5 Thinking 89%，版本非单调）【实证】[OAI-ModelSpecEvals]。CodeSpecBench（2026-04 评 15 个 LLM，最佳者未具名）仓库级最好 20.2%【实证】[WEB-SpecCrit]。feynman 的"不从 1+1 讲起"回一手讲义后由绝对禁令收窄为有条件倾向【实证】[SELF-pipeline-证据通道损耗]。Beck/Fowler 批量批评、Thoughtworks Assess 评级与 bitter-lesson 警告、EARS 一手（结构化语法消结构性缺陷不消语义歧义——1936→25.6 词/条但 ambiguity 只减不消）【实证】[WEB-SpecCrit]。SDD 无受控实证、成本前移而非消灭【实证】[WEB-SpecCrit]。

**阴影原则**：模板约束器会重演 P2 的 tick-box 阴影——七类约束保证问责覆盖，不保证发现质量；C4 压测与 battery 不因模板齐全而减免。第二重阴影：判例挂载有成本（每条款一组对抗 prompt），全量挂载不经济——按 S4 权威层级分配（INVARIANT 必挂、DEFAULT 抽挂、ADVICE 不挂），挂载密度再按 A33 风险档（Failure_Cost）调节。

**可证伪问题**：
- spec 的核心条款（Success/Failure_Cost/INVARIANT 源）是否挂了能证伪它的判例？
- 是否存在以"规格已完整"为由压缩验证预算的裁决（天花板否认）？

**BAD**：`规格已按模板写全且评审通过，实现阶段照做即可，验证走快速通道。`（天花板否认+大批量假设）
**GOOD**：`Success 三维度各挂 2 条对抗判例（专攻边界解释）；规格自估遵从缺口 ~10%——验证预算不减，Unknowns 留 4 项现场发现，实现偏差日志回流 spec。`

**锚点**：[WEB-SpecKit][OAI-ModelSpecEvals][WEB-SpecCrit][SELF-pipeline-证据通道损耗]

---

## 与旧 pipeline 的判词（C 系）

1. 旧 handoff-spec 是字段清单不是决策对象：无 Rejected、无 Unknowns、无 Stop——"完整"沦为字段齐全（违 C2/C3）。
2. elicitation 只在检测到 context gap 时提问，但从不强制反驳与压测——空洞以"没检测到"的形式漏过（违 C3/C4）。
3. 触发设计从属于 zipper 的 description 优化，而非 spec 的一等公民——库级过触发问题无人负责（违 C6）。
4. composer 阶段不存在（guidance 兼办），且 guidance 没有驳回出口——一切想法都会变成 skill（违 C7）。
