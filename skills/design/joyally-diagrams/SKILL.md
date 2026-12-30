---
name: joyally-diagrams
description: 制作和验收技术文章配图、架构图、流程图、关系图、思维导图和交互结构图。负责原生 draw.io、精确 SVG、静态图片与交互 HTML，按文章问题选择构图和交付格式。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Diagrams

此目录供旧安装继续使用。现行版本和协作规则见 [Joyally Images](https://github.com/youngjunning/joyally-images)。

先确定读者需要看懂的边界、层级、路径或关系，再选择结构、版式和输出格式。统计图和仪表盘交给 `joyally-charts`，页面整体设计交给 `joyally-design`，架构决策交给 `joy-arch`。需要插画、背景或品牌图标时，分别从 `joyally-image` 或 `joyally-icons` 取得可替换素材，图中的关系与标签由本 Skill 维护。

## Type Routing

先依据用途选静态图或交互图。正文里的说明图优先满足在目标阅读尺寸直接看懂；确需逐层展开、沿路径追踪或让读者筛选时，使用交互图。有多种交付格式时从同一份语义源导出。

先选图表达的关系，再选交付格式。分层图按职责组织模块，系统关系图标注真实连接，时序图按时间排列消息。相同的静态或交互格式可以承载这些不同视角。

- **文章、教程、README 或汇报中的解释型配图，或只选图、审图：** 先读[技术配图](references/technical-illustrations.md)。先确定要讲清的关系和画面骨架，再选择交付媒介。独立概念插画和混合图的无字主视觉交给 `joyally-image`，可核对的关系与文字由本 Skill 绘制。
- **原生 `.drawio`、拖动节点和修改连线、已有 draw.io 文件编辑或导出：** 读[可编辑 draw.io 图](references/drawio.md)。保留绑定端点的原生图元，按需求附实际预览或导出。
- **静态架构、知识、流程或关系图：** 读[结构化静态图](references/knowledge-map.md)；系统调用关系可读[系统架构关系图](references/system-architecture-relationships.md)。静态架构图还要读[静态架构分析](references/static-architecture-analysis.md)，在制图前生成语义与路由指导，在制图过程中把布局缺陷归一成可执行诊断，并在成图后提供路径、上下游、循环、枢纽和版本差异分析。图中的节点、文字、连线、方向和状态用确定性 HTML/CSS/SVG 绘制，运行相应布局校验并检查实际导出画面。只有需要生成不含文字的背景时才使用 `joyally-image`。
- **软件架构视角选型：** 读[架构视角](references/architecture-viewpoints.md)。C4 系统上下文图和容器图使用各自的显式语义画像；组件、代码和部署视角目前单独核对语义，不把通用图形类型当成标准符合性证明。
- **可点击、缩放、编辑、聚焦或探索的结构化图：** 读[交互图](references/interactive-diagram.md)；嵌入报告或产品时读[嵌入契约](references/embedding.md)。使用本 Skill 的 `scripts/joyally-diagram.mjs` 和 `runtime/diagram`，保留类型化 JSON 源、交互 HTML 与静态预览。
- **思维导图：** 读[思维导图](references/mindmaps.md)，由本 Skill 负责分类语义、Markmap 源、交互 HTML、静态 PNG/SVG 导出及实图验收；需要图片时交付图片。
- **分层架构图：** 读[分层架构图](references/layered-architecture.md)，保留可编辑 HTML；调用、数据流或依赖关系改走结构化图示路径。

## Output Convention

保留可编辑源，逐图核对标签、连线端点、分组、画布留白与阅读顺序。按用户实际阅读尺寸检查导出的 PNG/SVG 或嵌入画面，标明已知、假设和待核实的关系。交互图还要检查键盘、窄屏、Reduced Motion、打印与静态回退。分别报告源文件、静态校验、实际渲染和目标页面结果。

交互运行时随本 Skill 离线提供，生产命令直接调用 `node <joyally-diagrams-dir>/scripts/joyally-diagram.mjs`。Charts 的旧 `joyally-diagram.mjs` 和 `joyally-archify.mjs` 命令仍可调用。
