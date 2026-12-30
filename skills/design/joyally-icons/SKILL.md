---
name: joyally-icons
description: 设计、实现和验收产品图标：功能图标、导航图标、品牌标记、favicon、浏览器扩展与 App 图标。独立图标任务从这里进入；页面布局与整体视觉系统仍由 joyally-design 负责，需生成或修改图像时使用 joyally-image。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Icons

此目录供旧安装继续使用。现行版本和协作规则见 [Joyally Images](https://github.com/youngjunning/joyally-images)。

以实际显示位置和尺寸定义图标，而不是只评价放大的源图。先确认对象、动作或状态、已有品牌和图标体系、平台、背景、交付格式与项目现有资产；存量产品优先延续一致的图标语言。

## 分工

- 独立的图标设计、图标族、尺寸适配、组件接入和图标验收由本 Skill 主导。整页或整套主题任务由 `joyally-design` 主导，本 Skill 提供图标子产物与验收结果。
- 需要生图、改图或栅格资产生产时使用 `joyally-image`；其图像流程负责像素和格式质量。本 Skill 负责图标语义、使用场景、小尺寸识别和产品接入。纯 SVG 或现有图标库接入可直接完成。
- 角色头像、插画、图表与页面装饰不因尺寸小而变成图标任务。

先确认要交付的是图标源图、产品里的图标组件，还是平台安装资产。单独生成或修改像素源图时走 `joyally-image`。可接入产品的图标由本 Skill 负责语义、尺寸、状态与目标位置。已有图标体系能表达该动作时，直接复用相应图标和项目现有的交互控件。

## 选择与制作

1. 标准功能动作优先用项目现有图标库，保持同一控件族的尺寸、笔画、端点和对齐。Joyally React Web 的标准功能图标默认用 `lucide-react`；已有产品或主题采用 Kubai 等完整图标族时沿用它。关闭、搜索、菜单、返回、播放和重试等常见动作不换成生成插画。含义不明确时保留文字标签；图标按钮提供可访问名称，不用 Emoji 或 Unicode 符号冒充正式功能图标。
2. 品牌、导航与应用图标围绕可辨认的主体轮廓制作。选中态可以改变对象结构或姿态，不能只靠颜色表达状态。图标与文字、焦点和选中容器共同表达语义；装饰图标不应挤压标题、证据或操作区。
3. 在实际尺寸、浅深背景、默认和交互状态下检查主体占比、对比、边缘、光学居中与相邻图标一致性。功能图标及控件可见边界以 3:1 为可辨认基线；平台和项目有更具体要求时遵从项目。
4. 交付源文件、实际引用的尺寸或组件、接入位置和可见预览。分别核对文件存在、构建引用和运行端显示；无法访问运行端时说明缺口。
5. 整组图标一起在实际排列和最小尺寸下回读。对带动作的图标按钮或导航项，检查可访问名称、键盘焦点和状态变化。带动效时验证减少动态效果设置，确保关闭动画后仍看得懂动作和状态。

## 专项路径

- **Kubai Icons：** 用户指定 Kubai、产品已使用 Kubai，或当前设计 brief 选定其视觉语言时，阅读[Kubai 接入](references/kubai-icons.md)。先查官方目录，再决定复用、适配或绘制缺失图标；不因本 Skill 提供该路径就默认把所有产品改成 Kubai。
- **Chrome 扩展图标：** 阅读[扩展图标](references/chrome-extension-icon.md)，核对 Manifest、16/32px 工具栏与管理页。
- **品牌标记、favicon 与透明源图：** 本 Skill 负责图标语义、尺寸、接入和验收；需要生成像素源图时使用 `joyally-image/references/logo-icon.md`。
- **导航图标族：** 阅读[导航图标族](references/navigation-icon.md)，统一语义、光学比例与产品接入；其中的生成式源图由 `joyally-image` 制作。
- **动效与双色图标：** 阅读[动态 UI 图标](references/animated-ui-icon.md)，完成 SVG 或组件的确定性制作、交互与 Reduced Motion 验收。
- **Joyally 原创动效图标族：** 产品需要 Joyally 线性语汇且现有图标族未覆盖时，先看[20 枚可复用图标与预览](assets/motion-icons/README.md)。它是一个独立的起始图标族；按实际语义、尺寸和产品状态决定是否接入，不把预览页当成已验收的产品界面。
- **macOS App 图标：** 阅读[macOS App 图标](references/macos-app-icon.md)，完成 iconset、`.icns` 与 Dock 验收；缺少源图时由 `joyally-image` 生成像素素材。
