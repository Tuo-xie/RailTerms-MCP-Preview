# RailTerms-MCP（技术预览 `v0.1.0-preview.1`）

> **RailTerms MCP 非官方铁路专业术语参考工具 0.1.0 已提供安装归档：** [下载 wheel / sdist 与校验文件](releases/0.1.0/) · [安装、查询与 MCP 接入](packaging/education-companion/README.md)。独立参考包 `railterms-mcp-reference` 内置 224 条来源可追溯的术语资料，可查中文、已核英文原词形、解释与出处；不是官方审定词典，不用于现场操作或安全决策。下方保留历史技术预览说明：原 `railterms-mcp` 默认五工具仍无术语库，与新参考包独立。


[English](README.en.md)

**RailTerms-MCP** 是一个本地离线运行的标准目录与生命周期查询 MCP（Model Context Protocol）服务端框架。

> **重要边界与许可声明**
> - **当前版本**：技术预览版 `v0.1.0-preview.1`（Python 包版本 `0.1.0a1`），代码和项目文档采用 **Apache License 2.0** 开源（见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)）。
> - **无内置真实标准数据**：本预览版**不包含**任何真实国家/行业标准目录、标准条文或术语草稿。默认启动为空目录模式，您可通过 `--catalog` 加载受信任的本地 `catalog-v1` JSON 文件，或使用仓库附带的虚构样例 [examples/fictional.json](examples/fictional.json) 进行功能体验。
> - **使用边界**：仅供软件开发测试、文献辅助核查与学习演示，**严禁用于现场行车、施工、验收或任何安全关键决策**。
> - **数据与隐私**：服务端本地离线运行，不主动联网、不解析外部链接；若接入连接云端大模型的 MCP 客户端，您的提问与工具返回结果会被客户端发送到对应模型服务商。

---

源码中的[可选教育示例](examples/education/README.md)含真实开放元数据，可分别查询 Wikidata 站点标题（CC0）和原刊双语关键词（CC BY 4.0）。两者均不作审定译名。0.1.0a1 安装包不含示例、真实标准或审定术语数据。

## 核心能力（五工具与生命周期引擎）

服务端通过标准 MCP `stdio` 协议暴露 5 个只读工具：

| 工具名 | 用途 | 空目录默认行为 | 自备目录行为 |
| --- | --- | --- | --- |
| `get_source` | 按编号、标准号或完整标题查询来源元数据 | 返回 `NO_CATALOG` | 返回匹配记录（含 `verified_at` 与 `snapshot_status`），同名冲突返回 `AMBIGUOUS` |
| `check_standard` | 按指定日期（`as_of`，ISO-8601）判断标准在快照核验日内的历史状态 | 返回 `NO_CATALOG` | 实施日前返回 `尚未实施`、废止日起返回 `废止` 并指向后继；晚于核验日返回 `UNKNOWN` 且 `stale: true`；依据不足返回 `UNKNOWN` |
| `search_terms` | 术语检索接口（无数据预览版不内置术语数据） | 返回 `NOT_FOUND` | 返回 `NOT_FOUND` |
| `get_term` | 术语精确查询接口（无数据预览版不内置术语数据） | 返回 `NOT_FOUND` | 返回 `NOT_FOUND` |
| `compare_terms` | 术语并排对照接口（无数据预览版不内置术语数据） | 返回 `NOT_FOUND` | 返回 `NOT_FOUND` |

---

## 快速安装与验证（Python 3.11+）

在独立虚拟环境中安装（首次安装 `mcp` 依赖需联网或配置本地离线源）：

### Windows（PowerShell，无需更改系统执行策略）

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m railterms --version
```

> 注：也可从本仓库 Releases 下载 `.whl` 文件，将 `.` 替换为对应 `.whl` 路径安装。部分 Windows 环境亦可使用 `py -3.12 -m venv .venv`。

### Linux / macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m railterms --version
```

### 运行自检与单元测试

```sh
.venv/bin/python scripts/check_preview.py
.venv/bin/python -m pip install '.[test]'
.venv/bin/python -m pytest -q
```

---

## 使用虚构样例启动（本地 `catalog-v1`）

仓库提供纯虚构样例 `examples/fictional.json`（`schema: "catalog-v1"`，`demo: true`），用于验证标准生效、废止、后继替代与超核验日 `UNKNOWN` 逻辑：

```sh
# 默认空目录模式（等待 MCP 客户端通过 stdio 连接）
.venv/bin/python -m railterms

# 加载虚构样例目录
.venv/bin/python -m railterms --catalog /absolute/path/to/examples/fictional.json
```

### 自备目录 `catalog-v1` 格式要点

- 传入受信任的本地 UTF-8 JSON 文件（支持 BOM、LF/CRLF，上限 4 MB），启动时只读加载，更新后需重启服务。
- 顶层包含 `"schema": "catalog-v1"`、`"demo": true|false`、`"records": [...]`。
- 每条记录必填非空 `id`、含版本的唯一 `code`、`title`、`version`、`source`、`snapshot_status`（`现行` / `废止` / `尚未实施` / `UNKNOWN`）；可选日期字段 `published`、`effective`、`repealed`、`verified_at` 为 `YYYY-MM-DD` 或 `null`；可选 `successor` 指向同文件内后继 `id`（不得成环）。

### MCP 客户端配置示例（JSON）

```json
{
  "mcpServers": {
    "railterms": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["-m", "railterms", "--catalog", "/absolute/path/to/examples/fictional.json"]
    }
  }
}
```

Windows 下请将 `command` 替换为 `C:\\path\\to\\.venv\\Scripts\\python.exe`（TOML 配置可使用单引号字面量路径 `'C:\path\to\.venv\Scripts\python.exe'`）。更多客户端配置模板见 [examples/mcp-configs/](examples/mcp-configs/)。
