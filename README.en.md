<p align="center">
  <img src="assets/railterms-banner.svg" alt="RailTerms-MCP · Railway terminology reference" width="100%">
</p>
<p align="center">
  <img src="assets/status.svg" alt="0.1.18 · 497 terms · Python 3.11+ · MCP stdio · Apache-2.0 code · CC BY 4.0 original explanations" width="900">
</p>
<h1 align="center">RailTerms-MCP</h1>
<p align="center">An open-source, independent railway terminology reference tool for the Chinese railway domain.</p>
<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="releases/0.1.18/">Download</a> ·
  <a href="#mcp-integration">MCP integration</a> ·
  <a href="#data-and-licensing">Data &amp; licensing</a> ·
  <a href="README.md">中文</a>
</p>

## Overview

RailTerms-MCP organizes Chinese railway terms into source-traceable reference cards, with verified English word forms where available, original explanations, distinctions, and source information. Read-only interfaces are available through the Model Context Protocol (MCP).

| Feature | Description |
| --- | --- |
| Exact lookup | Look up a term or unique card ID |
| Candidate search | Match word forms with explicit railway and selected regional context |
| Provenance | Original source, locator, source-specific rights and scope |
| Offline reference | Local queries without network access after installing dependencies |
| Standard references | 343 verified source associations across 235 term cards; separate version and check-date information |
| MCP integration | Three independent stdio services enabled by the client |

The **0.1.18** reference edition includes **497 terms**. Unverified English forms remain blank.
Preserved separate research-English evidence: eight searchable source word forms and two scope-only, nonsearchable leads. Separate CC0 community-label evidence (`independent_community_english`) adds two complete-label exact lookups, `guide dog` (导盲犬) and `Chunyun` (春运), and one display-only lead, `service dog` (服务犬), which is not indexed. In candidate navigation the two labels require explicit railway context and a complete-label match. These community labels do not constitute official translations or original English word forms of the Chinese cards. Original English fields, verification status and source-specific rights remain unchanged.

## Quick start

This edition keeps all 497 cards and 342 associations from 0.1.17 and adds one source for 集装箱. It restores two article credits, refines question and hyphen handling and adds a Python client example. Independent related Chinese word-form evidence is limited to complete queries with explicit Chinese railway context: 车票 and 站台 lead to the related community cards 火车票 and 月台, respectively. These are not standardized synonyms or entries in exact lookup or the standard-reference index.

**[Download and installation guide for 0.1.18](releases/0.1.18/)**

1. Prepare Python 3.11 or newer.
2. Download the wheel and SHA256SUMS and verify the file hash.
3. Install and run a lookup in an isolated virtual environment.

Linux example (from the download directory):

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

[Windows PowerShell instructions](releases/0.1.18/) · [Source build and full configuration](docs/INSTALL.md)

All 113 source development regression tests passed. The supported package requirement is `mcp>=1.21.1,<2`; older MCP versions were found to fail imports with newer Pydantic. Windows, macOS and GUI-client compatibility have not yet been verified on real systems. Development regression results do not measure model-answer accuracy. Installation requires available MCP SDK dependencies; the distribution has not been registered on PyPI.

Optional: [0.1.6 version-pinned direct client example](docs/examples/v0.1.6/), run separately against that exact version and checksum; no new required dependency or model evaluation.

## MCP integration

![Lookup flow from the MCP client through candidate and exact-card queries](assets/lookup-flow.svg)

| MCP tool | Purpose |
| --- | --- |
| `find_education_candidates` | Return matching lexical candidates and sources |
| `lookup_education_card` | Retrieve the exact term card, provenance and scope |
| `lookup_standard_references` | Retrieve bibliographic records, document associations, versions and check dates by card ID or full Chinese name |

Replace the command paths with the actual executable paths in your virtual environment:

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

Standard references provide official bibliographic and verified short word-form facts, not standard text or real-time validity decisions. See [reference semantics](docs/STANDARD-REFERENCES.md). Historical command and tool names are retained for compatibility. See the [configuration guide](docs/INSTALL.md) and [Python client example](docs/INSTALL.md#python-mcp-client). If `structuredContent` is absent, read the JSON text before deciding whether references exist.

## Data and licensing

- Code: [Apache-2.0](LICENSE).
- Project-authored independent explanations and distinctions: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Upstream material retains source-specific rights and attribution. Consult the bundled ATTRIBUTION.md, NOTICE, RIGHTS.md and each card; the data do not all use Apache-2.0.
- [Knowledge card sources](railterms_education/payload/) · [Rights map](RIGHTS.md).

**Scope:** This is an unofficial reference product, not an officially approved dictionary, current standard text or professional safety certification. Do not use it for railway operations, construction, maintenance, engineering acceptance, compliance or safety decisions. A cloud-connected client may transmit queries and results to its provider.

## Development and feedback

Report suggestions, source corrections or compatibility issues via [Issues](https://github.com/Tuo-xie/RailTerms-MCP-Preview/issues).

[Build and verification guide](docs/INSTALL.md)

[Query guide (Chinese)](docs/QUERY-GUIDE.md)
