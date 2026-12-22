---
last_updated: 2026-12-22
---

# 查询当前指标与过去一天用量

怎样看出瞬时资源占用与累计使用量的区别？按 Team 查询 60 秒粒度的 CPU 和内存指标。再取 UTC 上一个完整自然日，查询活跃 vCPU、内存和总磁盘用量。

## 做完后怎样判断成功

先打印各指标名、单位与最近的点，再输出聚合组数和累计值。空序列表示该窗口无返回数据，不能当成零。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。本例仅调用只读管理接口。需要 sandbox:GetMetricData、sandbox:GetResourceUsage 和目标 Team 的读取权限。

先在控制台确认已按地域要求开通 Prometheus 或 SLS。若未开通，两个接口都可能返回 MonitoringServiceNotOpened。可以在本例 .env 设置 `USAGE_ONLY=1` 单独验证累计用量，仍需开通监控。此时 PASS 仅表示用量查询成功。

不创建沙箱，查询结果可能包含团队使用量。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/metrics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

管理接口另需 SANDBOX_REGION、SANDBOX_TEAM_ID、ALIBABA_CLOUD_ACCESS_KEY_ID 和 ALIBABA_CLOUD_ACCESS_KEY_SECRET。使用临时身份时同时提供 ALIBABA_CLOUD_SECURITY_TOKEN。原生 SDK 自动使用 sandbox.<region>.aliyuncs.com，AccessKey 与沙箱 API Key 各有用途。

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 在 main.py 里对照 metric_names 与 usage_names。
   - 前者取一个时点的值，后者取上一个 UTC 日的累计量。
   - 不要把字节与累计内存用量直接相加。
   - 若用户位于东八区，UTC 零点对应北京时间上午 8 点。
3. 对照前面的成功标准检查输出。读完两组结果后应看到 PASS。

## 第五步 · 清理和排错

用完关闭终端或清除本地临时凭证。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
