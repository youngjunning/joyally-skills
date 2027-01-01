# 维护约定

Joyally Skills 按专业成果组织技能。领域判断和验收归专业技能，跨项目通用的工程方法由 JoyStack 的 `joy-govern` 评估复用。Spotlight 只在 JoyStack 的 `joy-spotlight` 维护和分发。

按交付成果和实际缺口从全目录选技能，具体输入与验收规则见[维护指南](CONTRIBUTING.md)。专业分组只用于查找，helpers 只提供可选提示，禁止据此限制协作范围或递归加载。

维护[专业目录](skills/productivity/joyally-skills/registry.json)时，每个技能只登记一个现行公开来源。仅由宿主提供的技能填 `repository: null` 和 `hostOnly: true`，不放入本仓清单，禁止披露非公开地址。本仓清单只登记本仓维护的技能。调整职责时按[协作入口](skills/productivity/joyally-skills/SKILL.md)检查调用方与验收方。

1. `skills/<category>/<name>/` 是本仓库仍维护的公开技能的唯一维护源。保持技能名和相对引用稳定。`joyally-cpa` 只在独立仓库 `youngjunning/joyally-cpa` 维护和分发。`joyally-design` 只在独立仓库 `youngjunning/joyally-design` 维护。图像与 3D 由 [Joyally Images](https://github.com/youngjunning/joyally-images) 维护，运动与反馈由 [Joyally Motion](https://github.com/youngjunning/joyally-motion) 维护，Music、Voice、Video、Avatar 和 Media 由 [Joyally Audiovisual](https://github.com/youngjunning/joyally-audiovisual) 维护。独立技能只在主入口登记，不保留源码副本。
2. 只维护任务范围。迁移或更新不得覆盖未提交内容，不提交缓存、凭证、个人配置和安装证据。
3. 新技能同步更新 `catalog.json` 与 README；保留源许可证与第三方署名。第三方安装不等于原创。
4. 通用能力默认可公开；内部协议、业务信息、账号与私有目标配置留在私有维护源。公开前检查正文、脚本、测试夹具、元数据与附件。
   用户指定保持私有的技能即使可以泛化，也不另建公开通用版；产品专属技能留在所属项目。
5. 修改项目文本使用 `apply_patch`。运行 `python3 scripts/validate.py`，并执行受影响脚本的现有测试。静态检查不能代替外部服务、目标设备或发布验收。
6. 提交作者使用 `杨俊宁 <luozhu2021@gmail.com>`。发布、删除旧仓库和修改用户安装只在对应任务明确授权时进行。
7. 仓库版本以 `vX.Y.Z` Git 标签为准，由 [GitHub Actions](.github/workflows/validate.yml) 在 `main` 校验通过后发布。版本由提交历史计算，沿用同一工作流重试失败的发布。
