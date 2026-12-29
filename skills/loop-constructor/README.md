# vince-loop-constructor

**1.0.0** · 统一多宿主自治 AI 编程闭环与多代理编排设计（通用 / Codex CLI / Claude Code / Antigravity / 国产编码宿主）。

> 只设计、只校验、绝不执行目标代码 —— 输出可直接按阶段落盘运行的 `.loop/<slug>.loop.{json,md}` 蓝图。

[English](README.en.md) · **简体中文**

## 核心能力（1.0.0 破坏性升级）

- **单技能统一五类宿主（退役 `vince-loop-constructor-codex`）**：通过 `target_runtime` 按需单选加载对应宿主适配册（`portable` / `codex_cli 0.180.0` / `claude_code` / `antigravity_gemini` / `cn_coding_host`），消除同职并挂冲突，且在 D1-B 裁定下移除陈旧嵌入式 `loop-principle/` 目录（4 条历史微原则已吸收至 R21 参考文档，仅保留自包含概念对照表与可选外部 `$LOOP_PRINCIPLE` 指针）。
- **先校验结构，再独立复核。** `scripts/lint_loop_design.mjs` 校验字段、模型别名、配额、通道顺序、断言归属和依赖。`scripts/lib/shell_exit_parser.mjs` 只拦截空命令、原始换行、纯注释、明确的空操作和缺少前置 `pipefail` 的指定管道尾部。复核者按 `assets/fresh-reader-checklist.md` 逐项判断重定向、子 Shell、复合命令和失败样例的实际退出状态。`FAIL` 或未解决的 `UNSURE` 都阻止落盘。18 项判断的责任分配见 `assets/judgment-ledger.json`。
- **保留命令原文。** `scripts/render_loop_doc.mjs` 支持 stdin（`-`），拒绝不规范的受保护文件名、`--slug` 冲突、符号链接和目录碰撞。Markdown 中的命令保留原始字节，普通文本中的链接按字面显示。逐个替换文件时，若第二次重命名失败，恢复第一个文件的原状态。
- **O10 多代理拓扑与配额治理**：默认 `single_agent`，仅在存在互斥写面或分裂事实时启用 `subagent_tree` / `programmatic_workflow` / `blackboard_swarm`（强制零写权 `swarm_monitor` 与盲评后聚合），配额上限归协调者/宿主硬持。
- **外部动作与巡检。** 按 `cli_api_url` → `bounded_ax` → `fresh_screenshot` 降级，为跳过的通道提供 T19 证据。不可逆操作必须声明外部变更，绑定宿主单次收据，由人确认并按 `require_v3` 回读提交后的持久状态。仅可逆操作可停在 `UNVERIFIED@V2`。Qwen 巡检区分健康、漂移和工具故障。

## 适用与排除

- **适用**：多轮写测改、大型重构迁移、定时巡检、CLI+GUI 混合任务、多代理并行/配额治理、检查点与断点续跑、旧版 `.loop/` 升级重审，或显式调用 `$vince-loop-constructor`。
- **排除**：单条 Codex 提示词改写（`vince-codex-prompt`）、直接动手修 bug/TDD（`vince-tdd`）、普通代码循环、创建/升级 skill（`vince-skill-creator-max`）、只读方案挑刺（`vince-attacker`）、独立模型选型（`vince-model-pyramid`）、代码契约重建（`vince-reorganize-logic`）及修改外部知识库。

完整规范见 [SKILL.md](SKILL.md)，变更记录见 [CHANGELOG.md](CHANGELOG.md)（仓库维护测试集 `evals/run_all.mjs` 仅用于开发/发布自检，不随云端运行时包发布）。
