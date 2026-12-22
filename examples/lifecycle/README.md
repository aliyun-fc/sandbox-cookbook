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

### 用自己的模板再跑一轮

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **Code Interpreter**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-code`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `CODE_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
CODE_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# CODE_TEMPLATE=my-code
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。设置副本后，程序先跑内置模板，再创建第二个实例验证副本。只跑第一轮时，确保进程、根目录和本例配置都没有设置 `CODE_TEMPLATE`。

若需额外预装依赖，可按[代码构建模板](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)自建，再按上述方法引用就绪模板。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 首次只测内置模板时，留空 CODE_TEMPLATE。核对 get_info 返回的 ID 与创建结果一致，记录 ID。
2. Sandbox.connect 取得新连接，写入 /tmp/session，用 cat 读取，再从原连接读取。两端一致才通过。
3. 验证自有模板时，填入副本名称或 ID 后重跑。两次实例按顺序创建并各自释放，单个实例超时 90 秒。
4. 在真实应用另行回归依赖的后台进程、PTY、端口或上传下载。用原生 Volume API 对照挂载权限，检查 SLS、指标及出网规则的全量替换。托管 MCP、代理隧道和 BYOC 要分别核实兼容性。

## 第五步 · 清理和排错

重连失败先核对地域、Team 和实例生命周期。更换模板不会把旧会话和磁盘迁移过来。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
