---
last_updated: 2026-12-22
---

# 部署 OpenClaw Gateway 并验证 CLI 与 Skill

在同一实例中完成百炼注册、Gateway 启动与重启、CLI 推理、浏览器配对和三种 Skill 加载。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

CLI 的算术题返回 4，Gateway 两次就绪。核对变更摘要、接口约定和最后从附属文件读取的 OPENCLAW_FILE_LOADED。浏览器配对单独核对。

## 第一步 · 准备运行环境

按[官方 OpenClaw 教程](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image)的前置模板链接构建并准备 ready 模板。需要 openclaw、ss 和 Bash，使用可信、无挂载的普通用户环境。onboard 会在实例内写入配置，最长存活 3600 秒。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件和 my-skills 子目录。

```bash
cd examples/openclaw
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

填 OPENCLAW_TEMPLATE、DASHSCOPE_API_KEY，推荐填写 BAILIAN_WORKSPACE_ID。默认使用教程中的 qwen3.8-max，可用 BAILIAN_MODEL 覆盖。若复现浏览器步骤，先在同账号同地域为 Sandbox 绑定自定义域名、配置 DNS 和 HTTPS 证书。CONTROL_DOMAIN 只填已确认归自己管理并已绑定的域名。程序将使用该域名和 https://api. 加域名访问 SDK，切勿填第三方域名。留空则使用标准端点并跳过浏览器配对。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 执行非交互 onboard，按 Anthropic 兼容方式注册百炼并设置默认模型。通过 get_host(18789) 限定允许的 origin。使用随机 Gateway 令牌并开启设备认证，启动后台进程，轮询监听端口。
2. 用本地 Agent CLI 计算 2+2。浏览器分支会开放受 Gateway 保护的端口并打开 Control UI，在终端核实待批准设备 ID，只批准自己刚发起的请求。确认页面可用后按回车。
3. 停止本次进程并确认端口释放，随后重启。保留安全模式，不执行教程调试用的免配对设置。
4. 写入 Managed 的 summarize-changes，检查 skills list 后调用。再写入 Workspace 的 api-conventions 并要求添加 /healthz。最后批量上传 echo-marker 目录和脚本附属文件。每次调用使用新会话 ID，检查文件中的文本确实返回。

## 第五步 · 清理和排错

浏览器可能保留带令牌的历史，请使用临时浏览器配置并及时清理。遇到下载页面先查自定义域名。不要对含密钥的实例做快照。按国内服务要求不调用外部 Skill 市场，联网搜索与安装留作原文扩展。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
