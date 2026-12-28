# 可选铁路教育 Companion：公开源码技术预览构建配方（214 张卡）

本目录提供**独立教育包的本地构建配方**，不表示已经正式发布 wheel、sdist 或 PyPI 安装包。教育数据仍各按原出处的权利和署名处理，不是审定术语，也不是现行规范、法律或现场铁路操作依据。软件采用 Apache-2.0；上游数据并不统一采用该许可证。详见 [NOTICE](NOTICE) 和 [RIGHTS.md](RIGHTS.md)。

教育包使用独立名称 `railterms-mcp-education`（候选版本 0.1.0a2），与原 `railterms-mcp` 的安装、版本、默认五工具独立。显式启用两个入口后即可查询已公开的 214 张教育知识卡；无需模型、联网检索或自建索引。安装本身不会启动或接入任何服务。

## 1. 取得包含本配方的源码

```sh
git -c core.autocrlf=false clone https://github.com/Tuo-xie/RailTerms-MCP-Preview.git
cd RailTerms-MCP-Preview
git rev-parse HEAD
```

如需复验指定版本，请检出项目中明确包含本目录的**配方提交**，而不是直接检出数据基线。例如先取得该配方提交完整 SHA，再运行 `git -c core.autocrlf=false checkout --detach <配方提交SHA>`（替换占位符）。

请使用上述**不转换换行的全新检出**，包括 Windows。启用了 `core.autocrlf=true` 的 Git 可能在 clone/checkout 时将 LF 换成 CRLF，源文件的内容即使肉眼相同，固定原始字节的 SHA-256 也会不同，构建会拒绝。若现有工作树已经发生 CRLF 转换，请保留原工作树和本地修改，另建一个全新目录按上述命令 clone/checkout；不要覆盖现有文件、修改固定 SHA 或禁用校验。这些命令只对各次 Git 操作设置选项，无需修改全局 Git 配置。

本配方固定的数据与两个检索脚本版本为 `a438e6e60a21a195f31bc6e312cee0ae2cc84632`；该基线早于加入配方本身。构建时不依赖可变的 main 内容，而是对本地源码中 12 份 Markdown、两原始脚本以及原 LICENSE/NOTICE 作固定 SHA-256 字节校验。任何缺失或不一致停止；不下载替代数据，也不自动放宽校验。后续项目版本更新后请使用与该配方相匹配的源码/新配方，而不是手动修改哈希。可查看 `railterms_education/manifest.py` 中的版本及资源清单。

## 2. 本地构建、安装与查询

需 Python 3.11+；构建环境需 setuptools>=77 和 wheel，stdio 需 MCP SDK（依赖范围 mcp>=1.12,<2）。若依赖未安装，可按常规可信来源在独立虚拟环境安装这些构建/运行依赖；若必须离线，请先准备可信完整本地 wheelhouse。如下离线构建示例假设依赖已具备，不会从索引安装缺少的依赖。

Linux/macOS（从含本配方的仓库根目录开始）：

```sh
python -m venv .venv-education
# 在该虚拟环境中预先准备 setuptools>=77、wheel、mcp
.venv-education/bin/python packaging/education-companion/stage.py --output ../education-build
# output 必须是仓库之外的新目录，不能已存在
.venv-education/bin/python -m pip wheel --no-index --no-deps --no-build-isolation -w ../education-wheels ../education-build
.venv-education/bin/python -m pip install --no-index --no-deps ../education-wheels/railterms_mcp_education-0.1.0a2-py3-none-any.whl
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
.\.venv-education\Scripts\python.exe -m pip install --no-index --no-deps ..\education-wheels\railterms_mcp_education-0.1.0a2-py3-none-any.whl
.\.venv-education\Scripts\railterms-education-cards.exe --lookup "轨枕"
```

上述命令构建的是用户自己的本地技术预览归档，不是本项目已发行的安装归档。教育包不要求先装主包；两者可共存。防止依赖解析不确定：若使用 `--no-deps`，必须自行确认运行依赖已存在。

## 3. 明确启用两个教育 MCP 服务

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

候选工具 `find_education_candidates` 只返回字面词形候选和出处，不是语义问答。仅在确知铁路教育背景时使用 `rail_context=true`，EU 文书卡需要显式 EU 语境。候选命中后调用 `lookup_education_card` 按 ID 获取原卡概念及限制。未核官方英文或研究英文保持空值，不臆造译名。移除上述两个配置项即停止接入，不影响原主包默认工具。可在所用虚拟环境执行 `python -m pip uninstall railterms-mcp-education` 独立卸载。

## 4. 安装验收与权利边界

[公开参数化验收脚本](verify_install.py)只使用公开开发词形，验证实际安装而非从源码直接导入。先在待验收的虚拟环境安装原主包及教育包（原主包可按仓库根 README 的安装说明或单独构建 wheel）。例如在 Linux/macOS 仓库根运行：

```sh
.venv-education/bin/python packaging/education-companion/verify_install.py --venv .venv-education --workdir ../education-sdk-check
```

Windows 可使用对应 `Scripts/python.exe` 和实际路径，未实测；工作目录必须尚不存在。可对 wheel 和 sdist 路径各使用新隔离环境及新工作目录。验收覆盖默认五工具/空模式，两独立教育 MCP 的真实 stdio 调用、214 卡固定数据、14 新中文词形及 10 英文原词形/4 未核空值、老卡、EU 范围、字段和缺失/篡改资源拒绝。不是问答准确率或安全认证。

哈希检查检测固定资源变化，不防整个发行包/信任根被恶意替换；请从可信公开源检出审核版本。若 MCP 客户端连接云端模型，其提问及工具返回可能由客户端传输给服务提供方。本目录没有正式公开分发安装归档；权利文件、原卡出处、作者、许可、地区和教学范围始终保留，不能借包装软件许可扩大数据再利用范围。不得用于铁路现场操作、设计、检修、施工、安全决策、法律或实际运营判断。
