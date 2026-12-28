# RailTerms MCP：非官方铁路专业术语参考工具（224 条，0.1.0）

面向可安装、可接入 AI 的铁路术语查询产品。本版本含 224 张来源可追溯的术语卡，可查精确术语、英文原词形与候选，并返回出处、独立释义及适用范围。不是官方审定词典，不是现行规范、法律或现场作业依据。没有已核英文时如实留空。软件 Apache-2.0；各数据来源的权利不统一，项目原创释义按 CC BY 4.0 提供，具体来源权利仍以原出处及署名为准。详见 [NOTICE](NOTICE)、[RIGHTS.md](RIGHTS.md) 与归档内的 ATTRIBUTION.md。

独立分发名称 `railterms-mcp-reference`，版本 0.1.0；原两 CLI 与 MCP 内部工具名保留兼容。若曾安装旧独立 `railterms-mcp-education` 预览包，请使用新的虚拟环境（或先卸载旧独立包），避免两个独立发行版写入相同 Python 模块及命令。原 `railterms-mcp` 默认五工具不变；独立安装不自动启动服务，无需主包。历史 214 条安装配方可追溯到 [固定提交](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/781645e8a7db7ce06b6512739589f65d02243f49/packaging/education-companion)。本项目不代表官方认可。安装文件从项目仓库发行目录获取，不要求 PyPI 注册。

## 下载即装（发行归档）

从本仓库所选固定版本的发行目录 [releases/0.1.0/](../../releases/0.1.0/)（GitHub 仓库 Tuo-xie/RailTerms-MCP-Preview）下载 wheel、sdist 与 SHA256SUMS；如果另有正式 GitHub Release，也可从该版本的资产下载。核对文件名和 SHA-256，避免混用其他版本。优先 wheel；sdist 需要构建工具。安装需 Python 3.11+（本版本实测 Linux/Python 3.12；Windows 命令及 GUI 未实测）。在保存 wheel 的目录中核对 SHA-256 与随附清单后运行：

Windows PowerShell（如 D 盘路径存在）：

```powershell
Get-FileHash .\railterms_mcp_reference-0.1.0-py3-none-any.whl -Algorithm SHA256
py -3.11 -m venv D:\RailTerms\.venv
D:\RailTerms\.venv\Scripts\python.exe -m pip install .\railterms_mcp_reference-0.1.0-py3-none-any.whl
D:\RailTerms\.venv\Scripts\railterms-education-cards.exe --lookup "站厅"
D:\RailTerms\.venv\Scripts\railterms-education-candidates.exe --find "铁路术语：乘客信息系统"
```

Linux/macOS：

```sh
shasum -a 256 railterms_mcp_reference-0.1.0-py3-none-any.whl
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.0-py3-none-any.whl
.venv-railterms/bin/railterms-education-cards --lookup "站厅"
.venv-railterms/bin/railterms-education-candidates --find "铁路术语：乘客信息系统"
```

安装时正常解析 MCP SDK 依赖；如果完全离线，须有可信完整本地 wheelhouse（用 --no-index --find-links <目录>），不是单 wheel 自带所有依赖。安装后本地查询不依赖网络或模型。无需从 PyPI 查找本包名称。

## 1. 取得包含本配方的源码

```sh
git -c core.autocrlf=false clone https://github.com/Tuo-xie/RailTerms-MCP-Preview.git
cd RailTerms-MCP-Preview
git rev-parse HEAD
```

如需复验指定版本，请检出项目中明确包含本目录的**配方提交**，而不是直接检出数据基线。例如先取得该配方提交完整 SHA，再运行 `git -c core.autocrlf=false checkout --detach <配方提交SHA>`（替换占位符）。

请使用上述**不转换换行的全新检出**，包括 Windows。启用了 `core.autocrlf=true` 的 Git 可能在 clone/checkout 时将 LF 换成 CRLF，源文件的内容即使肉眼相同，固定原始字节的 SHA-256 也会不同，构建会拒绝。若现有工作树已经发生 CRLF 转换，请保留原工作树和本地修改，另建一个全新目录按上述命令 clone/checkout；不要覆盖现有文件、修改固定 SHA 或禁用校验。这些命令只对各次 Git 操作设置选项，无需修改全局 Git 配置。

本版固定的数据与两个检索脚本版本为 `e1e127b0a8549b590b36089750bc981b97a74090`；该基线早于加入配方本身。构建时不依赖可变的 main 内容，而是对本地源码中 13 份 Markdown、两原始脚本以及原 LICENSE/NOTICE 与研究 ATTRIBUTION 作固定 SHA-256 字节校验。任何缺失或不一致停止；不下载替代数据，也不自动放宽校验。后续项目版本更新后请使用与该配方相匹配的源码/新配方，而不是手动修改哈希。可查看 `railterms_education/manifest.py` 中的版本及资源清单。

## 2. 本地构建、安装与查询

需 Python 3.11+；构建环境需 setuptools>=77 和 wheel，stdio 需 MCP SDK（依赖范围 mcp>=1.12,<2）。若依赖未安装，可按常规可信来源在独立虚拟环境安装这些构建/运行依赖；若必须离线，请先准备可信完整本地 wheelhouse。如下离线构建示例假设依赖已具备，不会从索引安装缺少的依赖。

Linux/macOS（从含本配方的仓库根目录开始）：

```sh
python -m venv .venv-education
# 在该虚拟环境中预先准备 setuptools>=77、wheel、mcp
.venv-education/bin/python packaging/education-companion/stage.py --output ../education-build
# output 必须是仓库之外的新目录，不能已存在
.venv-education/bin/python -m pip wheel --no-index --no-deps --no-build-isolation -w ../education-wheels ../education-build
.venv-education/bin/python -m pip install --no-index --no-deps ../education-wheels/railterms_mcp_reference-0.1.0-py3-none-any.whl
.venv-education/bin/railterms-education-cards --lookup "轨枕"
.venv-education/bin/railterms-education-candidates --find "铁路术语：整车运输"
```

若需构建 sdist，用已准备好的同一解释器进入仓库外的 staging 目录，再调用标准 setuptools 构建后端；例如在 Linux/macOS 仓库根运行：

```sh
repo_dir="$(pwd)"
cd ../education-build
"$repo_dir/.venv-education/bin/python" -c 'import setuptools.build_meta as b; print(b.build_sdist("../education-dist")); print(b.build_wheel("../education-dist"))'
cd "$repo_dir"
```

Windows PowerShell 示例（通用路径示例，Windows 实际执行和各客户端图形界面尚未验证）：

```powershell
python -m venv .venv-education
# 在该虚拟环境中预先准备 setuptools>=77、wheel、mcp
.\.venv-education\Scripts\python.exe packaging/education-companion/stage.py --output ..\education-build
.\.venv-education\Scripts\python.exe -m pip wheel --no-index --no-deps --no-build-isolation -w ..\education-wheels ..\education-build
.\.venv-education\Scripts\python.exe -m pip install --no-index --no-deps ..\education-wheels\railterms_mcp_reference-0.1.0-py3-none-any.whl
.\.venv-education\Scripts\railterms-education-cards.exe --lookup "轨枕"
```

上述命令用于从固定源代码自行构建安装归档。参考包不要求先装主包；两者可共存。防止依赖解析不确定：若使用 `--no-deps`，必须自行确认运行依赖已存在。

## 3. 接入两个独立参考 MCP 服务（历史命令名不变）

把已安装命令的实际绝对路径及 `--stdio` 参数加入你使用的 MCP 客户端配置。以下只是通用 JSON 结构，具体客户端字段可能不同。

```json
{"mcpServers":{"rail-education-cards":{"command":"/absolute/venv/bin/railterms-education-cards","args":["--stdio"]},"rail-education-candidates":{"command":"/absolute/venv/bin/railterms-education-candidates","args":["--stdio"]}}}
```

Windows 示例（该平台尚未实测，替换 D 盘路径为实际位置）：

```json
{
  "mcpServers": {
    "rail-education-cards": {
      "command": "D:\\RailTerms\\.venv-education\\Scripts\\railterms-education-cards.exe",
      "args": [
        "--stdio"
      ]
    },
    "rail-education-candidates": {
      "command": "D:\\RailTerms\\.venv-education\\Scripts\\railterms-education-candidates.exe",
      "args": [
        "--stdio"
      ]
    }
  }
}
```

候选工具 `find_education_candidates` 只返回字面词形候选和出处，不是语义问答。仅在确知铁路术语参考背景时使用 `rail_context=true`，EU 文书卡需要显式 EU 语境。候选命中后调用 `lookup_education_card` 按 ID 获取原卡概念及限制。未核官方英文或研究英文保持空值，不臆造译名。移除上述两个配置项即停止接入，不影响原主包默认工具。可在所用虚拟环境执行 `python -m pip uninstall railterms-mcp-reference` 独立卸载。

## 验收和权利

`verify_install.py` 仅运行公开词形，不是问答准确率或安全认证。归档验收应分别以 wheel 和 sdist 独立虚拟环境安装主包与候选，执行脚本从非源码目录探测真实 MCP SDK 调用，并验证固定资源。工具返回历史教育状态码以保持兼容。哈希仅检测资源变化，不能代替可信来源审查。云端 AI 接入时查询及工具返回可被客户端传输给模型提供方。不要将参考资料用于实际铁路操作或安全决策，这不限制上游许可已允许的再利用。
