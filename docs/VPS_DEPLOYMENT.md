# VPS Deployment

## Docker Compose

```bash
git clone https://github.com/codewithtama/muse-network-lab.git
cd muse-network-lab
export NETWORK_LAB_TOKEN='ganti-dengan-token-acak-panjang'
docker compose up -d --build
curl http://127.0.0.1:8765/health
```

The API binds to localhost only. Put HTTPS in front of it with Caddy or Nginx.

## Caddy example

```caddyfile
api.example.com {
    reverse_proxy 127.0.0.1:8765
}
```

Then use `https://api.example.com` as the Network Lab API URL in the Flutter app and enter the same token.

## Update

```bash
cd muse-network-lab
git pull
docker compose up -d --build
```
