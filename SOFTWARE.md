# 从空电脑到 UNO Q 首装

[首页](README.md) · [下载与校验](DOWNLOAD.md) · [安全检查](SAFETY.md) · [官方安装路径](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-guide-01)

本页按 **Windows + Arduino App Lab + UNO Q 原厂 Debian 13 ARM64 + XGO Duck AI 0.3.10** 整理。桌面软件、安装包和电脑端脚本已有验证。USB 识别、板端安装、自启和实物供电须每台单独确认。不要套用到其他板子或早期基础款。

## 1　还没拿到板子

- [ ] 按[下载页](DOWNLOAD.md)准备安装包。只需启动 App Lab 验证欢迎页，未接板时显示 `No boards found` 属正常。Arduino IDE 不能替代 App Lab。核对应用窗口版本，卸载列表的安装器版本可能不同。
- [ ] PowerShell 7 中用 `Get-Command ssh, scp` 确认客户端。缺少工具时查系统的 OpenSSH 客户端可选功能。[Arduino Windows 设置](https://docs.arduino.cc/software/app-lab/setup/windows/)
- [ ] 用同一条 USB-C 线在手机开启文件传输，实际复制小文件。另查[UNO Q 供电规格](https://docs.arduino.cc/tutorials/uno-q/power-specification/)，USB-C 下行口和线需满足 5 V、至少 3 A 的要求。能传文件只证明数据线可用。笔记本充电功率无法证明扩展坞下行口的能力。
- [ ] 选择允许局域网客户端互访的可信网络。校园网有隔离时，可开电脑热点供板子加入，或让电脑和板子同时接手机热点。名字用英文字母和数字，密码只在本地输入。两端都能上网仍可能无法互访。

## 2　只有 UNO Q 时

1. 先读[安全检查](SAFETY.md)。检查接口和排针，放在绝缘桌面，暂不接扩展板、舵机或电池。供电未经确认时不要更新、刷写或并接电源。
2. 接上已核实的 USB-C 数据与供电口，打开 App Lab，等待约一分钟。看不到板子先查线、端口、供电和设备识别。反复重启或异常发热就停。
3. 按首次向导设置板名、键盘、Wi-Fi 和 Linux 密码。等系统准备结束，更新中不要拔线。在 Network Info 查看当前地址，换热点后重新确认。
4. 在资料目录打开 PowerShell 7。先审阅 [check-uno-q.py](check-uno-q.py)。核对板子身份和 SSH 指纹，遇到主机身份变化先查明原因。首次登录后输入 `exit` 回到电脑。

```powershell
$board = Read-Host '输入已核对的板子 IPv4 地址'
ssh "arduino@$board"
```

确认刚才登录的是这块裸板，再在同一个 PowerShell 窗口传入只读检查脚本。

```powershell
Get-Content -Raw -Encoding utf8 ./check-uno-q.py | ssh -T "arduino@$board" 'python3 -I -B -'
$LASTEXITCODE
```

脚本仅使用板载 Python 标准库，检查系统、架构、设备树、账户、工具、存储空间和目标目录。无 sudo 操作、安装、串口访问或重启。已在模拟条件下验证分支，实板待验。

| 现象 | 下一步 |
| --- | --- |
| 返回 0 | 首装环境初筛通过。再人工确认原厂镜像、当前默认应用及实际解压分区 |
| 返回 1 或脚本报错 | 按具体提示查型号、系统、用户、空间或已有目标，保留原数据 |
| SSH 连不上 | 查供电、地址、客户端隔离和主机身份。换网后取新地址，App Lab 的局域网发现另查 mDNS |

**只有主板就停在这里。** 记录“识别、联网、SSH、首装初筛”四项结果。无需等待点阵、控制页或舵机反馈。收板前正常关机，确认关机后再断电。

## 3　扩展板到货后再选一种安装方式

先正常关机，断开 USB、电池、充电器。对照[官方接板说明](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-guide-03#insulation-tape)与手中对应版本资料，核实绝缘、方向、针序和排针对齐。**V1.2 的接线和绝缘范围尚未实机核实。只有 V1.1 图时停在断电试配。** 确认后先不接舵机，按同版供电说明恢复稳定供电和网络。

- **已装同版且工作正常**　直接做第 4 节。升级前按[官方备份说明](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-ai-overview#backup)单独备份自己的应用及数据。避免同时运行新旧服务，不复制别台设备的身份、绑定或标定。
- **网页 USB 安装**　按[官方网页教程](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-web-install)用 Chrome 或 Edge 打开[官方工具](https://tools.xgorobot.com/duck/index.html)。退出占用 USB 的 App Lab 和其他连接，核对工具所选版本。若版本不同，先查对应发布说明。完成后直接做第 4 节。
- **手动固定版本**　使用已校验的 `install` 全量 ZIP，按下方顺序执行。全量包会更新应用、依赖及固件，不要在 Windows 或 WSL 运行其中的安装脚本。安装器探测 USB 可能中断 ADB，手动路径走 Wi-Fi SSH。

### 固定版本的核对顺序

1. 在板上核对 `arduino` 账户 UID 1000、`arduino-app-cli app list` 和默认启动项。已有应用或目标目录时先停，检查备份和原安装收据。不要删除旧目录、伪造收据或用新解压路径绕过冲突。
2. 在板端主目录准备新的空目录，使用 SCP 将校验通过的全量包与同名 `.sha256` 文件一起传入。检查主目录、解压位置和 `/var/lib` 所在分区，首装参考余量均至少 2.5 GiB，传输后再确认。
3. 在**板端该目录**用 `sha256sum -c xgoduck-ai-unoq-full.zip.sha256` 复核原名文件。失败即停。若曾改名，手工算 ZIP 摘要并逐字对照固定发布值。
4. 解压到另一个新空目录，在含 `INSTALL.txt` 的目录阅读同包说明，执行 `sha256sum -c SHA256SUMS` 检查内部清单。任一项不通过都不运行安装器。
5. 确认旧服务已停、备份就绪、供电稳定、舵机未接，才按包内指引在板端解压目录用普通 `arduino` 账户运行 `bash install.sh`。只在板端可信提示中输入密码。全量安装已含预编译应用，不再叠加源码安装和其他版本的路由脚本。

## 4　验证安装结果

- [ ] 电脑访问 `http://<板子IP>:9527/` 和 `http://<板子IP>/`，确认控制页和驾驶舱可用。核对控制服务的 `/api/version` 及板端默认应用。
- [ ] 查看 `/api/status` 和已有硬件反馈。没有接舵机时不要求全部在线。未接音视频或未绑定语音另记待验，服务崩溃不能忽略。
- [ ] 安装完成且设备处于安全静止状态时正常重启一次。确认网络可回连、服务自启、版本和配置保留。只公开是否通过。
- [ ] 进入[逐只编号](VALIDATION.md)。后续更换任何接头前先完全断电。
