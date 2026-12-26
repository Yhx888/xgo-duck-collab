# 协作流程

## 两个人如何更新

接任务前先查[双人看板](BOARD.md)。共用问题在一个 Issue 中认领和更新，个人实机进度各写各的。下载缓存、生成的 3MF、填写过的现场表和测试输出留在仓库外。

1. 发起人使用本仓的 `work/owner`。同学先 [Fork](https://github.com/Yhx888/xgo-duck-collab/fork)，在自己的 Fork 中从 `main` 建 `work/partner`。只复制默认分支也可以。若以后获得写权限，可直接使用本仓预留的同名分支。
2. 开始工作前，同步上游 `main`。在 GitHub 上，Fork 的默认分支可点 **Sync fork → Update branch**。有未合并提交时保留现有分支，避免丢弃改动。
3. 选择自己的工作分支，编辑 [owner.md](owner.md) 或 [partner.md](partner.md)。每次注明范围、最近实测、阻塞点和下一步。多人分别维护各自文件，多个实物按机号分节。板型、进度和结果未知时写“待核”。
4. 通过 **Contribute → Open pull request** 或 [New pull request](https://github.com/Yhx888/xgo-duck-collab/compare) 选 **compare across forks**。目标仓是 `Yhx888/xgo-duck-collab`，目标分支为 `main`，来源选自己的工作分支。更新已发出的 PR 时继续提交到相同分支。
5. 核对 **Files changed**，关闭已解决的讨论。维护者使用 **Create a merge commit** 合并，保留两条工作分支。合并后更新本地 `main` 和工作分支。未合并时对方可直接看 PR，个人电脑之间不会自动同步文件。

## 记录进度

可直接手改表格。也可以下载 [progress.html](progress.html) 后用浏览器本地打开。可手动勾选，或在本地选取 R2 导出的记录，再选 A 或 B 台。只复制生成的 Markdown 表格到自己的记录。不上传 JSON。表格只反映勾选状态，实物验证和硬件问题另写在下方。

| 内容 | 写在哪里 |
| --- | --- |
| 本次装到哪、还差什么 | 个人进度文件 |
| 走线有疑问、孔位冲突、需共同确认的事项 | [Issues](https://github.com/Yhx888/xgo-duck-collab/issues)，写明步号、版本和可复查的现象 |
| 已复核的通用做法 | 单独提交资料 PR，附官方链接或不含设备标识的实测条件 |

## 命令行同步（可选）

同学在 Fork 后首次使用时，将下方 YOUR_ACCOUNT 换为自己的公开用户名。若已经在网页建过分支，最后一行改为 `git switch --track origin/work/partner`。

```sh
git clone https://github.com/YOUR_ACCOUNT/xgo-duck-collab.git
cd xgo-duck-collab
git remote add upstream https://github.com/Yhx888/xgo-duck-collab.git
git fetch upstream
git switch --no-track -c work/partner upstream/main
```

以下命令只适用于同学的 Fork。执行前确认工作区干净。若发生冲突，检查双方内容后再合并，保留历史。

```sh
git switch work/partner
git fetch upstream
git merge upstream/main
# 现在编辑 partner.md
git add -- partner.md
git diff --cached
git commit -m "docs: 更新个人装配进度" -m "记录本次实测和下次待核事项，便于另一位成员复查。"
git push -u origin work/partner
```

## 公开前检查

- 在 GitHub 邮箱设置中开启隐私保护。本地提交建议使用 GitHub 提供的 noreply 地址。确认作者信息和补丁都适合公开。
- 不提交账号凭据、网络地址、设备码、序列号、个人信息、订单、照片或原始日志。不要绕过文件白名单。公开后删除文件也无法撤回已经传播的内容。
- 一次 PR 只处理一件事。提交标题用中文，说明修改原因和验证方法。文档和代码的授权见 [LICENSE.md](LICENSE.md)。
