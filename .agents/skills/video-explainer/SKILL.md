---
name: video-explainer
description: 当用户说「做视频讲解」「生成视频」「做成微课」时触发，在对应知识点目录的 video/ 子目录下使用 HyperFrames 与本机 edge_tts 制作详尽、直观、善用生活比喻、带试听闸门、轻音效、进度条章节与结尾面试问答的中文讲解视频。
---

# 微课视频制作流程（video-explainer）

严格按以下 7 步制作，全程遵守 `AGENTS.md` 中的技术规范（左花括号 `{` 单独占行、仅使用 SPL 标准库）、教学深度与直观性要求，以及 HyperFrames 渲染契约：

## 1. 确定知识点目录并编写分镜口播稿（`narration.json`）
1. 读取 `tracker/progress.md`，定位要讲解的知识点目录（`<阶段目录>/<NN-topic>/`，若暂无则按板块编号先建好目录）。
2. 在该知识点目录下初始化 `video/` 工程骨架（注意必须传 `--cli-version 0.10.18`）：
   ```powershell
   $hf = "C:\Users\s's's\.gemini\config\skills\hyperframes\scripts\plugin-cli.mjs"
   node $hf --cli-version 0.10.18 init "D:\embedded-learning\<阶段目录>\<NN-topic>\video" --skip-skills --skill=hyperframes
   ```
3. 在 `<阶段目录>/<NN-topic>/video/narration.json` 编写 **6~7 幕**详细教学分镜口播稿（不赶时间，以讲透为目标，每句 12~24 字方便单行字幕排版），必须覆盖标准 6 段式教学结构：
   - **第 1 段 · 工程痛点 / 疑问引入**：从真实工程报错、烧板子现象或 51 与 STM32 的反差入手；
   - **第 2 段 · 生活比喻直观建模**：用贴切的生活比喻（如水阀、圆形传送带、接电话）帮学习者先建立直觉画面，再用 SVG 画出比喻场景动画；
   - **第 3 段 · 比喻 → 硬件/底层精确映射**：把比喻的每个部件逐一映射回真实的电压、电流、寄存器位或内存地址，拆解完整因果链，并点明比喻的适用边界；
   - **第 4 段 · SPL 标准库代码逐行联动**：结合代码说明每个 API、自定义符号与左花括号规范，同步高亮代码并联动显示寄存器变化；
   - **第 5 段 · 常见踩坑反例 + 实战选型口诀**：明确演示错用会导致什么后果（如悬空高阻态、中断丢事件、忘记开时钟），再给出干脆的实战口诀；
   - **第 6 段 · 15 秒面试 / 排错快问快答**：出一道贴合本节知识点的高频面试题或排错题，画面显示 **3 秒倒计时思考进度条**，倒计时结束后高亮揭晓答案与底层因果。

## 2. 生成配音、本地音效与精确时间轴（含强制试听闸门）
1. 运行音频时间轴脚本：
   ```powershell
   python D:\embedded-learning\scripts\make-video-audio.py "D:\embedded-learning\<阶段目录>\<NN-topic>\video"
   ```
   该脚本会自动完成：
   - 从 `C:\Windows\Fonts\` 复制 `Deng.ttf` / `Dengb.ttf` 到 `assets/fonts/`；
   - 若上一级知识点目录存在 `images/`，自动将其中的配图同步至 `video/assets/images/` 并记入 `timeline-meta.json`（编写场景时可用 `<img src="assets/images/..." />` 无字底图，并直接复用同套归一化坐标 JSON 叠加 GSAP 渐显的 SVG 引导线、编号圆点与中文标签，严禁引用未同步的路径）；
   - 用本地 `ffmpeg` 合成 3 个轻柔无版权提示音到 `assets/sfx/`（`whoosh.mp3` 切幕、`pop.mp3` 要点/口诀弹出、`alert.mp3` 踩坑警示）；
   - 调用 `edge_tts`（默认 `zh-CN-YunxiNeural`、`+20%` 即 1.2 倍速，先走 `127.0.0.1:1088` 代理失败再回退直连），并自动套用内置嵌入式术语读音字典逐句配音与拼接每幕 `assets/audio/scene-0X.mp3`；
   - 拼接整片试听音频 `preview-voice.mp3`，输出 `timeline-meta.json`、`subtitles.srt` 与「术语读音替换清单」。
2. **强制试听确认闸门（严禁跳过直接渲 MP4）**：
   - 运行 `Start-Process "<video目录>\preview-voice.mp3"` 弹出试听播放器；
   - 在聊天中列出脚本输出的「术语读音替换清单」，请用户试听确认所有专业缩写读音（以及是否需要补充新词到 `TTS_PRONUNCIATION_MAP`）；
   - **等用户回复确认后，再继续后面的 HyperFrames 编写与渲染！**

## 3. 编写 HyperFrames 场景、轻音效轨与字幕
严格对照 `timeline-meta.json` 与 HyperFrames 契约编写文件：
1. **`index.html`（1920×1080, 30fps）**：
   - 保留 `init` 生成的 GSAP 与 HyperFrames runtime 脚本引用；
   - `data-duration` 设为 `timeline-meta.json` 的 `total_duration`；
   - 轨道布局：
     - `data-track-index="1" data-track-kind="graphics"`：挂载各幕 scene host；
     - `data-track-index="2" data-track-kind="captions"`：挂载 `captions` host；
     - `data-track-index="3"`：挂载各幕人声 `<audio id="audio-scene-0X" class="clip" src="assets/audio/scene-0X.mp3" ...>`（每个 `<audio>` 必须有 `id`）；
     - `data-track-index="4"`：按需点缀轻音效（切幕 `assets/sfx/whoosh.mp3`、要点/揭晓 `pop.mp3`、踩坑警示 `alert.mp3`，`data-volume="0.28"`，绝不加吵闹 BGM）。
2. **`compositions/scene-0X.html`**：
   - 所有 style/markup/script 放在 `<template>` 内；
   - `#root { position: absolute; inset: 0; }`，host id、scene `#root` 的 `data-composition-id`、`window.__timelines[id]` 三者完全一致；
   - 减少干巴巴的纯文字列表卡片，优先用动态示意图、水流/电流路径、比喻对照图、状态高亮、3 秒倒计时进度条与寄存器变化展示原理；
   - 仅使用 `tl.fromTo(...)`（同一元素多次动画时除最早一次外加 `immediateRender: false`），禁止用 `tl.from(...)`；禁止 tween `.clip` 的 `display`/`visibility`/`autoAlpha`；元素留白在 80%~90% 安全区内；
   - 配色采用浅暖橙米色系（`#FFFDF9` / `#FEFAF4` / `#FBEFE2` / `#EADFD0`），文字与边框保证高对比度；C 代码左花括号 `{` 单独占行且仅用 SPL，且代码框内的 C 注释用 `//` 而非 `/* ... */`（避免触发 `visible_markup_comment` 报错）。
3. **`compositions/captions.html`**：
   - 使用 `timeline-meta.json` 中的精确句时间戳渲染单行底部居中字幕（距底边 72~90px、深暖底衬 `#2D231A` 配白字）；
   - 每条字幕在 `end - 0.12` 淡出，并在 `end` 用 `tl.set(el, { opacity: 0, visibility: "hidden" }, end)` 强制关闭，确保不重叠不残留。

## 4. 校验与修复
在 `video/` 目录内运行：
```powershell
node $hf --cli-version 0.10.18 check --json
```
- 必须确保 `0 error`，且样本数正常（不能是 0 samples）；修复任何布局溢出、元素遮挡或对比度不足警告。

## 5. 抽帧目视检查
按照 `timeline-meta.json` 中每幕的关键时刻截取帧：
```powershell
node $hf --cli-version 0.10.18 snapshot --at "t1,t2,t3,..."
```
用 `read_file` 查看 `.hyperframes/artifacts/snapshots/` 下的 PNG 图片，检查中文字体渲染、电路连线、代码换行与字幕位置是否正常，有问题立即修正重检。

## 6. 渲染导出、写入章节书签与验证
1. 运行渲染：
   ```powershell
   node $hf --cli-version 0.10.18 render --quality looks -o out.mp4
   ```
2. 运行无损章节注入脚本，将分幕标题写进 MP4 进度条书签：
   ```powershell
   python D:\embedded-learning\scripts\add-mp4-chapters.py "D:\embedded-learning\<阶段目录>\<NN-topic>\video"
   ```
3. 用 `ffprobe` 核查分辨率（1920×1080）、音频流、总时长及章节数一致。

## 7. 更新导航与播放交付
- 更新该知识点 `README.md` 与所属板块 `README.md` 索引表，并调用 `Start-Process "<video目录>\out.mp4"` 为用户打开播放。
