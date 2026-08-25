# Plugin Web Search MiMo untuk Hermes

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![npm version](https://img.shields.io/npm/v/hermes-mimo-websearch.svg)](https://www.npmjs.com/package/hermes-mimo-websearch)
[![GitHub stars](https://img.shields.io/github/stars/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/issues)

> 🇬🇧 [English](README.md) | 🇨🇳 [中文](README_ZH.md)

Plugin Hermes Agent yang menggunakan API web search native dari Xiaomi MiMo.

## Fitur

- **Web Search Native MiMo** — Menggunakan tool `web_search` built-in MiMo untuk pencarian server-side
- **Cepat & Stabil** — Hasil langsung dari infrastruktur search MiMo
- **Hasil Terstruktur** — Mengembalikan judul, URL, deskripsi, dan posisi
- **Mudah Setup** — Tinggal tambah API key dan aktifkan plugin

## Harga

Web Search MiMo dibayar per panggilan (terpisah dari harga token):
- **Luar negeri**: $5 / 1.000 panggilan (~$0.005 per pencarian)
- **Domestik (China)**: ¥16 / 1.000 panggilan

## Syarat

1. **API Key MiMo** (key reguler pay-as-you-go, BUKAN Token Plan)
   - Daftar di https://mimo.mi.com
   - Key Token Plan (`tp-...`) TIDAK mendukung web search

2. **Hermes Agent** terinstall
   - Install: `curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash`

## Instalasi

### Opsi 1: npm (Direkomendasikan)

```bash
npm install -g hermes-mimo-websearch
```

### Opsi 2: Manual

```bash
# Clone repo ini
git clone https://github.com/ashafizullah/hermes-mimo-websearch.git

# Copy plugin ke direktori Hermes
cp -r hermes-mimo-websearch ~/.hermes/plugins/web/mimo
```

### Opsi 3: Langsung Download

```bash
# Buat direktori plugin
mkdir -p ~/.hermes/plugins/web/mimo

# Download file
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/provider.py -o ~/.hermes/plugins/web/mimo/provider.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/__init__.py -o ~/.hermes/plugins/web/mimo/__init__.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/plugin.yaml -o ~/.hermes/plugins/web/mimo/plugin.yaml
```

## Konfigurasi

### 1. Tambah API Key ke `.env`

```bash
# Tambahkan ke ~/.hermes/.env
MIMO_API_KEY=sk-api-key-reguler-kamu
```

### 2. Update `config.yaml`

```bash
# Aktifkan plugin
hermes config set plugins.enabled '["web/deepseek", "web/mimo"]'

# Set sebagai search backend
hermes config set web.search_backend mimo
```

Atau edit manual `~/.hermes/config.yaml`:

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

## Penggunaan

Setelah dikonfigurasi, gunakan `web_search` seperti biasa:

```python
# Di chat Hermes
web_search(query="berita terbaru Indonesia", limit=5)
```

## Cara Kerja

1. Hermes memanggil tool `web_search`
2. Plugin mengirim request ke API MiMo dengan tool `{"type": "web_search"}`
3. MiMo melakukan pencarian server-side dan mengembalikan hasil sebagai annotations
4. Plugin mem-parsing annotations dan mengembalikan hasil terstruktur

## Ganti-Ganti Backend Web Search

Kamu bisa ganti-ganti antara MiMo dan DeepSeek sebagai backend web search.

### Switch ke Plugin Ini (MiMo)

```bash
hermes config set web.search_backend mimo
hermes gateway restart
```

### Switch ke DeepSeek Web Search

```bash
hermes config set web.search_backend deepseek
hermes gateway restart
```

### Kalau Baru Saja Ubah Code Plugin

Hapus cache plugin sebelum restart:

```bash
rm -rf ~/.hermes/plugins/web/mimo/__pycache__
rm -rf ~/.hermes/plugins/web/deepseek/__pycache__
hermes gateway restart
```

## Troubleshooting

### Error "webSearchEnabled is false"

API key kamu adalah key Token Plan (`tp-...`). Kamu butuh key reguler pay-as-you-go.

### Hasil kosong

1. Cek log: `tail -f ~/.hermes/logs/gateway.log | grep mimo`
2. Verifikasi API key: `grep MIMO_API_KEY ~/.hermes/.env`
3. Hapus cache: `rm -rf ~/.hermes/plugins/web/mimo/__pycache__`
4. Restart gateway: `hermes gateway restart`

### URL salah

Plugin auto-detect:
- `MIMO_API_KEY` → pakai `api.xiaomimimo.com/v1`
- `XIAOMI_API_KEY` → pakai `XIAOMI_BASE_URL` dari `.env`

## Lisensi

[MIT](LICENSE)

## Kredit

- Diadaptasi dari plugin [hermes-web-deepseek](https://github.com/NousResearch/hermes-agent)
- Dibuat untuk [Hermes Agent](https://hermes-agent.nousresearch.com) oleh Nous Research
