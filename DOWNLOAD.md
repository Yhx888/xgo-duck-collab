# 先拿齐需要的资料

[首页](README.md) · [打印与补打](PRINT.md) · [主板首装](SOFTWARE.md) · [进阶开发](LAB.md)

**只看装配动画**　下载当前分支 ZIP 后解压，双击 [assembly.html](assembly.html)。只有参考图需要联网。想提前保存官方实拍，取下表的 `manuals`。

**只做首装**　准备 `manuals` 和 `install`。Windows 电脑还没有 App Lab 时加 `windows`。已有打印件就先[按组清点](PARTS.md)，不用下载所有模型。

## 选取资源

[清单](resources.csv)每行是一份原文件，含来源、字节数和 SHA-256。`copies` 表示一台所需的打印份数，文档和软件只下载一份。个人只需选对应的行。手动下载时直接使用 `url` 列，保持 `filename` 列的文件名。

| 组名 | 拿到什么 | 适用情形 |
| --- | --- | --- |
| `manuals` | [40 页主册](https://wiki.xgorobot.com/uploads/duck-assembly-20261209/XGO-Duck-assembly-20261209-zh.pdf) 与 [5 页改版说明](https://wiki.xgorobot.com/uploads/duck-print-updates-20261215/XGO-Duck-print-updates-20261215-zh.pdf) | 离线看实拍和孔位变化 |
| `windows` | [Arduino App Lab 0.12.0](https://github.com/arduino/arduino-app-lab/releases/tag/0.12.0) 的 Windows x64 安装器 | 其他平台走 [Arduino 官方软件页](https://www.arduino.cc/en/software/) |
| `install` | [AI 0.3.10](https://github.com/LuwuDynamics/xgoduck_runtime_arduino/releases/tag/v0.3.10) 的 `xgoduck-ai-unoq-full.zip` 和官方校验文件 | 约 482 MB。只在匹配的 UNO Q 上按说明安装 |
| `source` | 同一发布的 `xgoduck_ai.zip` 和官方校验文件 | 约 45 MB。电脑端做模型检查时再取 |
| `v5` | [V5 单件](https://github.com/LuwuDynamics/xgoduck_hardware/tree/064a2f71b8b2331d1d9ef809a59ee524575a1692/structure/V5_AUDIO_VIDEO_) | 从零备 V5，另选匹配护壳 |
| `v6` | [V6 单件](https://github.com/LuwuDynamics/xgoduck_hardware/tree/064a2f71b8b2331d1d9ef809a59ee524575a1692/structure/V6_AUDIO_VIDEO_)，含 `common6` 和 `delta` | 从零备 V6，另选匹配护壳 |
| `delta` | 只取相对 V5 改动的十种模型 | 已有 V5 基础件，想转成 V6 |
| `case12` | `ENCLOSURE_FOR_V1P2` | 仅当实板为 V1.2。两台同版也只下载一次 |

## 用一个命令下载并校验

解压当前分支的整套资料，在含 [prepare.py](prepare.py) 的目录打开 PowerShell。使用 Python 3.10 以上版本，无需第三方库。以下命令中的 `$cache` 要在同一个窗口设置。macOS 和 Linux 可将 `python` 换成 `python3`，将第一行换成 `cache="$HOME/duck-files"`。

```powershell
$cache = Join-Path $HOME 'duck-files'
python -B prepare.py list manuals install
python -B prepare.py get manuals install --dir "$cache"
python -B prepare.py check manuals install --dir "$cache"
```

- `list` 只列文件和件数。`get` 只下载缺少的文件，已存在的先校验。`check` 全程离线。任一项失败都返回非零退出码。用 `$LASTEXITCODE` 看上条命令的结果。
- 工具逐个文件校验，通过后才写入目标名。建议预留至少 1.5 GB 空闲空间。不会执行安装、解压、连接板卡或提交 Git。
- 缺文件时可重复相同的 `get`。同名文件不一致时保留旧件，检查来源、版本，改用新目录。切勿用刚算出的错误摘要覆盖清单。
- GitHub 大包下载中断时，可从[官方资料页](https://wiki.xgorobot.com/xgo/kb/xgo-duck/duck-resources)找镜像。镜像可能更新，仍须使用固定发布的校验文件和本页的 `check` 验证。校验不一致就停。

## 不装 Python 也能核对

用 PowerShell 在资料目录中运行下面的代码。把第一行的 `install` 改为清单中的实际组名。V6 全套在表中对应 `common6` 和 `delta` 两组。

```powershell
$groups = @('install')
$cache = Join-Path $HOME 'duck-files'
$rows = Import-Csv -LiteralPath ./resources.csv | Where-Object { $_.group -in $groups }
if (-not $rows) { throw '未选中任何文件' }
foreach ($row in $rows) {
    $file = Join-Path $cache $row.filename
    $hash = (Get-FileHash -LiteralPath $file -Algorithm SHA256 -ErrorAction Stop).Hash
    if ($hash -ne $row.sha256) { throw "校验失败 $($row.filename)" }
    Write-Output "一致 $($row.filename)"
}
```

AI 两种 ZIP 及配套校验文件已对照 GitHub 发布摘要。App Lab 属于本地实测摘要，运行安装器前另用 `Get-AuthenticodeSignature` 确认签名有效且签发给 Arduino SA。模型摘要基于固定硬件提交，PDF 摘要对应以上两个日期版。未审核的新版需另行核对。文件一致只证明拿到同一版本。
