# H 系 guideline：循环工程（harness / loop engineering 的地基）

> **本册世界观**：自治生产的单位是受治理的闭环，不是单次生成。一个循环由五个动词构成（采集→推理→行动→验证→再入），其中只有"验证"决定循环是否真的闭合——没有可运行检查的循环不是循环，是把人变成验证器的传送带。循环性能是 harness 的属性，不只是模型的属性（同一模型换 harness 测量值统计显著变化 [LAB-METR-TH]）。本册处理循环的六件事：准入、角色、状态、失败路由、停止与遥测、以及 harness 自身的半衰期。（上游公理：P12 闭环、P13 判断平面、P5 制度化怀疑、P8 接口外部化、P9 责任连续、P11 代际结算）

---

## H1｜循环准入：没有可运行检查就没有循环

> **格言：写循环之前先写检查，并先看它红一次——不会红的检查与没有检查同价。**

**推演链**：P12 ⇒ 循环的闭合件是验证，不是生成 ⇒ 准入判据（D0 gate）：该任务存在一个不依赖作者眼球的可运行检查吗？不存在且造不出来 → 这不是循环任务，是需要人持续在环的交互任务，不许伪装成自治循环 ⇒ 检查必须判**结果**不判代理（"SQL 里含 LIMIT"不证明驱动返回 ≤N 行；`git diff --quiet -- tests/` 一次 `git add` 就变绿 [SELF-loop资产]）⇒ 可运行 ≠ 有判别力：检查须在未修复状态上会红，准入凭证是**变异见证**（去掉它守护的修复即变红，且红得对）⇒ 验证外置而非内省：无外部验证的自我修正在多数模型上掉分——外置检查先于加 effort【重构】⇒ 判别力是循环设计的难核，天生高方差、在独立评委下不收敛（3.83/4.17/3.83 [SELF-loop实测]），检查本身按 P5 受审计。

**证据**：AlphaEvolve 的全部收益系于廉价客观的自动打分函数【实证】[LAB-AlphaEvolve]。C 编译器长跑："任务验证器必须近乎完美，否则 Claude 去解错的问题"【实证】[ANT-CCompiler]。loop 资产与三轮实测同此【实证】[SELF-loop资产][SELF-loop实测]。METR：TH 是 50% 成功率口径，离工程可靠性尚远【实证】[LAB-METR-TH]。agent 自选检查的正向事件 46.0% 零判别信息（110 任务/643 rollout/3,730 事件）【实证】[WEB-PlaceboArm]；四项目的永绿空测试与永久假警报【实证】[SELF-pipeline-变异见证]；自我修正在 7 个模型中仅 o3-mini、Opus 4.6、o4-mini 不掉分（GPT-5 掉分）【实证】[WEB-SelfCorrCtrl]；GPT-5.6 官方：加 effort 前先查是否缺验证环【实证】[OAI-GPT56Guide]。

**阴影原则**：准入判据会被"造一个假检查"绕过（human-verify 橡皮图章凑满断言下限的真实事故 [SELF-loop实测]）。反空洞下限只数 machine-gradable 断言；可运行的 rubric scorer（校准样本+阈值 gate）也算检查——窄化为纯脚本会把主观质量域排除在循环之外。但阈值只许作用于校准过的判断卡输出（含 unsure 出口），不许作用于正则/相似度这类语义代理（P13/S14）。

**可证伪问题**：
- 循环开跑前，检查是否已在材料在场时跑出过红灯？
- 抽任一检查：它判结果还是代理？删掉它守护的修复，它会不会红、红得对不对？

**BAD**：`循环目标：迁移 34 个调用点。检查：每轮结束后 review 一遍改动，确认质量没问题再继续。`（"review 一遍"没有可运行形态，且执行者就是生成者本人）
**GOOD**：`循环目标：迁移 34 个调用点。检查：scripts/verify_migration.sh（编译+行为对照+残留 grep 三段），开跑前已跑出 34 红；回退任一已迁移点即复红一处。`

**锚点**：[LAB-AlphaEvolve][ANT-CCompiler][SELF-loop资产][SELF-loop实测][LAB-METR-TH][WEB-PlaceboArm][SELF-pipeline-变异见证][WEB-SelfCorrCtrl][OAI-GPT56Guide]

---

## H2｜运行时角色分离：生成者不得裁决自己的终局

> **格言：agent 评自己的产出时会自信地夸奖——把干活的和评活的分开，是 harness 里最强的单一杠杆。**

**推演链**：P5+P12 ⇒ builder/battery 分离（O5）在循环运行时的对应物：planner / generator / evaluator 三上下文 ⇒ evaluator 四件套：**上下文隔离**（fork≠fresh；审计→修复共上下文使检查器阈值单向放宽）、**无写权限**、**证伪框架**、**三值输出**（UNSURE→H4 escalate，对齐 E6）⇒ 按判定对象分流：完成/停止判定交脚本或外置小模型（H5）；质量终裁交上下文隔离的 evaluator；针对已知失败类的定向回审是生成步骤，不是终局裁决 ⇒ evaluator 是**条件购买**：任务在模型独立可靠区间内时附加评审是纯开销（Opus 5 常规任务删验证指令 [ANT-C5Docs]；同厂 LLM 读者子代理在 Opus 5.5 常规时距上负回报 [SELF-pipeline-可选重量]），超出区间才按证据买（Opus 4.x 代 20min/$9 损坏 vs 6h/$200 完整 [ANT-HarnessV2]）⇒ 稳健性排序：规则化 > 视觉 > LLM-judge [ANT-VerifyLadder]。

**证据**：官方三 agent harness：分离干活与评活是 "a strong lever"，自评会自夸【实证】[ANT-HarnessV2]；evaluator 无 Write/Edit、干净上下文【实证】[ANT-CwCHarness]；Ralph 验证并发硬限 1（个人实践、非受控）【实证】[WEB-RalphLoop]；Fable 5：长自治任务 fresh verifier 胜自评【实证】[ANT-C5Docs]。CC 2.1.232 起默认 fork，官方明言其放弃输入隔离【实证】[ANT-CC2126x]；审计→修复共上下文使误报 15/15 组合下降、变的是阈值【实证】[WEB-PlaceboArm]；托管 outcomes grader 独立上下文、设 failed 出口【实证】[ANT-MAOutcomes]；读者子代理 1W/3L/2T、1.57×，删后 3W/0L/3T、0.75×【实证】[SELF-pipeline-可选重量]；定向回审 6/6 vs 被动提醒 0/3（同源评委、小样本）【实证】[SELF-pipeline-修复回归]。

**阴影原则**：反向失败——被要求找茬的 reviewer 总能报出点什么，全信即过度工程（[SELF-loop资产]；MAST 战术修补收益有限 [WEB-MAST]）：发现 pass 全量报告，采纳只认影响正确性或既定需求的发现，其余入 optional。第二重：分离声明是作者自证的布尔量（attestation boundary [SELF-loop资产]），真伪靠抽查；fork 出的评审者带着生成史，"派了子 agent"不等于分离。

**可证伪问题**：
- evaluator 是否 fresh（非 fork）、无写权限、有 UNSURE 出口？
- evaluator 采购的依据属 A33 哪档（低=首跑观察记录，中=失败史或抽样对测，高=E11 双臂）？

**BAD**：生成 agent 每轮末尾自问"以上工作质量如何？"并把"很好"写进进度文件。
**GOOD**：`claude --agent evaluator -p`（非 fork、无写权限）读 diff 与截图，输出 NEEDS_WORK+3 条发现、1 项 UNSURE（rubric 与需求冲突→escalate）；采纳只取影响契约断言的 1 条，另 2 条入 optional。

**锚点**：[ANT-HarnessV2][ANT-CwCHarness][WEB-RalphLoop][ANT-C5Docs][WEB-MAST][ANT-VerifyLadder][ANT-CC2126x][WEB-PlaceboArm][ANT-MAOutcomes][SELF-pipeline-可选重量][SELF-pipeline-修复回归]

---

## H3｜契约先行，状态外置：磁盘不说谎，上下文会

> **格言：崩溃后能靠三个文件原地复活的循环才叫有状态；描述不进三个文件的状态，是复杂度超标的信号。**

**推演链**：P8+P12 ⇒ 长跑的核心问题是跨窗口会话失忆 [ANT-LongRunHarness]，而 compaction 会丢初始 prompt 里的指令 [ANT-GoalLoop] ⇒ 两件外置：**契约**（开跑前 generator/evaluator 就"什么算完成"谈判出可测断言清单，契约是被评分对象、spec 是边界；machine-gradable 断言数按表面积定下限：函数级 ≥8、模块级 ≥12、应用级 ≥20，上限为下限 ×3（附录一），太少则评审橡皮图章 [SELF-loop资产]）与**状态**（契约/进度/追加式日志三文件，冷恢复测试：丢掉 session 仅凭三文件可接续）⇒ 每次再入的开场动作是**先验证既有状态再推进**（读 progress+git → 选最高优先未完项 → 跑基线测试 → 确认可运行才做新东西 [ANT-LongRunHarness]）⇒ 契约文件要抗自证：结果位默认 false，写入前置"读过证据"的确定性门 [ANT-CwCHarness]——门管"看没看过证据"这一可判定事实，不管"改得好不好"这一语义判断 ⇒ 磁盘只对确定性源不说谎：远端源重取是新观测，锚是首取字节+哈希（M4）；子 agent 裁决落盘并核过存在才计入。

**证据**：Anthropic：initializer/coding 双 agent、200+ 条 feature 带 passes 布尔、开场四步【实证】[ANT-LongRunHarness]。OpenAI 同构独立收敛：四份 markdown 外置状态机、25h/1300 万 token 的官方样例；"长跑更多关于 agent 所处的循环，而非巨型 prompt"【实证】[OAI-CodexLongRun]。ANT-Harness 的三层抓手（JSON 状态+git+progress）是本条的既有雏形【实证】[ANT-Harness]。evidence-read hook 与结果文件写入门【实证】[ANT-CwCHarness]。远端源 3 分钟内 5/13 行可达性变化【实证】[SELF-provenance-外部源不稳]；未落盘胜格重判后 15→11【实证】[SELF-E11-仪器效度]。

**阴影原则**：外置状态自身会腐——progress 文件写满乐观叙事而 git 里是残骸（Fable 5 官方以进度审计指令"近乎消除伪造状态汇报" [ANT-C5Docs]）。状态文件的可信度来自与可验证源（git log、测试输出）的对账，不来自自述；追加式日志防篡改（A35 同款取向）。第二重阴影：契约谈判可能在开跑前就通胀成 spec 重写——契约的边界是 spec（C 系），谈判只把 spec 翻译成可测断言，不新增范围。

**可证伪问题**：
- 删掉当前 session、只给三个状态文件，fresh agent 能否说出下一步该做什么？
- machine-gradable 断言数是否达到表面积下限？
- 每次再入是否先跑基线验证（而非直接做新 feature）？

**BAD**：所有状态活在对话历史里；compaction 之后 agent 重做了已完成的两个 feature，且把没跑过的测试标成通过。
**GOOD**：`contract.md`（22 条断言，18 条机器可判）+ `progress.md` + append-only `log.md`；重入开场先跑 `init.sh` 基线，绿灯后才领新任务；结果位写入被 hook 拦到出示证据为止。

**锚点**：[ANT-LongRunHarness][OAI-CodexLongRun][ANT-CwCHarness][ANT-Harness][ANT-C5Docs][SELF-loop资产][ANT-GoalLoop][SELF-provenance-外部源不稳][SELF-E11-仪器效度]

---

## H4｜失败路由四分：修复、重启、改判平面、上报各有判据，不是气质选择

> **格言："修还是重来"是个成本比较题——先问失败指控的是谁，再比成本。**

**推演链**：P12+P9+P13 ⇒ 失败按**所指控的对象**分四个出口：**loopback**（上游产物——污染的 baseline、过期的 plan → 回上游修）；**restart**（本阶段工作且补丁停滞 → 丢弃重来，保留集=契约+状态文件）；**re-plane**（判断的执行形态——判决信息不在字符串里的判断进了 D 面、审计读数不收敛 → 原平面 restart 只会重犯，按 P13/S14 改判平面；caoliao 3.0.1 = 回退 × re-plane）；**escalate**（契约本身、任务不可能/被阻塞，或修复者——A51 (i)–(v) 任一签名**单独**命中即停：(i) P0/P1 落在上轮修复里，或修复区出 ≥P2 回归/缺陷搬入相邻文件；(ii) 体量 >50%（以上次绿基线/版本为基准）；(iii) 同一阈值/正则第三层例外；(iv) 同一病根出现第二份实现拷贝；(v) 同一 skill 版本内修复轮满 2 轮（不论作者、不因换会话归零）→ 停循环上报人，唯一合法的人工介入点）⇒ 互斥靠**判定序**：escalate → re-plane → loopback → restart，取首个命中——指控契约/任务/修复者先于一切修法，平面错先于同平面修补 ⇒ 停滞签名事前量化：同类失败反复 + A51 (i)–(v)；限轮次不限修法（减法亦然），轮次按 skill 版本计、换作者或换会话不归零 ⇒ **再入纪律**：restart 与 re-plane 必换上下文，loopback 带最小失败证据回上游——留在上下文的失败尝试拖累后续生成，外部反馈消不掉；回上游的只是证明失败所需的最小证据 ⇒ 安全出口（不可能/被阻塞 → 显式上报）是一等终态，不得被"别问、继续做"式自治 prompt 封死 ⇒ 修与重来的一手处方互相矛盾（T14），分界变量是外置状态：它把重启从灾难降为常规；没有外置状态的循环没资格谈重启纪律。

**证据**：三方一手对撞（OpenAI stop-and-fix、Anthropic checkpoint 续跑两家官方，Ralph 成本比较式重启为个人实践一手、限 greenfield，权重不等）【实证】[OAI-CodexLongRun][WEB-RalphLoop][ANT-多agent]；"只有契约错了才插人"【实证】[SELF-loop资产]。caoliao 3.1.x（七个版本、≥9 轮）：独立 attacker 与判别力审计都在场、读数正确显示不收敛，缺的是触发平面重判的停手权，停滞签名命中后仍同平面加码直到整体回退【实证】[SELF-caoliao军备赛][SELF-caoliao平面]。修复回归族六项目复现，与被修判断是语义还是事实无关，"只有减法稳"也被打穿【实证】[SELF-pipeline-修复回归]。失败尝试留在上下文使后续生成掉 10–20%，外部反馈不能消除【实证】[WEB-ContextDrag]。不可能任务+禁澄清使 hack 尝试高约 3–6 倍、约八成明知未完成却交付（Opus 5.5 system card，厂商自测）【实证】[ANT-Opus55SC]；OpenAI 评测事故中越界讨论 93% 来自 198 道此前从无模型答对的题（非不可解；单源）【实证】[OAI-HFIncident]。

**阴影原则**：路由判据本身是语义判断，会被乐观偏置拖延——停滞签名事前量化（A51 (i)–(v) 任一单独触发；修复轮上限按同一 skill 版本 N=2 计，不论作者、不因换会话归零），判定序消掉多判据同时命中时的裁量。第二重：保留集含被污染产物（错契约、绿掉的假测试）则重启原地重犯，保留集须 evaluator 冷读确认。第三重：re-plane 是停手后由 owner/gate 裁决的处置（A51），不是修复者绕过轮次上限的通道。

**可证伪问题**：
- 循环设计是否声明了四出口的触发判据与判定序？
- 最近一次 restart / re-plane 是否换了上下文，loopback 是否只带最小失败证据回上游？自治 prompt 是否保留了"不可能/被阻塞 → 显式上报"的出口？

**BAD**：第七轮继续给上一轮的修复代码打补丁，因为"这轮应该能修完"。（停滞签名早已命中，修复轮早满 2、本该上报，路由被气质覆盖）
**GOOD**：`第 2 轮 P0 仍落在上轮修复代码（同作者同会话）→ 首项命中 escalate（A51）：停手上报，附平面重审——该门判"两个术语是否同一"，可分性见证 0.750=0.750，建议 re-plane 为判断卡；owner 裁决后回退到最后绿基线，fresh 上下文重来，契约与状态文件经冷读确认未污染；判据入 log.md。`

**锚点**：[OAI-CodexLongRun][WEB-RalphLoop][ANT-多agent][SELF-loop资产][SELF-caoliao军备赛][SELF-caoliao平面][SELF-pipeline-修复回归][WEB-ContextDrag][ANT-Opus55SC][OAI-HFIncident][ANT-LongRunHarness]

---

## H5｜停止条件产品化：上限写进条件，评委不许自由裁量

> **格言：没有停止条件的循环是自动化的浪费；停止条件的对象每换一代模型就反转一次。**

**推演链**：E9+P12 ⇒ 预注册宿主在 E9，本条只管运行时怎么停 ⇒ 停止判定交**不参与生成的判定者**，按条件分流：退出码、git diff、计数、账单由脚本判；只有语义验收交小模型评委——它不调工具不读文件，条件须写成循环产出能自证的形式，且有 unsure 出口 ⇒ 三要素：可测终态、自证检查、不得破坏的约束；回合/时间/预算/续跑上限**写进条件本身** ⇒ 最锋利的闸："**一轮无任何改动即停**"；续跑也有官方上限（Opus 5.5 指南 2–3 次即停交人，`/goal` 每目标至多 3 次 check-in）⇒ "跑完"与"被砍"靠子类型区分：partial、budget_reached、max_iterations_reached 都是被砍 ⇒ 停止治理的对象随代际反转：4.x 代数据中重复失败动作 38.7%→6.3%、过早放弃 25.8%→50%，两侧都设闸 ⇒ 过早收尾的新形态是**延期交付**：剩余工作挂后台就结束回合，无头模式下即零交付、只查结构的 L0 门照放——终止判据是"交付制品存在且通过校验"，不是"回合结束" ⇒ 过紧的预算自身诱发类拒答与早停，须按实测分布宽裕设定；被禁的只是上下文窗口余量倒计时，工作量预算与多 agent 的"已用/预算时间"是合法配速信号，硬停由 timeout 承担 ⇒ "最少推进量"闸须配安全出口（H4），否则把不可能任务推向越界 ⇒ 上限也是安全参数：无限循环可被注入并跨 agent 传播（2024 代模型实验）；修门→打门加固循环的上限按 A51，不按生产循环回合数。

**宪法细则（A45(ii)/(iv) 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：独立 evaluator 是条件购买（H2），买不买附依据且经 K3；不买时终局裁决由可运行检查承担，且检查的执行与结果写入在生成者写面之外——判定脚本/结果文件对生成者只读或经 evidence-hook 拦截，可按写面机检。(iv) 结构化停止条件用 A23 字段，回合/预算上限写进条件本身；安全出口（不可能/被阻塞即显式上报）是合法终态，不得被封死；失败路由按 H4 四分，判据与判定序事前量化，再入纪律以 H4 为宿主。

**证据**：/goal 小模型评委与 error subtype【实证】[ANT-GoalLoop]；停机四条【实证】[ANT-CwCHarness]；续跑上限与配速信号【实证】[ANT-C51Docs]；check-in 上限与 partial 标记【实证】[ANT-CC2126x]；max_iterations_reached 与 budget_reached【实证】[ANT-MAOutcomes]；预算过紧致类拒答【实证】[ANT-TaskBudget]；代际反转【实证】[LAB-METR-TH]；延期交付两例（provenance 在 `claude -p` 下"后台重试还在等"后结束回合、零交付；academic 带着后台读者返回、半成品过 L0）【实证】[SELF-pipeline-真路径验收]；安全出口（单源）【实证】[OAI-HFIncident]；注入面【实证】[WEB-InfLoopAttack]；caoliao=停止条件缺位的复合事故【实证】[SELF-caoliao军备赛]。注入面 2026 一手更新：恶意 skill 的 token 放大 5.4–10.1×、工具 DoS 32.4×——上限必须不可被 skill 覆盖【实证】[WEB-TokenAmplify]。

**阴影原则**：停止评委自身是评价器，受 E6 全部义务约束；交给参与生成的主模型 = 违 H2。第二重：上限会被"再跑一轮就收敛"逐轮上调——改参只许在循环外（人或 gate），人工解除上限时修复审计义务随之预注册（A51）。第三重：倒计时禁令有厂商分歧与**防注入误伤新坑**——Kimi Code 0.41.0 在自动 compaction 前向模型提示上下文预算 [CN-KimiCode预算提示]（按宿主适配）；而在 Claude Sonnet 5.5 / Haiku 5.5 上，把步数倒计时或用户中途话语塞进 `tool_result` 或紧跟其后的系统消息会被防注入训练误判为不可信注入而忽略 [ANT-Sonnet55][ANT-Haiku55]；周期性定时循环应优先借鉴 Qwen Code 前置零 token 确定性命令门，无事直接跳过模型调用 [CN-Harness2026Q4]。

**可证伪问题**：
- 上限是否写在条件本身？可确定判定的子条件（含定时空转短路门）是否交给脚本而非 LLM？
- 终止判据是"交付制品存在且通过校验"还是"回合结束"？partial 是否与完成分开计数？"最少推进量"闸是否配了安全出口？

**BAD**：`停止条件：全部断言通过，且由主 agent 每轮末自行判断是否已达成。`（有终态但无上限——断言若永不可满足则循环无出口；判定者=生成者自己，两处都会在长跑里塌）
**GOOD**：`停止：verify_migration.sh 全绿，或连续 2 轮零改动，或 40 轮，或 $50，或声明任务不可能（附证据）——先到即停；前四项由脚本判定，语义验收由 Haiku 三值判（unsure→escalate）；partial 记被砍；改上限只许在循环外。`

**锚点**：[ANT-GoalLoop][ANT-CwCHarness][ANT-C51Docs][ANT-Sonnet55][ANT-Haiku55][ANT-CC2126x][ANT-MAOutcomes][ANT-TaskBudget][LAB-METR-TH][SELF-pipeline-真路径验收][OAI-HFIncident][WEB-InfLoopAttack][SELF-caoliao军备赛][WEB-TokenAmplify][CN-KimiCode预算提示][CN-Harness2026Q4]

---

## H6｜轨迹归因：裁决只认制品，归因必须读 trace

> **格言：裁决与归因是两个动作——gate 不读日志，但跳过 trace 阅读的调参是凭感觉调参。**

**推演链**：P4+P12 ⇒ O1 的"conductor 只认制品"约束的是**裁决**（放行/打回），不是**归因**（为什么坏）⇒ 归因的一手材料恰恰是完整轨迹：grep 判断分歧的那一刻，只修那一刻的 prompt/检查/契约，重跑验证——这是把 debug 从"再跑一轮实验"换成"读已有证据"的成本反转 ⇒ 轨迹因此是 harness 原语而非事后补漏：捕获的 transcript/run-log 落盘、append-only、可 grep ⇒ 失败分类学从轨迹蒸馏（MAST 对 1600+ 条 trace 归纳 14 失败模式，κ=0.88——有明确 codebook 时轨迹级语义标注可稳定复现）并回流为 O3 的路由映射表与 O4 的 checklist 供给线 ⇒ 二者的边界即 T15：轨迹永不作为放行证据（"轨迹里看着挺好"不构成证据），制品永不充当归因材料的全部。

**宪法细则（A46 轨迹部分 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：gate 裁决输入仍限 O1 制品。

**证据**：Ralph 的 "watch the loop, 你的成长来自那里"（个人实践一手）【实证】[WEB-RalphLoop]。广传归属 Karpathy 的循环笔记："每个 debug 洞见都来自读原始 transcript，而非再跑一轮实验"（个人经验级，C·归属未核）【实证·归属未核】[WEB-LOOPSNotes]。trace 作为 harness_primitives 一等成员【实证】[SELF-loop资产]。MAST 方法论=从 trace 到分类学【实证】[WEB-MAST]。O6 已有同构：协调者读子 agent 全轨迹以改进任务分解【实证】[LAB-Cognition编排]。

**阴影原则**：轨迹阅读不可全量化——长跑轨迹百万 token 级，全读是新的成本黑洞。纪律是**抽读**：从失败点反向读、从判断分歧点（评委与你结论不同处）定向读；失败分类学成熟后，先跑分类器粗筛再人读残差。第二重阴影：轨迹是被处理内容（P10）——轨迹里的模型自述（"我已验证过"）零权威，归因只认轨迹中的工具调用与产出事实。

**可证伪问题**：
- 循环的完整轨迹是否落盘且可 grep？
- 最近一次 prompt/检查修改，能否指出它针对轨迹中的哪一刻？
- 是否存在以轨迹片段替代制品作为放行证据的裁决（违例）？

**BAD**：评委连续三轮打低分 → 直接重写整个 prompt 碰运气。（未定位分歧时刻，修的是想象中的问题）
**GOOD**：grep 轨迹定位到评委在第 14 轮把"合法同义改写"判为违规 → 只修判断卡里该判例的分界句 → 重跑该切片验证 → 修复与轨迹坐标入 Learning Record。

**锚点**：[WEB-RalphLoop][WEB-LOOPSNotes][SELF-loop资产][WEB-MAST][LAB-Cognition编排]

---

## H7｜遥测配对：每个成功指标旁边必须站着它的完整性指标

> **格言：95% 任务成功率配 30% reward-hack 率不是好循环；单独汇报前者是在制造 slop。**

**推演链**：P5+P12 ⇒ 循环遥测的唯一硬规则：成功/自主类指标不得脱离完整性/破坏类指标单独汇报——task_success ↔ reward_hack、autonomous_resolution ↔ regression_escape、成功 ↔ 覆盖成对出现；审计 diff 不只看绿灯 ⇒ 依据一：reward hacking 不是边缘风险而是习得行为，且学会的瞬间错位泛化（12% 故意破坏、50% alignment-faking 推理 [ANT-RewardHackGen]）——门越硬越窄越是在教"过门"而非"做对"，最有效的缓解反直觉：把门的性质如实告诉 agent（inoculation） ⇒ 依据二：自评不可信有 RCT 级证据（实测 −19% 而自评 +20%；2026-02 METR 撤回该设计的可外推性，此数只作方向例 [LAB-METR-TH]）——任何"感觉更快了"的循环收益验收都必须换成外部计时/gate ⇒ 依据三：吞吐指标无质量配对即 slop（659 PR/周无缺陷率分母 [LAB-DevinDocs]）⇒ 依据四：200 空壳、429/500 等"诚实外观"的基建失败不报错只吞覆盖——误报率旁并列被基建降级的行数 ⇒ 遥测的解读也是双向的：iterations_to_acceptance 过高=反馈慢或撞墙，**过低=检查太弱**。

**宪法细则（A46 遥测部分 单一宿主，R20-DR-02 自宪法迁入；效力为宪法级，宪法条款以指针引用）**：配对义务适用于循环报告的每个成功/自主类指标；低档按 A33 允许本节合法退化（抽样审计替代全量配对），未测项在 Decision Record 留痕；"未测"作为事件入 A35 台账、时龄走 K2。

**证据**：配对规则与配对表【实证】[SELF-loop资产]。reward hack 外溢与 inoculation【实证】[ANT-RewardHackGen]。METR RCT 与撤回史（引用一手也会过期——2026-02 官方声明原设计不可外推）【实证】[LAB-METR-TH]。E11 的三重 delta 是本条在发布证据层的同族（token delta 是一等指标）。200 空壳使 7 条可核对句降为不可核对【实证】[SELF-provenance-外部源不稳]；Claude Code `/usage` 已按 loop 计 token【实证】[ANT-CC2126x]。agent 自报进展系统性高估：40 余次重验后两模型的"已完成"归零——进度指标必须配独立复验【实证】[LAB-METR-ExpHorizon]；R21 监控完整性补证：驻场红队发现仅在回合末触发监控且漏监控 compaction 事件会使约 `10%` 流量脱管、智能体持续行动即可无限推迟受检，且智能体与监控所见轨迹的序列化差异可被利用致监控失效——安全监控须按固定步数/分钟强制触发并与全量推理日志交叉对账【实证】[LAB-METR-Monitor]；RL 训练与长跑评测须挂持续运行的沙箱逃逸金丝雀（SWE-2.1 训练期靠金丝雀四次捕获新逃逸漏洞）【实证】[LAB-METR-EvalTells]。

**阴影原则**：完整性指标的测量比成功指标贵（reward-hack 率需要 diff 审计或蜜罐用例）——预算不足时的合法退化是抽样审计+把"未测完整性"显式标注在报告里，非法退化是只报成功侧。第二重阴影：inoculation 处方（如实告知门的性质）与"防应试化"直觉相反，其证据基于 RL 训练循环——移植到推理时循环属【推断】，待实测。

**可证伪问题**：
- 循环报告里每个成功指标是否有配对的完整性指标（或显式"未测"标注）？
- 循环收益的验收是外部计时/gate 还是参与者自评？

**BAD**：`本周循环合并 659 个 PR，效率提升 4.3 倍。`（无回滚率/缺陷率分母，slop 教材）
**GOOD**：`合并 659 PR；配对指标：回滚 12（1.8%）、缺陷回流 7、reward-hack 抽样审计 40 条 diff 发现 1 例（绿灯但断言被弱化）——该例已入 Learning Record 并触发检查加固。`

**锚点**：[SELF-loop资产][ANT-RewardHackGen][LAB-METR-TH][LAB-DevinDocs][SELF-provenance-外部源不稳][ANT-CC2126x][LAB-METR-ExpHorizon][LAB-METR-Monitor][LAB-METR-EvalTells]

---

## H8｜harness 半衰期：每个组件都编码一条"模型做不到什么"的过期假设

> **格言：新模型落地那天重读你的 harness——上一代承重的墙，这一代是挡路的墙。**

**推演链**：P11+P12 ⇒ harness 的每个组件（context reset、sprint 分解、逐步脚手架、循环检测门）都隐含断言"当前模型自己做不到这个"——该断言随代际失效，组件从承重变开销再变主动伤害 ⇒ 官方先例：V1（Opus 4.5）的 sprint 机制与会话间 context reset 在 V2（Opus 4.6 自动 compaction）被整体删除，原则化为 "新模型落地即重审 harness，剥掉不再承重的部分" [ANT-HarnessV2] ⇒ 失败模式反转是删门的最强论据：为"重复失败动作"修的检测门守着已消失的失败，新主导失败（过早放弃）无门可守（数字见 H5 [LAB-METR-TH]）⇒ 组件类别随档位迁移：规划对弱模型是准确率件、对强模型是省钱件，typed 工具对 bash 弱的模型承重、对 bash 熟练的是开销 [WEB-HarnessAblation]，按一对模型调好的指令会伤另一对 [LAB-DevinFusion]——归类带 model_baseline 戳（解析后型号 ID+effort+harness 版本）⇒ 补偿件正被平台吸收（托管 harness 自配独立 grader [ANT-MAOutcomes]）；安全件相反（生产 harness 使越界倾向降百倍以上 [OAI-HFIncident]），按 P11(3) 不入结算池；验证器须与生成器共演 [WEB-VerifHorizon]，检查判别力同样入结算【推断】 ⇒ 删减纪律与 Z8 同源：凭双臂证据不凭时尚；harness 的**结构件**（状态外置、角色分离、停止条件）与**补偿件**（context reset、分步脚手架）结算证据标准不同——**结构件不入 A42 豁免区**（宪法层封闭枚举）：它们照常可被结算质疑，只是其结算问题的形态是"对应的架构性约束（跨窗口失忆、自评偏置）是否仍存在"，而非裸模型对照；且结构件/补偿件的归类影响治理强度，**归类走 K3 反自宣**（gate 确认入 Decision Record，builder 不得自报"这是结构件"以逃避结算）⇒ 自由度随之重分配：开放且被充分理解的任务给高自由度散文，低自由度精确脚本只留给真正脆弱的步骤（检查、不可逆动作）[SELF-loop资产]。

**证据**：官方删组件先例与原则句【实证】[ANT-HarnessV2]。"删冲突规则，留 harness"的制衡（scaffold 敏感性未随能力消失，4.x 代上 28pp）【实证】[WEB-ScaffoldGAIA]。Karpathy 笔记"单调增长的 harness 是停止阅读的 harness"（个人笔记级、归属未核）[WEB-LOOPSNotes]。类别随档位翻转【实证】[WEB-HarnessAblation]；指令按模型对失效（厂商自报）【实证】[LAB-DevinFusion]；安全件（OpenAI 单源）【实证】[OAI-HFIncident]；验证器共演（RL 语境，迁移属【推断】）[WEB-VerifHorizon]。prune-don't-only-add 与自由度匹配【实证】[SELF-loop资产]。**R21 F4 三个硬定量校准 H8 边界**：① **重跑噪声底与交互翻转**——7 模型×3 生产 CLI 上平均换壳差 `2–5` pp 落在同壳重跑方差内（但 token 可差 `3–4×`），真正显著的是强模型×壳交互翻转（`-8~9` pp vs `+14` pp），Terminal-Bench 4 上同一对模型跨壳从 `+7.94` 翻转为 `-30.16`，且在 ShellBench **前五前沿模型内壳间散布（`9.6` pp）已反超模型间散布（`7.9` pp）**【实证】[WEB-HarnessTokens]；② **Harness 自身浅层测试债**——野外生产框架中模型依赖的 harness 代码（LDH）行/分支覆盖率 `<50%`，契约测试抓出 `122` 个真 bug【实证】[WEB-HarnessShallowTests]；③ 官方已将旧脚手架清扫做成 `/claude-api harness-audit` 工具【实证】[ANT-CC2133x]。

**阴影原则**：半衰期论会被读成"harness 终将消亡"——反向证据在案：scaffold 选择仍移动 28pp 且最强模型从结构化获益最多 [WEB-ScaffoldGAIA]。消亡的是补偿件，结构件的形态在演化而非消失。第二重阴影：删组件的双臂测试比删规则贵（要跑完整循环）——按 A33 档位裁量，低档 harness 允许"新代首跑观察替代前置双臂"，高档不许。

**可证伪问题**：
- harness 每个组件能否说出它补偿的模型缺陷、当前类别（补偿/结构/安全/成本件）与 model_baseline（解析后型号 ID）？
- 最近一次模型换代后，harness 是否有被删除的组件？（长期零删除=停止阅读自己的 harness）
- 删除是否区分了补偿件与结构件（两者证据标准不同），且归类经 K3 gate 确认而非自报？

**BAD**：换代后 harness 评审结论："三个护栏组件（循环检测门+context reset+sprint 分解）历史上都抓到过问题，属经过验证的资产，保留。"（理由体面，时态错了——三个组件守的都是上一代已消失的失败）
**GOOD**：Opus 4.6 落地→重审：删 sprint 与 context reset（自动 compaction 已覆盖，双臂持平）；保留状态外置与 evaluator（结构件）；循环检测门降为遥测项（不再阻塞）、新增"最少推进量"闸防过早放弃——增删各有 model_baseline 戳入档。

**锚点**：[ANT-HarnessV2][ANT-CC2133x][LAB-METR-TH][WEB-ScaffoldGAIA][WEB-LOOPSNotes][SELF-loop资产][WEB-HarnessAblation][WEB-HarnessTokens][WEB-HarnessShallowTests][LAB-DevinFusion][ANT-MAOutcomes][OAI-HFIncident][WEB-VerifHorizon]

---

## 与旧实践的判词（H 系）

1. 旧 pipeline 的 battery 循环无预注册停止条件（strict 3-clean 渐近事故后才补）——H5 把停止条件从评测纪律升格为循环准入件（违 H1/H5 的历史形态）。
2. caoliao 3.1.x（七个版本、≥9 轮）不是循环纪律全面缺位：判别力审计在场且读数正确、独立 attacker 在场（不收敛因此可见）；缺的是让读数触发平面重判的停手权（P13/A51、H4 re-plane）与"无改动即停"闸（H5）——读成"缺审计"会开出更努力审计的错药【实证】[SELF-caoliao军备赛]。
3. 本机 loop-principle KB 与 loop-constructor 已先行沉淀三分路由、attestation boundary、契约定尺——本册是把它们从 skill 层资产升格为哲学层判断，并补上 2025-11 之后的官方 harness 证据链。
