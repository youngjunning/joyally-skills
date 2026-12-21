# Joyally Diagrams 思维导图

思维导图用来回答“一个主题分成哪些部分、每部分包含什么”。它以中心主题和层级分支组织知识。系统之间的调用、依赖、数据流与状态迁移使用[系统架构关系图](system-architecture-relationships.md)或相应 typed diagram，不用脑图的分支线冒充有向关系。

## 内容组织

1. 先写一句中心主题，再把信息归为同一抽象层级的主分支；通常 3–7 个，用户已给分类时以其分类为准。产品、能力、技术、平台可以分别作为分支，但同一产品的多个仓库名不能冒充多个产品入口。
2. 主分支下控制在 2–5 个短节点；默认 3 层，必要时最多 4 层。节点写名词短语或简短动作，不复制文章句子。细节、证据和限制放在展开层或正文。
3. 一个节点只选一个主归属。跨分支关系另用正文或架构关系图说明；重复节点会让读者误以为是两个系统。
4. 已开通、已接入、已部署、已验证、待核对是不同状态。需要显示时在节点文案中写明，不只靠颜色区分。
5. 用户确认的产品名优先于仓库名。仓库、框架、平台放在产品节点下一级或附注；改名后核对源文件、导出图和引用文章。

## 可编辑格式

使用 Markmap Markdown 保存源文件，文件名建议 `<topic>.mindmap.md`。固定一个 `#` 作为中心主题，`##` 作为主分支，`###` 与短列表作为更深层节点。不要同时在 frontmatter 写 `title` 和正文写 `#`：Markmap 1.x 会将两者画成连续的两个中心节点。推荐 frontmatter：

```md
---
markmap:
  colorDepth: 2
  wrapWidth: 300
  foldLevel: 2
---

# 系统

## 产品入口
- 桌面端：客户端产品
- 工作台：Web 管理入口
- 数字员工：任务执行入口
```

打开源文件可在 Markmap 或支持它的编辑器中折叠、缩放与编辑。同一份源文件生成 HTML、SVG 和 PNG，不维护内容不一致的手工节点。当前 Markmap 1.x CLI 为 `@markmap/cli`；旧版 `markmap-cli` 的 `colorFreezeLevel`、`maxWidth`、`initialExpandLevel` 分别迁移为 `colorDepth`、`wrapWidth`、`foldLevel`。不要忽略 CLI 的 unknown option 提示：旧配置可能让静态图片展开全部细节、变得无法阅读。

```bash
npx --yes @markmap/cli input.mindmap.md -o output.html --no-open
npx --yes @markmap/cli input.mindmap.md -o output.svg --svg --no-open
npx --yes @markmap/cli input.mindmap.md -o output.png --png --no-open
```

`--png` 需要 `@napi-rs/canvas`；先核对当前环境能否运行，不因导出需要而自动下载另一个浏览器。HTML 是离线单文件，图片直接由 CLI 渲染，不必先用 Chrome 截图。若图片导出失败，不把 HTML 或 Markdown 冒充图片交付；保留源文件并报告失败。以上命令以 Markmap 1.1.2 实测，版本变更时按[官方 CLI 文档](https://markmap.js.org/docs/packages/cli)核对参数。

## Joyally 视觉与验收

沿用[图示交付约定](../SKILL.md#output-convention)的语义颜色、正文可读性和品牌选择。分支颜色只帮助定位类别，不表示验收状态。交互视图可以默认折叠细节；静态图片必须展开到读者要求看到的全部主条目，只折叠可选细节，不能只剩中心主题和主类。导出后打开实际 PNG/SVG，检查主条目数量、精确文字、状态、换行、连接线、边缘留白和是否空白；需要实屏浏览器验收时再核对 1440px 桌面和窄屏的缩放与键盘操作。提供文字纲要作为打印和无脚本 fallback。

交付时说明源文件、HTML 或静态导出分别是否生成和实屏验证。内容有项目事实时，标明来源与核对时间，不把推断或早期会话状态写成当前运行事实。
