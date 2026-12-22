---
last_updated: 2026-12-22
---

# 用 Playwright 检查远程浏览器

怎样在不购买外部浏览器服务的情况下，验证点击和页面渲染？通过带流量令牌的 CDP WebSocket 连接远端 Chromium，载入内嵌按钮并单击，截图后关闭页面。

## 做完后怎样判断成功

按钮文字从 Start 变为 Done，截图中可以看到 Done。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。推荐按第三步复制 browser 模板。若 Team 已有预装 Chrome 的二代 Desktop，也可直接走下文的 Desktop 分支。从模板详情确认提供 CDP WebSocket 的业务端口 CDP_PORT 和路径 CDP_PATH，仅填路径部分。需要支持直接 WebSocket 连接的模板，无需下载本地 Chromium。

实际运行创建一个最长 180 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。截图保存在本机 output/screen.png，复跑前移走旧文件。请勿打开敏感页面。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/browser
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

### 在控制台准备 browser

`main.py` 只使用已有模板启动实例。若同一地域和 Team 已有符合要求的就绪模板，直接从第 3 项开始。

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，查找 **browser**，在详情中确认CDP WebSocket 的端口和路径。
2. 点击「使用此模板」，输入自定义名称（例如 `my-browser`），选择 `E2B_API_KEY` 所属的 Team，点击「创建」。
3. 进入「极速版 → 沙箱模板」，在该 Team 下按名称搜索。等到状态为 `ready`，从详情页复制模板 ID，替换下方占位符并保存到本例 `.env`。

```dotenv
BROWSER_TEMPLATE=<自己 Team 中的模板 ID>
```

也可将 `BROWSER_TEMPLATE` 的值换成自己设置的[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)，例如 `my-browser`。不要填写市场卡片标题、镜像地址或实例 ID。

按[官方 Browser Use 示例](https://help.aliyun.com/zh/agent-sandbox/use-browser-use-sandbox)，browser 服务通常使用 3000 端口。请按所复制模板的实际端口和路径填写。

```dotenv
DESKTOP_CHROME=0
CDP_PORT=3000
CDP_PATH=/
```

### 已有 Desktop 模板时的配置

若已经按上文配置了 browser，直接跳到第四步。只有在 Team 已有包含 `google-chrome`、`curl` 和 `python3` 的二代 Desktop 时，才可跳过上面的复制步骤，直接在本例 `.env` 设置以下字段。

```dotenv
DESKTOP_CHROME=1
BROWSER_TEMPLATE=<自己 Team 的 Desktop 模板 ID>
```

程序在隔离实例内启动无头 Chrome，读取本次随机生成的调试路径。Chrome 要求调试连接使用本机 Host，因此 `desktop_cdp.py` 仅在回环地址的 3000 端口接收该路径的 WebSocket 请求，转发到本机 9222 端口。Playwright 通过带沙箱流量令牌的地址访问，连接不对公网匿名开放。此时忽略 `CDP_PORT` 和 `CDP_PATH`。实例释放时同时结束浏览器和转发进程。

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 先在模板卡片确认浏览器对外提供的 WebSocket 端点。
   - get_host 只负责端口对应的域名，不会启动浏览器。
   - 连接超时检查端口与路径；403 时确认握手能传递流量令牌。
   - 页面内容由本例注入，不访问公共站点。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
