# 🚀 Deployment — VoiceFlow AI

> How to run VoiceFlow AI in local dev, staging, and production environments.

---

## Environment Overview

| Environment | VOICEVOX Engine | App Server | Frontend | Notes |
|-------------|----------------|------------|----------|-------|
| Local dev | Docker (localhost) | `uvicorn --reload` | `astro dev` | Full stack |
| Staging | Docker (Fly.io) | Fly.io machine | Cloudflare Pages | Branch deploys |
| Production | Docker (Fly.io) | Fly.io machine | Cloudflare Pages | Main branch |

---

## Local Development

### Prerequisites

- Docker Desktop
- Python 3.10+
- Node.js 18+ (for web UI only)

### 1. Start VOICEVOX Engine

```bash
# CPU mode (recommended for dev)
docker run -d \
  --name voicevox \
  -p 50021:50021 \
  voicevox/voicevox_engine:cpu-ubuntu20.04-latest

# GPU mode (NVIDIA)
docker run -d \
  --name voicevox \
  --gpus all \
  -p 50021:50021 \
  voicevox/voicevox_engine:nvidia-ubuntu20.04-latest
```

### 2. Start API server

```bash
source .venv/bin/activate
uvicorn voiceflow.api:app --reload --port 8080
```

### 3. Start Web UI (optional)

```bash
cd web
npm install
npm run dev
# → http://localhost:4321
```

### 4. Full stack with Docker Compose

```bash
docker compose up --build
```

`docker-compose.yml`:

```yaml
version: "3.9"
services:
  voicevox:
    image: voicevox/voicevox_engine:cpu-ubuntu20.04-latest
    ports:
      - "50021:50021"
    restart: unless-stopped

  api:
    build: .
    ports:
      - "8080:8080"
    environment:
      - VOICEVOX_URL=http://voicevox:50021
    depends_on:
      - voicevox
    restart: unless-stopped

  web:
    build: ./web
    ports:
      - "4321:4321"
    environment:
      - API_URL=http://api:8080
    depends_on:
      - api
```

---

## Environment Variables

Create `.env` in project root:

```dotenv
# VOICEVOX Engine
VOICEVOX_URL=http://localhost:50021

# API Server
API_HOST=0.0.0.0
API_PORT=8080
API_SECRET_KEY=change-me-in-production

# Storage (optional — for cloud audio file saving)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
STORAGE_BUCKET=voiceflow-audio

# Output
DEFAULT_OUTPUT_DIR=./output
DEFAULT_FORMAT=wav
```

---

## Production — Fly.io

### Setup

```bash
brew install flyctl
fly auth login
fly launch  # follow prompts, creates fly.toml
```

### `fly.toml`

```toml
app = "voiceflow-api"
primary_region = "nrt"   # Tokyo — lowest latency for JP users

[build]
  dockerfile = "Dockerfile"

[env]
  API_PORT = "8080"

[http_service]
  internal_port = 8080
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 1

[[vm]]
  memory = "2gb"
  cpu_kind = "shared"
  cpus = 2
```

> VOICEVOX requires ~1.5GB RAM minimum. Use `memory = "2gb"` or higher.

### Deploy

```bash
fly deploy
fly secrets set API_SECRET_KEY="your-production-secret"
fly secrets set SUPABASE_URL="https://..."
fly secrets set SUPABASE_SERVICE_KEY="..."
```

### VOICEVOX on Fly.io

Run VOICEVOX as a separate Fly.io app (internal networking):

```bash
fly launch --name voicevox-engine
# Use image: voicevox/voicevox_engine:cpu-ubuntu20.04-latest
# Internal URL: http://voicevox-engine.internal:50021
```

Update `VOICEVOX_URL` in API secrets accordingly.

---

## Frontend — Cloudflare Pages

```bash
cd web
npm run build
```

**Cloudflare Pages settings:**

| Setting | Value |
|---------|-------|
| Build command | `npm run build` |
| Output directory | `dist` |
| Root directory | `web` |
| Node version | `18` |

**Environment variables (Cloudflare dashboard):**

```
PUBLIC_API_URL = https://voiceflow-api.fly.dev
```

**Custom domain:** `app.voiceflow.ai` → CNAME to Cloudflare Pages

---

## CI/CD — GitHub Actions

`.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -e ".[dev]"
      - run: pytest tests/

  deploy-api:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: superfly/flyctl-actions/setup-flyctl@master
      - run: flyctl deploy --remote-only
        env:
          FLY_API_TOKEN: ${{ secrets.FLY_API_TOKEN }}

  deploy-web:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 18
      - run: cd web && npm ci && npm run build
      - uses: cloudflare/pages-action@v1
        with:
          apiToken: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          accountId: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
          projectName: voiceflow-web
          directory: web/dist
```

---

## Health Checks

```bash
# API health
curl https://voiceflow-api.fly.dev/health
# → {"status":"ok","voicevox":"connected","version":"0.1.0"}

# VOICEVOX engine
curl http://voicevox-engine.internal:50021/version

# List voices (smoke test)
curl https://voiceflow-api.fly.dev/voices
```

---

## Scaling Notes

- VOICEVOX CPU synthesis: ~2–4s per sentence on 2 vCPU
- For high-throughput use, run multiple VOICEVOX engine replicas behind a simple round-robin proxy
- Audio file storage: use Supabase Storage or Cloudflare R2 to offload generated files from app memory
- Rate limiting: implement via Cloudflare WAF rules on the `/generate` endpoint
