# 页面数据图表

先由分析问题和数据类型决定图形编码，再核对产品技术栈、视觉目标、现有依赖、数据量和交互。一个项目可以按需混用方案。新增依赖时交代要解决的问题和构建影响。

| 任务 | 比较的方案 |
| --- | --- |
| 少量分类的排行、计数和进度 | 先试现有列表、按钮与 CSS 条形，保留可读数值、单位、清除状态和键盘操作。 |
| React 中常见趋势、比较、组成图 | [Recharts](https://recharts.github.io/en-US/) 可定制图形。需要其主题、提示框或图例封装时，选配 [shadcn Chart](https://ui.shadcn.com/docs/components/chart)。 |
| 跨框架或无需 React 的常见图表 | [Chart.js](https://www.chartjs.org/docs/latest/) 提供 Canvas 渲染，通过配置或插件控制样式。 |
| React 仪表盘需要可修改的图表、条形列表和指标组件 | 参考 [Tremor](https://www.tremor.so/) 的现成组件。采用源码前核对具体组件及依赖。 |
| 类型化、可组合、由 Agent 反复生成或修改的图表 | 评估 [TanStack Charts](https://tanstack.com/charts/latest/docs/guides/ai-authoring) 的当前版本和能力，再交代数据字段、标记、比例尺和验收条件。 |
| 特殊形状、精确坐标或非标准交互 | [visx](https://github.com/airbnb/visx/) 提供底层图形组件，核对额外代码和维护成本。 |
| 热力图、地图、组合图、缩放与框选等复杂场景 | [ECharts](https://echarts.apache.org/en/feature.html)。Web 端按需引入所用图形、组件和渲染器，并用生产构建回看新增体积。[按需引入](https://echarts.apache.org/handbook/en/basics/import/) |
| 离线 HTML 报告或投屏所需的静态图 | 可用 ECharts 服务端 SVG，或导出已有图表的静态结果。核对最终文件在无客户端图表运行时的情况下可读。 |

**选型示例。** 值班人员要从三个队列里找出失败任务，可用共享按钮和 CSS 横条呈现「队列名 + 失败数」，点按或按回车筛选下方列表。增加带时间轴和提示框的历史趋势时，再比较现有绘图库和候选。比较视觉效果时用同一份数据、视口和主题，区分实际看到的画面和对库的预估。

制作前记录问题、字段与单位、时间范围、数据量和更新频率、交互、现有实现。明确分母、采样粒度和缺失值，示例数据要标明。实现后检查轴和标签、图例、提示框、空值与真实零、键盘阅读、缩放与长文字。图表筛选列表时核对选中态、计数和清除操作。视觉方向与页面排布遵循产品或 `joyally-design` 的约定。
