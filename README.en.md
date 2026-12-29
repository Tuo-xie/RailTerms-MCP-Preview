<p align="center">
  <img src="assets/railterms-banner.svg" alt="RailTerms-MCP · Railway terminology reference" width="100%">
</p>
<p align="center">
  <img src="assets/status.svg" alt="0.1.15 · 480 terms · Python 3.11+ · MCP stdio · Apache-2.0 code · CC BY 4.0 original explanations" width="900">
</p>
<h1 align="center">RailTerms-MCP</h1>
<p align="center">An open-source, independent railway terminology reference tool for the Chinese railway domain.</p>
<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="releases/0.1.15/">Download</a> ·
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
| Standard references | 302 verified source associations across 198 term cards; separate version and check-date information |
| MCP integration | Three independent stdio services enabled by the client |

The installable **0.1.15** reference package includes **480 terms**. Unverified English forms remain blank.
Preserved separate research-English evidence: eight searchable source word forms and two scope-only, nonsearchable leads; no original English field or official translation claim is changed.

## Quick start

Compared with 0.1.14, this version adds 21 cards and 39 source associations across passenger and freight transport, public services, statistics and general railway concepts. Five prior term cards have additional distinctions; all other prior cards and source associations remain unchanged.

**[Download and installation guide for 0.1.15](releases/0.1.15/)**

1. Prepare Python 3.11 or newer.
2. Download the wheel and SHA256SUMS and verify the file hash.
3. Install and run a lookup in an isolated virtual environment.

Linux example (from the download directory):

```bash
(
set -e
wheel=railterms_mcp_reference-0.1.15-py3-none-any.whl
entry=$(awk -v name="$wheel" '$2 == name { n++; if (NF != 2 || length($1) != 64 || $1 ~ /[^0-9a-fA-F]/) bad=1; else line=$0 } END { if (n != 1 || bad) exit 1; print line }' SHA256SUMS) || { echo "Missing, duplicate or invalid wheel checksum" >&2; exit 1; }
printf '%s\n' "$entry" | sha256sum -c - || exit 1
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.15-py3-none-any.whl
.venv-railterms/bin/railterms-lookup --lookup "站厅"
)
```

[Windows PowerShell instructions](releases/0.1.15/) · [Source build and full configuration](docs/INSTALL.md)

The archives were installed and queried on Linux / Python 3.12. Windows, macOS and GUI-client compatibility have not yet been verified on real systems. Installation requires available MCP SDK dependencies; the distribution has not been registered on PyPI.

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

Standard references provide official bibliographic and verified short word-form facts, not standard text or real-time validity decisions. See [reference semantics](docs/STANDARD-REFERENCES.md). Historical command and tool names are retained for compatibility. See the [complete configuration guide](docs/INSTALL.md).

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
