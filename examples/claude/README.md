---
last_updated: 2026-12-22
---

# 用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill

把 GitHub 的测试仓库克隆到沙箱内，使用百炼驱动 Claude Code，检查修改、JSON、事件流、会话恢复、项目指令和工具能力。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

output/changes.patch 含跟踪文件的改动。终端输出 JSON 结果、流式用量及结束事件，随后核对恢复任务、MCP 文件列表和多文件 Skill 标记。

## 第一步 · 准备运行环境

使用已按[官方 Claude Code 教程](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1)准备的模板，确保普通用户能执行 Git、claude 和预装的 mcp-server-filesystem。选一个有 HTTP 接口、TODO 和 pkg/errors 的可信 Go 测试仓库，确保有权把代码发往百炼。沙箱内 Agent 获得非交互执行权限，不要挂载其他资料或运行不可信仓库。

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

填 CLAUDE_TEMPLATE、DASHSCOPE_API_KEY 和 GITHUB_REPOSITORY（owner/repo）。私有仓库另填仅可读取目标仓库的短期 GITHUB_TOKEN。可选 BAILIAN_WORKSPACE_ID 与 BAILIAN_MODEL。需要 HTTP MCP 时填可信阿里云 HTTP MCP 服务的 HTTP_MCP_HOST，要求域名以 .aliyuncs.com 结尾且提供 /mcp。留空只跑 stdio。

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
