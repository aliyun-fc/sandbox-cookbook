---
last_updated: 2026-12-22
---

# 向 Claude Code 和 OpenClaw 挂载 Skill

把本地 Skill 目录送到 Agent 的发现路径，并让真实的 Claude Code 调用来证明加载。只看文件存在无法判断会话是否读到了新版本。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

两处目录的相对路径与字节一致。第一次调用输出 REVIEW_V1，更新引用文件并新建会话后输出 REVIEW_V2。

## 第一步 · 准备运行环境

第三步将准备带 `claude` 和 Git 的非 root 环境。使用空白测试实例，不能挂载私密目录。脚本启用非交互权限模式并发送两次真实模型任务。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件和 my-skills 子目录。

```bash
cd examples/skill
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

### 用 SDK 准备 Claude Code 模板

已有同一 Team 的可信 Claude Code 模板 ID 时，直接进行第 4 项。首次准备时在本目录用 `build.py` 查询和构建，`main.py` 只负责使用就绪模板。本例可复用 Claude Code 示例的模板。OpenClaw 目录只做文件读写检查，无需第二个模板。

本例的 `build.py` 使用[阿里云 Sandbox SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)。杭州默认使用以下镜像，二代 `linux-amd64`，2 核、2048 MB 内存、15360 MB 磁盘。

```text
fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/claude-code:v0.1.6
```

1. 在本例 `.env` 填写 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用 STS 时同时设置 `ALIBABA_CLOUD_SECURITY_TOKEN`。其他地域需先确认该地域已发布对应版本，再填写完整的 `SANDBOX_CLAUDE_IMAGE`，不要直接替换杭州地址中的地域。查询需要 `sandbox:ListTemplates` 权限。
2. **先查询。** 留空 `SANDBOX_CLAUDE_TEMPLATE`，并检查进程和根目录没有为它赋值。第一条命令做离线检查，第二条查询同一 Team 中镜像、代际和操作系统匹配的就绪模板。若返回 `CLAUDE_TEMPLATE=...`，核对模板来源、启动命令、挂载和权限，选择一个可信 ID，跳到第 4 项。

   ```bash
   python build.py --preflight
   python build.py --run
   ```

3. **只有提示 `No ready match` 时才构建。** 在本例 `.env` 中设置 `SANDBOX_CLAUDE_TEMPLATE=cookbook-claude`，使用一个未被占用的名称，再执行第 2 项的两条命令。脚本会先按名称查找，匹配就复用，同名但不匹配时停止。没有同名模板时调用 `CreateTemplate` 并用 `GetTemplate` 等待就绪，需要这两项权限。记录输出的模板 ID，等待超过 20 分钟时先按 ID 核查状态，避免重复提交。
4. **保存运行参数。** 将下面的占位符替换为就绪模板的 ID，写入本例 `.env`。构建用的 `SANDBOX_CLAUDE_TEMPLATE` 可以清空。以后运行本例只需执行第四步的 `main.py` 命令。

   ```dotenv
   CLAUDE_TEMPLATE=<就绪模板的 ID>
   ```

新建的模板在实例释放后仍然保留，可能产生费用。用完后只清理自己新建且无人使用的模板。

### 运行参数

填 DASHSCOPE_API_KEY，建议填 BAILIAN_WORKSPACE_ID。默认采用教程中的 qwen3.8-max，BAILIAN_MODEL 可换为已开通的国内千问模型。保留 my-skills/summarize-changes 的目录结构，检查 SKILL.md 中的 name、description 与引用文件。只把打算上传的文件放入该目录。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. SDK 创建实例时注入百炼 Messages 参数，初始化 /home/user/.claude.json。先将 SKILL.md 作为单文件写入个人目录。
2. entries 遍历本机目录，按相对路径展开到 /home/user/.claude/skills 和 /home/user/.openclaw/skills。通过一次 write_files 批量写入并读回核对。
3. 在沙箱里创建带一个未提交变更的 Git 目录，用 /summarize-changes 触发真实 Claude 会话。检查变更摘要和第一版标签。
4. 覆盖 references/review.md，重新运行 claude -p 并检查新版标签。在 OpenClaw 的目录中仅核对文件内容，不启动 OpenClaw。

## 第五步 · 清理和排错

最长 1800 秒。临时实例释放后文件消失。标签缺失时检查工作目录、Skill 文件名、引用路径和模型响应。OpenClaw 老会话可能继续使用旧快照。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
