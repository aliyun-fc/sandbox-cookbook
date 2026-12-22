---
last_updated: 2026-12-22
---

# 用 Traefik 做定向与加权灰度

在同一个沙箱运行两个版本，先验证单版本基线，再热加载权重，最后核对 Header 是否优先于权重。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

共六轮，每轮 100 个采样请求。首轮全到 v1，三轮动态权重的 v1 占比偏差不超过 12 个百分点，两个指定版本各自 100 次命中。

## 第一步 · 准备运行环境

使用可访问 images.devsapp.cn 的 linux/amd64 Base 模板，带 Python 3、curl 和 grep。实跑占用一个最多 600 秒的实例，下载 Traefik 并产生 HTTP 流量。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/traffic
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

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。未指定时按教程使用 `base`。

若 Team 中没有 base 别名，按上面的方法配置副本。杭州复验时将 BASE_TEMPLATE 设为 code-interpreter-v1。出口放行官方分发地址。业务端口开启鉴权。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 先在回环地址 9000 启动 v1，轮询到就绪。下载指定版本 3.7.8，校验 SHA-256 后取出二进制。
2. 在 8080 启动入口，动态文件定义 X-Version 高优先级路由和默认加权服务。此时权重 100/0。通过带流量令牌的外部 HTTPS 入口验证 100 次。
3. 启动回环地址 9001 的 v2，依次把权重写成 100/0、70/30、30/70。每次等待 3 秒再采样。观察计数，不重启 Traefik。
4. 分别带 X-Version 为 v1 和 v2 的请求头采样。任一响应不属于这两个版本或未命中指定版本均失败。

## 第五步 · 清理和排错

脚本依次停止后台进程并终止实例。启动失败查下载域名、校验和与架构，路由错误查文件后缀和热加载时间。不要在日志打印流量令牌。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
