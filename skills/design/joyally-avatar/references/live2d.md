# Live2D 制作与驱动

交付目标是使用真实 Cubism 模型的带声表演。先按输入进入对应阶段：已有模型包先验收并驱动；已有分层 PSD 从绑定开始；只有插画则先拆层补画。通用 2D 网格动画或 PNG 位移可以作为另外一种交付，但不称为 Live2D。

## 1. 核对工具与源资产

- 分清三个角色：Cubism Editor 制作和导出模型；Cubism SDK 加载已导出的模型；VTube Studio 等应用驱动已有模型。安装 SDK 或主播软件不会把一张 PNG 变成已绑定角色。
- 核对本机 Editor 版本、运行架构、可启动状态、FREE/Trial/PRO 模式和目标运行时。按官方当前功能表检查保存、导出、参数与网格限制；先用能持续保存和导出的模式做短样，再扩展复杂度。不要把限时试用或云端免费额度描述成永久免费链路。
- 安装沿用当前任务授权；缺项与原有授权范围分别核对。需要管理员密码时让用户在系统窗口输入。等待安装期间可准备素材和时间线，但“下载完成”“安装完成”“编辑器可用”分别记录。
- 自动化优先使用当前版本实际支持的官方接口。External API 的读取/驱动能力不等于创建网格、绑定或导出能力；核对方法与版本后再调用。不以已过期 Alpha 的编辑 API 作为稳定版执行前提。GUI 无法完成且无受支持接口时，指出卡在哪个制作步骤，不把生成 JSON 当作编译 MOC3。

## 2. 分层素材与外观

交给 `joyally-image` 的素材契约包含批准参考、镜头范围、允许动作、画布尺寸、各层位置与遮挡关系，并使用其 Live2D artwork 分支检查中性姿势复合与 PSD 实际导入。默认先做正面或轻转头的半身口播，具体取景服从项目。

| 动作 | 素材要求 | 进入绑定前的检查 |
| --- | --- | --- |
| 眨眼与视线 | 左右眼分开；眼白、虹膜/瞳孔、眼睑/睫毛等按动作拆分 | 闭眼可完全闭合；眼球移动不露出空洞 |
| 说话 | 上下唇/口线、口腔、必要的牙齿与舌头，保持参考的嘴位置与大小 | 闭口无黑洞，张口不拉伸整张脸 |
| 转头、头发跟随 | 脸、耳、前后发、主要发束与饰物，补足被遮挡区域 | 轻转头不会露透明缝或切断发梢 |
| 呼吸与头身动作 | 头、颈、躯干和需运动的衣服/配饰 | 颈部与衣领有足够重叠，无贴片滑动 |

PSD 使用 Editor 支持的颜色模式与图层类型，保留透明度、稳定命名和统一画布。逐层显示检查实际像素；把完整插画复制多层不算完成拆分。重新叠合后与批准参考同尺寸比较，先修五官、发型和轮廓偏差再绑定。

程序拆层接入时，检查原图 → 分层 PNG → 中性复合 → PSD 导入四个节点的色彩空间与位置。固定几个不透明的肤色、发色、衣料像素作数值对照，再看整张图；发现色偏先查读取/写入的 ICC 与 RGB 转换。一次 macOS 实作中，通用 RGB 转换使发色变浅，改用 ImageIO 解码、原始 RGBA 通道与显式 sRGB 后恢复了采样颜色。这是素材保真检查，不是统一强制转换所有来源到 sRGB。

按原图不透明区域检查复合后的覆盖缺口，并在深浅底检查透明边缘。封闭发丝空隙与浅色衣服分别处理；只从画布边缘去白会留下封闭白洞，按白色全局删除又会伤及衣服。中性姿态无缺口后，还需测试关节重叠和最大形变；覆盖检查不证明被遮挡区域已补画。

## 3. Cubism 绑定与模型包

1. 导入分层 PSD，保存 `.cmo3`。按形变需要调整 ArtMesh：眼睑与嘴边缘要有足够可控顶点；自动网格只是起点。
2. 先打通一个嘴开合通道：确认当前选中的 ArtMesh、绘制顺序、所属参数与 keyform，操作后观察实际嘴形变化；保存并重开，检查闭口 → 中间值 → 张口 → 闭口恢复。通过后再扩展左右眼与头身 Deformer、组合表情及头发物理。关键帧标记或参数值变化不证明几何形变；只切换两张嘴图的透明度也须检查中间值重影，不能作为平滑口型已完成的证据。限定可用转头范围，超出绘制能力时补画。
3. 读取模型实际参数 ID、范围和默认值并存入项目映射。以下是常见标准名，不是已存在或已绑定的证明：

   | 作用 | 常见参数 |
   | --- | --- |
   | 嘴开合 / 嘴形 | `ParamMouthOpenY` / `ParamMouthForm` |
   | 左右眨眼 | `ParamEyeLOpen` / `ParamEyeROpen` |
   | 视线 | `ParamEyeBallX` / `ParamEyeBallY` |
   | 头部朝向 | `ParamAngleX` / `ParamAngleY` / `ParamAngleZ` |
   | 身体与呼吸 | `ParamBodyAngleX` / `ParamBreath` |

4. 单独拖动每个通道，确认形变有效；再组合测试张嘴+微笑、眨眼+转头。设置实际使用的 EyeBlink/LipSync 分组。自定义驱动可用独立参数映射，记录它与分组的关系。
5. 编辑器导出 `.moc3`、`.model3.json` 和纹理；按需包含物理、表情、动作及声音引用。保留 `.cmo3`、PSD，使用 Editor 时间线时保留 `.can3`。源码与运行包分别归档。

运行包先做静态检查（Python 标准库，无安装依赖）：

```bash
python3 <skill-dir>/scripts/check_live2d.py /path/to/avatar.model3.json
# 使用 SDK 标准分组驱动口型和眨眼时，额外检查分组声明：
python3 <skill-dir>/scripts/check_live2d.py /path/to/avatar.model3.json --require-groups
```

脚本检查 Version、已知文件引用、文件存在/非空、MOC3/PNG 文件头及分组声明。退出码 0 表示这些静态项通过，1 表示检查失败；**不会证明 MOC3 内容有效、参数已绑定、SDK 可加载或口型正确**。再使用官方 MOC3 一致性检查工具及目标 Viewer/SDK 实际加载，核对版本兼容、纹理和形变。SDK/Core 依赖按官方许可获取，不随本 Skill 夹带。

### GUI 操作失效时

在 macOS 上用已授权的 CGEvent 操作、或从 Cubism Viewer 录制带声样片时，读取 [原生操作与录制对齐](cubism-native.md)。其中保留了已实测可用的方法及适用边界；授权沿用当前任务，不因续接而重复索取。

- 每次网格操作先定位当前对象、参数值和编辑模式，再执行一项动作并回看结果。选中框变化或自动化返回成功不等于顶点已移动；实际形变和保存后回读才是进度证据。
- 同一动作失败后先刷新可见状态，核对坐标尺度、前台窗口、遮挡对话框及当前选择；只在找到可验证的差异后做一次修正尝试。仍无效果则保留工程与故障定位，改用已授权且实际支持该操作的路径，或报告具体缺口；停止无新证据的反复点击、拖动与重启。
- 进程重启或自动化会话重置后，重新获取应用、窗口与控件。不同工具的截图像素和桌面逻辑坐标不能直接混用；辅助功能快照与可见画面冲突时先校准状态，不沿用旧控件索引操作。
- 导入成功即保存未绑定检查点；每个已验证通道另存候选。读取自动备份时记录其时间与覆盖范围，备份之前未保存的操作仍算未完成。保持可恢复工程，避免为继续试操作覆盖最后有效状态。

一次 macOS / Cubism 5.3.05 的制作中，辅助功能日志出现 `NoSuchMethodError: getAccessibleColumnAtIndex/getAccessibleRowAtIndex`，部分坐标点击有效、网格拖动未得到预期形变，并曾在操作期间崩溃。这些是该环境的诊断线索，不证明所有 Cubism 自动化不可用，也未证明异常与崩溃的因果关系。换用 AppleScript、坐标操作或重启，均需重新验证目标动作。

## 4. 配音驱动

沿用最终干声及时间戳；Live2D 参数与 VRM 五元音不是同一契约。现有 `check_timeline.py` 是 VRM 五元音时间线检查器，不把其通过作为 Live2D 参数检查通过。

- **Editor 路线：** 创建动画场景并放入最终音频；使用当前版本/模式可用的 Lip-sync 或 Motion-sync，映射到已制作的嘴形后烘焙动作。音量驱动标为 `amplitude_only`；Motion-sync 的音素/viseme 识别结果仍要按语言和台词校对。音频移动、剪切或改速后重建对应曲线。
- **SDK 路线：** 明确每个参数由谁写入。先计算基础姿势，再合并已确认的口型、眨眼、表情和物理，按所用 SDK 的官方更新顺序执行；避免多个模块在同一帧覆写嘴或眼。按实际参数范围限制值。
- 使用音量只控制张嘴力度与静音闭嘴；有音素时再映射嘴形。闭口音与句间停顿要保留，不让平滑插值持续张嘴。情绪与头身动作沿用 [表演规则](performance.md)，不是全程等幅摆动。
- 离线使用固定帧率、统一音频原点与确定性时间推进；物理按固定步长预滚或烘焙。顺序播放与抽帧对比，检查随机 seek 是否遗漏物理状态。

## 5. 带声短样与合成

先交一个完整意义的短段，包含正常说话、停顿闭口、眨眼和一次有语义的头部动作。正常速度看听同步，再逐帧检查张嘴边缘、眼睑闭合、头发裂缝和轮廓；没有声音的模型预览不算口播。

Editor 视频导出的分辨率、音轨标记及 alpha 支持按当前模式核对。预览 MP4 和透明母版分开；需要重新封装已授权原始干声时保持同一时间原点。透明边缘验收沿用 [交付规则](delivery.md)。用户短样认可后再批量接入整片。

分别报告素材分层、绑定有效、模型包静态检查、运行时加载、听看同步和用户认可。Skill 流程与脚本测试通过不能代替角色制作实测。

## 官方依据

- [素材拆分](https://docs.live2d.com/en/cubism-editor-manual/divide-the-material/) · [PSD 注意事项](https://docs.live2d.com/en/cubism-editor-manual/precautions-for-psd-data/)
- [文件类型](https://docs.live2d.com/en/cubism-editor-manual/file-type-and-extension/) · [标准参数](https://docs.live2d.com/en/cubism-editor-manual/standard-parameter-list/)
- [音频生成 Lip-sync](https://docs.live2d.com/en/cubism-editor-manual/generating-scene-from-audio-file/) · [Motion-sync](https://docs.live2d.com/en/cubism-editor-manual/motion-sync/)
- [External API](https://docs.live2d.com/en/cubism-editor-manual/external-application-integration-api-list/) · [FREE/PRO 功能](https://www.live2d.com/en/cubism/comparison/) · [视频导出](https://docs.live2d.com/en/cubism-editor-manual/exporting-images/)
- [官方 Web 示例模型清单](https://github.com/Live2D/CubismWebSamples/blob/develop/Samples/Resources/Haru/Haru.model3.json) · [MOC3 一致性检查](https://www.live2d.com/en/cubism/download/moc3/)
