---
last_updated: 2026-12-22
---

# 45 个案例的服务依赖清单

逐项检查了 Python 源码、配置样例、依赖文件、镜像来源、流水线与 README。SDK 和 CLI 作为本地或沙箱内的客户端保留。按当前代码的默认路径，运行示例无需海外模型账号、海外镜像仓库或海外 CI 服务。

- 45 个工程统一使用阿里云内地沙箱地域和阿里云 Python 镜像。安装前请核对本机 pip 的额外索引和代理设置。只验证了直接依赖版本在镜像索引中可见。
- 15 个工程包含模型路径。默认请求北京百炼，业务空间域名从 ID 构造，禁止配置任意推理 URL。11 个图表工程与 SWE 在本机请求模型。3 个 CLI 工程将百炼密钥作为命令环境变量交给可信沙箱，不将其写进脚本或配置文件。
- 沙箱内 CLI 使用[域名出站允许清单](https://help.aliyun.com/zh/agent-sandbox/network-access-control)并显式拒绝其他 IPv4 目标。桌面、浏览器及其余纯计算案例关闭互联网出站。具体云端行为受运行时版本与网络规则限制。
- Traefik 使用[阿里云官方示例](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding)中的国内分发地址，本次 HEAD 请求返回国内 CDN 节点和 OSS 存储响应头，未跳转。压缩包摘要在示例中固定。
- 镜像和发布工程分别迁至 examples/acr 与 examples/flow。使用[同账号同地域 ACR 企业版](https://help.aliyun.com/zh/agent-sandbox/build-a-template-using-a-custom-image)及[云效 Flow](https://help.aliyun.com/zh/yunxiao/user-guide/analysis-of-key-concepts-of-pipeline)。原文标题与旧场景 ID 仅用于追溯。

本清单覆盖示例显式依赖。未审计用户自备镜像、客户端插件、隐式遥测或本机网络代理，未进行全链路抓包。实际验收范围见[验收清单](ACCEPTANCE.md)。

| 独立工程 | 运行依赖 |
|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | Code Interpreter，仅访问沙箱 |
| [执行命令并检查标准输出](examples/commands/README.md) | Base Runtime，仅访问沙箱 |
| [让文件工具读回多行输入](examples/files/README.md) | Base Runtime，仅访问沙箱 |
| [核验模板内的执行工具](examples/baseline/README.md) | Base Runtime，仅访问沙箱 |
| [运行 Python 并列出临时目录](examples/hello/README.md) | Code Interpreter，仅访问沙箱 |
| [在同一个内核中分步分析](examples/session/README.md) | Code Interpreter，仅访问沙箱 |
| [按块传输并校验文件](examples/chunks/README.md) | Base Runtime，仅访问沙箱 |
| [用私有 OSS 对象中转输入文件](examples/oss/README.md) | 同地域阿里云 OSS，短期签名下载和对象清理 |
| [按标签汇总反馈文件](examples/feedback/README.md) | Base Runtime，仅访问沙箱 |
| [分段读取文本并合并统计](examples/batch/README.md) | Code Interpreter，仅访问沙箱 |
| [将描述统计封装成工具](examples/statistics/README.md) | Code Interpreter，仅访问沙箱 |
| [在沙箱内验证递推算法](examples/fibonacci/README.md) | Code Interpreter，仅访问沙箱 |
| [回放合成订单状态变更](examples/ledger/README.md) | Code Interpreter，仅访问沙箱 |
| [用工具调用分析气温](examples/temperature/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [解析模型代码块并计算均温](examples/temperature-code/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [生成频次分布直方图](examples/distribution/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [绘制三维曲面](examples/surface/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [从样本拟合直线](examples/regression/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [上传销售数据再调用分析工具](examples/dataset/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [把沙箱图表交给视觉模型复核](examples/vision/README.md) | 百炼生成代码，REPLAY=1 时不调用模型，完整流程另做视觉复核 |
| [分开规划和执行一次预测](examples/ml-plan/README.md) | 百炼生成代码，REPLAY=1 时不调用模型，完整流程另做规划 |
| [从离线房源样本计算分区价格](examples/listings/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [从已保存的页面标签绘图](examples/topics/README.md) | 百炼生成代码，REPLAY=1 时不调用模型 |
| [向 Agent 安装并更新 Skill](examples/skill/README.md) | Base Runtime，仅访问沙箱 |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | Base Runtime，仅访问沙箱 |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | Base Runtime，仅访问沙箱 |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | Base Runtime，仅访问沙箱 |
| [对比两种解法的正确性](examples/compare/README.md) | Base Runtime，仅访问沙箱 |
| [为候选答案计算奖励](examples/reward/README.md) | Code Interpreter，仅访问沙箱 |
| [修复一个缺陷并独立判分](examples/swe/README.md) | 默认固定补丁，USE_MODEL=1 时调用百炼 |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 本机标准输入输出 MCP 服务和沙箱文件 API |
| [Claude Code 生成并回读文件](examples/claude/README.md) | 百炼 Messages 兼容接口，保留 Claude Code 客户端 |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 百炼 Responses 接口，保留 Codex CLI 客户端 |
| [在沙箱里调用 OpenClaw 本地 Agent](examples/openclaw/README.md) | 百炼 Chat Completions 接口，保留 OpenClaw 客户端 |
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | 阿里云 browser 模板，Playwright 连接 CDP，使用内嵌测试页 |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | Desktop（Linux），仅访问沙箱 |
| [迁移 Windows 桌面的屏幕查询](examples/windows-screen/README.md) | Windows Base，仅访问沙箱 |
| [在 Windows 操作记事本并截图](examples/windows-notepad/README.md) | Windows Base，仅访问沙箱 |
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | 本机回环代理和阿里云沙箱业务端口 |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | 官网指定的 images.devsapp.cn 分发包，校验 SHA-256。IPv4 出站仅允许分发域名 |
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 阿里云官方 Base 镜像及原生模板 SDK |
| [从阿里云 ACR 企业版私有镜像构建模板](examples/acr/README.md) | ACR 企业版同地域 VPC 拉取，原生 SDK 构建模板 |
| [用云效 Flow 发布 Sandbox 模板](examples/flow/README.md) | 云效 Codeup、Flow 私有构建集群、ACR 企业版和原生模板 SDK |
| [查询当前指标与过去一天用量](examples/metrics/README.md) | 阿里云监控与资源用量 API，需开通对应服务 |
