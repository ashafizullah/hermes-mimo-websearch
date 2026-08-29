# Hermes MiMo Web Search Plugin

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![npm version](https://img.shields.io/npm/v/hermes-mimo-websearch.svg)](https://www.npmjs.com/package/hermes-mimo-websearch)
[![GitHub stars](https://img.shields.io/github/stars/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/stargazers)
[![CI](https://github.com/ashafizullah/hermes-mimo-websearch/actions/workflows/ci.yml/badge.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/actions/workflows/ci.yml)
[![GitHub issues](https://img.shields.io/github/issues/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/issues)

> 🇮🇩 [Bahasa Indonesia](README_ID.md) | 🇨🇳 [中文](README_ZH.md)

A Hermes Agent plugin that uses Xiaomi MiMo's native server-side web search API.

## Features

- **Native MiMo Web Search** — Uses MiMo's built-in `web_search` tool for server-side search
- **Fast & Reliable** — Results come directly from MiMo's search infrastructure
- **Structured Results** — Returns titles, URLs, descriptions, and positions
- **Easy Setup** — Just add your API key and enable the plugin

## Pricing

MiMo Web Search is billed per call (separate from token pricing):
- **Overseas**: $5 / 1,000 calls (~$0.005 per search)
- **Domestic (China)**: ¥16 / 1,000 calls

## Prerequisites

1. **MiMo API Key** (regular pay-as-you-go key, NOT Token Plan)
   - Get one at https://mimo.mi.com
   - Token Plan keys (`tp-...`) do NOT support web search

2. **Hermes Agent** installed
   - Install: `curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash`

## Installation

### Option 1: npm (Recommended)

```bash
npm install -g hermes-mimo-websearch
```

### Option 2: Manual Install

```bash
# Clone this repo
git clone https://github.com/ashafizullah/hermes-mimo-websearch.git

# Copy plugin to Hermes plugins directory
cp -r hermes-mimo-websearch ~/.hermes/plugins/web/mimo
```

### Option 3: Direct Download

```bash
# Create plugin directory
mkdir -p ~/.hermes/plugins/web/mimo

# Download files
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/provider.py -o ~/.hermes/plugins/web/mimo/provider.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/__init__.py -o ~/.hermes/plugins/web/mimo/__init__.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/plugin.yaml -o ~/.hermes/plugins/web/mimo/plugin.yaml
```

## Configuration

### 1. Add API Key to `.env`

```bash
# Add to ~/.hermes/.env
MIMO_API_KEY=sk-your-regular-api-key-here
```

### 2. Update `config.yaml`

```bash
# Enable plugin
hermes config set plugins.enabled '["web/deepseek", "web/mimo"]'

# Set as search backend
hermes config set web.search_backend mimo
```

Or manually edit `~/.hermes/config.yaml`:

```yaml
plugins:
  enabled:
    - web/deepseek
    - web/mimo
  entries:
    web/mimo:
      allow_tool_override: false

web:
  search_backend: mimo
```

### 3. Restart Gateway

```bash
hermes gateway restart
```

## Usage

Once configured, use `web_search` as normal:

```python
# In Hermes chat
web_search(query="latest news Indonesia", limit=5)
```

## How It Works

1. Hermes calls `web_search` tool
2. Plugin sends request to MiMo API with `{"type": "web_search"}` tool
3. MiMo performs server-side search and returns results as annotations
4. Plugin parses annotations and returns structured results

## Switching Between Web Search Backends

You can easily switch between MiMo and DeepSeek web search backends.

### Switch to This Plugin (MiMo)

```bash
hermes config set web.search_backend mimo
hermes gateway restart
```

### Switch to DeepSeek Web Search

```bash
hermes config set web.search_backend deepseek
hermes gateway restart
```

### If You Changed Plugin Code

Clear the plugin cache before restarting:

```bash
rm -rf ~/.hermes/plugins/web/mimo/__pycache__
rm -rf ~/.hermes/plugins/web/deepseek/__pycache__
hermes gateway restart
```

## Troubleshooting

### "webSearchEnabled is false" error

Your API key is a Token Plan key (`tp-...`). You need a regular pay-as-you-go API key.

### Empty results

1. Check logs: `tail -f ~/.hermes/logs/gateway.log | grep mimo`
2. Verify API key: `grep MIMO_API_KEY ~/.hermes/.env`
3. Clear cache: `rm -rf ~/.hermes/plugins/web/mimo/__pycache__`
4. Restart gateway: `hermes gateway restart`

### Wrong base URL

The plugin auto-detects:
- `MIMO_API_KEY` → uses `api.xiaomimimo.com/v1`
- `XIAOMI_API_KEY` → uses `XIAOMI_BASE_URL` from `.env`

## License

[MIT](LICENSE)

## Credits

- Adapted from [hermes-web-deepseek](https://github.com/NousResearch/hermes-agent) plugin
- Built for [Hermes Agent](https://hermes-agent.nousresearch.com) by Nous Research
