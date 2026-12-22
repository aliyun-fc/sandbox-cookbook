---
last_updated: 2026-12-22
---

# 用阿里云 SDK 构建 Base 模板

公共模板缺少项目文件时，如何把它预置在镜像中？使用 CreateTemplate 提交官方二代 Base 镜像和写入标记的 RUN 步骤，每 10 秒查询一次状态。仅在 ready 后启动验证实例。

## 做完后怎样判断成功

输出 template 和新 ID，状态达到 ready，读到 baked 标记。记下 ID 以便复用或清理。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key。本例通过 `main.py --run` 直接从官方镜像创建新模板，无需预先复制模板或提供模板 ID。需要 sandbox:CreateTemplate、sandbox:GetTemplate 和读取、清理本次模板的权限。确认目标地域提供 `runtime-v2/base:v0.1.5`，模板规格为 2 核、2048 MiB 内存、15360 MiB 磁盘。

验证时启动一个 60 秒沙箱。创建并保留一个新模板，构建、存储和预热可能计费。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/build
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

为构建模板，另填 `SANDBOX_TEAM_ID`、`ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。使用临时身份时同时提供 `ALIBABA_CLOUD_SECURITY_TOKEN`。原生 SDK 使用 RAM 凭证访问 `sandbox.<region>.aliyuncs.com`，验证实例使用同一 Team 的沙箱 API Key。

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 从 build_request 检查镜像地域、generation、USER 和 RUN 步骤。
   - 进入控制台按输出 ID 查看构建日志。
   - 若只看到模板 ID，请等到 ready；只有新实例读到预置的 baked，才证明构建期写入已进入模板。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。构建超时后先在控制台按 ID 检查状态，重复提交会产生新模板。用完终止验证实例，只删除本次新建且不再使用的模板。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/build-and-manage-custom-templates-with-code)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
