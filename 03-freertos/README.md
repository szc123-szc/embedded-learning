# 03 · FreeRTOS 实时操作系统与 GCC/CMake 工具链

> 对应路线：**阶段 3（预计 2027-06 ~ 2027-07）**。

## 规划主题（按知识点建子目录）
- `01-gcc-cmake-openocd/`：脱离 Keil 迁移至 `arm-none-eabi-gcc` + CMake + OpenOCD，读懂启动文件与 `.ld` 链接脚本
- `02-freertos-task-scheduler/`：任务创建、调度器与 PendSV 上下文切换原理
- `03-queue-sem-mutex/`：队列、二值/计数信号量、互斥锁与优先级反转实验
- `04-memory-and-isr/`：FreeRTOS 堆内存方案（`heap_4`）与 `FromISR` 中断安全接口
