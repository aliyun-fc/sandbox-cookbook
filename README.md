---
last_updated: 2026-12-22
---

# 阿里云 Agent Sandbox Cookbook

这里收录了 45 个独立的 Python 示例，帮助你用阿里云智能体沙箱极速版运行代码、处理文件、操作浏览器和桌面，或为 Agent 提供隔离的执行环境。

从下方的案例地图选择一项任务，点击任务名即可查看完整步骤。每个示例目录都包含运行入口、依赖和配置样例，可以单独下载使用。按官方教程查找示例，请看[官方最佳实践索引](TUTORIALS.md)。

## 快速体验

先用内置的 Code Interpreter 启动一个沙箱，重新连接后写入文件，再从原连接读回。这个示例只需要沙箱 API Key，无需构建模板或调用模型。

1. **准备沙箱 API Key。** 在 Agent Sandbox 控制台选择地域，选择或[创建 Team](https://help.aliyun.com/zh/agent-sandbox/create-team)，为该 Team [创建 API Key](https://help.aliyun.com/zh/agent-sandbox/create-api-key-1)。
2. **填写公共配置。** 首次使用时，将仓库根目录的 `.env.example` 复制为 `.env`。已有该文件时直接编辑。下面以杭州为例，请换成自己的地域和密钥。首次体验请留空 `CODE_TEMPLATE`，以免额外创建第二个实例。

   ```dotenv
   SANDBOX_REGION=cn-hangzhou
   E2B_API_KEY=<该 Team 的沙箱 API Key>
   ```

3. **安装依赖。** 使用 Python 3.11 或 3.12，在仓库根目录执行以下命令。Windows PowerShell 下用 `.venv\Scripts\Activate.ps1` 激活虚拟环境。

   ```bash
   cd examples/lifecycle
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

4. **运行示例。** 先执行第一条命令检查本地配置，看到 `CONFIG OK` 后再执行第二条。第二条会创建计费实例，完成后自动释放。

   ```bash
   python main.py --preflight
   python main.py --run
   ```

   看到 `session-ok` 表示两次连接读到了同一份文件。最后确认终端显示 `Released` 和 `PASS`。如果运行中断，请在控制台按实例 ID 确认释放状态。

## 案例地图

首选环境列给出与任务匹配的官方模板名称。需要专用镜像、自定义镜像或只读查询的任务单独标明。

### 首次接入与模板选择

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [重连已有沙箱](examples/lifecycle/README.md) | Code Interpreter | 按实例 ID 重新连接，在新连接中写入文件，再从原连接读回内容，检查会话是否连续。 |
| [执行 Shell 命令](examples/commands/README.md) | Base Runtime | 通过环境变量传入含空格的文本，读取标准输出和退出码，并为命令设置超时。 |
| [读写多行中文文本](examples/files/README.md) | Base Runtime | 把中文和换行符写入远程文件，读回原文并核对 UTF-8 字节数。 |
| [检查模板内的工具](examples/baseline/README.md) | Base Runtime | 检查 Bash、Python 和 Git 的安装路径，再运行一条 Python 表达式，提前发现环境中缺少的工具。 |
| [运行第一段 Python 代码](examples/hello/README.md) | Code Interpreter | 在沙箱的 Python 内核中创建临时文件，再用 pathlib 查找文件并返回文件名。 |
| [跨多次调用复用变量](examples/session/README.md) | Code Interpreter | 先在内核中保存销量数组，再发起第二次调用计算总量和均值，无需重复传入数据。 |

### 文件和数据处理

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [分块直传大文件](examples/chunks/README.md) | Base Runtime | 将本地文件按 25 MiB 切分并依次上传，在沙箱内合并，用 SHA-256 检查文件是否完整。 |
| [通过 OSS 中转大文件](examples/oss/README.md) | Base Runtime | 将文件分片上传至私有桶，让沙箱通过内网下载并回传校验结果。签名链接由本机生成。 |
| [统计反馈标签](examples/feedback/README.md) | Base Runtime | 用 Shell 命令统计反馈文件中的标签频次，把结果解析成 Python 字典。 |
| [分段统计长文本](examples/batch/README.md) | Code Interpreter | 每次读取 100 行并统计关键词，最后合并各段计数，避免一次加载全文。 |
| [比较均值与中位数](examples/statistics/README.md) | Code Interpreter | 将一组包含异常值的样本交给 Python 计算，观察两种统计量对极端值的不同反应。 |
| [计算斐波那契数列](examples/fibonacci/README.md) | Code Interpreter | 用迭代算法计算指定项，在本机核对返回的整数，演示如何验证计算工具的输出。 |
| [回放订单和退款事件](examples/ledger/README.md) | Code Interpreter | 在合成账本中按事件编号去重，检查重复退款是否会多扣一次余额。 |

### 模型生成代码与图表

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [通过工具调用计算日温差](examples/temperature/README.md) | Code Interpreter | 让百炼调用绘图工具，提取模型传入的 Python 代码，在沙箱中绘制温度曲线并计算温差。 |
| [从模型回复提取代码计算均温](examples/temperature-code/README.md) | Code Interpreter | 从模型返回的 Markdown 代码块中取出 Python，在沙箱中计算平均气温并下载图表。 |
| [用蒙特卡洛法估算圆周率](examples/monte-carlo/README.md) | Code Interpreter | 固定随机种子采样十万个点，用散点图显示圆内外分布，核对圆周率估计值。 |
| [绘制频次直方图](examples/distribution/README.md) | Code Interpreter | 让模型生成直方图代码，计算样本众数并将图片保存到本机。 |
| [绘制三维曲面](examples/surface/README.md) | Code Interpreter | 计算平面网格上各点的抛物面高度，渲染三维曲面并返回最大高度。 |
| [拟合线性关系](examples/regression/README.md) | Code Interpreter | 根据四组样本拟合直线，绘制数据点和拟合线，再核对斜率。 |
| [分析销售 CSV](examples/dataset/README.md) | Code Interpreter | 把每日销量上传到沙箱，让模型生成读取 CSV 的代码，按日绘图并计算总销量。 |
| [用视觉模型复核图表](examples/vision/README.md) | Code Interpreter | 将沙箱生成的柱状图发给视觉模型，把它识别出的最高柱标签与程序计算结果比较。 |
| [分步规划和预测租金](examples/ml-plan/README.md) | Code Interpreter | 先让模型规划分析步骤，再生成回归代码，根据房间数预测租金并绘图。 |
| [比较分区房价](examples/listings/README.md) | Code Interpreter | 从离线房源样本按区域计算均价，生成对比图并返回指定区域的结果。 |
| [分析页面主题分布](examples/topics/README.md) | Code Interpreter | 读取已保存的页面标签，绘制主题频次图，找出最常见的主题。 |

### Agent 工具与工作流

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [挂载并更新 Agent Skill](examples/skill/README.md) | Claude Code | 把同一个 Skill 写入 Claude Code 和 OpenClaw 的目录，再让 Claude Code 分两次会话读取更新前后的规则。 |
| [同步项目并执行测试](examples/workspace/README.md) | Base Runtime | 将 Python 模块和测试脚本一起写入独立工作目录，在该目录运行测试并读回输出。 |
| [避免重复处理事件](examples/worker/README.md) | Base Runtime | 向同一实例投递两次相同事件，利用目录创建的排他性让任务只执行一次。 |
| [从检查点恢复任务](examples/checkpoint/README.md) | Base Runtime | 将进度和小计写入 JSON，重新连接仍在运行的实例后从下一批继续计算。 |
| [比较两种算法的输出](examples/compare/README.md) | Base Runtime | 分别对列表和生成器求和，用空列表、含负数的列表和正整数列表检查两种写法的结果。 |
| [给候选函数打分](examples/reward/README.md) | Code Interpreter | 对两个候选函数运行同一组用例，以通过数量作为奖励分数。 |
| [用 SWE Agent 修复代码并判分](examples/swe/README.md) | SWE-Gym（moto 7365） | 在 moto 7365 的仓库现场验证标准补丁，让 Agent 修复缺陷，再用新实例独立运行回归测试。 |
| [把沙箱文件封装为 MCP 工具](examples/mcp/README.md) | Base Runtime | 在本机启动标准输入输出 MCP 服务，让客户端发现并调用固定路径的文件工具，读取工具刚写入的示例文件。 |
| [用 Claude Code 修改代码](examples/claude/README.md) | Claude Code | 浅克隆测试仓库，让百炼驱动 Claude Code 修改接口并导出补丁，继续试用会话恢复、MCP 和 Skill。 |
| [用 Codex CLI 执行只读任务](examples/codex/README.md) | Codex | 为 CLI 配置百炼 Responses 接口，非交互运行任务并从结果文件核对指定文本。 |
| [运行 OpenClaw Gateway](examples/openclaw/README.md) | OpenClaw | 配置百炼模型，启动并重启 Gateway，通过 CLI 调用多种 Skill，也可在浏览器中配对设备。 |

### 浏览器和桌面

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [用 Playwright 操作远程浏览器](examples/browser/README.md) | browser | 通过 CDP 连接沙箱中的浏览器，点击内嵌页面按钮，检查文字变化并保存截图。 |
| [自动化操作 Linux 桌面](examples/linux-desktop/README.md) | Desktop | 用鼠标和键盘操作 Chrome，检查窗口标题和尺寸，保存屏幕截图。可进一步体验人工接管。 |
| [在 Windows 记事本输入中文](examples/windows-screen/README.md) | Windows Base | 定位记事本窗口，通过剪贴板输入中文和特殊字符，保存文件后逐字比对并截图。 |
| [从模板市场启动 Windows 桌面](examples/windows-notepad/README.md) | Windows Base | 读取当前用户、交互会话和屏幕尺寸，确认桌面可用，并可暂停脚本供人工操作。 |

### 网络与服务

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [用本地域名预览沙箱页面](examples/proxy/README.md) | Base Runtime | 在本机启动仅接受指定 Host 的代理，由代理携带流量令牌访问沙箱中的 HTTP 服务。 |
| [用 Traefik 做灰度转发](examples/traffic/README.md) | Base Runtime | 在同一实例运行两个服务版本，动态调整流量权重，并用请求头将指定请求送往目标版本。 |

### 模板交付与可观测性

| 任务 | 首选环境 | 能做什么 |
|---|---|---|
| [用 SDK 构建 Base 模板](examples/build/README.md) | Base Runtime | 从官方镜像构建带标记文件的模板，轮询构建状态，再启动实例读取标记。 |
| [从 GHCR 私有镜像构建模板](examples/ghcr/README.md) | 自定义镜像 | 用只读凭证拉取指定版本的私有镜像，创建沙箱模板并运行就绪探针。 |
| [用 GitHub Actions 发布模板](examples/actions/README.md) | 自定义镜像 | 通过官方发布工作流构建镜像和模板，在本地核对发布产物、模板 ID 与实例验证结果。 |
| [查询监控指标和资源用量](examples/metrics/README.md) | 无需创建模板 | 按账号、Team、模板或实例查询资源趋势、配额与累计用量，区分空数据和真实零值。 |

## 模板准备

模板决定沙箱启动时有哪些软件和工具。**先看示例的第三步，按其中一种方式准备模板即可。** 已有满足要求的模板时，可以在同一地域和 Team 内复用它。创建模板和启动实例是两个步骤，释放实例后模板仍可保留。

快速体验和以 Code Interpreter 为首选环境的示例直接使用[内置模板](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk) `code-interpreter-v1`，无需另行准备。需要在 Team 下准备官方模板时，示例采用以下两种方式。

### 通过控制台复制

使用 Base Runtime 的命令、文件和网络示例，以及 browser、Codex 和「从模板市场启动 Windows 桌面」都采用这种方式。这些示例的运行入口读取已有模板。

1. 选择运行示例的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到案例地图中推荐的模板。
2. 点击「使用此模板」，输入名称，选择沙箱 API Key 所属的 Team，点击「创建」。
3. 进入「极速版 → 沙箱模板」，按名称找到副本。等状态为 `ready` 后，按示例手册将模板 ID 或自己设置的名称填入本例 `.env`。镜像地址和沙箱实例 ID 都不能填在这里。

### 通过 SDK 从官方镜像构建

这些示例在代码里指定镜像和资源规格。按示例提供的入口构建即可，无需提前在模板市场复制。

| 示例 | 第一次运行 | 后续使用 |
|---|---|---|
| Claude Code、挂载 Skill、OpenClaw、Windows 记事本 | 在示例目录运行 `build.py`。先查询同一 Team 中的就绪模板，没有匹配项时再指定新名称构建。 | 把脚本输出的模板 ID 保存到本例 `.env`，之后只运行 `main.py`。 |
| Linux 桌面 | 在北京地域启用示例的构建选项，`main.py` 通过 Desktop 官方镜像构建并启动桌面。 | 关闭构建选项，改用上次返回的 ID。 |
| 构建 Base 模板 | `main.py` 用[阿里云 SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)创建带标记文件的模板，并启动实例读取标记。 | 该示例每次执行都会新建模板。只想使用已有模板时，直接在业务示例中填写其 ID。 |
| SWE Agent | mini-SWE-agent 按题目镜像和资源规格查找模板，首次缺少时构建。 | 同一题目和规格可复用已构建的模板。 |

私有镜像和自动发布示例使用自己的镜像来源。监控示例只查询已有资源，无需准备模板。

## 国内服务配置

- **沙箱接入。** 在根目录 `.env` 设置 `SANDBOX_REGION` 和 `E2B_API_KEY`。标准接入点由示例按[地域自动生成](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)。切换地域时，请同时更换 Team 的密钥和模板，清除旧的端点覆盖值。
- **模型调用。** 需要模型的示例使用阿里云百炼华北 2（北京）。将[百炼 API Key](https://help.aliyun.com/zh/model-studio/get-api-key) 填入 `DASHSCOPE_API_KEY`。使用[业务空间专属接入点](https://help.aliyun.com/zh/model-studio/regions)时另填 `BAILIAN_WORKSPACE_ID`。绘图示例可先设 `REPLAY=1` 使用自带脚本，仍会创建沙箱。
- **管理接口与 OSS。** 使用阿里云原生 SDK 管理模板、查询监控或访问 OSS 时，按相应手册配置 RAM 凭证。使用 STS 临时凭证时同时填写安全令牌。沙箱 API Key 和 RAM 凭证用途不同。
- **配置覆盖。** 非空值按进程环境变量、示例目录 `.env`、仓库根目录 `.env`、代码默认值的顺序读取。单独下载示例时，将所需配置写入示例目录的 `.env`。请勿提交密钥。
