---
last_updated: 2026-12-22
---

# 用 GitHub Actions 发布 Sandbox 模板

从阿里云的模板仓库生成自己的 GitHub 仓库，交给原版 Actions 构建、推送、创建模板并验证依赖。此工程在本机检查模板工作区和真实 landing.json。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

在 Actions Summary 和 landing-result 中核对同一组模板、构建、实例、两张 GHCR 镜像及 fce2b-ghcr-ok 1,234,567。

## 第一步 · 准备运行环境

打开 [aliyun-fc/fce2b-template-builder](https://github.com/aliyun-fc/fce2b-template-builder)，点击 Use this template，再选择 Create a new repository。这里复制的是 GitHub 仓库，仓库可保持私有。沙箱模板由该仓库的工作流创建，本地 `main.py` 只做检查。把创建的仓库克隆到本机独立目录，确认已启用 Actions。本文核对的[官方版本](https://github.com/aliyun-fc/fce2b-template-builder/tree/25e56dacc96d5d41ef14b1328f4d8681496cac37)包含两份工作流，发布动作在该仓库执行。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/actions
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

1. 创建 classic PAT，授予 read:packages 和 write:packages，确保账号能读写目标私有包，组织开启 SSO 时完成授权。
2. 在新仓库 Settings → Secrets and variables → Actions 添加两个 Secrets，分别为同地域沙箱 FCE2B_API_KEY 和包凭证 GHCR_TOKEN。添加变量 FCE2B_REGION，例如 cn-hongkong。核对 landing/regions.json，换地域需同时更换 Key。官方工作流会把 GHCR_TOKEN 传给云端构建服务，用于拉取源镜像并写回目标镜像。请使用专门的发布身份，不要把这两个 Secrets 复制到本机项目。
3. 本机 .env 的 BUILDER_DIR 指向克隆目录，FCE2B_REGION 与仓库一致，LANDING_JSON 预填本机将要解压的 landing.json 的绝对路径。

## 第四步 · 执行和核对

1. 在本机执行 `python main.py --preflight` 检查工作流、地区表、Dockerfile 和入口。只检查文件，不读取远程 Secrets。
2. 在新仓库保留原版 humanize 依赖及冒烟命令，维护根 Dockerfile，确保可构建 linux/amd64。向 master 提交 Dockerfile、依赖或 landing 目录的修改，或在 Actions → Build fce2b template 选择 Run workflow。两种方式任选一种。
3. 查看 Actions 中的推送、模板构建和验证实例日志。在 Summary 核对 Template ID、Build ID、Sandbox ID、镜像和验证结果。
4. 下载 Artifacts → landing-result 并解压。运行 `python main.py --run` 核验地区、提交与镜像标签、ID 和依赖输出。修改过原版冒烟测试时需同步调整本机验收条件。
5. 更新时重复发布取得新模板 ID。回滚直接使用旧 ID。推送 v 开头的版本标签触发的是独立的镜像发布流程，不能拿它替代模板验收。

## 第五步 · 清理和排错

Actions、GHCR 存储和阿里云模板可能计费。确认验证沙箱已终止，保留需要回滚的模板和镜像，清理临时版本与令牌。401 或 403 先检查包权限和 SSO。首次未触发时检查分支、文件路径和工作流启用状态。
