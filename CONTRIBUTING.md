# Contributing to `habeas-codus`

Contributions from attorneys, legal engineers, and open-source maintainers are welcome!

## 1. Adding Articles, Open-Source Repos, or MCP Servers

1. Add the canonical URL and metadata to [`catalog/resources.json`](catalog/resources.json).
2. Add a concise entry (including license, offline/confidentiality posture, and practical legal use case) to the matching guide under [`catalog/`](catalog/).
3. Run the link checker to verify zero broken internal references or 404 external URLs:

```bash
python3 scripts/verify_links.py --check-internal --check-external
```

---

## 2. Adding a Capability Assessment Target (`assessor/targets/*.yaml`)

To benchmark a new open-source legal AI tool or MCP server with `assessor/`:

1. Create a YAML manifest in [`assessor/targets/`](assessor/targets/) specifying `slug`, `name`, `repo_url`, `category`, `probe_type`, `runtime`, `license`, and `install_mode`.
2. Reuse an existing probe in [`assessor/probes/`](assessor/probes/) (`docx_redline`, `citations`, `text_redline`, `mcp_protocol`, `skill_pack`) or add a new deterministic fixture probe.
3. Run the assessor and regenerate the scorecard:

```bash
python3 -m assessor run <your-slug>
python3 -m assessor render-index
```

Please keep all capability probes strictly focused on **functional accuracy, protocol conformance, offline confidentiality posture, and attorney ergonomics**—never offensive vulnerability scanning or unauthorized probing of live third-party services.
