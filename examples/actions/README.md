---
last_updated: 2026-12-22
---

# 用 GitHub Actions 发布 Sandbox 模板

在现有 GitHub 私有仓库里手动发布一次沙箱模板。工作流检出所选分支，从 GHCR 的基础镜像生成带验证文件的新镜像，推送到当前仓库对应的 GHCR 包，再调用阿里云 SDK 建模板并启动实例。验证文件能帮助你确认新镜像确实进入了模板。

## 做完后怎样判断成功

输出 template 和新 ID，状态达到 ready，读取到 published。记下 ID 以便复用或清理。

## 第一步 · 准备运行环境

1. 在阿里云控制台开通 Agent Sandbox 极速版，确认账号和目标地域已开通 MicroVM 运行时、允许自定义镜像且构建服务能访问 `ghcr.io`。官方教程使用中国香港（`cn-hongkong`），下文沿用该地域。内地地域请先确认支持范围和连通性，本机拉取成功不能证明云端也能访问。
2. 选择 Team，准备同一地域和 Team 的沙箱 API Key。给管理身份授予 `sandbox:CreateTemplate`、`sandbox:GetTemplate` 及清理本次模板所需权限。
3. 在 GitHub 的 Packages 页面确认基础镜像、版本和访问权限。准备符合[镜像要求](https://help.aliyun.com/zh/agent-sandbox/build-a-template-using-a-custom-image)的 linux/amd64 Ubuntu 或 Debian 镜像，保留 systemd、openssh-server、sudo、chrony、fuse3、iptables、shell 和 cat。本例使用支持 Dockerfile heredoc 的 BuildKit，在基础镜像上添加 `/etc/cookbook-release`，不打包仓库源码和凭证。
4. 为发布后的目标包准备有读取权限的 GitHub 账号和仅授予 `read:packages` 的 [personal access token (classic)](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)。组织启用 SSO 时还需完成授权。代码仓库和包可以有不同的权限，单独检查包的可见性和读权限。

每次实际运行会创建并保留一个新模板，模板就绪后启动一个超时为 60 秒的验证实例。构建、存储、预热及实例可能计费。完整流水线还会使用 Actions 分钟数并在 GHCR 保留镜像版本。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/actions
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
- `SOURCE_IMAGE` 填完整镜像名，例如 `ghcr.io/example/team-app:v1`。路径用小写，显式指定标签，不加协议头。本地验证需要已包含标记文件的镜像。工作流会自动生成该变量。
- `GHCR_USERNAME` 填令牌所属的 GitHub 用户名，`GHCR_PASSWORD` 填第一步准备的只读令牌。SDK 会通过 CreateTemplate 请求将这两项传给阿里云构建服务。请勿打印请求体或打开含凭证的调试日志。

## 第四步 · 执行和核对

### 在 GitHub 私有仓库手动发布

1. 保留 `examples/actions/` 目录，将其中的 `publish.yml` 复制为仓库根目录的 `.github/workflows/publish.yml`，提交到默认分支。若只将本例内容放在仓库根目录，把工作流的 `working-directory` 改为 `.`。无需更改仓库可见性。
2. 在 Settings → Environments 中建立 `sandbox-release`，限制为可信发布分支。将 `SANDBOX_REGION` 和 `GHCR_BASE_IMAGE` 设为环境变量，后者填写第一步确认过的 GHCR 基础镜像完整地址（带标签）。
3. 将 `GHCR_USERNAME`、`GHCR_PASSWORD`、`SANDBOX_TEAM_ID`、`E2B_API_KEY` 和第三步的两项 AccessKey 放入该环境的 Secrets。使用临时身份时再设置安全令牌，确保有效期覆盖构建。不要上传本地 .env。
4. 允许该仓库的 Actions 读取基础镜像包并写入目标包。确认组织允许创建私有包，已有目标包需检查 Actions 访问权限及私有可见性。工作流仅在推送步骤使用 GitHub 自动签发的 `GITHUB_TOKEN` 登录 GHCR。阿里云拉取镜像使用单独的只读令牌。
5. 在 Actions → Publish Sandbox template 中选择可信分支并点击 Run workflow。预检通过后将推送 `ghcr.io/<owner>/<repo>:run-<运行编号>-<尝试次数>`，路径自动转为小写。查看最后一步的模板 ID 和 `published`、`Released`、`PASS`。如已成功，无需再运行本地命令。

### 有现成标记镜像时只验证模板构建

1. 运行 `python main.py --preflight` 确认变量齐全、镜像名和接入点格式正确。此步不验证网络连通性。
2. 运行 `python main.py --run`，记录返回的模板 ID。在沙箱控制台查看构建状态，最长轮询 20 分钟。
3. 等待 ready 后检查程序打印的 published、Released 和 PASS。模板会保留，验证实例会自动释放。

## 第五步 · 清理和排错

遇到 401 或 403 时，先根据失败步骤区分 Actions 的包写权限和阿里云拉取用的只读权限，再核对包访问权限、令牌有效期及 SSO 授权。拉取超时时先检查构建地域能否访问 GHCR。测试专用令牌在不再需要时撤销。

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。构建超时后先在控制台按 ID 检查状态，重复提交会产生新模板。用完终止验证实例，删除本次新模板及不再需要的发布版本，保留基础镜像。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/publish-a-sandbox-template-with-github-actions)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
