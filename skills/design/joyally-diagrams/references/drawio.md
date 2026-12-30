# 可编辑 draw.io 图

## 新建

1. 先写节点、分区和关系。每页回答一个问题，给节点可追溯的 ID，给分支边写触发条件。系统关系图先按[架构视角](architecture-viewpoints.md)明确边界与交互。
2. 优先使用项目已有的 draw.io 来源或编辑器。小图可从[文档校验示例](../examples/document-validation.drawio)开始，以原生未压缩 XML 保存。每个页面的 `mxGraphModel` 包含根、图层、原生节点与原生连接线。节点定义 `mxGeometry`，边的 `source` 与 `target` 指向同页节点 ID，连接线使用相对几何。给条件标签预留空位，跨区和回路线走独立通道。
3. 检查 XML 可解析、页内 ID 唯一、父图层与边端点存在。逐条对照条件、方向和终点。有编辑器时拖动一个节点，确认连接线跟随，再恢复原位。

## 改图与导出

- 先定位页面、节点、边及其 ID，局部更新并保留未涉及的页面、分组、图层和链接。压缩页通过原编辑器或项目工具处理。
- 只要求源文件时，交付 `.drawio` 及已执行的结构检查。要求预览或发布时，用已可用的 draw.io 编辑器或项目导出工具从目标页生成 SVG、PNG 或 PDF。打开实际导出核对图边距、字体、边标签与版面宽度。
- 将导出文件和同名源文件一起维护。无法实际导出时，仍交付已校验的源文件，并注明导出状态。

工作流参考 JavaGuide 的 [xg-drawio](https://github.com/Snailclimb/xg-tech-diagrams/blob/5447b1deda09d16df124e320c3b1d7f8e98687d6/skills/xg-drawio/SKILL.md)。
