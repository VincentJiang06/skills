# 适配册：OpenAI GPT-6.x 与 Google Gemini 4 / Antigravity 条款（R21 F10 新增）

> 原则（T10/T13）：skill 正文保持模型与宿主中立（S11），OpenAI Responses/Codex 栈与 Google Gemini 4 / Antigravity 宿主的专有协议、前缀约束、多模态切片与多代理拓扑差异收敛于本册 + deploy 层变换。✅官方一手 / 🔶推断 / 🧪待实测。基准日 2026-12-07；源 [OAI-GPT6][OAI-GPT62][OAI-ServerCompact][WEB-Gemini3][GDM-Gemini4][GDM-GeminiAPI]。
>
> **总图景**：两家在 2026Q4 同步确立了「高深推理旗舰 + 高效执行搭档」的双层配对——OpenAI 为 **GPT-6.2 Astra + GPT-6.2 Sol（及 GPT-6.1 Sol）** [OAI-GPT62]，Google DeepMind 为 **Gemini 4 Carbon / Argon + Gemini 4 Hydrogen / Neon**（配 Antigravity **Orchestrator** 会话内自动混模）[GDM-Gemini4] ✅。同时两家在「如何中途改规则/工具而不毁缓存与推理状态」上给出了结构化 API 原语（OpenAI 加密 `compaction` + `additional_tools`；Gemini Interactions API `system_input`），彻底淘汰手工篡改历史消息前缀的旧式 harness 做法（Z6）。

## ADG1｜OpenAI GPT-6 → GPT-6.2 Astra / Sol 家族适配 [OAI-GPT6][OAI-GPT62]

- ✅ **对技能冲突超敏与跨档剪刀差**：Astra 对 `SKILL.md` 与 `AGENTS.md` 极度敏感——含糊或冲突规则会使其**直接暂停等待而非强行折中**，存量菜谱式步骤指导须按 Z8 清理；同时帮 Sol/Luna 补的显式指导常过度约束 Astra（T13 同厂剪刀差）[OAI-GPT6]。
- ✅ **前缀编辑丢弃推理项（GPT-6.2 新硬约束，Z6）**：自 GPT-6.2 起，Responses API 在中途修改历史消息（如改写早先 `developer` 消息或工具调用）、发生特定换模（含模型降级）或跨用户/组织切换时，**自动丢弃此前的 reasoning items**，导致质量下降并重做推演多耗 token [OAI-GPT62]。会话开始后严禁原地改写历史前缀。
- ✅ **`instructions` 位置反转**：GPT-6.2 起 Responses API 的顶层 `instructions` 字段被追加在 `input` **之后**；凡需跨轮复用并命中 prompt cache 的常驻指令，必须放进 `input` 数组首条 `developer` 消息，顶层 `instructions` 仅留给当轮一次性指引 [OAI-GPT62]。
- ✅ **默认简洁与终局去速记**：GPT-6.2 Astra 默认行文直接简洁（旧提示中的泛化“be concise”可删）；长跑或多代理任务后，模型易把内部推理或子代理通讯速记带进最终回复，须提示「将最终回答视作读者首次接触你的工作，完全自足重写，禁带内部速记与缩写」[OAI-GPT62]。长任务不支持 `service_tier: flex`，改用 Background mode（2h/8h 窗口）。

## ADG2｜OpenAI 服务端加密压缩与增量工具契约 [OAI-ServerCompact][OAI-EvalsSunset]

- ✅ **加密不透明 `compaction` 项**：启用 `context_management: [{type: "compaction", compact_threshold}]` 后，流式超阈值自动产出不透明加密 `compaction` 项（`store=false` 兼容 ZDR），若有动态配置变更则紧跟一条 `configuration_update`（保留最新 `reasoning.effort` 与 `text.format`），回放时须严格保序原样传回 [OAI-ServerCompact]。
- ✅ **工具声明跨压缩存活分流**：中途以 `additional_tools` 输入项追加的工具按序封入加密 `compaction` 项跨多轮压缩存活；仅在单次请求顶层 `tools` 数组传入的工具不入该项，后续需要的轮次须重传；Hosted MCP 仅保存 `server_label`，后续请求须重供端点与凭证 [OAI-ServerCompact]。
- ✅ **Evals 平台关停结清**：官方 Evals 已于 2026-11-30 正式关停并迁往 Promptfoo 等仓库内可运行方案 [OAI-EvalsSunset]——评测集与判分器一律驻本地版控（E11）。

## ADG3｜Google Gemini 4 四档能力与配额分工 [WEB-Gemini3][GDM-Gemini4]

- ✅ **四档角色映射（全系 1M 输入窗口，省略 `temperature`/`top_p`）**：
  - **Carbon**（$2/$10 MTok）：极限多步调试、跨子系统重构、网络安全与开放科研，默认消耗更多 token 跑深度探索与长验证环——作主架构师、协调者或对抗验证官，**切忌无预算门控并发扇出多个 Carbon 实例**（见 ADG5 与 [SELF-quota-并发扇出耗尽]）。
  - **Argon**（$2/$10，缓存读 95% 折扣）：主力复杂工程与专业文档/金融/法律分析，直答少套话。
  - **Neon**（$3/$15，缓存读 $0.15）：高推理强度 + 强中途纠偏顺从度（steerability）与低捏造率。
  - **Hydrogen**（$1.50/$7.50 全窗口平价，最高 1M 输出，`low`/`medium`/`high`/`xhigh` 四档平滑递进）：高速执行引擎，擅长原生并行批量文件读取与局部精准补丁——多模型工作流中的首选 worker / 快速初筛档。
- ✅ **动态混模优胜单模死扛**：Antigravity **Orchestrator** 在单会话内动态混切 Carbon 与 Hydrogen，在 Terminal-Bench 4.0 取得近 Carbon 成功率的同时平均省 `24%` 配额、提速 `19%`（厂商自报）[GDM-Gemini4]（O10）。

## ADG4｜Gemini API 服务端文件切片与会话中途指令 [GDM-GeminiAPI]

- ✅ **「先廉价粗扫、再高分精读」原生文件切片（S12/Z2）**：通过 Files API 上传一次 PDF/Office/音视频复用 URI，先以 `content_layers: ["page_text"]`（或字幕/低分预览）全篇粗扫定位目标页/表区/时段，再仅对目标页请求 `resolution: "high"` 的 `page_image`（或指定 `sheet_index`/`visible_cells`）——服务端原生切片计费，无需在客户端 harness 内跑 LibreOffice/PDF 渲染器/ffmpeg 污染磁盘与沙箱。
- ✅ **保缓存的中途规则与工具热更新**：Interactions API 支持在中途传入 `type: "system_input"`，在**不击穿 prompt cache** 的前提下追加会话期规则，并按 `removed_tools` 先于 `added_tools` 的顺序原地替换工具定义；官方明示此层仅作编排引导，**后端仍须对每次工具调用独立鉴权，且严禁将外部或用户不可信文本拼入 `system_input`**（P10/S13）。

## ADG5｜Antigravity 宿主三协调基底、插件束与浏览器铁律 [GDM-GeminiAPI][WEB-MCPApps][SELF-quota-并发扇出耗尽]

- ✅ **三类多代理协调基底按耦合选型（O10）**：
  - **子树派发（`invoke_subagent`）**：单点独立委托（`research` 只读无网沙箱、`browser` 默认走轻量 `flash` 档并凭宿主注入的 `BROWSER_HOST_FACTS` 系统事实核验子代理自述防伪造、`self` 完整能力）；共享配额窗下严禁一次性扇出大批量 `inherit` 重型子代理 [SELF-quota-并发扇出耗尽]。
  - **代码编排（`run_workflow`）**：编排逻辑本身是确定性阶段流水线或大扇出聚合时，写成 Python 脚本（`parallel`/`pipeline`/`phase`）把编排关进 D 面代码（P13/G1）。
  - **共享黑板蜂群（`/swarm`）**：仅在用户显式启用或技能规程指令时开启；写手用 `workspace: "share"`/`"branch"` 隔离写面，配**零业务写权的定时 `swarm_monitor`** 按消息序号 `#seq` 点名唯一阻塞方解死锁，任务完结先合入代码再 `kill`（`kill` 连带销毁分支工作区）。
- ✅ **插件束与 MCP Apps（S15/A52）**：定制资产优先按 `plugin.json` 原子打包（skills + agents + rules + hooks + MCP）；交互式工具走 **MCP Apps（`SEP-1865`）** `ui://` 沙箱 iframe，利用 `structuredContent` 喂视图防撑爆模型上下文，将纯界面操作设为 `visibility: ["app"]` 对模型隐藏 [WEB-MCPApps]。
