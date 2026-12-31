# Ubuntu 桌面与后台任务

## 查看桌面与电源状态

以下命令只读。用图形会话中的普通用户运行 GNOME 查询，避免读取 root 或另一个会话的配置。

```bash
cat /etc/os-release
uname -m
printf '%s / %s\n' "$XDG_CURRENT_DESKTOP" "$XDG_SESSION_TYPE"
loginctl list-sessions
gsettings get org.gnome.desktop.session idle-delay
gsettings get org.gnome.desktop.screensaver lock-enabled
gsettings get org.gnome.desktop.screensaver lock-delay
for mode in ac battery; do
  gsettings get org.gnome.settings-daemon.plugins.power "sleep-inactive-$mode-type"
  gsettings get org.gnome.settings-daemon.plugins.power "sleep-inactive-$mode-timeout"
done
```

GNOME 中 `idle-delay` 是闲置到熄屏的秒数，`lock-enabled` 决定自动锁屏是否开启，`lock-delay` 是熄屏到锁屏的额外延迟。接电和电池有独立的闲置睡眠策略，类型为 `'nothing'` 时不执行该项闲置睡眠，即使旧超时值仍然存在。用 [GNOME 锁屏帮助](https://help.gnome.org/gnome-help/session-screenlocks.html) 和 [自动挂起帮助](https://help.gnome.org/gnome-help/power-autosuspend.html) 核对桌面操作。

例如要设置闲置 15 分钟熄屏并立即锁屏，先查看三个旧值。用户授权更改后，在相同桌面用户会话中执行并回读。

```bash
gsettings set org.gnome.desktop.session idle-delay 'uint32 900'
gsettings set org.gnome.desktop.screensaver lock-enabled true
gsettings set org.gnome.desktop.screensaver lock-delay 'uint32 0'
```

若只要求关闭电池供电时的自动睡眠，单独修改 `sleep-inactive-battery-type` 为 `'nothing'`。撤销时恢复实际记录的原值。合盖、手动睡眠、低电量和系统级电源事件有另外的触发条件。

## 锁屏后的联网与任务

1. 用 `loginctl show-session <会话ID> -p LockedHint -p State` 确认目标桌面会话真的锁住了。用 `journalctl --since` 核对锁屏期间是否发生挂起或恢复。
2. 分别检查 Wi-Fi、网络隧道、DNS 和任务端点。用 `nmcli -t -f TYPE,STATE device status` 检查连接，`getent ahosts <任务域名>` 检查解析，再从任务实际运行的环境访问验证端点。宿主联网成功只说明宿主路径可用，浏览器内模拟器或容器的中继需要单独排查。
3. 用 `systemctl --user list-timers` 和 `journalctl --user -u <服务名>` 核对调度与运行输出。真实锁屏测试用一次性定时任务记录时间、锁屏状态、目标操作及结果。涉及表格时检查锁屏期间新增的真实业务数据。单纯测试锁屏无需调整开机登录或启用用户服务 linger。

参考 [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) 和 [loginctl](https://www.freedesktop.org/software/systemd/man/latest/loginctl.html) 核对计时、会话和日志行为。

## 可选的安卓自动化

明确要使用 WasmDroid 或 ADB 时才读这一节。WasmDroid 任务要核对浏览器标签页是否存活、安卓实例能否联网，以及启用 ADB 时设备是否仍在线。存在多台安卓设备时用 `adb devices -l` 核对目标，后续设备命令使用 `adb -s <序列号>`。ADB 探测成功只验证调试连接，真实业务数据要在目标 App 中核对。
