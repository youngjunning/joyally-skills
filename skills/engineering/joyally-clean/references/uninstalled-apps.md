# 已卸载应用的残留

**整机发现。** 按实占从用户 Library 的 Caches、HTTPStorages、WebKit、Logs、Preferences、Saved Application State、Application Support、Containers 和 Group Containers 的一级条目筛选候选。优先核对大项；只读检查相关 LaunchAgents、登录项、系统级 LaunchDaemons 和 PrivilegedHelperTools。权限不足处记为未覆盖。

**指定 App。** 从可信的卸载记录、安装包、产品资料或 Info.plist 确定 Bundle ID。名字相似、厂商前缀和 Spotlight 无结果都只作线索。运行下面的只读定位器（SKILL_DIR 为本技能所在目录）：

```sh
python3 "$SKILL_DIR/scripts/find_app_residue.py" com.example.App
```

定位器列出用户 Library 中按 ID 精确命名的常规条目。产品显示名目录、UUID 容器、ByHost 配置、共享组和后台组件另按容器元数据、启动路径、签名或包收据核对。收据只能佐证历史归属，不证明当前独占。报告只需类型、位置、实占和处置原因。

**卸载与使用状态。** 结合明确卸载说明或卸载记录，检查常规及自定义安装位置、其他已挂载应用卷、实际 bundle 的 CFBundleIdentifier、后台进程及打开文件；Spotlight 命中须回读路径，区分运行副本、废纸篓和备份。再查同厂商其他 App、更新器和 helper 是否仍消费该项。只有缺少安装路径这条线索时列为待核实。应用仍安装时结束其卸载残留分支，清理残留不授权卸载应用本体。

| 候选 | 动作 |
| --- | --- |
| 已核实卸载、独占、空闲且可再生的缓存或临时更新碎片 | 逐项核对后按启动清单直接永久删除；活动更新或文件身份变化时跳过。 |
| 偏好、日志、Saved State、HTTPStorages、WebKit、Application Support、个人容器 | 先说明对应的设置、会话、文稿或诊断记录及丢失影响。用户明确包含该数据时才处理。容器内能独立识别的 Caches 子目录可以单独核对。 |
| 共享组、厂商公共目录、后台服务、系统扩展、特权 helper、凭据 | 有共享消费者或归属不清时保留。卸载服务或扩展使用厂商卸载器或系统管理入口，核对连带影响与授权。 |

目录删除前核对内部内容、挂载边界及软链接，不跟随链接或按厂商前缀通配批删。按相同 Bundle ID 复跑定位，对手工定位项和获准处理的服务分别回读实际状态，并记录同卷可用空间变化。
