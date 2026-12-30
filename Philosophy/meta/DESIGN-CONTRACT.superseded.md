# skill-philosophy 设计契约（写作期骨架，已 SUPERSEDED）

> ⚠️ **本文件已作废，移入 meta/ 仅存设计史（R14 F5）。** 它是 2026-07-13 建库时的写作骨架，其中的"P0 = min() 价值定律""十公理 P0–P9""A1–A30"等表述已被后续修订推翻（P0 现为门控-效率二分、11 公理、41 条款）。**任何冲突一律以 PHILOSOPHY.md / guidelines / constitution 定稿文本为准。** 不要将本文内容当作现行规范——它是死文本，保留供追溯设计演化。

---

# （以下为原始写作期契约，已 SUPERSEDED）

## 1. 目录结构

```
skill-philosophy/
├── PHILOSOPHY.md              # 总论：世界观、总命题、阅读协议、导航（入口文档，常驻加载候选）
├── principles/
│   └── principles.md          # 第一层：十公理 P0–P9（从证据读出的第一性判断，极少变动）
├── guidelines/                # 第二层：原则+定理，按五知识点分册（每条六件套）
│   ├── composer.md            # C 系：spec 完整性（skill composer 的地基）
│   ├── structure.md           # S 系：结构承载力（skill guidance 的地基）
│   ├── evaluation.md          # E 系：eval 经济学（skill engineering 的地基）
│   ├── compression.md         # Z 系：压缩纪律（skill zipper 的地基）
│   └── orchestration.md       # O 系：编排抓手（skill conductor 的地基）
├── rules/
│   └── constitution.md        # 第三层：宪法条款 A1–A30（可机检的最小制度约束 + 冲突优先级序）
├── tensions.md                # 不可消除、只能治理的张力（防止把张力误当 bug 修）
├── adaptations/
│   └── china-models.md        # 国产模型适配条款（R1/M2 特例、128K 窗口、六家交集 schema、缓存前缀纪律）
└── evidence/
    └── registry.md            # 证据锚点总表（每条主张的出处与可信级别）
```

## 2. 三层的分工判据（借 OpenAI Model Spec 的分层逻辑）

- **principle（公理）**：适用于一切 skill 工作的第一性判断，不可被任何下游覆盖；数量少（≈10），改动即大版本。
- **guideline（原则）**：从公理推演、按知识点分册；每条给出推演链与证据，**允许在张力面前被裁决取舍**（tension-aware）；含启发式定理（公式形态，检查工具不是统计定律）。
- **rule（宪法条款）**：最小制度约束，逐条**可机检或可裁决**（是/否可回答），是未来五个 skill 的 linter/gate 的直接来源；配冲突优先级序。
- 升降级判据（OpenAI 移植）：一条主张适用面越广越往上放；只在特定场景成立的，降级为 guideline 内的条件分支或 adaptation 条款。

## 3. 每条 guideline 的六件套（Palantir 移植，强制格式）

1. **格言**（一句可复述的判断）
2. **推演链**（3–5 步，从公理/上游 guideline 推出）
3. **证据**（对标厂商的一手主张 + 我们 pipeline 的实测事故，带锚点）
4. **阴影原则**（同一机制如何反转为风险——每条 best practice 必须写失败模式）
5. **可证伪问题**（2–4 个是/否问题，直接转化为下游 gate）
6. **BAD/GOOD 样例对**（OpenAI 移植：抽象陈述 + 至少一对边界样例，样例即最小可执行测试）

## 4. 认识地位与证据纪律（强制标注）

三种认识地位：**【实证】**（我们 pipeline 或对标厂商的一手可复现证据）/ **【重构】**（从多个实证抽象出的命题）/ **【推断】**（未经检验的推理，待实测）。

证据锚点命名空间：
- `[PLT-*]` Palantir 全量文档（含公理/原则/定理/宪法编号）
- `[ANT-*]` Anthropic（dev-workspace/philosophy-research/anthropic.md）
- `[OAI-*]` OpenAI（openai.md）
- `[AMZ-*]` Amazon/Stripe（amazon-stripe.md）
- `[LAB-*]` Cognition/Factory/SWE-bench 生态（agent-labs.md）
- `[CN-*]` 中国六厂（china-labs.md）
- `[SELF-*]` 我们自己的 pipeline 事故与实测史（green-but-wrong、record-drop、asymptotic battery、schema 占位符、regex 隐形标记渐近线等，来源：memory + docs/skill-analysis + 各 skill 的 meta）

## 5. 十公理草案（principles.md 的骨架，写作时定稿）

- **P0 合取公理**：skill 的生产价值 ≈ min(spec, 结构, eval, 压缩, 编排)；修最小项，不修最响项。[PLT-定理1]
- **P1 上下文经济公理**：context 是有限且边际递减的资源，每个 token 都要证明值回票价；正确上下文是按任务构造的世界切片，不是更大的窗口。[ANT][PLT-原则05][LAB-ContextRot]
- **P2 决策先行公理**：从"要改善哪个具体任务/决定"开始，不从"模型能做什么"开始；spec 的完整 = 决策对象结构无隐式空洞，≠ 预见一切。[PLT-原则19/定理3][AMZ-PRFAQ]
- **P3 名动并重公理**：结构必须同时编码名词（有什么）、动词（何时做什么）与不变量（禁止什么）；只有名词的结构裁决不了行为。[PLT-原则03/04]
- **P4 谱系公理**：每条 rule/结论必须携带自己的证成路径（为何存在、防哪个坑）；无谱系的最佳实践只是无出处的断言。[PLT-原则07][ANT-Gotchas]
- **P5 制度化怀疑公理**：eval 是持续反驳机制不是上线证书；研究分布不研究故事；评价器本身必须受评价。[PLT-原则09/10][OAI-Judge校准][LAB-COREBench]
- **P6 部署即认识公理**：真实使用是证据来源的合法组成；预发布不可能穷尽证据，返工信号必须回流为 eval 资产。[PLT-原则11][LAB-Devin95%memory]
- **P7 行为压缩公理**：压缩的对象是行为不是文本；字面无损 ≠ 行为无损；V = 协调收益 − 遗漏损失 − 例外成本。[PLT-定理2][ANT-压缩][AMZ-6pager]
- **P8 接口外部化公理**：阶段间只许通过类型化制品交接，制品必须 designed-to-be-externalizable（不依赖交接双方的隐性共享上下文）。[AMZ-APIMandate][ANT-四件套]
- **P9 责任连续公理**：pipeline 的每次裁决保存完整决策对象（含被排除选项）；自动化程度按证据升级（评价先于自治），先设计回滚再授予自治。[PLT-定理3/5/原则24][OAI-ChainOfCommand]

## 6. guideline 分册的节点预算（写作时可增不可减）

- composer.md：C1–C8 左右（Decision Charter、Reality Map、Internal-FAQ 强制反驳、虚构使用叙事压测、客观/主观分叉、触发即 spec 一等公民、"不该做成 skill"出口、争议/未知显式保留）
- structure.md：S1–S9（可执行宪法、九元组结构单元、三层渐进披露、拆分双信号+量化阈值、联邦四层、结构债务、复述默认=噪音、Gotchas 高信号、反 heavy-handed 写法）
- evaluation.md：E1–E10（六级评价层级、分层反驳体系+每层停止条件、能力/回归评测生命周期分离、20–50 真实失败起步、离散检查点、带压测试层[needle 位置/干扰项扫描]、探针式评测、评价器校准义务、判产出不判路径、并行化/抽样基建）
- compression.md：Z1–Z7（行为等价验收、高频路径 token 下降+行为等价双标准、双刃目标函数、模型级重构 vs 渐进拆分、正交化、缓存前缀纪律、think/推理轨迹不可压）
- orchestration.md：O1–O8（类型化制品清单、gate 只裁制品不裁过程、能力阶梯 L0–L5、min() 反通胀裁决、两级关卡经济学[Bar Raiser vs ORR checklist]、写入单线程/智能可并行、独立 battery 的地位、组织记忆回流）

## 7. 写作规范

- 中文为主，术语保留英文；每册开头 1 段"本册世界观"；文末"与旧 pipeline 的判词"小节（继承 palantir-notes-fable.md 第 3 节的十判词，分配到各册）。
- rules/constitution.md 的每条必须以"是/否"可裁决句式书写，并标注它服务于哪条 guideline；末尾给冲突优先级序（正确性 > 不可逆伤害 > 责任与证据 > 运行韧性 > 效率）。
- tensions.md 至少收录：全真保真 vs 迭代轮次、模板复用 vs 结构原创、字面无损 vs 行为有效、spec 完整 vs 现场发现、自动裁决 vs 人工判断、单线程连续性 vs 并行吞吐、缓存稳定 vs 内容演化。
- 脚本（validate anchors、检查六件套完整性、build index）由 Sonnet 5 用 Python 编写，放 `tools/`，本契约不含实现。
```
