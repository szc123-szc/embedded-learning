# 当前学习进度

- **最后更新**：2026-12-07
- **当前阶段**：阶段 0 — 环境与硬件准备（2026-12-07 ~ 12-13）
- **当前仓库周次**：`week03`（注：`week01`、`week02` 为前期 C 语言指针、位运算、状态机、多文件编译归档成果）
- **硬件状态**：F103C8T6 最小系统板 + ST-Link + 免焊套件待采购/到货，当前先用 Proteus + Keil 仿真。
- **视频课程进度**：江协科技 STM32 入门教程学至 GPIO 输出（LED / 蜂鸣器）一带，即将进入按键输入与外部中断。

---

## 已完成里程碑

- [x] `week01` ~ `week02`：完成 C 语言指针、结构体、位运算、多文件工程、`volatile` 与状态机基础练习。
- [x] `2026-12-07`：完成 `embedded-learning` 仓库搭建、导师规则 `AGENTS.md`、4 个学习技能、Keil 命令行编译脚本 `scripts/build.ps1`、旧工程归档与前两个离线交互动画。

---

## 本周待办（week03）

1. 完成硬件采购下单（确认 C8T6 已焊排针 & ST 原装芯片，含 24MHz 逻辑分析仪）。
2. 打开 [01-gpio-pushpull-opendrain.html](../animations/01-gpio-pushpull-opendrain.html) 彻底弄清推挽输出与开漏输出的电流路径和适用场景。
3. 打开 [02-key-debounce-timer-scan.html](../animations/02-key-debounce-timer-scan.html) 理解为什么工程上用「1ms 定时器扫描 + 计数器/状态机」取代 `delay` 死等消抖。
4. 按 [week03/任务.md](../week03/任务.md) 完成 GPIO 复习与按键输入（非阻塞状态机消抖）编码与仿真，写完后回复「批改」。
