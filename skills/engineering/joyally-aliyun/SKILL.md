---
name: joyally-aliyun
description: 使用阿里云官方 CLI 的 Domain 插件查询、核对和变更阿里云托管的 DNS 解析记录；适用于域名接入、A/CNAME/TXT 配置与解析回验。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Aliyun

使用阿里云官方 `aliyun` CLI 和 Domain 插件维护 DNS。Skill 是操作约定，不提供账号权限，也不内置 AccessKey、会话或第三方 SDK。命令和参数以当前安装的 `aliyun domain <subcommand> --help` 为准；[官方入门文档](https://help.aliyun.com/zh/dws/getting-started/use-alibaba-cloud-domain-through-cli)说明安装、登录和常用命令。

## 准备与身份

1. 检查 `aliyun version`、`aliyun domain version` 和所需子命令的 `--help`。缺少 CLI 或插件时，按官方文档安装；运行下载的安装脚本前先检查来源与实际操作，不在 Skill 中固定本机路径。
2. 只在当前任务需要云端访问时检查 `aliyun domain auth`；身份不明时用 `aliyun domain whoami` 回读。身份验证不等于拥有目标域名或 DNS 写权限。
3. 已有有效凭据就复用。仅在用户请求登录或任务确实需要且尚未认证时运行 `aliyun domain login`。OAuth 浏览器页面可能要求账号管理员授权 `official-cli`；若授权范围超出当前操作，先展示实际范围并取得对应确认。登录完成后回读 CLI 状态，不把打开授权页当成登录成功。
4. 不读取或打印 `~/.aliyun/config.json`、AccessKey、STS token、OAuth 回调 URL。凭据只保存在 CLI 的正常凭据链，不写入项目文件、测试或日志。

## DNS 操作

1. 明确托管 zone、相对主机记录、类型、值、解析线路和 TTL。用 `aliyun domain dns list --domain <zone> --host <host>` 查询目标；检查 `has_more` 并翻页直到查全，必要时再按类型和线路筛选。修改已有记录时取准确的 `record-id`，不要按位置或模糊名称猜测。
2. 使用 `aliyun domain dns create` 或 `update` 的无确认调用取得当前 before/after 预览。若返回 `no_change`，确认无需写入，再继续完成用户要求的解析和目标站验收；若现状、账号、zone 或目标值与用户意图不符，停止并核对。
3. 把当前预览的具体 before/after、zone、目标记录和 `plan-id` 交用户确认；只有用户已针对同一份预览明确批准才提交。按 CLI 要求把该 `plan-id`、`--confirm-domain <zone>` 与 `--confirm=true` 用于同一变更。预览变化后重新核对，不自动重试写命令，也不把对 DNS 的授权扩大到注册商、DNSSEC 或其他云资源。
4. 写后用 `dns list` 或 `dns detail` 回读记录。配置保存、权威 DNS 生效、公共递归解析传播、目标平台域名验证与网页可访问是不同结果，按任务所需分别验收。

域名注册、注册商 NS、glue、DNSSEC 和其他阿里云产品不由本 Skill 的 DNS 记录流程推断完成；需要时先查对应官方子命令与权限。
