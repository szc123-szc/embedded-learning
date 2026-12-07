---
name: weekly-summary
description: 当用户说「周总结」「本周结束」「提交本周进度」时触发，汇总本周推进的知识点包完成情况，对照阶段验收标准评估是否达标，更新进度文件并执行 git 提交与推送。
---

# 周总结与 Git 归档（weekly-summary）

严格按以下步骤执行：

## 1. 核对本周产出
1. 读取 `tracker/progress.md`、`tracker/roadmap.md` 和 `tracker/mistakes.md`。
2. 扫描近期推进的知识点目录（`<阶段目录>/<NN-topic>/`）下的 `README.md` 与 `code/`，检查是否还有未通过编译或未完成验收的项。

## 2. 评估与复盘
- 输出本周学习简报：
  - 本周掌握的知识点包与完成的小工程；
  - 错题本中新增与已消灭的条数；
  - 对照 `tracker/roadmap.md` 当前阶段验收标准，判断是否满足进阶条件；如进度有加速或延迟（例如寒假时间变化），与用户确认后调整后续排期（**不降低验收标准**）。

## 3. 更新进度与开启下一批知识点
1. 更新 `tracker/progress.md`：记录本周日期段总结、更新各知识点状态，明确下一周要开始的知识点目录。
2. 同步更新对应板块 `README.md` 中的状态列与 `tracker/roadmap.md` 标记。

## 4. Git 提交与推送
1. 运行 `git status` 确认没有误包含 Keil 生成物（`Objects/`、`Listings/`、`build.log`、`*.uvguix.*`）或本地视频/音频/字体文件（`*.mp4`、`*.mp3`、`**/video/.hyperframes/`、`**/video/assets/fonts/*.ttf`）。
2. 执行提交与推送（本机 Git 全局代理已设为 `127.0.0.1:1088`）：
   ```powershell
   git add -A
   git commit -m "progress: weekly summary YYYY-MM-DD"
   git push origin main
   ```
3. 将 `git log -n 2 --oneline` 与推送结果反馈给用户。
