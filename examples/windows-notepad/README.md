---
last_updated: 2026-12-22
---

# 从模板市场启动 Windows Computer Use

原文是 Windows Base 的使用入口，规格、镜像和地域以模板市场卡片为准。此工程在复制后执行脚本，检查桌面并留出浏览器接管时间。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

输出当前用户、会话、屏幕位置和正数宽高。若需要人工操作，在实例存活时从浏览器验证。

## 第一步 · 准备运行环境

在控制台进入目标地域的极速版模板市场，打开 Windows Base，检查规格、安全建议和可用配额。按页面提示复制到目标 Team，等状态变为 ready。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/windows-notepad
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

### 准备 Windows Base 模板

**优先复用。** 在[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)打开 Windows Base，选择「使用此模板」，复制到目标地域和 Team。已有可信模板可直接使用。等状态变为 `ready`，将模板 ID 填入 `WINDOWS_TEMPLATE`。不要将镜像地址或市场卡片名填入该字段。此时跳过下面的 SDK 步骤。

**可选的 SDK 路径。** 本例的 `build.py` 使用[阿里云 Sandbox SDK](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)。杭州默认使用以下镜像，二代 `windows-osworld`，16 核、16384 MB 内存、61440 MB 磁盘。

```text
fc-e2b-registry.cn-hangzhou.cr.aliyuncs.com/runtime-v2/fc-e2b-windows:winserver2025-spike-master-alignment-20260923-f87c466957e4d6c12688a29d
```

1. 在本例 `.env` 填写 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用 STS 时同时设置 `ALIBABA_CLOUD_SECURITY_TOKEN`。其他地域需先确认该地域已发布对应版本，再填写完整的 `SANDBOX_WINDOWS_IMAGE`，不要直接替换杭州地址中的地域。
2. 先留空 `SANDBOX_WINDOWS_TEMPLATE`，检查进程和全局配置也没有赋值。在本目录执行下列命令。第一条离线检查，第二条用 `ListTemplates` 只读查询当前 Team 中镜像、代际和系统匹配的就绪模板。

```bash
python build.py --preflight
python build.py --run
```

3. 若输出多行，先在控制台核对来源、启动命令、挂载和权限。只选一个可信 ID，把对应的 `WINDOWS_TEMPLATE=...` 写入本例 `.env`。
4. 仅当确需新建时，给 `SANDBOX_WINDOWS_TEMPLATE` 填入新名称（如 `cookbook-windows-notepad`），再执行上面两条命令。这会按名称查询，没有同名模板才调用 `CreateTemplate` 和 `GetTemplate`，需要相应权限。已有同名但不匹配时停止。等待就绪后按上一步填写 ID。
5. 新建模板会保留，可能计费。等待超过 20 分钟先按已打印的 ID 在控制台检查。验收后只删除自己新建且无人使用的模板。

### 运行参数

确认已填写 WINDOWS_TEMPLATE。需要手动接管时设 PAUSE_FOR_BROWSER=1。目录 windows-notepad 沿用旧路径，记事本输入属于另一篇 Windows 迁移指南。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. SDK 创建 Windows 实例，记录 Created 后的 ID。创建请求最长等待 1200 秒，实例超时为 600 秒。
2. 运行 PowerShell，核对当前身份、会话和主屏尺寸，确认脚本确实在 Windows 桌面中执行。
3. 若开启暂停，按市场卡片说明找到对应实例的浏览器入口，试操作桌面。关闭页面，回到终端按 Enter 释放。

## 第五步 · 清理和排错

当地域没有该模板时不要猜测镜像地址。创建超时先在控制台按 Team 和时间确认，避免重复计费。查询尺寸无法证明焦点或输入行为。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
