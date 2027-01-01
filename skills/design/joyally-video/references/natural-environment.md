# 自然环境镜头与循环动画

适用于花草随风、树影掠过、静机位氛围循环等镜头。先问清交付物。只评估参考时给可见依据和缺口，优化技能时用独立原创小场景验证，委托成片时再按项目画幅、时长与声轨制作。

## 先决定哪些东西需要真的动

- 有原片时按时间码标出固定参照、主运动、受影响物体、静止段、声音来源。只有封面时记录构图、明暗和材质，风向、机位运动、时长和声音均是待验证项。把新设计标明为原创试验，不猜原作工具。
- `joyally-3d` 交可编辑模型和控制点。近景先看轮廓和透光，叶脉、花瓣起伏和磨损留到尺度与构图成立之后。检查枝叶与根部连接、遮挡与落地阴影。可见重复优先改株形、朝向、高低与疏密，再改颜色。外部模型、纹理与录音保留来源、用途许可和依赖。
- `joyally-video` 定镜头和时间。先锁相机看清主体动作，再按需要加相机位移。先让风抵达一侧的高草，再带动远处的花和画外枝叶；不同刚度与高度有不同响应。把受光物暂时固定，确认变化来自遮光物。硬质路面、花器等保留静止参照。不要整图扭动或每帧独立随机。
- 目标是离线光影时直接用 Blender 渲染。要实时交互或网页预演时再走[Three.js 交接](blender-threejs-production.md)。固定时间采样与风向投影可复用，材质、摄像机、投影和形变在目标引擎单独核对。未导入 GLB 就不宣称网页效果一致。

## 可执行的风动画试验

进入本 Skill 根目录。设置 `BLENDER` 为实际可执行文件路径，`OUT` 指向一个不存在的新目录。用独立后台进程运行[示例场景](../scripts/meadow.py)，不要在工作中的场景执行建景脚本。示例在 Blender 5.2.1 验证，采用 Cycles，编码另需含 libx264 的 FFmpeg。

```sh
set -eu
: "${BLENDER:?set Blender executable}" "${OUT:?set new output directory}"
"$BLENDER" --background --factory-startup --python-exit-code 1 \
  --python scripts/meadow.py -- --out "$OUT" --frames 96 --seed 27
"$BLENDER" --background "$OUT/meadow.blend" -a
ffmpeg -nostdin -n -framerate 24 -start_number 1 -i "$OUT/frames/%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -crf 15 -movflags +faststart "$OUT/meadow.mp4"
```

输出是 768×432、24 fps 的无声运动试验和可编辑源。默认 96 帧对应 4 秒。用 `-f 1,25,49,73,96` 替换 `-a` 可先看关键帧，完整编码前须补齐序列。种子控制花丛分布，植株 ID 控制单株形态与响应。示例花瓣和叶片使用简化曲面，风为程序化近似，不包含碰撞求解、真实植物扫描或完整环境声。

### 迁移到自己的模型

只导入 [breeze.py](../scripts/breeze.py)。在源工程副本中先为每株建立从根到梢、父子相连的本地 XYZ 空物体，每段网格和对应叶片挂在该段控制点下，花头挂到最末端。保持局部 Z 向上、Y 为弯曲轴、X 沿风向。保留原有骨骼、约束、动画及导入资产，另建控制层。零风时先确认原姿态正确。

```python
from breeze import bake_breeze  # 将本 Skill 的 scripts 目录加入 sys.path
bake_breeze(controls, x=root_x, seed=plant_id, period=96,
            start=1, strength=0.85, travel=4.0)
```

`x` 是根部沿风向的投影，`travel` 是一个循环内阵风前进的距离，两者单位一致。相隔一个场景单位、`travel=4` 时，同一阵风相差四分之一周期。各株用稳定且不同的种子，保留共同的阵风，再叠加小幅错相。每个控制点绕局部 Y 写旋转关键帧，位置和段长不变。改变参数时从未烘焙的副本重做。远景密集植被先测实例与关键帧开销，必要时用顶点权重和着色器共用风场。

## 从静态花园到局部风动

使用 Blender 5.2.1 和 Joyally Images 单独提供的 `scripts/blender_garden.py`。输入为它生成的原始花园，包含 88 株地栽、12 枝切花和 9 个投影控制点。内置 meadow 练习、任意同名物件和导入的 GLB 不适用。进入本 Skill，设置 `GARDEN_SKILL` 为实际包含该脚本的技能根目录（优先 `joyally-3d`，旧 `joyally-image` 仅限仍内置生成器或已同级安装 3D 的版本），`OUT` 为不存在的绝对目录。以下命令生成可编辑副本和近景检查帧。

```sh
set -eu
: "${BLENDER:?set Blender executable}" "${GARDEN_SKILL:?set garden generator skill path}" "${OUT:?set new output directory}"
"$BLENDER" -b --factory-startup --python-exit-code 1 \
  -P "$GARDEN_SKILL/scripts/blender_garden.py" -- --out "$OUT" --look sunbreak
"$BLENDER" -b "$OUT/garden.blend" --python-exit-code 1 \
  -P scripts/botanical_motion.py -- --from-static --out "$OUT/detail.blend"
"$BLENDER" -b "$OUT/detail.blend" --python-exit-code 1 \
  --python-expr 'import bpy; bpy.context.scene.camera=bpy.data.objects["Portrait"]' \
  -o "$OUT/near/####" -f 1,25,49,73,96,97
```

- [局部运动脚本](../scripts/botanical_motion.py) 用 `--from-static` 添加主风和树影，设为 24 fps、96 帧。若输入已用同一风场烘焙主风，去掉此开关，保留原帧范围。核实阵风沿 +X、每周期前进 4 个场景单位。不要对输出重复烘焙。换相机用 `Street`，每台相机使用独立输出目录，把 `-f` 及帧号换成 `-a` 渲染完整周期。
- 保持花茎动画不变。雏菊与矢车菊花盘按方位弯曲，茎上叶片沿长度弯曲，两路形态键共享阵风包络并错相。检查局部空间的花心和叶基固定、梢端有位移。花苞、钟形花和小花簇随枝整体运动。草丛共享网格，绕根部按世界 Y 轴倾斜。用初始朝向相反的两丛草复核波峰时都向 +X 倒。近景形态键会增加文件和求值开销，不能替代碰撞求解。移植时先核对网格原点与尺度，脚本假设花盘和叶片伸展在本地 XY 面，半径约为 1。
- 默认 `--glow 0.68` 在显示变换前扩散高亮、轻微提冷暗部。已有合成树时用 `--glow 0` 保留原树。固定曝光、种子和帧号，分别检查开关效果。白花纹路消失或树荫泛灰时降低强度。先比较同一镜头的定帧，再看叶尖运动时有无高光闪烁。

### 从固定机位过渡到运镜

需要看清近景材质时，确认建景脚本支持 `--botanical-detail` 再将它加到第一条建景命令。固定的 `Street` 与 `Portrait` 先用来检查花形、叶脉和高光。用相同种子、风、焦距和帧号对比两个版本。动态镜头用于成片，单向推进不作无缝循环。

[运镜脚本](../scripts/garden_camera.py) 从上面的 `detail.blend` 复制两台无约束的原始摄像机。使用生成器的种子 27、米制尺度和 96 帧风动作为起点。原机位保留，检查对照时切回原名。每个机位独立渲染 1–96 帧。

```sh
"$BLENDER" -b "$OUT/detail.blend" --python-exit-code 1 \
  -P scripts/garden_camera.py -- --out "$OUT/shots.blend"
"$BLENDER" -b "$OUT/shots.blend" --python-exit-code 1 \
  -o "$OUT/street-move/####" -f 1,48,96
"$BLENDER" -b "$OUT/shots.blend" --python-exit-code 1 \
  --python-expr 'import bpy; bpy.context.scene.camera=bpy.data.objects["Portrait.Move"]' \
  -o "$OUT/near-move/####" -f 1,48,96
```

- `Street.Move` 沿相机右轴向左移动 0.60 米，前移 0.25 米，略微抬高。看花桶底部、路缘和远处植被的视差。裁切不合适时先改轨迹。
- `Portrait.Move` 前移 1.15 米，向右滑动 0.24 米，略微降低机身。继承原来的镜头和景深设置。焦点随花，取景只参考第一帧花心的位置，避免相机追着花茎摇动。
- 两段使用五次多项式平滑起停。更换种子、时长或镜头后复查最近对焦范围、主花留边和运动速度。若要固定机位循环，仍从原静机位渲染，另验首尾接缝。

### 环境声与切镜

用原创或有权使用的环境录音。先听底噪和孤立瞬态，按素材实测调节增益，不把固定增益套到另一条录音。远处鸟声提供空间感，阵风只轻推连续的风声。两个机位连续时跨切点保留一条声床。以下示例给已拼接的 8 秒无声短样配一条已调好电平、至少 8 秒的环境声。

```sh
ffmpeg -nostdin -n -i silent.mp4 -i air.wav -map 0:v:0 -map 1:a:0 \
  -af 'atrim=duration=8,afade=t=in:d=0.35,afade=t=out:st=7.6:d=0.4' \
  -c:v copy -c:a aac -b:a 256k -movflags +faststart garden.mp4
ffmpeg -i garden.mp4 -vn -af ebur128=peak=true -f null -
```

回听编码后的开头、切点与结尾。淡入淡出只用于有起止的短片。要声画循环，另选稳定底声，跨边界交叠，连播检查鸟鸣间隔和风声是否跳变。

## 观看和返修

1. 定帧看花心、花瓣、枝叶、背景层级和小屏焦点。纯黑阴影先查补光，塑料感先查粗糙度、透光与轮廓。离焦不能掩盖穿插。
2. 乱序取帧并重取同一帧，核对根部位置、梢端轨迹、遮挡和景深。风带来方向一致的变化，邻株不应齐刷刷摆动。静物也动先查父子关系，叶影漂浮先查投影方向。
3. 循环写入起点加周期的校验帧，交付仅含前一个周期。连播两遍，对比末到首和相邻帧的速度、方向及亮度。查压缩后细叶闪烁、降噪涂抹和焦点跳动。首尾同姿不保证接缝顺畅。
4. 原创静音试验只验画面。正式短样沿用约定的环境声、动作声与音乐范围，听循环处有无突变或重复明显的孤立声。无旁白氛围镜头允许留白，按简报决定是否加字幕或音乐。记录文件、参数、已验范围与待修项，再按[成片视听验收](delivery-review.md)复看目标文件。
