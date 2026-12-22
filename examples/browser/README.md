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

### 路径 A · 复制并配置 browser

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **browser**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-browser`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `BROWSER_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
BROWSER_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# BROWSER_TEMPLATE=my-browser
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。

按[官方 Browser Use 示例](https://help.aliyun.com/zh/agent-sandbox/use-browser-use-sandbox)，browser 服务通常使用 3000 端口。请按所复制模板的实际端口和路径填写。

```dotenv
DESKTOP_CHROME=0
CDP_PORT=3000
CDP_PATH=/
```

### 路径 B · 复用已有的 Desktop 和 Chrome

杭州实测使用二代 Desktop v0.1.5。模板需要包含 `google-chrome`、`curl` 和 `python3`。按上面的复制步骤选择 Desktop，等状态为 ready 后在本例 `.env` 填写以下字段。两种路径任选一种。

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
