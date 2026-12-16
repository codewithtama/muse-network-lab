# Operations

## Health checks
- Call `muse_status`.
- Run `validate_topology` before every build.
- Run `analyze_topology` for enterprise reviews.
- Audit generated files with `audit_packet_tracer` and record SHA-256.

## Release checklist
- Unit tests pass.
- Example and enterprise specs validate.
- Plugin manifest version is bumped.
- ZIP contents are inspected.
- README and CHANGELOG are updated.
