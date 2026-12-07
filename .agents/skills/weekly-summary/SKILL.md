---
name: weekly-summary
description: 当用户说「周总结」「本周结束」「提交本周进度」时触发，汇总本周完成情况，对照阶段验收标准评估是否达标，更新进度文件并执行 git 提交与推送。
---

# 周总结与 Git 归档（weekly-summary）

严格按以下步骤执行：

## 1. 核对本周产出
1. 读取 `tracker/progress.md`、`tracker/roadmap.md` 和 `tracker/mistakes.md`。
2. 扫描当前 `weekNN/` 目录下的代码、仿真文件与 `任务.md`，检查是否还有未通过编译或未完成验收的项。

## 2. 评估与复盘
- 输出本周学习简报：
  - 本周掌握的知识点与完成的小工程；
  - 错题本中新增与已消灭的条数；
  - 对照 `tracker/roadmap.md` 当前阶段验收标准，判断是否满足进阶条件；如进度有加速或延迟（例如寒假时间变化），与用户确认后调整后续周次排期（**不降低验收标准**）。

## 3. 更新进度与开启下一周
1. 更新 `tracker/progress.md`：记录本周总结、将周次推进到下一编号（最大 `weekNN` 加 1），明确下周第一个学习动作。
2. 如有必要，同步更新 `tracker/roadmap.md` 中的状态标记。

## 4. Git 提交与推送
1. 运行 `git status` 确认没有误包含 Keil 生成物（`Objects/`、`Listings/`、`build.log`、`*.uvguix.*` 等应已被 `.gitignore` 忽略）。
2. 执行提交与推送（本机 Git 全局代理已设为 `127.0.0.1:1088`）：
   ```powershell
   git add -A
   git commit -m "weekNN: <本周核心主题简述>"
   git push origin main
   ```
3. 将 `git log -n 2 --oneline` 与推送结果反馈给用户。
