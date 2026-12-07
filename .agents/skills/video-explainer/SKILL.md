---
name: video-explainer
description: 当用户说「做视频讲解」「生成视频」「做成微课」时触发，使用 HyperFrames 与本机 edge_tts 为指定嵌入式知识点制作 45~90 秒中文配音与同步字幕微课视频。
---

# 微课视频制作流程（video-explainer）

严格按以下 6 步制作，全程遵守 `AGENTS.md` 中的技术规范（左花括号 `{` 单独占行、仅使用 SPL 标准库）与 HyperFrames 渲染契约：

## 1. 确定主题与编写分镜口播稿（`narration.json`）
1. 读取 `tracker/progress.md`（若用户未指定主题，则取当前正在学的重难点）。
2. 查看 `videos/` 目录下现有 `NN-主题` 最大编号，加 1 创建新目录 `videos/NN-主题/`。
3. 使用 HyperFrames 初始化工程骨架（注意必须传 `--cli-version 0.10.18`）：
   ```powershell
   $hf = "C:\Users\s's's\.gemini\config\skills\hyperframes\scripts\plugin-cli.mjs"
   node $hf --cli-version 0.10.18 init "D:\embedded-learning\videos\NN-主题" --skip-skills --skill=hyperframes
   ```
4. 在 `videos/NN-主题/narration.json` 编写 4~5 幕结构化分镜口播稿：
   - 第 1 幕：抛出工程痛点或现象；
   - 中间 2~3 幕：用电路、波形、寄存器或内存图逐步推演原理（每句 12~22 字，适合单行字幕）；
   - 最后 1 幕：一句话实战选型 / 避坑总结。

## 2. 生成中文配音、精确时间轴与字体
- 运行音频时间轴脚本：
  ```powershell
  python D:\embedded-learning\scripts\make-video-audio.py D:\embedded-learning\videos\NN-主题
  ```
- 该脚本会自动完成：
  1. 从 `C:\Windows\Fonts\` 复制 `Deng.ttf` / `Dengb.ttf` 到 `assets/fonts/`；
  2. 调用 `edge_tts`（默认 `zh-CN-YunxiNeural`、`+5%` 语速，先走 `127.0.0.1:1088` 代理失败再回退直连）逐句配音并拼接每幕的 `assets/audio/scene-0X.mp3`；
  3. 用 `ffprobe` 计算精确时长，输出 `timeline-meta.json`（含每幕 `start`/`duration`/`mid` 与每句字幕 `start`/`end`）以及 `subtitles.srt`。

## 3. 编写 HyperFrames 场景与字幕
严格对照 `timeline-meta.json` 与 HyperFrames 契约编写文件：
1. **`index.html`（1920×1080, 30fps）**：
   - 保留 `init` 生成的 GSAP 与 HyperFrames runtime 脚本引用；
   - `data-duration` 设为 `timeline-meta.json` 的 `total_duration`；
   - 挂载各幕 scene host（`data-track-index="1" data-track-kind="graphics"`）、字幕 host（`data-track-index="2" data-track-kind="captions"`）与带 `id` 的 `<audio class="clip" ... data-track-index="3">`（无 `id` 会被混音忽略）。
2. **`compositions/scene-0X.html`**：
   - 所有 style/markup/script 放在 `<template>` 内；
   - `#root { position: absolute; inset: 0; }`，host id、scene `#root` 的 `data-composition-id`、`window.__timelines[id]` 三者完全一致；
   - 仅使用 `tl.fromTo(...)`，禁止用 `tl.from(...)`；禁止 tween `.clip` 的 `display`/`visibility`/`autoAlpha`；元素留白在 80%~90% 安全区内；
   - 配色采用浅暖橙米色系（`#FFFDF9` / `#FEFAF4` / `#FBEFE2` / `#EADFD0`），文字与边框保证高对比度；C 代码左花括号 `{` 单独占行且仅用 SPL。
3. **`compositions/captions.html`**：
   - 使用 `timeline-meta.json` 中的精确句时间戳渲染单行底部居中字幕（距底边 90px、深暖底衬 `#2D231A` 配白字）；
   - 每条字幕在 `end - 0.12` 淡出，并在 `end` 用 `tl.set(el, { opacity: 0, visibility: "hidden" }, end)` 强制关闭，确保不重叠不残留。

## 4. 校验与修复
在视频目录内运行：
```powershell
node $hf --cli-version 0.10.18 check --json
```
- 必须确保 `0 error`，且样本数正常（不能是 0 samples）；修复任何布局溢出、元素遮挡或对比度不足警告。

## 5. 抽帧目视检查
按照 `timeline-meta.json` 中每幕的 `mid` 秒数截取关键帧：
```powershell
node $hf --cli-version 0.10.18 snapshot --at t1,t2,t3,t4
```
用 `read_file` 查看 `.hyperframes/artifacts/snapshots/` 下的 PNG 图片，检查中文字体渲染、电路连线、代码换行与字幕位置是否正常，有问题立即修正重检。

## 6. 渲染导出、验证并播放
1. 运行渲染：
   ```powershell
   node $hf --cli-version 0.10.18 render --quality looks -o out.mp4
   ```
2. 用 `ffprobe` 核查分辨率（1920×1080）、音频流是否存在及总时长一致。
3. 更新 `videos/README.md` 索引表，并调用 `Start-Process "<视频目录>\out.mp4"` 为用户打开播放。
