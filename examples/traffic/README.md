---
last_updated: 2026-12-22
---

# 用 Traefik 做定向与加权灰度

如何让测试者强制命中新版本，同时让普通请求按权重分流？校验并解包官网指定的 Traefik，启动仅监听回环的 v1、v2 服务。给 X-Version 请求头设置高优先级路由，再为普通流量设置 3:1 的权重。

## 做完后怎样判断成功

定向请求分别返回 v1 和 v2。普通请求返回两个版本及计数，短样本不要求严格等于 3:1。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，优先将 Base Runtime 复制到该 Team，等状态为 ready 后把模板 ID 填入 BASE_TEMPLATE。未填写时使用官网内置的 code-interpreter-v1 执行相同命令。模板需要 Linux amd64、Python 3.10+ 及访问 images.devsapp.cn 的能力。

实际运行创建一个最长 270 秒的计费实例，仅将 images.devsapp.cn 加入 IPv4 出站允许清单，业务端口要求流量令牌。从阿里云官网教程指定的国内分发地址下载 Traefik 3.7.8，产生流量。通过受保护的 8080 端口发送测试请求。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/traffic
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 从 routes() 看三条路由。
   - 带 X-Version 的两条规则优先级为 10，普通流量优先级为 1。
   - 8101 和 8102 只在沙箱内部监听，客户端只访问 8080。
   - 排错时先看两个 pinned 结果，再看计数。
   - 修改分流比例后要保留两个正权重才能沿用当前断言。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。下载失败时检查出网规则。校验和不符时不要跳过验证，应核对官方分发地址和文件版本。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/using-traefik-for-service-traffic-grayscale-forwarding)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
