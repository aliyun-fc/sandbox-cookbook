---
last_updated: 2026-12-22
---

# Cookbook 验收清单

范围为 45 个独立 Python 工程。[13 篇原文的对照表](TUTORIALS.md)列出本次修改。历史线上环境为阿里云杭州地域，测试日期为 2026-12-22。下表记录实际执行边界，重验时请以自己 Team 的模板、配额和网络为准。

## 验收步骤

- [ ] 将压缩包解压到新目录，执行 `python3 verify.py`，确认地图、验收表、README、源码和配置样例齐全。
- [ ] 在独立环境安装 verify-requirements.txt，执行 `python verify.py --full`。检查接入点不匹配、凭证缺失、配置覆盖、异常清理、模板请求和模型返回解析。
- [ ] 任取子目录单独复制，安装该目录 requirements.txt，执行 `python main.py`。不提供凭证也应看到 OFFLINE OK。
- [ ] 在根 .env 设置地域与沙箱 API Key，再在 commands/.env（位于 examples 下）覆盖 GREETING。执行该例 `python main.py --preflight` 后再执行 `python main.py --run`。
- [ ] 按下表逐项确认案例的业务输出和产物。选择固定脚本的模型案例设置 REPLAY=1，正式验收模型协议时改回 0 并准备对应服务。SWE 的模型模式另设 USE_MODEL=1。
- [ ] 核对 Released、PASS 及控制台实例状态。模板、GHCR 镜像、OSS 历史版本和本机 output 需按案例说明分别处理。
- [ ] 若要把未实测项目升级为通过，请记录日期、地域、模板种类、失败步骤与清理结果。不要记录凭证或带签名链接。

## 国内接入改造验收

- [x] 45 个工程逐项核对模型接口、镜像仓库、安装源和网络访问，参见[服务依赖清单](SERVICES.md)。
- [x] 本地检查 16 个模型入口的北京公共域名与业务空间域名。未使用真实模型额度。
- [x] 构造 GHCR 请求并模拟就绪探针，核对官方 Actions 仓库文件及 landing.json 结构，检查监控参数、两条文件传输路径与 SWE 判分顺序。
- [ ] 提供北京百炼凭证后，以 REPLAY=0 验证 11 个绘图工程，用 USE_MODEL=1 验证 SWE。另用三个 CLI 模板验证四个客户端案例的模型响应、Skill 加载与网络策略。
- [ ] 在可访问 GHCR 的地域验证私有镜像拉取和 GitHub Actions 发布，核对包可见性、模板 ID 与实例释放。
- [ ] 补测快照用量、桌面浏览器接管、快照复用与自定义模板创建。

## 历史线上基线（不计入本轮教程通过数）

以下为首次验收时的环境和结果。新版教程的线上复验单独记录在下节。

- 45 个目录单独复制到临时目录后执行离线入口均通过。共用本机 Python 3.12 验证环境，监控使用单独的 1.6.0 SDK，模板使用 1.2.3。没有为每个目录从零重复下载依赖。
- 34 个案例在真实沙箱执行过业务步骤。其中 23 个验证了无模型调用的流程，包括 SWE 固定补丁。另 11 个使用 sample.py 在云端计算、绘图和下载。11 张 PNG 均检查文件完整性和非空画面。未调用真实模型，未验证视觉理解、规划模型或真实工具选择。
- 其余 11 个案例包括 1 个受服务开通状态阻塞的监控工程，以及 10 个需要外部服务、专用环境或持久资源的工程。没有发布镜像、开通监控或创建持久模板。
- 为降低消耗，纯计算和文件流程按批复用内置 code-interpreter-v1，重连、桌面、代理、MCP、灰度使用独立实例。复用只验证业务函数，未为这些条目逐一创建独立实例。含排错复测共 10 台短时沙箱，均收到释放成功响应。每批临时 Key 已禁用、删除，清单复查与批次启动前一致。未修改已有 Key。
- 故障复测包括 Traefik 文件格式、两段解释器程序缩进、验收工具的项目路径和跨用户清理。修复后对应步骤均通过。监控与用量均返回 MonitoringServiceNotOpened，需先按官方文档确认 Prometheus 或 SLS 开通条件。

## 逐项复验

13 篇原文对应 14 个工程。按新版在杭州复验的结果如下。每个工程的可选分支单独列在表中，不能从主流程推断整篇已跑通。另 31 个补充案例沿用历史验证范围。

- 7 个工程的指定主流程通过，涵盖 lifecycle、linux-desktop、windows-screen、windows-notepad、chunks、oss 和 traffic。
- 4 个工程完成部分实测。Claude Code、Skill 和 OpenClaw 缺少北京百炼凭证。监控与用量 13 组中 12 组请求成功，返回空序列或空分组时不推断有实际用量。当前 Team 未查到可用快照。
- 3 个工程尚未完成云上运行。SWE 需要上海评测环境。GHCR 和 Actions 需要有权访问的 GitHub 资源、凭证及可访问 GHCR 的创建地域。当前账号在上海和香港都未查到 Team。
- 本次补测沿用杭州 Team 中与[镜像速查表](README.md)一致的 ready 模板。5 个独立 build.py 的只读查询均命中。分页、同名保护、构建请求和等待就绪分支通过离线测试。未重新复制或创建持久模板。
- 补测共用 10 台短时实例，含连接失败后的复测。全部收到释放成功响应。4 批临时 Key 均已禁用、删除，清单与各批开始时一致。临时私有 OSS Bucket 已清空，删除后复查返回 NoSuchBucket。
- 公开仓库首次克隆超时，复测成功。Claude Code 模板使用 Node 20，未预装文件系统 MCP。改为 npx 从国内镜像安装兼容的 1.0.0，实测 claude mcp list 显示 Connected。OpenClaw 改为核对现有认证设置，关闭安全校验时拒绝运行。

### 前一轮教程复验记录

- 2026-12-22 分两批顺序创建 6 个短时实例，全部确认释放。两批临时 Key 都已禁用、删除并复查清单。未改已有 Key。
- 首次直传分块过小，首次 Linux 截图只看到空白页。修复后各单独重测一次，下表只列最终结果。
- SWE 已用公开 Issue 和 PR 生成真实单题文件，业务和测试补丁均对指定基线通过 git apply --check。已在独立环境安装 v2.4.6-fc.1，完成依赖检查和真实 Agent 配置加载。Actions 已对官方仓库执行本地预检。均未创建持久资源或调用模型。
- 监控 13 组 SDK 请求与官网示例逐项对照，除将日期平移到最近时段外，请求字段、分组及时间跨度匹配。浏览器接管页面已用模拟数据检查本机路由、禁用缓存和跨域拒绝。真实 WebSocket 转发未验证。

### 当前逐项结果

| 工程与操作手册 | 业务验收点 | 线上或构建结果 |
|---|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | 同一个 ID 上出现 session-ok，随后 Released。配置了另一模板时，两轮都要成功。 | 内置模板查询、重连、命令、文件和释放通过。自定义模板分支未测 |
| [执行命令并检查标准输出](examples/commands/README.md) | 退出码为 0，输出与输入完全一致。可换成含空格的文本复验 | 共享实例业务检查通过 |
| [让文件工具读回多行输入](examples/files/README.md) | 两次文字相同，远端字节数与本地 UTF-8 编码长度一致 | 共享实例业务检查通过 |
| [核验模板内的执行工具](examples/baseline/README.md) | 按顺序打印三个工具的路径，最后输出 42。可将模板变量换成自己的候选 ID | 共享实例业务检查通过 |
| [运行 Python 并列出临时目录](examples/hello/README.md) | 终端显示 `hello cookbook.txt`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [在同一个内核中分步分析](examples/session/README.md) | 依次得到 3 和 60 20。换新实例后要重新初始化变量 | 共享实例业务检查通过 |
| [按 25 MiB 分块直传并校验文件](examples/chunks/README.md) | 输出目标路径、分块数和一致的 SHA-256。空文件为 0 块，26 MiB 为 2 块，合并成功后删除临时分块。 | 实传 26 MiB，分为两块，SHA-256 一致 |
| [通过 OSS 中转并回传校验结果](examples/oss/README.md) | 看到 result verified 和 transfer objects deleted。前者表示从 OSS 读回的校验值匹配本机，后者表示本次两个对象已请求删除。 | 杭州临时私有 Bucket 以 AccessKey 和 V4 签名实测 11 MiB，分片上传、内网取回、签名回传、摘要核对和清理通过。STS 仅离线验证 |
| [按标签汇总反馈文件](examples/feedback/README.md) | slow 出现 2 次，ok 出现 1 次，顺序不影响判断 | 共享实例业务检查通过 |
| [分段读取文本并合并统计](examples/batch/README.md) | 三批分别计数 50、50 和 25，最后出现 125。可通过改变分段边界复验 | 共享实例业务检查通过 |
| [将描述统计封装成工具](examples/statistics/README.md) | 终端显示 `28 5`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [在沙箱内验证递推算法](examples/fibonacci/README.md) | 终端显示 `6765`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [回放合成订单状态变更](examples/ledger/README.md) | 最终余额为 70，重复事件没有再次扣款，整个过程不接触真实订单 | 共享实例业务检查通过 |
| [用工具调用分析气温](examples/temperature/README.md) | 输出 9 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [解析模型代码块并计算均温](examples/temperature-code/README.md) | 输出 18 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [用蒙特卡洛法估计圆周率](examples/monte-carlo/README.md) | 输出 接近 3.14 的值（误差小于 0.05） 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [生成频次分布直方图](examples/distribution/README.md) | 输出 3 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [绘制三维曲面](examples/surface/README.md) | 输出 8 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [从样本拟合直线](examples/regression/README.md) | 输出 3 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [上传销售数据再调用分析工具](examples/dataset/README.md) | 输出 16 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [把沙箱图表交给视觉模型复核](examples/vision/README.md) | 输出 B 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [分开规划和执行一次预测](examples/ml-plan/README.md) | 输出 1500 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [从离线房源样本计算分区价格](examples/listings/README.md) | 输出 110 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [从已保存的页面标签绘图](examples/topics/README.md) | 输出 travel 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头 | 固定脚本通过，模型未调用 |
| [向 Claude Code 和 OpenClaw 挂载 Skill](examples/skill/README.md) | 两处目录的相对路径与字节一致。第一次调用输出 REVIEW_V1，更新引用文件并新建会话后输出 REVIEW_V2。 | 已向两处真实目录写入并逐字节核对共 4 个文件。两次模型调用未测 |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 测试脚本导入本次写入的模块，并输出 passed。示例仅覆盖同步和执行 | 共享实例业务检查通过 |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 输出 accepted 和 duplicate，结果文件只有一行。这里只保证单实例演示，未连接外部事件源 | 共享实例业务检查通过 |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | 出现 resumed 2 total 10。文件只在本次实例内有效，终止后不能恢复 | 共享实例业务检查通过 |
| [对比两种解法的正确性](examples/compare/README.md) | 末尾出现 2 rounds passed。这里只比较输出，不用同机测时做性能承诺 | 共享实例业务检查通过 |
| [为候选答案计算奖励](examples/reward/README.md) | 终端显示 `3 0`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [用 mini-SWE-agent 修复并判分 moto 7365](examples/swe/README.md) | 标准补丁和待测补丁各得到 resolved 为 true，两组用例分别 1/1。模型模式还要有 out.patch 和 traj.json。仅出现 Gold only 只代表判分器自检。 | 本机数据准备和配置通过。上海无可见 Team，未在线判分。标准补丁自检不依赖模型 |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 显示 read_note 和 note-ok。只暴露一个无参数工具，客户端不能指定路径或执行命令 | 本地 MCP 发现与调用通过 |
| [用 Claude Code 修改 GitHub 仓库并验证 MCP 与 Skill](examples/claude/README.md) | output/changes.patch 含跟踪文件的改动。终端输出 JSON 结果、流式用量及结束事件，随后核对恢复任务、MCP 文件列表和多文件 Skill 标记。 | CLI 2.1.325、公开 GitHub 浅克隆、文件系统 MCP 连接分别实测通过。私库、模型交互和 HTTP MCP 未测 |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 输出 marker verified。脚本只检查约定标记，不打印完整模型回复 | 待提供 CLI 模板及百炼授权 |
| [部署 OpenClaw Gateway 并验证 CLI 与 Skill](examples/openclaw/README.md) | CLI 的算术题返回 4，Gateway 两次就绪。核对变更摘要、接口约定和最后从附属文件读取的 OPENCLAW_FILE_LOADED。浏览器配对单独核对。 | 真实模板使用离线占位值完成初始化，Gateway 启停及重启、Skill 发现通过。未调用模型，未验证浏览器配对 |
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | 按钮文字从 Start 变为 Done，截图中可以看到 Done | 待提供 CDP 模板与连接路径 |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 打印分辨率、光标和 Chrome 窗口几何信息，生成 output/screen.png。启用流时还需人工验证只读和可写窗口。 | 现有模板执行输入、Chrome 标题及截图通过。页面部分样式未加载，构建与接管未测 |
| [迁移 Windows 桌面并验证真实输入](examples/windows-screen/README.md) | 核对 Windows 用户、Session、屏幕宽高。保存后逐字匹配两行中文和订单字符，再生成 output/desktop.png。 | 真实实例通过，回读及截图确认中文和特殊字符。noVNC、快照未测 |
| [从模板市场启动 Windows Computer Use](examples/windows-notepad/README.md) | 输出当前用户、会话、屏幕位置和正数宽高。若需要人工操作，在实例存活时从浏览器验证。 | 真实实例的身份、会话和桌面尺寸检查通过。未人工接管 |
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | Host 为 demo.local 时收到 preview，其他 Host 被本地拒绝。进程随即关闭监听 | 代理及 Host 检查通过 |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | 共六轮，每轮 100 个采样请求。首轮全到 v1，三轮动态权重的 v1 占比偏差不超过 12 个百分点，两个指定版本各自 100 次命中。 | 用 code-interpreter-v1 验证六轮 100 次。v1 分别命中 100、100、70、30、100、0 次 |
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 输出 template 和新 ID，状态达到 ready，读到 baked 标记。记下 ID 以便复用或清理 | 请求构造通过，未创建持久模板 |
| [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 模板进入 ready，返回实例 ID，首次可执行命令时看到 sandbox-ok 和 Released。 | 未提供私有镜像和读包凭证，教程使用的香港地域没有可见 Team |
| [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 在 Actions Summary 和 landing-result 中核对同一组模板、构建、实例、两张 GHCR 镜像及 fce2b-ghcr-ok 1,234,567。 | 本地预检通过。未配置发布仓库及凭证，未推送到 GitHub 或触发工作流 |
| [查询实时指标、趋势与累计资源用量](examples/metrics/README.md) | 依次核对 7 组 GetMetricData 和 6 组 GetResourceUsage。检查维度、单位、点值、累计及分桶，空序列或缺值与显式零值分开记录。 | 7 组监控、5 组用量真实查询成功。缺少快照 ID，snapshot 未执行 |
