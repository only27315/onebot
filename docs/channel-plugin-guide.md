# Channel Plugin Guide

通过三个步骤构建自定义 onebot 渠道：继承、打包、安装。

> **注意：** 我们建议针对 onebot 的源代码检出（`pip install -e .`）开发渠道插件，而不是 PyPI 发布版本，这样您始终可以访问最新的基础渠道功能和 API。

## 工作原理

onebot 通过 Python [入口点](https://packaging.python.org/en/latest/specifications/entry-points/)发现渠道插件。当 `onebot gateway` 启动时，它会扫描：

1. `onebot/channels/` 中的内置渠道
2. 在 `onebot.channels` 入口点组下注册的外部包

如果匹配的配置部分有 `"enabled": true`，则渠道会被实例化并启动。

## Quick Start

我们将构建一个最小的 Webhook 渠道，通过 HTTP POST 接收消息并发送回复。

### 项目结构

```text
onebot-channel-webhook/
├── onebot_channel_webhook/
│   ├── __init__.py          # 重新导出 WebhookChannel
│   └── channel.py           # 渠道实现
└── pyproject.toml
```

### 1. 创建您的渠道

```python
# onebot_channel_webhook/__init__.py
from onebot_channel_webhook.channel import WebhookChannel

__all__ = ["WebhookChannel"]
```

```python
# onebot_channel_webhook/channel.py
import asyncio
from typing import Any

from aiohttp import web
from loguru import logger
from pydantic import Field

from onebot.channels.base import BaseChannel
from onebot.bus.events import OutboundMessage
from onebot.bus.queue import MessageBus
from onebot.config.schema import Base


class WebhookConfig(Base):
    """Webhook channel configuration."""
    enabled: bool = False
    port: int = 9000
    allow_from: list[str] = Field(default_factory=list)


class WebhookChannel(BaseChannel):
    name = "webhook"
    display_name = "Webhook"

    def __init__(self, config: Any, bus: MessageBus):
        if isinstance(config, dict):
            config = WebhookConfig(**config)
        super().__init__(config, bus)

    @classmethod
    def default_config(cls) -> dict[str, Any]:
        return WebhookConfig().model_dump(by_alias=True)

    async def start(self) -> None:
        """启动 HTTP 服务器监听传入消息。

        重要：start() 必须永久阻塞（或直到调用 stop()）。
        如果它返回，渠道被认为已死亡。
        """
        self._running = True
        port = self.config.port

        app = web.Application()
        app.router.add_post("/message", self._on_request)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        logger.info("Webhook listening on :{}", port)

        # 阻塞直到停止
        while self._running:
            await asyncio.sleep(1)

        await runner.cleanup()

    async def stop(self) -> None:
        self._running = False

    async def send(self, msg: OutboundMessage) -> None:
        """传递出站消息。

        msg.content  — markdown 文本（根据需要转换为平台格式）
        msg.media    — 要附加的本地文件路径列表
        msg.chat_id  — 接收者（与您传递给 _handle_message 的 chat_id 相同）
        msg.metadata — 可能包含 "_progress": True 用于流式传输块
        """
        logger.info("[webhook] -> {}: {}", msg.chat_id, msg.content[:80])
        # 在真正的插件中：POST 到回调 URL，通过 SDK 发送等

    async def _on_request(self, request: web.Request) -> web.Response:
        """处理传入的 HTTP POST。"""
        body = await request.json()
        sender = body.get("sender", "unknown")
        chat_id = body.get("chat_id", sender)
        text = body.get("text", "")
        media = body.get("media", [])       # URL 列表

        # 这是关键调用：验证 allowFrom，然后将消息放到总线上供代理处理。
        await self._handle_message(
            sender_id=sender,
            chat_id=chat_id,
            content=text,
            media=media,
        )

        return web.json_response({"ok": True})
```

### 2. 注册入口点

```toml
# pyproject.toml
[project]
name = "onebot-channel-webhook"
version = "0.1.0"
dependencies = ["onebot", "aiohttp"]

[project.entry-points."onebot.channels"]
webhook = "onebot_channel_webhook:WebhookChannel"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["onebot_channel_webhook"]
```

键（`webhook`）成为配置部分名称。值指向您的 `BaseChannel` 子类。

### 3. 安装和配置

```bash
pip install -e .
onebot plugins list      # 验证 "Webhook" 显示为 "plugin"
onebot onboard           # 自动为检测到的插件添加默认配置
```

编辑 `~/.onebot/config.json`：

```json
{
  "channels": {
    "webhook": {
      "enabled": true,
      "port": 9000,
      "allowFrom": ["*"]
    }
  }
}
```

### 4. 运行和测试

```bash
onebot gateway
```

在另一个终端中：

```bash
curl -X POST http://localhost:9000/message \
  -H "Content-Type: application/json" \
  -d '{"sender": "user1", "chat_id": "user1", "text": "Hello!"}'
```

代理接收消息并处理它。回复会到达您的 `send()` 方法。

## BaseChannel API

### Required (abstract)

| Method | Description |
|--------|-------------|
| `async start()` | **必须永远阻塞。** 连接到平台，监听消息，对每个消息调用 `_handle_message()`。如果此方法返回，渠道将被视为已死亡。 |
| `async stop()` | 设置 `self._running = False` 并清理。在网关关闭时调用。 |
| `async send(msg: OutboundMessage)` | 将出站消息传递到平台。 |

### 交互式登录

如果您的渠道需要交互式认证（例如二维码扫描），请覆盖 `login(force=False)`：

```python
async def login(self, force: bool = False) -> bool:
    """
    执行渠道特定的交互式登录。

    参数:
        force: 如果为 True，忽略现有凭证并重新认证。

    如果已经认证或登录成功则返回 True。
    """
    # 对于基于二维码的登录：
    # 1. 如果 force，清除已保存的凭证
    # 2. 检查是否已认证（从磁盘/状态加载）
    # 3. 如果没有，显示二维码并轮询确认
    # 4. 成功时保存令牌
```

不需要交互式登录的渠道（例如使用 bot token 的 Telegram、Discord）继承默认的 `login()`，它只返回 `True`。

用户通过以下方式触发交互式登录：
```bash
onebot channels login <channel_name>
onebot channels login <channel_name> --force  # 重新认证
```

### Base 提供的方法

| Method / Property | Description |
|-------------------|-------------|
| `_handle_message(sender_id, chat_id, content, media?, metadata?, session_key?)` | **收到消息时调用此方法。** 检查 `is_allowed()`，然后发布到总线。如果 `supports_streaming` 为 true，则自动设置 `_wants_stream`。 |
| `is_allowed(sender_id)` | 检查 `config.allow_from`；`"*"` 允许所有，`[]` 拒绝所有。 |
| `default_config()` (类方法) | 返回 `onebot onboard` 的默认配置字典。覆盖以声明您的字段。 |
| `transcribe_audio(file_path)` | 通过 Groq Whisper 转录音频（如果已配置）。 |
| `supports_streaming` (属性) | 当配置有 `"streaming": true` **且** 子类覆盖 `send_delta()` 时为 `True`。 |
| `is_running` | 返回 `self._running`。 |
| `login(force=False)` | 执行交互式登录（例如二维码扫描）。如果已认证或登录成功则返回 `True`。在支持交互式登录的子类中覆盖。 |
| `send_reasoning_delta(chat_id, delta, metadata?)` | 流式模型推理/思考内容的可选钩子。默认无操作。 |
| `send_reasoning_end(chat_id, metadata?)` | 标记推理块结束的可选钩子。默认无操作。 |
| `send_reasoning(msg)` | 可选的一次性推理回退。默认转换为 `send_reasoning_delta()` + `send_reasoning_end()`。 |

### 可选（流式传输）

| Method | Description |
|--------|-------------|
| `async send_delta(chat_id, delta, metadata?)` | 覆盖以接收流式块。详见 [流式传输支持](#streaming-support)。 |

### 消息类型

```python
@dataclass
class OutboundMessage:
    channel: str        # 您的渠道名称
    chat_id: str        # 接收者（与您传递给 _handle_message 的值相同）
    content: str        # markdown 文本 — 根据需要转换为平台格式
    media: list[str]    # 要附加的本地文件路径（图像、音频、文档）
    metadata: dict      # 可能包含："_progress" (bool) 用于流式块，
                        #              "message_id" 用于回复线程
```

## 流式传输支持

渠道可以选择加入实时流式传输 —— 智能体逐个令牌发送内容，而不是一次性发送最终消息。这完全是可选的；没有它渠道也能正常工作。

### 工作原理

当**同时**满足以下两个条件时，智能体会通过您的渠道流式传输内容：

1. 配置中有 `"streaming": true`
2. 您的子类覆盖了 `send_delta()`

如果缺少任一条件，智能体会回退到正常的一次性 `send()` 路径。

### 实现 `send_delta`

覆盖 `send_delta` 以处理两种类型的调用：

```python
async def send_delta(self, chat_id: str, delta: str, metadata: dict[str, Any] | None = None) -> None:
    meta = metadata or {}

    if meta.get("_stream_end"):
        # 流式传输完成 —— 进行最终格式化、清理等
        return

    # 常规增量 —— 追加文本，更新屏幕上的消息
    # delta 包含一小段文本（几个令牌）
```

**元数据标志：**

| Flag | Meaning |
|------|---------|
| `_stream_delta: True` | 内容块（delta 包含新文本） |
| `_stream_end: True` | 流式传输完成（delta 为空） |

### 示例：带流式传输的 Webhook

```python
class WebhookChannel(BaseChannel):
    name = "webhook"
    display_name = "Webhook"

    def __init__(self, config: Any, bus: MessageBus):
        if isinstance(config, dict):
            config = WebhookConfig(**config)
        super().__init__(config, bus)
        self._buffers: dict[str, str] = {}

    async def send_delta(self, chat_id: str, delta: str, metadata: dict[str, Any] | None = None) -> None:
        meta = metadata or {}
        if meta.get("_stream_end"):
            text = self._buffers.pop(chat_id, "")
            # 最终传递 —— 格式化并发送完整消息
            await self._deliver(chat_id, text, final=True)
            return

        self._buffers.setdefault(chat_id, "")
        self._buffers[chat_id] += delta
        # 增量更新 —— 将部分文本推送给客户端
        await self._deliver(chat_id, self._buffers[chat_id], final=False)

    async def send(self, msg: OutboundMessage) -> None:
        # 非流式路径 —— 保持不变
        await self._deliver(msg.chat_id, msg.content, final=True)
```

### 配置

为每个渠道启用流式传输：

```json
{
  "channels": {
    "webhook": {
      "enabled": true,
      "streaming": true,
      "allowFrom": ["*"]
    }
  }
}
```

当 `streaming` 为 `false`（默认）或省略时，只调用 `send()` —— 没有流式传输开销。

### BaseChannel 流式传输 API

| Method / Property | Description |
|-------------------|-------------|
| `async send_delta(chat_id, delta, metadata?)` | 覆盖以处理流式块。默认无操作。 |
| `supports_streaming` (属性) | 当配置有 `streaming: true` **且** 子类覆盖 `send_delta` 时返回 `True`。 |

## 进度、工具提示和推理

除了正常的助手文本外，onebot 还可以发出低强调的跟踪块。这些旨在用于 UI 辅助功能，如状态行、可折叠的"已使用工具"组或推理/思考块。没有合适位置显示它们的平台可以安全地忽略它们。

### 进度和工具提示

进度和工具提示通过正常的 `send(msg)` 路径到达。在渲染前检查 `msg.metadata`：

```python
async def send(self, msg: OutboundMessage) -> None:
    meta = msg.metadata or {}

    if meta.get("_tool_hint"):
        # 一个简短的工具痕迹，例如 read_file("config.json")
        await self._send_trace(msg.chat_id, msg.content, kind="tool")
        return

    if meta.get("_progress"):
        # 通用非最终状态，例如 "思考中..." 或 "运行命令中..."
        await self._send_trace(msg.chat_id, msg.content, kind="progress")
        return

    await self._send_message(msg.chat_id, msg.content, media=msg.media)
```

工具提示默认对大多数渠道关闭。用户可以全局或按渠道启用它们：

```json
{
  "channels": {
    "sendToolHints": true,
    "webhook": {
      "enabled": true,
      "sendToolHints": true
    }
  }
}
```

### 推理块

推理通过专用的可选钩子传递，而不是 `send()`。如果您的平台可以将模型推理显示为柔和/可折叠的块，请覆盖 `send_reasoning_delta()` 和 `send_reasoning_end()`。默认实现是无操作，因此不支持的渠道会直接丢弃推理内容。

```python
class WebhookChannel(BaseChannel):
    name = "webhook"
    display_name = "Webhook"

    def __init__(self, config: Any, bus: MessageBus):
        if isinstance(config, dict):
            config = WebhookConfig(**config)
        super().__init__(config, bus)
        self._reasoning_buffers: dict[str, str] = {}

    async def send_reasoning_delta(
        self,
        chat_id: str,
        delta: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        meta = metadata or {}
        stream_id = str(meta.get("_stream_id") or chat_id)
        self._reasoning_buffers[stream_id] = self._reasoning_buffers.get(stream_id, "") + delta
        await self._update_reasoning_block(chat_id, self._reasoning_buffers[stream_id], final=False)

    async def send_reasoning_end(
        self,
        chat_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        meta = metadata or {}
        stream_id = str(meta.get("_stream_id") or chat_id)
        text = self._reasoning_buffers.pop(stream_id, "")
        if text:
            await self._update_reasoning_block(chat_id, text, final=True)
```

**推理元数据标志：**

| Flag | Meaning |
|------|---------|
| `_reasoning_delta: True` | 一个推理/思考块；`delta` 包含新文本。 |
| `_reasoning_end: True` | 当前推理块完成；`delta` 为空。 |
| `_reasoning: True` | 传统的一次性推理。`BaseChannel.send_reasoning()` 将其转换为 delta + end。 |
| `_stream_id` | 此助手轮次/段的稳定 ID。使用它来键入缓冲区，而不是仅使用 `chat_id`。 |

推理可见性由 `showReasoning` 全局或按渠道控制：

```json
{
  "channels": {
    "showReasoning": true,
    "webhook": {
      "enabled": true,
      "showReasoning": true
    }
  }
}
```

推荐的渲染方式：

- 将工具提示和进度渲染为跟踪/状态 UI，而不是作为正常的助手回复。
- 以较低的视觉强调渲染推理，并在平台支持的情况下在完成后将其折叠。
- 将推理与最终答案文本分开。最终答案仍然通过 `send()` 或 `send_delta()` 到达。

## 配置

### 为什么需要 Pydantic 模型

`BaseChannel.is_allowed()` 通过 `getattr(self.config, "allow_from", [])` 读取权限列表。这对于 `allow_from` 是真实 Python 属性的 Pydantic 模型有效，但对于普通 `dict`**会静默失败** —— `dict` 没有 `allow_from` 属性，所以 `getattr` 总是返回默认值 `[]`，导致所有消息被拒绝。

内置渠道使用 Pydantic 配置模型（继承自 `onebot.config.schema` 的 `Base`）。插件渠道**必须执行相同操作**。

### 模式

1. 定义继承自 `onebot.config.schema.Base` 的 Pydantic 模型：

```python
from pydantic import Field
from onebot.config.schema import Base

class WebhookConfig(Base):
    """Webhook 渠道配置。"""
    enabled: bool = False
    port: int = 9000
    allow_from: list[str] = Field(default_factory=list)
```

`Base` 配置了 `alias_generator=to_camel` 和 `populate_by_name=True`，因此 JSON 键如 `"allowFrom"` 和 `"allow_from"` 都被接受。

2. 在 `__init__` 中将 `dict` → 模型转换：

```python
from typing import Any
from onebot.bus.queue import MessageBus

class WebhookChannel(BaseChannel):
    def __init__(self, config: Any, bus: MessageBus):
        if isinstance(config, dict):
            config = WebhookConfig(**config)
        super().__init__(config, bus)
```

3. 将配置作为属性访问（不是 `.get()`）：

```python
async def start(self) -> None:
    port = self.config.port
    token = self.config.token
```

`allowFrom` 由 `_handle_message()` 自动处理 —— 您不需要自己检查它。

覆盖 `default_config()` 以便 `onebot onboard` 自动填充 `config.json`：

```python
@classmethod
def default_config(cls) -> dict[str, Any]:
    return WebhookConfig().model_dump(by_alias=True)
```

> **注意：** `default_config()` 返回普通 `dict`（不是 Pydantic 模型），因为它用于序列化到 `config.json`。推荐的方式是实例化您的配置模型并调用 `model_dump(by_alias=True)` —— 这会自动使用 camelCase 键（`allowFrom`）并将默认值保持在单一事实来源中。

如果未覆盖，基类返回 `{"enabled": false}`。

## 命名约定

| What | Format | Example |
|------|--------|---------|
| PyPI package | `onebot-channel-{name}` | `onebot-channel-webhook` |
| Entry point key | `{name}` | `webhook` |
| Config section | `channels.{name}` | `channels.webhook` |
| Python package | `onebot_channel_{name}` | `onebot_channel_webhook` |

## 本地开发

```bash
git clone https://github.com/you/onebot-channel-webhook
cd onebot-channel-webhook
pip install -e .
onebot plugins list    # 应该显示 "Webhook" 为 "plugin"
onebot gateway         # 端到端测试
```

## 验证

```bash
$ onebot plugins list

  Name       Source    Enabled
  telegram   builtin  yes
  discord    builtin  no
  webhook    plugin   yes
```
