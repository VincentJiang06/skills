# 2.0.1 评测复查

本目录含八份自编静态补丁材料、预先登记的评分表、原始离线评分器和 DSH 重跑入口。Python 3.9 或更高版本即可离线核对。以下命令均从仓库根目录运行。

| 套题 | 题目 | 次数 | 登记依据 |
| --- | --- | ---: | --- |
| six | Q04、B01–B05 | 每题 3 轮，共 18 次 | [初版评分表](frozen/initial-plan.json) |
| eight | 上述六题及 B06、B07 | 每题 3 轮，共 24 次 | [追加两题评分表](frozen/new-cases-plan.json) |

Q04 是已公开的旧题。B01–B05 在第一批试跑前封存，第二批继续使用。B06 和 B07 在修正后的试跑前加入。题目公开以后再跑，属于复测。试题及预评分由独立 Codex 代理准备。相同题目三次输出来自同一个模型路由，对不同任务的泛化能力需要另行评估。

## 离线复查

```sh
EVAL=tools/dsh-attacker/evaluation/v2.0.1
python3 -B "$EVAL/replay.py" verify
python3 -B "$EVAL/check_calibration.py"
```

第一条校验发行文件清单和每道题的原始问题、材料字节。题面首段是问题，第二段起是完整材料，Q04 的问题前多一段标题。第二条从公开的匿名标签对重算校准混淆矩阵、错误接受、拒判、风格对一致性及各自门槛。程序退出零表示重算结果与记录相符。输出中的 FAIL 是评测本身未达门槛。初次校准、修订后重跑旧题、修订后评新题及最终的事实忠实度校准分别报告。模型路由相同、样本少、构造任务不同都会限制选定评分器的适用范围。[初版协议](calibration/initial-protocol.json) · [修订协议](calibration/revised-protocol.json) · [公开标签和来源编号](calibration/revised-public-summary.json)

最终一轮只判断回答里已作出的事实陈述是否有材料支持。它在新合成题上答对 14/15，在外部人工样本上答对 24/30，恰好达到该组 80% 门槛。15 个已标缺陷全部识别，15 个无已标缺陷的答案中有 **6 个被错误拒绝**。这一轮的 USABLE 只表示事实有据，不能据此判断任务完成度。开发重测与独立样本的分母分别保留。[最终预登记和门槛](calibration/final-protocol.json) · [逐项标签与混淆矩阵](calibration/final-public-summary.json)

## 通过真实 DSH 入口重跑

在具备受支持的 DSH Desktop 和已配置官方 DeepSeek 路由的 macOS 上，选择所需套题。每个案例启动一个高推理强度、零工具的单 agent 调用，通过技能的标准入口运行。一次 six 运行包含 18 次调用，一次 eight 运行包含 24 次。脚本按题与轮次串行执行，每一格只试一次。输出目录必须是新目录。运行时的模型使用量取决于 DSH 配置。[主机前置条件](../../README.md)

```sh
EVAL=tools/dsh-attacker/evaluation/v2.0.1
python3 -B "$EVAL/replay.py" run --suite eight --output review-eight
python3 -B "$EVAL/replay.py" score --suite eight --index review-eight/index.jsonl --out review-eight/scores.jsonl
```

要在当前版本上重复原先六题，将两条命令的套题都改为 six，并选用新的输出目录。需要测试某个独立保留的历史技能目录时，使用 `--skill <技能目录> --exact-package`。程序在开始调用前比较该目录下全部 Python 和 Markdown 文件的散列，记录每次实际测到的版本。普通重跑会打印与所选历史批次的文件比对结果。随仓库发布的技能以当前检出的版本为准。服务端的具体模型快照未公开，重跑可能产生不同报告。

每次运行都会保存材料副本、报告、DSH 回执及索引，路径相对该次输出目录。已有研究索引若以研究目录为基准记录路径，可用 `score --evidence-root <研究目录>`。所有证据必须在指定根目录内。回执和真实会话标识保存在运行者的本地输出目录，发布包仅提供可分发题目和结果摘要。

## 如何解释分数

机械检查逐条比较回执、公开报告、原始补丁行和预先登记的行号及代码侧。复查项目包括报告项顺序、引用类别、逐字符代码、文件和 hunk 坐标、隐藏状态及每题必需证据。缺失报告会占据原定分母，重复回合与重复会话也会被标出。每次运行得出的 JSONL 保留机械失败原因；正文的结论能否由证据推出，需要阅卷者独立对照评分表中的 `manual_obligations`。可验证的其他例子同样有效。按每道题的论证义务检查报告全文，包括结论之外的附带陈述。两阶段记录分别归档。[首次盲题判据](frozen/initial-key.json) · [原六题及 Q04 判据](frozen/initial-plan.json) · [追加判据](frozen/new-cases-plan.json)

`frozen/` 保存了原有评分程序和封存清单的原始字节。清单内的路径沿用当时研究目录布局，历史脚本的命令行入口依赖该布局。发行适配程序只替换了两个文件定位函数，继续调用原始评分函数。发行文件校验使用本目录的 SHA256SUMS。[历史封存摘要和可移植映射](frozen/provenance.json)

外部人工标签来自 RAGTruth。公开 JSON 只保留源和回答编号、原答生成模型、标签、散列与计数。[抽样规则](calibration/ragtruth-sampling.md)及[固定源文件和行号](calibration/ragtruth-sources.json)可用于向上游复核标注。其 QA 段落源于 MS MARCO，遵循上游研究使用条件。[研究论文](https://aclanthology.org/2024.acl-long.585/) · [固定语料版本](https://github.com/ParticleMedia/RAGTruth/tree/c103204b9ce28d6bbad859304bf30de72b8ed8fe) · [MS MARCO 使用条款](https://microsoft.github.io/msmarco/Notice.html)
