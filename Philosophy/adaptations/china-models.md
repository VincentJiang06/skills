# 适配册：国产模型与编码宿主条款（R10 立，R20 重写，R21 F10 升级）

> 原则（T10）：skill 正文模型无关，厂商与宿主差异收敛到本册 + deploy 层变换，随演化复审。✅官方一手 / 🔶推断或未复核 / 🧪待实测。基准日 2026-12-07（R21 一手核证；前次 R20 2026-09-24）。
>
> **多元的主轴（【重构】）**：技能载体已全面收敛到 `SKILL.md`（本地 `.agents/skills` + 云端方舟/百炼原生 ZIP/目录托管 [CN-AgentsDir][CN-VolcBailianSkills]），宿主架构收敛到插件束（DSH "Everything is a Plugin" [CN-Harness2026Q4]）；真正的断裂面在 **(1) 思维链明密文版本分叉与静默失忆** [CN-VolcBailianSkills]、**(2) 请求名×服务端权重的静默重路由** [CN-静默替换]、**(3) 模型×宿主的缓存门槛与剪枝器阈值** [CN-缓存前缀][CN-DSH笔记]。适配键恒为（宿主，服务端版本串，effort 实际档）。

## AD1｜生态互通地图（2026Q4 部署目标分级）

- ✅ **中立本地根层**：`~/.agents/skills` 与项目 `.agents/skills`——Kimi Code CLI `2.9.x`、DeepSeek Harness（DSH `v0.2.1+`，顺位 `.dsh/skills`→`.agents/skills`）、小米 MiMo Code 均原生扫描；Qwen Code `v0.29.x` 用 `~/.qwen/skills`（支持跨 worktree 共享项目记忆与 `@` 唤起 Claude Code / Codex 协同）[CN-AgentsDir][CN-Harness2026Q4]。交集写法 = 单顶层目录 + kebab-case `name`（1–64 字符，无首尾或连续连字符）+ 非空 `description`（禁尖括号以兼容百炼审查 [CN-VolcBailianSkills]）。
- ✅ **云端原生 `SKILL.md` 托管层（R21 扩容：百炼自重包装层升格）** [CN-VolcBailianSkills]：
  - **火山方舟 Managed Agents**（`/api/v3/skills`）：支持单 ZIP / 单 `SKILL.md` / 多文件上传（≤500 文件，解压总计 ≤120MiB），可选 `protection_enabled: true` 注入防正文直出保护指令，配套 `Memory Stores`、`Dreams` 与 `Vaults`。
  - **阿里云百炼 Model Studio**（`Agent Skills`）：原生接收根目录含 `SKILL.md` 的 ZIP 包（≤10MB），自动内容审查（`checking`→`active`/`rejected`），挂载到智能体时**强制绑定具体版本号**（新版本不影响存量挂载），删除为不可恢复硬删除（已挂载引用即失效，O9）。
- 🔶 **重包装层（进一步收窄）**：仅剩传统低代码工作流端（如旧版 Coze / 智谱清流）仍需 OpenAPI 插件化转换；MiniMax Mini-Agent 支持 Claude Skills。
- ✅ **DSH 插件束架构** [CN-Harness2026Q4][SELF-publish-多端回执验真]：DeepSeek Harness 基于 Cordis（`arXiv:2608.25512`）确立 `Everything is a Plugin`（话题标签 `dsh-plugin`）；向公共生态发布含红队/安全词或强制中文输出规范的技能时，留意外部静态扫描器的关键词误报（必要时拆分纯静态防御发行包）。

## AD2｜思考回传契约与明密文分叉（R21 重大防坑升级）[CN-think不可压][CN-VolcBailianSkills]

- ✅ **原样回传仍是铁律，但新增「明文 vs 密文」同型号点版本分叉**：
  - **明文回传族**（如 `deepseek-v4-1-flash-261017`、`doubao-seed-2-0-pro-260215`、`glm-5-2-260617`）：原样拼回 `reasoning_content`（DeepSeek 漏传返 400）。
  - **密文回传族**（`doubao-seed-evolving`、`doubao-seed-2-1-pro/lite-260915`、**以及从明文静默切换为密文的 `doubao-seed-2.0-lite-260428`**）：模型真正用于推理的完整思维链在 `encrypted_content`（Chat/Responses API）或 `signature`（Messages API）中，`reasoning_content` / `summary` **只是摘要**！**漏传密文或只回传摘要不会触发 API 报错，但直接导致多轮工具推理断层降质**（且仍按完整思维链计费）；流式响应下密文在正式文本前以 `content` 与 `reasoning_content` 均为空的独立 chunk 下发，流式合并器若只读文本 delta 必丢密文；密文篡改或截断则返 `Invalid signature`。
- ✅ **中途换模与关思考硬错误**：Moonshot Kimi 官方警告中途切入 K3 系生成高度不稳；GLM-5.3、Kimi K3/K3.1 不可关思考（传 `disabled` 即失败）；推荐 Agent 场景显式设 `max_tokens ≥ 128000` 防长工具 JSON 截断 [CN-VolcBailianSkills]。
- ✅ **effort 词表有损静默映射**：DeepSeek `xhigh→high`、`ultra→max`；方舟按表映射——跨厂迁移须按（宿主×服务端版本）重标定 [CN-静默替换]。

## AD3｜工具 schema、内置服务端工具与兼容层盲区

- ✅ **Schema 交集**：`object` 根 + 全属性入 `required` + `additionalProperties: false` + 禁 `minLength`/`maxLength`/`minItems`/`maxItems` + 英文 `snake_case` 函数名 + 防御性入参校验（strict 仍偶发畸形参数）[CN-ToolSchema]。
- ✅ **`tool_choice` 与思考互斥**：DeepSeek、Kimi、GLM 在默认开启思考时强制指定工具均返 400 或不支持（与 Claude Fable 5.2 / Opus 5.5 同构，S12）。
- ✅ **服务端内置工具普及**：`DeepSeek-V4.1-Flash-1017` 与全套 App API（2026-10/11）已在服务端原生提供 `deepseek_web_search`（含 Deep Thinking 多步搜索）、`deepseek_read_url`、文件解析与安全审查 [CN-Harness2026Q4]——在支持宿主上评估自建搜索技能须与内置工具跑 E11 双臂，零增益则按 `(skill × host × model)` 定域退役 [SELF-retire-按宿主退役]。
- ✅ **兼容端点静默丢字段**：DeepSeek Anthropic 兼容端点仍忽略 `tool_result.is_error`、`cache_control`、`mcp_servers` [CN-静默替换]——报错信号必写进 `content` 正文。

## AD4｜上下文、缓存、Worktree 与零 Token 定时门

- ✅ **会话内参数锁定保缓存**：方舟与百炼均要求同一 Session 内采样参数、`thinking`/`reasoning_effort`、工具定义与 System Prompt 完全稳定，任一微改即重置上下文缓存 [CN-VolcBailianSkills]；缓存门槛按模型×宿主跨 `256–8,960` token [CN-缓存前缀]。Kimi Code `2.9.0` 默认改为按需加载 MCP 工具以省常驻上下文，并修复 `compaction_trigger_ratio < 0.85` 丢弃压缩的缺陷 [CN-Harness2026Q4]。
- ✅ **并行 Worktree 与记忆共享**：Kimi Code（`kimi -w`）与 Qwen Code Web Shell 均已内置每会话独立 Git worktree 防并行写冲突，Qwen Code `v0.29` 支持 worktree 共享原工作区项目记忆 [CN-Harness2026Q4]（写面隔离仍守 O6/M5）。
- ✅ **定时巡检的零 Token 前置门（P13/H5 典范）**：Qwen Code `v0.26+` 定时任务支持先执行一条普通确定性命令门禁，无新事件即跳过当轮模型调用、零 token 消耗 [CN-Harness2026Q4]——周期性监控循环一律优先挂 D 面空转短路门。
- 🔶 **有效窗口与上下文预算提示分歧**：标称 1M 窗口无独立全窗口保质复现，DSH 默认 `0.8` 窗口压缩 [CN-DSH笔记]；Kimi Code 压缩前向模型暴露上下文预算 [CN-KimiCode预算提示] 与 Anthropic 禁上下文倒计时仍呈宿主分歧。

## AD5｜写法偏好与剪枝头硬约束

- ✅ Markdown 标题+分隔符结构、checklist/rubric 化验收优于散文劝诫 [CN-Markdown][CN-K2rubric]；首文件受 DSH 8,192 字符工具结果剪枝头约束，大技能必拆索引 + `references/` 并用测试钉住首文件长度与引用存在性 [CN-DSH笔记]；硬约束走 hook 且防配置错误静默 fail-open [CN-QwenCodeHooks]。
- 🧪 32K/64K/128K 规则服从率曲线与中英文正文双臂对照仍待实测 [CN-eval空位]。

## AD6｜时效风险与命名陷阱

- ✅ **请求名 ≠ 权重版本**：`deepseek-flash` 持续演进至 `V4.1-Flash-1017`、Qwen 演进至 `Qwen4-Max`、Moonshot 演进至 `Kimi K3.1`、智谱演进至 `GLM-5.3` [CN-静默替换][CN-Harness2026Q4][LAB-METR-EvalTells]——`model_baseline` 严禁只记泛化别名（A37）。（注：本 KB 正文引用 Moonshot 模型型号时写全称 `Kimi K2` / `Kimi K3.1`，以免与宪法机制库 `K2`/`K3` 混读。）
- ✅ 旧版归档 `kimi-cli` 无参自动拉取远程安装脚本的历史风险仍需在新环境排查 [CN-AgentsDir]。

## AD7｜中文基建面

- ✅ 中文 DOI 非 Crossref 注册机构分流、命令行解析固定 `LC_ALL=C` 或读机读 JSON 字段、评测按语言分层报告维持常设义务 [SELF-provenance-外部源不稳]（E10）。
