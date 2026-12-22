---
last_updated: 2026-12-22
---

# 按块传输并校验文件

怎样在单次请求有限制时传送较大文件？默认生成 2 MiB 加 1 字节的样本。每次读取 1 MiB，按固定宽度编号上传，用 cat 顺序拼接，最后比较两端的 SHA-256。

## 做完后怎样判断成功

默认出现 chunks 3 和 digest matched。空文件也能通过，换成本地路径时先检查实例磁盘至少能放两份数据。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，优先将 Base Runtime 复制到该 Team，等状态为 ready 后把模板 ID 填入 BASE_TEMPLATE。未填写时使用官网内置的 code-interpreter-v1 执行相同命令。可在 LOCAL_FILE 填授权上传的本机文件绝对路径。传输会产生网络流量，先从默认小样本开始。

实际运行创建一个最长 240 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/chunks
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

可在本例 .env 中设置以下字段。请按第一步准备所需参数，凭证留在本机。

```dotenv
LOCAL_FILE=
```

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 先观察 chunk 计数，再比较摘要。
   - 默认样本会拆成两个完整分块和一个尾字节。
   - 远端用定宽编号保持字典序。
   - 单个上传请求含协议开销，本例把每块控制在 1 MiB，远低于官方 32 MiB 限制。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
