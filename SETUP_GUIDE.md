# Gemini CLI OpenAI Setup Guide

## Overview
This project transforms Google's Gemini AI models into OpenAI-compatible API endpoints. You can use Gemini models (like GPT but from Google) through the familiar OpenAI API format, running locally on your machine.

## What We Built
- **Local API Server** that runs on `http://127.0.0.1:8787`
- **OpenAI-Compatible Endpoints** - works with any tool that supports OpenAI API
- **Free Access** to Google's Gemini AI models using OAuth2 authentication
- **No API Keys Required** from Google - uses your Google account credentials

## Prerequisites
Before starting, you need:
1. A Google account with access to Gemini
2. Node.js and npm installed
3. A Cloudflare account (free tier is fine)

## Setup Steps

### Step 1: Install Gemini CLI and Authenticate
```bash
# Install the official Google Gemini CLI
npm install -g @google/gemini-cli

# Run and authenticate with your Google account
gemini
```
- Select "Login with Google"
- A browser will open - sign in with your Google account
- Credentials will be saved to `C:\Users\YOUR_USERNAME\.gemini\oauth_creds.json`

### Step 2: Clone and Install Dependencies
```bash
# Clone the repository
git clone https://github.com/GewoonJaap/gemini-cli-openai.git
cd gemini-cli-openai

# Install dependencies
npm install --force
```

### Step 3: Setup Cloudflare Wrangler
```bash
# Login to Cloudflare
npx wrangler login

# Create a KV namespace for token caching
npx wrangler kv namespace create "GEMINI_CLI_KV"
```
Note the namespace ID that's returned.

### Step 4: Configure Environment

**Update `wrangler.toml`:**
```toml
kv_namespaces = [
  { binding = "GEMINI_CLI_KV", id = "YOUR_KV_NAMESPACE_ID" }
]

[vars]
GEMINI_PROJECT_ID = "YOUR_PROJECT_ID"
ENABLE_REAL_THINKING = "true"
ENABLE_AUTO_MODEL_SWITCHING = "true"
```

**Create `.dev.vars` file:**
```bash
# OAuth2 credentials from Gemini CLI (paste the entire JSON from oauth_creds.json)
GCP_SERVICE_ACCOUNT={"access_token":"...","refresh_token":"...","scope":"...","token_type":"Bearer","id_token":"...","expiry_date":...}

# Your API key for authentication
OPENAI_API_KEY=sk-your-secret-key-here

# Optional settings
ENABLE_REAL_THINKING=true
ENABLE_AUTO_MODEL_SWITCHING=true
GEMINI_PROJECT_ID=your-project-id
```

### Step 5: Get Your Google Cloud Project ID
```bash
# Use the access token from oauth_creds.json
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  "https://cloudresourcemanager.googleapis.com/v1/projects"
```
Look for a project with "Gemini API" in the name - use that project ID.

### Step 6: Enable Required Google Cloud API
Visit this URL and click "Enable":
```
https://console.developers.google.com/apis/api/cloudaicompanion.googleapis.com/overview?project=YOUR_PROJECT_ID
```

### Step 7: Start the Server
```bash
npm run dev
```

The server will start on `http://127.0.0.1:8787`

## How to Use

### Basic cURL Example
```bash
curl -X POST http://127.0.0.1:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-your-secret-key-here" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [
      {"role": "user", "content": "Hello! How are you?"}
    ]
  }'
```

### Python Example (OpenAI SDK)
```python
from openai import OpenAI

# Initialize client
client = OpenAI(
    base_url="http://127.0.0.1:8787/v1",
    api_key="sk-your-secret-key-here"
)

# Make a request
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "user", "content": "Explain quantum computing"}
    ]
)

print(response.choices[0].message.content)
```

### With Streaming
```python
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Write a story"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### JavaScript/TypeScript Example
```javascript
import OpenAI from 'openai';

const client = new OpenAI({
  baseURL: 'http://127.0.0.1:8787/v1',
  apiKey: 'sk-your-secret-key-here',
});

const response = await client.chat.completions.create({
  model: 'gemini-2.5-flash',
  messages: [
    { role: 'user', content: 'Hello!' }
  ],
});

console.log(response.choices[0].message.content);
```

## Available Models

| Model | Best For | Speed |
|-------|----------|-------|
| `gemini-2.5-pro` | Complex reasoning, coding | Slower |
| `gemini-2.5-flash` | General tasks, fast responses | Fast |
| `gemini-2.5-flash-lite` | Simple queries | Fastest |

## Features

### 1. Real Thinking Mode
Enable advanced reasoning:
```python
response = client.chat.completions.create(
    model="gemini-2.5-pro",
    messages=[{"role": "user", "content": "Solve this step by step: 15 * 24"}],
    extra_body={
        "include_reasoning": True,
        "thinking_budget": 1024
    }
)
```

### 2. Vision Support
Send images to the model:
```python
import base64

# Read and encode image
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

### 3. Function Calling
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
            },
            "required": ["location"]
        }
    }
}]

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "What's the weather in Paris?"}],
    tools=tools
)
```

## API Endpoints

### List Models
```
GET http://127.0.0.1:8787/v1/models
```

### Chat Completions
```
POST http://127.0.0.1:8787/v1/chat/completions
```

### Debug Cache Status
```
GET http://127.0.0.1:8787/v1/debug/cache
```

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GCP_SERVICE_ACCOUNT` | OAuth2 credentials JSON | Required |
| `OPENAI_API_KEY` | Your API key for auth | Required |
| `GEMINI_PROJECT_ID` | Google Cloud project ID | Auto-discovered |
| `ENABLE_REAL_THINKING` | Enable reasoning mode | false |
| `ENABLE_AUTO_MODEL_SWITCHING` | Fallback pro→flash | false |

## Troubleshooting

### Error: "Could not discover project ID"
**Solution:** Set `GEMINI_PROJECT_ID` in `.dev.vars` or `wrangler.toml`

### Error: "403 Permission Denied"
**Solution:** Enable the "Gemini for Google Cloud API" at:
```
https://console.developers.google.com/apis/api/cloudaicompanion.googleapis.com
```

### Error: "401 Authentication Error"
**Solution:**
1. Check your OAuth credentials are valid
2. Re-run `gemini` CLI to refresh credentials
3. Update `GCP_SERVICE_ACCOUNT` in `.dev.vars`

### Token Expired
The access token expires after ~1 hour. The system automatically refreshes it using the refresh token.

## Integration Examples

### Use with Cline (VS Code Extension)
1. Install Cline in VS Code
2. Configure settings:
   - API Provider: OpenAI
   - Base URL: `http://127.0.0.1:8787/v1`
   - API Key: `sk-your-secret-key-here`
3. Select model: `gemini-2.5-flash`

### Use with Open WebUI
1. Add OpenAI-compatible endpoint
2. Base URL: `http://127.0.0.1:8787/v1`
3. API Key: `sk-your-secret-key-here`

### Use with LiteLLM
```python
import litellm

litellm.api_base = "http://127.0.0.1:8787/v1"
litellm.api_key = "sk-your-secret-key-here"

response = litellm.completion(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Hello"}]
)
```

## Cost
- **Free Tier:** Google provides free quota for Gemini API
- **No Credit Card Required:** Uses your Google account
- **Local Hosting:** No Cloudflare costs for local development

## Security Notes
1. Keep your `.dev.vars` file private (never commit to git)
2. Use a strong `OPENAI_API_KEY`
3. OAuth credentials expire and auto-refresh
4. Local server is only accessible from your machine by default

## Stopping the Server
Press `Ctrl+C` in the terminal where the server is running.

## Getting Help
- **GitHub Issues:** https://github.com/GewoonJaap/gemini-cli-openai/issues
- **Original Repo:** https://github.com/GewoonJaap/gemini-cli-openai
- **Gemini CLI:** https://github.com/google-gemini/gemini-cli

## What's Next?
Once running locally, you can:
1. Deploy to Cloudflare Workers for global access
2. Integrate with your favorite AI tools
3. Build applications using the OpenAI SDK
4. Use with any tool that supports OpenAI API

---

**Setup Date:** 2025-11-06
**Configured By:** Hatim Alshehri
**Project ID:** gen-lang-client-0384493197
**KV Namespace:** 987cf6b7fee144c6a175675c09e54dee
