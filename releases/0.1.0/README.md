# RailTerms MCP 0.1.0 · 非官方铁路专业术语参考工具

这是可独立安装的参考包，含 224 条来源可追溯术语（中文、已核的原刊英文词形、出处和独立释义）。不是官方认证或现场、操作、安全、工程、现行法规依据。软件 Apache-2.0；原创解释 CC BY 4.0；上游来源权利按各自归属及条款，见归档内的 LICENSE、RIGHTS.md、ATTRIBUTION.md、NOTICE、NOTICE.upstream。

**下载**：[wheel（推荐）](railterms_mcp_reference-0.1.0-py3-none-any.whl) · [源码发行归档](railterms_mcp_reference-0.1.0.tar.gz) · [SHA256SUMS](SHA256SUMS)。请在所选固定版本提交的该目录下载文件并核对 SHA-256；无需 PyPI 包名注册。需 Python 3.11+；本版本的归档在 Linux / Python 3.12.16 实测安装；下述 Windows 通用命令和 macOS、各 MCP 客户端 GUI 未实测。

Windows PowerShell（先进入下载文件所在目录）：
```powershell
Get-FileHash .\railterms_mcp_reference-0.1.0-py3-none-any.whl -Algorithm SHA256
py -3.11 -m venv D:\RailTerms\.venv
D:\RailTerms\.venv\Scripts\python.exe -m pip install .\railterms_mcp_reference-0.1.0-py3-none-any.whl
D:\RailTerms\.venv\Scripts\railterms-education-cards.exe --lookup "站厅"
```
Linux / macOS（通用命令；macOS 未实测）：
```sh
shasum -a 256 railterms_mcp_reference-0.1.0-py3-none-any.whl
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.0-py3-none-any.whl
.venv-railterms/bin/railterms-education-cards --lookup "站厅"
```
查询候选的历史兼容命令为 `railterms-education-candidates --find "铁路术语：乘客信息系统"`。将两个命令的绝对路径与 `--stdio` 加入 AI 客户端 MCP 配置，详细配置见 [参考包安装与 MCP 接入](../../packaging/education-companion/README.md)。MCP 使用既有工具名、参数与状态，兼容历史接口；默认原程序五工具仍独立，未安装本参考包不会凭空获得知识库。若已装旧独立教育 companion 包，用新虚拟环境避免路径冲突。

pip 安装时正常获取 SDK 依赖；需要离线安装须有可信完整 wheelhouse，而不是只下载项目 wheel。安装后本地查询无需网络或模型。
