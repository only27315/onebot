# My Tools

让代理感知并调整自己的运行时状态 — 就像问同事"你忙吗？能切换到更大的显示器吗？"

## 为什么需要它

普通工具让代理能够操作外部世界（读写文件、搜索代码）。但代理对自己一无所知 — 它不知道自己运行在哪个模型上，还剩多少次迭代，或者消耗了多少令牌。

My 工具填补了这个空白。有了它，代理可以：

- **知道自己是谁**：我使用的是什么模型？我的工作空间在哪里？还剩多少次迭代？
- **即时适应**：复杂任务？扩大上下文窗口。简单聊天？切换到更快的模型。
- **跨对话记住**：在便签本中存储笔记，这些笔记会持续到下一个对话回合。

## 配置

默认启用（只读模式）。代理可以检查其状态但不能设置它。

```yaml
tools:
  my:
    enable: true       # 默认: true
    allow_set: false   # 默认: false (只读)
```

要允许代理设置其配置（例如切换模型、调整参数），设置 `tools.my.allow_set: true`。

旧版 `tools.myEnabled` / `tools.mySet` 键在加载时自动迁移，并在下次 `onebot onboard` 刷新配置时就地重写。

所有修改仅保存在内存中 —— 重启后恢复默认值。

---

## check — 检查"我的"当前状态

不带参数时，返回关键配置概览：

```text
my(action="check")
# → max_iterations: 40
#   context_window_tokens: 65536
#   model: 'anthropic/claude-sonnet-4-20250514'
#   workspace: PosixPath('/tmp/workspace')
#   provider_retry_mode: 'standard'
#   max_tool_result_chars: 16000
#   _current_iteration: 3
#   _last_usage: {'prompt_tokens': 45000, 'completion_tokens': 8000}
#   注意：prompt_tokens 是所有回合的累积值，不是当前上下文窗口占用量。
```

带键参数时，深入特定配置：

```text
my(action="check", key="_last_usage.prompt_tokens")
# → 到目前为止我使用了多少提示令牌

my(action="check", key="model")
# → 我当前运行的是什么模型

my(action="check", key="web_config.enable")
# → 是否启用了网页搜索
```

### 可以做什么

| 场景 | 如何做 |
|----------|-----|
| "你使用的是什么模型？" | `check("model")` |
| "你还能进行多少次工具调用？" | `check("max_iterations")` 减去 `check("_current_iteration")` |
| "这次对话使用了多少令牌？" | `check("_last_usage")` — 所有回合的累积值 |
| "你的工作目录在哪里？" | `check("workspace")` |
| "显示我的完整配置" | `check()` |
| "有任何子代理在运行吗？" | `check("subagents")` — 显示阶段、迭代、已用时间、工具事件 |

---

## set — 运行时调整

更改立即生效，无需重启。

```text
my(action="set", key="max_iterations", value=80)
# → 将迭代限制从 40 增加到 80

my(action="set", key="model", value="fast-model")
# → 切换到更快的模型

my(action="set", key="context_window_tokens", value=131072)
# → 为长文档扩大上下文窗口
```

您也可以在便签本中存储自定义状态：

```text
my(action="set", key="current_project", value="onebot")
my(action="set", key="user_style_preference", value="concise")
my(action="set", key="task_complexity", value="high")
# → 这些值会持续到下一个对话回合
```

### 受保护参数

这些参数有类型和范围验证 —— 无效值将被拒绝：

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `max_iterations` | int | 1–100 | 每次对话轮次的最大工具调用次数 |
| `context_window_tokens` | int | 4,096–1,000,000 | 上下文窗口大小 |
| `model` | str | 非空 | 要使用的 LLM 模型 |

其他参数（例如 `workspace`、`provider_retry_mode`、`max_tool_result_chars`）可以自由设置，只要值是 JSON 安全的。

---

## 实际场景

### "这个任务很复杂，我需要更多空间"

```text
Agent: This codebase is large, let me expand my context window to handle it.
→ my(action="set", key="context_window_tokens", value=131072)
```

### "简单问题，不要浪费计算资源"

```text
Agent: This is a straightforward question, let me switch to a faster model.
→ my(action="set", key="model", value="fast-model")
```

### "跨轮次记住用户偏好"

```text
第 1 轮：my(action="set", key="user_prefers_concise", value=True)
第 2 轮：my(action="check", key="user_prefers_concise")
# → True（仍然记得用户喜欢简洁的回复）
```

### "自我诊断"

```text
User: "Why aren't you searching the web?"
Agent: Let me check my web config.
→ my(action="check", key="web_config.enable")
# → False
Agent: Web search is disabled — please set web.enable: true in your config.
```

### "Token budget management"

```text
Agent: Let me check how much budget I have left.
→ my(action="check", key="_last_usage")
# → {"prompt_tokens": 45000, "completion_tokens": 8000}
Agent: I've used ~53k tokens total so far. I'll keep my remaining replies concise.
```

### "子代理监控"

```text
Agent: Let me check on the background tasks.
→ my(action="check", key="subagents")
# → 2 subagent(s):
#   [task-1] 'Code review'
#     phase: running, iteration: 5, elapsed: 12.3s
#     tools: read(✓), grep(✓)
#     usage: {'prompt_tokens': 8000, 'completion_tokens': 1200}
#   [task-2] 'Write tests'
#     phase: pending, iteration: 0, elapsed: 0.2s
#     tools: none
Agent: The code review is progressing well. The test task hasn't started yet.
```

---

## 安全机制

核心设计原则：**所有修改仅保存在内存中。重启恢复默认值。** 代理不会造成持久性损害。

### Off-limits (BLOCKED)

无法检查或修改 —— 完全隐藏：

| Category | Attributes | Reason |
|----------|-----------|--------|
| Core infrastructure | `bus`, `provider`, `_running` | Changes would crash the system |
| Tool registry | `tools` | Must not remove its own tools |
| Subsystems | `runner`, `sessions`, `consolidator`, etc. | Affects other users/sessions |
| Sensitive data | `_mcp_servers`, `_pending_queues`, etc. | Contains credentials and message routing |
| Security boundaries | `restrict_to_workspace`, `channels_config` | Bypassing would violate isolation |
| Python internals | `__class__`, `__dict__`, etc. | Prevents sandbox escape |

### Read-only (check only)

Can be checked but not set:

| Category | Attributes | Reason |
|----------|-----------|--------|
| Subagent manager | `subagents` | Observable, but replacing breaks the system |
| Execution config | `exec_config` | Can check sandbox/enable status, cannot change it |
| Web config | `web_config` | Can check enable status, cannot change it |
| Iteration counter | `_current_iteration` | Updated by runner only |

### 敏感字段保护

匹配敏感名称（`api_key`、`password`、`secret`、`token` 等）的子字段无论从哪个父路径都无法检查和设置。这防止通过点路径遍历泄漏凭证（例如 `web_config.search.api_key`）。
