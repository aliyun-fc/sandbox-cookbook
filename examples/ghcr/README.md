---
last_updated: 2026-12-22
---

# 从 GHCR 私有镜像构建 Sandbox 模板

已有放在 GitHub Container Registry（GHCR）的私有镜像，怎样交给沙箱构建服务？本例用只读凭证提交带标签的镜像，等待模板就绪后在短时实例中执行 `echo sandbox-ok`。源码可以继续放在 GitHub 私有仓库，程序只读取镜像，不会检出源码或推送新版本。

## 做完后怎样判断成功

输出 template 和新 ID，状态达到 ready，在最长 90 秒的数据面等待期内输出 sandbox-ok。记下 ID 以便复用或清理。

## 第一步 · 准备运行环境

1. 在阿里云控制台开通 Agent Sandbox 极速版，确认账号和目标地域已开通 MicroVM 运行时、允许自定义镜像且构建服务能访问 `ghcr.io`。官方教程使用中国香港（`cn-hongkong`），下文沿用该地域。内地地域请先确认支持范围和连通性，本机拉取成功不能证明云端也能访问。
2. 选择 Team，准备同一地域和 Team 的沙箱 API Key。给管理身份授予 `sandbox:CreateTemplate`、`sandbox:GetTemplate` 及清理本次模板所需权限。
3. 在 GitHub 的 Packages 页面确认目标镜像、版本和访问权限。准备符合[镜像要求](https://help.aliyun.com/zh/agent-sandbox/build-a-template-using-a-custom-image)的 linux/amd64 Ubuntu 或 Debian 镜像，保留 systemd、openssh-server、sudo、chrony、fuse3、iptables、shell 和 uname。记录完整镜像路径和固定版本标签。
4. 为目标包准备有读取权限的 GitHub 账号和仅授予 `read:packages` 的 [personal access token (classic)](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)。组织启用 SSO 时还需完成授权。代码仓库和包可以有不同的权限，单独检查包的可见性和读权限。

无需在模板市场准备副本。每次执行 `python main.py --run` 都会通过阿里云 SDK 从指定的 GHCR 镜像创建并保留一个新模板，模板就绪后启动一个超时为 900 秒的验证实例。构建、存储、预热及实例可能计费。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/ghcr
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

- `SANDBOX_REGION` 填 `cn-hongkong`。程序自动使用 `https://api.cn-hongkong.sandbox.aliyuncs.com` 和 `cn-hongkong.sandbox.aliyuncs.com`。如果公共配置已指定其他地域的 E2B_API_URL 或 E2B_DOMAIN，请同步覆盖或移除。管理 SDK 使用 `sandbox.cn-hongkong.aliyuncs.com`。
- `SANDBOX_TEAM_ID` 与 `E2B_API_KEY` 分别填写目标 Team ID 和沙箱 API Key。管理 SDK 另用 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`，临时身份还要填写 `ALIBABA_CLOUD_SECURITY_TOKEN`。
- `SOURCE_IMAGE` 填完整镜像名，例如 `ghcr.io/example/team-app:v1`。路径用小写，显式指定标签，不加协议头。
- `GHCR_USERNAME` 填令牌所属的 GitHub 用户名，`GHCR_PASSWORD` 填第一步准备的只读令牌。SDK 会通过 CreateTemplate 请求将这两项传给阿里云构建服务。请勿打印请求体或打开含凭证的调试日志。

## 第四步 · 执行和核对

1. 运行 `python main.py --preflight` 确认变量齐全、镜像名和接入点格式正确。此步不验证网络连通性。
2. 运行 `python main.py --run`，记录返回的模板 ID。在沙箱控制台查看构建状态，最长轮询 15 分钟。
3. 等待 ready 后检查程序打印的 sandbox-ok、Released 和 PASS。模板会保留，验证实例会自动释放。

## 第五步 · 清理和排错

遇到 401 或 403 时，先核对包访问权限、令牌有效期及 SSO 授权。拉取超时时先检查构建地域能否访问 GHCR。测试专用令牌在不再需要时撤销。

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。构建超时后先在控制台按 ID 检查状态，重复提交会产生新模板。用完终止验证实例，删除本次新模板，保留原有私有镜像。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/build-sandbox-templates-with-ghcr-custom-images)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
