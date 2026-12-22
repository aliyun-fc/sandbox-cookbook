---
last_updated: 2026-12-22
---

# 从 Playground 到阿里云 Cookbook

来源 ID 中的供应商名称用于追溯。当前运行时接入见[服务依赖清单](SERVICES.md)。

盘点基线为 sandbox-playground 的 `main` 提交 `0188bcf8c5d3317e83eae1ecca1c2ff037686b51`。核对 examples/manifest.json 和对应 main.mjs 共 60 个入口。按开发者要完成的任务重写，58 个来源映射到独立工程或合并后的能力示例，2 个入口移除。旧仓有多项仅检查依赖或外部账户。表中给出保留的行为，不表示原供应商、产品或框架通过兼容测试。

[官方迁移指引](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b)要求复核端点、模板和依赖能力。依据[兼容说明](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)，示例不依赖托管 MCP Gateway、E2B Volume 管理、模板标签 API、Template V3、E2B Metrics 或文件自定义元数据。模板构建和用量查询分别使用阿里云原生 SDK。未查到公开契约的功能仅说明未纳入本仓。

| Playground ID | 新工程 | 范围与替换说明 |
|---|---|---|
| `express/lifecycle/create-and-kill` | [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | 增加查询、重连和会话标记 |
| `express/execution/run-command` | [执行命令并检查标准输出](examples/commands/README.md) | 固定命令和 stdout 断言 |
| `express/files/write-and-read` | [让文件工具读回多行输入](examples/files/README.md) | 增加 UTF-8 字节数校验 |
| `scenarios/models/hello-interpreter` | [运行 Python 并列出临时目录](examples/hello/README.md) | 使用阿里云解释器和临时目录 |
| `scenarios/models/openai-temperature` | [用工具调用分析气温](examples/temperature/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/claude-monte-carlo` | [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/codestral-temperature` | [解析模型代码块并计算均温](examples/temperature-code/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/groq-distribution` | [生成频次分布直方图](examples/distribution/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/fireworks-surface` | [绘制三维曲面](examples/surface/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/together-regression` | [从样本拟合直线](examples/regression/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/groq-upload-dataset` | [上传销售数据再调用分析工具](examples/dataset/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/openai-image-feedback` | [把沙箱图表交给视觉模型复核](examples/vision/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/openai-ml-plan-code` | [分开规划和执行一次预测](examples/ml-plan/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/airbnb-saved-listings` | [从离线房源样本计算分区价格](examples/listings/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/models/website-saved-crawl` | [从已保存的页面标签绘图](examples/topics/README.md) | 保留数据任务，改为阿里云百炼国内千问接口，另提供固定脚本 |
| `scenarios/frameworks/agentkit-tools` | [让文件工具读回多行输入](examples/files/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/brainbase-bakeoff` | [对比两种解法的正确性](examples/compare/README.md) | 用两种确定性算法比较输出，去除外部评测服务 |
| `scenarios/frameworks/crabbox-warm-loop` | [对比两种解法的正确性](examples/compare/README.md) | 同租约两轮执行，不依赖外部租约管理 |
| `scenarios/frameworks/crewai-statistics` | [将描述统计封装成工具](examples/statistics/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/dspy-rlm` | [分段读取文本并合并统计](examples/batch/README.md) | 用文本分段替代框架传输探针 |
| `scenarios/frameworks/feedback-analysis-tool` | [按标签汇总反馈文件](examples/feedback/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/hermes-playbook` | [连接后从检查点继续执行](examples/checkpoint/README.md) | 复用检查点，未实现长期学习 |
| `scenarios/frameworks/langchain-langgraph-tool` | [在同一个内核中分步分析](examples/session/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/langgraph-plan-execute` | [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | 使用官方 mini-SWE-agent 和真实题目 |
| `scenarios/frameworks/muse-tools` | [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/nextjs-session-code` | [在同一个内核中分步分析](examples/session/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/openai-api-workbench` | [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 用本地控制器派发任务，不接外部工作台 |
| `scenarios/frameworks/openai-api-webhook` | [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 演示重复投递，未部署公网回调 |
| `scenarios/frameworks/openai-native-sdk` | [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 用命令和目录隔离任务，不依赖上游 Agent 绑定 |
| `scenarios/frameworks/openenv-terminus` | [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | 保留执行和判分，未模拟训练环境 API |
| `scenarios/frameworks/pi-self-extension` | [在同一个内核中分步分析](examples/session/README.md) | 保留同内核执行，不安装第三方扩展 |
| `scenarios/frameworks/pi-project-extension` | [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 以文件同步替代插件安装 |
| `scenarios/frameworks/pydantic-workspace` | [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 保留项目测试，去除框架依赖 |
| `scenarios/frameworks/pydantic-temporal` | [连接后从检查点继续执行](examples/checkpoint/README.md) | 保留同实例重连，不提供跨实例持久化 |
| `scenarios/frameworks/sandbox-agent-sdk` | 移除 | 移除 betaCreate 探针，缺少对应公开契约。普通创建见生命周期案例 |
| `scenarios/frameworks/stirrup-fibonacci` | [在沙箱内验证递推算法](examples/fibonacci/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/trl-grpo` | [为候选答案计算奖励](examples/reward/README.md) | 演示奖励计算，不训练模型 |
| `scenarios/frameworks/vercel-sandbox-tool` | [执行命令并检查标准输出](examples/commands/README.md) | 保留工具逻辑，不要求安装原框架 |
| `scenarios/frameworks/veris-vendor-twin` | [回放合成订单状态变更](examples/ledger/README.md) | 用合成订单替代真实第三方双生服务 |
| `scenarios/environments/anchor-browser` | [用 Playwright 检查远程浏览器](examples/browser/README.md) | 改用阿里云浏览器模板，去除外部账号 |
| `scenarios/environments/claude-code` | [用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill](examples/claude/README.md) | 克隆 GitHub 仓库，完成编辑、会话、MCP 与 Skill 验证 |
| `scenarios/environments/claude-desktop` | [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 保留桌面操作，不连接 OrangeHRM |
| `scenarios/environments/managed-agents` | [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 演练本地派发，未接托管调度平台 |
| `scenarios/environments/local-domain-proxy` | [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | 限制回环地址与 Host，令牌留在代理 |
| `scenarios/environments/docker` | 移除 | 移除嵌套 Docker。官网通用模板未确认提供 daemon，镜像交付见 [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) 与 [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) |
| `scenarios/environments/notte-browser` | [用 Playwright 检查远程浏览器](examples/browser/README.md) | 统一用 CDP 读取和操作页面 |
| `scenarios/environments/codex-cli` | [用 Codex CLI 执行一次任务](examples/codex/README.md) | 改用命令级密钥与只读模式 |
| `scenarios/environments/opencode-workspace` | [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 保留工作区同步，去除第三方启动器 |
| `scenarios/environments/playwright` | [用 Playwright 检查远程浏览器](examples/browser/README.md) | 改用本地 Playwright 连接远端 Chromium |
| `scenarios/environments/openai-desktop` | [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 只验证桌面操作，无模型控制环 |
| `scenarios/environments/tailcat-ping` | [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | 用受保护服务验证连通性，去除外部 listener |
| `scenarios/environments/template-baseline-check` | [核验模板内的执行工具](examples/baseline/README.md) | 只核验任务需要的工具，不强制构建全能模板 |
| `scenarios/mcp/client` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/filesystem-server` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/custom-template` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/research-tools` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/claude-tools` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/browserbase-tools` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/mcp/groq-exa-tools` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 移除托管 Gateway 和供应商服务，仅保留本地 MCP 发现与工具调用 |
| `scenarios/environments/template-create` | [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 使用原生 SDK，构造最小 Base 模板并轮询 |
