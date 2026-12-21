---
name: joyally-package
description: 管理开发中及已发布的 npm 包版本。适用于盘点本地与 workspace 版本、检查 registry 和 dist-tag、预检版本发布、把消费者从本地 tarball 切到精确版本、核对 lockfile 与实际安装版本。
license: MIT
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Package

先取得本地源码版本、目标 registry 的版本和标签、消费者的声明和锁定版本。分别记录这几类事实，尤其不要把源码版本、发布标签和消费者安装版本互相代替。

## npm 版本盘点

用 Node 包目录或 workspace 的实际包目录传给 `--source`。用 `--package` 查无需本地源码的包。重复 `--consumer` 可同时核对多个 npm 消费者。脚本路径相对于本技能目录。

```sh
python3 scripts/npm_status.py --source /path/to/package --consumer /path/to/app
python3 scripts/npm_status.py --package @example/browser-extension --local-only --consumer /path/to/app
```

查询优先使用显式 `--registry`，其次为源码声明的 `publishConfig.registry`，再用 npm 的 scope 和默认配置。npm 404 可能意味着包不存在或当前账号看不到。认证、查询失败和标签不一致均要按返回状态报告。锁文件的 `file:`、workspace 链接、registry 制品及未安装状态分别核对。

## 发布和消费者迁移

1. 发布前确认目标 registry、包名、精确版本、访问级别、标签及期望保留的旧标签。检查 `npm pack --json` 的文件清单和完整性。候选版本已存在时先回读内容，再决定复用现有版或按项目规则换版本。
2. 有发布授权时按项目流程对核过的 tarball 执行 `npm publish`，显式指定目标 registry 和 dist-tag。读回版本、完整性和实际标签后再报告结果。可用 `--expect-tag next=0.1.0` 核验指定标签。
3. 将消费者切到指定精确版时，通过其 npm 配置安装该版本并重建锁文件。回读 `resolved`、`integrity` 和实际安装版本。确认干净安装可复现，再删除仅用于这次迁移的本地 tarball。包发布、代码推送和应用分发按各自授权执行。
