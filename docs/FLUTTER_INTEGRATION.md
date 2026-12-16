# Flutter Integration

Muse Network Lab exposes two interfaces over the same Python engine:

- **MCP** for Antigravity and AI clients.
- **REST** for Flutter/mobile apps.

## Run the REST bridge

```bash
NETWORK_LAB_TOKEN=change-me python3 scripts/rest_server.py
```

Default address: `http://127.0.0.1:8765`

For a physical Android phone, deploy the bridge on a VPS/cloud service behind HTTPS, or run it on your laptop and use the laptop LAN IP during development. Android emulators can reach the host machine through `http://10.0.2.2:8765`.

## Endpoints

| Endpoint | Body | Result |
|---|---|---|
| `GET /health` | - | service status |
| `POST /api/validate` | `{"spec": {...}}` | validation result |
| `POST /api/analyze` | `{"spec": {...}}` | architecture analysis |
| `POST /api/report` | `{"spec": {...}}` | Markdown report |
| `POST /api/ping-matrix` | `{"spec": {...}}` | ping tests |
| `POST /api/security-audit` | `{"spec": {...}}` | hardening findings |
| `POST /api/bill-of-materials` | `{"spec": {...}}` | BOM estimate |
| `POST /api/svg` | `{"spec": {...}}` | SVG diagram |
| `POST /api/drawio` | `{"spec": {...}}` | Draw.io diagram |
| `POST /api/subnet-plan` | `{"base_network":"10.0.0.0/16","requirements":[...]}` | VLSM plan |
| `POST /api/simulate-failure` | `{"spec": {...},"failed_device":"CORE-1"}` | failure simulation |

## Flutter

Add the `http` package, then use `examples/flutter/network_lab_client.dart`.

```dart
final client = NetworkLabClient(
  baseUrl: 'https://api.example.com',
  token: userToken,
);
final result = await client.validate(topologySpec);
```

Never embed a shared server secret or `MODEL_API_KEY` in the APK. Issue per-user tokens from your backend/auth system.
