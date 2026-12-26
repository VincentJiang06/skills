# mp-groundline

**0.2.4** · 覆盖单独出迁移对照表和局部迁移，前置逐页基线，保留最小修复和未验证分支。

> 把小程序从 Skyline 落回 WebView —— 一致性优先：翻转渲染器，但绝不撤掉既有兼容代码。

[English](README.en.md) · **简体中文**

**做什么** —— 把微信小程序从 Skyline 渲染器迁移到 WebView，一致性优先：翻转渲染器、保留页面表现一致，配一个只读扫描器 + 一份生成的迁移地图（MIGRATION-MAP）文档。

**好在哪** ——
- 翻转渲染器的同时**保留** workaround —— 绝不回退、绝不撤掉既有兼容代码，最小 diff 而非重写。
- 只读扫描器，只盘点不改动目标；硬 Skyline-only 特性一律「标记，绝不静默丢弃」。
- 用系统 `vince-mp` CLI 抓迁移前后截图 + `pageData` 对比，只修真正出现的差异。
- 经 5 轮工程师 × 4 组新鲜测试硬化，抓出 11 个潜伏 bug（含 markdown 注入、CSS url 注释吞噬、worklet 弱 token 过度匹配）。

**什么时候用** —— 「把小程序从 skyline 迁移到 webview 保持页面一致」·「生成 skyline→webview 迁移对照 doc」；也可用 `/mp-groundline` 显式调用。
**不适用** —— 实时运行时调试（→ mp-cli-sup）；开发 Skyline 组件 / worklet 动画 / 自定义路由（→ skyline-* skills，方向相反）；webview→skyline 反向迁移；不换渲染器的纯性能优化；除非明确要求，否则不现代化 / 回退 workaround；非微信工作。

**依赖与维护** —— Step 4 验证依赖 `mp-cli-sup` 驱动的系统 `vince-mp` CLI；开发者工具或 vince-mp 不可用时，迁移地图把每页标为 UNVERIFIED，不会声称「一致」。扫描器以迁移目标 `webview` 衡量页面级 `renderer`（逐页采用 Skyline 的程序也算迁移对象），跳过 `project.config.json` `packOptions.ignore` 里的文件夹并在地图里列出（放着 app.json 声明页面的文件夹照常扫描）。本地 `validate-skill` 只检查 skill 结构与合成用例，不能证明某次真实迁移页面一致。
**实测与已知问题（0.2.3）** —— 两臂对照（E11，在 0.1.2 上跑，3 个用例）：3 例中评委都判带 skill 的一臂更好。它每例的 diff 都更小，保留了 `rendererOptions` 和所有 workaround，也没有去修没观察到的差异。不带 skill 的裸模型三例都做了这类预防性修补。这个结论只是方向性的：评委知道哪臂带 skill，只记了工具调用次数、没记 token。0.2.0 修复审计留下的两条 P2 已在 0.2.2 修掉：声明页面落在 `packOptions.ignore` 文件夹里时照常扫描；逐页采用 Skyline 的程序，默认布局提示只指向被 pin 的页面。这一轮的独立修复审计没有 P0/P1，发布检查通过（release_ok）。仍开着的都不比已装的 0.1.1 差：同一行里带引号的正则字面量后面的 `wx://` 路由会漏报（0.1.x 同样存在）；`packOptions.ignore` 文件夹只要放着一个声明页面就整个照常扫描，里面没打包的备份子文件夹可能多报 rewrite 项（只会多报、不会漏报）。其余见 CHANGELOG。
**安装** —— `npx skills add VincentJiang06/skills`（或 `cp -R skills/mp-groundline ~/.claude/skills/`）。

完整说明见 [SKILL.md](SKILL.md)。
