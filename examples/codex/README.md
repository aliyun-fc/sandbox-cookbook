---
last_updated: 2026-12-22
---

# 用 Codex CLI 执行一次任务

怎样把一次非交互式模型任务放进临时沙箱，并从本地判断是否成功？在只读模式调用 codex exec，把最后一条回复落到临时文件后读回。

## 做完后怎样判断成功

输出 marker verified。脚本只检查约定标记，不打印完整模型回复。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。使用已预装 Codex CLI 的可信 Linux 模板，按第三步配置就绪模板。模板中不得预置其他提供方的登录凭证或自动运行的插件。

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

### 在控制台准备 Codex

`main.py` 只使用已有模板启动实例。若同一地域和 Team 已有符合要求的就绪模板，直接从第 3 项开始。

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，查找 **Codex**，在详情中确认预装了支持 Responses 协议的 Codex CLI。若目标地域没有该模板，请选择有该模板的地域并同步切换 Team 和密钥。
2. 点击「使用此模板」，输入自定义名称（例如 `my-codex`），选择 `E2B_API_KEY` 所属的 Team，点击「创建」。
3. 进入「极速版 → 沙箱模板」，在该 Team 下按名称搜索。等到状态为 `ready`，从详情页复制模板 ID，替换下方占位符并保存到本例 `.env`。

```dotenv
CODEX_TEMPLATE=<自己 Team 中的模板 ID>
```

也可将 `CODEX_TEMPLATE` 的值换成自己设置的[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)，例如 `my-codex`。不要填写市场卡片标题、镜像地址或实例 ID。

### 配置百炼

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
   - 如果参数不兼容，请在该模板启动的实例中检查 `codex exec --help`。
   - 若提示需要交互登录，请核对 CLI 版本和密钥授权，勿把本机登录目录打包上传。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/using-the-cloud-sandbox-via-the-sdk)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
