---
last_updated: 2026-12-22
---

# 从 E2B 迁移并重连实例

切换连接后，应用是否仍能找到原会话？用官方内置模板创建实例、查询身份、按 ID 重连，在新连接上写文件并执行命令，再通过原连接读取结果。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

同一个 ID 上出现 session-ok，随后 Released。配置了另一模板时，两轮都要成功。

## 第一步 · 准备运行环境

在 Agent Sandbox 极速版选择地域和 Team，准备该 Team 的沙箱 API Key。初次体验无需已有项目。若要迁移应用，建议先记录原 SDK 版本，方便与本例的依赖对照。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/lifecycle
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

### 使用内置 Code Interpreter

本例直接使用[官方内置模板](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk) `code-interpreter-v1`，无需复制或构建。首次运行请留空 `CODE_TEMPLATE`，并检查进程环境和根目录配置中是否已有非空值。如果它指向另一个模板，脚本会在释放第一个实例后，再创建一个计费实例复验该模板。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。默认创建一个计费实例，超时时间为 90 秒。

```bash
python main.py --preflight
python main.py --run
```

1. 记下 `Created` 后的实例 ID。脚本自动核对 `get_info()` 返回的 ID 与创建结果是否一致。
2. 脚本调用 `Sandbox.connect` 取得新连接，写入 `/tmp/session`，用 `cat` 读取，再从原连接读取。两次读取一致时终端会显示 `session-ok`。
3. 仅在迁移已有应用、需要验证自有模板时，将已有模板的名称或 ID 写入 `CODE_TEMPLATE` 后重跑。两次实例按顺序创建并各自释放，单个实例超时 90 秒。

首次体验到这里就完成了。迁移已有应用时，还需按[官方兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)单独验证应用依赖的后台进程、终端、端口和存储等能力。

## 第五步 · 清理和排错

重连失败先核对地域、Team 和实例生命周期。更换模板不会把旧会话和磁盘迁移过来。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
