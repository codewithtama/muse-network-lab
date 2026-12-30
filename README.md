<div align="center">

# Muse Network Lab

### Turn topology images and assignment instructions into Cisco Packet Tracer labs.

**Enterprise-grade network automation for Google Antigravity — validation, architecture analysis, reports, diagrams, and `.pkt` generation in one plugin.**

[![CI](https://github.com/codewithtama/muse-network-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/codewithtama/muse-network-lab/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Antigravity](https://img.shields.io/badge/Google-Antigravity-4285F4?logo=google&logoColor=white)](https://antigravity.google/)
[![MCP](https://img.shields.io/badge/MCP-Tools-111827)](#mcp-tools)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[Install](#installation) · [Demo](#demo) · [Tools](#mcp-tools) · [Enterprise Example](#enterprise-example) · [Contributing](CONTRIBUTING.md)

</div>

---

## Why Muse Network Lab?

Building a complex Packet Tracer topology by hand is slow and error-prone: dozens of devices, hundreds of clicks, duplicate IPs, wrong VLANs, broken trunks, and missing gateways.

Muse Network Lab gives Antigravity a specialized network-engineering workflow:

1. **Read** a topology image, IP table, or assignment brief.
2. **Model** devices, links, ports, VLANs, subnets, gateways, and services as JSON.
3. **Validate** addressing, VLANs, ports, secrets, and destructive commands.
4. **Analyze** inventory, subnets, segmentation, and single points of failure.
5. **Build** a real Cisco Packet Tracer `.pkt` file.
6. **Report** the architecture with Markdown and an SVG diagram.
7. **Audit** the generated file with SHA-256.

> From a classroom topology to an enterprise campus network — without clicking every cable by hand.

## Demo

Ask Antigravity:

> Build a Packet Tracer topology from this image and assignment. Read the devices, cables, VLANs, IP addresses, gateways, and servers, validate the design, then save the `.pkt` file in this project.

The bundled `network-lab-builder` agent and `/packet-tracer-topology` skill guide the workflow end to end.

## Enterprise Example

The included enterprise example contains:

- **38 devices** and **37 links**
- Dual ISP with active/standby routers and a virtual gateway
- Firewall, Layer-3 core switch, DMZ, and infrastructure server zone
- DNS, Web, FTP, Mail, Proxy, and RADIUS servers
- VLANs **10, 20, 30, 40, 50, 60, 70, 80, and 99**
- Administration, Lecturer, Student, Staff, Guest, and CCTV networks
- Inter-VLAN routing and a remote VPN user

![Enterprise topology](docs/assets/enterprise-topology.svg)

See [`examples/enterprise-topology.json`](examples/enterprise-topology.json).

## Features

### Network generation

- Cisco routers, switches, Layer-3 switches, ASA firewall, PCs, laptops, servers, phones, and cloud devices
- Copper links with explicit device ports
- IOS configuration injection
- Static IP, subnet mask, and gateway configuration for end devices
- VLAN, trunk, SVI, routing, NAT, ACL, DHCP, HSRP, and other IOS configuration lines through the topology spec

### Enterprise validation

- Duplicate device names and IP addresses
- CIDR and gateway subnet checks
- Invalid VLAN IDs
- Duplicate port usage
- Links to missing devices
- Isolated-device detection
- Possible secrets in configuration
- Destructive IOS command warnings

### Architecture intelligence

- Device and model inventory
- Subnet summary
- Device degree analysis
- Single-point-of-failure detection
- Redundancy and verification recommendations
- Markdown architecture reports
- SVG topology diagrams
- SHA-256 file audits

### Optional Muse model access

The `ask_muse` MCP tool can consult Muse Spark or Muse Wonder through Meta Model API when `MODEL_API_KEY` is configured.

> This plugin does not embed a personal Muse account, private memory, or free Muse quota. Model API access is separate and optional.

## Installation

### Requirements

- Google Antigravity CLI (`agy`) **or** the standalone Antigravity IDE
- Python 3.10+
- `python3` available on `PATH` (on Windows, change the MCP command to `python` or `py` if needed)
- Cisco Packet Tracer for opening generated `.pkt` files

Install the Python dependency used to generate Packet Tracer files:

```bash
python3 -m pip install -r requirements.txt
```

### Antigravity CLI

#### Option A — install directly from GitHub

After this repository is public, install it with one command:

```bash
agy plugin install https://github.com/codewithtama/muse-network-lab
agy plugin list
```

#### Option B — install from a local clone

```bash
git clone https://github.com/codewithtama/muse-network-lab.git
cd muse-network-lab
python3 -m pip install -r requirements.txt
agy plugin validate --strict .
agy plugin install .
agy plugin list
agy plugin enable muse-network-lab
```

#### Option C — install inside an interactive CLI session

Start Antigravity CLI, then run:

```text
/plugin install https://github.com/codewithtama/muse-network-lab
/plugin list
/plugin enable muse-network-lab
```

You can also run `/plugin` to open the Plugins Manager and manage the plugin from the **Installed** tab.

#### Verify and use it in the CLI

```bash
agy plugin list --json
agy agents
agy --agent network-lab-builder
```

Inside the session, invoke the skill explicitly:

```text
/packet-tracer-topology
```

Then describe the lab or attach the topology image and assignment instructions.

### Antigravity IDE

The standalone Antigravity IDE loads local plugins from either a workspace folder or a global folder.

#### Option A — workspace plugin (recommended for one project)

Clone the repository into `.agents/plugins/` at the root of your project:

```bash
mkdir -p .agents/plugins
git clone https://github.com/codewithtama/muse-network-lab.git .agents/plugins/muse-network-lab
python3 -m pip install -r .agents/plugins/muse-network-lab/requirements.txt
```

Your project should look like this:

```text
your-project/
└── .agents/
    └── plugins/
        └── muse-network-lab/
            ├── plugin.json
            ├── mcp_config.json
            ├── agents/
            ├── rules/
            ├── scripts/
            └── skills/
```

Restart or reload the Antigravity IDE window, open the agent side panel, open **Customizations**, and confirm that **Muse Network Lab**, the `network-lab-builder` agent, and the `packet-tracer-topology` skill are loaded.

#### Option B — global plugin (all IDE projects)

Install it globally with the CLI:

```bash
agy plugin install https://github.com/codewithtama/muse-network-lab
```

Antigravity stages global plugins under:

```text
~/.gemini/config/plugins/muse-network-lab/
```

On Windows, the equivalent global location is:

```text
%USERPROFILE%\.gemini\config\plugins\muse-network-lab\
```

Restart the Antigravity IDE, then check **Customizations** in the agent side panel. Select **network-lab-builder** or invoke:

```text
/packet-tracer-topology
```

#### Manual IDE installation without the CLI

1. Download or clone this repository.
2. Copy the whole `muse-network-lab` folder into either:
   - `<your-project>/.agents/plugins/muse-network-lab/` for one workspace, or
   - `~/.gemini/config/plugins/muse-network-lab/` for all workspaces.
3. Install `requirements.txt` with Python 3.10+.
4. Restart/reload the IDE.
5. Open **Customizations** and verify the plugin components are active.

### Windows Python note

The bundled MCP configuration runs `python3`. If Windows cannot find that command, edit `mcp_config.json` in the installed plugin folder and change:

```json
"command": "python3"
```

to:

```json
"command": "py"
```

or `"python"`, depending on your Python installation. Restart Antigravity after changing it.

### Update or uninstall

```bash
# Update a local clone, then reinstall it
git pull
agy plugin install .

# Disable without deleting files
agy plugin disable muse-network-lab

# Remove the plugin
agy plugin uninstall muse-network-lab
```

## MCP Tools

| Tool | Purpose |
|---|---|
| `muse_status` | Check optional Meta Model API configuration |
| `ask_muse` | Ask Muse Spark/Wonder through Meta Model API |
| `packet_tracer_example_spec` | Return an example topology JSON spec |
| `validate_topology` | Validate IPAM, VLANs, ports, gateways, and config safety |
| `analyze_topology` | Inventory, subnets, SPOF detection, and recommendations |
| `generate_topology_report` | Generate a Markdown architecture report |
| `render_topology_svg` | Render an SVG topology diagram |
| `audit_packet_tracer` | Audit generated file size and SHA-256 |
| `build_packet_tracer` | Generate a Cisco Packet Tracer `.pkt` file |
| `generate_ping_matrix` | Generate a full ping test matrix |
| `generate_service_template` | DHCP config and DNS/Web/FTP/Mail/Proxy/RADIUS setup steps |
| `generate_routing_template` | Static/RIP/OSPF/EIGRP/BGP configuration |
| `generate_acl_template` | Extended ACL configuration |
| `generate_nat_template` | NAT/PAT overload configuration |
| `generate_redundant_core` | Dual-core HSRP, STP, and EtherChannel design |
| `export_device_configs` | Export one config file per device |
| `render_topology_drawio` | Export an editable diagrams.net topology |
| `plan_subnets` | VLSM subnet planner/IPAM |
| `security_audit` | Network hardening audit |
| `simulate_failure` | Device failure and partition simulation |
| `bill_of_materials` | Device/cable BOM estimate |
| `export_multivendor` | Cisco/MikroTik/FortiGate/Linux config starters |
| `design_wireless` | Wireless LAN design starter |
| `auto_layout_topology` | Clean topology coordinates |
| `image_extraction_guide` | Topology image extraction workflow |

## Topology Spec

```json
{
  "devices": [
    {
      "name": "R1",
      "type": "router",
      "x": 450,
      "y": 120,
      "config": [
        "hostname R1",
        "interface GigabitEthernet0/0",
        "ip address 192.168.10.1 255.255.255.0",
        "no shutdown"
      ]
    },
    {
      "name": "PC1",
      "type": "pc",
      "x": 250,
      "y": 420,
      "ip": "192.168.10.10",
      "subnet": "255.255.255.0",
      "gateway": "192.168.10.1"
    }
  ],
  "links": [
    {
      "a": "R1",
      "a_port": "GigabitEthernet0/0",
      "b": "PC1",
      "b_port": "FastEthernet0"
    }
  ]
}
```

## Architecture

```mermaid
flowchart LR
    A[Topology image / assignment] --> B[Antigravity agent]
    B --> C[Network Lab skill]
    C --> D[MCP server]
    D --> E[Validation engine]
    D --> F[Architecture analyzer]
    D --> G[Packet Tracer builder]
    G --> H[.pkt file]
    F --> I[Markdown report]
    F --> J[SVG diagram]
    D -. optional .-> K[Meta Model API]
```

Flutter/mobile integration: [Flutter Integration](docs/FLUTTER_INTEGRATION.md)

More detail: [Architecture](docs/ARCHITECTURE.md) · [Operations](docs/OPERATIONS.md) · [Threat Model](docs/THREAT_MODEL.md)

## Development

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

## Limitations

Packet Tracer does not natively emulate every vendor platform. MikroTik RouterOS and FortiGate FortiOS designs are represented with Cisco routers and ASA firewalls. Advanced services such as SSL VPN, web filtering, RADIUS policy, proxy behavior, and load balancing may require manual service configuration or architectural substitution.

Always open the generated `.pkt`, wait for links to converge, and verify with a ping matrix, routing tables, VLAN status, DHCP/DNS checks, and failover tests.

## Roadmap

- [ ] Native topology image extraction helpers
- [ ] DHCP, DNS, Web, FTP, Mail, and RADIUS service templates
- [ ] OSPF/EIGRP/BGP design assistants
- [ ] Redundant core and EtherChannel generators
- [ ] Wireless LAN and WLC templates
- [x] Automated ping-matrix generation
- [ ] Antigravity Marketplace release

## Contributing

Issues, topology examples, validation rules, device templates, and documentation improvements are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

Never commit API keys or device passwords. See [SECURITY.md](SECURITY.md).

## License

MIT © codewithtama

---

<div align="center">

**If this saves you hours in Packet Tracer, star the repository and share it with your network lab team.** ⭐

</div>

---

<!-- AUTO-UPDATE:START -->
**⏰ Diperbarui pada:**
- **WIB:** Kamis, 31 Desember 2026 03:41:43 WIB
- **WITA:** Kamis, 31 Desember 2026 04:41:43 WITA
- **WIT:** Kamis, 31 Desember 2026 05:41:43 WIT

**💡 Kutipan Inspiratif:**
> *"Perfection is achieved not when there is nothing more to add, but rather when there is nothing more to take away."* — Antoine de Saint-Exupery

🤝 **Jangan lupa follow:** [Instagram @tams_kaisar](https://instagram.com/tams_kaisar) • [GitHub @codewithtama](https://github.com/codewithtama)
<!-- AUTO-UPDATE:END -->
