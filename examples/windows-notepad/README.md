---
last_updated: 2026-12-22
---

# 从模板市场启动 Windows Computer Use

原文是 Windows Base 的使用入口，规格、镜像和地域以模板市场卡片为准。此工程在复制后执行脚本，检查桌面并留出浏览器接管时间。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/use-the-windows-computer-use-sandbox)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

输出当前用户、会话、屏幕位置和正数宽高。若需要人工操作，在实例存活时从浏览器验证。

## 第一步 · 准备运行环境

打开目标地域的 Windows Base 卡片，检查规格、安全建议和可用配额。按第三步复制并配置模板。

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

### 在控制台准备 Windows Base

`main.py` 只使用已有模板启动实例。若同一地域和 Team 已有符合要求的就绪模板，直接从第 3 项开始。

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，查找 **Windows Base**，在详情中确认运行环境和规格符合第一步的要求。
2. 点击「使用此模板」，输入自定义名称（例如 `my-windows`），选择 `E2B_API_KEY` 所属的 Team，点击「创建」。
3. 进入「极速版 → 沙箱模板」，在该 Team 下按名称搜索。等到状态为 `ready`，从详情页复制模板 ID，替换下方占位符并保存到本例 `.env`。

```dotenv
WINDOWS_TEMPLATE=<自己 Team 中的模板 ID>
```

也可将 `WINDOWS_TEMPLATE` 的值换成自己设置的[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)，例如 `my-windows`。不要填写市场卡片标题、镜像地址或实例 ID。

本例只需配置 `WINDOWS_TEMPLATE` 和沙箱接入信息，保留 `.env.example` 中的可选构建字段为空即可。

### 运行参数

需要手动接管时设 PAUSE_FOR_BROWSER=1。目录 windows-notepad 沿用旧路径，记事本输入属于另一篇 Windows 迁移指南。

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
