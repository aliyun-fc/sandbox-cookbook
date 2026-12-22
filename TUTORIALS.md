---
last_updated: 2026-12-22
---

# 实践教程逐篇审计

对照[阿里云极速版实践教程](https://help.aliyun.com/zh/agent-sandbox/practical-tutorial/)的 13 篇原文与修订前的 `bbea79c`。下表的 14 个工程都能从各自目录进入。大文件教程的两种方案分别运行。其余 31 个工程为迁移示例或补充练习，不计入官方教程复现。

逐项检查输入、顺序、产物和成功条件。完整路径需显式启用表中的可选配置。只运行离线入口、预检或缺省的部分流程均不能标记为全篇通过。共 12 个工程主流程通过、2 个仅离线。大文件上传的两个工程分别计数。实测证据与待补条件见[验收清单](ACCEPTANCE.md)。

| 原文与独立工程 | 测试结果 | 旧版差异 | 当前复验顺序 | 范围及差异 |
|---|---|---|---|---|
| [1. E2B 迁移](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b) · [lifecycle](examples/lifecycle/README.md) | **主流程通过** | 只验证文件和重连 | 切换接入点 → 内置模板创建、查询、重连 → 命令及文件互验 → 释放 → 自定义模板重跑 | 按应用依赖选择 PTY、端口、Volume、SLS 与网络回归，迁移清单没有统一业务脚本。 |
| [2. Linux 桌面](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide) · [linux-desktop](examples/linux-desktop/README.md) | **主流程通过** | 只移动鼠标和截图 | 官方镜像构建或复用 → 输入循环 → Chrome 窗口与尺寸 → PNG → 只读、接管、交还 | BUILD_DESKTOP 和 DESKTOP_STREAM 分别开启构建与浏览器。示例网址换为阿里云。自建镜像、额外工具为可选扩展。 |
| [3. Windows 迁移](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide) · [windows-screen](examples/windows-screen/README.md) | **主流程通过** | 只查屏幕，另一个案例直接写入答案 | 身份与 Session → 记事本后台进程 → 焦点 → 剪贴板粘贴与保存 → 回读 → 截图 → noVNC → 快照复用 | NOVNC_DIR、SNAPSHOT_SOURCE_ID 分开启用。build.py 可选构建模板，软件安装与快照定期轮换为人工步骤。 |
| [4. SWE Agent](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent) · [swe](examples/swe/README.md) | **主流程通过** | 用加法函数替代真实任务 | v2.4.6-fc.1 → 上海镜像和 /testbed → gold 自检 → DefaultAgent → out.patch 和 traj.json → 新实例按基线及 test_patch 判分 | 杭州已用上海题目镜像跑通单题，USE_MODEL=1 才完整执行。prepare.py 根据上游 Issue、PR 与教程测试名重建单题输入。批处理入口独立，默认并发 1。 |
| [5. 监控和用量](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi) · [metrics](examples/metrics/README.md) | **主流程通过** | 只有 Team 当前值和一天用量 | 账号与 Team 当前值 → 五组趋势 → 六组累计用量，逐项输出维度与序列 | 控制台调试参数映射为 SDK 请求，时间平移到最近窗口。QUERY=all 需完整资源 ID。 |
| [6. 挂载 Skill](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox) · [skill](examples/skill/README.md) | **主流程通过** | 两次写文件，未调用 Agent | 单文件 → 本机目录批量挂载两处 → 初始化 Claude → 显式调用 → 更新引用文件后新会话验证 | 按完整示例由 Claude 验证实际加载。OpenClaw 目录验证写入，独立调用见 OpenClaw 工程。 |
| [7. GitHub Actions](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions) · [actions](examples/actions/README.md) | **仅离线** | 手写手动工作流和自定义标记 | 官方模板建仓 → PAT 和地域配置 → master 或手动触发 → 原版验证 → Summary 与 landing.json → 更新和回滚 | 发布运行在用户生成的 GitHub 仓库。本地入口检查工作流和结果，不自动提交或发布。 |
| [8. Traefik 灰度](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding) · [traffic](examples/traffic/README.md) | **主流程通过** | 固定 3∶1，仅采样 12 次 | v1 → Traefik → 独立基线 → v2 → 100/0、70/30、30/70 热加载 → 两轮 Header 定向 | 完整示例六轮各 100 次。使用 SDK 流量令牌，保留校验和。 |
| [9. GHCR](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images) · [ghcr](examples/ghcr/README.md) | **仅离线** | 用 uname 替代文档探针 | 私有鉴权 → CreateTemplate → GetTemplate → 实例 → 90 秒内等待并校验 sandbox-ok → 释放 | 模板保留。构建地域需能拉取 GHCR。 |
| [10. OpenClaw](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image) · [openclaw](examples/openclaw/README.md) | **主流程通过** | 只有本地 CLI 标记 | 注册百炼 → Gateway 与来源 → CLI → Control UI 配对 → 重启 → Managed、Workspace、目录 Skill | 官方模板 v0.1.5 使用 Gateway 执行 CLI 请求，避免与 --local 争用状态目录。CONTROL_DOMAIN 开启浏览器。保留安全模式，不关闭设备认证，不连接外部 Skill 市场。 |
| [11. Claude Code](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1) · [claude](examples/claude/README.md) | **主流程通过** | 只有标记文件 | GitHub 浅克隆 → 编辑和 diff → JSON、JSONL → 恢复会话 → CLAUDE.md → 两类 MCP → 三种 Skill | 实测用 GITHUB_SUBDIR 限定服务目录。npx 从国内镜像启动文件系统 MCP，HTTP_MCP_HOST 使用阿里云服务代替 DeepWiki。缺少主机则跳过 HTTP。 |
| [12. Windows Computer Use](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox) · [windows-notepad](examples/windows-notepad/README.md) | **主流程通过** | 把记事本任务归给入口页 | 市场选择并复制 Windows Base → SDK 启动 → 运行脚本 → 浏览器接管 → 释放 | 此页没有具体脚本，身份和分辨率检查是工程补充。PAUSE_FOR_BROWSER 开启人工操作。 |
| [13. 大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) · [chunks](examples/chunks/README.md) / [oss](examples/oss/README.md) | **两种方案均主流程通过** | 遗漏 OSS 回传，直传用 1 MiB 合成样本 | 方案一分片上传 → 内网 GET → 哈希 → PUT → 客户端读取比对。方案二真实文件 → 25 MiB 顺序写 → 合并 → 校验 → 清理 | 保持原文两条独立方案。OSS 使用 STS 或 AccessKey、V4 签名和独立任务前缀，完成后清理临时对象。 |

## 如何复核

1. 每行从原文打开对应工程，检查准备条件、示例输入和运行入口。子工程使用固定依赖，平台 SDK 统一采用当前工程推荐版本，个别原文的旧版安装命令不直接沿用。
2. 执行 `python verify.py --full`，核对已实现的离线断言。模型、网络、桌面焦点、真实发布与资源计费需要另外验收。
3. 按各工程的第四步运行。原文可选项按需启用，记录跳过原因。用具体产物判定，如记事本保存内容、判分两组用例、发布产物和路由计数。避免以一次进程退出码替代整篇验证。
