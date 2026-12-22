---
last_updated: 2026-12-22
---

# 迁移 Linux 桌面操作

从 AgentBay 迁移桌面自动化时，怎样确认屏幕坐标与远程鼠标一致？启动 XFCE，查询屏幕大小，移动鼠标到中心并读回坐标，最后下载含指针的截图。

## 做完后怎样判断成功

坐标与屏幕中心相差不超过 2 像素。打开 screen.png 查看桌面和指针。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，选择Desktop（Linux） 环境。将模板复制到 Team，或使用符合以下要求的现有模板，等状态为 ready 后把真实 ID 填入 LINUX_TEMPLATE。无需复制第三方模板。需要兼容 e2b-desktop 的 Linux Desktop 环境，含 Xvfb、XFCE、xdotool 和 scrot。该示例验证桌面操作，未连接第三方业务系统。

实际运行创建一个最长 180 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。截图保存在本机 output/screen.png，复跑前移走旧文件。请勿打开敏感页面。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/linux-desktop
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
   - 观察输出的四个数字，分别是屏幕宽、高和指针横、纵坐标。
   - 以 1024×768 为例，目标是 (512,384)。
   - 若移动成功但截图失败，先在模板详情检查 scrot；若屏幕查询失败，检查 Xvfb 和 xrandr。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
