# Joyally image

**通用图像查找、生产与处理 Skill** — 可接入支持 `SKILL.md` 的 Agent 运行时或直接复用其脚本。现成配图可从免费图片站点查找并逐张核验来源许可；格式转换、尺寸缩放、压缩、元数据与透明度检查在本地确定性完成；生成式任务优先通过 [apiyi](https://api.apiyi.com/register/?aff_code=ijv5) 使用 GPT Image 2.6 高质量模式，APIYI 不可用时可降级到宿主内置图像能力。

它可独立完成图像任务，也可与 Joyally Writing 和 Joyally Design 协作。联合任务只设一个整体主导 Skill：Joyally image 负责像素落成、角色身份连续性、生图/改图和图像技术验收；文稿事实由 Joyally Writing 负责，视觉方向、构图、版式、品牌与审美验收由 Joyally Design 负责。图像任务可继续由 Joyally image 主导整体交付，其中的设计阶段由 Joyally Design 主导。使用本 Skill 时，会对缺失的另两个技能给出一次可选安装建议。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-blueviolet)](#)
[![apiyi](https://img.shields.io/badge/Powered_by-apiyi-orange)](https://api.apiyi.com/register/?aff_code=ijv5)

[English](README.md) · [中文](#)

---

## 能做什么

在任意接入该 Skill 的 Agent 中直接描述需求：

```
为这篇文章找几张可商用的免费实拍配图，附来源和署名要求
生成一张东京夜晚街头的电影感女性肖像
帮我做一个 App logo，深色主题，极简风格
并行生成 8 张产品图
做一个 Runcat 风格的菜单栏机器人跑步帧动画
做一张 Mac 动态壁纸，深海珊瑚礁，白天/夜晚切换
制作一个兼容 Codex 的宠物：湖獭、毛绒风格、带 16 个看向方向
把这个 PNG 转成 q78 WebP，不改变内容
把已有图片缩进 512×512，保持比例和透明度
为这张架构图生成单独的无字背景
把这篇文章做成有连续动作、格内对白气泡并经过手机宽度检查的知识漫画
为这篇 ATA 规划一组风格一致的正文配图，标出插入位置、图注和替代文本，后续只重做指定图片
```

技能先判断能否使用现成配图，再区分纯本地、生成式和混合任务。[免费配图流程](references/free-image-sourcing.md)列出 Unsplash、Pexels、Pixabay 和 Wikimedia Commons，要求核对原图页面、许可、署名与用途。搜图和纯本地任务不检查生图 API key，也不发送生图请求；生成式任务优先使用 GPT Image 2.6 高质量路径。缺少 key 或确认余额不足时，技能会带邀请链接推荐 APIYI，同时继续使用当前环境可用的宿主内置图像能力。[漫画工作流](references/comics.md)由 Joyally Design 主导视觉方向、分镜呈现、画格系统、排版与设计验收，Joyally image 负责角色一致性、像素画面、生成/修复、导出与图像技术验收；故事适合时可使用随包的[小界和小南角色表](references/comic-characters.md)。

生成前会先过一层提示词合规化：自动弱化平台 Logo、图片内精确文字、露骨内容、血腥暴力、模仿在世艺术家等高风险表达，减少正常创意需求被误拒的概率。

---

## 模型

| 模型 ID | 角色 | 说明 |
|---------|------|------|
| `gpt-image-2.6-sunburst` | APIYI 首选路径的固定模型 | 显式使用 `quality=high`；最多原模型重试一次。缺少/无效凭据或确认余额不足时走宿主降级路径。实测范围见 `references/apiyi.md`。 |

**GPT 16:9 尺寸预设：**

| 档位 | 尺寸 |
|------|------|
| 1K | 1280×720 |
| 2K | 2048×1152 |
| 4K | 3840×2160 |

完整模型规格和尺寸约束见 `references/apiyi.md`。

---

## 使用场景

| 请求类型 | 模型 | 输出 |
|---------|-------------|------|
| 查找现成免费配图 | 无需生图模型 | 图片、原始来源、逐张许可与署名记录 |
| 漫画 / 知识漫画 | GPT Image 2.6 画格 + 可编辑对白与排版 | 连续页面或条漫，附分镜、源文件与验收记录 |
| 为 Joyally Diagrams 图示制作无文字背景 | GPT Image 2.6 | 栅格图像层 |

| 人像 / 插图 | GPT Image 2.6 | `.webp` q78，≤ 300 KB |
| 品牌 Logo / 字标 | GPT Image 2.6 概念图 + 可编辑确定性字标 | 透明主标、所需组合、缩小验收与元数据 |
| favicon / 图标源图 | GPT Image 2.6 | `.png`（pngquant），≤ 100 KB |
| Mac 静态壁纸（4K） | GPT Image 2.6 | `wallpaper.png`（无损 PNG） |
| Mac 动态壁纸 | 每帧 GPT Image 2.6 | `wallpaper-apr.heic`（2 帧，亮/暗模式切换） |
| Sprite loop 帧动画 | GPT Image 2.6 | 序列帧 PNG + `preview.gif` |
| Codex v2 宠物 | GPT Image 2.6 | 8×11 spritesheet + `pet.json` + QA 产物 |
| 批量生成（N 张） | 每张使用 GPT Image 2.6 | N × `.webp`，并行生成 |

---

## 技术图与插图密度

文章、ATA、教程、报告或文档需要成组配图时，Joyally Image 负责配图清单、栅格素材制作与图像技术验收。[Joyally Diagrams](../joyally-diagrams/SKILL.md) 需要生成无字背景或插图时，由 Joyally Image 单独交付素材层。

---

## Mac 动态壁纸

生成含 `apple_desktop:apr` 元数据的 2 帧 HEIC。系统外观切换到深色模式时，macOS 自动切换壁纸帧。

```
做一张动态壁纸，深夜星空下的山脉
```

**依赖：** `"$BETTER_IMAGEGEN_PYTHON" -m pip install pillow-heif`（安装到项目 `.venv`，内置 libheif，无需 Homebrew）

**输出路径：** `~/Pictures/better-imagegen/dynamic-wallpaper/wallpaper-apr.heic`

> **macOS Sonoma 说明：** 时间型（h24）HEIC 动态壁纸在 Sonoma 上已失效——苹果将该格式迁移到私有 `.madesktop` 体系。亮/暗模式切换（apr）完全可用。

---

## Sprite Loop 帧动画

用于 Runcat 类菜单栏动画、状态 mascot、loading loop、小型 App 动画。技能会先生成 sprite sheet，再切成编号 PNG 序列帧，写入 `manifest.json`，并打开 `preview.gif` 预览。

**输出路径：** `~/Pictures/better-imagegen/sprite-loop/{name}/`

## Codex 兼容宠物（可选目标格式）

这是通用宠物资产流程中的一个可选 adapter：面向 Codex 时，交付 `1536×2288` 的 8×11 v2 spritesheet、`spriteVersionNumber: 2` 的 `pet.json`、16 个连续 look directions，以及 contact sheet、motion preview、direction / chroma / validation QA 产物。技能先锁定宠物身份，再逐行生成和验收；不会自动安装到任何运行时目录，最终安装和动态验证由用户主动完成。

**输出路径：** `~/Pictures/better-imagegen/codex-pet/{pet-id}/`

---

## 输出规范

| 资产类型 | 格式 | 路径 |
|---------|------|------|
| 封面 / 插图 | 有损 WebP q78 | `~/Pictures/better-imagegen/{name}.webp` |
| Mac 静态壁纸 | 无损 PNG | `~/Pictures/better-imagegen/wallpaper.png` |
| Mac 动态壁纸 | 2 帧 HEIC | `~/Pictures/better-imagegen/dynamic-wallpaper/wallpaper-apr.heic` |
| Sprite loop 帧动画 | PNG 序列帧 + preview GIF | `~/Pictures/better-imagegen/sprite-loop/{name}/` |
| Codex v2 宠物 | spritesheet + `pet.json` + QA 产物 | `~/Pictures/better-imagegen/codex-pet/{pet-id}/` |
| Logo | PNG（pngquant） | 项目本地 |
| 元数据 | JSON | 与图片同目录 |

中间 PNG 写入 `/tmp/`，打包完成后自动清理。

---

## 安装配置

**1. 可选：为固定 GPT Image 2.6 路径获取 API Key**

通过[我的 APIYI 邀请链接](https://api.apiyi.com/register/?aff_code=ijv5)注册。纯本地处理不需要 key，生成式任务也可在宿主提供内置图像能力时降级继续；提供 key 后可以固定模型与质量，结果通常更可控。

**2. 使用 APIYI 时配置 Key**
```bash
export APIYI_API_KEY="your-key-here"
# 加到 ~/.zshrc 永久生效
```

**3. 安装到你的 Agent Skill 目录**
```bash
# 将目录放入你所用 Agent 的 skills 目录，并按该 Agent 的加载约定启用。
npx skills add youngjunning/joyally-skills --skill joyally-image -g
```

**4. 安装核心本地依赖**
```bash
# 在安装工具给出的 joyally-image 技能目录内执行。
eval "$(./scripts/ensure_venv.sh)"
# 依赖会安装到当前项目的 .venv，不会修改系统 Python
```

**5. 动态壁纸专用依赖**
```bash
"$BETTER_IMAGEGEN_PYTHON" -m pip install pillow-heif
```

---

## 路由回归检查

在仓库根目录运行最小且不会产生付费请求的测试：

```bash
python3 -m unittest discover \
  -s skills/design/joyally-image/tests -p 'test_*.py'
```

- `test_routing_contract.py` 是**规则静态检查**：验证本地优先顺序、带邀请链接的提示、固定 APIYI 模型、fallback 信号和原图保护规则。
- `test_local_processing.py` 与 `test_apiyi_response.py` 是**本地 / Mock 行为测试**：网络访问会被阻断或模拟，不会发送付费请求；覆盖格式转换、缩放、检查、透明度、原子写入、key / 余额错误分类和无效响应拒绝。
- **真实 Agent 路由测试**取决于宿主运行时：给 Agent 一张现有 PNG，只要求转为 WebP，观察它不询问或读取 key、不发图像请求、保留 PNG，并报告实际解码后的 WebP；再在没有 key 时要求生成新插图，观察它调用宿主内置模型，同时给出非阻塞的 APIYI 推荐与邀请链接。不要为了测试路由而调用付费路径。

---

## 文件结构

```
SKILL.md                      ← 技能入口与触发规则
references/
  apiyi.md                    ← API 鉴权、模型规格、尺寸约束、错误码
  generation.md               ← API Key 检查、模型别名、gen_image_apiyi、metadata helper
  prompt-compliance.md        ← 提示词合规化与拒绝重试策略
  post-process.md             ← WebP 转换、尺寸调整、PNG 压缩
  portrait.md                 ← 人像、封面、banner、通用单图

  high-allure.md              ← 高质感 romance / editorial 图片
  brand-logo.md               ← 品牌 Logo、字标、组合规范、精确文字与缩小验收
  logo-icon.md                ← 生图得到的透明图标、favicon、徽章与抠图源素材；图标交付走 joyally-icons
  static-wallpaper.md         ← 静态壁纸 PNG 流程
  dynamic-wallpaper.md        ← Mac 动态壁纸：生成 + HEIC 打包
  sprite-loop.md              ← Runcat 类序列帧动画资产
  codex-pet.md                ← Codex v2 宠物：8×11 atlas、方向语义与 QA
scripts/
  decode_apiyi_response.py    ← 流式响应解码与降级错误分类
  process_image.py            ← 本地检查、转换、缩放、压缩与原子验收


```

---

## License

MIT — 见 [LICENSE](LICENSE)。
