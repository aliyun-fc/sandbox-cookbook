---
last_updated: 2026-12-22
---

# 用 mini-SWE-agent 修复并判分 moto 7365

对真实 DynamoDB 小数加法问题执行标准补丁自检、Agent 修复、独立判分。使用官方 mini-SWE-agent 的 e2b 环境和 SWE-bench 提交协议。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

标准补丁和待测补丁各得到 resolved 为 true，两组用例分别 1/1。模型模式还要有 out.patch 和 traj.json。仅出现 Gold only 只代表判分器自检。

## 第一步 · 准备运行环境

本例已在杭州 Team 验证标准补丁判分，也保留原文上海地域的接入方式。准备 Git、Python 3.11 或 3.12、可访问 GitHub 的网络、目标镜像构建权限和 8192 MiB 内存配额。安装指定的 [mini-SWE-agent v2.4.6-fc.1](https://github.com/aliyun-fc/mini-swe-agent/tree/v2.4.6-fc.1)。启动评测时由 mini-SWE-agent 按题目镜像和规格查找模板，找不到时才构建并保留。无需预先在模板市场复制模板或配置模板 ID。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/swe
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定杭州或上海地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

杭州示例使用以下配置。请将占位内容替换为杭州 Team 的真实凭证。

```dotenv
SANDBOX_REGION=cn-hangzhou
E2B_API_KEY=<杭州 Team 的沙箱 API Key>
USE_MODEL=0
```

**运行地域和镜像仓库地址分别配置。** 杭州 Team 使用杭州 API 接入点。保留 `demo.yaml` 里的上海公共镜像地址，杭州可以从该地址构建本题模板。实测直接把镜像域名改成杭州会返回 `MANIFEST_UNKNOWN`。如在上海执行，请切换到 `cn-shanghai` 和上海 Team 的密钥。不要混用不同地域的端点。

先执行 `python prepare.py`。脚本从 [moto Issue 7349](https://github.com/getmoto/moto/issues/7349) 取问题，从 [PR 7365](https://github.com/getmoto/moto/pull/7365) 取校验过摘要的 diff，分离业务补丁和测试补丁，生成 task.md 和单题 instance.json。也可将 INSTANCE_FILE 指向已有的完整单题 JSON 数组。不要复制原文中的省略号。默认 USE_MODEL=0，完整验收设 USE_MODEL=1 并填写北京百炼 DASHSCOPE_API_KEY。

## 第四步 · 执行和核对

执行 `python main.py --preflight`。确认看到 CONFIG OK 后，可按原文逐步运行。每一行都创建独立的计费实例，只有上一步成功才继续。第二行会请求百炼，请预先配置模型凭证。

```bash
python grade.py --gold
python run.py
python grade.py --patch out.patch
```

也可选择组合入口 `python main.py --run`。USE_MODEL=0 只做第一步，USE_MODEL=1 顺序完成以上三步。两种入口任选其一，避免重复计费。单独执行 run.py 时用 task.md 读取问题，并核对与 instance.json 一致。

1. 阅读 demo.yaml。官方 swebench.yaml 提供工具和交卷协议，本地指定上海仓库的题目镜像、/testbed、目录强校验、root、120 秒命令限制、8192 MiB、250 步和 1800 秒上限。模型调用走百炼兼容接口。教程的 `cost_limit: 0` 关闭了客户端的本地费用估算上限，百炼调用仍会计费。杭州单题复验将 `wall_time_limit_seconds` 临时下调至 600 秒以控制消耗。
2. 首先在全新实例上执行标准补丁自检。重置并核对完整基线提交，应用补丁，恢复测试文件并应用 test_patch，跑完整 pytest 文件。从完整报告核对 FAIL_TO_PASS 和 PASS_TO_PASS。未完成判分或自检失败即停止。
3. 完整模式还会创建第二个实例。DefaultAgent 读取问题正文，运行命令、编辑、提交。回收后保存补丁和轨迹，第三个实例重新判分。仅想验收完整流程时，直接设 USE_MODEL=1，无需单独重复自检。
4. 可选批量模式按原文下载官方清单，把 swegym-images.tsv 和配套 instances.json 放在本目录。运行 `python batch.py`，查表补齐 image_name 并过滤缺失项。检查 dataset/train.jsonl 后运行 `python batch.py --run --workers 1`。它调用 mini-extra swebench 并输出 results/preds.json。原文用 6 个并发，此处默认 1。批量预测与评分分开，不能用预测数量充当得分。

## 第五步 · 清理和排错

模型可能失败或产生较大费用。标准自检使用一个沙箱，完整模式顺序使用三个。环境清理由 mini-SWE-agent 完成，另查控制台核实。保留的模板按需清理。单题镜像与基线、测试名必须配套。模型请求会发送问题及命令输出。轨迹含源码和指令，勿提交。出现空补丁时先检查退出状态及 traj.json 中的步数和时间，程序不会为本次空提交写入 out.patch。重跑前归档 out.patch、traj.json。批量时先检查题库和测试框架是否匹配，不套用单题评分。mini-SWE-agent 首次启动若发现同名错误模板，可能执行修复或重建，请使用专属评测 Team。
