# 从统一入口选择专业技能版本

专业仓独立测试、打标签并发布 GitHub Release。Joyally Skills 每个组合版本在自己的 Git 标签中保存一份 versions.json，其中列出各专业仓的稳定标签、完整提交和技能路径。主入口版本由本仓标签确定。专业仓发新版后，已有组合保持不变。

## 安装与检查

使用 macOS 或 Linux、Python 3.10+、Git 和可创建符号链接的文件系统。先从 [Releases](https://github.com/youngjunning/joyally-skills/releases) 选择带清单的版本。下例安装两个专业技能，目标目录必须尚不存在。

```sh
git clone --depth 1 --branch v9.4.0 https://github.com/youngjunning/joyally-skills.git catalog
python3 catalog/bundle.py list
python3 catalog/bundle.py install --dest ./demo/.agents/skills --skill joyally-illust --skill joyally-motion
python3 catalog/bundle.py status --dest ./demo/.agents/skills
```

整套安装可把两个 `--skill 名称` 换成 `--all`。它覆盖清单里的专业技能，主入口仍从本仓单独安装。直接使用 find.py 提示的 npx 命令会跟随来源仓，适合单独试用。各技能沿用来源仓许可及依赖要求，安装器不运行专业仓的安装脚本。宿主须支持从指定目录发现符号链接。

## 升级和回滚

从 v9.3.0 升级到 v9.4.0 时，已选的 `joyally-illust` 会从 Studio 子目录迁至独立仓库根目录。可在 status 的 sources 中检查 `youngjunning/joyally-illust`，回滚后仍能使用原有快照。

取得另一组合版本后，从那一版运行升级命令。把下例中的 TAG 设置为选定的发布标签。

```sh
git -C catalog fetch --depth 1 origin "refs/tags/${TAG:?请先设置 TAG}:refs/tags/$TAG"
git -C catalog checkout --detach "refs/tags/$TAG"
python3 catalog/bundle.py upgrade --dest ./demo/.agents/skills
python3 catalog/bundle.py status --dest ./demo/.agents/skills
python3 catalog/bundle.py rollback --dest ./demo/.agents/skills
```

升级沿用原选择，整套安装跟随新清单增减。版本和选择都没变化时保留现状。每次有变化时先在同级隐藏目录 `.skills-joyally` 建立快照，核对标签、提交和技能入口后再切换目录链接。下载或校验失败时原版继续可用。回滚只切回上一次成功安装的专业技能快照，可离线执行。用 status 的 selection 查看已启用项，sources 包括所用仓的全部入口。

保留快照目录及其绝对路径。已跟踪文件有本地改动时操作会中止。未跟踪文件留在原快照，配置和业务数据请另行保存。已有普通目录、全局链接及 npx 安装不自动接管。对同一目标请串行操作。

## 维护组合版本

维护者在本仓使用已登录的 GitHub CLI 和 Git。默认只验证，选择更新时取对应仓的最新稳定 Release。

```sh
python3 scripts/pin_releases.py --update youngjunning/joyally-studio
git diff -- versions.json
python3 scripts/pin_releases.py
python3 -m unittest discover -s tests
```

首次建表或全量更新用 `--all`。核对来源仓发布说明、技能清单和差异，更新 CHANGELOG.md 后一同提交。若旧标签对应的提交变化，先排查来源并发布新标签。主分支 CI 在组合发布前验证锁定版本并做全量安装。只更新一个专业仓时，其他仓无需重新发版。需要复现旧组合时使用它对应的主仓标签。
