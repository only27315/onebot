# In-Chat Commands

这些命令在聊天渠道和交互式代理会话中工作：

| Command | Description |
|---------|-------------|
| `/new` | 停止当前任务并开始新对话 |
| `/stop` | 停止当前任务 |
| `/restart` | 重启机器人 |
| `/status` | 显示机器人状态 |
| `/model` | 显示当前模型和可用的模型预设 |
| `/model <preset>` | 为后续对话切换运行时模型预设 |
| `/dream` | 立即运行 Dream 记忆整合 |
| `/dream-log` | 显示最新的 Dream 记忆变更 |
| `/dream-log <sha>` | 显示特定的 Dream 记忆变更 |
| `/dream-restore` | 列出最近的 Dream 记忆版本 |
| `/dream-restore <sha>` | 将记忆恢复到特定变更之前的状态 |
| `/pairing` | 列出待处理的配对请求 |
| `/pairing approve <code>` | 批准配对码 |
| `/pairing deny <code>` | 拒绝待处理的配对请求 |
| `/pairing revoke <user_id>` | 在当前渠道撤销先前批准的用户 |
| `/pairing revoke <channel> <user_id>` | 在特定渠道撤销先前批准的用户 |
| `/help` | 显示可用的聊天内命令 |

## 配对

当有人向机器人发送私信但不在允许列表中时——无论是新用户还是现有用户在新渠道上——onebot 会自动回复一个**配对码**（如 `ABCD-EFGH`），该代码在 10 分钟后过期。要授予他们访问权限：

```text
/pairing approve ABCD-EFGH
```

要查看谁在等待，请使用 `/pairing`。要稍后移除某人，请使用 `/pairing revoke <user_id>`——你可以在 `/pairing list` 输出中找到用户 ID。

有关完整设置指南，请参阅[配置：配对](./configuration.md#pairing)。

## 模型预设

使用 `/model` 检查当前运行时模型：

```text
/model
```

响应显示当前模型、当前预设和可用的预设名称。`default` 始终可用，表示来自 `agents.defaults.*` 的模型设置。

要为后续对话切换预设：

```text
/model fast
/model deep
/model default
```

预设名称来自顶级 `modelPresets` 配置。切换仅在运行时生效：它不会重写 `config.json`，进行中的对话将继续使用它开始时的模型。有关设置详情，请参阅[配置：模型预设](./configuration.md#model-presets)。

## 定期任务

网关每 30 分钟唤醒一次，并检查你的工作空间中的 `HEARTBEAT.md`（`~/.onebot/workspace/HEARTBEAT.md`）。如果文件中有任务，代理会执行它们并将结果发送到你最近活跃的聊天渠道。

**设置：** 编辑 `~/.onebot/workspace/HEARTBEAT.md`（由 `onebot onboard` 自动创建）：

```markdown
## 周期任务

- [ ] 检查天气预报并发送摘要
- [ ] 扫描收件箱查找紧急邮件
```

代理也可以自行管理此文件——要求它"添加定期任务"，它将为你更新 `HEARTBEAT.md`。

> **注意：** 网关必须正在运行（`onebot gateway`），并且你必须至少与机器人聊天过一次，以便它知道要将结果发送到哪个渠道。
