# WebSocket Server Channel

Onebot 可以充当 WebSocket 服务器，允许外部客户端（Web 应用、CLI、脚本）通过持久连接实时与代理交互。

## 功能

- 通过 WebSocket 进行双向实时通信
- 流式传输支持 — 逐个令牌接收代理响应
- 基于令牌的身份验证（静态令牌和短期颁发的令牌）
- 多聊天多路复用 — 一个连接可以运行多个并发的 `chat_id`
- TLS/SSL 支持（WSS），强制要求最低 TLSv1.2
- 通过 `allowFrom` 进行客户端白名单
- 自动清理死连接

## 快速开始

### 1. 配置

在 `config.json` 中的 `channels.websocket` 下添加：

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "host": "127.0.0.1",
      "port": 8765,
      "path": "/",
      "websocketRequiresToken": false,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

### 2. 启动 onebot

```bash
onebot gateway
```

您应该会看到：

```text
WebSocket server listening on ws://127.0.0.1:8765/
```

### 3. 连接客户端

```bash
# 使用 websocat
websocat ws://127.0.0.1:8765/?client_id=alice

# Using Python
import asyncio, json, websockets

async def main():
    async with websockets.connect("ws://127.0.0.1:8765/?client_id=alice") as ws:
        ready = json.loads(await ws.recv())
        print(ready)  # {"event": "ready", "chat_id": "...", "client_id": "alice"}
        await ws.send(json.dumps({"content": "Hello onebot!"}))
        reply = json.loads(await ws.recv())
        print(reply["text"])

asyncio.run(main())
```

## 连接 URL

```text
ws://{host}:{port}{path}?client_id={id}&token={token}
```

| Parameter | Required | Description |
|-----------|----------|-------------|
| `client_id` | No | Identifier for `allowFrom` authorization. Auto-generated as `anon-xxxxxxxxxxxx` if omitted. Truncated to 128 chars. |
| `token` | Conditional | Authentication token. Required when `websocketRequiresToken` is `true` or `token` (static secret) is configured. |

## 线路协议

所有帧都是 JSON 文本。每条消息都有一个 `event` 字段。

### Server → Client

**`ready`** — 连接建立后立即发送：

```json
{
  "event": "ready",
  "chat_id": "uuid-v4",
  "client_id": "alice"
}
```

**`message`** — full agent response:

```json
{
  "event": "message",
  "chat_id": "uuid-v4",
  "text": "Hello! How can I help?",
  "media": ["/tmp/image.png"],
  "reply_to": "msg-id"
}
```

`media` 和 `reply_to` 仅在适用时存在。

**`delta`** — 流式文本块（仅在 `streaming: true` 时）：

```json
{
  "event": "delta",
  "chat_id": "uuid-v4",
  "text": "Hello",
  "stream_id": "s1"
}
```

**`stream_end`** — 标记流式段的结束：

```json
{
  "event": "stream_end",
  "chat_id": "uuid-v4",
  "stream_id": "s1"
}
```

**`reasoning_delta`** — 当前助手轮次的增量模型推理/思考块。镜像 `delta` 但针对答案上方的推理气泡而不是答案主体：

```json
{
  "event": "reasoning_delta",
  "chat_id": "uuid-v4",
  "text": "Let me decompose ",
  "stream_id": "r1"
}
```

**`reasoning_end`** — 活动推理流的关闭标记。WebUI 使用此标记锁定就地气泡并从闪烁标题切换到静态折叠状态：

```json
{
  "event": "reasoning_end",
  "chat_id": "uuid-v4",
  "stream_id": "r1"
}
```

仅当渠道的 `showReasoning` 为 `true`（默认）且模型返回推理内容（DeepSeek-R1 / Kimi / MiMo / OpenAI 推理模型、Anthropic 扩展思考或内联 `<think>` / `<thought>` 标签）时，推理帧才会流动。没有推理的模型不会产生 `reasoning_delta` 帧。

**`runtime_model_updated`** — 当网关运行时模型更改时广播，例如在 `/model <preset>` 之后：

```json
{
  "event": "runtime_model_updated",
  "model_name": "openai/gpt-4.1-mini",
  "model_preset": "fast"
}
```

当没有活动的命名预设时，`model_preset` 被省略。WebUI 客户端使用此事件来保持跨斜杠命令、配置重载和设置更改显示的模型徽章同步。

**`attached`** — `new_chat` / `attach` 入站信封的确认（参见 [多聊天多路复用](#multi-chat-multiplexing)）：

```json
{"event": "attached", "chat_id": "uuid-v4"}
```

**`error`** — 格式错误的入站信封的软错误。连接保持打开：

```json
{"event": "error", "detail": "invalid chat_id"}
```

### Client → Server

**Legacy (default chat):** send a plain string, or a JSON object with a recognized text field:

```json
"Hello onebot!"
```

```json
{"content": "Hello onebot!"}
```

可识别的字段：`content`、`text`、`message`（按此顺序检查）。无效的 JSON 被视为纯文本。这些帧路由到连接的默认 `chat_id`（在 `ready` 中宣布的那个）。

**类型化信封（多聊天）：** 任何带有字符串 `type` 字段的 JSON 对象都是类型化信封：

| `type` | Fields | Effect |
|--------|--------|--------|
| `new_chat` | — | 服务器生成新的 `chat_id`，订阅此连接，回复 `attached`。 |
| `attach` | `chat_id` | 订阅现有的 `chat_id`（例如页面重载后）。回复 `attached`。 |
| `message` | `chat_id`、`content` | 在 `chat_id` 上发送 `content`。首次使用自动附加；不需要显式 `attach`。 |

完整流程参见 [多聊天多路复用](#multi-chat-multiplexing)。

## 配置参考

所有字段都放在 `config.json` 的 `channels.websocket` 下。

### 连接

| 字段 | 类型 | 默认值 | 描述 |
|-------|------|---------|-------------|
| `enabled` | bool | `false` | 启用 WebSocket 服务器。 |
| `host` | string | `"127.0.0.1"` | 绑定地址。使用 `"0.0.0.0"` 接受外部连接。 |
| `port` | int | `8765` | 监听端口。 |
| `path` | string | `"/"` | WebSocket 升级路径。尾部斜杠被规范化（保留根 `/`）。 |
| `maxMessageBytes` | int | `37748736` | 最大入站消息大小（字节）（1 KB – 40 MB）。默认值（36 MB）可容纳最多 4 个 base64 编码的图像附件，每个 8 MB；如果渠道仅传输文本，请降低此值。 |

### Authentication

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `token` | string | `""` | 静态共享密钥。设置后，客户端必须提供与此密钥匹配的 `?token=<value>`（安全定时比较）。颁发的令牌也被接受作为后备。 |
| `websocketRequiresToken` | bool | `true` | 当为 `true` 且未配置静态 `token` 时，客户端仍必须出示有效的颁发令牌。设置为 `false` 以允许未经认证的连接（仅对本地/受信任网络安全）。 |
| `tokenIssuePath` | string | `""` | 颁发短期令牌的 HTTP 路径。必须与 `path` 不同。参见 [令牌颁发](#token-issuance)。 |
| `tokenIssueSecret` | string | `""` | 通过颁发端点获取令牌所需的密钥。如果为空，任何客户端都可以获取令牌（记录为警告）。 |
| `tokenTtlS` | int | `300` | 颁发令牌的生存时间（秒）（30 – 86,400）。 |

### Access Control

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `allowFrom` | list of string | `["*"]` | 允许的 `client_id` 值。`"*"` 允许所有；`[]` 拒绝所有。 |

### 流式传输

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `streaming` | bool | `true` | 启用流式模式。智能体发送 `delta` + `stream_end` 帧而不是单个 `message`。 |

### Keep-alive

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `pingIntervalS` | float | `20.0` | WebSocket ping 间隔（秒）（5 – 300）。 |
| `pingTimeoutS` | float | `20.0` | 等待 pong 后关闭连接的时间（5 – 300）。 |

### TLS/SSL

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `sslCertfile` | string | `""` | TLS 证书文件路径（PEM）。必须同时设置 `sslCertfile` 和 `sslKeyfile` 才能启用 WSS。 |
| `sslKeyfile` | string | `""` | TLS 私钥文件路径（PEM）。强制最低 TLS 版本为 TLSv1.2。 |

## Token Issuance

对于 `websocketRequiresToken: true` 的生产部署，使用短期令牌而不是在客户端中嵌入静态密钥。

### 工作原理

1. 客户端发送 `GET {tokenIssuePath}` 并携带 `Authorization: Bearer {tokenIssueSecret}`（或 `X-Onebot-Auth` 头）。
2. 服务器响应一次性令牌：

```json
{"token": "nbwt_aBcDeFg...", "expires_in": 300}
```

3. 客户端使用 `?token=nbwt_aBcDeFg...&client_id=...` 打开 WebSocket。
4. 令牌被消耗（单次使用）且不能重复使用。

### 示例设置

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "port": 8765,
      "path": "/ws",
      "tokenIssuePath": "/auth/token",
      "tokenIssueSecret": "your-secret-here",
      "tokenTtlS": 300,
      "websocketRequiresToken": true,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

Client flow:

```bash
# 1. Obtain a token
curl -H "Authorization: Bearer your-secret-here" http://127.0.0.1:8765/auth/token

# 2. Connect using the token
websocat "ws://127.0.0.1:8765/ws?client_id=alice&token=nbwt_aBcDeFg..."
```

### 限制

- 颁发的令牌是单次使用的 —— 每个令牌只能完成一次握手。
- 未完成的令牌上限为 10,000。超出此限制的请求返回 HTTP 429。
- 过期令牌在每次颁发或验证请求时惰性清除。

## 多聊天多路复用

单个 WebSocket 可以承载多个并发聊天。服务器将 `chat_id -> {connections}` 跟踪为扇出集，因此相同的聊天也可以跨多个连接镜像（例如两个浏览器标签页）。

### Typical flow (web UI with a sidebar)

```text
client                                server
  | --- connect -------------------->  |
  | <-- {"event":"ready",              |
  |      "chat_id":"d3..."}   (default)|
  |                                     |
  | --- {"type":"new_chat"} --------->  |
  | <-- {"event":"attached",            |
  |      "chat_id":"a1..."}             |
  |                                     |
  | --- {"type":"message",              |
  |      "chat_id":"a1...",             |
  |      "content":"hi"} ------------>  |
  | <-- {"event":"delta", ...}          |
  | <-- {"event":"stream_end", ...}     |
  |                                     |
  | --- {"type":"attach",               |  # 页面重载后
  |      "chat_id":"a1..."} --------->  |
  | <-- {"event":"attached", ...}       |
```

### Rules

- 每个出站事件都携带 `chat_id`。客户端必须按该字段分发。
- `chat_id` 格式：`^[A-Za-z0-9_:-]{1,64}$`。不匹配的返回值返回 `error`。
- `message` 在首次使用时自动附加 —— 对于服务器在同一连接上生成的聊天（`new_chat`），不需要单独的 `attach`。
- 错误（无效信封、未知 `type`、错误的 `chat_id`）是软错误：服务器回复 `{"event":"error","detail":"..."}` 并保持连接打开。

### 向后兼容

仅发送纯文本或 `{"content": ...}` 的传统客户端保持工作不变：这些帧路由到连接的默认 `chat_id`（来自 `ready` 的那个）。不需要配置标志。

### 安全边界

`chat_id` 是一个*能力*：任何持有有效 WebSocket 认证凭证和 chat_id 的人都可以附加到该对话并查看其输出。这对于 onebot 的本地单用户模型是安全的。多租户部署应该按用户命名空间 chat_id（或引入每租户认证门）—— onebot 今天不这样做。

## 安全说明

- **安全定时比较**：静态令牌验证使用 `hmac.compare_digest` 以防止定时攻击。
- **纵深防御**：`allowFrom` 在 HTTP 握手级别和消息级别都进行检查。
- **chat_id 作为能力**：参见 [多聊天多路复用](#multi-chat-multiplexing)。WebSocket 握手上的认证是单一防线；通过它的调用者可以附加到他们知道的所有 chat_id。
- **TLS 强制**：启用 SSL 时，TLSv1.2 是最低允许的版本。
- **默认安全**：`websocketRequiresToken` 默认为 `true`。仅在受信任网络上显式设置为 `false`。

## 媒体文件

出站 `message` 事件可能包含 `media` 字段，其中包含本地文件系统路径。远程客户端无法直接访问这些文件 —— 它们需要：

- 共享文件系统挂载，或
- 提供 onebot 媒体目录服务的 HTTP 文件服务器

## 常见模式

### 受信任的本地网络（无认证）

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "host": "0.0.0.0",
      "port": 8765,
      "websocketRequiresToken": false,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

### Static token (simple auth)

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "token": "my-shared-secret",
      "allowFrom": ["alice", "bob"]
    }
  }
}
```

Clients connect with `?token=my-shared-secret&client_id=alice`.

### Public endpoint with issued tokens

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "host": "0.0.0.0",
      "port": 8765,
      "path": "/ws",
      "tokenIssuePath": "/auth/token",
      "tokenIssueSecret": "production-secret",
      "websocketRequiresToken": true,
      "sslCertfile": "/etc/ssl/certs/server.pem",
      "sslKeyfile": "/etc/ssl/private/server-key.pem",
      "allowFrom": ["*"]
    }
  }
}
```

### 自定义路径

```json
{
  "channels": {
    "websocket": {
      "enabled": true,
      "path": "/chat/ws",
      "allowFrom": ["*"]
    }
  }
}
```

客户端连接到 `ws://127.0.0.1:8765/chat/ws?client_id=...`。尾部斜杠被规范化，因此 `/chat/ws/` 效果相同。
