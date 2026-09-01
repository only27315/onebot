# Install and Quick Start

## Install

> [!IMPORTANT]
> 本 README 可能描述首先在最新源代码中可用的功能。
> 如果你想要最新的功能和新实验，请从源码安装。
> 如果你想要最稳定的日常体验，请从 PyPI 或使用 `uv` 安装。

**从源码安装**（最新功能，实验性变更可能首先在这里发布；推荐用于开发）

```bash
git clone https://github.com/only27315/onebot.git
cd onebot
pip install -e .
```

**使用 [uv](https://github.com/astral-sh/uv) 安装**（稳定版本，快速）

```bash
uv tool install onebot
```

**从 PyPI 安装**（稳定版本）

```bash
pip install onebot
```

### 更新到最新版本

**PyPI / pip**

```bash
pip install -U onebot
onebot --version
```

**uv**

```bash
uv tool upgrade onebot
onebot --version
```

## Quick Start

> [!TIP]
> 在 `~/.onebot/config.json` 中设置你的 API 密钥。
> 获取 API 密钥：[OpenRouter](https://openrouter.ai/keys)（全球）
>
> 对于其他 LLM 提供商，请参阅 [`configuration.md`](./configuration.md)。
>
> 对于网页搜索功能设置，请参阅 [`configuration.md`](./configuration.md#web-search) 中的网页搜索部分。

**1. Initialize**

```bash
onebot onboard
```

如果你想要交互式设置向导，请使用 `onebot onboard --wizard`。

**2. Configure** (`~/.onebot/config.json`)

在你的配置中配置以下**两个部分**（其他选项有默认值）。

*设置你的 API 密钥*（例如 OpenRouter，推荐给全球用户）：
```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-v1-xxx"
    }
  }
}
```

*设置你的模型*（可选择固定提供商 — 默认为自动检测）：
```json
{
  "agents": {
    "defaults": {
      "model": "anthropic/claude-opus-4-5",
      "provider": "openrouter"
    }
  }
}
```

**3. Chat**

```bash
onebot agent
```

就是这样！你在 2 分钟内拥有了一个可用的 AI Agent。
