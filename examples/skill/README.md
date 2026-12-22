---
last_updated: 2026-12-22
---

# 向 Claude Code 和 OpenClaw 挂载 Skill

把本地 Skill 目录送到 Agent 的发现路径，并让真实的 Claude Code 调用来证明加载。只看文件存在无法判断会话是否读到了新版本。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

两处目录的相对路径与字节一致。第一次调用输出 REVIEW_V1，更新引用文件并新建会话后输出 REVIEW_V2。

## 第一步 · 准备运行环境

按[Claude Code 教程](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1)准备带 claude 和 Git 的非 root 模板。使用空白测试实例，不能挂载私密目录。脚本启用非交互权限模式并发送两次真实模型任务。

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

### 复制并配置 Claude Code

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **Claude Code**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-claude`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `CLAUDE_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
CLAUDE_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# CLAUDE_TEMPLATE=my-claude
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。已复制模板时，留空 `SANDBOX_CLAUDE_TEMPLATE` 和 `SANDBOX_CLAUDE_IMAGE`，跳过 `build.py`，直接继续「运行参数」。

### 可选的 SDK 查询与构建

本例的 `build.py` 使用[阿里云 Sandbox SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)。杭州默认使用以下镜像，二代 `linux-amd64`，2 核、2048 MB 内存、15360 MB 磁盘。

```text
fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/claude-code:v0.1.6
```

1. 在本例 `.env` 填写 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用 STS 时同时设置 `ALIBABA_CLOUD_SECURITY_TOKEN`。其他地域需先确认该地域已发布对应版本，再填写完整的 `SANDBOX_CLAUDE_IMAGE`，不要直接替换杭州地址中的地域。
2. 先留空 `SANDBOX_CLAUDE_TEMPLATE`，检查进程和全局配置也没有赋值。在本目录执行下列命令。第一条离线检查，第二条用 `ListTemplates` 只读查询当前 Team 中镜像、代际和系统匹配的就绪模板。

```bash
python build.py --preflight
python build.py --run
```

3. 若输出多行，先在控制台核对来源、启动命令、挂载和权限。只选一个可信 ID，把对应的 `CLAUDE_TEMPLATE=...` 写入本例 `.env`。
4. 仅当确需新建时，给 `SANDBOX_CLAUDE_TEMPLATE` 填入新名称（如 `cookbook-skill`），再执行上面两条命令。这会按名称查询，没有同名模板才调用 `CreateTemplate` 和 `GetTemplate`，需要相应权限。已有同名但不匹配时停止。等待就绪后按上一步填写 ID。
5. 新建模板会保留，可能计费。等待超过 20 分钟先按已打印的 ID 在控制台检查。验收后只删除自己新建且无人使用的模板。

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
4. 覆盖 references/review.md，重新运行 claude -p 并检查新版标签。OpenClaw 的独立调用请在其模板中用 openclaw skills list 和新的 --session-id 调用 /skill summarize-changes。本例只在第二目录检查挂载。

## 第五步 · 清理和排错

最长 1800 秒。临时实例释放后文件消失。标签缺失时检查工作目录、Skill 文件名、引用路径和模型响应。OpenClaw 老会话可能继续使用旧快照。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
