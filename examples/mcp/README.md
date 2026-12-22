---
last_updated: 2026-12-22
---

# 用本地 MCP 服务连接沙箱文件工具

缺少托管 MCP Gateway 时，如何让 Agent 发现和调用受限工具？本机启动一个只用标准输入输出的 MCP 服务。客户端发现 read_note 后调用它，服务在同一个沙箱里写入和读取固定文件，随后释放实例。

## 做完后怎样判断成功

显示 read_note 和 note-ok。只暴露一个无参数工具，客户端不能指定路径或执行命令。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。本例按第三步配置 Base Runtime。

实际运行创建一个最长 90 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。本机额外启动 server.py 子进程，工具被调用一次才创建实例。无需托管 MCP、外部检索或浏览器服务。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/mcp
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

### 在控制台准备 Base Runtime

本地 MCP 服务 `server.py` 只使用已有模板启动实例。若同一地域和 Team 已有符合要求的就绪模板，直接从第 3 项开始。

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，查找 **Base Runtime**，在详情中确认运行环境和规格符合第一步的要求。
2. 点击「使用此模板」，输入自定义名称（例如 `my-base`），选择 `E2B_API_KEY` 所属的 Team，点击「创建」。
3. 进入「极速版 → 沙箱模板」，在该 Team 下按名称搜索。等到状态为 `ready`，从详情页复制模板 ID，替换下方占位符并保存到本例 `.env`。

```dotenv
BASE_TEMPLATE=<自己 Team 中的模板 ID>
```

也可将 `BASE_TEMPLATE` 的值换成自己设置的[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)，例如 `my-base`。不要填写市场卡片标题、镜像地址或实例 ID。若配置留空，程序默认使用 `code-interpreter-v1`，请确认已填入目标模板。

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 先看 main.py 的 list_tools 和 call_tool，再看 server.py 的 read_note。
   - 客户端只传递工具名和空参数，路径由服务端固定。
   - 标准输出留给协议，实例日志走标准错误流。
   - 如果看到工具列表却无法读文件，应单独检查服务进程收到的沙箱配置。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
