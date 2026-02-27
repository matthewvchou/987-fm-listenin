# 987 FM Listenin

Very basic web app to listen to 987 FM Singapore from anywhere via a relay server hosted on Fly.io in Singapore.

## How it works

A Flask server runs in Singapore on Fly.io, proxies the geo-locked audio stream from StreamTheWorld CDN, and serves a browser-based player. No VPN or client software needed.

```
You (anywhere) → https://987-fm-listenin.fly.dev → [relay in Singapore] → StreamTheWorld CDN
```

Access is protected by a shared password via HTTP Basic Auth.

## Deploying changes

```bash
fly deploy
```

To update the password:

```bash
fly secrets set RADIO_PASSWORD="yournewpassword"
```

## Stream endpoints

| Format | URL |
|--------|-----|
| Player | `https://987-fm-listenin.fly.dev/` |
| AAC (default) | `https://987-fm-listenin.fly.dev/stream/aac` |
| MP3 (fallback) | `https://987-fm-listenin.fly.dev/stream/mp3` |

## Local development

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python src/radio/server.py
```

Requires a `.env` file with:

```
RADIO_PASSWORD="yourpassword"
```

## Project structure

```
src/
  radio/
    server.py   # Flask relay server + HTML5 player
Dockerfile      # Container config for Fly.io
fly.toml        # Fly.io deployment config (region: Singapore)
requirements.txt
```
