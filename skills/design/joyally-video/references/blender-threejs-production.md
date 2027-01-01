# Blender 与 Three.js 的 3D 镜头流程

Video 决定镜头目的、运动节奏、接入方式与验收条件。Blender 内的建模、动画、导出与离线渲染统一交 [Joyally 3D](https://github.com/youngjunning/joyally-images/blob/main/skills/joyally-3d/references/blender-animation.md)。已有 GLB 或渲染序列时从接入检查开始。

用于需要真实空间关系，又希望用代码反复调整并复现画面的镜头。先读[画面工具选型](visual-tool-routing.md)，用一个代表镜头决定是否采用。只要网页交付时，在目标浏览器上验收交互与性能。交视频时，在现有时间线上验收实际成片。

## 为什么适合 AI 辅助制作

Blender 是开源 3D 创作套件，负责建模、材质、动画与离线渲染。用 `bpy` 可以按参数编辑对象、相机和灯光，也可保留 `.blend` 供人工接手。Three.js 用 JavaScript 表达场景、相机、材质和渲染，在浏览器预览，也可由视频帧号驱动画面。在机械拆解、地形运镜或产品演示中，两者可以通过 GLB 交接。代码生成、Vibe Coding 式快速预演与浏览器图形能力的演进，让“改参数、跑场景、看结果”的迭代更快。可用性按当前镜头试验。 [Blender Python API](https://docs.blender.org/api/current/info_quickstart.html) · [Three.js 文档](https://threejs.org/docs/)

- Three.js 的 WebGPU 渲染器和 TSL 节点材质持续演进。r187 发布记录包含 WebGPU 路径追踪示例的更新。按项目锁定版本，在实际导出浏览器核对初始化、材质和所需后处理，并验证实际使用的渲染后端。 [r171 发布记录](https://github.com/mrdoob/three.js/releases/tag/r171) · [r187 发布记录](https://github.com/mrdoob/three.js/releases/tag/r187) · [WebGPURenderer](https://threejs.org/docs/pages/WebGPURenderer.html)
- LLM 3D Worlds Arena 让模型分别通过 Blender Python 或 Three.js 生成 GLB，参与者在浏览器中探索场景后盲投，题集含 49 个案例。比较的是特定模型、输入与生成管线下的场景偏好。引用分数需附榜单快照日期、模型版本和比较口径。 [Arena 评测说明](https://huggingface.co/spaces/3d-arena/llm-3d-worlds-arena/blob/main/README.md)
- Google Three-Live 是受限 Three.js 脚本生成 GLB／USDZ 的案例。官方披露的典型 2–5 毫秒指内存序列化环节。CCORE 的 Qwen3.5-4B-3D-Coder 是专门生成 HTML／JavaScript 场景的模型实例，效果与本地开销按目标机器和镜头实测。Vibe Jam 的获奖公告可用于找作品，技术栈比例须按作品源码或作者披露逐一核实。 [Three-Live 公告](https://opensource.googleblog.com/2026/11/introducing-three-live-ai-generated-3d-ar-webxr.html) · [模型卡](https://huggingface.co/ccore/Qwen3.5-4B-3D-Coder) · [Vibe Jam 2026 公告](https://levels.io/vibe-jam-2026-winners-quality)

## 从可编辑场景到时间线

1. **先定源资产和验收约束。** 用旁白 cue 或动作定镜头入出状态。一个例子是齿轮组从装配态展开，让观众看清传动顺序，再在指定帧复位。保留 `.blend` 与贴图、生成资产的 `bpy` 脚本（如有）、Three.js 源码和依赖锁。GLB、帧序列和视频属于各阶段的输出。修改几何从资产源重导，调整 Three.js 掌管的镜头或动作只重算相关镜头。明确物件 ID、单位、轴向、枢轴、可接受的尺寸和位置，以及哪些帧应看到哪个部件。
2. **按实际画面需要选路径。** 规则图形、参数化部件或交互可先用 Three.js 直接搭简模。复杂拓扑、骨骼和手工材质可在 Blender 内完成，再导出 GLB 让 Three.js 编排相机与动作。需要 Blender 专有材质、模拟、离线光照或目标浏览器无法可靠复现效果时，直接交 Blender 渲染的帧序列或镜头文件。 [Blender glTF 导出](https://docs.blender.org/manual/en/5.2/addons/scene_gltf2.html) · [Three.js GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html)
3. **按绝对时间求帧。** 加载模型、贴图、解码器并等待渲染器就绪，按镜头本地帧号和 FPS 计算 `t = frame / fps`。直接设置相机、物体和动画状态。用 `AnimationMixer.setTime()` 时核对循环、剪辑时长和首尾姿态。用相同、乱序和重复请求检查同一帧可复现。对状态依赖的模拟烘焙缓存，或改用预渲染素材。 [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html)
4. **让 Agent 跑一遍、看一眼、再改。** 先校验 GLB 导入和必要对象、有限坐标、包围盒、单位、姿态与关键帧约束，可自动化的写进项目现有检查。再用目标渲染入口输出镜头的进、中、出帧和遮挡最复杂的帧，回看穿插、破面、可读性与动势。基于图像和对象 ID 定位原因，局部修代码或资产，重新渲染并比较受影响的帧。机器检查证明可度量的约束，观看短样判断叙事是否清楚。
5. **接回现有总时间线。** Remotion 可逐帧驱动适合 React 复用的 Three.js 镜头。HyperFrames 直接托管时，由全片主时钟换算镜头本地时间；无法可靠接管时，用固定帧率预渲染素材。交镜头版本、素材版本、帧率、帧数、画布、透明与色彩约定、入出点和音频 cue。既有双框架工程按[Remotion 与 HyperFrames 组合制作](remotion-hyperframes-production.md)接入并复看带真实旁白、字幕和音乐的代表短样。

## 三类常见问题

| 症状 | 处理与回验 |
| --- | --- |
| 导出后破面、发黑或关节变形 | 请 3D 按镜头角度检查拓扑、法线、背面、UV、对象变换和修改器的导出结果。核对骨骼与变形，烘焙目标端不支持的材质或效果；重导后在实际 Three.js 入口比较画面。 |
| GLB 加载慢、首次渲染空白 | 先量下载、解码和首帧，按瓶颈做网格简化、贴图降采样，或选 Draco／Meshopt 网格压缩、KTX2 纹理。加载端配置对应解码器，用冷启动复测，检查导出清晰度与目标端兼容。 |
| 实时阴影拖慢播放，移动端掉帧或发热 | 在目标设备用代表场景测帧时间和持续播放。按视觉优先级缩小阴影范围、减少投影光源、下调分辨率或烘焙静态阴影。线性视频同时核导出耗时、卡帧和闪烁。 |

镜头代码跑通后，应能拿出同一版本的可编辑素材、可复现帧、检查结果与合成短样，供最终观看验收。
