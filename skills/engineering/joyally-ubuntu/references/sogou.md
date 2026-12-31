# 搜狗拼音与 Fcitx

先查 [搜狗 Linux 安装指南](https://pinyin.sogou.com/linux/help.php) 和 [软件下载页](https://pinyin.sogou.com/linux/) 的适用版本与架构。Ubuntu 版本升级可能改变 `im-config` 菜单、Qt 依赖和图形会话。下列 Fcitx 4 兼容方式源自本机经验。

## 初始化或恢复桌面

1. 核对 Ubuntu 版本和 `dpkg --print-architecture`，再通过 `dpkg-query -W sogoupinyin fcitx-bin` 检查已有安装。已有可用的搜狗和输入法框架时保留现有配置。
2. 缺少搜狗时，从官网取得适用的安装包。用 `dpkg-deb -f ./<安装包>.deb Package Version Architecture Depends` 检查包信息，再按对应版本的官方指南安装。使用 APT 安装本地包时，以 `sudo apt install ./<安装包>.deb` 处理依赖。遇到发行版没有的依赖，先定位兼容性问题。
3. 选用该版本支持的输入法框架，在用户会话中启用搜狗，再按本文末尾的验收方式测试候选、上屏和中英文切换。

## 按症状排查

| 症状 | 首轮检查 |
| --- | --- |
| 语言支持中没有 Fcitx 4 | 查 `dpkg-query -W fcitx-bin sogoupinyin`、`im-config -l`、`im-config -m` 和 `~/.xinputrc`。再检查发行版是否提供 Fcitx 4 的 im-config 条目。最终以用户当前选项和会话内环境为依据。 |
| 已选 Fcitx，但状态栏没有或只能打英文 | 查 `pgrep -a -x fcitx`、`pgrep -a -x fcitx5`、`fcitx-remote -n`，核对 `~/.config/fcitx/profile` 已启用搜狗。检查用户自启动的命令和实际进程，保留用户已设快捷键。 |
| 搜狗守护程序、设置或候选栏启动失败 | 先检查受影响的单一进程。用 `ldd` 检查可信安装包的目标程序缺失库，核对本机启动包装器中的库和 QML 搜索路径，再查看相关错误。避免把输入日志、词库或用户配置原文贴进公开报告。 |
| 只有某个应用不能输入，或候选窗错位 | 比较一个已知正常的 XWayland 应用和目标应用。区分应用是原生 Wayland 还是走 XWayland、是否加载对应 GTK/Qt 输入模块、是否刚改过会话变量。优先用同一应用重现和回验。 |

## 已知兼容布局

- 搜狗 Fcitx 4 的会话配置常涉及 `XMODIFIERS=@im=fcitx`、`GTK_IM_MODULE=fcitx` 和 `QT_IM_MODULE=fcitx`。本机另设 `QT_IM_MODULES=fcitx`。诊断时区分配置文件值和具体进程继承的环境。更改登录环境后视情况重新启动应用或重新登录。
- 本机曾补齐系统目录 `/usr/share/im-config/data/` 下的 Fcitx 4 条目，再在用户会话选择 Fcitx。先检查系统文件是否由软件包管理、是否已有手工补齐，确认缺失才考虑恢复。旧恢复工具依赖特定旧配置和现场前提，不作为通用安装程序。
- 若搜狗需要旧 Qt 库，优先沿用已核实的用户目录兼容层。只对搜狗和 Fcitx 启动命令设置兼容库路径、QML 导入路径及 `QT_QPA_PLATFORM=xcb`。避免把这些参数设为所有应用的全局配置，或覆盖系统 Qt。具体目录、自启动文件和版本从本机档案核对。
- 备份即将修改的文件，然后验证用户会话中的英文输入、中文候选、上屏和切换。至少回验一个已知正常应用与用户出问题的应用。涉及 Wayland 时明确在哪种应用后端通过。另参阅 [Fcitx 上游的 Wayland 指南](https://fcitx-im.org/wiki/Using_Fcitx_5_on_Wayland) 了解工具包和协议差异，其中的配置面向 Fcitx 5。
