# Python SDK

将 onebot 用作库 — 无需 CLI，无需网关，只需 Python。

## Quick Start

```python
import asyncio

from onebot import Onebot


async def main() -> None:
    bot = Onebot.from_config()
    result = await bot.run("What time is it in Tokyo?")
    print(result.content)


asyncio.run(main())
```

`Onebot.from_config()` 重用您正常的 `~/.onebot/config.json`，因此 SDK 遵循与 CLI 相同的提供商、模型、工具和工作空间默认值，除非您覆盖它们。

## Common Patterns

### 使用特定配置或工作空间

```python
from onebot import Onebot

bot = Onebot.from_config(
    config_path="~/.onebot/config.json",
    workspace="/my/project",
)
```

### 使用 `session_key` 隔离对话

不同的会话密钥保持独立的对话历史：

```python
await bot.run("hi", session_key="user-alice")
await bot.run("hi", session_key="task-42")
```

### 附加钩子进行可观测性

钩子让您可以检查工具调用、流式传输和迭代状态，而无需修改 onebot 内部：

```python
from onebot.agent import AgentHook, AgentHookContext


class AuditHook(AgentHook):
    async def before_execute_tools(self, context: AgentHookContext) -> None:
        for tc in context.tool_calls:
            print(f"[tool] {tc.name}")


result = await bot.run("Review this change", hooks=[AuditHook()])
```

## API 参考

### `Onebot.from_config(config_path=None, *, workspace=None)`

从配置文件创建 `Onebot` 实例。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `config_path` | `str \| Path \| None` | `None` | `config.json` 的路径。默认为 `~/.onebot/config.json`。 |
| `workspace` | `str \| Path \| None` | `None` | 覆盖配置中的工作空间目录。 |

如果显式配置路径不存在，会引发 `FileNotFoundError`。

### `await bot.run(message, *, session_key="sdk:default", hooks=None)`

运行代理一次并返回 `RunResult`。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `message` | `str` | *(required)* | The user message to process. |
| `session_key` | `str` | `"sdk:default"` | Session identifier for conversation isolation. Different keys get independent history. |
| `hooks` | `list[AgentHook] \| None` | `None` | Lifecycle hooks for this run only. |

### `RunResult`

| Field | Type | Description |
|-------|------|-------------|
| `content` | `str` | 代理的最终文本响应。 |
| `tools_used` | `list[str]` | 保留用于更丰富的 SDK 内省；在当前版本中可能为空。 |
| `messages` | `list[dict]` | 保留用于更丰富的 SDK 内省；在当前版本中可能为空。 |

## Hooks

钩子让您可以观察或自定义代理循环。继承 `AgentHook` 并覆盖您需要的方法。

### Hook lifecycle

| Method | When |
|--------|------|
| `wants_streaming()` | Return `True` if you want token-by-token `on_stream()` callbacks |
| `before_iteration(context)` | Before each LLM call |
| `on_stream(context, delta)` | On each streamed token when streaming is enabled |
| `on_stream_end(context, *, resuming)` | When streaming finishes |
| `before_execute_tools(context)` | Before tool execution |
| `after_iteration(context)` | After each iteration |
| `finalize_content(context, content)` | Transform final output text |

`AgentHookContext` 上的有用字段包括：

- `iteration`
- `messages`
- `response`
- `usage`
- `tool_calls`
- `tool_results`
- `tool_events`
- `final_content`
- `stop_reason`
- `error`

### 示例：审计工具调用

```python
from onebot.agent import AgentHook, AgentHookContext


class AuditHook(AgentHook):
    def __init__(self) -> None:
        super().__init__()
        self.calls: list[str] = []

    async def before_execute_tools(self, context: AgentHookContext) -> None:
        for tc in context.tool_calls:
            self.calls.append(tc.name)
            print(f"[audit] {tc.name}({tc.arguments})")
```

```python
hook = AuditHook()
result = await bot.run("List files in /tmp", hooks=[hook])
print(result.content)
print(f"Tools observed: {hook.calls}")
```

### Example: receive streaming tokens

```python
from onebot.agent import AgentHook, AgentHookContext


class StreamingHook(AgentHook):
    def wants_streaming(self) -> bool:
        return True

    async def on_stream(self, context: AgentHookContext, delta: str) -> None:
        print(delta, end="", flush=True)

    async def on_stream_end(self, context: AgentHookContext, *, resuming: bool) -> None:
        print()
```

### Compose multiple hooks

当您想要组合行为时传递多个钩子：

```python
result = await bot.run("hi", hooks=[AuditHook(), MetricsHook()])
```

异步钩子方法是扇出并带有错误隔离的。`finalize_content` 是一个管道：每个钩子接收前一个钩子的输出。

### 示例：后处理最终内容

```python
from onebot.agent import AgentHook


class Censor(AgentHook):
    def finalize_content(self, context, content):
        return content.replace("secret", "***") if content else content
```

## Full Example

```python
import asyncio
import time

from onebot import Onebot
from onebot.agent import AgentHook, AgentHookContext


class TimingHook(AgentHook):
    def __init__(self) -> None:
        super().__init__()
        self._started_at = 0.0

    async def before_iteration(self, context: AgentHookContext) -> None:
        self._started_at = time.perf_counter()

    async def after_iteration(self, context: AgentHookContext) -> None:
        elapsed_ms = (time.perf_counter() - self._started_at) * 1000
        print(f"[timing] iteration {context.iteration} took {elapsed_ms:.1f}ms")


async def main() -> None:
    bot = Onebot.from_config(workspace="/my/project")
    result = await bot.run(
        "Explain the main function",
        session_key="sdk:demo",
        hooks=[TimingHook()],
    )
    print(result.content)


asyncio.run(main())
```
