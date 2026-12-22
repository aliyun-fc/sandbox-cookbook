---
last_updated: 2026-12-22
---

# 把沙箱图表交给视觉模型复核

视觉模型能否从渲染后的图中识别最高柱？生成 A、B、C 三根柱子。把 PNG 发送给视觉模型，校验它单独返回 B。

## 做完后怎样判断成功

输出 B 和 output/result.png。打开图片核对坐标、图例和样本，程序检查答案及 PNG 文件头。

## 第一步 · 准备运行环境

**先选择运行方式。** 初次体验建议在本例 .env 设置 `REPLAY=1`，只配置沙箱，不必申请模型密钥。此模式把本目录的 sample.py 发给真实解释器，验证计算结果和图片，不发送任何模型请求。以下模型配置和费用说明仅适用于 `REPLAY=0` 的完整流程。

在阿里云控制台开通 Agent Sandbox 极速版，选择支持该能力的地域和 Team。在同一 Team 下准备有效的沙箱 API Key，确认你的身份有权使用目标模板。本例可用内置解释器，也可按第三步复制 Code Interpreter。模板要有 numpy、matplotlib 和 pandas。

实际运行创建一个最长 180 秒的计费实例，关闭互联网出站，业务端口要求流量令牌。本机调用模型 2 次，会产生推理费用，向服务发送题目和生成的图片。模型生成的程序只在无外网、无业务凭证的空白沙箱内运行。请勿挂载私有卷。复跑前移走旧图片。

## 第二步 · 安装本例依赖

准备 Python 3.11 或 3.12。在 Cookbook 根目录执行以下命令。单独取得子目录时，从该目录开始并跳过第一行。所有代码和依赖声明都在本目录中。

```bash
cd examples/vision
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell 用 `.venv\Scripts\Activate.ps1` 激活。默认命令只检查导入和本地条件，应看到 `OFFLINE OK`。这一步不会创建资源。

## 第三步 · 配置地域与凭证

已有公共配置可以直接复用。首次独立运行时，复制 `.env.example` 为同目录 `.env`，将需要的字段填在等号右侧。只在本机保存，避免提交或截图。优先级从高到低为进程环境、本例 .env、仓库根 .env、代码默认值。空字段跳过。

填写 SANDBOX_REGION 和 E2B_API_KEY。以杭州为例，地域为 cn-hangzhou，自动绑定 E2B_API_URL 到 https://api.cn-hangzhou.sandbox.aliyuncs.com，E2B_DOMAIN 到 cn-hangzhou.sandbox.aliyuncs.com。若手工设置，两者须匹配同一地域。切换地域时一起更新或移除旧值。

### 复制并使用 Code Interpreter 模板（可选）

1. 在 Agent Sandbox 控制台选择与 `SANDBOX_REGION` 一致的地域，打开[模板市场](https://help.aliyun.com/zh/agent-sandbox/template-marketplace)，找到 **Code Interpreter**。点「查看详情」确认环境符合本例要求。
2. 点「使用此模板」，填写自己的模板名称，例如 `my-code`，选择与 `E2B_API_KEY` 对应的 Team，点「创建」。已有可用副本时跳过创建。
3. 进入「极速版 → 沙箱模板」，选择同一 Team，按刚才的名称搜索。等状态变为 `ready`，从模板详情复制**模板 ID**，同时记下**模板名称**。
4. 在本例 `.env` 中找到 `CODE_TEMPLATE`，推荐填入副本 ID。也可按[模板名称](https://help.aliyun.com/zh/agent-sandbox/template-name)引用。下方两种写法只保留一种，替换尖括号及其中的内容。

```dotenv
CODE_TEMPLATE=<复制后的模板 ID>
# 按名称运行时，删除上一行并取消下一行的注释
# CODE_TEMPLATE=my-code
```

只填自己 Team 中的副本名称或 ID。不要填市场卡片标题、镜像地址或沙箱实例 ID。未指定时使用内置 `code-interpreter-v1`。

在[百炼控制台获取华北 2（北京）按量付费 API Key](https://help.aliyun.com/zh/model-studio/get-api-key)，填入 `DASHSCOPE_API_KEY`。推荐同时填写同一业务空间的 `BAILIAN_WORKSPACE_ID`，只填 ID。留空使用北京公共接入点，若当前账号或模型需要专属域名，请补填 ID。默认模型为 [qwen3.6-flash](https://help.aliyun.com/zh/model-studio/qwen3-6-flash)，可通过 BAILIAN_MODEL 切换同地域已授权的千问模型。沙箱与百炼密钥分别配置。 VISION 复核可单独指定 BAILIAN_VISION_MODEL，须支持图片输入。

```dotenv
REPLAY=0
DASHSCOPE_API_KEY=
BAILIAN_WORKSPACE_ID=
BAILIAN_MODEL=
BAILIAN_VISION_MODEL=
```

## 第四步 · 执行和核对

固定脚本模式同样执行下列两条命令。看到 REPLAY 时，跳过模型相关步骤，检查 sample.py 的输入和 output/result.png。完整模式会把模型返回的 Python 交给远程解释器，只运行可信任务。

1. 执行 `python main.py --preflight`，看到 `CONFIG OK` 说明本地配置符合格式，服务端权限仍需实际请求确认。
2. 执行 `python main.py --run`。从 main.py 的 run 函数观察以下过程。
   - 固定脚本可检查 A、B、C 三根柱子的相对高度。
   - 只有完整模式会将 PNG 转成数据 URL 并再次发送，第二次调用应只返回字母 B。
3. 对照前面的成功标准检查输出。检查终端的 Created、Releasing、Released 和最终 PASS。只有业务检查和实例释放都成功才会出现 PASS。

## 第五步 · 清理和排错

runtime.py 在 finally 中终止本次实例。如发生进程强退、创建请求超时或没有看到 Released，请到对应地域和 Team 的沙箱列表按创建时间和本次 ID 核实，必要时只终止本次实例，再考虑重跑。若工具返回字段或代码围栏不匹配，先核对模型能力。模型输出有随机性，检查任务要求和绘图依赖后再重跑。若出现鉴权问题，先检查凭证有效期、地域和 Team 归属。程序避免输出请求体和原始异常，请在控制台查看本次操作记录。

参考[阿里云官方教程](https://help.aliyun.com/zh/agent-sandbox/run-code)、[SDK 接入参数](https://help.aliyun.com/zh/agent-sandbox/e2b-sdk-integration-parameter-description)和[兼容范围](https://help.aliyun.com/zh/agent-sandbox/e2b-compatibility-explanation)。本例只覆盖文中列出的验证步骤。
