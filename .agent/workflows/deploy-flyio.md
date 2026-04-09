---
description: Deploy VoiceboxJP to Fly.io (VOICEVOX + FastAPI + Astro in one container)
---

# Deploy to Fly.io

// turbo-all

Everything runs in a single Fly.io machine: VOICEVOX engine + FastAPI backend + Astro frontend, managed by Supervisord behind Nginx.

## Prerequisites

- Git installed
- Fly.io account (https://fly.io — sign up with credit card)

## Step 1: Install Fly CLI

```powershell
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"
```

Verify installation:
```powershell
fly version
```

## Step 2: Authenticate

```powershell
fly auth login
```

This opens a browser for OAuth login. After authenticating, return to the terminal.

## Step 3: Launch the App (first time only)

```powershell
cd d:\Codebase\VoiceboxJP
fly launch --name voiceflow-api --region nrt --no-deploy
```

- If prompted about an existing `fly.toml`, choose **Yes** to use it
- Say **No** to databases (we don't need any)
- Region `nrt` = Tokyo (best for Japanese TTS users)

## Step 4: Set Secrets

```powershell
fly secrets set API_SECRET_KEY=your-production-secret-key-here
```

## Step 5: Deploy

```powershell
fly deploy
```

This will:
1. Build the Docker image remotely (multi-stage)
2. Stage 1: Build Astro frontend (`npm ci && npm run build`)
3. Stage 2: Base VOICEVOX engine image + Python 3.11 + Nginx
4. Push the image and start the machine

First deploy takes ~5-10 minutes (VOICEVOX image is large). Subsequent deploys are faster due to layer caching.

## Step 6: Verify

```powershell
# Check status
fly status

# View logs
fly logs

# Test health endpoint
curl https://voiceflow-api.fly.dev/api/health

# Test voice list
curl https://voiceflow-api.fly.dev/api/voices

# Open in browser
fly open
```

## Useful Commands

```powershell
# View real-time logs
fly logs

# SSH into the running machine
fly ssh console

# Scale machine resources
fly scale memory 4096    # upgrade to 4GB if needed
fly scale count 2        # add a second machine for HA

# Restart the app
fly app restart

# Check billing
fly billing

# Destroy the app (careful!)
fly app destroy voiceflow-api
```

## Troubleshooting

### VOICEVOX engine not starting
```powershell
fly ssh console
supervisorctl status          # check all 3 processes
supervisorctl tail voicevox   # view VOICEVOX logs
curl http://127.0.0.1:50021/version  # test engine directly
```

### Out of memory
```powershell
fly scale memory 4096   # upgrade to 4GB RAM
```

### Redeploy after code changes
```powershell
fly deploy
```

## Architecture

```
Internet → Fly.io Edge (HTTPS)
              ↓
         Nginx (:8080)
         ├── /api/*  → FastAPI (:8000) → VOICEVOX (:50021)
         └── /*      → Static Astro files (/app/static/)
```

## Cost

- **shared-cpu-2x, 2GB RAM**: ~$10-12/mo
- **Auto-stop when idle**: saves money during low traffic
- **Estimated with auto-stop**: ~$5-7/mo for light usage
