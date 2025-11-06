# Gemini CLI OpenAI - Local Setup

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-Personal%20Use-green)
![Status](https://img.shields.io/badge/status-working-success)

> Transform Google's Gemini AI models into OpenAI-compatible endpoints. Access powerful AI models for free using your Google account, running locally or deployed to Cloudflare Workers.

## Overview

This project creates a bridge between Google's Gemini AI and the OpenAI API format, allowing you to:

- ✅ Use Gemini models with any OpenAI-compatible tool
- ✅ Access powerful AI for FREE through Google's Code Assist API
- ✅ Run locally for privacy and development
- ✅ Deploy to Cloudflare Workers for production use
- ✅ Support for vision, streaming, and function calling

## Features

- 🔐 **OAuth2 Authentication** - No API keys, uses Google account
- 🎯 **OpenAI-Compatible** - Drop-in replacement for OpenAI endpoints
- 🖼️ **Vision Support** - Multi-modal with image analysis
- 🔧 **Tool Calling** - Function calling capabilities
- 🧠 **Advanced Reasoning** - Gemini's thinking mode
- ⚡ **Edge Deployment** - Global access via Cloudflare
- 🆓 **Free Tier** - Leverage Google's free quota

## Quick Start

### Prerequisites

- Google account with Gemini access
- Node.js and npm installed
- Cloudflare account (for deployment)
- Python 3.10+ (for example scripts)

### Installation

1. **Clone and setup**
   ```bash
   git clone <your-repo-url>
   cd gemini-cli-openai
   npm install --force
   ```

2. **Get OAuth credentials**
   ```bash
   npm install -g @google/gemini-cli
   gemini  # Login with Google
   ```

   Credentials saved to: `~/.gemini/oauth_creds.json`

3. **Setup Cloudflare**
   ```bash
   npx wrangler login
   npx wrangler kv namespace create "GEMINI_CLI_KV"
   ```

4. **Configure environment**

   Update `wrangler.toml`:
   ```toml
   kv_namespaces = [
     { binding = "GEMINI_CLI_KV", id = "YOUR_KV_NAMESPACE_ID" }
   ]

   [vars]
   GEMINI_PROJECT_ID = "YOUR_PROJECT_ID"
   ENABLE_REAL_THINKING = "true"
   ENABLE_AUTO_MODEL_SWITCHING = "true"
   ```

   Create `.dev.vars`:
   ```bash
   GCP_SERVICE_ACCOUNT={"access_token":"...","refresh_token":"..."}
   OPENAI_API_KEY=sk-your-custom-key
   ```

5. **Enable Google Cloud API**

   Visit and enable:
   ```
   https://console.developers.google.com/apis/api/cloudaicompanion.googleapis.com
   ```

6. **Start the server**
   ```bash
   npm run dev
   ```

   Server runs on: `http://127.0.0.1:8787`

## Usage

### Python Example

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8787/v1",
    api_key="sk-your-custom-key"
)

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "user", "content": "Explain quantum computing"}
    ],
    stream=False
)

print(response.choices[0].message.content)
```

### cURL Example

```bash
curl -X POST http://127.0.0.1:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-your-custom-key" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "Hello!"}],
    "stream": false
  }'
```

### Streaming Response

```python
stream = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Write a story"}],
    stream=True
)

for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

## Available Models

| Model | Context | Best For | Speed |
|-------|---------|----------|-------|
| `gemini-2.5-flash` | 1M tokens | General tasks | Fast ⚡ |
| `gemini-2.5-pro` | 1M tokens | Complex reasoning | Slower 🧠 |
| `gemini-2.5-flash-lite` | 1M tokens | Simple queries | Fastest 🚀 |

## API Endpoints

### Chat Completions
```
POST /v1/chat/completions
```

### List Models
```
GET /v1/models
```

### Debug Cache
```
GET /v1/debug/cache
```

## Advanced Features

### Vision/Image Analysis

```python
import base64

with open("image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {"type": "image_url", "image_url": {
                "url": f"data:image/jpeg;base64,{image_data}"
            }}
        ]
    }]
)
```

### Function Calling

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get weather for a location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"}
            }
        }
    }
}]

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Weather in Paris?"}],
    tools=tools
)
```

### Real Thinking Mode

```python
response = client.chat.completions.create(
    model="gemini-2.5-pro",
    messages=[{"role": "user", "content": "Solve: 15 * 24 step by step"}],
    extra_body={
        "include_reasoning": True,
        "thinking_budget": 1024
    }
)
```

## Integration Examples

### VS Code Extensions (Cline/Cursor)

1. Install extension
2. Configure:
   - API Provider: `OpenAI`
   - Base URL: `http://127.0.0.1:8787/v1`
   - API Key: `sk-your-custom-key`
   - Model: `gemini-2.5-flash`

### Open WebUI

1. Add OpenAI-compatible endpoint
2. Base URL: `http://127.0.0.1:8787/v1`
3. API Key: `sk-your-custom-key`

### LiteLLM

```python
import litellm

litellm.api_base = "http://127.0.0.1:8787/v1"
litellm.api_key = "sk-your-custom-key"

response = litellm.completion(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Hello"}]
)
```

## Deployment

### Deploy to Cloudflare Workers

1. **Set secrets**
   ```bash
   echo 'your-oauth-json' | npx wrangler secret put GCP_SERVICE_ACCOUNT
   echo 'sk-your-key' | npx wrangler secret put OPENAI_API_KEY
   echo 'your-project-id' | npx wrangler secret put GEMINI_PROJECT_ID
   ```

2. **Register subdomain** (first time only)
   Visit: https://dash.cloudflare.com/workers/onboarding

3. **Deploy**
   ```bash
   npm run deploy
   ```

Your API will be available at: `https://your-worker.workers.dev`

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GCP_SERVICE_ACCOUNT` | ✅ | OAuth2 credentials JSON |
| `GEMINI_PROJECT_ID` | ✅ | Google Cloud project ID |
| `OPENAI_API_KEY` | ❌ | Custom API key for auth |
| `ENABLE_REAL_THINKING` | ❌ | Enable reasoning mode |
| `ENABLE_AUTO_MODEL_SWITCHING` | ❌ | Fallback pro→flash |

## Troubleshooting

### Error: "Could not discover project ID"
**Solution:** Set `GEMINI_PROJECT_ID` in `.dev.vars` or `wrangler.toml`

### Error: "403 Permission Denied"
**Solution:** Enable "Gemini for Google Cloud API" in Google Cloud Console

### Error: "401 Authentication Error"
**Solution:**
1. Check OAuth credentials are valid
2. Re-run `gemini` CLI to refresh
3. Update `GCP_SERVICE_ACCOUNT`

### Token Expired
The access token auto-refreshes using the refresh token.

## Example Scripts

This repo includes ready-to-use Python scripts:

- `working_test.py` - Full test suite
- `chatbot.py` - Interactive chat interface
- `run_test.bat` - Windows batch file for tests
- `run_chatbot.bat` - Windows batch file for chatbot

## Project Structure

```
gemini-cli-openai/
├── src/                    # TypeScript source code
│   ├── index.ts           # Main entry point
│   ├── auth.ts            # OAuth2 authentication
│   ├── gemini-client.ts   # Gemini API client
│   └── routes/            # API routes
├── .dev.vars              # Local environment (DO NOT COMMIT)
├── wrangler.toml          # Cloudflare configuration
├── package.json           # Dependencies
└── README.md              # This file
```

## Security Notes

1. **Never commit** `.dev.vars` or credentials
2. Use strong `OPENAI_API_KEY` values
3. OAuth tokens auto-refresh
4. Local server is localhost-only by default

## Cost & Limits

- **Free Tier:** Google provides free quota
- **No Credit Card:** Uses Google account
- **Rate Limits:** Subject to Google's limits
- **Local Hosting:** No Cloudflare costs in dev

## Credits

- Original Project: [gemini-cli-openai](https://github.com/GewoonJaap/gemini-cli-openai)
- Powered by: [Google Gemini](https://gemini.google.com/)
- Framework: [Hono](https://hono.dev/)
- Platform: [Cloudflare Workers](https://workers.cloudflare.com/)

## License

This codebase is provided for personal use and self-hosting only. See LICENSE for details.

## Documentation

- **Quick Start:** See `QUICK_START.txt`
- **Full Setup:** See `SETUP_GUIDE.md`
- **Original Docs:** [GitHub](https://github.com/GewoonJaap/gemini-cli-openai)

## Support

For issues and questions:
- Check `SETUP_GUIDE.md` for detailed instructions
- Original repo: https://github.com/GewoonJaap/gemini-cli-openai/issues

---

**Status:** ✅ Working and tested
**Last Updated:** 2025-11-06
**Maintainer:** Hatim Alshehri (@InnoSoft)
