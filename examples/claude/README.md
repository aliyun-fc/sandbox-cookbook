---
last_updated: 2026-12-22
---

# 用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill

把 GitHub 的测试仓库克隆到沙箱内，使用百炼驱动 Claude Code，检查修改、JSON、事件流、会话恢复、项目指令和工具能力。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

output/changes.patch 含跟踪文件的改动。终端输出 JSON 结果、流式用量及结束事件，随后核对恢复任务、MCP 文件列表和多文件 Skill 标记。

## 第一步 · 准备运行环境

第三步将准备 Claude Code 模板，需要确保普通用户能执行 Git、claude 和 npx。选一个有 HTTP 接口、TODO 和 pkg/errors 的可信 Go 测试仓库，确保有权把代码发往百炼。沙箱内 Agent 获得非交互执行权限，不要挂载其他资料或运行不可信仓库。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件和 my-skills 子目录。

```bash
cd examples/claude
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

已有同一 Team 的可信 Claude Code 模板 ID 时，直接进行第 4 项。首次准备时在本目录用 `build.py` 查询和构建，`main.py` 只负责使用就绪模板。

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

模板内的 Node 20 可通过 npx 从国内镜像下载 `@modelcontextprotocol/server-filesystem@1.0.0`，无需预装文件系统 MCP。先确认沙箱可访问 github.com、registry.npmmirror.com 和 cdn.npmmirror.com。脚本在首轮推理前预下载依赖，再按教程注册 stdio 工具。网络超时请检查出口策略及源站可达性。

填 DASHSCOPE_API_KEY 和 GITHUB_REPOSITORY（owner/repo）。私有仓库另填仅可读取目标仓库的短期 GITHUB_TOKEN。可选 BAILIAN_WORKSPACE_ID 与 BAILIAN_MODEL。需要 HTTP MCP 时填可信阿里云 HTTP MCP 服务的 HTTP_MCP_HOST，要求域名以 .aliyuncs.com 结尾且提供 /mcp。留空只跑 stdio。

可用公开的 Go 示例验证子目录模式。在本例 `.env` 里配置以下两项，私库令牌留空。

```dotenv
GITHUB_REPOSITORY=golang/example
GITHUB_SUBDIR=helloserver
```

程序浅克隆后通过 Git 稀疏检出选定子目录，在其中执行任务并写入项目指令。只接受仓库内的相对目录。留空时处理整个仓库，适用于较小的独立服务。子目录用于缩小任务范围，仍须信任整个仓库。公开示例与业务项目的接口、TODO 和依赖会有差异。单次 CLI 调用超时 240 秒，大仓库建议先选一个服务试跑。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 初始化 ~/.claude.json，使用 sandbox.git.clone 浅克隆。让 Agent 为接口补错误处理，保存 git diff HEAD，确认不是空补丁。不向远端推送。
2. 解析文件清单的 JSON。以 stream-json 接收 TODO 修复事件，打印输出 token 和完成耗时。开始重构规划并从 session_id 恢复，执行第一步。
3. 写入项目 CLAUDE.md，要求使用 slog 并添加 /healthz。注册本地文件系统 MCP 进程并让 Claude 列目录。如配置 HTTP 服务，再注册并列出其工具。请对照终端回复核实工具调用效果。
4. 分别写入并调用用户级 summarize-changes、项目级 api-conventions，再用 write_files 批量上传 echo-marker，检查标记。

## 第五步 · 清理和排错

实例最长 1800 秒，模型可能多次收费。保存的补丁只覆盖首次修改。后续操作仅在临时工作区生效。分享前审查补丁和终端输出，撤销测试令牌。若事件流未结束，检查模型兼容性和客户端版本。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
