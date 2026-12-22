---
last_updated: 2026-12-22
---

# 用 Codex CLI 执行一次任务

怎样把一次非交互式模型任务放进临时沙箱，并从本地判断是否成功？在只读模式调用 codex exec，把最后一条回复落到临时文件后读回。

## 做完后怎样判断成功

输出 marker verified。脚本只检查约定标记，不打印完整模型回复。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。杭州已实测官方镜像 `fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/codex:v0.1.5`。使用已预装 Codex CLI 的可信 Linux 模板，按第三步配置就绪模板。模板中不得预置其他提供方的登录凭证或自动运行的插件。

通过百炼的 Responses 接口调用千问。程序为本次任务设置独立 CODEX_HOME，配置中的 env_key 只引用环境变量名。客户端需支持自定义模型提供方和 Responses 协议。参考[百炼接入说明](https://help.aliyun.com/zh/model-studio/codex)。

实际运行创建一个最长 240 秒的计费实例，为百炼域名设置 IPv4 出站允许清单，业务端口要求流量令牌。运行一次客户端任务，可能发起多次百炼调用，产生推理和出网费用。百炼密钥会作为命令环境变量进入沙箱，勿复用生产密钥。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/codex
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

### 选择并配置 Codex 模板

1. 在目标地域的[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)查看是否有预装 Codex CLI 的可信模板。若没有，请按本文的自建流程准备模板，再从第 3 项继续。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-codex`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `CODEX_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
CODEX_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# CODEX_TEMPLATE=my-codex
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。

在[百炼控制台获取华北 2（北京）按量付费 API Key](https://help.aliyun.com/zh/model-studio/get-api-key)，填入 `DASHSCOPE_API_KEY`。推荐同时填写同一业务空间的 `BAILIAN_WORKSPACE_ID`，只填 ID。留空使用北京公共接入点，若当前账号或模型需要专属域名，请补填 ID。默认模型为 [qwen3.6-flash](https://help.aliyun.com/zh/model-studio/qwen3-6-flash)，可通过 BAILIAN_MODEL 切换同地域已授权的千问模型。沙箱与百炼密钥分别配置。

```dotenv
DASHSCOPE_API_KEY=
BAILIAN_WORKSPACE_ID=
BAILIAN_MODEL=
```

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 模板中的 codex exec 需要支持非交互 API Key 认证、只读沙箱和 -o 输出。
   - 先在模板制作时检查 codex exec --help。
   - 若提示需要交互登录，请核对 CLI 版本和密钥授权，勿把本机登录目录打包上传。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

## 如何准备缺少的 CLI

先在可信的 linux/amd64 镜像中安装并验证 `codex --version`，镜像内不写凭证，源码可保留在 GitHub 私有仓库。如使用 GHCR 私有镜像，请先确认目标内地地域的构建服务能访问 GHCR。按[官方私有镜像构建流程](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images)用阿里云 Python SDK 提交该镜像，查询 GetTemplate 至 ready，再将 ID 配给 CODEX_TEMPLATE。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
