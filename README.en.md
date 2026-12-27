# RailTerms-MCP (Data-Free Technical Preview `v0.1.0-preview.1`)

[中文说明](README.md)

**RailTerms-MCP** is a local, offline Model Context Protocol (MCP) stdio server engine for querying structured standard-catalog metadata and historical lifecycle boundaries.

> **Important Scope & License Notice**
> - **Release**: Technical preview `v0.1.0-preview.1` (Python package version `0.1.0a1`), licensed under the **Apache License, Version 2.0** (see [LICENSE](LICENSE) and [NOTICE](NOTICE)).
> - **No Bundled Real Standard Data**: This preview build contains **no** real national or industry standard catalogs, standard text, or terminology drafts. By default it starts with an empty catalog; supply your own trusted local `catalog-v1` JSON file via `--catalog`, or try the included fictional fixture [examples/fictional.json](examples/fictional.json).
> - **Non-Operational Disclaimer**: Intended for software integration testing, research lookup helpers, and demonstrations only. **Do not use for railway operations, construction, acceptance, or safety-critical decisions.**
> - **Privacy Boundary**: The local server runs offline and does not fetch external URLs. However, when connected to a cloud-backed MCP client, prompts and tool outputs may be transmitted to your model provider.

---

## Exposed MCP Tools (5 Read-Only Tools)

| Tool | Purpose | Empty Default Mode | With `--catalog <json>` |
| --- | --- | --- | --- |
| `get_source` | Look up catalog source metadata by ID, versioned code, or exact title | `NO_CATALOG` | Returns record metadata (`verified_at`, `snapshot_status`); duplicate titles return `AMBIGUOUS` |
| `check_standard` | Evaluate historical status as of an ISO-8601 date (`as_of`) | `NO_CATALOG` | Returns pre-effective, active, repealed (with successor), or `UNKNOWN` (`stale: true` after `verified_at`) |
| `search_terms` | Term lookup interface (no terms bundled in data-free preview) | `NOT_FOUND` | `NOT_FOUND` |
| `get_term` | Exact term lookup interface (no terms bundled in data-free preview) | `NOT_FOUND` | `NOT_FOUND` |
| `compare_terms` | Side-by-side term comparison interface (no terms bundled) | `NOT_FOUND` | `NOT_FOUND` |

---

## Installation (Python 3.11+)

Install from source or a Release wheel in an isolated virtual environment (initial install requires access to `mcp>=1.12,<2` dependencies):

### Linux / macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m railterms --version
```

### Windows (PowerShell, no execution policy change required)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m railterms --version
```

### Self-Check & Tests

```sh
.venv/bin/python scripts/check_preview.py
.venv/bin/python -m pip install '.[test]'
.venv/bin/python -m pytest -q
```

---

## Running with the Fictional Fixture

```sh
# Empty catalog mode (waits on stdio for an MCP client)
.venv/bin/python -m railterms

# Load the fictional demo catalog (schema: catalog-v1, demo: true)
.venv/bin/python -m railterms --catalog /absolute/path/to/examples/fictional.json
```

### Example MCP Client Configuration (JSON)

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

On Windows, point `command` to `C:\\path\\to\\.venv\\Scripts\\python.exe` (or use single-quoted literal paths in TOML configurations). Additional templates are available in [examples/mcp-configs/](examples/mcp-configs/).
