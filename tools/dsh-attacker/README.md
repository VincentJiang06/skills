# 在 DSH Desktop 上运行独立静态审查

`review.py` 读取一份已脱敏的 UTF-8 摘录。两个新会话独立阅读相同的文字，再由第三个新会话核对来源和汇总。脚本从同一仓库的 [技能包](../../skills/dsh-attacker/) 加载角色说明和报告规则。被审项目无需放在脚本的工作目录中。

## 运行条件

本版适配 macOS 的 DSH Desktop **0.2.3-alpha.2**、Python 3.9 或更高版本，以及环境中已配置的官方 `DEEPSEEK_API_KEY`。调用使用官方 DeepSeek 接口，按模型服务计费。输入、两位审查者的答复和汇总所需的材料会发送给该服务。请用占位符替换与审查无关的隐私信息。随包只提供标准库 Python 脚本，无安装步骤。

在源码仓库根目录执行。用 `--question` 单独给出你要决定的问题，标准输入只放待审材料。

```sh
python3 tools/dsh-attacker/review.py \
  --question '核对这段政策的默认期限，注明冲突的条款和需要谁决定。' \
  --lenses Coherence Evidence \
  --receipt review-receipt.json < policy-excerpt.txt
```

- 默认角色为 Coherence 和 Reality。可选择 Evidence、Foundation 或 Gaming，其中 Gaming 关注指标能否反映目标。一次选择两个不同的视角。
- 默认强度为 `high`，也可使用 `--effort off`。官方目录中的模型 ID 为 `deepseek-flash`，显示名为 DeepSeek-V4.1-Flash。脚本在每次发出请求前核实 DSH 所选的路由与工具数量，回执中的上游具体模型快照留空。[DeepSeek 模型目录说明](https://api-docs.deepseek.com/api/list-models/)
- 默认每个会话最多 120 秒。两个读者并行，汇总在两者结束后开始。`--timeout` 单位为秒。工具从受信任的 DSH Desktop 安装路径启动，可用 `--dsh` 指定另一处受信任的同版本安装。版本或宿主配置无法核对时会中止。
- 回执可省略。指定回执时请选择新文件，文件含实际角色、会话元数据与公开答复，可能引用审查材料。脚本不申请模型内部推理文本。每个会话使用独立临时目录和新的 DSH 配置。
- 命令退出码为 0 表示两个读者和汇总者均返回非空公开答复。部分完成、超时、设置失败或汇总失败返回非零。超时时间不会触发无限重试。只有一位读者返回时，报告说明单人覆盖；汇总未返回时会标明未综合的读者答复。
- 这个入口用于发起新审查。已有外部回执或审查窗口已经关闭时，在会话中使用技能的汇总流程，并注明回执来源。

## 复测

[evaluation/packets](evaluation/packets/) 收录合成的代码、文档和复核样本。每份文件的第一个正文段落是操作者问题，余下为材料。将该段传给 `--question`，把材料送入 stdin。每题用新会话，两份名字相近的发票样本须各跑一次。Q07 含有虚构的外部状态，使用单会话汇总流程核对角色归因。收到结果后对照 [评分表](evaluation/rubric.md)。[本版实测记录](VALIDATION.md)
