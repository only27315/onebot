# Onebot AI 技术架构文档

## 1. 项目概述

Onebot 是一个轻量级的个人 AI 助手框架，基于 OpenClaw、Claude Code 和 Codex 的设计理念构建。它提供了完整的 AI 代理能力，支持多通道接入、工具调用、记忆系统和会话管理。

**项目定位**：
- 轻量级：无需复杂部署，易于安装和使用
- 研究友好：代码结构清晰，便于扩展和实验
- 实用主义：专注于实际功能实现
- 可定制：支持多种 LLM 提供商和自定义工具

---

## 2. 架构设计

### 2.1 分层结构

Onebot 采用模块化分层架构，各层职责清晰：

```
┌─────────────────────────────────────────────────────────────┐
│                      接入层 (Channels)                      │
│  DingTalk / Feishu / QQ / WeChat / WebSocket / CLI / API    │
├─────────────────────────────────────────────────────────────┤
│                      消息总线 (Bus)                         │
│              InboundMessage / OutboundMessage               │
├─────────────────────────────────────────────────────────────┤
│                      核心引擎层 (Agent)                      │
│  AgentLoop / AgentRunner / ContextBuilder / ToolRegistry    │
├─────────────────────────────────────────────────────────────┤
│                      服务层 (Services)                      │
│    SessionManager / MemoryStore / Consolidator / Dream      │
├─────────────────────────────────────────────────────────────┤
│                      提供商层 (Providers)                    │
│  Anthropic / OpenAI / Azure / Bedrock / Ollama / ...       │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 模块划分

| 模块 | 职责 | 核心文件 |
|------|------|----------|
| **agent** | 核心代理逻辑 | loop.py, runner.py, context.py, memory.py, subagent.py, autocompact.py |
| **providers** | LLM 提供商抽象 | base.py, factory.py, anthropic_provider.py, ... |
| **channels** | 聊天平台接入 | base.py, dingtalk.py, feishu.py, websocket.py, ... |
| **session** | 会话管理 | manager.py, goal_state.py |
| **bus** | 消息总线 | events.py, queue.py |
| **config** | 配置管理 | schema.py, loader.py, paths.py |
| **tools** | 工具系统 | registry.py, filesystem.py, web.py, shell.py, mcp.py, ... |
| **cron** | 定时任务 | service.py, types.py |
| **heartbeat** | 心跳服务 | service.py |
| **pairing** | 配对存储 | store.py |
| **security** | 网络安全 | network.py |
| **command** | 命令路由 | router.py, builtin.py |
| **api** | API 服务 | server.py |
| **cli** | 命令行 | commands.py, models.py, onboard.py |
| **skills** | 技能系统 | skills.py, 各技能目录 |
| **utils** | 工具函数 | helpers.py, document.py, evaluator.py, ... |
| **web** | Web UI | webui/ 目录 |

### 2.3 技术栈选型

| 分类 | 技术 | 版本 | 用途 |
|------|------|------|------|
| **语言** | Python | 3.11+ | 核心开发语言 |
| **框架** | Pydantic | 2.12+ | 数据验证和配置 |
| **异步** | asyncio | 内置 | 异步执行引擎 |
| **HTTP** | httpx | 0.28+ | HTTP 客户端 |
| **WebSocket** | websockets | 16.0+ | WebSocket 支持 |
| **日志** | loguru | 0.7+ | 日志框架 |
| **CLI** | typer | 0.20+ | 命令行接口 |
| **模板** | Jinja2 | 3.1+ | 模板渲染 |
| **定时任务** | croniter | 6.0+ | Cron 表达式解析 |

---

## 3. 核心功能模块

### 3.1 AgentLoop - 核心处理引擎

**职责**：作为整个系统的核心处理引擎，负责接收消息、构建上下文、调用 LLM、执行工具、发送响应。

**状态机设计**（onebot/agent/loop.py）：

| 状态 | 说明 |
|------|------|
| RESTORE | 恢复会话状态 |
| COMPACT | 压缩历史 |
| COMMAND | 命令分发 |
| BUILD | 构建上下文 |
| RUN | 执行代理循环 |
| SAVE | 保存会话 |
| RESPOND | 发送响应 |
| DONE | 完成 |

**核心组件集成**（onebot/agent/loop.py）：

| 组件 | 类型 | 作用 |
|------|------|------|
| bus | MessageBus | 消息收发 |
| provider | LLMProvider | LLM 调用 |
| context | ContextBuilder | 上下文构建 |
| sessions | SessionManager | 会话管理 |
| tools | ToolRegistry | 工具注册 |
| runner | AgentRunner | 工具执行循环 |
| consolidator | Consolidator | 轻量级记忆压缩 |
| dream | Dream | 重量级记忆处理 |
| subagents | SubagentManager | 子代理管理 |
| auto_compact | AutoCompact | 自动压缩 |

### 3.2 AgentRunner - 工具执行循环

**职责**：执行工具调用的共享循环，处理 LLM 响应和工具执行的完整流程（onebot/agent/runner.py）。

**执行流程**：

1. **上下文治理**：清理孤立工具结果、回填缺失结果、微压缩、应用预算、裁剪历史
2. **模型调用**：构建请求参数，调用 LLM，处理流式响应
3. **工具执行**：解析工具调用，并行或串行执行，处理安全边界
4. **结果处理**：归一化工具结果，处理空响应重试，处理长度恢复

**关键设计点**：

- **注入机制**：支持回合中消息注入，实现多轮对话的流畅交互
- **安全边界**：SSRF 防护、工作空间限制、重复操作节流
- **错误恢复**：空响应重试、长复恢复
- **并发控制**：支持并行工具调用

### 3.3 LLMProvider - LLM 提供商抽象

**职责**：统一的 LLM 提供商接口，封装不同服务商的调用差异（onebot/providers/base.py）。

**重试机制**：

- **标准模式**：有限次重试（1, 2, 4 秒延迟）
- **持久模式**：持续重试直到成功或达到相同错误上限
- **错误分类**：区分可重试错误（429、5xx、超时）和不可重试错误（配额用尽）
- **图像降级**：当错误与图像内容相关时，自动移除图像重试

**支持的提供商**（onebot/config/schema.py）：

| 提供商 | 类型 | 特点 |
|--------|------|------|
| Anthropic | API | Claude 模型，原生 thinking 支持 |
| OpenAI | API | GPT 系列模型 |
| Azure OpenAI | API | 企业级部署 |
| AWS Bedrock | API | 托管服务 |
| Ollama | 本地 | 本地模型运行 |
| LM Studio | 本地 | 本地模型管理 |
| OpenRouter | 网关 | 多模型聚合 |
| DeepSeek | API | DeepSeek 模型 |
| Groq | API | 低延迟推理 |
| 火山引擎 | API | 国内厂商 |
| 百度千帆 | API | 国内厂商 |
| MiniMax | API | 国内厂商 |
| StepFun | API | 阶跃星辰 |
| Xiaomi MIMO | API | 小米 |
| GitHub Copilot | OAuth | 代码助手 |

### 3.4 MemoryStore - 记忆存储

**职责**：纯文件 I/O 层，管理 MEMORY.md、history.jsonl、SOUL.md、USER.md（onebot/agent/memory.py）。

**文件结构**：

```
workspace/
├── MEMORY.md          # 长期记忆（事实知识）
├── SOUL.md            # 身份定义
├── USER.md            # 用户信息
└── memory/
    ├── MEMORY.md      # 动态记忆
    ├── history.jsonl  # 历史记录（追加式）
    ├── .cursor        # 当前游标
    └── .dream_cursor # Dream 处理游标
```

**Git 集成**：

- 自动跟踪关键文件变更
- 支持 blame 操作获取行级修改时间
- 为 Dream 提供年龄标注数据

### 3.5 Consolidator - 轻量级压缩

**职责**：基于 token 预算触发的轻量级记忆压缩，将被驱逐的消息总结后存入 history.jsonl（onebot/agent/memory.py）。

**压缩策略**：

1. 估算当前会话 token 数
2. 判断是否超过预算（默认 context_window 的 50%）
3. 选择合适的合并边界（用户回合边界）
4. 调用 LLM 生成摘要
5. 更新合并游标

**设计考量**：

- **用户回合边界**：只在用户消息边界处分割，保持语义完整性
- **安全缓冲区**：预留 1024 token 应对估算偏差
- **降级机制**：LLM 失败时回退到原始消息转储

### 3.6 Dream - 重量级记忆处理

**职责**：定时触发的重量级记忆处理，分析历史记录并编辑记忆文件（onebot/agent/memory.py）。

**两阶段处理**：

**Phase 1 - 分析阶段**：
- 读取未处理的历史条目（最多 20 条）
- 获取当前 MEMORY.md/SOUL.md/USER.md 内容
- 可选：为 MEMORY.md 添加行级年龄标注
- 调用 LLM 生成分析报告

**Phase 2 - 编辑阶段**：
- 使用 AgentRunner 执行工具
- 可用工具：read_file, edit_file, write_file
- LLM 根据分析结果进行增量编辑

### 3.7 AutoCompact - 自动压缩

**职责**：主动压缩空闲会话以降低 token 成本和延迟（onebot/agent/autocompact.py）。

**触发条件**：
- 会话空闲时间超过配置的 TTL（session_ttl_minutes）
- Token 预算超限

### 3.8 SessionManager - 会话管理

**职责**：管理对话会话，支持多会话隔离和持久化（onebot/session/manager.py）。

**特性**：
- 每个会话存储为 JSONL 文件
- 支持统一会话模式（所有通道共享）
- 会话 TTL 自动清理
- 原子性写入

**会话键格式**：`{channel}:{chat_id}`

### 3.9 ToolRegistry - 工具注册

**职责**：管理可用工具的注册和执行（onebot/agent/tools/registry.py）。

**内置工具**：

| 工具类别 | 工具名称 | 功能 |
|----------|----------|------|
| 文件系统 | read_file, edit_file, write_file, list_dir | 文件操作 |
| 执行 | exec, shell | 系统命令执行 |
| 网络 | web_search, web_fetch | 网络搜索和内容获取 |
| 图像 | image_generation | 图像生成 |
| 代码 | notebook | Jupyter notebook 操作 |
| 定时 | cron | 定时任务执行 |
| 代理 | subagent | 创建子代理 |
| 记忆 | memory | 记忆管理 |
| 搜索 | search, grep | 内容搜索 |
| 消息 | message | 消息发送 |
| 沙箱 | sandbox | 隔离执行环境 |
| MCP | mcp_* | 外部 MCP 工具 |

**MCP 集成**（onebot/agent/tools/mcp.py）：

支持 Model Context Protocol，动态加载外部工具服务器。

### 3.10 SubagentManager - 子代理管理

**职责**：管理后台任务执行的子代理（onebot/agent/subagent.py）。

**特性**：
- 后台异步执行长时间任务
- 独立的工具注册和执行环境
- 状态跟踪和事件回调
- 支持会话隔离

### 3.11 HeartbeatService - 心跳服务

**职责**：周期性唤醒代理检查任务（onebot/heartbeat/service.py）。

**执行流程**：

**Phase 1 - 决策阶段**：
- 读取 HEARTBEAT.md
- 通过 LLM 虚拟工具调用判断是否有活动任务
- 避免自由文本解析

**Phase 2 - 执行阶段**：
- 仅当 Phase 1 返回 run 时触发
- 通过完整代理循环执行任务

### 3.12 PairingStore - 配对存储

**职责**：DM 发送者审批的持久化存储（onebot/pairing/store.py）。

**存储内容**：
- 已批准的发送者列表（按通道）
- 待处理的配对码
- 配对码 TTL 管理

### 3.13 CommandRouter - 命令路由

**职责**：斜杠命令（slash commands）的分发路由（onebot/command/router.py）。

**三层检查机制**：
1. **优先级**：精确匹配命令在分发锁之前处理（如 /stop, /restart）
2. **精确匹配**：在分发锁内处理的精确匹配命令
3. **前缀匹配**：最长前缀优先匹配（如 /team ）

**内置命令**（onebot/command/builtin.py）：
- /stop - 停止当前任务
- /restart - 重启代理
- /model - 切换模型
- /dream - 手动触发 Dream
- /skill - 技能管理

---

## 4. 安全策略与权限控制

### 4.1 SSRF 防护

**实现位置**：onebot/security/network.py

**检测范围**：
- RFC 1918 私有地址（10.x.x.x, 172.16.x.x, 192.168.x.x）
- 环回地址（127.0.0.0/8, ::1）
- 链路本地地址（169.254.0.0/16）
- 链路本地 IPv6（fe80::/10）
- 运营商级 NAT（100.64.0.0/10）

**白名单机制**：
```yaml
tools:
  ssrf_whitelist:
    - "100.64.0.0/10"  # Tailscale
```

### 4.2 工作空间限制

**配置**：onebot/config/schema.py

```yaml
tools:
  restrict_to_workspace: true  # 限制所有工具访问工作空间目录
```

**文件工具限制**：
- 所有文件操作必须在允许目录内
- 禁止路径遍历（../）
- 渐进式警告机制

### 4.3 执行安全

**exec 工具配置**（onebot/agent/tools/shell.py）：

| 配置项 | 说明 |
|--------|------|
| allow_patterns | 允许的命令模式列表 |
| deny_patterns | 禁止的命令模式列表 |
| env_whitelist | 允许传递的环境变量 |
| cwd_restriction | 是否限制工作目录 |

### 4.4 消息通道安全

**配对验证**（onebot/pairing/store.py）：
- 新发送者需要配对码审批
- 配对码具有 TTL（默认 10 分钟）
- 已批准发送者存储在本地 JSON 文件

---

## 5. 数据流转机制

### 5.1 消息格式

**InboundMessage**（onebot/bus/events.py）：

| 字段 | 类型 | 说明 |
|------|------|------|
| channel | str | 来源通道 |
| chat_id | str | 聊天 ID |
| sender_id | str | 发送者 ID |
| content | str | 消息内容 |
| media | list | 附件列表 |
| metadata | dict | 元数据 |
| session_key | str | 会话键 |

**OutboundMessage**（onebot/bus/events.py）：

| 字段 | 类型 | 说明 |
|------|------|------|
| channel | str | 目标通道 |
| chat_id | str | 目标聊天 |
| content | str | 响应内容 |
| metadata | dict | 元数据（含进度、流式标记等） |

### 5.2 会话数据模型

**Session**（onebot/session/manager.py）：

| 字段 | 类型 | 说明 |
|------|------|------|
| key | str | 会话唯一标识 |
| messages | list | 消息列表 |
| metadata | dict | 元数据（摘要、运行时状态等） |
| last_consolidated | int | 已合并的消息索引 |
| updated_at | datetime | 最后更新时间 |

**消息格式**：

```json
{
    "role": "user" | "assistant" | "tool",
    "content": "消息内容",
    "timestamp": "2024-01-01 10:00",
    "tool_calls": [],
    "tool_call_id": "tool_xxx",
    "name": "tool_name"
}
```

### 5.3 配置数据模型

**Config**（onebot/config/schema.py）：

- agents: 代理配置
- channels: 通道配置
- providers: 提供商配置
- api: API 服务配置
- gateway: 网关配置
- tools: 工具配置
- model_presets: 模型预设字典

**模型预设**（onebot/config/schema.py）：

- model: 模型名称
- provider: 提供商
- max_tokens: 最大生成 token
- context_window_tokens: 上下文窗口
- temperature: 温度
- reasoning_effort: 推理强度

---

## 6. 通道架构

### 6.1 BaseChannel - 通道基类

**职责**：聊天平台通道的统一抽象接口（onebot/channels/base.py）。

**核心方法**：
- login(): 登录认证
- start(): 启动监听
- stop(): 停止监听
- send_message(): 发送消息

### 6.2 支持的通道

| 通道 | 文件 | 状态 | 特点 |
|------|------|------|------|
| CLI | 内置 | 稳定 | 命令行交互 |
| WebSocket | channels/websocket.py | 稳定 | 实时双向通信 |
| DingTalk | channels/dingtalk.py | 稳定 | 钉钉集成 |
| Feishu | channels/feishu.py | 稳定 | 飞书集成 |
| QQ | channels/qq.py | 稳定 | QQ 机器人 |
| WeChat | channels/weixin.py | 实验 | 微信集成 |
| WeCom | channels/wecom.py | 稳定 | 企业微信 |
| Email | channels/email.py | 稳定 | 邮件通道 |

### 6.3 通道管理器

**ChannelManager**（onebot/channels/manager.py）：
- 负责所有通道的生命周期管理
- Delta 消息合并
- 统一错误处理

---

## 7. 接口设计规范

### 7.1 OpenAI 兼容 API

**端点**（onebot/api/server.py）：

| 端点 | 方法 | 功能 |
|------|------|------|
| /v1/chat/completions | POST | 聊天补全 |
| /v1/models | GET | 模型列表 |
| /v1/sessions | GET/POST | 会话管理 |

### 7.2 WebSocket 接口

**协议**（onebot/channels/websocket.py）：

**客户端 → 服务端**：
```json
{"type": "message", "content": "Hello", "session_key": "user123"}
```

**服务端 → 客户端**：
```json
{"type": "message", "content": "Hi!", "_stream_delta": true}
```

### 7.3 CLI 接口

**命令**（onebot/cli/commands.py）：

| 命令 | 功能 |
|------|------|
| onebot start | 启动代理 |
| onebot config | 配置管理 |
| onebot model | 切换模型 |
| onebot skill | 技能管理 |
| onebot session | 会话管理 |
| onebot onboard | 初始化引导 |

---

## 8. 技能系统

### 8.1 技能结构

**技能目录**：onebot/skills/

每个技能是一个目录，包含 SKILL.md 描述文件：

```
skills/
├── <skill_name>/
│   └── SKILL.md     # 技能描述
└── scripts/         # 辅助脚本（可选）
```

### 8.2 内置技能

| 技能 | 说明 | 目录 |
|------|------|------|
| cron | 定时任务执行 | skills/cron/ |
| github | GitHub 操作 | skills/github/ |
| image-generation | 图像生成 | skills/image-generation/ |
| long-goal | 长期目标追踪 | skills/long-goal/ |
| memory | 记忆管理 | skills/memory/ |
| summarize | 内容摘要 | skills/summarize/ |
| tmux | Tmux 会话管理 | skills/tmux/ |
| weather | 天气查询 | skills/weather/ |
| skill-creator | 技能创建工具 | skills/skill-creator/ |
| clawhub | 技能市场 | skills/clawhub/ |

### 8.3 技能加载

**SkillsLoader**（onebot/agent/skills.py）：
- 自动扫描 skills 目录
- 解析 SKILL.md 描述
- 注入到上下文供 LLM 调用

---

## 9. 定时任务系统

### 9.1 CronService - 定时服务

**职责**：管理定时任务的调度和执行（onebot/cron/service.py）。

**特性**：
- 支持标准 Cron 表达式
- 支持固定间隔模式
- 多时区支持
- 持久化调度状态

### 9.2 CronSchedule - 调度配置

**配置**（onebot/cron/types.py）：

| 模式 | 说明 |
|------|------|
| cron | 标准 Cron 表达式（如 `0 * * * *`） |
| every | 固定间隔（如 every 2h） |

---

## 10. 模板系统

### 10.1 模板目录

**位置**：onebot/templates/

| 模板 | 用途 |
|------|------|
| SOUL.md | 代理身份定义 |
| USER.md | 用户信息 |
| AGENTS.md | 代理策略 |
| TOOLS.md | 工具策略 |
| HEARTBEAT.md | 心跳决策提示 |
| memory/MEMORY.md | 记忆模板 |

### 10.2 Agent 模板

**目录**：onebot/templates/agent/

| 模板 | 用途 |
|------|------|
| identity.md | 身份定义 |
| platform_policy.md | 平台策略 |
| skills_section.md | 技能章节 |
| consolidator_archive.md | 压缩归档提示 |
| dream_phase1.md | Dream 第一阶段提示 |
| dream_phase2.md | Dream 第二阶段提示 |
| subagent_system.md | 子代理系统提示 |
| evaluator.md | 评估器提示 |

---

## 11. 工具函数模块

### 11.1 核心工具

| 工具 | 文件 | 用途 |
|------|------|------|
| helpers | utils/helpers.py | 通用辅助函数 |
| document | utils/document.py | 文档解析（PDF、Word、Excel、PPT） |
| evaluator | utils/evaluator.py | 表达式评估 |
| gitstore | utils/gitstore.py | Git 操作封装 |
| prompt_templates | utils/prompt_templates.py | 模板渲染 |
| media_decode | utils/media_decode.py | 媒体解码 |

### 11.2 WebUI 工具

| 工具 | 文件 | 用途 |
|------|------|------|
| webui_transcript | utils/webui_transcript.py | 转录处理 |
| webui_titles | utils/webui_titles.py | 标题生成 |
| webui_thread_disk | utils/webui_thread_disk.py | 线程持久化 |

---

## 12. 项目依赖关系

### 12.1 核心依赖

| 依赖 | 用途 |
|------|------|
| typer | CLI 框架 |
| pydantic | 数据验证 |
| pydantic-settings | 配置管理 |
| httpx | HTTP 客户端 |
| websockets | WebSocket 服务端 |
| loguru | 日志 |
| tiktoken | Token 计算 |
| jinja2 | 模板渲染 |
| croniter | Cron 表达式 |

### 12.2 LLM 提供商依赖

| 依赖 | 提供商 |
|------|--------|
| anthropic | Anthropic |
| openai | OpenAI |
| boto3 | AWS Bedrock |

### 12.3 通道依赖

| 依赖 | 通道 |
|------|------|
| dingtalk-stream | DingTalk |
| lark-oapi | Feishu |
| qq-botpy | QQ |
| wecom-aibot-sdk-python | WeCom |
| python-socketio | WebSocket |

### 12.4 工具依赖

| 依赖 | 用途 |
|------|------|
| pyyaml | YAML 解析 |
| pypdf | PDF 处理 |
| python-docx | Word 处理 |
| openpyxl | Excel 处理 |
| python-pptx | PowerPoint 处理 |
| ddgs | DuckDuckGo 搜索 |
| mcp | Model Context Protocol |
| readability-lxml | 网页内容提取 |

---

## 13. 部署与运行

### 13.1 安装方式

```bash
# 基础安装
pip install onebot

# 带可选依赖
pip install "onebot[api,wecom,weixin,matrix,pdf]"

# 开发模式
pip install -e .[dev]
```

### 13.2 配置文件

**默认路径**：~/.onebot/config.json

### 13.3 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| ONEBOT_CONFIG | 配置文件路径 | ~/.onebot/config.json |
| ONEBOT_MAX_CONCURRENT_REQUESTS | 最大并发请求数 | 3 |
| ONEBOT_LLM_TIMEOUT_S | LLM 请求超时 | 300 |
| ANTHROPIC_API_KEY | Anthropic API Key | - |
| OPENAI_API_KEY | OpenAI API Key | - |

---

## 14. 监控与调试

### 14.1 日志系统

使用 loguru 进行日志记录，支持多级别输出。

### 14.2 心跳服务

**配置**（onebot/config/schema.py）：

```yaml
heartbeat:
  enabled: true
  interval_s: 1800      # 30 分钟
  keep_recent_messages: 8
```

### 14.3 运行时检查点

**检查点内容**：

| 阶段 | 内容 |
|------|------|
| awaiting_tools | 等待工具执行 |
| tools_completed | 工具执行完成 |
| final_response | 最终响应 |

---

## 15. 扩展开发

### 15.1 自定义工具

创建 onebot/agent/tools/ 下的新工具类或通过 entry_points 注册。

### 15.2 自定义通道

继承 BaseChannel（onebot/channels/base.py）实现新通道。

### 15.3 自定义提供商

继承 LLMProvider（onebot/providers/base.py）实现新提供商。

### 15.4 自定义技能

在 onebot/skills/ 目录下创建新技能目录和 SKILL.md。

---

## 16. 总结

Onebot 是一个设计精良的轻量级 AI 代理框架，具有以下核心特点：

1. **模块化架构**：清晰的分层设计，易于扩展和维护
2. **多提供商支持**：统一接口适配 20+ 种 LLM 服务
3. **完整的记忆系统**：轻量级压缩 + 重量级 Dream 处理
4. **安全优先**：SSRF 防护、工作空间限制、执行安全
5. **高性能**：并发控制、缓存机制、流式处理
6. **多通道接入**：支持 10+ 种聊天平台和协议
7. **技能系统**：可扩展的技能市场
8. **定时任务**：Cron 驱动的后台任务执行

**适用场景**：
- 个人 AI 助手
- 研究原型开发
- 企业内部智能助理
- 多平台消息聚合

---

**文档版本**：v0.1.5
**生成时间**：2026年
**项目地址**：https://github.com/onebot/onebot