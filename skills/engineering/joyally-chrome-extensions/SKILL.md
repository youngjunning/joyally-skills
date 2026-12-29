---
name: joyally-chrome-extensions
description: 开发、维护和验收 Chrome Manifest V3 扩展。随包提供 Google Chrome 官方 chrome-extensions 子 Skill，并补充 Joyally 在 CSS 兼容、本地制品、扩展重载、Service Worker 冷启动和页面导航恢复上的排障经验。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Chrome Extensions

先读目标项目的开发协议、`manifest.json` 和构建入口，确定本次涉及的扩展页面、后台或网页文档，以及要验证的安装来源和 Chrome 版本。

- Chrome API、MV3 开发与 Chrome Web Store：从官方 [`chrome-extensions` 子 Skill](vendor/modern-web-guidance/chrome-extensions/SKILL.md) 进入，按需加载它自己的引用。项目现有架构与任务授权决定实施和发布范围。
- 本地制品、兼容性、重载、后台冷启动或导航后失效：读 [Joyally 排障经验](references/field-notes.md) 的对应章节，按原入口回验。
- 扩展界面的组件和布局设计可使用 `joyally-design`。涉及 Agent 页面工具、业务 Skill 或受保护动作的分层时，可使用 `joyally-aice`。

上游子 Skill 保留原名、源文件和相对引用，由本入口按需加载。Joyally 补充放在 `references/`，来源和更新方法见 [NOTICE](NOTICE.md)。
