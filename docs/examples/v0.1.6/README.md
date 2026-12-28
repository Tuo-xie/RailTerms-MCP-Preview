# RailTerms 0.1.6 本机查词与证据核对

先运行单文件 evidence.py。它会启动本机 MCP 服务，查询后退出。安装需要联网，直连查询无需模型、账户或付费接口。只供教育查源。

## 1　安装

把 evidence.py 放进一个空目录，打开该目录的终端。使用 Python 3.11 或更新版本，示例选 3.12。下面的命令固定到[发布校验清单](https://raw.githubusercontent.com/Tuo-xie/RailTerms-MCP-Preview/bfd0b4ac06c0a713872b254dfd081979f8a5cd50/releases/0.1.6/SHA256SUMS)，遇到校验失败请停止。

### Windows PowerShell

示例目录为 D:\RailTerms\demo。安装 Python 3.12 并启用 py 启动器。

```powershell
py -3.12 -m venv .venv
$wheel = "railterms_mcp_reference-0.1.6-py3-none-any.whl"
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/Tuo-xie/RailTerms-MCP-Preview/bfd0b4ac06c0a713872b254dfd081979f8a5cd50/releases/0.1.6/$wheel" -OutFile $wheel -ErrorAction Stop
if ((Get-FileHash $wheel -Algorithm SHA256).Hash -ne "b4b585bc4a797141e9364024db719f0989b1381ed0cb802385a84a658588f1b7") { throw "校验失败" }
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install $wheel "mcp==1.29.0"
& $python -X utf8 evidence.py 轨枕
```

### Linux Bash

确保已安装 python3.12 和 venv、curl、sha256sum。

```bash
set -e
python3.12 -m venv .venv
wheel=railterms_mcp_reference-0.1.6-py3-none-any.whl
curl -fSL "https://raw.githubusercontent.com/Tuo-xie/RailTerms-MCP-Preview/bfd0b4ac06c0a713872b254dfd081979f8a5cd50/releases/0.1.6/$wheel" -o "$wheel"
echo "b4b585bc4a797141e9364024db719f0989b1381ed0cb802385a84a658588f1b7  $wheel" | sha256sum -c -
.venv/bin/python -m pip install "./$wheel" 'mcp==1.29.0'
.venv/bin/python -X utf8 evidence.py 轨枕
```

## 2　查词和读结果

首例应显示 CN-CORE-01、sleepers 和原卡出处。再次查询只需替换最后的参数。下列命令在 Linux 执行，Windows 请把开头的 `.venv/bin/python` 换成 `& .\.venv\Scripts\python.exe`。

```bash
.venv/bin/python -X utf8 evidence.py 月球磁轨旅行券
.venv/bin/python -X utf8 evidence.py '只写了“正线”，能确定是哪个领域吗？'
.venv/bin/python -X utf8 evidence.py 'Ballastless Track'
.venv/bin/python -X utf8 evidence.py CN-CORE-01 --as-of 2026-12-29
.venv/bin/python -X utf8 evidence.py 高铁无轨站
```

- 先查完整词形或 ID。未命中时看“导航原结果”。NOT_FOUND 表示本库没查到，CLARIFY 请补充语境。有多个候选时先请用户确认，再按 ID 查询。
- Ballastless Track 命中无砟轨道。原卡英文为空，独立研究 DOI 是 10.12677/hjce.2025.145117。原卡文献和补证分别显示，不把研究用词当作审定译名。
- 只有唯一命中才用卡 ID 查标准。日期单独传入。先看“查询状态”和“依据”。UNKNOWN 保持未知，即使核查日曾为现行。NO_REFERENCES 表示本库未关联题录。标准题名不能证明标准正文收录该词。
- 输出为 JSON。“词卡原结果”“导航原结果”“标准原结果”保留服务器业务数据。上方摘要由脚本提取。若另接模型，生成文字单列，不得覆盖状态、来源或空值。

### 可选的本地口语提示

先查 `火车头`。只有用户确认指铁路领域时，才改用 `--railway 火车头`。本地提示需再次确认，确认后另查 `CN-VEH-06`。比喻、否定和非铁路问句不加此开关。它不会强制服务器开启 rail_context。仅在两次查询都未命中时，才对完整输入“火车头”“营业长度”提示候选，对“送了多少人次”询问口径。依据见[第14版国际外观设计分类表第50页102035](https://www.cnipa.gov.cn/attach/0/07d31c8d62ed467d81f3a65b6d29112e.pdf#page=50)和[铁路行业统计调查制度第32页第2、11、12项](https://www.nra.gov.cn/xxgk/gkml/ztjg/gfzd/gfxw/zuti/other/202408/P020240828588968114878.pdf#page=32)。

## 3　可选客户端接入（文档核对）

以下配置直接启动服务器，不运行 evidence.py，因而没有脚本的强制查源、本地提示和结果保护。只在可信测试工作区使用，已有配置只合并三个条目。客户端对话可能需要登录或将内容发送给模型服务。

- [Qwen Code v0.33.1](https://github.com/QwenLM/qwen-code/blob/v0.33.1/README.md) 在项目根目录用 `.mcp.json`，运行 [qwen mcp list](https://github.com/QwenLM/qwen-code/blob/v0.33.1/packages/cli/src/commands/mcp/list.ts)。出现 Pending approval 时先核对程序路径，再逐个批准。
- [Kimi Code CLI 2.11.1](https://github.com/MoonshotAI/kimi-code/blob/%40moonshot-ai%2Fkimi-code%402.11.1/docs/zh/customization/mcp.md) 在仓库根目录用 `.kimi-code/mcp.json`，在会话输入 `/mcp`。请使用上述固定版本的 Kimi Code CLI；官方二进制发行包无需另装 Node.js。

任选一份，将三处示例目录换成实际绝对路径。Windows JSON 内要保留双反斜杠。

Windows
```json
{
  "mcpServers": {
    "rail-lookup": {"command":"D:\\RailTerms\\demo\\.venv\\Scripts\\railterms-lookup.exe","args":["--stdio"]},
    "rail-candidates": {"command":"D:\\RailTerms\\demo\\.venv\\Scripts\\railterms-candidates.exe","args":["--stdio"]},
    "rail-standards": {"command":"D:\\RailTerms\\demo\\.venv\\Scripts\\railterms-standards.exe","args":["--stdio"]}
  }
}
```

Linux
```json
{
  "mcpServers": {
    "rail-lookup": {"command":"/home/me/rail/.venv/bin/railterms-lookup","args":["--stdio"]},
    "rail-candidates": {"command":"/home/me/rail/.venv/bin/railterms-candidates","args":["--stdio"]},
    "rail-standards": {"command":"/home/me/rail/.venv/bin/railterms-standards","args":["--stdio"]}
  }
}
```

连接后检查工具列表是否包含 lookup_education_card、find_education_candidates、lookup_standard_references。只有看到工具请求和返回才能确认实际调用。未实测 Windows、GUI、两款客户端或全新机器安装。

## 许可

示例脚本按 [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0)；原创教程文字按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 随项目署名，改编时注明变更。查询输出保留各卡来源、权利及适用范围，第三方材料和官方题录不随示例统一改许可。
