# Threat Model

Threats considered: malicious topology specs, duplicate/conflicting addressing, secret leakage in configs, unsafe IOS commands, supply-chain compromise of Python dependencies, and accidental production use of lab configuration.

Controls: schema-like validation, CIDR checks, secret-pattern warnings, pinned `pkt-core`, no key persistence, local stdio transport, and explicit lab-only warnings.
