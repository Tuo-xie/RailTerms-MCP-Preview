# RailTerms-MCP 0.1.9

非官方铁路专业术语参考工具：416条有出处、权利声明和范围的知识卡。已核英文保留实际词形；未核英文为空。保留独立研究英文证据（8个可检索研究原词形、2个不索引的范围线索，不改原卡英文与许可，非官方译名）。三项只读 MCP 服务，其中包含标准及文书关联查询（195条来源关联，覆盖102张现有卡），离线本地查询。软件代码 Apache-2.0；原创释义 CC BY 4.0；各来源材料权利见[权利说明](../../RIGHTS.md)、发行档案中的 NOTICE、NOTICE.upstream、ATTRIBUTION.md 与每张知识卡。

| 文件 | 下载 |
| --- | --- |
| Wheel（推荐） | [railterms_mcp_reference-0.1.9-py3-none-any.whl](railterms_mcp_reference-0.1.9-py3-none-any.whl) |
| Source distribution | [railterms_mcp_reference-0.1.9.tar.gz](railterms_mcp_reference-0.1.9.tar.gz) |
| SHA256 | [SHA256SUMS](SHA256SUMS) |

安装前核验校验和。需要 Python 3.11+；首次安装 MCP SDK 依赖需可用依赖源。未在 PyPI 注册发行名。完整[安装、源码构建与 MCP 教程](../../docs/INSTALL.md)。

Linux 示例（下载到当前目录）：

```sh
(
set -e
wheel=railterms_mcp_reference-0.1.9-py3-none-any.whl
entry=$(awk -v name="$wheel" '$2 == name { n++; if (NF != 2 || length($1) != 64 || $1 ~ /[^0-9a-fA-F]/) bad=1; else line=$0 } END { if (n != 1 || bad) exit 1; print line }' SHA256SUMS) || { echo "Missing, duplicate or invalid wheel checksum" >&2; exit 1; }
printf '%s\n' "$entry" | sha256sum -c - || exit 1
python3 -m venv .venv
.venv/bin/python -m pip install ./railterms_mcp_reference-0.1.9-py3-none-any.whl
.venv/bin/railterms-lookup --lookup 岩溶隧道
.venv/bin/railterms-candidates --find "铁路术语：铁水联运"
.venv/bin/railterms-standards --lookup 轨枕
)
```

Windows PowerShell:

```powershell
$wheel = "railterms_mcp_reference-0.1.9-py3-none-any.whl"
$entry = @(Get-Content .\SHA256SUMS | Where-Object { $_ -match ("^[0-9a-fA-F]{64}\s+" + [regex]::Escape($wheel) + "$") })
if ($entry.Count -ne 1) { throw "Missing or ambiguous wheel checksum" }
$expected = ($entry[0] -split "\s+")[0]
$actual = (Get-FileHash -LiteralPath $wheel -Algorithm SHA256).Hash
if ($actual -ine $expected) { throw "Wheel SHA256 mismatch; do not install" }
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\railterms_mcp_reference-0.1.9-py3-none-any.whl
.\.venv\Scripts\railterms-lookup.exe --lookup 到发线
.\.venv\Scripts\railterms-candidates.exe --find "铁路术语：铁水联运"
.\.venv\Scripts\railterms-standards.exe --lookup 轨枕
```

标准关联只提供官方题录、版本与来源核验记录，不含标准正文或重分发许可；未来或未核历史日期状态为UNKNOWN。详见[标准关联说明](../../docs/STANDARD-REFERENCES.md)。本工具用于一般教育和术语参考，不是审定术语、现行标准正文、现场操作指导或专业安全依据。实际验证平台为 Linux / Python 3.12；未在 Windows/macOS 或图形客户端实机验收。

## 相对 0.1.8 的变化

新增旅游专线产品、旅游票制产品、四网融合、干线铁路和爱心预约。新增 18 条来源关联，补充 3 条关联与 4 张旧卡的出处信息。10 项独立英文证据保持不变。更正行李运输损失凭证的独立浅释，并修正固定版 Kimi Code CLI 二进制安装说明。
