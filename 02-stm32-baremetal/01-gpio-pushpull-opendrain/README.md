# 01 · GPIO 推挽输出 vs 开漏输出

> **本节定位**：阶段 0 复习巩固。接续江协科技 LED / 蜂鸣器之后，先把 GPIO 输出级底层电路和寄存器彻底搞懂。

---

## 1. 学习资源（看图 + 看视频 + 动手调）

1. **微课讲解视频（3 分 11 秒中文配音 + 字幕）**：[video/out.mp4](video/out.mp4)
   - 用「高压水箱 + 粗水阀 vs 细补水管」比喻讲透：推挽直连为何爆短路、开漏悬空高阻态、`4.7kΩ` 算出 `0.7mA` 安全线与、`FT` 脚 `5V` 兼容，以及 `GPIOA->CRL` / `GPIOA->BSRR` 寄存器。
   - 若本机没有渲染出的 MP4，可在 `video/` 目录按 `scripts/make-video-audio.py` 与 HyperFrames 重新生成（分镜见 [narration.json](video/narration.json)）。
2. **离线交互式动画（双击浏览器打开自己调参数）**：[animation.html](animation.html)
   - 切换 `GPIO_Mode_Out_PP` / `GPIO_Mode_Out_OD`、`ODR = 0 / 1`、是否接外部上拉电阻，亲自验证高阻态和电流流向。

---

## 2. 直观配图（生活比喻 + 实物连线，带精准引线标注）

| 水箱与水阀比喻（左：推挽，右：开漏 + 细补水管） | STM32F103C8T6 最小系统板 + LED / OLED 接线示意 |
|---|---|
| ![水箱水阀比喻标注版](images/water-valve-analogy-labeled.jpg) | ![C8T6外设接线标注版](images/stm32-gpio-modules-labeled.jpg) |
| 对照图上编号：① 高压水箱 = `3.3V VDD`；② 粗进水阀 = `P-MOS`；④ 粗排水阀 = `N-MOS`；⑤ 开漏永久拆除顶阀；⑥ 细补水管 = 外部 `4.7kΩ` 上拉电阻。 | 打开 [animation.html](animation.html) 可在底部**直接点击图上的 ①②③ 圆点**，交互高亮查看每个部位的寄存器与模式选型细节。 |

---

## 3. 本节动手自查清单（模板工程可复制 `99-archive/stm32project/3-5蜂鸣器` 到 `code/`）

- [ ] 能不看提示解释清楚：为什么 `GPIO_Mode_Out_OD` 写 `1` 且不接上拉电阻时点不亮共阴极 LED？
- [ ] 能说出 `GPIO_SetBits` / `GPIO_ResetBits` 操作的寄存器是 `BSRR` 而不是 `ODR`，以及为什么更安全。
- [ ] 在 `code/` 中用标准库（SPL）写出配置 `PA0` 推挽输出翻转 LED 的代码，并通过 `scripts/build.ps1` 编译做到 `0 Error(s), 0 Warning(s)`。
- [ ] 代码符合规范：**所有左花括号 `{` 单独占一行**，自定义符号有明确注释。
