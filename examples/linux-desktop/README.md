---
last_updated: 2026-12-22
---

# 迁移 Linux 桌面操作

从 AgentBay 迁移到 Desktop SDK 时，验证 GUI 本身能启动、接受输入、被观察及交还给脚本。

本工程对应[阿里云实践教程](https://help.aliyun.com/zh/agent-sandbox/agent-bay-linux-desktop-migration-fc-agent-sandbox-desktop-guide)。以下步骤可以在单独复制的目录内执行。

## 做完后怎样判断成功

打印分辨率、光标和 Chrome 窗口几何信息，生成 output/screen.png。启用流时还需人工验证只读和可写窗口。

## 第一步 · 准备运行环境

首次构建使用北京地域，确认 Team 有模板构建权限和 4 核、8192 MiB 配额。第二步会安装 `e2b-desktop` 客户端。已有就绪 Desktop 模板时可按第三步直接复用。

## 第二步 · 安装本例依赖

使用 Python 3.11 或 3.12。从 Cookbook 根目录开始执行。已在独立子目录时跳过第一行。保留隐藏文件。

```bash
cd examples/linux-desktop
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查本地入口，输出 `OFFLINE OK`。它不会发起线上请求。

## 第三步 · 配置本机与凭证

复制 `.env.example` 为同目录 `.env`。按进程环境、本例 .env、Cookbook 根 .env、默认值的顺序读取，空值跳过。不要提交凭证或将凭证放进截图。

在极速版控制台选定目标地域和 Team，准备同一 Team 的有效沙箱 API Key。填写 `SANDBOX_REGION` 和 `E2B_API_KEY`。程序按[官方接入规范](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)生成 `https://api.<region>.sandbox.aliyuncs.com` 和 `<region>.sandbox.aliyuncs.com`。如有手动配置的 E2B_API_URL 或 E2B_DOMAIN，切换地域时需要同步更新或移除旧值。

### 通过 SDK 构建并启动 Desktop

首次构建和启动由同一个 `main.py` 完成。若已有可用的 Desktop 模板，直接使用下面的复用配置。

**首次构建。** 在本例 `.env` 填入北京 Team 的密钥和未被占用的模板名称，按第四步运行。请检查进程环境没有用其他地域的值覆盖下列设置。

```dotenv
SANDBOX_REGION=cn-beijing
E2B_API_KEY=<北京 Team 的沙箱 API Key>
BUILD_DESKTOP=1
LINUX_TEMPLATE=cookbook-desktop
```

执行 `--run` 时，程序调用 `Template.build`，使用北京官方镜像 `fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/desktop:v0.0.53` 构建。记下终端 `template` 后面的 ID。程序会继续启动桌面，无需再执行一次。模板会保留，可能产生费用。

**后续复用。** 把地域和密钥设为已有模板所属地域和 Team 的值，改好下列两项后再按第四步运行。先移走上一次的 `output/screen.png`，避免覆盖。只启动实例时无需模板构建权限。

```dotenv
BUILD_DESKTOP=0
LINUX_TEMPLATE=<已就绪的 Desktop 模板 ID>
```

### 可选的实时流

若要在本机浏览器观察和接管，另设 DESKTOP_STREAM=1，还需按官网实时流一节绑定数据面自定义域名，在 DESKTOP_DOMAIN 填写自己控制的已绑定域名。客户端会把沙箱请求发往该域名的 api 子域，勿填不可信地址。平台默认域名不适合直接打开 vnc.html。

## 第四步 · 执行和核对

先做本地配置预检。出现 `CONFIG OK` 后再执行第二行。这会使用计费资源。

```bash
python main.py --preflight
python main.py --run
```

1. 构建或复用模板后由 Desktop SDK 启动 Xvfb。读取屏幕和鼠标坐标，执行移动、单击、键入 echo hello 和 Enter。这里测试输入动作，不依赖终端前台状态。
2. 启动 Chrome，轮询应用窗口，读取最小尺寸提示和实际位置，再用地址栏导航并等待页面标题出现后截屏。按国内访问要求，浏览器示例页改为阿里云帮助中心。
3. 打开 output/screen.png。若启用流，程序在 VNC 开启鉴权后依次打开只读和可操作链接。在第一张页面尝试移动、点击，确认远端不变。关页回车后再试第二张页面，确认指针移动。
4. 操作期间自动化停在本地提示。关闭标签页并回车交还，程序关闭流并再次获取指针。自建前端需要设置 rfb.viewOnly，单改查询参数不能约束嵌入式客户端。

## 第五步 · 清理和排错

实例最多 600 秒。实时流会开放带 VNC 密码的端口，浏览器历史可能保存带密码链接，使用专用临时浏览器配置并及时清除。若没有 Chrome 窗口，检查模板、应用图标和窗口类名。wmctrl、xclip 和自建桌面镜像属于原文扩展，不会自动安装。

程序在退出时请求释放本次创建的实例。确认出现 `Released` 和最终 `PASS`。若进程被中断或释放未确认，到对应地域和 Team 按实例 ID 核对，避免遗留计费实例。
