---
last_updated: 2026-12-22
---

# 迁移 Windows 桌面并验证真实输入

验证 Windows Base 的交互桌面能接受中文和特殊字符。文件写入只用来创建初始占位内容，最终文本必须由记事本保存。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

核对 Windows 用户、Session、屏幕宽高。保存后逐字匹配两行中文和订单字符，再生成 output/desktop.png。

## 第一步 · 准备运行环境

从[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)复制官方 Windows Base，等待 ready。需提供交互会话、记事本、Windows Forms 和 PowerShell。单次实例 600 秒，创建请求最长等待 1200 秒。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/windows-screen
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

优先填 WINDOWS_TEMPLATE 为复制得到的模板 ID。若需复现原文的可选自建分支，先填写 SANDBOX_WINDOWS_IMAGE 为目标地域已发布的官方 Windows 镜像，SANDBOX_WINDOWS_TEMPLATE 为未使用的名称。提供 SANDBOX_TEAM_ID、ALIBABA_CLOUD_ACCESS_KEY_ID、ALIBABA_CLOUD_ACCESS_KEY_SECRET，使用临时凭证时另填 ALIBABA_CLOUD_SECURITY_TOKEN。需要 sandbox:CreateTemplate 和 sandbox:GetTemplate。程序根据地域绑定管理接入点。

该分支会保留计费模板。使用教程给出的二代 windows-osworld 配置，16 核、16384 MB 内存、61440 MB 磁盘。确认镜像磁盘大小匹配后执行 `python build.py --preflight`，再运行 `python build.py --run`。记录 ID 并等待 ready，将打印的 WINDOWS_TEMPLATE 写入本例 .env。20 分钟超时后按 ID 查状态，勿重复创建。用完单独清理模板。

先留空 NOVNC_DIR 和 SNAPSHOT_SOURCE_ID。可选浏览器分支需有本机浏览器和 Node.js，在本机临时目录执行下列命令，把 NOVNC_DIR 指向含最终 rfb.js 的目录。

```bash
git clone --depth 1 --branch v1.6.0 https://github.com/novnc/noVNC.git noVNC-1.6.0
npx --registry=https://registry.npmmirror.com --yes esbuild noVNC-1.6.0/core/rfb.js --bundle --format=esm --platform=browser --outfile=rfb.js
```

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 读取身份和屏幕信息，创建带 BOM 的 UTF-8 文件。后台启动记事本，记录 PID，等待真实窗口句柄。
2. 把窗口带到前台并核对焦点。写入 Unicode 剪贴板，通过全选、粘贴、保存快捷键输入。轮询 SDK 文件读取并比对换行和每个字符。
3. 读回主屏截图，检查 PNG 文件头。打开图片确认「桌面迁移示例」与「订单 A+B (01)」可见。
4. 若配置 NOVNC_DIR，本机后端从模板读取 VNC 凭据，使用 6080 的 websockify 和流量令牌转发连接。页面先只读，点击接管后人工输入，点击交还、关页并回车，脚本才继续。仅限单用户本机，不具备生产多用户授权。
5. 可选快照分支单独运行。先在自己管理的运行中实例安装和验证软件，清除测试文件并退出个人账号。将该实例 ID 填入 SNAPSHOT_SOURCE_ID，复用上面的命令创建快照并从快照启动验证实例。记录新快照 ID，复验后再切换使用方。到期前用当前快照启动实例，更新后重复此流程。

## 第五步 · 清理和排错

创建快照时来源实例会暂时暂停。快照分支跳过记事本测试，保留来源实例和新快照，仅释放新验证实例。创建超时先查控制台，勿重复提交。焦点异常时检查锁屏和会话 ID，浏览器连接失败时核对所选模板的端口与密码位置。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
