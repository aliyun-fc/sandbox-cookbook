---
last_updated: 2026-12-22
---

# 按 25 MiB 分块直传并校验文件

当单次 HTTP 请求可能超过 32 MiB 限制且不使用 OSS 时，把文件按固定上限传给同一个沙箱，再按顺序合并。

本工程对应[阿里云实践教程的方案二](https://help.aliyun.com/zh/agent-sandbox/upload-large-files-to-fc-agent-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

输出目标路径、分块数和一致的 SHA-256。空文件为 0 块，26 MiB 为 2 块，合并成功后删除临时分块。

## 第一步 · 准备运行环境

准备可读本地文件和含 cat、sha256sum 的 Linux 模板，预留约两倍输入大小的可用磁盘。计划一个 600 秒实例，确保带宽能覆盖传输和校验。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/chunks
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

填写 LOCAL_FILE 为本地绝对路径，可选 BASE_TEMPLATE，默认 code-interpreter-v1。若需跨边界样本，在本目录执行 `python -c "from pathlib import Path; Path('output').mkdir(exist_ok=True); open('output/26MiB.bin','xb').truncate(26*1024*1024)"`，填入对应路径。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 流式读取输入，每次不超过 25 MiB，更新本地摘要。每次调用 files.write 使用 use_octet_stream=True，单请求超时 300 秒。
2. 分块写入单次随机目录，文件名带六位连续编号。传完按序 cat 合并到 /tmp 下同名文件。空文件直接写零字节。
3. 在远端计算 SHA-256 并与本机值比对，匹配后才删除分块。本例只验证上传。要反向下载较大产物，按同篇教程的 OSS 回传流程处理。

## 第五步 · 清理和排错

客户端在异常时也会请求终止实例。传输中断后本例从头开始。分块不是 OSS 分片，不自带断点续传。若接近磁盘上限，改用同地域私有 OSS。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
