---
name: joyally-charts
description: 设计、实现和验收数据图表，包括统计图、趋势图、仪表盘和交互数据可视化。按数据语义、阅读任务和技术栈逐图选型。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Charts

此目录供旧安装继续使用。现行版本和协作规则见 [Joyally Images](https://github.com/youngjunning/joyally-images)。

先确认读者要从数据中判断什么、真实数据与来源、图表所在的产品、交互要求、目标视口和可编辑源。页面整体布局、品牌方向和语义色由 `joyally-design` 提供；本 Skill 负责图表类型、实现、数据语义、运行时和图表内部验收。同一项目可以按图表任务并用多种方案。已有项目先核对其实际使用的方案。

## Type Routing

- **页面数据图表：** 读[数据图表选型与验收](references/data-charts.md)。逐图按阅读任务、视觉效果、交互和接入成本选择实现。

系统拓扑、流程、关系和思维导图使用 `joyally-diagrams`。两类图可并排说明同一主题，例如分开表达任务调用链与各环节耗时。历史制图命令需要同级安装 `joyally-diagrams`，由兼容入口直达新 Skill。

## Output Convention

逐张图核对数据口径、单位、时间范围、空值、图形编码、标注、图例和可访问文字；同一产品中的色彩语义、交互状态与页面保持一致。按参考图复刻时，在同一视口逐项比较图形、坐标、端点、标注、图例、数值和间距；有差异就列出并修正，不用“类似”代替验收。交互数据图表还要检查键盘、窄屏、Reduced Motion 与静态回退。分别报告源文件、静态校验、浏览器画面和目标页面的实际结果。
