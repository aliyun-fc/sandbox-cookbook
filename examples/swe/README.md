---
last_updated: 2026-12-22
---

# 修复一个缺陷并独立判分

怎样把软件修复和判分分开，避免直接采信 Agent 的成功声明？本机控制器提交一个会失败的求和函数，观察失败结果。选择内置修复或向模型请求一份新函数，生成统一补丁，再在独立 Python 子进程中用未提供给模型的样本评分。

## 做完后怎样判断成功

先出现 red，接着输出通过的测试数和 output/fix.patch。查看补丁，确认只改了 calc.py。

## 第一步 · 准备运行环境

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，优先将 Base Runtime 复制到该 Team，等状态为 ready 后把模板 ID 填入 BASE_TEMPLATE。未填写时使用官网内置的 code-interpreter-v1 执行相同命令。需要 python3。默认以固定补丁演练，不调用模型。需要真实模型修复时设 USE_MODEL=1，并填写下文百炼参数。

实际运行创建一个最长 150 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。模型模式发送合成缺陷和失败信息并产生一次推理费用。生成代码只在无私有挂载的沙箱中执行。本地保存差异文件，复跑前移走旧补丁。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/swe
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

在[百炼控制台获取华北 2（北京）按量付费 API Key](https://help.aliyun.com/zh/model-studio/get-api-key)，填入 `DASHSCOPE_API_KEY`。推荐同时填写同一业务空间的 `BAILIAN_WORKSPACE_ID`，只填 ID。留空使用北京公共接入点，若当前账号或模型需要专属域名，请补填 ID。默认模型为 [qwen3.6-flash](https://help.aliyun.com/zh/model-studio/qwen3-6-flash)，可通过 BAILIAN_MODEL 切换同地域已授权的千问模型。沙箱与百炼密钥分别配置。

```dotenv
USE_MODEL=0
DASHSCOPE_API_KEY=
BAILIAN_WORKSPACE_ID=
BAILIAN_MODEL=
```

## 第四步 · 执行和核对

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 从 ORIGINAL 开始检查减法为何无法通过加法测试。
   - 第一次执行只展示一组失败输入，之后控制器接收新源码并在本机形成 unified diff。
   - 独立子进程还会测试负数和零。
   - 固定补丁模式方便排除模型随机性的影响。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若判分失败，请检查模型是否返回了 Markdown 围栏。这是最小判分示例，评分进程与修复共用实例，不用于对抗性评测或报告 SWE-bench 分数。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/building-the-swe-agent)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
