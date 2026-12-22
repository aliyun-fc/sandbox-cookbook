---
last_updated: 2026-12-22
---

# 用云效 Flow 发布 Sandbox 模板

如何将代码版本交付为可运行模板？云效 Flow 从 Codeup 检出代码，在内地私有构建集群用同地域 ACR 基础镜像构建新版本，再通过阿里云 SDK 创建模板。模板就绪后用一个短时实例验证镜像中的标记文件。

## 做完后怎样判断成功

输出 template 和新 ID，状态达到 ready，读取到 published。记下 ID 以便复用或清理。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。需要 sandbox:CreateTemplate、sandbox:GetTemplate 和读取、清理本次模板的权限。选择同账号、同一中国内地地域的 ACR 企业版、VPC、交换机和沙箱。ACR 的 VPC 绑定必须已生效，安全组允许访问仓库 HTTPS 443。流水线还需能访问该 VPC 的构建机。

准备符合[镜像要求](https://help.aliyun.com/zh/agent-sandbox/build-a-template-using-a-custom-image)的 linux/amd64 镜像。请从 ACR 实例页面复制带 `-registry-vpc` 的内网镜像地址和确定的版本标签。测试镜像需含 /etc/cookbook-release，内容为 published。

验证时启动一个 60 秒沙箱。创建并保留一个新模板，构建、存储和预热可能计费。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/flow
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。
管理接口另需 SANDBOX_REGION、SANDBOX_TEAM_ID、ALIBABA_CLOUD_ACCESS_KEY_ID 和 ALIBABA_CLOUD_ACCESS_KEY_SECRET。使用临时身份时同时提供 ALIBABA_CLOUD_SECURITY_TOKEN。原生 SDK 自动使用 sandbox.<region>.aliyuncs.com，AccessKey 与沙箱 API Key 各有用途。

另填以下四项，网络 ID 均取自 ACR 绑定所在的 VPC。只允许同地域内网仓库；公网地址和跨地域拉取会在创建前失败。

```dotenv
SOURCE_IMAGE=
ACR_VPC_ID=
ACR_VSWITCH_ID=
ACR_SECURITY_GROUP_ID=
```

例如杭州镜像地址格式为 `<实例前缀>-registry-vpc.cn-hangzhou.cr.aliyuncs.com/<命名空间>/<镜像>:<版本>`。构建模板时无需把镜像仓库的永久密码交给沙箱。

## 第四步 · 执行和核对

有现成标记镜像时，可在本地执行以下命令验证交付后半程。完整流水线按后文配置，两种入口任选一个，避免重复创建。

1. 运行 `python main.py --preflight` 确认变量齐全、镜像地址与地域匹配。此步不验证网络连通性。
2. 运行 `python main.py --run`，记录返回的模板 ID。在沙箱控制台查看构建状态，最长轮询 20 分钟。
3. 等待 ready 后检查程序打印的 published、Released 和 PASS。模板会保留，验证实例会自动释放。

### 用云效 Flow 完成镜像构建与发布

1. 将有权发布的代码放在云效 Codeup 中，保留 examples/flow 路径。创建 YAML 流水线，把 publish.yml 中的仓库地址、分支和私有构建集群 ID 替换成自己的配置。若只复制本目录到仓库根，删除 YAML 中的 cd 命令。
2. 选择位于内地且能访问 ACR 内网的 Linux amd64 构建机，需有 Docker、Python 3.11 或 3.12、venv 和阿里云 PyPI 镜像访问能力。
3. 在云效变量中设置第三步的全部必要参数。SOURCE_IMAGE 使用新版本标签，ACR_BASE_IMAGE 指向同一 ACR 仓库服务中已验证的基础镜像。两者不可相同。启用仓库标签不可变策略，防止覆盖已有版本。
4. 将 ACR_USERNAME、ACR_PASSWORD 和所有云凭证设为私密变量，仅向可信分支开放。推送身份只需要读取基础镜像和向目标仓库写入的权限。此身份只用于构建机登录。
5. 手动运行，检查构建及推送日志，再按上述步骤核对模板 ID 与标记。发布会保留镜像和模板，可能产生费用。参见[云效流水线源](https://help.aliyun.com/zh/yunxiao/user-guide/pipeline-sources)和[构建集群](https://help.aliyun.com/zh/yunxiao/user-guide/analysis-of-key-concepts-of-pipeline)。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。构建超时后先在控制台按 ID 检查状态，重复提交会产生新模板。用完终止验证实例，删除本次新模板及不再需要的镜像版本。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/build-a-template-using-a-custom-image)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
