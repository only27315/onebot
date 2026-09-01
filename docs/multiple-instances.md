# Multiple Instances

使用单独的配置和运行时数据同时运行多个 onebot 实例。使用 `--config` 作为主入口点。当您想要初始化或更新特定实例的保存工作空间时，可以在 `onboard` 期间选择性地传递 `--workspace`。

## 快速开始

如果您希望每个实例从一开始就拥有自己的专用工作空间，请在引导期间同时传递 `--config` 和 `--workspace`。

**初始化实例：**

```bash
# 创建单独的实例配置和工作空间
onebot onboard --config ~/.onebot-feishu/config.json --workspace ~/.onebot-feishu/workspace
onebot onboard --config ~/.onebot-weixin/config.json --workspace ~/.onebot-weixin/workspace
onebot onboard --config ~/.onebot-dingtalk/config.json --workspace ~/.onebot-dingtalk/workspace
```

**配置每个实例：**

编辑 `~/.onebot-feishu/config.json`、`~/.onebot-weixin/config.json` 等文件，使用不同的渠道设置。您在 `onboard` 期间传递的工作空间会保存到每个配置中，作为该实例的默认工作空间。

**运行实例：**

```bash
# 实例 A - 飞书机器人
onebot gateway --config ~/.onebot-feishu/config.json

# 实例 B - 微信机器人
onebot gateway --config ~/.onebot-weixin/config.json

# 实例 C - 钉钉机器人，使用自定义端口
onebot gateway --config ~/.onebot-dingtalk/config.json --port 18792
```

## 路径解析

使用 `--config` 时，onebot 从配置文件位置派生其运行时数据目录。工作空间仍然来自 `agents.defaults.workspace`，除非您使用 `--workspace` 覆盖它。

要在本地针对这些实例之一打开 CLI 会话：

```bash
onebot agent -c ~/.onebot-feishu/config.json -m "来自飞书实例的问候"
onebot agent -c ~/.onebot-weixin/config.json -m "来自微信实例的问候"

# 可选的一次性工作空间覆盖
onebot agent -c ~/.onebot-feishu/config.json -w /tmp/onebot-feishu-test
```

> `onebot agent` 使用选定的工作空间/配置启动本地 CLI 代理。它不会附加到或代理通过已运行的 `onebot gateway` 进程。

| Component | Resolved From | Example |
|-----------|---------------|---------|
| **Config** | `--config` path | `~/.onebot-A/config.json` |
| **Workspace** | `--workspace` or config | `~/.onebot-A/workspace/` |
| **Cron Jobs** | config directory | `~/.onebot-A/cron/` |
| **Media / runtime state** | config directory | `~/.onebot-A/media/` |

## 工作原理

- `--config` 选择要加载的配置文件
- 默认情况下，工作空间来自该配置中的 `agents.defaults.workspace`
- 如果您传递 `--workspace`，它会覆盖配置文件中的工作空间

## 最小设置

1. 将您的基础配置复制到新的实例目录中。
2. 为该实例设置不同的 `agents.defaults.workspace`。
3. 使用 `--config` 启动实例。

配置示例：

```json
{
  "agents": {
    "defaults": {
      "workspace": "~/.onebot-feishu/workspace",
      "model": "anthropic/claude-sonnet-4-6"
    }
  },
  "channels": {
    "feishu": {
      "enabled": true,
      "appId": "YOUR_FEISHU_APP_ID",
      "appSecret": "YOUR_FEISHU_APP_SECRET"
    }
  },
  "gateway": {
    "host": "127.0.0.1",
    "port": 18790
  }
}
```

启动单独的实例：

```bash
onebot gateway --config ~/.onebot-telegram/config.json
onebot gateway --config ~/.onebot-discord/config.json
```

每个网关实例还在 `gateway.host:gateway.port` 上暴露一个轻量级 HTTP 健康端点。默认情况下，网关绑定到 `127.0.0.1`，因此端点保持本地访问，除非您明确将 `gateway.host` 设置为公共或面向局域网的地址。

- `GET /health` 返回 `{"status":"ok"}`
- 其他路径返回 `404`

Override workspace for one-off runs when needed:

```bash
onebot gateway --config ~/.onebot-telegram/config.json --workspace /tmp/onebot-telegram-test
```

## Common Use Cases

- Run separate bots for Telegram, Discord, Feishu, and other platforms
- Keep testing and production instances isolated
- Use different models or providers for different teams
- Serve multiple tenants with separate configs and runtime data

## Notes

- Each instance must use a different port if they run at the same time
- Use a different workspace per instance if you want isolated memory, sessions, and skills
- `--workspace` overrides the workspace defined in the config file
- Cron jobs and runtime media/state are derived from the config directory
