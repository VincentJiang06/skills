# DSH Attacker · 静态审查使用指南

2.0.2 是本地宿主兼容候选版。它用一个 DSH agent 审查一份已选定的 diff、设计、规范或知识库摘录。DSH 内的官方 DeepSeek Flash 从两个互补视角阅读同一版本，交付一份报告。报告列出可定位的问题、影响、修正建议，以及可能改变结论的材料缺口。

## 安装与首次使用

以下命令安装市场当前公开的版本。使用本地兼容候选版时，请选择候选目录中的运行器。

```sh
clawhub install dsh-attacker
```

```sh
skillhub install dsh-attacker
```

以市场 CLI 回执中的安装位置为准。2.0.2 候选版的技能目录包含 `SKILL.md`、本指南、`LICENSE.md`、两份 `references/` 手册和 `scripts/` 下的两个 Python 文件。手动安装到 DSH Desktop 时，可将整个目录放入 `~/.dsh/skills/dsh-attacker/`，再打开 DSH 会话，确认技能可见并选中官方 DeepSeek Flash。

在当前 DSH 会话中直接提交审查问题和脱敏材料。

> 使用 dsh-attacker 审查下面的退款规则和对应 diff。用户可申请的金额范围写在规则第 3 节。请核对实现是否保持这个范围，标出证据位置、影响和修正建议。用中文回复。

> 用 dsh-attacker 复核这次修订。下面依次是上次两条问题、原版本和新版本。请逐条对照，再检查改动附近是否引入了新问题。

当前 agent 完成两种视角的阅读、证据核对和报告写作。不要在 DSH 会话内启动命令行入口、另开 headless 会话或委派子代理。

## 从 DSH 外启动一次审查

市场安装已包含运行器。此入口适用于 macOS、Python 3.9+ 和可信的 DSH Desktop **0.2.3-alpha.2** 或 **0.2.3-alpha.3**。先为 DSH 的官方 DeepSeek 适配器配置 `DEEPSEEK_API_KEY`。该变量仅供可选的外部启动方式使用。Python 通过本机 DSH 启动一次 headless 审查，模型请求由 DSH 的官方适配器发送。审查材料会交给该服务，请先脱敏。

将 `<installed-skill>` 替换为安装回执里 `dsh-attacker` 的完整路径。用 `--question` 单独指定问题，标准输入只放材料。

```sh
python3 "<installed-skill>/scripts/dsh_review.py" \
  --question '核对退款范围在这次改动前后是否一致。' \
  --receipt review.json < review-packet.txt
```

在源码仓库根目录可使用兼容入口 `python3 tools/dsh-attacker/review.py --question '核对退款范围' < review-packet.txt`。两个入口均支持 `--help`。要核实终端入口，传入 `--dsh "$(command -v dsh)"`。运行器按宿主版本启用原生工具注册服务，关闭所有工具提供方和 PTC，派发前检查工具数为零。回执的 `review.host_version` 取自所选可执行文件的版本检测结果，`review.request_model` 记录 DSH 实际派发的模型路由。`--receipt` 可省略。如需保存，请指定新文件。回执可能包含审查材料的引文。

## 如何核对报告

- **准备原文。** 保留文件名、版本、契约和 diff 的 hunk 头及上下文。测试结果可作为已提供的材料，注明执行者、日期和版本。技能只作静态阅读。
- **检查 diff 引文。** 命令行报告引用材料中的具体行。渲染器校验行号与旧行、新行或上下文标记，直接复制原始行内容。格式或证据校验失败时，此次审查结束，不交付未经校验的报告。该校验只覆盖 diff 包；纯文本输入（含命令行的文本模式）没有本地校验，由同一 agent 回到原 hunk 自行核对每一处引文，无法确认时省略引文并说明需要补哪段材料。
- **检查结论。** 两个视角各自关注什么问题、这些行能否支持所述影响、应如何修正，都属于同一模型的判断。若结论为零项，仍应注明核对了哪条契约和哪些材料。修订复核应按原问题编号指出已修复、部分修复、仍存在或无法判断的路径。
- **理解评估来源。** 发布评估在运行之外核对预先登记的盲题及其客观证据。已有人工评分只适用于它实际覆盖的样本。运行时不调用外部裁判或第三方模型。

[审查方法](references/review.md) · [交付格式与复核示例](references/report.md)

## 升级与发布

从 0.5.x 升级时，先将旧目录备份到技能搜索路径以外，再安装完整的新目录，避免旧版脚本与调度卡继续被加载。历史报告可以作为有版本和来源的复核材料。

GitHub、ClawHub 与腾讯 SkillHub 使用 slug `dsh-attacker`。可在安装后查看 `SKILL.md` 的版本及 `scripts/` 内容确认取得的包。各市场的实际可用版本以平台记录为准。

[GitHub 源码](https://github.com/VincentJiang06/skills/tree/main/skills/dsh-attacker) · [ClawHub 格式规范](https://docs.openclaw.ai/clawhub/skill-format) · [腾讯 SkillHub 发布说明](https://skillhub.cn/ai/release.md)
