# Joyally CPA 来源

本包集成 [AdoptAI CPA Skills](https://github.com/adoptai/cpa-skills/tree/b2cc61a5dd1c28d8f1619cf0d04286f941589366/skills)，基线为 dev 分支 b2cc61a5dd1c28d8f1619cf0d04286f941589366。Copyright (c) 2026 AdoptAI。保留[完整 MIT 许可](vendor/adoptai/LICENSE)。

vendor/adoptai 下保留上游 43 个工作流、46 个脚本和纳税复核清单。原 SKILL.md 改为 GUIDE.md，便于单入口按需读取。清理行尾空白，债务契约计算改为受限十进制算术。上游仅提供业务资料与脚本，不继承其插件安装或环境配置。

Joyally CPA 新增中文路由、脚本入口、货币资金底稿及独立复算、未达账项导入和测试。更新上游时从该提交比较 skills 与 LICENSE 的变动，检查依赖、数据外发、公式计算和文件覆盖，更新索引及基线后运行 scripts/test_cash.py 与 scripts/test_cpa.py。
