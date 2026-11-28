# 防止 AI 视频“PPT 味”：十项公开 Skill 研究

核对日期：2026-11-29。以下十项均可公开读取 `SKILL.md`；这里只比较其**文字中明确写出的制作方法**，没有安装、运行或盲测这些 Skill，也不把作者自报效果当作实测质量。研究对象是可转化的工作方式，外部代码、素材、模板与正文不复制进 Joyally。

| 公开 Skill | 可借鉴的具体做法 | 对 `joyally-video` 的取舍 |
| --- | --- | --- |
| [ai-motion-director](https://github.com/Pluviobyte/video-production-skills/blob/main/ai-motion-director/SKILL.md) | 先定义能运动的视觉隐喻，再按节拍写主体、状态变化和PPT风险；另有[质检表](https://github.com/Pluviobyte/video-production-skills/blob/main/ai-motion-director/references/anti-ppt-gate.md) | 借鉴“主体变化”提问；不照搬比例门槛及作者本机路径 |
| [video-director](https://github.com/win4r/video-director/blob/main/video-director/SKILL.md) | 区分入场后冻结的幻灯片与无目的漂移的屏保；揭示要有cue和完成点，阅读需要停留 | 用于音画节奏与跨镜连续性检查；不沿用其特定短广告节奏数值 |
| [motion-design](https://github.com/theatlasteam/motion-design-skill/blob/main/SKILL.md) | 让同一个注意力对象贯穿意图、动作和结果 | 强化场景接缝；产品价值路径不硬套战史 |
| [motion-graphic](https://github.com/hculap/skill-motion-graphic/blob/main/SKILL.md) | 以参考、节拍网格和逐帧自评约束代码视频，要求看到自己的输出 | 强化短样与实际帧复看；不更换现有渲染引擎 |
| [motion-designer](https://github.com/gabrielgreco1/skills/blob/main/motion-designer/SKILL.md) | 从被拒稿件形成craft规则，并提供手机尺寸、转场和成片帧复查 | 把具体否决秒点反馈到下一轮，不引入其整套营销视频模板 |
| [claude-video](https://github.com/carrati/skill-claude-video/blob/main/SKILL.md) | 实际参考片量节奏和运动特征；先确认关键画面，再渲染和看帧 | 仅在参考片可读取时量化对照；不采用其模型／宿主／语言要求 |
| [video-by-reference](https://github.com/ishuagrawal/skills/blob/main/skills/video-by-reference/SKILL.md) | 将参考拆为可测的节奏、美术和声音语言，并区分风格原则与具体内容 | 用于相似形式的新作品；尊重原创内容和素材权限 |
| [reference-video-replica-qc](https://github.com/Pluviobyte/video-production-skills/blob/main/reference-video-replica-qc/SKILL.md) | 区分“风格参考”“视觉重建”“逐帧对齐”，按所承诺精度选择证据 | 用户要求对齐参考时先声明比较层级；一般原创视频不必做逐帧复制指标 |
| [directing-cinematic-storyboards](https://github.com/hosnye/directing-cinematic-storyboards/blob/main/.claude/skills/directing-cinematic-storyboards/SKILL.md) | 把镜头的时间变化和静态分镜面板分开；多个视觉状态要有多个姿态 | 素材交接需提供起止姿态和图层，不把整段运动压进一张静图 |
| [dsh-motion](https://github.com/vlln/dsh-motion/blob/main/skills/dsh-motion/SKILL.md) | 一镜一镜做，先看进／中／出帧；重复慢推视作问题；交付前看成片、审幻灯片段 | 加入逐镜复看和重复镜头检查；不照搬其引擎与自动分数 |

## 对现有体系的判断

`joyally-video`原先已经负责总控、分镜、分层和短样，但“PPT味”反馈缺少一条可执行的诊断路由：究竟是大字卡、静态整图、两态淡变、无cue运动、素材质感，还是导出故障。`hyperframes-animation`提供动作配方与运行时约束，无法单独决定历史地图中哪件物体应改变、该变化有什么史料依据。故本次强化总入口的诊断与交接合同，在[运动叙事质检](../skills/design/joyally-video/references/motion-quality-gate.md)中给每类失败一个返回环节，并以真实短样复看关闭反馈。

这些是方法上的交叉启发，不宣称十个 Skill 的实际成片质量已被比较，也不宣称本次文档改动已改善某条视频。下一次视频制作要通过同文短样和目标播放器的观看比较验证。

## 动画制作层补充（2026-11-29）

前一轮落地的是失败诊断和专项交接，尚未把运动设计落实到节拍和姿态。因此在[动画制作与复看](../skills/design/joyally-video/references/animation-direction.md)补入：可追踪主体的状态变化、连续节拍表、进入／中间／完成姿态、资产门槛、框架交接与带音轨复看。这分别吸收了上表中`ai-motion-director`的运动命题与beat、`video-director`的cue／完成点／停顿、`directing-cinematic-storyboards`的镜头与静态姿态区分、`motion-graphic`和`dsh-motion`的实际帧复看。比例、评分、固定秒数和具体引擎并未照搬；本轮仍只验证Skill文本，尚无新成片观看证据。
