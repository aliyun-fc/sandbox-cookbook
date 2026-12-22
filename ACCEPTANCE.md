---
last_updated: 2026-12-22
---

# Cookbook 验收清单

范围为 45 个独立 Python 工程。线上环境为阿里云杭州地域，测试日期为 2026-12-22。下表记录实际执行边界，重验时请以自己 Team 的模板、配额和网络为准。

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
- [x] 本地检查 15 个模型入口的北京公共域名与业务空间专属域名，使用模拟响应检查协议与参数。测试不消费百炼额度。
- [x] 离线构造 GHCR 私有镜像拉取请求，解析 GitHub Actions YAML，检查手动触发、发布顺序和读写凭证分离。
- [ ] 提供北京百炼凭证后，以 REPLAY=0 验证 11 个绘图工程，用 USE_MODEL=1 验证 SWE。另用三个 CLI 模板验证模型响应与网络策略。
- [ ] 在可访问 GHCR 的地域验证私有镜像拉取和 GitHub Actions 发布，核对包可见性、模板 ID 与实例释放。
- [ ] 在具备资源的 Team 上复测 OSS、监控、浏览器及 Windows 工程。Traefik 新增的出站限制也需复测。

## 改造前的线上基线

下表的已通过业务链路沿用首次验收记录。国内接入改造后只做了离线校验，旧结论不能视作百炼、镜像发布或新出网规则的实测结果。

- 45 个目录单独复制到临时目录后执行离线入口均通过。共用本机 Python 3.12 验证环境，监控使用单独的 1.6.0 SDK，模板使用 1.2.3。没有为每个目录从零重复下载依赖。
- 34 个案例在真实沙箱执行过业务步骤。其中 23 个验证了无模型调用的流程，包括 SWE 固定补丁；另 11 个使用 sample.py 在云端计算、绘图和下载。11 张 PNG 均检查文件完整性和非空画面。未调用真实模型，未验证视觉理解、规划模型或真实工具选择。
- 其余 11 个案例包括 1 个受服务开通状态阻塞的监控工程，以及 10 个需要外部服务、专用环境或持久资源的工程。没有发布镜像、开通监控或创建持久模板。
- 为降低消耗，纯计算和文件流程按批复用内置 code-interpreter-v1，重连、桌面、代理、MCP、灰度使用独立实例。复用只验证业务函数，未为这些条目逐一创建独立实例。含排错复测共 10 台短时沙箱，均收到释放成功响应。每批临时 Key 已禁用、删除，清单复查与批次启动前一致。未修改已有 Key。
- 故障复测包括 Traefik 文件格式、两段解释器程序缩进、验收工具的项目路径和跨用户清理。修复后对应步骤均通过。监控与用量均返回 MonitoringServiceNotOpened，需先按官方文档确认 Prometheus 或 SLS 开通条件。

## 逐项复验

| 工程与操作手册 | 业务验收点 | 线上或构建结果 |
|---|---|---|
| [从 E2B 迁移并重连实例](examples/lifecycle/README.md) | 两次 ID 相同，第二次连接读出 session-ok。只释放一次 | 创建、查询、重连、释放通过 |
| [执行命令并检查标准输出](examples/commands/README.md) | 退出码为 0，输出与输入完全一致。可换成含空格的文本复验 | 共享实例业务检查通过 |
| [让文件工具读回多行输入](examples/files/README.md) | 两次文字相同，远端字节数与本地 UTF-8 编码长度一致 | 共享实例业务检查通过 |
| [核验模板内的执行工具](examples/baseline/README.md) | 按顺序打印三个工具的路径，最后输出 42。可将模板变量换成自己的候选 ID | 共享实例业务检查通过 |
| [运行 Python 并列出临时目录](examples/hello/README.md) | 终端显示 `hello cookbook.txt`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [在同一个内核中分步分析](examples/session/README.md) | 依次得到 3 和 60 20。换新实例后要重新初始化变量 | 共享实例业务检查通过 |
| [按块传输并校验文件](examples/chunks/README.md) | 默认出现 chunks 3 和 digest matched。空文件也能通过，换成本地路径时先检查实例磁盘至少能放两份数据 | 共享实例业务检查通过 |
| [用私有 OSS 对象中转输入文件](examples/oss/README.md) | 出现 digest matched 和 object deleted，控制台检查指定前缀下没有本次对象 | 待提供私有 Bucket 和授权 STS |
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
| [向 Agent 安装并更新 Skill](examples/skill/README.md) | 依次出现 v1、v2。只验证文件发布，已启动的 Agent 要另开会话检查发现行为 | 共享实例业务检查通过 |
| [把项目同步到临时工作区并执行测试](examples/workspace/README.md) | 测试脚本导入本次写入的模块，并输出 passed。示例仅覆盖同步和执行 | 共享实例业务检查通过 |
| [在隔离目录处理任务并防止重复消费](examples/worker/README.md) | 输出 accepted 和 duplicate，结果文件只有一行。这里只保证单实例演示，未连接外部事件源 | 共享实例业务检查通过 |
| [连接后从检查点继续执行](examples/checkpoint/README.md) | 出现 resumed 2 total 10。文件只在本次实例内有效，终止后不能恢复 | 共享实例业务检查通过 |
| [对比两种解法的正确性](examples/compare/README.md) | 末尾出现 2 rounds passed。这里只比较输出，不用同机测时做性能承诺 | 共享实例业务检查通过 |
| [为候选答案计算奖励](examples/reward/README.md) | 终端显示 `3 0`，返回值不符时脚本会失败 | 共享实例业务检查通过 |
| [修复一个缺陷并独立判分](examples/swe/README.md) | 先出现 red，接着输出通过的测试数和 output/fix.patch。查看补丁，确认只改了 calc.py | 固定补丁通过，未调用模型 |
| [用本地 MCP 服务连接沙箱文件工具](examples/mcp/README.md) | 显示 read_note 和 note-ok。只暴露一个无参数工具，客户端不能指定路径或执行命令 | 本地 MCP 发现与调用通过 |
| [Claude Code 生成并回读文件](examples/claude/README.md) | 输出 marker verified。脚本只检查约定标记，不打印完整模型回复 | 待提供 CLI 模板及百炼授权 |
| [用 Codex CLI 执行一次任务](examples/codex/README.md) | 输出 marker verified。脚本只检查约定标记，不打印完整模型回复 | 待提供 CLI 模板及百炼授权 |
| [在沙箱里调用 OpenClaw 本地 Agent](examples/openclaw/README.md) | 输出 marker verified。脚本只检查约定标记，不打印完整模型回复 | 待提供已初始化的 Agent 模板及百炼授权 |
| [用 Playwright 检查远程浏览器](examples/browser/README.md) | 按钮文字从 Start 变为 Done，截图中可以看到 Done | 待提供 CDP 模板与连接路径 |
| [迁移 Linux 桌面操作](examples/linux-desktop/README.md) | 坐标与屏幕中心相差不超过 2 像素。打开 screen.png 查看桌面和指针 | 指针定位及截图通过 |
| [迁移 Windows 桌面的屏幕查询](examples/windows-screen/README.md) | 终端给出宽度和高度，例如 1280x720，实际值随模板而变 | 待提供 Windows Base |
| [在 Windows 操作记事本并截图](examples/windows-notepad/README.md) | 终端给出分辨率，打开本机 screen.png 人工确认记事本内显示 sandbox desktop | 待提供 Windows Base 与记事本 |
| [让本地测试域名访问沙箱 HTTP 页面](examples/proxy/README.md) | Host 为 demo.local 时收到 preview，其他 Host 被本地拒绝。进程随即关闭监听 | 代理及 Host 检查通过 |
| [用 Traefik 做定向与加权灰度](examples/traffic/README.md) | 定向请求分别返回 v1 和 v2。普通请求返回两个版本及计数，短样本不要求严格等于 3:1 | 定向与加权路由通过 |
| [用阿里云 SDK 构建 Base 模板](examples/build/README.md) | 输出 template 和新 ID，状态达到 ready，读到 baked 标记。记下 ID 以便复用或清理 | 请求构造通过，未创建持久模板 |
| [从 GHCR 私有镜像构建 Sandbox 模板](examples/ghcr/README.md) | 输出 template 和新 ID，状态达到 ready，运行 Linux 命令成功。记下 ID 以便复用或清理 | 请求构造通过，未拉取私有镜像 |
| [用 GitHub Actions 发布 Sandbox 模板](examples/actions/README.md) | 输出 template 和新 ID，状态达到 ready，读到 published 标记。记下 ID 以便复用或清理 | GitHub Actions 配置解析通过，未实际发布 |
| [查询当前指标与过去一天用量](examples/metrics/README.md) | 先打印各指标名、单位与最近的点，再输出聚合组数和累计值。空序列表示该窗口无返回数据，不能当成零 | 两接口均返回 MonitoringServiceNotOpened |
