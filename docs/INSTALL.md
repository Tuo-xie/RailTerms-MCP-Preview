# RailTerms-MCP 0.1.9 安装与开发
此版包含416条可追溯非官方术语卡。Python 3.11+；首次安装需可获取 MCP SDK 依赖。查询本地离线。未注册 PyPI。

## 安装
下载 [0.1.9 发布归档](../releases/0.1.9/) 后核对 SHA256SUMS，并选择 wheel 或 sdist。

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
.\.venv\Scripts\railterms-lookup.exe --lookup 电力机车
.\.venv\Scripts\railterms-candidates.exe --find "铁路术语：货物周转量"
```
Linux/macOS:
```sh
(
set -e
wheel=railterms_mcp_reference-0.1.9-py3-none-any.whl
entry=$(awk -v name="$wheel" '$2 == name { n++; if (NF != 2 || length($1) != 64 || $1 ~ /[^0-9a-fA-F]/) bad=1; else line=$0 } END { if (n != 1 || bad) exit 1; print line }' SHA256SUMS) || { echo "Missing, duplicate or invalid wheel checksum" >&2; exit 1; }
printf '%s\n' "$entry" | sha256sum -c - || exit 1
python3 -m venv .venv
.venv/bin/python -m pip install ./railterms_mcp_reference-0.1.9-py3-none-any.whl
.venv/bin/railterms-lookup --lookup "Track Board"
.venv/bin/railterms-candidates --find "铁路术语：货运总周转量"
)
```
macOS 可将校验步骤中的 `sha256sum -c -` 替换为 `shasum -a 256 -c -`。sdist 把安装路径替换为对应 tar.gz；不需要单独安装其他 RailTerms 软件包。

## MCP
在支持 stdio 的客户端中配置 `railterms-lookup --stdio` 、`railterms-candidates --stdio` 和 `railterms-standards --stdio` 三个独立进程（各自使用虚拟环境命令的绝对路径）。标准关联服务提供 `lookup_standard_references`，调用示例 `{"query":"轨枕","as_of":"2026-12-28"}`，不联网、不提供正文。见[标准关联说明](STANDARD-REFERENCES.md)。精确服务提供 `lookup_education_card`，候选服务提供 `find_education_candidates`。调用参数分别为 `{"query":"CN-VEH-01"}` 与 `{"query":"铁路术语：货运总周转量","rail_context":true}`。只在用户确有铁路教育语境时指定 rail_context。无未知同义词推断；欧盟词形只在明确欧盟语境时纳入。候选检索不提供答案正文，按唯一ID再精确查卡；未核英文保持空值。全量数据、来源和权利见[数据目录](../railterms_education/payload/)与[权利说明](../RIGHTS.md)。

## 直接从源码安装和开发
在仓库根运行：
```sh
python -m pip install .
python -m pip install build
python -m build
python -B tests/check_cards.py
python -B tests/test_candidate_navigation.py
```
不需要先生成额外的空框架或旧配方。固定资源清单见 railterms_education/manifest.py；修改词卡、加载器或清单需重新进行来源核对与测试。开发回归结果不等于独立语义准确率或专业审批。0.1.9 仍是非官方参考工具，不构成现场安全、运营、施工或合规判断。Windows/macOS及图形客户端尚未实机验收；实际已验证平台为 Linux Python 3.12。
