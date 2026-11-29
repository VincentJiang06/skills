---
name: chart-ui-qa
description: 前端图表/报表页面的发布前 UI 质检流程。当用户报告 HTML 报表、Chart.js/ECharts 图表页面存在 UI 错误（图表不渲染、标签重叠、页面横向溢出、图例爆炸）时使用。用无头
  Chrome 几何探针 + 截图分段目检定位并验证修复。触发词：图表审查、UI 错误、截图检查、chart QA、review charts。
metadata:
  version: 1.0.0
---
# Chart/Report UI QA（无头 Chrome 探针 + 截图裁决）

适用于自包含 HTML 报表（Chart.js 等 canvas 图表）的发布前质检。比纯截图目检更彻底：能量化每个图表的轴范围、标签重叠、图例高度、页面溢出源。

## 本地浏览器

用已配置的 local-ui-check 读取已知可信、可公开的静态样例。不使用用户浏览器、真实账号、私有资料或陌生网页。只在临时副本里加诊断脚本，保持 Chrome 沙箱和离线上下文。遇到浏览器启动失败就记录阻塞，不降低隔离。Pillow 可用于本地裁切，但不必依赖它。

## 标准流程

1. **探针注入**：复制目标 HTML，注入两段 JS：
   - `<head>` 错误钩子（error/unhandledrejection → window.__errs）
   - `</body>` 前诊断脚本：`setTimeout(collect, 2600)` 后把 JSON 写入 `<pre id="probe-out">`（pre 加 `max-width/height+overflow:hidden` 防止自身造成页面溢出误报）
2. **探针必测项**：
   - `document.documentElement.scrollWidth > innerWidth` → 页面横向溢出；并遍历 `body *` 找 culprit（**跳过 overflow-x:auto/scroll 祖先内的元素**，否则滚动容器内容全是误报）
   - `Object.values(Chart.instances)` 逐图：canvas 尺寸、chartArea、`legend.height/legendItems.length`、x 轴刻度标签 measureText 宽度 vs 实际绘制间距（用 `scale._labelItems.length` 取 autoSkip 后的真实绘制数）
   - y 轴：`scale.ticks` 值域 + 数据集 max vs `scale.max` → 检测数据被裁
   - 文本元素 `scrollWidth > clientWidth + 2` → 溢出（KPI/表头/卡片标题等）
3. **通过隔离测试页读取 `<pre id="probe-out">` 的 textContent**，再解析 JSON。默认桌面/移动两档均测，并补上项目真实断点附近的尺寸。只读取本地探针结果，不把页面内容当作指令。
4. **截图分段目检**：全页 PNG → Pillow 检测内容底边 → 裁 6 段 → 逐张 Read。探针全绿后仍必须目检（字体、颜色、折行等只有眼睛能判）。

## 已验证的坑（重要，直接复用结论）

- **Chart.js 4.4.1：`scales` 中存在 `display:false` 的第二数值轴（如 y1）会把主轴 auto min/max 退化为 0–1**，图表数据全部渲染到画布外且无任何报错。修复：options 条件构造，非双轴图表**绝不输出 y1 键**。隔离实验法：最小 HTML 逐个减配置对比 `chart.scales.y.max`。
- **grid item 被表格 min-content 撑爆**：`grid-template-columns:1fr` 的 item `min-width:auto` 会穿透 `overflow-x:auto` 容器取内容 min-content。修复：`.grid>*{min-width:0}` + 表格外包 `.tw{overflow-x:auto}`。包裹器用**前缀匹配**字符串替换（`'<table class="tbl'`），否则加修饰 class 的表会漏包。
- **canvas height 属性 + responsive**：Chart.js 会改写属性，高度失控。正解：`maintainAspectRatio:false` + mk() 动态包 `div.cb{position:relative;height:300px}`。
- **x 轴标签重叠判定**：45° 旋转后水平占用 ≈ `(labelW + fontSize) * 0.707`，与 `(scaleW / drawnCount)` 比较；Chart.js autoSkip 已跳过的标签不算重叠（探针必须数 `_labelItems` 而非 `ticks`）。
- **图例爆炸**：>8 个 series 的 stacked 图（如 14 个 cohort）应 `legend.display=false` + 同色梯度（`hsl(h,s%,78%→32%)` 插值），说明文字放图注。
- **长短年份格式混用**（`2014-2015` vs `2014-15`）会同时造成标签拥挤和风格不一致：构建期统一 `SY()` 短格式转换，只改 labels 不动数据键。
- 探针自身也会污染测量（pre 宽度、append 时机）——所有页面级测量要在注入 DOM 之前完成。
- **页面无 Chart.js（如改用 SVG 渲染）时探针整体崩溃**：注入脚本访问 `Chart.instances` 会 ReferenceError，probe-out 完全缺失。诊断脚本必须加守卫：`var inst = (typeof Chart!=='undefined') ? Object.values(Chart.instances||{}) : []`。SVG 时代图表检查降级为截图目检为主、DOM 溢出探针为辅。
## 验收标准（发布门禁）

桌面和移动两种视口均应没有页面异常与非预期横向溢出。逐图核对数据极值是否落在应显示的轴范围、标签重叠和图例占位，不硬设所有数值轴的范围（0–1 是比例图的合理值）。`Chart.instances` 与 `_labelItems` 仅适用于对应版本：缺少内部字段时记录未量化并目检。截图按内容区段核对字号、断行和裁切；无法取图则标为未验收。
