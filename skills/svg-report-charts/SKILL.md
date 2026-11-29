---
title: 静态报告的服务端 SVG 图表渲染
summary: 当 Chart.js 等 canvas 库在静态 HTML 报告中达不到审美/控制要求时，用 Python 直出内联 SVG 图表的完整工作流与已验证坑位
read_when:
- 用户嫌报告图表丑、要求自写渲染或完全控制配色/透明度/高度
- 构建单文件静态 HTML 数据报告（无前端框架）
- 需要编辑级（editorial）图表：直通标签、注释、估算纹、按图定制高度
name: svg-report-charts
description: 当 Chart.js 等 canvas 库在静态 HTML 报告中达不到审美/控制要求时，用 Python 直出内联 SVG 图表的完整工作流与已验证坑位
metadata:
  version: 1.0.0
---
# 静态报告的服务端 SVG 图表渲染

适用场景：单文件 HTML 数据报告。弃用 Chart.js，用 Python 生成内联 SVG —— 配色、透明层级、高度、注释完全可控，无 canvas 缩放/兼容问题，移动端靠 `viewBox + width:100%` 自适应。

此技能是实现指南，不包含渲染器或原始数据。先建含 2–3 个系列的合成样例，再接用户选定的数据。对文本和属性做 XML 转义；过滤非有限值，颜色从受控主题取值，不把用户文本直接拼进属性、样式或脚本。

## 渲染器必备能力清单

- 柱状：分组、**多堆叠组**（stack key 分组，如本地堆叠 vs 非本地独立柱并排）、**混号堆叠**（正值上堆/负值下堆，零轴加深线）
- 折线：默认连接真实采样点；如确需平滑，检查曲线没有过冲；`step=True` 阶梯线（费率/上限类数据更诚实）；`dash` 虚线；`fill` 面积
- 双轴：y1 右轴独立 nice-ticks；**柱必须 0 基线，线才允许 zoom band**（ymin/ymax 显式覆盖）
- 估算标记：hatch 斜纹 `<pattern>`（fill-opacity 0.28 底 + 45° 彩条），图例 chip 用 CSS `repeating-linear-gradient` 仿制同款
- 直通标签（direct right labels）：折线图省掉图例，右端放 `名称+数值` 单行标签——编辑级外观的关键
- vmarks：政策事件竖虚线 + 顶部小字标注
- 图例：HTML chips（`<div class="lchips">`）放在 SVG 上方，不用 SVG 内嵌图例（排版可控）
- 悬浮：每个柱/点内嵌 `<title>` 原生 tooltip，零成本

## 常见实现问题

1. **pattern id 跨 SVG 冲突**：多图同页时 hatch pattern id（如 `hp1`）会在 document 级撞车，`url(#hp1)` 解析到第一个。每个 chart 传 `uid`，pid 带前缀（`{uid}hp1`）。
2. **右端直通标签碰撞**：多线末端数值收敛时标签互叠。收集所有标签 → 按 y 排序 → 最小间距 18px 向下推 → 整体钳制回绘图区。单行 `名称 数值` 比两行省纵向空间。
3. **x 轴末两标签碰撞**：自动抽稀（`step=ceil(n/maxl)`）后强制显示末标签会导致 n-2 与 n-1 相邻。规则：末标签强制显示，且若 `(n-1)%step==1` 则隐藏 n-2。
4. **多堆叠组**：所有堆叠系列共用一个累加器是 bug——必须按 stack key 分开累加、并排布局（组内宽度 = 组宽/组数）。
5. **标签宽度估算**：中文按 `12.5px/字`（font-size 12），ASCII 按 6.8px，用于右边距与标签排布。
6. **viewBox 宽度选择**：W=640、字号 12-12.5 时，桌面双栏卡片（~550px）缩放后约 10px 字、移动端（375px）约 7px，通常太小。用移动端视图、缩短或抽稀标签，并提供可读的表格或文字摘要。
7. **f-string 陷阱**：图表/框架图等模块级变量必须在 f-string 之外先定义再 `{var}` 引用；把 `x = """..."""` 插进 f-string 内部会直接截断语法。变更模板后，用小样例重新验证。

## 配套 QA 流程

- 沿用 `chart-ui-qa` skill 的截图切条目检法（先测 DOM 溢出与 SVG 元素边界，截图目检是主门禁）。
- 探针页面注入脚本必须加 `typeof Chart!=='undefined'` 守卫，否则无 canvas 图表时整个 probe-out 缺失。
- 验收标准：双视口（1440/500）0 JS 错误、0 横向溢出；截图目检标签无重叠、轴范围不裁数据。

## 配色（编辑级，与报告主题一致）

```
P #6d3fa0 主紫(非本地/主线)  Pd #4a2a6b 深紫  Pl #b39ddb 浅紫  Px #d5b8e8 淡紫(估算)
R #c0504d 红(重点/内地)      B #2f6fb2 蓝(本地/总数)  Bl #8fb3d9 浅蓝
G #4e9a6f 绿  Au #b8860b 金  AuL #d9c08a 浅金  Or #d9a066 橙(残差)  Gy #9aa0ab 灰
网格 #e8eaf1  零轴 #c9cddb  刻度 #5b6472
```
