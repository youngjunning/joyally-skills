---
name: joyally-browser-extension
description: 开发、评审、排查和验收 Chrome、Edge 等浏览器扩展，涵盖 Manifest V3、权限、打包重载、Service Worker 冷启动与页面导航恢复。Agent 驱动的扩展还覆盖 DOM/ARIA 快照、页面工具、业务 Skill 和受保护操作，避免把业务流程写死在脚本中。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Browser Extension

先读目标项目的开发协议、`manifest.json` 和构建入口，确定本次涉及的扩展页面、后台或网页文档，以及安装来源、目标浏览器和版本。按任务选择下列指南。Chrome 的 API、版本和商店要求在其他浏览器上需另行核对。

- Chrome API、MV3 开发与 Chrome Web Store：从官方 [`chrome-extensions` 子 Skill](vendor/modern-web-guidance/chrome-extensions/SKILL.md) 进入，按需加载它自己的引用。项目现有架构与任务授权决定实施和发布范围。
- 本地制品、兼容性、重载、后台冷启动或导航后失效：读 [Joyally 排障经验](references/field-notes.md) 的对应章节，按原入口回验。
- 由 Agent 操作网页时，读 [Agent 驱动的扩展](references/agent-runtime.md)，区分通用运行时、页面观察与驱动、项目宿主、业务 Skill 和受保护工具。普通扩展无需引入 Agent 分层。
- 扩展界面的组件和布局设计可使用 `joyally-design`，图标接入与小尺寸验收可使用 `joyally-icons`。

上游子 Skill 保留原名、源文件和相对引用，由本入口按需加载。Joyally 补充放在 `references/`，来源和更新方法见 [NOTICE](NOTICE.md)。
