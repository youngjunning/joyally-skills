# 交互动效工具能力矩阵

本矩阵用于 Web、产品界面与实时交互选型，不要求安装全部工具。能力和许可证于 2026-11-21 从各项目官方 GitHub 仓库核对；采用前仍以目标版本的源码、许可证和项目约束为准。视频 [《AI 做动画能有多炫？10 分钟看 20 个开源工具》](https://www.bilibili.com/video/BV1vpWq6xENs/) 是原始发现线索，能力边界与许可结论来自官方仓库。

## 选型顺序

1. 先选输出：产品 UI、网页动态图形、交互角色资产或实时交互场景。
2. 再选时间模型：状态驱动、wall clock、物理积分或可拖动的交互进度。
3. 最后选实现：优先沿用现有栈；新增工具必须解决明确缺口。相邻工具可以做概念验证，但生产链路只保留必要角色。

## Web、UI 与动态图形

| 工具 | 最适合 | 选择信号 | 边界 | 官方许可 |
| --- | --- | --- | --- | --- |
| [Anime.js](https://github.com/juliangarnier/anime) | DOM、SVG、对象属性的通用时间线 | 需要轻量 timeline、stagger、路径或多目标编排 | 不负责 React 状态模型 | MIT |
| [Motion](https://github.com/motiondivision/motion) | React 与 JavaScript 的产品动效、手势和 layout animation | React 产品需要声明式状态、presence、drag 或共享布局 | 不因项目使用 React 就自动替换已有 motion 栈 | MIT |
| [React Spring](https://github.com/pmndrs/react-spring) | 由物理感驱动、可中断的 React 状态动画 | 连续输入、拖拽或状态变化需要 spring 响应 | 精确进度回放通常需要额外时间控制 | MIT |
| [mo.js](https://github.com/mojs/mojs) | Web motion graphics、burst、shape 和短促反馈 | 需要图形化爆发、粒子式强调和自定义 easing | 高频产品 UI 不应被装饰性爆发淹没 | MIT |
| [Flubber](https://github.com/veltman/flubber) | SVG path 与形状间平滑插值 | 输入是不同拓扑的 SVG 形状，需要可靠 morph | 只解决形状插值，不是完整动画系统 | MIT |
| [KUTE.js](https://github.com/thednp/kute.js) | 浏览器 tween 与 SVG morph | 需要模块化 tween、路径、颜色和 transform 插值 | 与主 timeline engine 能力重叠时不重复引入 | MIT |
| [AnimXYZ](https://github.com/ingram-projects/animxyz) | 基于 CSS utilities 的组合式进入退出 | 内容站或组件库需要低成本一致预设 | 复杂 choreography 与物理交互不是其主场 | MIT |
| [Lottie Web](https://github.com/airbnb/lottie-web) | 播放 After Effects 导出的矢量 timeline | 设计师交付 JSON 资产，runtime 只需播放、seek 和事件 | After Effects 特性并非全部可导出；资产本身另行授权 | MIT |
| [Rive Web Runtime](https://github.com/rive-app/rive-wasm) | 带状态机、输入和交互的矢量动画 | 资产需要在 runtime 根据 hover、数值或业务状态响应 | runtime 开源不等于 authoring 服务、文件和字体自动获权 | MIT |

## 交互角色资产

| 工具 | 最适合 | 选择信号 | 边界 | 官方许可 |
| --- | --- | --- | --- | --- |
| [Inochi2D](https://github.com/Inochi2D/inochi2d) | 分层 2D 角色绑定和实时 puppet | 已有分层插画，需要参数、网格和实时表情动作 | 需要专门的分层资产与 rig；模型文件另行授权 | BSD-2-Clause |

## 实时 2D、3D、物理与粒子

| 工具 | 最适合 | 选择信号 | 边界 | 官方许可 |
| --- | --- | --- | --- | --- |
| [Three.js](https://github.com/mrdoob/three.js) | Web 3D、相机、材质、shader 和后处理 | 浏览器场景需要真实深度、光照或 GPU 效果 | 需要自行管理场景、资源、时钟、性能和输入 | MIT |
| [Godot](https://github.com/godotengine/godot) | 完整 2D/3D 游戏与交互应用 | 需要场景树、物理、脚本、编辑器和跨平台导出 | 对单个网页微交互过重；导出平台与第三方组件另查 | MIT |
| [Matter.js](https://github.com/liabru/matter-js) | 浏览器 2D 刚体物理 | 动画必须由碰撞、约束、重力或连续模拟产生 | 物理真实不等于视觉反馈正确；可回放需固定步长和 seed | MIT |
| [tsParticles](https://github.com/tsparticles/tsparticles) | 可配置粒子、烟花、confetti 和背景效果 | 需要成熟粒子系统及框架适配 | 控制粒子量、交互监听和后台运行；不替代主叙事 | MIT |

## 组合建议

1. 产品 UI：现有平台能力或 Motion / React Spring 作为主状态动画；Flubber 或 KUTE.js 只补形状插值；Lottie / Rive 作为独立资产 runtime。
2. 数据叙事：主 timeline 加 SVG/Canvas；只有真实深度需要 Three.js，只有真实碰撞需要 Matter.js，只有大量粒子需要 tsParticles。
3. 交互角色：Inochi2D 或 Rive 取决于输入资产和交互需求；没有分层源稿或 rig 计划时不承诺实时角色。
4. 游戏与沉浸式体验：Godot 负责完整应用；Three.js 负责浏览器场景。两者互换通常意味着重做运行时，而不是替换一个依赖。
