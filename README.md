---
last_updated: 2026-12-22
---

# 阿里云 Agent Sandbox Cookbook

[官网教程逐篇对照](TUTORIALS.md) · [45 个示例的测试结果与验收清单](ACCEPTANCE.md)

45 个可单独带走的 Python 工程，面向阿里云智能体沙箱极速版。每个目录含运行入口、接入代码、依赖、本地配置样例和完整操作说明。复制单个目录即可使用，不依赖父工程的包或脚本。

如果要使用模板市场中的环境，先看下方「从模板市场复制模板并配置 Demo」。第一次用沙箱，先跑[从 E2B 迁移并重连实例](examples/lifecycle/README.md)。要让模型分析数据，可以从[上传 CSV 再绘图](examples/dataset/README.md)开始，设 `REPLAY=1` 即可先用固定脚本运行。查找官方教程对应工程见下方索引。逐项验证结果见[验收清单](ACCEPTANCE.md)，旧项目的取舍见[迁移对照](MIGRATION.md)。

## 五分钟跑通第一个实例

1. 在阿里云控制台[创建 Team](https://help.aliyun.com/zh/agent-sandbox/create-team)，选择已开通极速版的地域，准备同一 Team 的[沙箱 API Key](https://help.aliyun.com/zh/agent-sandbox/create-api-key-1)。只做离线检查可以跳过此步。
2. 在仓库根目录执行 `cp .env.example .env`（仅首次）。在本机 .env 填写 SANDBOX_REGION 和 E2B_API_KEY。已有同名环境变量时可以跳过复制。不要把阿里云 AccessKey 填入沙箱 API Key 字段。
3. 使用 Python 3.11 或 3.12 创建独立环境并执行检查。

```bash
cd examples/lifecycle
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
python main.py --preflight
```

4. 看到 OFFLINE OK 和 CONFIG OK 后执行 `python main.py --run`。这一步会创建计费实例。预期依次看到 Created、session-ok、Releasing、Released、PASS。若中断，请在控制台按本次 ID 确认实例已终止。
5. 切换案例前执行 `deactivate`。进入目标目录，按其 README 安装依赖。每个案例独立固定版本，不需要一次安装全部依赖。

## 从模板市场复制模板并配置 Demo

**先把模板复制到自己的 Team，再用副本的名称或 ID 配置示例。** 同一地域和 Team 下，多个工程可以共用一份满足要求的模板。例如，Claude Code 和 Skill 可以共用一份 Claude Code 模板。

### 1. 复制到目标 Team

1. 登录 Agent Sandbox 控制台，选择要运行示例的地域，例如华东 1（杭州）。打开左侧的[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)。
2. 按下表找到模板，点「查看详情」核对运行环境，再点「使用此模板」。以 Claude Code 为例，模板名称填 `my-claude`，选择自己的 Team，点「创建」。
3. 进入「极速版 → 沙箱模板」，选择刚才的 Team，按 `my-claude` 搜索。打开[模板详情](https://help.aliyun.com/zh/agent-sandbox/console-management-custom-templates)，等状态变为 `ready`。记下**地域、Team、模板名称和模板 ID**。已有符合要求的副本时直接从这一步开始。
4. 准备该地域和 Team 的[沙箱 API Key](https://help.aliyun.com/zh/agent-sandbox/create-api-key-1)。复制只创建模板，执行 `python main.py --run` 时示例才会创建沙箱实例。

### 2. 找到本例的配置项

| 要用的环境 | 副本名称示例 | 写入 .env 的字段 | 适用示例 |
|---|---|---|---|
| Base Runtime | `my-base` | `BASE_TEMPLATE` | [命令](examples/commands/README.md)、[文件](examples/files/README.md)、[OSS](examples/oss/README.md) |
| Code Interpreter | `my-code` | `CODE_TEMPLATE` | [解释器](examples/hello/README.md)、[分析绘图](examples/dataset/README.md) |
| browser | `my-browser` | `BROWSER_TEMPLATE` | [Playwright](examples/browser/README.md)，另核对 CDP 端口与路径。复用 Desktop 时按手册设置 `DESKTOP_CHROME=1` |
| Desktop | `my-desktop` | `LINUX_TEMPLATE` | [Linux 桌面](examples/linux-desktop/README.md)，复用时保持 `BUILD_DESKTOP=0` |
| Windows Base | `my-windows` | `WINDOWS_TEMPLATE` | [Windows 桌面](examples/windows-screen/README.md)、[模板启动](examples/windows-notepad/README.md) |
| Claude Code | `my-claude` | `CLAUDE_TEMPLATE` | [Claude Code](examples/claude/README.md)、[Skill](examples/skill/README.md) |
| OpenClaw | `my-openclaw` | `OPENCLAW_TEMPLATE` | [OpenClaw](examples/openclaw/README.md) |
| 预装 Codex CLI 的可信模板 | `my-codex` | `CODEX_TEMPLATE` | [Codex](examples/codex/README.md)，没有符合要求的市场模板时按该例准备 |

### 3. 用副本的名称或 ID 填写 .env

以 Claude Code 为例。首次使用时复制根目录的 `.env.example` 为 `.env`，填入公共配置。单独下载一个示例时，把公共配置也写入该示例的 `.env`。请替换尖括号及其中的内容。

```dotenv
SANDBOX_REGION=cn-hangzhou
E2B_API_KEY=<目标 Team 的沙箱 API Key>
```

首次进入 `examples/claude` 时，将本例的 `.env.example` 复制为 `.env`，已配置过则直接编辑。下面两种方式任选一种。推荐粘贴副本的[模板 ID](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk)。用[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)时，请填写创建副本时自己设置的名称。

```dotenv
CLAUDE_TEMPLATE=<从沙箱模板详情复制的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# CLAUDE_TEMPLATE=my-claude
```

同一个字段只保留一个有效值。市场卡片标题、镜像地址、构建 ID 和运行后打印的沙箱实例 ID 都不能代替这个值。仅运行副本时，跳过 `build.py`，留空 `SANDBOX_CLAUDE_TEMPLATE` 和 `SANDBOX_CLAUDE_IMAGE`。它们仅供可选的模板管理脚本使用。

### 4. 验证配置

按[本例手册](examples/claude/README.md)安装依赖，补齐百炼密钥和 GitHub 仓库等业务参数。在示例目录执行 `python main.py --preflight`。看到 `CONFIG OK` 后再执行 `python main.py --run`。预检只检查本地配置，实际创建实例时才验证模板和权限。若提示找不到模板，先确认地域、Team、API Key 和模板状态，再检查进程环境变量是否覆盖了 `.env`。

**哪些工程可以跳过复制？** 使用内置 `code-interpreter-v1` 的示例可以先按默认值运行。[监控查询](examples/metrics/README.md)按需填写已有资源的 `TEMPLATE_ID`，该字段只填 ID。[SDK 构建](examples/build/README.md)、[GHCR](examples/ghcr/README.md)、[Actions](examples/actions/README.md) 和 [SWE](examples/swe/README.md) 有各自的模板构建流程，按对应手册操作。

## 国内服务配置

43 个案例面向中国内地地域。[从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md)和 [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md)沿用 GitHub，可使用中国香港地域。沙箱域名按 SANDBOX_REGION 生成，百炼独立使用华北 2（北京）。依赖文件指定阿里云 PyPI 镜像。详情见[45 个案例的服务依赖清单](SERVICES.md)。

模型示例统一读取根目录或本例 .env 中的 `DASHSCOPE_API_KEY`。在本机填好密钥后保存即可，无需写入代码或发送给他人。请使用[北京地域按量付费凭证](https://help.aliyun.com/zh/model-studio/get-api-key)，可选填 `BAILIAN_WORKSPACE_ID` 使用[业务空间专属域名](https://help.aliyun.com/zh/model-studio/regions)。该字段只填 ID。未填时使用北京公共接入点，存量域名可能不支持新特性。OpenClaw 和 Skill 默认沿用教程中的 qwen3.8-max，其余模型工程默认选用 [qwen3.6-flash](https://help.aliyun.com/zh/model-studio/qwen3-6-flash)。原来的通用模型地址和第三方密钥变量不再读取。

| 场景 | 怎么启用 | 实际调用 |
|---|---|---|
| 11 个分析绘图工程 | REPLAY=0，首次可先用 REPLAY=1 | 百炼 Chat Completions，视觉和规划模型可单独设置 |
| SWE 修复 | USE_MODEL=1，默认 0 | 百炼驱动 mini-SWE-agent，独立沙箱判分 |
| Claude Code、Skill、OpenClaw、Codex | 准备对应的 CLI 模板与百炼密钥 | 前三者使用百炼 Messages，Codex 使用 Responses |
| 其余 29 个工程 | 按各自说明准备资源 | 不读取模型密钥发起推理 |

模型请求可能计费。先运行 `python main.py --preflight`，再运行 `python main.py --run`。固定脚本与 SWE 标准补丁自检仍会使用计费沙箱。

## 配置和模板选用

- 进程变量优先于案例 .env，其次为仓库根 .env，最后使用代码默认值。只读取非空项。根目录由 `.cookbook` 标识，复制单个工程后不会沿目录向上寻找其他应用的凭证。只在可信工作目录运行并将 .env 权限限制为当前用户。
- [官方 SDK 快速开始](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk)推荐的执行 SDK 为 `e2b==2.51.0`，解释器为 `e2b-code-interpreter==2.10.0`。按[接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)绑定 `https://api.<region>.sandbox.aliyuncs.com` 与 `<region>.sandbox.aliyuncs.com`。可从地域自动计算，手工覆盖必须成对匹配。默认使用标准公网接入点。OpenClaw 和 Linux 桌面浏览器场景按原文另配绑定域名，Actions 采用官方仓库的地区表。
- 独立 Base、Windows、Claude Code、OpenClaw 和 GHCR 模板创建走[阿里云原生 SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code) 1.2.3，监控示例用包含两种查询方法的 1.6.0。管理接入点为 `sandbox.<region>.aliyuncs.com`。SWE、Linux Desktop 和 GitHub Actions 遵循各自教程的模板构建方式。仅在相应案例配置 RAM 凭证与 Team ID。使用 STS 时三项应成套更新。
- 示例默认不执行云操作。请先读目标案例的费用、网络与清理说明。沙箱访问令牌不会发给模型。模型任务请用无私有挂载的空白模板。不要用批量重试处理创建超时，先查实例列表，防止重复计费。

### 杭州模板速查

已复制的模板按上文填写名称或 ID 即可。下表仅供核对杭州镜像版本或自建模板时参考。Claude Code、Skill、OpenClaw 和两个 Windows 工程均附独立的 `build.py`。配置管理凭证和 Team ID 后，留空对应的 `SANDBOX_*_TEMPLATE` 名称，运行 `python build.py --run` 只查询匹配的模板。指定新名称会创建持久模板，详见各自手册。镜像前缀为 `fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/`。

| 市场模板 | 路径和版本 | 运行时配置 | 适用工程 |
| --- | --- | --- | --- |
| Claude Code | `claude-code:v0.1.6` | CLAUDE_TEMPLATE | [Claude Code](examples/claude/README.md)、[Skill](examples/skill/README.md) |
| OpenClaw | `openclaw:v0.1.5` | OPENCLAW_TEMPLATE | [OpenClaw](examples/openclaw/README.md) |
| Windows Base | `fc-e2b-windows:winserver2025-spike-master-alignment-20260923-f87c466957e4d6c12688a29d` | WINDOWS_TEMPLATE | [桌面输入](examples/windows-screen/README.md)、[模板启动](examples/windows-notepad/README.md) |

杭州另实测了 Codex（`runtime-v2/codex:v0.1.5`）和 Playwright 的 Desktop 分支（`runtime-v2/desktop:v0.1.5`）。SWE 继续使用教程的上海镜像地址，设置 `SANDBOX_REGION=cn-hangzhou` 即可用杭州 Team 运行单题。

## 案例地图

「官网」编号对应下方实践教程目录。45 个工程均通过离线检查，43 个已通过指定的云上主流程或业务检查，含 15 个早期共享实例测试。16 个模型工程已用北京百炼实测。GHCR 和 GitHub Actions 仅完成本地验证。查看[每项实测范围和补测条件](ACCEPTANCE.md)。

### 首次接入与模板选择

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | Code Interpreter | `CODE_TEMPLATE` | `lifecycle` | **官网 1** · 主流程通过 |
| [执行命令并检查标准输出](examples/commands/README.md) | Base Runtime | `BASE_TEMPLATE` | `commands` | 共享实例通过 |
| [让文件工具读回多行输入](examples/files/README.md) | Base Runtime | `BASE_TEMPLATE` | `files` | 共享实例通过 |
| [核验模板内的执行工具](examples/baseline/README.md) | Base Runtime | `BASE_TEMPLATE` | `baseline` | 共享实例通过 |
| [运行 Python 并列出临时目录](examples/hello/README.md) | Code Interpreter | `CODE_TEMPLATE` | `hello` | 共享实例通过 |
| [在同一个内核中分步分析](examples/session/README.md) | Code Interpreter | `CODE_TEMPLATE` | `session` | 共享实例通过 |

### 文件和数据处理

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [按 25 MiB 分块直传并校验文件](examples/chunks/README.md) | Base Runtime | `BASE_TEMPLATE` | `chunks` | **官网 13** · 主流程通过 |
| [通过 OSS 中转并回传校验结果](examples/oss/README.md) | Base Runtime | `BASE_TEMPLATE` | `oss` | **官网 13** · 主流程通过 |
| [按标签汇总反馈文件](examples/feedback/README.md) | Base Runtime | `BASE_TEMPLATE` | `feedback` | 共享实例通过 |
| [分段读取文本并合并统计](examples/batch/README.md) | Code Interpreter | `CODE_TEMPLATE` | `batch` | 共享实例通过 |
| [将描述统计封装成工具](examples/statistics/README.md) | Code Interpreter | `CODE_TEMPLATE` | `statistics` | 共享实例通过 |
| [在沙箱内验证递推算法](examples/fibonacci/README.md) | Code Interpreter | `CODE_TEMPLATE` | `fibonacci` | 共享实例通过 |
| [回放合成订单状态变更](examples/ledger/README.md) | Code Interpreter | `CODE_TEMPLATE` | `ledger` | 共享实例通过 |

### 模型生成代码与图表

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [用工具调用分析气温](examples/temperature/README.md) | Code Interpreter | `CODE_TEMPLATE` | `temperature` | 百炼实测通过 |
| [解析模型代码块并计算均温](examples/temperature-code/README.md) | Code Interpreter | `CODE_TEMPLATE` | `temperature-code` | 百炼实测通过 |
| [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | Code Interpreter | `CODE_TEMPLATE` | `monte-carlo` | 百炼实测通过 |
| [生成频次分布直方图](examples/distribution/README.md) | Code Interpreter | `CODE_TEMPLATE` | `distribution` | 百炼实测通过 |
| [绘制三维曲面](examples/surface/README.md) | Code Interpreter | `CODE_TEMPLATE` | `surface` | 百炼实测通过 |
| [从样本拟合直线](examples/regression/README.md) | Code Interpreter | `CODE_TEMPLATE` | `regression` | 百炼实测通过 |
| [上传销售数据再调用分析工具](examples/dataset/README.md) | Code Interpreter | `CODE_TEMPLATE` | `dataset` | 百炼实测通过 |
| [把沙箱图表交给视觉模型复核](examples/vision/README.md) | Code Interpreter | `CODE_TEMPLATE` | `vision` | 百炼实测通过 |
| [分开规划和执行一次预测](examples/ml-plan/README.md) | Code Interpreter | `CODE_TEMPLATE` | `ml-plan` | 百炼实测通过 |
| [从离线房源样本计算分区价格](examples/listings/README.md) | Code Interpreter | `CODE_TEMPLATE` | `listings` | 百炼实测通过 |
| [从已保存的页面标签绘图](examples/topics/README.md) | Code Interpreter | `CODE_TEMPLATE` | `topics` | 百炼实测通过 |

### Agent 工具与工作流

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [向 Claude Code 和 OpenClaw 挂载 Skill](examples/skill/README.md) | Claude Code | `CLAUDE_TEMPLATE` | `skill` | **官网 6** · 主流程通过 |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | Base Runtime | `BASE_TEMPLATE` | `workspace` | 共享实例通过 |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | Base Runtime | `BASE_TEMPLATE` | `worker` | 共享实例通过 |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | Base Runtime | `BASE_TEMPLATE` | `checkpoint` | 共享实例通过 |
| [对比两种解法的正确性](examples/compare/README.md) | Base Runtime | `BASE_TEMPLATE` | `compare` | 共享实例通过 |
| [为候选答案计算奖励](examples/reward/README.md) | Code Interpreter | `CODE_TEMPLATE` | `reward` | 共享实例通过 |
| [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | 杭州 Team，上海 SWE-Gym 镜像 | 按评测镜像构建或复用 | `swe` | **官网 4** · 主流程通过 |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | Base Runtime | `BASE_TEMPLATE` | `mcp` | 独立实例通过 |
| [用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill](examples/claude/README.md) | Claude Code | `CLAUDE_TEMPLATE` | `claude` | **官网 11** · 主流程通过 |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 预装 Codex CLI 的 Base Runtime | `CODEX_TEMPLATE` | `codex` | 独立实例通过 |
| [部署 OpenClaw Gateway 并验证 CLI 与 Skill](examples/openclaw/README.md) | OpenClaw | `OPENCLAW_TEMPLATE` | `openclaw` | **官网 10** · 主流程通过 |

### 浏览器和桌面

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | browser 或 Desktop | `BROWSER_TEMPLATE` | `browser` | 独立实例通过 |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | Desktop（Linux） | `LINUX_TEMPLATE` | `linux-desktop` | **官网 2** · 主流程通过 |
| [迁移 Windows 桌面并验证真实输入](examples/windows-screen/README.md) | Windows Base | `WINDOWS_TEMPLATE` | `windows-screen` | **官网 3** · 主流程通过 |
| [从模板市场启动 Windows Computer Use](examples/windows-notepad/README.md) | Windows Base | `WINDOWS_TEMPLATE` | `windows-notepad` | **官网 12** · 主流程通过 |

### 网络与服务

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | Base Runtime | `BASE_TEMPLATE` | `proxy` | 独立实例通过 |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | Base Runtime | `BASE_TEMPLATE` | `traffic` | **官网 8** · 主流程通过 |

### 模板交付与可观测性

| 想完成的任务 | 首选环境 | 模板配置项或获取方式 | 工程名 | 测试结果 |
|---|---|---|---|---|
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 新建模板 | 由 SDK 创建 | `build` | 独立实例通过 |
| [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 新建模板 | 按私有镜像构建 | `ghcr` | **官网 9** · 仅离线 |
| [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 新建模板 | 由工作流创建 | `actions` | **官网 7** · 仅离线 |
| [查询实时指标、趋势与累计资源用量](examples/metrics/README.md) | 无需实例 | `TEMPLATE_ID`（按查询填写） | `metrics` | **官网 5** · 主流程通过 |

## 官网实践教程索引

按 2026-12-22 获取的[极速版实践教程目录](https://help.aliyun.com/zh/agent-sandbox/practical-tutorial/)逐篇对应。13 篇原文对应 14 个工程。**12 个主流程通过，2 个仅离线。** 大文件上传的两种方案分别计数。请先查看[逐篇审计与复验步骤](TUTORIALS.md)，区分默认路径、完整路径和需要人工操作的环节。

| 官方教程 | 对应工程 | 测试结果 |
|---|---|---|
| [从 E2B 迁移](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b) | [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | 主流程通过 |
| [AgentBay Linux 迁移](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide) | [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 主流程通过 |
| [AgentBay Windows 迁移](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide) | [迁移 Windows 桌面并验证真实输入](examples/windows-screen/README.md) | 主流程通过 |
| [构建 SWE Agent](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent) | [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | 主流程通过 |
| [查询监控与资源用量](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi) | [查询实时指标、趋势与累计资源用量](examples/metrics/README.md) | 主流程通过 |
| [挂载 Skill](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox) | [向 Claude Code 和 OpenClaw 挂载 Skill](examples/skill/README.md) | 主流程通过 |
| [GitHub Actions 发布模板](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions) | [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 仅离线 |
| [Traefik 灰度](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding) | [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | 主流程通过 |
| [GHCR 私有镜像](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images) | [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 仅离线 |
| [OpenClaw](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image) | [部署 OpenClaw Gateway 并验证 CLI 与 Skill](examples/openclaw/README.md) | 主流程通过 |
| [Claude Code](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1) | [用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill](examples/claude/README.md) | 主流程通过 |
| [Windows Computer Use](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox) | [从模板市场启动 Windows Computer Use](examples/windows-notepad/README.md) | 主流程通过 |
| [大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) | [按 25 MiB 分块直传并校验文件](examples/chunks/README.md)、[通过 OSS 中转并回传校验结果](examples/oss/README.md) | 两种方案均主流程通过 |

## 维护与检查

`python3 verify.py` 仅用标准库核查文件、链接和目录独立性。若要运行离线集成检查，在独立虚拟环境中执行 `python -m pip install -r verify-requirements.txt` 和 `python verify.py --full`。验证环境使用较新的管理 SDK，交付时也应按每个目录的 requirements.txt 复查。每个工程自带 runtime.py。检查脚本分别核对两个 GitHub 工程与其余工程的副本一致性，两组的地域校验范围不同。
