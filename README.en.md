<p align="center">
  <img src="assets/railterms-banner.svg" alt="RailTerms-MCP · Railway terminology reference" width="100%">
</p>
<p align="center">
  <img src="assets/status.svg" alt="0.1.0 · 224 terms · Python 3.11+ · MCP stdio · Apache-2.0 code · CC BY 4.0 original explanations" width="900">
</p>
<h1 align="center">RailTerms-MCP</h1>
<p align="center">An open-source, independent railway terminology reference tool for the Chinese railway domain.</p>
<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="releases/0.1.0/">Download</a> ·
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
| MCP integration | Two independent stdio services enabled by the client |

The installable **0.1.0** reference package includes **224 terms**. Unverified English forms remain blank.

## Quick start

**[Download and installation guide for 0.1.0](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/releases/0.1.0/)**

1. Prepare Python 3.11 or newer.
2. Download the wheel and SHA256SUMS and verify the file hash.
3. Install and run a lookup in an isolated virtual environment.

Linux example (from the download directory):

```bash
python3 -m venv .venv-railterms
.venv-railterms/bin/python -m pip install ./railterms_mcp_reference-0.1.0-py3-none-any.whl
.venv-railterms/bin/railterms-education-cards --lookup "站厅"
```

[Windows PowerShell instructions](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/releases/0.1.0/) · [Source build and full configuration](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md)

The archives were installed and queried on Linux / Python 3.12. Windows, macOS and GUI-client compatibility have not yet been verified on real systems. Installation requires available MCP SDK dependencies; the distribution has not been registered on PyPI.

## MCP integration

![Lookup flow from the MCP client through candidate and exact-card queries](assets/lookup-flow.svg)

| MCP tool | Purpose |
| --- | --- |
| `find_education_candidates` | Return matching lexical candidates and sources |
| `lookup_education_card` | Retrieve the exact term card, provenance and scope |

Replace the command paths with the actual executable paths in your virtual environment:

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

Historical command and tool names are retained for compatibility. The original framework package is not required. See the [complete configuration guide](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md).

## Data and licensing

- Code: [Apache-2.0](LICENSE).
- Project-authored independent explanations and distinctions: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Upstream material retains source-specific rights and attribution. Consult the bundled ATTRIBUTION.md, NOTICE, RIGHTS.md and each card; the data do not all use Apache-2.0.
- [Knowledge card sources](examples/education/) · [Rights map](packaging/education-companion/RIGHTS.md).

**Scope:** This is an unofficial reference product, not an officially approved dictionary, current standard text or professional safety certification. Do not use it for railway operations, construction, maintenance, engineering acceptance, compliance or safety decisions. A cloud-connected client may transmit queries and results to its provider.

## Development and feedback

Report suggestions, source corrections or compatibility issues via [Issues](https://github.com/Tuo-xie/RailTerms-MCP-Preview/issues).

[Build and verification guide](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/42e6b02b414c5492fe831bb3483bcad79c3ff0b3/packaging/education-companion/README.md) · [Historical technical preview](https://github.com/Tuo-xie/RailTerms-MCP-Preview/blob/e1e127b0a8549b590b36089750bc981b97a74090/README.en.md)

The historical framework is preserved in its fixed revision; the installable reference package is now the user-facing entry point.
