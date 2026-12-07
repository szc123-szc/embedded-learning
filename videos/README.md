# 微课讲解视频索引（HyperFrames + edge_tts）

> 仓库中保留视频工程源码、分镜脚本 `narration.json` 与时间轴元数据 `timeline-meta.json`；渲染出的 `.mp4`、`.mp3`、`.srt` 与临时字体默认留在本地，不占用 Git 仓库体积。

## 视频清单

| 编号 | 目录 | 主题 | 时长 | 重新渲染命令 |
|---|---|---|---|---|
| 01 | [01-gpio-pushpull-opendrain](01-gpio-pushpull-opendrain/) | GPIO 推挽输出 vs 开漏输出（水箱水阀比喻 + 拉/灌电流 + BSRR + 踩坑） | 221.6s (3m41s) | 见下方步骤 |

## 任意视频本地重新生成 / 渲染方法

```powershell
# 1. 生成中文配音与 timeline-meta.json
python D:\embedded-learning\scripts\make-video-audio.py D:\embedded-learning\videos\01-gpio-pushpull-opendrain

# 2. 校验并渲染 MP4
cd D:\embedded-learning\videos\01-gpio-pushpull-opendrain
$hf = "C:\Users\s's's\.gemini\config\skills\hyperframes\scripts\plugin-cli.mjs"
node $hf --cli-version 0.10.18 check --json
node $hf --cli-version 0.10.18 render --quality looks -o out.mp4
```
