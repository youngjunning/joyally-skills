# 贡献与维护

每个技能解决一个可描述的任务，入口写清触发条件与必要边界，详细流程放在 `references/`。沿用已有工具和目录，不为通用规范增加无关平台、后台扫描或服务。

提交更新前：

1. 核对事实来源、行为变化与授权范围；将个人路径、账号、密钥和业务配置留在使用项目。
2. 更新相关入口、引用、目录与变更记录，保留原有许可证和署名。
3. 运行 `python3 scripts/validate.py` 与受影响脚本的测试。需要联网、图像生成或目标设备的验收应单独说明实际结果。
4. 描述具体触发场景、改前行为、改后行为和验证依据，不把安装或静态检查写成实际任务效果。

新增或迁移时更新[专业目录](skills/productivity/joyally-skills/registry.json)。每项包含安装名 name、公开来源 repository、专业分组 group、可检索能力词 provides、所需材料与约束 inputs、交付物 outcome 和验收条件 acceptance。helpers 可省略，仅表示常见协作提示。新增提供方不要求修改消费方列表。同名能力可以有多个候选，必须保留消歧依据。核对源仓库的实际安装名称，运行 `python3 -m unittest discover -s tests -p test_registry.py`。主仓目录另登记在 [catalog.json](catalog.json)，历史副本标记 `snapshot: true`，不参与默认链接安装。校验通过后由各仓按自己的流程发布，主仓遵循 [README](README.md#版本与发布)。
