# 执行基础设施清单（宪法附录二宿主；R4 立，R20 自宪法正文外迁）

> 本 KB 只立法不实现。以下九件（加 R20 battery 登记的第 10 件与 R20-DR-02 登记的第 11 件）是重建阶段第一优先交付；在就绪前，对应条款按 K4 由 O-L0 人裁代行——这是自举的合法通道，不是违宪；O7 常设委托下 conductor 可作出待追认裁定——委托由 owner 本人签发，须有范围、有效期与撤销条款，每条裁定入 Decision Record 待 owner 追认，到期自动失效（T12②）；conductor 裁定在追认前不算 K4 人裁记录、不入候选判例池；agent 自写内容的转正不在委托范围内（A48(i)：conductor/gate 不得代行）；Decision Record 校验器的 adjudicator 枚举须含 human/conductor 两值。规范性义务已在 R20 回挂条款正文（第 1 件→A9，第 5 件→A14，第 8 件→A7 与 K1），本文件只保留施工描述。**状态列为 2026-12-07 R21 F11 如实刷新（前次 2026-09-25 R20）。**

| # | 件 | 施工描述 | 解锁条款 | 状态 |
|---|---|---|---|---|
| 1 | 五制品 v0 JSON Schema | SkillSpec / Structure Contract / Evidence Dossier / Compression Report / Decision Record；每条 [机检] 条款在 schema 中标注其读取字段。结构契约 schema 给每条规则强制稳定 rule-id、每个 eval 用例强制 failure_mode_ref。规则类 linter 一律消费**规范化抽取制品**（rule table：id/tier/trigger/样例/出处，抽取失败项标 `needs_human`），A9 的散文/frontmatter 等价宽容在抽取层实现一次、下游继承 | ~20 条 [机检] | 部分推进：已安装 `skill-creator-max` `1.5.0`（2026-12-07，四根同步）交付五 schema + 五 validator，含 `structure-contract` 可选 `judgment_ledger` 与 `A11` `max(1, ceil(0.15*denom))`、`validate_report` `A37` 裸别名拦截、E11 13 项清单、`M3→K3` 对齐，以及 `decision-record` 的 `standing_delegation`/`adjudicator: "conductor"`、`instance_plus`（`L-i+`）与 `expected_lenses`/`valid_lenses` 封闭枚举校验 [SELF-battery-空跑与枚举失守]；`evidence-dossier` 的 A44 双臂字段仍为可选，未强制全量机检项仍按 K4 |
| 2 | A35 制品台账 | append-only JSONL + conductor 独占写入器 + 校验脚本；tamper-evident（K5） | A5/A11/A15/A26/A29/A30/A31 | 未建（各构建以 conductor-log.md 与 decision-record.json 代行，非哈希链） |
| 3 | 判例库 | `rules/precedents/`（A32 宿主）与候选判例登记器 | 全部 [裁决] 类 | R20 建目录并存首批两例（冲突优先级序判例）；候选登记器未建 |
| 4 | 标准 token 计量脚本 | A34 指定计量器；CJK 估算规则显式声明；跨 tokenizer（Opus 4.7 起同一单位）复核 | A34 | 部分：skill-creator-max/scripts/measure_tokens.py（带 STALE 戳；其 cl100k 代理与切点对 Claude 5 tokenizer 已自标失准）——原 skill-zipper 副本已归档且无戳 |
| 5 | A14 等效性 rubric 与首批判例 | 含采样协议（裸模型 k 次运行 + 等效比例阈值 + model_baseline；单次幸运运行不得判等效；"责令删除"降为"责令降级 DEFAULT+复核"，R12 F9） | A14 解除 SUSPENDED | 未建 |
| 6 | SUSPENDED 清单登记处 | 处于 SUSPENDED 的条款以清单形式登记于台账（conductor 不靠全文扫 tag） | — | 未建（当前 SUSPENDED：A14） |
| 7 | validate_kb.py 的 non-vacuity 自测 | 一组已知应 FAIL 的坏样例，证明校验器非空转（P5 对 KB 自身评价器的适用） | A41 | **R20 建成**（`--selftest`：七类伪造标记必报、四类合法标记必放行）；R21 同期本机 `vince-attacker` `0.8.2` 补齐自身 `--selftest` 与 `needs_human` 抽取标记、`skill-creator-max` `1.5.0`（提交 `6254221`）确定性封堵全 `void` 空跑、漏派发透镜、非枚举值与 `A37` 裸别名失守 [SELF-battery-空跑与枚举失守] |
| 8 | 标准 fresh-reader prompt + judge 归并表 | fresh-reader 输出 schema（每问原子化、逐问标注引用不到的字段，R12 F4）；judge 归并表把 ~9 个转写所需 judge 收敛到 4–5 个共用 judge（A3/A16/A30 共用"实质性 judge"、A2/A20 共用"叙事真实性 judge"），每个共用 judge 一套 A22 黄金样本（冷启动负担 ~110→可行，R12 F5/F10）；扇出对冲义务见 K1（R13 F6） | A7/A3/A16/A30/A2/A20 | 未建 |
| 9 | （R20 新增）附录一参数时钟检查器 | 读附录一各 v0 数值的落值日期，按周期定义计龄，到期 WARN 并在报告中标"建议值"（A41③） | A41③ | 未建；截至 2026-12-07（R21），含 R17（2026-07-31）落值的 A45/A47（已于 2026-09-25 到期）在内，**附录一全部 v0 数值均已过校准期**，全量读作建议值 |
| 10 | 判断台账 schema + A51(ii)/(v) 基线计数器 + L-i 执行层隔离 | A49 台账字段入五制品 schema（台账→执行物引用存在性可机检；执行物→台账覆盖由 gate 抽查，不建机械扫描）；脚本行数 / eval 用例数以上次绿基线或发布版为基准的读数、同版本修复轮次计数（跨会话累计）；decision-record.json 的 adjudicator 枚举补 conductor（O7 常设委托）；K1 L-i 工作区隔离的执行层锁（attacker 运行环境不可读作者工作区，剥离 harness 自动注入的宿主上下文） | A49/A51/O7/K1 | 部分推进：`structure-contract` 已含可选 `judgment_ledger`，`loop-constructor` `0.5.0` 已对齐 H4 四出口与 A51 签名，**`skill-creator-max` `1.4.0/1.5.0`（2026-12-07）已在 `decision-record.json` 与 `validate_decision.py` 落地 `adjudicator: "conductor"`、`instance_plus` 枚举及 `standing_delegation` 未追认封顶门禁**；`A51(ii)` 行数/eval 基线计数器、跨会话修复轮计数器与 K1 L-i 工作区执行层锁仍未建（未建部分按 K4 人裁，L-i 无沙箱锁时仍记不完全） |
| 11 | （R20-DR-02 新增）通用信任时钟（K2） | 读各类校准资产/豁免/配额的登记时间戳，按周期定义计龄，到期自动降级并留痕 | K2 及依赖它的条款（A11/A22/A37/A40/A46/A47/A48） | 未建；未建前 K2 依赖条款按 K4 人裁代行（K2 正文注明） |

基建交付设预算上限，优先交付解锁最多条款的项（制品 schema + A35 台账，一次解 ~四成机检）。Bootstrap 期规则（K4）：O-L0 人裁的批量/抽样、密度地板与候选判例积累统一走附录三 K4。
