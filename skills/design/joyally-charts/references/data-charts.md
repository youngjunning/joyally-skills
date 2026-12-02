# 页面数据图表

先由分析问题和数据类型决定图形编码，再在当前产品的技术栈、视觉参考和已装依赖中选方案。一个项目可同时采用多种方案；新增方案须说明现有方案不能满足的具体图表要求，并保持数据口径、主题变量、交互与可访问说明一致。

| 任务 | 优先方案 |
| --- | --- |
| React 中常见趋势、比较、组成图 | [Recharts](https://recharts.github.io/en-US/)；需要 shadcn/ui 风格时组合其 [Charts 组件](https://ui.shadcn.com/docs/components/base/chart)。 |
| 跨框架或无需 React 的常见图表 | [Chart.js](https://www.chartjs.org/docs/latest/)；Canvas 的样式通过配置或插件控制。 |
| React 仪表盘需要现成、可修改的图表与指标组件 | [Tremor Raw](https://www.tremor.so/docs/getting-started/about)；其图表以 Recharts 为底层。 |
| 类型化、可组合、由 Agent 反复生成或修改的图表 | [TanStack Charts](https://tanstack.com/charts/latest/docs/guides/ai-authoring)；按官方 AI Authoring 指南交代数据语义、标记、比例尺和验收条件。 |
| 特殊形状、精确坐标或非标准交互 | [visx](https://github.com/airbnb/visx)；以底层图形组件实现，核对额外代码和视觉回归成本。 |

制作前记录问题、字段与单位、数据量和更新频率、容器与视口、交互、参考图、现有图表方案。实现后检查轴和标签、图例、提示框、空值与真实零、键盘阅读、缩放与长文字；参考图复刻对照原图逐项检查。图表被用于筛选列表时，条件、清除入口和计数同步。视觉方向及页面排布仍按产品或 `joyally-design` 的约定。
