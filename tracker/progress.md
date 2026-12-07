# 当前学习进度

- **最后更新**：2026-12-07
- **当前阶段**：阶段 0 — 环境与硬件准备（2026-12-07 ~ 12-13，自然周第 1 周）
- **仓库结构**：按学习内容分块的一站式知识包（每周完成情况记录在本文件，不再按周建代码目录）
- **当前知识点**：[02-stm32-baremetal/01-gpio-pushpull-opendrain](../02-stm32-baremetal/01-gpio-pushpull-opendrain/README.md) & [02-key-debounce-timer-scan](../02-stm32-baremetal/02-key-debounce-timer-scan/README.md)
- **硬件状态**：F103C8T6 最小系统板 + ST-Link + 免焊套件待采购/到货，当前先用 Proteus + Keil 仿真。
- **视频课程进度**：江协科技 STM32 入门教程学至 GPIO 输出（LED / 蜂鸣器）一带，即将进入按键输入与外部中断。

---

## 已完成里程碑

- [x] [01-c-basics/](../01-c-basics/README.md)（原 `week01` ~ `week02`）：完成 C 语言指针、结构体、位运算、多文件工程、`volatile` 与状态机基础练习。
- [x] `2026-12-07`：完成仓库按学习内容分块重构、5 个学习技能、`build.ps1` 编译验证、2 个交互动画与第 1 支 3 分 11 秒中文语音讲解微课。

---

## 本周待办（2026-12-07 ~ 12-13）

1. 完成硬件采购下单（确认 C8T6 已焊排针 & ST 原装芯片，含 24MHz 逻辑分析仪）。
2. 看完 GPIO 推挽 vs 开漏微课 [out.mp4](../02-stm32-baremetal/01-gpio-pushpull-opendrain/video/out.mp4) 并体验交互动画 [animation.html](../02-stm32-baremetal/01-gpio-pushpull-opendrain/animation.html)。
3. 体验按键消抖动画 [animation.html](../02-stm32-baremetal/02-key-debounce-timer-scan/animation.html)，按 [README.md](../02-stm32-baremetal/02-key-debounce-timer-scan/README.md) 完成非阻塞状态机编码与 Proteus 仿真，写完后回复「批改」。
