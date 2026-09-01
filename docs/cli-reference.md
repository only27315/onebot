# CLI Reference

| Command | Description |
|---------|-------------|
| `onebot onboard` | 在 `~/.onebot/` 初始化配置和工作空间 |
| `onebot onboard --wizard` | 启动交互式引导向导 |
| `onebot onboard -c <config> -w <workspace>` | 初始化或刷新特定实例配置和工作空间 |
| `onebot agent -m "..."` | 与代理聊天 |
| `onebot agent -w <workspace>` | 在特定工作空间中聊天 |
| `onebot agent -w <workspace> -c <config>` | 在特定工作空间/配置中聊天 |
| `onebot agent` | 交互式聊天模式 |
| `onebot agent --no-markdown` | 显示纯文本回复 |
| `onebot agent --logs` | 聊天期间显示运行时日志 |
| `onebot serve` | 启动 OpenAI 兼容 API |
| `onebot gateway` | 启动网关 |
| `onebot status` | 显示状态 |
| `onebot provider login openai-codex` | 提供商 OAuth 登录 |
| `onebot channels login <channel>` | 交互式验证渠道 |
| `onebot channels status` | 显示渠道状态 |

交互模式退出：`exit`、`quit`、`/exit`、`/quit`、`:q` 或 `Ctrl+D`。
