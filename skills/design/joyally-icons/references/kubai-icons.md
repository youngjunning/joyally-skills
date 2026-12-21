# Kubai Icons 接入

适用于指定 Kubai、现有产品已用 Kubai，或设计 brief 已选定其图标语言的任务。先核对目标控件的语义、最小显示尺寸、静态与交互状态、主题色、运行平台和现有图标族；同一控件族保持一致，不为展示动效混用不同语言。

## 复用官方图标

先查[官方图标目录](https://icons.kubai.design/icons/)与项目现有依赖。找到含义和视觉均匹配的图标时，按[官方接入文档](https://icons.kubai.design/docs/)选择包：React/Next.js 用 `kubai-icons-react`，Vue/Nuxt 用 `kubai-icons-vue`，原生 JavaScript 或 Web Component 用 `kubai-icons`，无需运行时动效的 SVG 用 `kubai-icons-static`。按当前官方文档和项目锁文件核对版本、导出名、样式变体与 API，仅引入所需模块；不要凭本文件固定包版本或图标总数。

官方库有 layered、two-tone 与 line 等风格及不同变体。先选定产品已有或 brief 指定的一种，再在真实尺寸比较邻近图标的轮廓、光学大小、色彩角色和静止态。交互图标检查控件实际 hover、键盘 focus、触控和受控状态；Reduced Motion 下仍须表达完整语义。静态 SVG 不应被描述成已具备运行时动效。

## 缺失图标

确需新增 Kubai 风格图标时，使用[上游 Kubai Icons Skill](https://icons.kubai.design/skill/)作为外部制作工具，优先使用环境中已有的官方副本；没有时按其官方安装方式在任务范围内取得。保留上游声明和许可，按其原文运行并验收产物。本仓库不复制、翻译或改写该 Skill、绘制规则、引擎、自检和网站内容。若产品未选定 Kubai 风格，按产品现有方向制作原创图标，不借用 Kubai 的造型作为默认样式。

## 许可与交付

[官方许可](https://icons.kubai.design/license/)区分 MIT 图标与包、另有许可的 Skill、以及受保护的网站和商标。复制或再分发图标源码时保留 MIT copyright notice；不把 Kubai 的名称、Logo、网站或绘制 Skill 作为 Joyally 自有资产打包。交付时记录图标名、包与版本、所选风格、尺寸、主题色、状态、静态回退、接入位置和实际运行端验收结果。仅安装包或导出 SVG 不构成页面验收。
