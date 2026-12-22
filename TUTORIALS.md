---
last_updated: 2026-12-22
---

# 官方最佳实践索引

按[阿里云智能体沙箱极速版实践教程](https://help.aliyun.com/zh/agent-sandbox/practical-tutorial/)的顺序查找示例。左列打开官网原文，中列进入可独立运行的工程。13 篇教程对应 14 个工程，其中大文件上传的两种方案可分别运行。

| 官网原文 | 独立示例 | 操作流程 |
|---|---|---|
| [1. E2B 迁移](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b) | [lifecycle](examples/lifecycle/README.md) | 用内置模板创建实例，查询并重连，跨连接读写文件，最后释放。可再用已有的自定义模板复验。 |
| [2. Linux 桌面](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide) | [linux-desktop](examples/linux-desktop/README.md) | 用 Desktop SDK 构建或复用桌面，操作 Chrome、读取窗口信息并截图。绑定域名后可体验只读、接管和交还。 |
| [3. Windows 迁移](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide) | [windows-screen](examples/windows-screen/README.md) | 检查身份、会话和窗口焦点，在记事本中粘贴、保存并回读文本。可继续体验 noVNC 和快照恢复。 |
| [4. SWE Agent](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent) | [swe](examples/swe/README.md) | 用标准补丁验证题目环境，让 Agent 生成补丁和轨迹，再在新实例中按基线和测试补丁判分。 |
| [5. 监控和用量](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi) | [metrics](examples/metrics/README.md) | 读取账号和 Team 当前值，查询五组趋势和六组累计用量，逐项查看维度与数据序列。 |
| [6. 挂载 Skill](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox) | [skill](examples/skill/README.md) | 从单文件写入到目录批量挂载，调用 Claude Code 并更新引用文件，在新会话中检查新规则。 |
| [7. GitHub Actions](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions) | [actions](examples/actions/README.md) | 从发布工作流模板建仓，配置凭证并触发发布，核对 Summary 和 `landing.json`，练习更新和回滚。 |
| [8. Traefik 灰度](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding) | [traffic](examples/traffic/README.md) | 启动 v1 和 Traefik，建立基线后加入 v2，热更新三组流量权重，再按请求头定向转发。 |
| [9. GHCR](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images) | [ghcr](examples/ghcr/README.md) | 用私有镜像凭证创建模板，等待就绪，启动沙箱并检查 `sandbox-ok`，最后释放实例。 |
| [10. OpenClaw](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image) | [openclaw](examples/openclaw/README.md) | 配置百炼和 Gateway，通过 CLI 调用，按需在 Control UI 配对，重启后分别加载三种 Skill。 |
| [11. Claude Code](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1) | [claude](examples/claude/README.md) | 浅克隆仓库，编辑并导出差异，读取 JSON 和 JSONL，恢复会话，再使用 MCP 和 Skill。 |
| [12. Windows Computer Use](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox) | [windows-notepad](examples/windows-notepad/README.md) | 从模板市场复制 Windows Base，用 SDK 启动桌面并执行脚本，可在释放前通过浏览器接管。 |
| [13. 大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) | [oss](examples/oss/README.md) / [chunks](examples/chunks/README.md) | 方案一用 OSS 中转，校验内网下载和回传结果。方案二按 25 MiB 顺序写入沙箱，合并并校验后清理。 |

查看全部示例请返回[案例地图](README.md)。各流程的实测范围和待验证项见[验收清单](ACCEPTANCE.md)。
