---
last_updated: 2026-12-22
---

# 用私有 OSS 对象中转输入文件

当文件较大或需要复用时，如何避免把 OSS 访问凭证放进沙箱？把本机文件上传到同地域私有 Bucket 的随机对象，签发只读临时 URL。沙箱下载后比对摘要，最后删除本次对象。

## 做完后怎样判断成功

出现 digest matched 和 object deleted，控制台检查指定前缀下没有本次对象。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，优先将 Base Runtime 复制到该 Team，等状态为 ready 后把模板 ID 填入 BASE_TEMPLATE。未填写时使用官网内置的 code-interpreter-v1 执行相同命令。准备有 Python 3 的模板、同地域私有 OSS_BUCKET 和仅能读写删除 cookbook/ 前缀的 STS 三元组。LOCAL_FILE 指向已获授权的小文件。

实际运行创建一个最长 300 秒的计费实例，只将目标 Bucket 的同地域 OSS 域名加入 IPv4 出站允许清单，业务端口要求流量令牌。通过 OSS 公网地址传输，会产生读写、存储和流量费用。签名地址在 180 秒内有效。请勿输出进程环境。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/oss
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
OSS_BUCKET=
LOCAL_FILE=
ALIBABA_CLOUD_ACCESS_KEY_ID=
ALIBABA_CLOUD_ACCESS_KEY_SECRET=
ALIBABA_CLOUD_SECURITY_TOKEN=
```

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 先核对 STS 的地域和权限前缀。
   - 上传时禁止覆盖同名对象，随机对象名只用于本次任务。
   - 沙箱只获得临时下载地址，下载脚本边写边计算摘要。
   - 若出现 403，区分是本机上传、远端读取还是本机清理阶段失败。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若运行中断，在 Bucket 的 cookbook/ 前缀内按时间核对本次对象后清理。版本控制可能保留历史版本。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
