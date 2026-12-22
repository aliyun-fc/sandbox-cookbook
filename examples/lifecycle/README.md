---
last_updated: 2026-12-22
---

# 从 E2B 迁移并重连实例

切换连接后，应用是否仍能找到原会话？用官方内置模板创建实例、查询身份、按 ID 重连，在新连接上写文件并执行命令，再通过原连接读取结果。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/migrating-from-e2b)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

同一个 ID 上出现 session-ok，随后 Released。配置了另一模板时，两轮都要成功。

## 第一步 · 准备运行环境

准备原应用使用的 SDK 版本记录、目标 Team 和独立测试凭证。先在原项目隔离环境用现有 E2B SDK 试接，下面的工程用推荐版本复验。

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

不需要自定义镜像。使用自有依赖时，先按[代码构建模板](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)提交并等到 ready，再设置 CODE_TEMPLATE。该字段不同于 code-interpreter-v1 时会额外创建一个实例。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 先留空 CODE_TEMPLATE。核对 get_info 返回的 ID 与创建结果一致，记录 ID。
2. Sandbox.connect 取得新连接，写入 /tmp/session，用 cat 读取，再从原连接读取。两端一致才通过。
3. 有自定义依赖时填入模板 ID 重跑。两次实例按顺序创建并各自释放，单个实例超时 90 秒。
4. 在真实应用另行回归依赖的后台进程、PTY、端口或上传下载。用原生 Volume API 对照挂载权限，检查 SLS、指标及出网规则的全量替换。托管 MCP、代理隧道和 BYOC 要分别核实兼容性。

## 第五步 · 清理和排错

重连失败先核对地域、Team 和实例生命周期。更换模板不会把旧会话和磁盘迁移过来。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
