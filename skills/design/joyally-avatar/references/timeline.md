# 本地 VRM 口型源时间线

本契约用于本地五元音驱动的预检，不要求其他服务或 2D 工程改变自身格式。时间单位为秒，零点对应最终 WAV 第一采样；`duration` 为人物片段时长，片段可以包含尾部留白，不能截断音频。

```json
{
  "duration": 2.5,
  "fps": 30,
  "audio_sha256": "填写实际最终 WAV 的 64 位 SHA-256",
  "alignment": {"method": "manual"},
  "mouth": [
    {"start": 0.3, "end": 0.5, "shape": "aa"},
    {"start": 0.5, "end": 0.7, "shape": "rest"},
    {"start": 0.7, "end": 1.0, "shape": "ih"}
  ],
  "silences": [{"start": 1.5, "end": 2.0}]
}
```

`alignment.method` 只取 `phoneme_aligned`、`manual` 或 `amplitude_only`，按实际来源填写。脚本报告幅度预演警告；它无法证明“manual”或“phoneme_aligned”标签真实，也不会自动批准同步质量。

`mouth` 为排序且不重叠的源音段，shape 取 `aa/ih/ou/ee/oh/rest`。未列区间默认休止；驱动器生成的共发音曲线可适量交叠，但在明确静音处闭合。`silences` 为实际核对的无声区间，可以为空，脚本不代替静音检测。

运行：

```sh
python3 scripts/check_timeline.py timeline.json --audio voice.wav
```

仅使用 Python 标准库，读取本地 PCM WAV，不联网。校验文件指纹、实际音频时长、帧率、有效数值、越界/重叠和“静音时张嘴”的源 cue 冲突；输出 JSON。退出码 0 表示这些结构检查通过，1 为检查发现问题，2 为输入不能读取。它不识别语音、不生成动作、不校验模型形变，也不能核对缺失的音段。
