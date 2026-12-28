<p align="center">
  <img src="assets/railterms-banner-zh.svg" alt="RailTerms-MCP · 铁路专业术语参考工具" width="100%">
</p>

<p align="center">
  <img src="assets/status-zh.svg" alt="0.1.0 · 224 条术语 · Python 3.11+ · MCP stdio · Apache-2.0 软件 · CC BY 4.0 原创释义" width="900">
</p>

<h1 align="center">RailTerms-MCP</h1>

<p align="center">面向中文铁路领域的开源、非官方专业术语参考工具。</p>

<p align="center">
  <a href="#快速上手">快速上手</a> ·
  <a href="releases/0.1.0/">安装包下载</a> ·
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
| 客户端接入 | 两个独立的 MCP stdio 服务，可按需配置 |

参考版 **0.1.0** 内置 **224 条**术语资料；未核实的英文词形保留为空，不用猜测补全。

## 快速上手

**选择最新可安装版本：[0.1.0 下载与安装教程](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/releases/0.1.0/)**

1. 准备 Python 3.11 或更高版本。
2. 下载 wheel 文件与 SHA256SUMS，核对校验值。
3. 在独立虚拟环境中安装，并运行第一次查询。

Linux 示例（进入下载目录后）：

```bash
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.0-py3-none-any.whl
.venv-railterms/bin/railterms-education-cards --lookup "站厅"
```

[Windows PowerShell 安装教程](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/releases/0.1.0/) · [源码构建与完整配置说明](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md)

> 发布归档已在 Linux / Python 3.12 实际安装并通过查询验证；Windows、macOS 和各图形客户端尚未完成实机验证。首次安装需可用的 MCP SDK 依赖源；并未在 PyPI 注册该发行包名称。

## MCP 接入

![从客户端输入到候选和精确词卡的检索流程](assets/lookup-flow-zh.svg)

服务提供两个兼容接口：

| MCP 工具 | 用途 |
| --- | --- |
| `find_education_candidates` | 返回可匹配的字面候选及出处 |
| `lookup_education_card` | 取得精确术语卡片、原文出处及使用范围 |

安装后将以下示例中的路径替换为虚拟环境中命令的实际绝对路径：

```json
{
  "mcpServers": {
    "railterms-card": {
      "command": "/absolute/venv/bin/railterms-education-cards",
      "args": ["--stdio"]
    },
    "railterms-candidates": {
      "command": "/absolute/venv/bin/railterms-education-candidates",
      "args": ["--stdio"]
    }
  }
}
```

历史命令与工具名称保留以兼容现有配置；无需先安装旧框架包。详见[完整接入教程](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md)。

## 数据与许可

- 软件代码采用 [Apache-2.0](LICENSE)。
- 项目独立编写的释义及辨析采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- 上游资料各有独立许可或法定再利用依据；请保留原作者、出处和许可，以归档中的 `ATTRIBUTION.md`、`NOTICE`、`RIGHTS.md` 及每张知识卡为准。数据并非全部 Apache-2.0。
- [知识卡来源和源码](examples/education/) · [权利说明](packaging/education-companion/RIGHTS.md)

**使用边界：** 本项目是非官方术语参考资料，不是官方审定词典、现行标准正文或专业安全认证，不用于现场行车、施工、维护、工程验收、合规或安全决策。接入云端客户端时，查询及工具输出可能由其传输给服务提供方。

## 开发与反馈

欢迎通过 [Issues](https://github.com/Tuo-xie/RailTerms-MCP-Preview/issues) 提交术语建议、出处勘误和兼容性问题。提供原始来源及具体位置有助于核验。

[源码构建与验收](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md) · [历史技术框架文档](https://github.com/Tuo-xie/RailTerms-MCP-Preview/blob/e1e127b0a8549b590b36089750bc981b97a74090/README.md)

历史技术预览仍可从固定提交查阅；当前用户入口为可安装参考版，二者的发行包和默认工具相互独立。
