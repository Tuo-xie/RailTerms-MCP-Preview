# RailTerms-MCP 0.1.17 安装与开发
此版包含497条可追溯非官方术语卡、342条来源关联，覆盖234张卡。Python 3.11+；首次安装需可获取 `mcp>=1.21.1,<2` 依赖。Linux Python 3.12.16、Pydantic 2.14.4 的独立测试发现 MCP 1.21.0 及若干较早版本存在上游导入冲突；1.21.1 至 1.30.0 的 18 个现有稳定 1.x 版本均通过三个命令行及 stdio MCP 入口测试。该结果不代表所有Python版本、依赖组合或系统均已实测。查询本地离线。未注册 PyPI。

## 安装
下载 [0.1.17 发布归档](../releases/0.1.17/) 后核对 SHA256SUMS，并选择 wheel 或 sdist。

Windows PowerShell:
```powershell
$archive = "railterms_mcp_reference-0.1.17-py3-none-any.whl"  # 或 railterms_mcp_reference-0.1.17.tar.gz
$entry = @(Get-Content .\SHA256SUMS | Where-Object { $_ -match ("^[0-9a-fA-F]{64}\s+" + [regex]::Escape($archive) + "$") })
if ($entry.Count -ne 1) { throw "Missing or ambiguous archive checksum" }
$expected = ($entry[0] -split "\s+")[0]
$actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash
if ($actual -ine $expected) { throw "Archive SHA256 mismatch; do not install" }
python -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "venv failed" }
.\.venv\Scripts\python.exe -m pip install (Join-Path $PWD $archive)
if ($LASTEXITCODE -ne 0) { throw "Install failed" }
.\.venv\Scripts\railterms-lookup.exe --lookup 电力机车
.\.venv\Scripts\railterms-candidates.exe --find "铁路术语：货物周转量"
```
Linux/macOS:
```sh
(
set -e
archive=railterms_mcp_reference-0.1.17-py3-none-any.whl  # 或 railterms_mcp_reference-0.1.17.tar.gz
entry=$(awk -v name="$archive" '$2 == name { n++; if (NF != 2 || length($1) != 64 || $1 ~ /[^0-9a-fA-F]/) bad=1; else line=$0 } END { if (n != 1 || bad) exit 1; print line }' SHA256SUMS) || { echo "Missing, duplicate or invalid archive checksum" >&2; exit 1; }
if command -v sha256sum >/dev/null 2>&1; then
  printf '%s\n' "$entry" | sha256sum -c - || exit 1
elif command -v shasum >/dev/null 2>&1; then
  printf '%s\n' "$entry" | shasum -a 256 -c - || exit 1
else
  echo "No SHA-256 verifier found" >&2; exit 1
fi
python3 -m venv .venv
.venv/bin/python -m pip install "./$archive"
.venv/bin/railterms-lookup --lookup "Track Board"
.venv/bin/railterms-candidates --find "铁路术语：货运总周转量"
)
```
校验步骤自动选择系统已有的 sha256sum 或 shasum。如果选择 sdist，先修改 archive 变量为对应 tar.gz 文件名，校验和安装均使用同一文件，不要只替换 pip 安装参数；不需要单独安装其他 RailTerms 软件包。

## MCP
Windows stdio 客户端配置示例（支持 mcpServers 配置格式的客户端；替换为实际绝对路径，JSON中的反斜杠必须转义）：

```json
{
  "mcpServers": {
    "railterms-card": {
      "command": "D:\\RailTerms\\.venv\\Scripts\\railterms-lookup.exe",
      "args": ["--stdio"]
    },
    "railterms-candidates": {
      "command": "D:\\RailTerms\\.venv\\Scripts\\railterms-candidates.exe",
      "args": ["--stdio"]
    },
    "railterms-standards": {
      "command": "D:\\RailTerms\\.venv\\Scripts\\railterms-standards.exe",
      "args": ["--stdio"]
    }
  }
}
```

此为配置语法示例，尚非Windows或具体GUI客户端实测。查询CLI进程输出UTF-8 JSON字节；CMD直接重定向、直接捕获进程字节（例如Python subprocess的bytes模式）及PowerShell 7.4+直接重定向本机stdout可保持字节。旧版PowerShell可能解码并重新编码，不能假定输出文件仍为UTF-8；读取时按实际文件编码，或使用明确的字节捕获方式。参见[微软重定向说明](https://learn.microsoft.com/zh-cn/powershell/module/microsoft.powershell.core/about/about_redirection?view=powershell-7.4)。MCP的stdio协议使用自己的编码处理，不在协议stdout添加日志。

在支持 stdio 的客户端中配置 `railterms-lookup --stdio` 、`railterms-candidates --stdio` 和 `railterms-standards --stdio` 三个独立进程（各自使用虚拟环境命令的绝对路径）。标准关联服务提供 `lookup_standard_references`，调用示例 `{"query":"轨枕","as_of":"2026-12-28"}`，不联网、不提供正文。见[标准关联说明](STANDARD-REFERENCES.md)。精确服务提供 `lookup_education_card`，候选服务提供 `find_education_candidates`。调用参数分别为 `{"query":"CN-VEH-01"}` 与 `{"query":"铁路术语：货运总周转量","rail_context":true}`。只在用户确有铁路教育语境时指定 rail_context。无未知同义词推断；欧盟词形只在明确欧盟语境时纳入。候选检索不提供答案正文，按唯一ID再精确查卡；未核英文保留空值，不用独立旁证填入原卡英文。CC0 社区标签中，完整词形 `guide dog`、`Chunyun` 可通过精确查询服务检索；候选查询须明确铁路语境并匹配完整标签（如 `{"query":"铁路术语：guide dog","rail_context":true}`）。`service dog` 仅随服务犬原卡展示（按中文词形或唯一卡片 ID 查询），不作为英文索引。社区标签不等于审定英译、原卡正式英文或跨法域同义词，也不加入标准关联索引。独立中文相关词形旁证仅在明确中国铁路语境、完整词形查询时提供候选，例如 `{"query":"铁路术语：站台","rail_context":true}`；标记 `RELATED_WORD_FORM_ONLY`，不是原卡规范同义或正式词形，不改变精确查询、标准关联和原卡权利。全量数据、来源和权利见[数据目录](../railterms_education/payload/)与[权利说明](../RIGHTS.md)。

## 直接从源码安装和开发
在仓库根运行；源码资源校验的是精确字节，保留仓库现有 .gitattributes 的 LF 规则（含Windows），不要转换为CRLF或重新保存/归一化后重做摘要。Windows PowerShell运行开发测试前设置 $env:PYTHONUTF8="1" 和 $env:PYTHONIOENCODING="utf-8"；这同时令既有subprocess文本测试按UTF-8读取。检查编码问题不要绕过摘要。
```sh
python -m pip install .
python -m pip install build
python -m build
python -B tests/check_cards.py
python -B tests/test_candidate_navigation.py
python -B -m unittest discover -s tests
python -B tests/test_community_english.py
```
不需要先生成额外的空框架或旧配方。固定资源清单见 railterms_education/manifest.py；修改词卡、加载器或清单需重新进行来源核对与测试。开发回归结果不等于独立语义准确率或专业审批。0.1.17 仍是非官方参考工具，不构成现场安全、运营、施工或合规判断。110项源码开发回归测试已通过。Windows/macOS及图形客户端尚未实机验收；本项目不把开发回归代替模型对照验证。
