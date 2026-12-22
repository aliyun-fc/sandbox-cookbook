---
last_updated: 2026-12-22
---

# 迁移 Windows 桌面并验证真实输入

验证 Windows Base 的交互桌面能接受中文和特殊字符。文件写入只用来创建初始占位内容，最终文本必须由记事本保存。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/agentbay-windows-desktop-migration-agent-sandbox-express-edition-desktop-guide)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

核对 Windows 用户、Session、屏幕宽高。保存后逐字匹配两行中文和订单字符，再生成 output/desktop.png。

## 第一步 · 准备运行环境

第三步将准备 Windows Base 模板。需提供交互会话、记事本、Windows Forms 和 PowerShell。单次实例 600 秒，创建请求最长等待 1200 秒。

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

### 用 SDK 准备 Windows Base 模板

以下步骤用于记事本演示。单独运行第四步第 5 项的快照恢复时，程序使用来源实例，可跳过模板准备。

已有同一 Team 的可信 Windows Base 模板 ID 时，直接进行第 4 项。首次准备时在本目录用 `build.py` 查询和构建，`main.py` 只负责使用就绪模板。

本例的 `build.py` 使用[阿里云 Sandbox SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)。杭州默认使用以下镜像，二代 `windows-osworld`，16 核、16384 MB 内存、61440 MB 磁盘。

```text
fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/fc-e2b-windows:winserver2025-spike-master-alignment-20260923-f87c466957e4d6c12688a29d
```

1. 在本例 `.env` 填写 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用 STS 时同时设置 `ALIBABA_CLOUD_SECURITY_TOKEN`。其他地域需先确认该地域已发布对应版本，再填写完整的 `SANDBOX_WINDOWS_IMAGE`，不要直接替换杭州地址中的地域。查询需要 `sandbox:ListTemplates` 权限。
2. **先查询。** 留空 `SANDBOX_WINDOWS_TEMPLATE`，并检查进程和根目录没有为它赋值。第一条命令做离线检查，第二条查询同一 Team 中镜像、代际和操作系统匹配的就绪模板。若返回 `WINDOWS_TEMPLATE=...`，核对模板来源、启动命令、挂载和权限，选择一个可信 ID，跳到第 4 项。

   ```bash
   python build.py --preflight
   python build.py --run
   ```

3. **只有提示 `No ready match` 时才构建。** 在本例 `.env` 中设置 `SANDBOX_WINDOWS_TEMPLATE=cookbook-windows`，使用一个未被占用的名称，再执行第 2 项的两条命令。脚本会先按名称查找，匹配就复用，同名但不匹配时停止。没有同名模板时调用 `CreateTemplate` 并用 `GetTemplate` 等待就绪，需要这两项权限。记录输出的模板 ID，等待超过 20 分钟时先按 ID 核查状态，避免重复提交。
4. **保存运行参数。** 将下面的占位符替换为就绪模板的 ID，写入本例 `.env`。构建用的 `SANDBOX_WINDOWS_TEMPLATE` 可以清空。以后运行本例只需执行第四步的 `main.py` 命令。

   ```dotenv
   WINDOWS_TEMPLATE=<就绪模板的 ID>
   ```

新建的模板在实例释放后仍然保留，可能产生费用。用完后只清理自己新建且无人使用的模板。

### 运行参数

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
