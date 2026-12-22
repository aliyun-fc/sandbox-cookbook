---
last_updated: 2026-12-22
---

# 查询实时指标、趋势与累计资源用量

按官网 OpenAPI 调试页的请求组合逐项调用 SDK，区分即时占用、趋势、配额、累计量与分桶。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/query-monitoring-and-resource-usage-via-openapi)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

依次核对 7 组 GetMetricData 和 6 组 GetResourceUsage。检查维度、单位、点值、累计及分桶，空序列或缺值与显式零值分开记录。

## 第一步 · 准备运行环境

开通目标地域对应的监控服务，准备 sandbox:GetMetricData 和 sandbox:GetResourceUsage 的授权。只读查询，无需创建沙箱。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/metrics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

查询已有模板时，在 Agent Sandbox 控制台选择对应地域，进入「极速版 → 沙箱模板」，选中目标 Team，搜索复制时填写的模板名称。打开详情，将模板 ID 填入 `TEMPLATE_ID`。这里按 ID 查询，模板名称仅用于搜索。`SANDBOX_TEAM_ID` 填所属 Team 的 ID，`SANDBOX_ID` 填基于此模板启动的实例 ID。无需为查询重新复制模板。

填写 SANDBOX_REGION、ALIBABA_CLOUD_ACCESS_KEY_ID 和 ALIBABA_CLOUD_ACCESS_KEY_SECRET，临时身份补 ALIBABA_CLOUD_SECURITY_TOKEN。QUERY=all 时另填 SANDBOX_TEAM_ID、TEMPLATE_ID、SANDBOX_ID 和 SNAPSHOT_ID，均用已有资源。也可将 QUERY 设为下列任意一个名称，单独复现对应参数。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。此步查询已有数据，不会开通服务。

```bash
python main.py --preflight
python main.py --run
```

1. 在 OpenAPI 调试页选择地域和接口。每次清空前一组参数，按 main.py 的 queries 函数对照请求，数组和大小写须一致。
2. account 查询账号当前 CPU 和内存，count 对 Team 按模板和状态分组。当前值不传时间范围。
3. trend、creation、instance、account-quota、team-quota 分别看 Team 资源、按模板创建情况、单实例利用率和两种配额。取最近完整半小时，周期 300 秒。
4. day 统计 Team 的上一北京时间自然日，hour 查模板最近两个完整小时的 vCPU，qos 对比两天不同档位内存。disk 看总磁盘和深休眠，cache 展开模板缓存和快照，snapshot 按单个快照查询。
5. 整点时间以 UTC 发送。输出序列中的时间戳和分桶边界，按原始单位核对总量，秒量除以 3600 转为小时量。磁盘分项已计入总数，不能再相加。

## 第五步 · 清理和排错

监控未开通时不要把失败当成零。按服务提示检查 Prometheus 或 SLS，确认有权限后重试对应 QUERY。结果可能包含资源标识，分享前脱敏。
