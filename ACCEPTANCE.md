---
last_updated: 2026-12-22
---

# 45 个示例的测试结果与验收清单

记录截至 2026-12-22，沙箱使用杭州 Team，模型使用北京百炼业务空间。按[阿里云极速版实践教程](https://help.aliyun.com/zh/agent-sandbox/practical-tutorial/)的顺序标出官网案例，操作顺序见[官方最佳实践索引](TUTORIALS.md)。大文件上传一篇包含两个独立工程。

**官网 13 篇对应 14 个工程，其中 12 个主流程通过，2 个仅离线。** 按文章计，11 篇的指定主流程通过。可选操作的覆盖情况见各行最后一列。

| 范围 | 主流程或业务检查通过 | 部分实测 | 仅离线 | 合计 |
|---|---:|---:|---:|---:|
| 官网实践教程 | 12 | 0 | 2 | 14 |
| 补充工程 | 31 | 0 | 0 | 31 |
| 合计 | 43 | 0 | 2 | 45 |

- **离线检查 45/45 通过。** 独立目录执行入口、完整离线集成检查和解压包检查均通过。复用了本机 Python 3.12 环境，未逐个重新下载依赖。
- **16 个模型工程均调用了真实百炼。** 11 个图表工程关闭回放，另有 Skill、Claude Code、OpenClaw、Codex 和 SWE。Chat Completions、Messages 和 Responses 均收到真实响应。完整业务结果按行记录。
- **通过项中有 15 个共享实例。** 这些工程沿用此前的云上业务检查，本次未重复创建实例。另 2 个此前使用独立实例。所有通过数都只覆盖对应行中已验证的步骤。
- 本轮新增验证覆盖 5 个官网工程、11 个图表工程、Codex、浏览器和 Base 构建。另补测了迁移案例的 Team 模板读写和快照恢复。其余沿用前几轮记录。

## 官网实践教程 · 14 个工程

点击原文查看官方流程，点击工程名进入独立操作手册。

| 官网原文 | 工程 | 状态 | 已验证 | 尚未覆盖或补测条件 |
|---|---|---|---|---|
| [1. E2B 迁移](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b) | [lifecycle](examples/lifecycle/README.md) | **主流程通过** | 内置模板的创建和重连已通过。杭州又用 Team 里的 Code Interpreter 副本验证跨连接读写、实例 ID 和 `session-ok`。 | 另用临时快照恢复并读回原文件。副本路径单独复验，未重复运行内置模板。 |
| [2. Linux 桌面](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide) | [linux-desktop](examples/linux-desktop/README.md) | **主流程通过** | 复用已有 Desktop 模板，键鼠输入、Chrome 窗口标题与截图通过。部分网页样式未加载。 | 未自建模板。浏览器只读、接管和交还需绑定域名后实测。 |
| [3. Windows 迁移](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide) | [windows-screen](examples/windows-screen/README.md) | **主流程通过** | 核对用户、会话、前台焦点，记事本粘贴并保存中文和特殊字符。回读与截图一致。 | 未实测 noVNC 接管、按快照创建及轮换。 |
| [4. SWE Agent](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent) | [swe](examples/swe/README.md) | **主流程通过** | 杭州 Team 拉取上海仓库的原题镜像。标准补丁通过，百炼 Agent 28 次调用提交 1,459 字节补丁并生成轨迹。独立实例判分通过，两组测试各 1/1。 | 实测为 moto 7365 单题，未运行整批评测。复测时间上限 600 秒。 |
| [5. 监控和用量](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi) | [metrics](examples/metrics/README.md) | **主流程通过** | 杭州 `QUERY=all` 请求 13/13 成功，含 7 组监控和 6 组用量。新建快照对应查询返回空分组。 | 若要核对实际用量数值，需使用查询时间窗内已有用量的快照。空分组不等于用量为零。 |
| [6. 挂载 Skill](https://help.aliyun.com/zh/agent-sandbox/mount-skill-for-agent-in-sandbox) | [skill](examples/skill/README.md) | **主流程通过** | 两处目录共 4 个文件逐字节一致。真实百炼驱动 Claude Code，首次返回 `REVIEW_V1`，更新后新会话返回 `REVIEW_V2`。 | 本例的 OpenClaw 路径只验证文件挂载。其 CLI 调用见第 10 项。 |
| [7. GitHub Actions](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions) | [actions](examples/actions/README.md) | **仅离线** | 已检查官方仓库工作流和 `landing.json` 结构。 | 缺可用于发布的 GitHub 仓库、Actions Secrets 和可访问 GHCR 的运行地域配置。需验证发布、产物、更新与回滚。 |
| [8. Traefik 灰度](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding) | [traffic](examples/traffic/README.md) | **主流程通过** | 真实实例六轮各 100 次，v1 命中数依次为 100、100、70、30、100、0。权重热加载和 Header 定向均通过。 | 实测模板为 `code-interpreter-v1`，未验证目标 Team 的 `base` 别名。 |
| [9. GHCR](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images) | [ghcr](examples/ghcr/README.md) | **仅离线** | 已离线检查私有镜像格式、SDK 请求和就绪探针。 | 未提供 `SOURCE_IMAGE`、`GHCR_USERNAME`、`GHCR_PASSWORD`。需要实际私有包、拉取权限与能访问 GHCR 的构建地域。 |
| [10. OpenClaw](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image) | [openclaw](examples/openclaw/README.md) | **主流程通过** | 真实百炼回答 2+2，Gateway 启停和重启通过。完成 Managed、Workspace 和多文件 Skill 调用，返回 `OPENCLAW_FILE_LOADED`。 | 未配置绑定域名，未测试 Control UI 配对和浏览器交互。 |
| [11. Claude Code](https://help.aliyun.com/zh/agent-sandbox/claude-code-custom-image-1) | [claude](examples/claude/README.md) | **主流程通过** | 用公开 `golang/example` 的 `helloserver` 子目录跑通百炼改码与非空补丁、JSON、JSONL、恢复会话、文件系统 MCP 与多文件 Skill 校验。 | 整仓首次执行超时。私有仓库和可选 HTTP MCP 未测，需要目标仓库的只读授权及可信服务地址。 |
| [12. Windows Computer Use](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox) | [windows-notepad](examples/windows-notepad/README.md) | **主流程通过** | 用已有 Windows Base 模板启动，读取用户、Session、屏幕位置和尺寸。 | 未重新复制市场模板，未人工接管。记事本输入在第 3 项验证。 |
| [13. 大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) | [oss](examples/oss/README.md) | **主流程通过** | 11 MiB 文件经私有 Bucket 分片上传，内网下载、SHA-256 校验、签名回传与读回通过，临时对象和桶已清理。 | 使用 AccessKey 和 V4 签名。STS 仅做离线检查。 |
| [13. 大文件上传](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox) | [chunks](examples/chunks/README.md) | **主流程通过** | 真实 26 MiB 文件按 25 MiB 分为两块，远端合并后 SHA-256 与本地一致。 | 新版空文件分支已做离线检查，未按新版在云上复跑该边界。 |

## 补充示例 · 31 个工程

### 3 个本轮补齐的独立实例测试

| 工程 | 操作手册 | 已验证 | 备注 |
|---|---|---|---|
| codex | [用 Codex CLI 执行一次任务](examples/codex/README.md) | 杭州 Codex v0.1.5 通过北京百炼 Responses 完成只读任务，返回 `marker verified`。 | 使用临时 CODEX_HOME，未验证用户自带插件。 |
| browser | [用 Playwright 检查远程浏览器](examples/browser/README.md) | 杭州二代 Desktop v0.1.5 启动 Chrome，带鉴权的 CDP 连接成功，实际点击并在截图中确认 Done。 | 实测 `DESKTOP_CHROME=1`。Team 中未找到 browser 模板，原生 3000 端口分支仍待验证。 |
| build | [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 用阿里云 SDK 创建杭州二代 Base 模板，等待 ready 后在新实例读取 `baked`。 | 验证实例已释放，本次新建模板已删除并复查。 |

### 11 个真实模型绘图工程

设置 REPLAY=0，逐项调用百炼并在关闭互联网出站的独立沙箱中运行生成代码。11 张 PNG 均已下载、解码并检查画面非空，程序同时核对以下答案。vision 还将图片交给百炼复核，ml-plan 先生成计划再请求代码。未逐张人工验收排版与图例。

| 工程 | 操作手册 | 状态 | 实测验收值 |
|---|---|---|---|
| `temperature` | [用工具调用分析气温](examples/temperature/README.md) | 百炼实测通过 | 9 |
| `temperature-code` | [解析模型代码块并计算均温](examples/temperature-code/README.md) | 百炼实测通过 | 18 |
| `monte-carlo` | [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | 百炼实测通过 | 接近 3.14 的值（误差小于 0.05） |
| `distribution` | [生成频次分布直方图](examples/distribution/README.md) | 百炼实测通过 | 3 |
| `surface` | [绘制三维曲面](examples/surface/README.md) | 百炼实测通过 | 8 |
| `regression` | [从样本拟合直线](examples/regression/README.md) | 百炼实测通过 | 3 |
| `dataset` | [上传销售数据再调用分析工具](examples/dataset/README.md) | 百炼实测通过 | 16 |
| `vision` | [把沙箱图表交给视觉模型复核](examples/vision/README.md) | 百炼实测通过 | B |
| `ml-plan` | [分开规划和执行一次预测](examples/ml-plan/README.md) | 百炼实测通过 | 1500 |
| `listings` | [从离线房源样本计算分区价格](examples/listings/README.md) | 百炼实测通过 | 110 |
| `topics` | [从已保存的页面标签绘图](examples/topics/README.md) | 百炼实测通过 | travel |

### 17 个沿用前期云上结果的工程

前 15 个共享 `code-interpreter-v1`，未逐项验证独立创建、网络策略和释放。最后 2 个在独立沙箱运行。切换到自己复制的模板后，仍需按各自 README 验证依赖和权限。

| 工程 | 操作手册 | 测试方式 | 验收点 |
|---|---|---|---|
| `commands` | [执行命令并检查标准输出](examples/commands/README.md) | 共享实例通过 | 退出码为 0，输出与输入完全一致。可换成含空格的文本复验 |
| `files` | [让文件工具读回多行输入](examples/files/README.md) | 共享实例通过 | 两次文字相同，远端字节数与本地 UTF-8 编码长度一致 |
| `baseline` | [核验模板内的执行工具](examples/baseline/README.md) | 共享实例通过 | 按顺序打印三个工具的路径，最后输出 42。可将模板变量换成自己的候选 ID |
| `hello` | [运行 Python 并列出临时目录](examples/hello/README.md) | 共享实例通过 | 终端显示 `hello cookbook.txt`，返回值不符时脚本会失败 |
| `session` | [在同一个内核中分步分析](examples/session/README.md) | 共享实例通过 | 依次得到 3 和 60 20。换新实例后要重新初始化变量 |
| `feedback` | [按标签汇总反馈文件](examples/feedback/README.md) | 共享实例通过 | slow 出现 2 次，ok 出现 1 次，顺序不影响判断 |
| `batch` | [分段读取文本并合并统计](examples/batch/README.md) | 共享实例通过 | 三批分别计数 50、50 和 25，最后出现 125。可通过改变分段边界复验 |
| `statistics` | [将描述统计封装成工具](examples/statistics/README.md) | 共享实例通过 | 终端显示 `28 5`，返回值不符时脚本会失败 |
| `fibonacci` | [在沙箱内验证递推算法](examples/fibonacci/README.md) | 共享实例通过 | 终端显示 `6765`，返回值不符时脚本会失败 |
| `ledger` | [回放合成订单状态变更](examples/ledger/README.md) | 共享实例通过 | 最终余额为 70，重复事件没有再次扣款，整个过程不接触真实订单 |
| `workspace` | [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 共享实例通过 | 测试脚本导入本次写入的模块，并输出 passed。示例仅覆盖同步和执行 |
| `worker` | [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 共享实例通过 | 输出 accepted 和 duplicate，结果文件只有一行。这里只保证单实例演示，未连接外部事件源 |
| `checkpoint` | [连接后从检查点继续执行](examples/checkpoint/README.md) | 共享实例通过 | 出现 resumed 2 total 10。文件只在本次实例内有效，终止后不能恢复 |
| `compare` | [对比两种解法的正确性](examples/compare/README.md) | 共享实例通过 | 末尾出现 2 rounds passed。这里只比较输出，不用同机测时做性能承诺 |
| `reward` | [为候选答案计算奖励](examples/reward/README.md) | 共享实例通过 | 终端显示 `3 0`，返回值不符时脚本会失败 |
| `mcp` | [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 独立实例通过 | 显示 read_note 和 note-ok。只暴露一个无参数工具，客户端不能指定路径或执行命令 |
| `proxy` | [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | 独立实例通过 | Host 为 demo.local 时收到 preview，其他 Host 被本地拒绝。进程随即关闭监听 |

## 验收步骤

- [ ] 将压缩包解压到新目录，进入含 `verify.py` 的仓库根目录，执行 `python3 verify.py`，确认地图、验收表、README、源码和配置样例齐全。
- [ ] 在独立环境执行 `python -m pip install -r verify-requirements.txt`，执行 `python verify.py --full`。检查接入点不匹配、凭证缺失、配置覆盖、异常清理、模板请求和模型返回解析。
- [ ] 任取子目录单独复制，安装该目录 requirements.txt，执行 `python main.py`。不提供凭证也应看到 OFFLINE OK。
- [ ] 在根 .env 设置地域与沙箱 API Key，按[命令示例](examples/commands/README.md)准备 Base Runtime，在 `examples/commands/.env` 填写 `BASE_TEMPLATE` 并覆盖 `GREETING`。执行该例 `python main.py --preflight` 后再执行 `python main.py --run`。
- [ ] 按上表逐项确认案例的业务输出和产物。选择固定脚本的模型案例设置 REPLAY=1，正式验收模型协议时改回 0 并准备对应服务。SWE 的模型模式另设 USE_MODEL=1。
- [ ] 核对 Released、PASS 及控制台实例状态。模板、GHCR 镜像、OSS 历史版本和本机 output 需按案例说明分别处理。
- [ ] 若要把未实测项目升级为通过，请记录日期、地域、模板种类、失败步骤与清理结果。不要记录凭证或带签名链接。

## 本轮验证条件与清理

- 百炼凭证由本机忽略的配置文件加载，未写入受版本控制的示例或交付压缩包。运行自己的副本时请先核对[服务依赖](SERVICES.md)。原 Playground 入口见[迁移对照表](MIGRATION.md)。
- SWE 使用原文上海镜像，在杭州构建并运行。直接改写镜像地域得到 MANIFEST_UNKNOWN。第一次限制为 28 步时未交卷，恢复教程的 250 步上限、设置 600 秒验证时限后通过。轨迹、补丁只在隔离测试目录核验，未收录到包中。
- OpenClaw v0.1.5 已启动 Gateway 时，原文的本地模式发生冲突。改由 CLI 连接同一 Gateway，初始化、启动、重启和调用使用相同随机令牌。保留设备认证。
- 当前杭州 Team 未查到绑定域名。Linux 桌面流与 OpenClaw 浏览器配对需先绑定自有域名。Windows 的 noVNC 和快照分支仍需单独验证。监控用的临时快照来自无凭证的 Linux 解释器实例。
- 未发布到 GitHub，未创建或推送 GHCR 镜像。杭州能拉取上海公开 SWE 镜像，不足以证实可拉取 GHCR 私有包。
- 最终只读复查杭州 Team，实例和快照均为 0，原有 8 个模板均为 ready。临时构建模板及临时测试 Key 均已清理，仅保留原有的 1 个 inactive Key。

## 早期复验与清理记录

- 早期补测复用杭州 Team 中已就绪的 Claude Code、OpenClaw 和 Windows Base 模板。5 个独立 build.py 的只读查询均命中。分页、同名保护、构建请求和等待就绪分支通过离线测试。未重新复制或创建持久模板。
- 补测共用 10 台短时实例，含连接失败后的复测。全部收到释放成功响应。4 批临时 Key 均已禁用、删除，清单与各批开始时一致。临时私有 OSS Bucket 已清空，删除后复查返回 NoSuchBucket。
- 公开仓库首次克隆超时，复测成功。Claude Code 模板使用 Node 20，未预装文件系统 MCP。改为 npx 从国内镜像安装兼容的 1.0.0，实测 claude mcp list 显示 Connected。OpenClaw 改为核对现有认证设置，关闭安全校验时拒绝运行。

### 前一轮教程复验记录

- 2026-12-22 分两批顺序创建 6 个短时实例，全部确认释放。两批临时 Key 都已禁用、删除并复查清单。未改已有 Key。
- 首次直传分块过小，首次 Linux 截图只看到空白页。修复后各单独重测一次，修复通过后更新表格。
- SWE 已用公开 Issue 和 PR 生成真实单题文件，业务和测试补丁均对指定基线通过 git apply --check。已在独立环境安装 v2.4.6-fc.1，完成依赖检查和真实 Agent 配置加载。Actions 已对官方仓库执行本地预检。当时仅完成本地预检。本轮 SWE 单题结果见第 4 项。
- 监控 13 组 SDK 请求与官网示例逐项对照，除将日期平移到最近时段外，请求字段、分组及时间跨度匹配。浏览器接管页面已用模拟数据检查本机路由、禁用缓存和跨域拒绝。真实 WebSocket 转发未验证。
