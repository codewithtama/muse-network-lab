---
name: packet-tracer-topology
description: Build Cisco Packet Tracer .pkt labs from topology images, assignment text, IP tables, or JSON specs. Use for VLAN, inter-VLAN routing, servers, firewall, VPN, and enterprise network labs.
---

# Packet Tracer Topology

1. Read the topology image and assignment carefully.
2. Extract devices, models, links, ports, VLANs, subnets, gateways, server IPs, and required services.
3. Resolve conflicts explicitly. Never assign the same IP to two devices.
4. Convert the design into the JSON spec format used by `build_packet_tracer`.
5. Call `build_packet_tracer` and report the output path, device count, and link count.
6. Explain any Packet Tracer limitation. MikroTik and FortiGate are not native Packet Tracer devices; represent them with Cisco routers/ASA and state the substitution.
7. Give concrete verification steps: link state, ping between VLANs, ping to servers, `show vlan brief`, `show ip interface brief`, and `show ip route`.
8. If `MODEL_API_KEY` is configured and a second opinion would help, call `ask_muse`. Do not claim the personal Muse account, memory, or free quota is inside Antigravity.
