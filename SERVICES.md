---
last_updated: 2026-12-22
---

# 45 个案例的服务依赖清单

逐项检查了 Python 源码、配置样例、依赖文件、镜像来源、流水线与 README。SDK 和 CLI 作为本地或沙箱内的客户端保留。模型请求统一使用百炼。保留 GitHub 私有仓库、GitHub Actions 和 GitHub Container Registry（GHCR）。

- 依赖文件使用阿里云 PyPI 镜像。SWE 另从 GitHub 取得指定客户端版本，Actions 使用官方仓库自身的依赖锁。两个 GitHub 交付案例可用中国香港，其余沙箱案例使用内地地域。
- 16 个工程包含模型路径。11 个图表工程和 SWE 在本机请求北京百炼。Claude Code、Skill、OpenClaw 和 Codex 在可信沙箱内运行客户端，OpenClaw onboard 会写入实例配置，禁止把含密钥的实例制作成快照。
- CLI 按需放行模型域名、GitHub 与指定 MCP 地址。SWE 按官方 e2b 后端管理网络。Linux Desktop 放行帮助中心，开启桌面流或 Control UI 时请检查端口鉴权。
- Traefik 使用[阿里云官方示例](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding)中的国内分发地址，本次 HEAD 请求返回国内 CDN 节点和 OSS 存储响应头，未跳转。压缩包摘要在示例中固定。
- GitHub Actions 案例沿用阿里云模板仓库的 GHCR_TOKEN 读写凭证。独立 GHCR 案例使用只读令牌。Claude Code 运行时会访问 GitHub 克隆项目，私有项目应单独配置只读凭证。

本清单覆盖示例显式依赖。未审计用户自备镜像、客户端插件、隐式遥测或本机网络代理，未进行全链路抓包。实际验收范围见[验收清单](ACCEPTANCE.md)。

| 独立工程 | 运行依赖 |
|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | Code Interpreter，仅访问沙箱 |
| [执行命令并检查标准输出](examples/commands/README.md) | Base Runtime，仅访问沙箱 |
| [让文件工具读回多行输入](examples/files/README.md) | Base Runtime，仅访问沙箱 |
| [核验模板内的执行工具](examples/baseline/README.md) | Base Runtime，仅访问沙箱 |
| [运行 Python 并列出临时目录](examples/hello/README.md) | Code Interpreter，仅访问沙箱 |
| [在同一个内核中分步分析](examples/session/README.md) | Code Interpreter，仅访问沙箱 |
| [按 25 MiB 分块直传并校验文件](examples/chunks/README.md) | Code Interpreter 与本地输入文件 |
| [通过 OSS 中转并回传校验结果](examples/oss/README.md) | 同地域私有 OSS 分片上传、内网 GET 与 PUT、客户端读回 |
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
| [向 Claude Code 和 OpenClaw 挂载 Skill](examples/skill/README.md) | Claude Code 模板，百炼 Messages 和本机 Skill 目录 |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | Base Runtime，仅访问沙箱 |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | Base Runtime，仅访问沙箱 |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | Base Runtime，仅访问沙箱 |
| [对比两种解法的正确性](examples/compare/README.md) | Base Runtime，仅访问沙箱 |
| [为候选答案计算奖励](examples/reward/README.md) | Code Interpreter，仅访问沙箱 |
| [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | GitHub 上的 mini-SWE-agent 和 moto 题目，杭州 Team 已验证从上海仓库构建单题镜像，USE_MODEL=1 时使用百炼 |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 本机标准输入输出 MCP 服务和沙箱文件 API |
| [用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill](examples/claude/README.md) | GitHub 测试仓库，百炼 Messages，npx 从 registry.npmmirror.com 下载文件系统 MCP（允许 cdn.npmmirror.com），可选阿里云 HTTP MCP |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 百炼 Responses 接口，保留 Codex CLI 客户端 |
| [部署 OpenClaw Gateway 并验证 CLI 与 Skill](examples/openclaw/README.md) | 百炼 Messages、OpenClaw Gateway 和 CLI，可选绑定域名 |
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | 阿里云 browser 模板或二代 Desktop 内置 Chrome，Playwright 连接 CDP，使用内嵌测试页 |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 官方 Linux Desktop 镜像、Chrome 和帮助中心，可选带鉴权的实时流 |
| [迁移 Windows 桌面并验证真实输入](examples/windows-screen/README.md) | Windows Base，可选 GitHub noVNC 和本机打包工具 |
| [从模板市场启动 Windows Computer Use](examples/windows-notepad/README.md) | Windows Base，仅访问沙箱 |
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | 本机回环代理和阿里云沙箱业务端口 |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | 官方 images.devsapp.cn 分发包，外部通过鉴权端口采样 |
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 阿里云官方 Base 镜像及原生模板 SDK |
| [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 使用只读令牌拉取私有 GHCR 镜像，原生 SDK 构建模板 |
| [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 官方 GitHub 模板、Actions、私有 GHCR 和 landing.json |
| [查询实时指标、趋势与累计资源用量](examples/metrics/README.md) | 阿里云监控与资源用量 API，需开通对应服务 |
