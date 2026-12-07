# embedded-learning

> 一年嵌入式学习与工程实战仓库（**C 语言 → STM32F103 标准库裸机 → FreeRTOS → 综合项目 → Linux 入门**）。  
> 仓库**按学习板块 + 一站式知识点包**组织：打开任意知识点文件夹，里面就齐集了「任务说明 + 交互动画 + 微课视频 + 练习代码」。

---

## 学习板块导航

| 板块目录 | 内容 | 对应路线阶段 |
|---|---|---|
| [01-c-basics/](01-c-basics/README.md) | C 语言核心练习（`week01` 指针结构体、`week02` 位运算/状态机/多文件） | 前期基础 |
| [02-stm32-baremetal/](02-stm32-baremetal/README.md) | STM32F103C8T6 标准库（SPL）裸机各外设与通信协议一站式知识包 | 阶段 0 ~ 2 |
| [03-freertos/](03-freertos/README.md) | `arm-none-eabi-gcc` + CMake 迁移与 FreeRTOS 内核实战 | 阶段 3 |
| [04-projects/](04-projects/README.md) | 裸机环境监测终端 & RTOS + MQTT + IAP Bootloader 综合项目 | 项目 1 ~ 2 |
| [05-linux/](05-linux/README.md) | WSL 下 Linux 应用开发入门与求职面试准备 | 阶段 4 ~ 5 |
| [99-archive/](99-archive/) | 历史 Keil / Proteus 旧工程归档（只读参考） | — |
| [tracker/](tracker/roadmap.md) | 总路线图（`roadmap.md`）、当前进度（`progress.md`）、错题本（`mistakes.md`） | 全程追踪 |
| [scripts/](scripts/build.ps1) | Keil 编译（`build.ps1`）、配音与音效（`make-video-audio.py`）、MP4 章节书签（`add-mp4-chapters.py`）、图片引线标注（`annotate-image.py`） | 工具脚本 |

---

## 目前已完成的热门直达

- **GPIO 推挽 vs 开漏一站式包**：[目录](02-stm32-baremetal/01-gpio-pushpull-opendrain/README.md) · [交互动画](02-stm32-baremetal/01-gpio-pushpull-opendrain/animation.html) · [3分11秒语音微课](02-stm32-baremetal/01-gpio-pushpull-opendrain/video/out.mp4)
- **按键机械抖动 & 1ms 扫描状态机**：[任务说明](02-stm32-baremetal/02-key-debounce-timer-scan/README.md) · [交互动画](02-stm32-baremetal/02-key-debounce-timer-scan/animation.html)

---

## Antigravity 日常使用口令

将 `D:\embedded-learning` 设为 Antigravity 工作区后，直接说口令即可触发对应导师流程：
- **「开始今天的课」**：自动读取 `tracker/progress.md`，讲清底层原理与寄存器，创建或更新当前知识点的动画与任务。
- **「做视频讲解」**：用 HyperFrames + `edge_tts` 为当前或指定知识点制作带生活比喻和中文配音的微课视频。
- **「批改」**：调用 `scripts/build.ps1` 编译并逐行审查你的 `code/` 代码，典型错点自动记入 `tracker/mistakes.md`。
- **「复习」**：按错题本与当前知识点出题（先作答、后批改）。
- **「周总结」**：核对阶段验收标准、更新进度并自动推送 GitHub。
