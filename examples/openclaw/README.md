---
last_updated: 2026-12-22
---

# 部署 OpenClaw Gateway 并验证 CLI 与 Skill

在同一实例中完成百炼注册、Gateway 启动与重启、CLI 推理、浏览器配对和三种 Skill 加载。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

CLI 的算术题返回 4，Gateway 两次就绪。核对变更摘要、接口约定和最后从附属文件读取的 OPENCLAW_FILE_LOADED。浏览器配对单独核对。

## 第一步 · 准备运行环境

按[官方 OpenClaw 教程](https://help.aliyun.com/zh/agent-sandbox/openclaw-custom-image)准备就绪模板。需要 openclaw、ss 和 Bash，使用可信、无挂载的普通用户环境。onboard 会在实例内写入配置，最长存活 3600 秒。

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

### 复制并配置 OpenClaw

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **OpenClaw**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-openclaw`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `OPENCLAW_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
OPENCLAW_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# OPENCLAW_TEMPLATE=my-openclaw
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。已复制模板时，留空 `SANDBOX_OPENCLAW_TEMPLATE` 和 `SANDBOX_OPENCLAW_IMAGE`，跳过 `build.py`，直接继续「运行参数」。

### 可选的 SDK 查询与构建

本例的 `build.py` 使用[阿里云 Sandbox SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)。杭州默认使用以下镜像，二代 `linux-amd64`，2 核、4096 MB 内存、15360 MB 磁盘。

```text
fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/openclaw:v0.1.5
```

1. 在本例 `.env` 填写 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用 STS 时同时设置 `ALIBABA_CLOUD_SECURITY_TOKEN`。其他地域需先确认该地域已发布对应版本，再填写完整的 `SANDBOX_OPENCLAW_IMAGE`，不要直接替换杭州地址中的地域。
2. 先留空 `SANDBOX_OPENCLAW_TEMPLATE`，检查进程和全局配置也没有赋值。在本目录执行下列命令。第一条离线检查，第二条用 `ListTemplates` 只读查询当前 Team 中镜像、代际和系统匹配的就绪模板。

```bash
python build.py --preflight
python build.py --run
```

3. 若输出多行，先在控制台核对来源、启动命令、挂载和权限。只选一个可信 ID，把对应的 `OPENCLAW_TEMPLATE=...` 写入本例 `.env`。
4. 仅当确需新建时，给 `SANDBOX_OPENCLAW_TEMPLATE` 填入新名称（如 `cookbook-openclaw`），再执行上面两条命令。这会按名称查询，没有同名模板才调用 `CreateTemplate` 和 `GetTemplate`，需要相应权限。已有同名但不匹配时停止。等待就绪后按上一步填写 ID。
5. 新建模板会保留，可能计费。等待超过 20 分钟先按已打印的 ID 在控制台检查。验收后只删除自己新建且无人使用的模板。

### 运行参数

填 DASHSCOPE_API_KEY，推荐填写 BAILIAN_WORKSPACE_ID。默认使用教程中的 qwen3.8-max，可用 BAILIAN_MODEL 覆盖。若复现浏览器步骤，先在同账号同地域为 Sandbox 绑定自定义域名、配置 DNS 和 HTTPS 证书。CONTROL_DOMAIN 只填已确认归自己管理并已绑定的域名。程序将使用该域名和 https://api. 加域名访问 SDK，切勿填第三方域名。留空则使用标准端点并跳过浏览器配对。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 执行非交互 onboard，按 Anthropic 兼容方式注册百炼并设置默认模型。通过 get_host(18789) 限定允许的 origin。读取并核对允许的来源，拒绝关闭设备认证或允许不安全认证的配置。使用随机 Gateway 令牌，启动后台进程，轮询监听端口。
2. 用 CLI 经本机 Gateway 计算 2+2。杭州官方模板 v0.1.5 的客户端要求同一状态目录只由一个进程管理。Gateway 正在运行时省略原文的 `--local`，初始化、启动、重启和 CLI 请求均使用同一枚随机令牌。若出现 `gateway token mismatch`，检查这几步使用的令牌是否一致。浏览器分支会开放受 Gateway 保护的端口并打开 Control UI，在终端核实待批准设备 ID，只批准自己刚发起的请求。确认页面可用后按回车。
3. 停止本次进程并确认端口释放，随后重启。保留安全模式，不执行教程调试用的免配对设置。
4. 写入 Managed 的 summarize-changes，检查 skills list 后调用。再写入 Workspace 的 api-conventions 并要求添加 /healthz。最后批量上传 echo-marker 目录和脚本附属文件。每次调用使用新会话 ID，检查文件中的文本确实返回。

## 第五步 · 清理和排错

浏览器可能保留带令牌的历史，请使用临时浏览器配置并及时清理。遇到下载页面先查自定义域名。不要对含密钥的实例做快照。按国内服务要求不调用外部 Skill 市场，联网搜索与安装留作原文扩展。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
