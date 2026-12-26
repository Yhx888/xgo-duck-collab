# XGO-Duck 双人装配手册

普通脚 · 音视频版 · V5 / V6 结构

这是一份独立整理的复刻记录。两个人可以分别记录进度，按同一套步号核对差异。机械装配和插拔线束时，关机并断开电池、充电器和 USB。动手前先读[安全与上电检查](SAFETY.md)。

## 打开交互式 3D 装配手册

**[下载整套资料 ZIP](https://github.com/Yhx888/xgo-duck-collab/archive/refs/heads/main.zip)**，解压后用新版 Chrome 或 Edge 打开 [assembly.html](assembly.html)。也可以在 GitHub 文件页点 **Download raw file** 单独下载。无需安装依赖或启动服务。

每台 182 步。先选 A（V5）或 B（V6），再按实物设置转向支架。搜 `07a` 可以看底座穿线。拖动旋转、滚轮缩放，进度条可停在插头就位前。编号和上电操作须对照官方工具，手册不会连接或驱动机器人。

三维、检查和记录功能可离线使用。打开步骤时，浏览器会向陆吾智能网站请求对应参考图，点击图片可放大。公开版以官方硬件仓 STL 为准，舵机等为简化示意。动画没有经过实体干涉及电气安全验证。

每个人的进度只保存在自己的浏览器。换设备或更新文件前先到设置导出记录。用 [progress.html](progress.html) 在本地生成摘要，核对后只提交 Markdown 表格。

## 从哪里开始

| 你要做的事 | 打开 |
| --- | --- |
| 按手中的结构和板卡选件 | [分件与备料](PARTS.md) |
| 查询第几步用哪种螺丝、哪根线接哪里 | [38 步装配表](ASSEMBLY.md) · [官方实拍](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-guide-06) |
| 核实舵机编号和开机条件 | [安全与上电检查](SAFETY.md) |
| 更新进度，提交修正 | [协作流程](CONTRIBUTING.md) · [离线进度工具](progress.html) |

## 查看双方进展

| 参与者 | 已合并的记录 | 工作分支 |
| --- | --- | --- |
| 发起人 | [owner.md](owner.md) | [work/owner](https://github.com/Yhx888/xgo-duck-collab/tree/work/owner) |
| 同学 | [partner.md](partner.md) | [work/partner](https://github.com/Yhx888/xgo-duck-collab/tree/work/partner)（预留） |

**[main](https://github.com/Yhx888/xgo-duck-collab/tree/main) 是稳定版本。** 在[开放的 PR](https://github.com/Yhx888/xgo-duck-collab/pulls)看待合并进度。仓库中的角色与机器版本无关，每个人都可以装 V5 或 V6。

同学第一次参与时，[点这里 Fork](https://github.com/Yhx888/xgo-duck-collab/fork)，在自己的副本从 `main` 创建 `work/partner`，修改 `partner.md` 并向这里的 `main` 发起 PR。未经邀请的参与者无法推送到本仓的同名分支。合并后双方拉取 `main` 或在 Fork 中点 **Sync fork**。

## 资料范围

公开版维护装配手册、协作进度和本地检查工具。所有分支、PR、评论与提交历史均公开。仅分享不含身份和设备标识的摘要。请勿上传完整日志、原始进度文件、板端备份、聊天截图、订单、照片、模型包或安装包。

XGO-Duck by Luwu Dynamics, based on Microduck and microduck_rl by Pollen Robotics. [官方 Wiki](https://wiki.xgorobot.com/xgo/kb/xgo-duck) · [官方硬件仓](https://github.com/LuwuDynamics/xgoduck_hardware) · [官方三维查看器](https://www.xgorobot.com/duck-build/)

[使用许可](LICENSE.md) · 文档 CC BY-NC 4.0 · 结构网格 CC BY-NC-SA 4.0 · 自制工具代码 MIT
