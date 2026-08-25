# Hermes MiMo 网页搜索插件

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![npm version](https://img.shields.io/npm/v/hermes-mimo-websearch.svg)](https://www.npmjs.com/package/hermes-mimo-websearch)
[![GitHub stars](https://img.shields.io/github/stars/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/ashafizullah/hermes-mimo-websearch.svg)](https://github.com/ashafizullah/hermes-mimo-websearch/issues)

> 🇬🇧 [English](README.md) | 🇮🇩 [Bahasa Indonesia](README_ID.md)

一个使用小米 MiMo 原生服务器端网页搜索 API 的 Hermes Agent 插件。

## 功能特点

- **MiMo 原生网页搜索** — 使用 MiMo 内置的 `web_search` 工具进行服务器端搜索
- **快速可靠** — 结果直接来自 MiMo 的搜索基础设施
- **结构化结果** — 返回标题、URL、描述和位置
- **设置简单** — 只需添加 API 密钥并启用插件

## 定价

MiMo 网页搜索按调用次数计费（与 token 定价分开）：
- **海外**：$5 / 1,000 次调用（约 $0.005 每次搜索）
- **国内（中国）**：¥16 / 1,000 次调用

## 前提条件

1. **MiMo API 密钥**（普通按量付费密钥，不是 Token Plan）
   - 在 https://mimo.mi.com 获取
   - Token Plan 密钥（`tp-...`）不支持网页搜索

2. **已安装 Hermes Agent**
   - 安装：`curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash`

## 安装

### 方式一：npm（推荐）

```bash
npm install -g hermes-mimo-websearch
```

### 方式二：手动安装

```bash
# 克隆此仓库
git clone https://github.com/ashafizullah/hermes-mimo-websearch.git

# 复制插件到 Hermes 插件目录
cp -r hermes-mimo-websearch ~/.hermes/plugins/web/mimo
```

### 方式三：直接下载

```bash
# 创建插件目录
mkdir -p ~/.hermes/plugins/web/mimo

# 下载文件
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/provider.py -o ~/.hermes/plugins/web/mimo/provider.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/__init__.py -o ~/.hermes/plugins/web/mimo/__init__.py
curl -sL https://raw.githubusercontent.com/ashafizullah/hermes-mimo-websearch/main/plugin.yaml -o ~/.hermes/plugins/web/mimo/plugin.yaml
```

## 配置

### 1. 在 `.env` 中添加 API 密钥

```bash
# 添加到 ~/.hermes/.env
MIMO_API_KEY=sk-你的普通api密钥
```

### 2. 更新 `config.yaml`

```bash
# 启用插件
hermes config set plugins.enabled '["web/deepseek", "web/mimo"]'

# 设置为搜索后端
hermes config set web.search_backend mimo
```

或手动编辑 `~/.hermes/config.yaml`：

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

### 3. 重启网关

```bash
hermes gateway restart
```

## 使用方法

配置完成后，正常使用 `web_search`：

```python
# 在 Hermes 聊天中
web_search(query="最新新闻", limit=5)
```

## 工作原理

1. Hermes 调用 `web_search` 工具
2. 插件向 MiMo API 发送带有 `{"type": "web_search"}` 工具的请求
3. MiMo 执行服务器端搜索并以 annotations 形式返回结果
4. 插件解析 annotations 并返回结构化结果

## 切换网页搜索后端

你可以在 MiMo 和 DeepSeek 网页搜索后端之间轻松切换。

### 切换到此插件（MiMo）

```bash
hermes config set web.search_backend mimo
hermes gateway restart
```

### 切换到 DeepSeek 网页搜索

```bash
hermes config set web.search_backend deepseek
hermes gateway restart
```

### 如果更改了插件代码

重启前清除插件缓存：

```bash
rm -rf ~/.hermes/plugins/web/mimo/__pycache__
rm -rf ~/.hermes/plugins/web/deepseek/__pycache__
hermes gateway restart
```

## 故障排除

### "webSearchEnabled is false" 错误

你的 API 密钥是 Token Plan 密钥（`tp-...`）。你需要一个普通的按量付费 API 密钥。

### 结果为空

1. 查看日志：`tail -f ~/.hermes/logs/gateway.log | grep mimo`
2. 验证 API 密钥：`grep MIMO_API_KEY ~/.hermes/.env`
3. 清除缓存：`rm -rf ~/.hermes/plugins/web/mimo/__pycache__`
4. 重启网关：`hermes gateway restart`

### URL 错误

插件自动检测：
- `MIMO_API_KEY` → 使用 `api.xiaomimimo.com/v1`
- `XIAOMI_API_KEY` → 使用 `.env` 中的 `XIAOMI_BASE_URL`

## 许可证

[MIT](LICENSE)

## 致谢

- 改编自 [hermes-web-deepseek](https://github.com/NousResearch/hermes-agent) 插件
- 为 [Hermes Agent](https://hermes-agent.nousresearch.com) 构建，由 Nous Research 开发
