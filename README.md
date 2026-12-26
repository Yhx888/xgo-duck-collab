# XGO-Duck 双人复刻指南

普通脚 · 音视频版 · V5 / V6 结构

这是一份独立整理的复刻记录。两个人可以分别记录进度，按同一套步号核对差异。机械装配和插拔线束时，关机并断开电池、充电器和 USB。动手前先读[安全与上电检查](SAFETY.md)。

**[双人任务看板](BOARD.md) · [下载稳定版](https://github.com/Yhx888/xgo-duck-collab/archive/refs/heads/main.zip) · [下载发起人工作版](https://github.com/Yhx888/xgo-duck-collab/archive/refs/heads/work/owner.zip)**

## 基础装机

先看[已经完成的共用工作](BOARD.md)，再按自己手里的物料进入对应阶段。暂时没有板子，可以先核对打印件和下载资料。只有主板时，做到单板初验即可。

| 阶段 | 打开 | 做到哪里停 |
| --- | --- | --- |
| 01 采购与收货 | [单台物料表和分件表](PARTS.md) | 按批次查缺，分清结构、支架和扩展板 |
| 02 备好文件 | [分组下载与离线校验](DOWNLOAD.md) | 只取需要的资料，已校验的文件可以复用 |
| 03 打印与补打 | [A1 参数与补打工程生成器](PRINT.md) | 先试配。已有合格件可直接跳过打印 |
| 04 电脑和主板 | [App Lab、网络、只读初验、安装](SOFTWARE.md) | 确认实板、同版接法和供电后再进入对应阶段 |
| 05 编号与合装 | [安全检查](SAFETY.md) · [逐只读回单](VALIDATION.md) · [38 步用料与走线](ASSEMBLY.md) | 每台单独编号，断电后对照下方动画合装 |
| 06 实机验收 | [标定、首次站立、音视频及排错](VALIDATION.md) | 各自记录实测，未核项保留空白 |

## 打开交互式 3D 装配手册

解压所选版本的 ZIP，用新版 Chrome 或 Edge 打开 [assembly.html](assembly.html)。也可以在 GitHub 文件页点 **Download raw file** 单独下载。看手册无需安装依赖或启动服务。

每台 182 步。先选 A（V5）或 B（V6），再按实物设置转向支架。搜 `07a` 可以看底座穿线。拖动旋转、滚轮缩放，进度条可停在插头就位前。编号和上电操作须对照官方工具，手册不会连接或驱动机器人。

三维、检查和记录功能可离线使用。打开步骤时，浏览器会向陆吾智能网站请求对应参考图，点击图片可放大。公开版以官方硬件仓 STL 为准，舵机等为简化示意。动画没有经过实体干涉及电气安全验证。

每个人的进度只保存在自己的浏览器。换设备或更新文件前先到设置导出记录。用 [progress.html](progress.html) 在本地生成摘要，核对后只提交 Markdown 表格。

## 进阶开发

只装机可以跳过这一节。[电脑端实验报告](LAB.md)汇总了运动模型检查、强化学习训练与回放环境、两个检查点的对比和模拟故障。先看已知结果，版本变化或做新实验时再用 [ONNX 脚本](check-onnx.py)复测。两项模拟失联风险仍待解决，实机按[安全检查](SAFETY.md)准备支撑和停机方式。

## 查看双方进展

[双人任务看板](BOARD.md)区分共用任务和逐台验收。按[协作流程](CONTRIBUTING.md)提交摘要。下方文件随当前分支显示，工作版可能领先稳定版。

| 参与者 | 本分支的记录 | 工作分支 |
| --- | --- | --- |
| 发起人 | [owner.md](owner.md) | [work/owner](https://github.com/Yhx888/xgo-duck-collab/tree/work/owner) |
| 同学 | [partner.md](partner.md) | [work/partner](https://github.com/Yhx888/xgo-duck-collab/tree/work/partner)（预留） |

**[main](https://github.com/Yhx888/xgo-duck-collab/tree/main) 是稳定版本。** 在[开放的 PR](https://github.com/Yhx888/xgo-duck-collab/pulls)看待合并进度。仓库中的角色与机器版本无关，每个人都可以装 V5 或 V6。

同学第一次参与时，[点这里 Fork](https://github.com/Yhx888/xgo-duck-collab/fork)，在自己的副本从 `main` 创建 `work/partner`，修改 `partner.md` 并向这里的 `main` 发起 PR。未经邀请的参与者无法推送到本仓的同名分支。合并后双方拉取 `main` 或在 Fork 中点 **Sync fork**。

## 资料范围

公开版维护开工资料、装配手册、协作进度、检查工具和实验摘要。所有分支、PR、评论与提交历史均公开。仅分享不含身份和设备标识的摘要。请勿上传完整日志、原始进度文件、板端备份、聊天截图、订单、照片、模型包或安装包。

XGO-Duck by Luwu Dynamics, based on Microduck and microduck_rl by Pollen Robotics. [官方 Wiki](https://wiki.xgorobot.com/xgo/kb/xgo-duck) · [官方硬件仓](https://github.com/LuwuDynamics/xgoduck_hardware) · [官方三维查看器](https://www.xgorobot.com/duck-build/)

[使用许可](LICENSE.md) · 文档 CC BY-NC 4.0 · 结构网格 CC BY-NC-SA 4.0 · 自制工具代码 MIT
