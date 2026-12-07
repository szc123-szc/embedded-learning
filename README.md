# embedded-learning

> 一年嵌入式学习与工程归档仓库（STM32F103C8T6 标准库 → FreeRTOS → 综合项目 → Linux 入门）。

## 目录导航

| 目录 / 文件 | 用途 |
|---|---|
| [AGENTS.md](AGENTS.md) | Antigravity 导师模式常驻规则与代码规范 |
| [tracker/](tracker/roadmap.md) | 学习路线图（`roadmap.md`）、当前进度（`progress.md`）、错题本（`mistakes.md`） |
| [animations/](animations/README.md) | 重难点离线交互式 HTML 动画讲解（双击即可浏览器打开） |
| [videos/](videos/README.md) | 中文语音 + 同步字幕微课讲解视频源码与索引（HyperFrames + edge_tts） |
| [scripts/build.ps1](scripts/build.ps1) | Keil MDK 命令行编译脚本，提取 Error / Warning 摘要 |
| [scripts/make-video-audio.py](scripts/make-video-audio.py) | 基于 `edge_tts` 的配音、字幕与精准时间轴生成脚本 |
| [archive/](archive/) | 历史 Keil / Proteus 工程归档（只读参考） |
| `week01/` ~ `week02/` | 前期 C 语言指针、位运算、状态机与多文件工程练习 |
| `week03/` 及后续 | STM32 标准库每周练习任务与工程代码 |

## 日常使用方式

1. 将本仓库目录 `D:\embedded-learning` 设为 Antigravity 工作区。
2. 常用口令触发对应技能：
   - **「开始今天的课」**：自动读取进度，讲解原理与寄存器，必要时生成交互动画并布置工程任务。
   - **「做视频讲解」**：用 HyperFrames + `edge_tts` 把当前或指定知识点做成 45~90 秒中文配音微课视频。
   - **「批改」**：调用 `scripts/build.ps1` 编译并逐行审查代码，错题记入 `tracker/mistakes.md`。
   - **「复习」**：按错题本与本周重点出题（先作答、后批改）。
   - **「周总结」**：核对阶段验收标准、更新进度并推送 GitHub。
