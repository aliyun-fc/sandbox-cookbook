---
last_updated: 2026-12-22
---

# 阿里云 Agent Sandbox Cookbook

45 个可单独带走的 Python 工程，面向阿里云智能体沙箱极速版。每个目录含运行入口、接入代码、依赖、本地配置样例和完整操作说明。复制单个目录即可使用，不依赖父工程的包或脚本。

第一次用沙箱，先跑[创建和重连](examples/lifecycle/README.md)。要让模型分析数据，可以从[上传 CSV 再绘图](examples/dataset/README.md)开始，设 `REPLAY=1` 即可先用固定脚本运行。查找官方教程对应工程见下方索引。逐项验证结果见[验收清单](ACCEPTANCE.md)，旧项目的取舍见[迁移对照](MIGRATION.md)。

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

## 国内服务配置

43 个案例面向中国内地地域。[GHCR 私有镜像](examples/ghcr/README.md)和 [GitHub Actions 发布](examples/actions/README.md)沿用 GitHub，可使用中国香港地域。沙箱域名按 SANDBOX_REGION 生成，百炼独立使用华北 2（北京）。依赖文件指定阿里云 PyPI 镜像。详情见[45 个案例的服务依赖清单](SERVICES.md)。

模型示例统一读取根目录或本例 .env 中的 `DASHSCOPE_API_KEY`。请使用[北京地域按量付费凭证](https://help.aliyun.com/zh/model-studio/get-api-key)，可选填 `BAILIAN_WORKSPACE_ID` 使用[业务空间专属域名](https://help.aliyun.com/zh/model-studio/regions)。该字段只填 ID。未填时使用北京公共接入点，存量域名可能不支持新特性。默认选用 [qwen3.6-flash](https://help.aliyun.com/zh/model-studio/qwen3-6-flash)。原来的通用模型地址和第三方密钥变量不再读取。

| 场景 | 怎么启用 | 实际调用 |
|---|---|---|
| 11 个分析绘图工程 | REPLAY=0，首次可先用 REPLAY=1 | 百炼 Chat Completions，视觉和规划模型可单独设置 |
| SWE 修复 | USE_MODEL=1，默认 0 | 百炼生成修复函数，沙箱跑测试 |
| Claude Code、Codex、OpenClaw | 准备对应的 CLI 模板与百炼密钥 | 分别使用百炼 Messages、Responses、Chat Completions |
| 其余 30 个工程 | 按各自说明准备资源 | 不读取模型密钥发起推理 |

模型请求可能计费。先运行 `python main.py --preflight`，再运行 `python main.py --run`。固定脚本与固定补丁模式仍会使用计费沙箱。

## 配置和模板选用

- 进程变量优先于案例 .env，其次为仓库根 .env，最后使用代码默认值。只读取非空项。根目录由 `.cookbook` 标识，复制单个工程后不会沿目录向上寻找其他应用的凭证。只在可信工作目录运行并将 .env 权限限制为当前用户。
- [官方 SDK 快速开始](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk)推荐的执行 SDK 为 `e2b==2.51.0`，解释器为 `e2b-code-interpreter==2.10.0`。按[接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)绑定 `https://api.<region>.sandbox.aliyuncs.com` 与 `<region>.sandbox.aliyuncs.com`。可从地域自动计算，手工覆盖必须成对匹配。此版仅支持标准公网接入点。
- [模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)中的卡片名称用于选型。将 Base Runtime 复制到目标 Team，等状态为 ready 后把 ID 填入 BASE_TEMPLATE。未指定时基础案例使用官网内置 `code-interpreter-v1`。需要 Python 内核时使用该内置模板或 CODE_TEMPLATE。浏览器、桌面和 CLI 请按对应 README 提供就绪模板。不会自动访问其他云的模板库。
- 模板创建走[阿里云原生 SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code) 1.2.3，监控示例用包含两种查询方法的 1.6.0。管理接入点为 `sandbox.<region>.aliyuncs.com`。仅在相应案例配置 RAM 凭证与 Team ID。使用 STS 时三项应成套更新。
- 示例默认不执行云操作。请先读目标案例的费用、网络与清理说明。沙箱访问令牌不会发给模型。模型任务请用无私有挂载的空白模板。不要用批量重试处理创建超时，先查实例列表，防止重复计费。

## 案例地图

### 首次接入与模板选择

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | Code Interpreter | `lifecycle` |
| [执行命令并检查标准输出](examples/commands/README.md) | Base Runtime | `commands` |
| [让文件工具读回多行输入](examples/files/README.md) | Base Runtime | `files` |
| [核验模板内的执行工具](examples/baseline/README.md) | Base Runtime | `baseline` |
| [运行 Python 并列出临时目录](examples/hello/README.md) | Code Interpreter | `hello` |
| [在同一个内核中分步分析](examples/session/README.md) | Code Interpreter | `session` |

### 文件和数据处理

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [按块传输并校验文件](examples/chunks/README.md) | Base Runtime | `chunks` |
| [用私有 OSS 对象中转输入文件](examples/oss/README.md) | Base Runtime | `oss` |
| [按标签汇总反馈文件](examples/feedback/README.md) | Base Runtime | `feedback` |
| [分段读取文本并合并统计](examples/batch/README.md) | Code Interpreter | `batch` |
| [将描述统计封装成工具](examples/statistics/README.md) | Code Interpreter | `statistics` |
| [在沙箱内验证递推算法](examples/fibonacci/README.md) | Code Interpreter | `fibonacci` |
| [回放合成订单状态变更](examples/ledger/README.md) | Code Interpreter | `ledger` |

### 模型生成代码与图表

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [用工具调用分析气温](examples/temperature/README.md) | Code Interpreter | `temperature` |
| [解析模型代码块并计算均温](examples/temperature-code/README.md) | Code Interpreter | `temperature-code` |
| [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | Code Interpreter | `monte-carlo` |
| [生成频次分布直方图](examples/distribution/README.md) | Code Interpreter | `distribution` |
| [绘制三维曲面](examples/surface/README.md) | Code Interpreter | `surface` |
| [从样本拟合直线](examples/regression/README.md) | Code Interpreter | `regression` |
| [上传销售数据再调用分析工具](examples/dataset/README.md) | Code Interpreter | `dataset` |
| [把沙箱图表交给视觉模型复核](examples/vision/README.md) | Code Interpreter | `vision` |
| [分开规划和执行一次预测](examples/ml-plan/README.md) | Code Interpreter | `ml-plan` |
| [从离线房源样本计算分区价格](examples/listings/README.md) | Code Interpreter | `listings` |
| [从已保存的页面标签绘图](examples/topics/README.md) | Code Interpreter | `topics` |

### Agent 工具与工作流

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [向 Agent 安装并更新 Skill](examples/skill/README.md) | Base Runtime | `skill` |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | Base Runtime | `workspace` |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | Base Runtime | `worker` |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | Base Runtime | `checkpoint` |
| [对比两种解法的正确性](examples/compare/README.md) | Base Runtime | `compare` |
| [为候选答案计算奖励](examples/reward/README.md) | Code Interpreter | `reward` |
| [修复一个缺陷并独立判分](examples/swe/README.md) | Base Runtime | `swe` |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | Base Runtime | `mcp` |
| [Claude Code 生成并回读文件](examples/claude/README.md) | Claude Code | `claude` |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 预装 Codex CLI 的 Base Runtime | `codex` |
| [在沙箱里调用 OpenClaw 本地 Agent](examples/openclaw/README.md) | OpenClaw | `openclaw` |

### 浏览器和桌面

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | browser | `browser` |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | Desktop（Linux） | `linux-desktop` |
| [迁移 Windows 桌面的屏幕查询](examples/windows-screen/README.md) | Windows Base | `windows-screen` |
| [在 Windows 操作记事本并截图](examples/windows-notepad/README.md) | Windows Base | `windows-notepad` |

### 网络与服务

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | Base Runtime | `proxy` |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | Base Runtime | `traffic` |

### 模板交付与可观测性

| 想完成的任务 | 首选环境 | 工程名 |
|---|---|---|
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 新建模板 | `build` |
| [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 新建模板 | `ghcr` |
| [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 新建模板 | `actions` |
| [查询当前指标与过去一天用量](examples/metrics/README.md) | 无需实例 | `metrics` |

## 官网实践教程索引

按 2026-12-22 获取的[极速版实践教程目录](https://help.aliyun.com/zh/agent-sandbox/practical-tutorial/)逐篇对应。每篇选取可独立验证的流程，完整生产环境设置请参阅原文。

| 官方教程 | 对应工程 |
|---|---|
| [从 E2B 迁移](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b) | [从 E2B 迁移并重连实例](examples/lifecycle/README.md) |
| [AgentBay Linux 迁移](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide) | [迁移 Linux 桌面操作](examples/linux-desktop/README.md) |
| [AgentBay Windows 迁移](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide) | [迁移 Windows 桌面的屏幕查询](examples/windows-screen/README.md) |
| [构建 SWE Agent](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent) | [修复一个缺陷并独立判分](examples/swe/README.md) |
| [查询监控与资源用量](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi) | [查询当前指标与过去一天用量](examples/metrics/README.md) |
| [挂载 Skill](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox) | [向 Agent 安装并更新 Skill](examples/skill/README.md) |
| [GitHub Actions 发布模板](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions) | [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) |
| [Traefik 灰度](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding) | [用 Traefik 做定向与加权灰度](examples/traffic/README.md) |
| [GHCR 私有镜像](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images) | [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) |
| [OpenClaw](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image) | [在沙箱里调用 OpenClaw 本地 Agent](examples/openclaw/README.md) |
| [Claude Code](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1) | [Claude Code 生成并回读文件](examples/claude/README.md) |
| [Windows Computer Use](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox) | [在 Windows 操作记事本并截图](examples/windows-notepad/README.md) |
| [大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) | [按块传输并校验文件](examples/chunks/README.md)、[用私有 OSS 对象中转输入文件](examples/oss/README.md) |

## 维护与检查

`python3 verify.py` 仅用标准库核查文件、链接和目录独立性。若要运行离线集成检查，在独立虚拟环境中执行 `python -m pip install -r verify-requirements.txt` 和 `python verify.py --full`。验证环境使用较新的管理 SDK，交付时也应按每个目录的 requirements.txt 复查。每个工程自带 runtime.py。检查脚本分别核对两个 GitHub 工程与其余工程的副本一致性，两组的地域校验范围不同。
