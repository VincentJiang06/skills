# 适配册：Claude 5 家族条款（R16 立，R20 重写，R21 F10 升级至 5.2/5.5 全系）

> 原则（T10/T13）：正文模型无关（S11），同厂跨档/跨点版本/跨时距差异下沉本册 + deploy 层 shim。✅官方一手 / 🔶推断 / 🧪待实测。基准日 2026-12-07；源 [ANT-C5Docs][ANT-C51Docs][ANT-Fable52][ANT-Sonnet55][ANT-Haiku55][ANT-PromptAudit][ANT-CC2133x]。
>
> **总图景（2026Q4 全系就位）**：现役四档为 **Fable 5.2（及受控同源 Mythos 5.2）· Opus 5.5 · Sonnet 5.5 · Haiku 5.5**（全系 1M 窗口 / 128K 输出 / 2026-06 知识截止 / Opus 4.7+ 统一 tokenizer）✅。官方默认推荐仍以 **Opus 5.5** 作主力日常底座，高 effort 评测仍不足或面对超长程硬核研发时升 **Fable 5.2**（亦可作 Haiku/Sonnet/Opus 的 Advisor 或 Orchestrator），速度与成本敏感场景降 **Sonnet 5.5 / Haiku 5.5** [ANT-Fable52] ✅。写作按**模型档位 × effort × 任务时距**寻址；相邻点版本（5.1→5.2、5→5.5）再次出现默认行为与 API 开关反转，model_floor 必须钉死具体点版本 ID [ANT-Fable52][ANT-Sonnet55]；官方文档页间存在代际时差，冲突以针对目标型号的新页为准 [ANT-SkillsGA]。

## ADC1｜Fable 5 / 5.1 与 Mythos 5 / 5.1（legacy 对照锚）

- ✅ **5.0（legacy）**：为前代写的规定性 skill 降质，前置 Z8 结算；索要推理回显触发 `reasoning_extraction` 拒答；长自治配 fresh verifier（fork≠fresh）与进度审计，不暴露上下文窗口剩余量倒计时 [ANT-C5Docs][ANT-TaskBudget]。
- ✅ **5.1（2026-09-01）**：抑汇报（"hold all findings"）与反格式旧补丁方向反转须先删再测；scope 指令压低未要求改动；子 agent 异步化省时间不降质；并行退化时用 turn-scoped system message 补批量指令 [ANT-C51Docs]。

## ADC1c｜Fable 5.2 / Mythos 5.2（2026-11-09 现役塔尖，R21 F3/F10 新增）[ANT-Fable52]

- ✅ **effort 重标定**：API 默认 `high`（Claude Code 默认 `medium`）；`low` 编码表现已逼近 Fable 5.1 高档，但在 `medium` 及以上写「直接回答勿深思」**不再能阻止 thinking**（与 5.1 反转），减思考只能降 effort。`low`/`medium` 长多步偶早停，补「未欠工作完结前勿停、遇普通障碍自行排障、仅真硬阻断或高危确认才停」。
- ✅ **代码所有权双刃效应（T13/S11 新实证）**：系统提示加入「你是代码库 owner…」可将重复代码整合率从 `<10%` 拉升至 `~75%`，但代价是输出 token 暴涨 `+70–80%` 且在 **`>50%` 运行中压倒「禁止顺手重构」禁令**——窄补丁与受控 diff 场景严禁挂 owner 人格措辞。
- ✅ **谨慎累积病（M2/M3 联动）**：记忆、笔记或 agent 定义中逐轮沉积的谨慎/请示措辞会在多智能体长跑中互相放大、冻结常规动作，须定期清扫非硬红线的泛化谨慎语。
- ✅ **子代理与顾问边界**：`xhigh`/`max` 会自发拉起审阅子代理（5.1 极少）；在子代理工具描述中写明其开销可使拉起数量减半。启用 `advisor` 工具时，Fable 5.2 执行器**只接受 Fable 5.2 或 Mythos 5.2 作顾问**；Opus 5.5 的「已答视为定论」在 5.2 上会损害自我纠错，勿跨代搬用。
- ✅ **前缀绑定硬 400 与单向思考兼容**：中途改 `system`、`tools`（含未锁定的动态 MCP 工具列表变动！）或早先消息再回传 thinking 块直接返 **400**（5.1/Opus 5.5 对工具表变动曾宽容，5.2 收紧为编辑；`prefix_mismatch_behavior: "drop_block"` beta 仅限排障止血，丢块增耗）；5.2 可读 5.1/Opus 5.5/Sonnet 5.5/Haiku 5.5 的 thinking 块，但 **Fable 5.1 及其他模型不可读 5.2 的块**（降级路由或分类器 fallback 会丢块重算）。旧 `computer_20251124` 除 Bedrock 外返 400，改用 `computer_toolset_20260801`。低上下文读者终局报告推荐 ASD-STE100 简明结构。

## ADC2｜Opus 5（legacy）与 Opus 5.5（2026-09-22 现役主力）[ANT-C5Docs][ANT-C51Docs]

- ✅ **Opus 5.5 默认底座**：默认 effort `medium`、thinking 恒开（`disabled` 与 `budget_tokens` 均 400），$4/$20 MTok（缓存读 0.05×）。删**模型内**验证劝诫（不删 P12 外置检查）；严重度过滤改「全量发现 + 独立过滤」（E6/O5）。
- ✅ **无人值守与粘贴护栏**：纯文本收尾只算汇报，配 checklist + 独立小模型判完成、同任务自动续跑 2–3 次即停交人（H5）；粘贴外部内容套随机 ID 标签作规则层护栏（非执行锁，S13）；不可能任务若封死澄清出口会使 hack 尝试升 3–6× [ANT-Opus55SC]。

## ADC3b｜Sonnet 5.5（2026-09-28，结清 R20 待发布挂账）[ANT-Sonnet55]

- ✅ **告别纯字面档（T13 档位重排）**：Sonnet 5 曾是「字面解释、须显式加 scope」的代表 [ANT-C5Docs]，而 **Sonnet 5.5 在全 effort 档均倾向主动补写未要求的测试、文档与辅助文件**，在 `xhigh`/`max` 更会完成后自启多轮复核与子代理——若需最小改动面，须反向补入「做完且检查通过即停，勿增未要求文件与额外复核轮」（实测在 `xhigh`/`max` 省约 1/3 成本）。旧 Sonnet 5 扩写型 shim 在 5.5 上升级为过度约束源，触发 A42 定向结算。
- ✅ **`between_tools` 取代 `disabled`**：Models API 报 `thinking.types.disabled.supported = false`（传即 400）、`between_tools.supported = true`（仅关首轮前置思考、保留工具间思考，限 `low`/`medium`/`high`；在 `xhigh`/`max` 或配 per-message effort 返 400）。严禁在 prompt 写「不要思考」（不可靠且会泄漏内部标签）。
- ✅ **中途消息防注入误伤（P10/H5 新坑）**：将用户中途输入或步数倒计时塞进 `tool_result` 或紧贴其后的中途系统消息，会被防注入训练误判为外部注入而静默忽略；用户话语必须作独立用户轮文本块追加，宿主提醒与用户原话严禁混入同一块。
- ✅ **JSON 与视觉工具**：`low`/`medium` 下结构化 JSON 易跳过思考致错，须提示「先想清楚再答」；密集图表/工程图配裁剪缩放工具在 `high` 胜无工具 `max` 且成本仅零头（S12）。

## ADC3c｜Haiku 5.5（2026-10-07 高吞吐/子代理档，R21 F3/F10 新增）[ANT-Haiku55]

- ✅ **思考与计费阶梯**：默认 adaptive thinking（`medium`），弃用 Haiku 4.5 的 `budget_tokens`（传即 400）；`disabled` 仅 `≤high` 可用；`xhigh` 多轮偶把整段回答写进 thinking 致可见文本为空（调用方须验空回复）。`≤100K` 输入享 $0.10/$0.50 MTok 超低价，越过 `100K` 跳升 5×（$0.50/$2.50）——子代理输入务必控在 100K 内（Z2/O10）。较 Haiku 4.5 换新 tokenizer 同文约 `+30%` token。
- ✅ **JSON×工具与搜索校准**：关思考配结构化 JSON 时易跳过必要工具调用（应开 adaptive 或声明「JSON 仅限最终回答、先调工具」）；长编码提示在 `low` 易早停或漏跑真实检查。给搜索工具注入当日日期 +「动态事实先搜、静态事实免搜」仅在免搜题增 `0–3%` 搜索，切忌写「一切当今问题必搜」（半数空耗且零提分）。同受 `tool_result` 中途消息误判影响。

## ADC4｜跨档共同义务（5.2 / 5.5 全线）

- ✅ **前缀完整性升格为硬协议（Z6）**：会话启动后锁死 `system`、`tools`（含固定 MCP 工具表顺序与集合）与历史消息；中途变参走 `mid-conversation-output-config`（per-message effort，需 adaptive thinking）或受支持平台的 mid-conversation system message，压缩走服务端 compaction。
- ✅ **forced tool use 与采样参数禁令**：Fable 5.2 / Opus 5.5 上强制工具选择返 400；全系现役省略 `temperature`/`top_p`/`top_k`（传即 400，A6 固定 seed 分支对 Claude 全线不适用）。
- ✅ **`stop_reason: "refusal"` 结构化处置**：现役全系安全分类器拒答统一返回 `stop_details.category`（`cyber`/`bio`/`frontier_llm`/`reasoning_extraction`/`general_harms`/`null`），编排器须识别该停止原因并走合规降级或人审，禁止盲目重试或诱导降级旧模绕过（[ANT-Opus55SC] 部署链最弱模型教训）。
- ✅ **skill 生命周期硬参数** [ANT-SkillLifecycle]：compaction 后每 skill 仅重附前 5k token、总计 25k；列表预算 1% 窗口、描述截断 1,536 字符（Z2/Z5）。

## ADC5｜Claude Code 宿主（至 `2.1.337`，R21 更新）[ANT-CC2126x][ANT-CC2133x]

- ✅ **隔离与后台纪律**：子 agent 默认 fork（放弃输入隔离，fresh verifier 必显式非 fork，H2）；后台或工具拉起的会话禁开 Auto-memory；技能设 `background: false` 可锁死前台会话防无头断尾。
- ✅ **插件束安全与审计原语**：收紧 `anthropic-skills`/`claude-ai` 命名空间防遮蔽；插件安装拒收 git/本地路径类 npm 依赖源，`claude plugin validate --strict` 拒含 `bin/` 插件，仓库内插件禁 `..` 越界 hook；hook 接收 MCP `built_in` 标记以区分可跑命令/控桌面的内置服务（S15/A52）。
- ✅ **换代与限流工具**：`/claude-api harness-audit` 可扫描为旧代模型写的循环上限/子代理/提醒脚手架（辅助 H8/Z8 结算，属候选发现非终审）；`CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS` 防无人值守子代理在模型限流时无限死等（O10）；`claude plugin eval` 已修组织强制插件漏挂 bug，仍缺时钟 delta [ANT-PluginEval]。
