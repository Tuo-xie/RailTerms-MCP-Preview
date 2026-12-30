<p align="center">
  <img src="assets/railterms-banner-zh.svg" alt="RailTerms-MCP · 铁路专业术语参考工具" width="100%">
</p>

<p align="center">
  <img src="assets/status-zh.svg" alt="0.1.18 · 497 条术语 · Python 3.11+ · MCP stdio · Apache-2.0 软件 · CC BY 4.0 原创释义" width="900">
</p>

<h1 align="center">RailTerms-MCP</h1>

<p align="center">面向中文铁路领域的开源、非官方专业术语参考工具。</p>

<p align="center">
  <a href="#快速上手">快速上手</a> ·
  <a href="releases/0.1.18/">安装包下载</a> ·
  <a href="#mcp-接入">MCP 接入</a> ·
  <a href="#数据与许可">数据与许可</a> ·
  <a href="README.en.md">English</a>
</p>

## 项目简介

RailTerms-MCP 将铁路术语的中文词形、已核实的英文来源词形、独立释义、易混辨析与出处整理为可本地查询的知识卡，并通过 Model Context Protocol (MCP) 提供只读接口。

| 功能 | 说明 |
| --- | --- |
| 术语精确查询 | 按词形或唯一卡片 ID 查找对应卡片 |
| 字面候选检索 | 查找相关词形，区分铁路语境及部分地区范围 |
| 可追溯出处 | 保留原始文献或文书、定位、来源许可与适用范围 |
| 本地离线查询 | 安装依赖完成后，查询不需要联网 |
| 标准与文书关联 | 343 条已核出处关联，覆盖235张术语卡；分离版本与核验日期 |
| 客户端接入 | 三个独立的 MCP stdio 服务，可按需配置 |

参考版 **0.1.18** 内置 **497 条**术语资料；未核实的英文词形保留为空，不用猜测补全。
保留独立英文研究补证：8个可检索的原刊研究词形、2个仅作范围受限线索。保留独立 CC0 社区标签补证（`independent_community_english`）：`guide dog`（导盲犬）与 `Chunyun`（春运）支持完整词形精确查询；`service dog`（服务犬）仅显示旁证，不可按该英文检索。候选检索仅在明确铁路语境下匹配这两个完整标签。社区标签不等于审定英译或原卡正式英文，不改变原卡英文、核验状态和原出处许可。

## 快速上手

保留 0.1.17 的 497 张词卡和 342 条关联，为“集装箱”增加一条文书原词关联。另补齐两张卡的原刊署名。改进“是不是铁路”问句和英文连字符边界，并补充 Python 客户端示例。独立中文词形旁证仅用于明确中国铁路语境下的完整查询：`铁路术语：车票` 和 `铁路术语：站台` 分别提示相关社区卡“火车票”和“月台”，不认定规范同义，不加入精确或标准关联索引。

**[0.1.18 下载与安装教程](releases/0.1.18/)**

1. 准备 Python 3.11 或更高版本。
2. 下载 wheel 文件与 SHA256SUMS，核对校验值。
3. 在独立虚拟环境中安装，并运行第一次查询。

Linux 示例（进入下载目录后）：

```bash
(
set -e
wheel=railterms_mcp_reference-0.1.18-py3-none-any.whl
entry=$(awk -v name="$wheel" '$2 == name { n++; if (NF != 2 || length($1) != 64 || $1 ~ /[^0-9a-fA-F]/) bad=1; else line=$0 } END { if (n != 1 || bad) exit 1; print line }' SHA256SUMS) || { echo "Missing, duplicate or invalid wheel checksum" >&2; exit 1; }
printf '%s\n' "$entry" | sha256sum -c - || exit 1
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.18-py3-none-any.whl
.venv-railterms/bin/railterms-lookup --lookup "站厅"
)
```

[Windows PowerShell 安装教程](releases/0.1.18/) · [源码构建与完整配置说明](docs/INSTALL.md)

> 113 项源码开发回归测试已通过。依赖范围为 `mcp>=1.21.1,<2`；旧版 MCP 与新版 Pydantic 存在导入冲突。Windows、macOS 和各图形客户端尚未完成实机验证；开发回归不等于模型回答准确率。首次安装需可用的 MCP SDK 依赖源；并未在 PyPI 注册该发行包名称。

可选：[0.1.6 固定版直连示例](docs/examples/v0.1.6/)，独立环境中按该固定版本和校验和运行，不是当前版的必装依赖或模型评测。

## MCP 接入

![从客户端输入到候选和精确词卡的检索流程](assets/lookup-flow-zh.svg)

服务提供三个只读接口，原有两个接口保持兼容：

| MCP 工具 | 用途 |
| --- | --- |
| `find_education_candidates` | 返回可匹配的字面候选及出处 |
| `lookup_education_card` | 取得精确术语卡片、原文出处及使用范围 |
| `lookup_standard_references` | 按卡 ID 或完整中文名称查标准/文书题录、版本及核验日期 |

安装后将以下示例中的路径替换为虚拟环境中命令的实际绝对路径：

```json
{
  "mcpServers": {
    "railterms-card": {
      "command": "/absolute/venv/bin/railterms-lookup",
      "args": ["--stdio"]
    },
    "railterms-candidates": {
      "command": "/absolute/venv/bin/railterms-candidates",
      "args": ["--stdio"]
    },
    "railterms-standards": {
      "command": "/absolute/venv/bin/railterms-standards",
      "args": ["--stdio"]
    }
  }
}
```

标准关联只提供官方题录及已核短词形事实，不提供标准正文，也不作现行有效性判断。示例：`railterms-standards --lookup 轨枕`。见[标准关联说明](docs/STANDARD-REFERENCES.md)。历史命令与工具名称保留以兼容现有配置。详见[完整接入教程](docs/INSTALL.md)和 [Python 客户端读取示例](docs/INSTALL.md#python-mcp-client)。

## 数据与许可

- 软件代码采用 [Apache-2.0](LICENSE)。
- 项目独立编写的释义及辨析采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- 上游资料各有独立许可或法定再利用依据；请保留原作者、出处和许可，以归档中的 `ATTRIBUTION.md`、`NOTICE`、`RIGHTS.md` 及每张知识卡为准。数据并非全部 Apache-2.0。
- [知识卡来源和源码](railterms_education/payload/) · [权利说明](RIGHTS.md)

**使用边界：** 本项目是非官方术语参考资料，不是官方审定词典、现行标准正文或专业安全认证，不用于现场行车、施工、维护、工程验收、合规或安全决策。接入云端客户端时，查询及工具输出可能由其传输给服务提供方。

## 开发与反馈

欢迎通过 [Issues](https://github.com/Tuo-xie/RailTerms-MCP-Preview/issues) 提交术语建议、出处勘误和兼容性问题。提供原始来源及具体位置有助于核验。

[源码构建与验收](docs/INSTALL.md)

[查询小指南](docs/QUERY-GUIDE.md)
