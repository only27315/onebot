# 常见陷阱

## 不要使用 `ruff format`

`CONTRIBUTING.md` 提到了 `ruff format`，但**不要运行它**——它会破坏 git blame 历史。应该只使用 `ruff check`。

## 配置 `${VAR}` 引用

`config/loader.py` 在加载时解析 `config.json` 中的 `${VAR}` 模式。这**不是**类似 shell 的默认值语法。如果环境变量缺失，`load_config` 会抛出 `ValueError`，代理会回退到默认配置。

有效用法示例：
```json
{ "providers": { "openrouter": { "apiKey": "${OPENROUTER_KEY}" } } }
```

## Windows 兼容性

onebot 明确支持 Windows。需要记住的主要差异：
- `ExecTool` 在 Windows 上使用 `cmd /c` 而不是 `sh -c`（`shell.py`）。
- `cli/commands.py` 在启动时强制 `sys.stdout`/`stderr` 为 UTF-8，以处理表情符号和多语言输入。
- MCP stdio 服务器命令针对 Windows 路径分隔符进行了规范化（`mcp.py`）。
- 始终使用 `pathlib.Path` 进行路径操作；不要假设 `/` 分隔符。

## 提示词模板

代理系统提示词和场景特定指令作为 Jinja2 markdown 文件（`identity.md`、`platform_policy.md`、`HEARTBEAT.md`、`SOUL.md` 等）存放在 `onebot/templates/` 中。更改这些文件与更改 Python 代码一样直接改变代理行为。它们由 `utils/prompt_templates.py` 加载。

工具描述、技能和重放的会话历史也会影响模型行为。将对这些表面的更改视为运行时代码：保持范围狭窄，尽可能添加聚焦的回归测试，并避免教模型重复内部标记、本地路径或工具调用文本。

## 上下文污染持续存在

写入内存、会话历史或提示词输入的任何内容都可能被重放到未来的 LLM 调用中。时间戳、本地媒体路径、工具调用回显和原始回退转储等元数据必须在成为模型模仿的示例之前进行限制和清理。

## Heartbeat 虚拟工具调用

心跳服务（`heartbeat/service.py`）不解析自由文本 LLM 输出。相反，它将一个虚拟的 `heartbeat` 工具（带有 `action: skip | run`）注入到对话中。阶段 1 是结构化决策；阶段 2 仅在 `run` 时执行。添加新的定期后台检查时，请遵循此虚拟工具调用模式，而不是字符串匹配。

## 技能作为扩展点

内置技能存放在 `onebot/skills/` 中（markdown + YAML frontmatter 格式）。属于"诀窍"而非代码的代理功能应该作为技能添加，而不是硬编码到代理循环中。外部技能可以发布到 ClawHub 并从那里安装。

## 原子会话写入

`agent/memory.py` 以原子方式写入 `history.jsonl`（临时文件 + fsync + 重命名 + 目录 fsync）。这保证了崩溃时的持久性。不要用普通的 `open(..., "w")` 写入替换它。
