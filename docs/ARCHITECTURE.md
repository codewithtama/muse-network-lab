# Architecture

Antigravity agent -> MCP stdio server -> validation/analysis engine -> Packet Tracer builder (`pkt-core`) -> `.pkt`, report, and SVG diagram.

Optional Muse model access is isolated in `ask_muse` and uses Meta Model API over HTTPS. The personal Muse account, memory, and quota are not embedded in the plugin.

## Trust boundaries
- Topology images/specs: untrusted input.
- MCP server: local process with user permissions.
- Meta Model API: external service, only called by `ask_muse`.
- Generated `.pkt`: lab artifact; review before distribution.
