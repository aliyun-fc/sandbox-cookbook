---
last_updated: 2026-12-22
---

# 通过 OSS 中转并回传校验结果

把大文件从本机经同地域私有 OSS 送入沙箱，完成处理后让沙箱上传结果，再由本机读取并核验。

本工程对应[阿里云实践教程的方案一](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

看到 result verified 和 transfer objects deleted。前者表示从 OSS 读回的校验值匹配本机，后者表示本次两个对象已请求删除。

## 第一步 · 准备运行环境

准备同地域私有 Bucket、有效 RAM 凭证与 Linux 模板，包含 curl 和 sha256sum。授予 sandbox-transfer 下本次任务前缀的分片、检查、读取、写入和删除权限。确认沙箱可访问 OSS 内网域名。文件较大时会消耗 OSS 存储、请求与本地网络流量。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/oss
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

### 复制并使用 Base Runtime 模板（可选）

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **Base Runtime**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-base`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `BASE_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
BASE_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# BASE_TEMPLATE=my-base
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。未指定时使用内置 `code-interpreter-v1`。

填 OSS_BUCKET、LOCAL_FILE、ALIBABA_CLOUD_ACCESS_KEY_ID、ALIBABA_CLOUD_ACCESS_KEY_SECRET。推荐使用 STS，此时还需配置 ALIBABA_CLOUD_SECURITY_TOKEN。使用 RAM AccessKey 时留空该项并确保没有旧 Token 覆盖。两条路径都用 V4 签名，密钥仅在本机参与签名。用 `python -c "import uuid;print(uuid.uuid4().hex)"` 生成独立 TRANSFER_ID，同一次未完成分片任务保留该值。默认使用 code-interpreter-v1，可填 BASE_TEMPLATE。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 客户端对私有桶使用公网接入点。对达到阈值的文件通过 resumable_upload 分片上传，阈值和分片大小均为 10 MiB，4 个线程。输入和结果分别位于 sandbox-transfer 下对应任务的 input 和 result 目录。
2. 用同地域内网 Endpoint 生成有效期 3600 秒的 GET 和 PUT 签名 URL。只有签名请求传入实例，AccessKey 和临时凭证留在本机。
3. 在 600 秒沙箱内以 curl 下载，计算 SHA-256，生成 .sha256 文件并用 PUT 上传。不要在日志输出签名地址。
4. 本机通过公网端点读取结果对象，逐字比对本地摘要。程序随后按任务路径清理两个对象。

## 第五步 · 清理和排错

若签名失败，核对地域、凭证有效期和对象权限。中断后检查未完成分片、残留对象及历史版本。为防止覆盖，检测到同名已完成对象时会停止，先核查归属再决定是否使用新任务 ID。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
