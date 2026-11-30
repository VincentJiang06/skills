# 用一个 DSH agent 运行静态审查

2.0.1 在同一个 DSH agent 内用两个互补视角阅读同一份脱敏 UTF-8 材料，输出一份报告。模型由 DSH 的官方 DeepSeek Flash 路由提供。已经在 DSH 会话中时，直接使用 [dsh-attacker 技能](../../skills/dsh-attacker/)，在当前会话内完成阅读、核证和写作。

## 从 DSH 外运行

需要 macOS、Python 3.9+、可信的 DSH Desktop **0.2.3-alpha.2** 和已为 DSH 官方适配器配置的 `DEEPSEEK_API_KEY`。Python 运行器只通过本机 DSH 启动一次 headless agent。它在派发前核对官方模型路由、会话和零工具设置。DSH 负责模型请求，密钥应始终放在审查材料和回执之外。

市场包包含入口 `scripts/dsh_review.py`、本地证据渲染器 `scripts/diff_report.py` 和所需手册。将 `<installed-skill>` 换成市场安装回执中的技能目录。

```sh
python3 "<installed-skill>/scripts/dsh_review.py" \
  --question '核对这段政策的默认期限，注明冲突的条款。' \
  --lenses Coherence Evidence \
  --receipt review-receipt.json < policy-excerpt.txt
```

在源码仓库根目录可以使用兼容入口。

```sh
python3 tools/dsh-attacker/review.py \
  --question '这次改动是否保持给定契约？' < review-packet.txt
```

用 `--help` 查看可选参数。`--question` 是操作者问题，标准输入只放待审材料。`--lenses` 选择同一 agent 要使用的两个视角。`--receipt` 可省略。指定回执时请选择新文件，回执中的来源行可能引用原始材料。成功输出一份报告，失败时检查退出状态和诊断。

## 核对 diff 引文

运行器从冻结的材料建立行号索引。模型选择证据行号和行的类别。渲染器复核其在 hunk 中属于旧行、新行或上下文，逐行复制原文，保留标记、缩进和尾随空白。模型撰写的判断和建议与这些来源行分别呈现。格式或证据校验失败时运行结束并报告原因，不显示未通过校验的候选结论，也不另开会话纠正。证据是否足以推出结论仍需读者核对。

纯文本 DSH 会话按 [审查手册](../../skills/dsh-attacker/references/review.md) 回到原 diff 核对行和所属侧，缺原文时省略引文并索取缺失的 hunk。运行器和会话审查都只作静态阅读，均不得运行目标代码或测试。

## 评估记录

离线评估使用预先登记的盲题和客观原文比对。引用既有人工评分时须指明其样本及范围。运行时只读取当前审查材料和技能手册。[2.0.1 验证记录](VALIDATION.md) · [八份 diff、冻结评分表与复测命令](evaluation/v2.0.1/) · [2.0.0 历史记录](VALIDATION-2.0.0.md)
