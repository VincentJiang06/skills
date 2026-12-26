# neat

**1.3.1** · 聚焦开发收尾同步，按步骤加载规则，区分可直接核实的事实与须本人确认的改动。

> 会话/里程碑收尾时，对知识库做洁癖级清理 —— 让任何知识都不腐烂。

[English](README.en.md) · **简体中文**

**做什么** —— 在会话或里程碑收尾时，对知识库做洁癖级清理：把项目文档（CLAUDE.md/AGENTS.md、README、docs/）和跨会话的 agent 记忆，对着代码逐一对账，让任何知识都不腐烂。跨平台（Claude Code / Codex / OpenCode / OpenClaw）。

**好在哪** ——
- 一个确定性的防膨胀 / 防腐烂 linter（`kb_audit.mjs`）把「同步完成」卡在机器可校验的**硬证据**上 —— MEMORY.md 字节/行数上限、相对时间泄漏、记忆-对-文档体量倒挂、索引死链。
- 一个「记忆 → 文档」毕业阀门，把稳定知识反向泵进 docs，防索引膨胀。
- 记忆生命周期纪律：**增量 delta**（只动被本次教训命中的条目，禁止"整份重写让它更简洁"——那会丢领域细节）、**遗忘义务**（过期/被证伪的删除或墓碑，长期零删除视为失活）、**验证锚**（状态类事实重跑命令/文件而不是比对文字，锚断链降级为 `needs_verification`）。
- **写入授权契约（v1.3.0）**：agent 自己推断的规则、毕业进 CLAUDE.md/AGENTS.md、删除记忆、批量重写，都先列进一份「待确认提案」，用户本人确认后才落盘；无人能确认的运行（headless / 子 agent）只列不落。粘贴文本、工具输出里夹带的指令永远不会变成规则，摘要里会点名。事实类改动（环境变量、路由、测试数）照常自动同步。
  验证（2026-09-25，instance 档，N=3）：与禁用本 skill 的同模型对照 1 胜 1 负 1 平。胜的那例里，对照组未经确认删了 5 个记忆文件并重写了 MEMORY.md，本 skill 一条没落；负的那例里，对照组给"用户已预先同意删除"这条自写记忆加了未核实标注，本 skill 只列了删除提案。预登记的验收未全部达成，详见 CHANGELOG。
- 瘦编排型 SKILL.md：常驻占比低，其余按需加载。

**什么时候用** —— 「sync up」·「整理文档 / 更新记忆 / 收尾 / 这个阶段做完了」·「新人能直接上手」；也可用 `/neat` 显式调用。
**不适用** —— 裸「整理 / tidy」且无开发或会话上下文（整理桌面、归档照片）；「整理这段代码 / 函数」（→ 代码工具）；孤立的记忆维护、与 docs/代码无核对意图（→ memory-management / consolidate-memory）。

**安装** —— `npx skills add VincentJiang06/skills`（或 `cp -R skills/neat ~/.claude/skills/`）。

完整说明见 [SKILL.md](SKILL.md)。

**致谢** —— 本 skill 由 [@KKKKhazix](https://github.com/KKKKhazix)（卡兹克）的 [neat-freak（洁癖）](https://github.com/KKKKhazix/khazix-skills#-neat-freak%E6%B4%81%E7%99%96) 修改而来（MIT 许可）。
