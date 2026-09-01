![onebot banner](./images/onebot_banner.svg)

<div align="center">
  <p>
    <a href="https://pypi.org/project/onebot/"><img src="https://img.shields.io/pypi/v/onebot" alt="PyPI"></a>
    <img src="https://img.shields.io/badge/python-≥3.11-blue" alt="Python">
    <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
    <a href="https://github.com/only27315/onebot/graphs/commit-activity" target="_blank">
        <img alt="Commits last month" src="https://img.shields.io/github/commit-activity/m/only27315/onebot?labelColor=%20%2332b583&color=%20%2312b76a"></a>
    <a href="https://github.com/only27315/onebot/issues?q=is%3Aissue%20is%3Aclosed" target="_blank">
        <img alt="Issues closed" src="https://img.shields.io/github/issues-search?query=repo%3Aonly27315%2Fonebot%20is%3Aissue%20is%3Aclosed&label=issues%20closed&labelColor=%20%237d89b0&color=%20%235d6b98"></a>
  </p>
</div>

🤖 **onebot** 是一个基于 [nanobot](https://github.com/HKUDS/nanobot.git) 开源的超轻量级 AI 代理框架，灵感来源于 [OpenClaw](https://github.com/openclaw/openclaw)、[Claude Code](https://www.anthropic.com/claude-code) 和 [Codex](https://www.openai.com/codex/)。它保持了核心代理循环小巧可读的特点，同时支持聊天渠道、记忆系统、MCP 和实用的部署路径，让您可以以最小的开销从本地设置过渡到长期运行的个人代理。

## 📢 最新动态

- **2026-09-01** 🚀 发布 **v1.0.0** — 项目正式更名为 onebot，品牌标识全面更新，移除多个渠道模块（Telegram、Slack、MSTeams、Discord、WhatsApp、MoChat、Matrix），前端图标替换为 SVG 格式，配置目录迁移至 `~/.onebot/`。

<details>
<summary>更早的更新</summary>

- **2026-05-14** 🎯 **`/goal`** 用于长期目标，聊天中可见的多步骤进度和长时任务。
- **2026-05-13** 🧠 回答前的流式推理，自动备份模型，更平滑的插件重连。
- **2026-05-12** 🎛️ WebUI 徽章显示已保存的模型预设，更简单的插件工具，更安静的非核心话题线程。
- **2026-05-11** 🖥️ NVIDIA NIM 支持，终端机器人名称和图标，流式推理和 MiMo 开关说明。
- **2026-05-09** 🖼️ 更清晰的图像回放，Settings 中可自选网络搜索密钥，非核心线程路由更清晰。
- **2026-05-08** ✨ 内联聊天图像，重新设计的 Settings 和密钥，Dream 记忆与可见历史对齐。
- **2026-05-07** 📜 WebUI 中支持区域感知的斜杠命令面板，局域网登录，忠实的 HTTP 流式响应。
- **2026-05-06** 🧩 可调整的工具提示，更稳定的语音和插件启动，持久化的日程和提醒。
- **2026-05-05** 🛡️ 安静地拒绝未知 Telegram 聊天，Dream 清理，更完整的自动化摘要。
- **2026-05-04** 🔐 更安全的钉钉出站媒体链接，持久化的 cron 持久化，DeepSeek 优化。
- **2026-05-03** ⚙️ 可预测的 shell 白名单行为，回复中隔离聊天，更干净的重试机制。
- **2026-05-02** 🐈 LongCat 支持，更智能的 token 大小提示，更清晰的升级指导。
- **2026-05-01** ☁️ 原生 AWS Bedrock 提供商，更紧密的辅助工具交接和作用域会话文件。
- **2026-04-30** 💬 尊重回复和话题的飞书线程，WhatsApp 桥接在编辑源时刷新。
- **2026-04-29** 🚀 发布 **v0.1.5.post3** — 飞书、Discord、Slack 和 Teams 上更智能的线程；**DeepSeek-V4**；Hugging Face 和 Olostep；选项、`/history`，以及更稳定的长时间聊天。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.5.post3)。
- **2026-04-28** 🌐 Olostep 网络搜索，Hugging Face 提供商，更安全的工作区工具中断。
- **2026-04-27** 💬 `/history` 命令，更智能的会话回放上限，更平滑的 Discord/Slack 线程。
- **2026-04-26** 🧭 自然语言 cron 提醒，支持线程感知的重启，更安全的本地提供器和 shell 行为。
- **2026-04-25** 🧩 `ask_user` 选项，macOS LaunchAgent 部署，MSTeams 过期引用清理。
- **2026-04-24** 🎥 渠道视频附件，DeepSeek 思考控制，更快的文档启动。
- **2026-04-23** 🧵 Discord 线程会话，Telegram 内联按钮，结构化的工具进度更新。
- **2026-04-22** 🔎 GitHub Copilot GPT-5/o-series 支持，可配置的网络获取，WebUI 图片上传。
- **2026-04-21** 🚀 发布 **v0.1.5.post2** — Windows 和 Python 3.14 支持，Office 文档读取，OpenAI 兼容 API 的 SSE 流式传输，以及跨会话、记忆和渠道的更强可靠性。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.5.post2)。
- **2026-04-20** 🎨 Kimi K2.6 支持，Telegram 长消息分割，WebUI 排版和暗色模式优化。
- **2026-04-19** 🌐 WebUI i18n 区域切换器，原子会话写入和自动修复。
- **2026-04-18** 🧪 初始 WebUI 聊天，更智能的设置向导菜单，WebSocket 多聊天复用。
- **2026-04-17** 🪟 Windows 和 Python 3.14 CI，Dream 系列记忆，邮件自我循环保护。
- **2026-04-16** 📡 OpenAI 兼容 API 的 SSE 流式传输，Discord 渠道白名单。
- **2026-04-15** 🎛️ LM Studio 和可空 API 密钥，MiniMax 思考端点，运行时 SelfTool。
- **2026-04-14** 🚀 发布 **v0.1.5.post1** — Dream 技能发现，轮次中后续注入，WebSocket 渠道，以及更深入的渠道集成。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.5.post1)。
- **2026-04-13** 🛡️ 代理轮次加固 — 用户消息提前持久化，自动压缩跳过活跃任务。
- **2026-04-12** 🔒 Lark 全球域名支持，Dream 学习已发现的技能，shell 沙箱加固。
- **2026-04-11** ⚡ 上下文压缩动态缩减会话；Kagi 网络搜索；QQ 和企业微信全媒体支持。
- **2026-04-10** 📓 笔记本编辑工具，多个 MCP 服务器，飞书流式传输和完成表情。
- **2026-04-09** 🔌 WebSocket 渠道，跨渠道统一会话，`disabled_skills` 配置。
- **2026-04-08** 📤 API 文件上传，OpenAI 推理自动路由与 Responses 降级。
- **2026-04-07** 🧠 Anthropic 自适应思考，MCP 资源和提示作为工具暴露。
- **2026-04-06** 🛰️ Langfuse 可观测性，统一 Whisper 转录，邮件附件。
- **2026-04-05** 🚀 发布 **v0.1.5** — 更可靠的长时任务，Dream 两阶段记忆，生产级沙箱和编程代理 SDK。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.5)。
- **2026-04-04** 🚀 Jinja2 响应模板，Dream 记忆加固，更智能的重试处理。
- **2026-04-03** 🧠 Xiaomi MiMo 提供商，思维链推理可见，Telegram UX 优化。
- **2026-04-02** 🧱 长时任务运行更可靠 — 核心运行时加固。
- **2026-04-01** 🔑 GitHub Copilot 认证恢复；更严格的工作区路径；OpenRouter Claude 缓存修复。
- **2026-03-31** 🛰️ 微信多模态对齐，Discord/Matrix 优化，Python SDK 外观，MCP 和工具修复。
- **2026-03-30** 🧩 OpenAI 兼容 API 收紧；可组合的代理生命周期钩子。
- **2026-03-29** 💬 微信语音、输入中状态、二维码/媒体恢复；固定会话 OpenAI 兼容 API。
- **2026-03-28** 📚 提供商文档刷新；技能模板措辞修复。
- **2026-03-27** 🚀 发布 **v0.1.4.post6** — 架构解耦，移除 litellm，端到端流式传输，微信渠道和安全修复。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post6)。
- **2026-03-26** 🏗️ 代理运行器提取，生命周期钩子统一；流式增量在边界处合并。
- **2026-03-25** 🌏 StepFun 提供商，可配置时区，Gemini 思考签名。
- **2026-03-24** 🔧 微信兼容性，飞书 CardKit 流式传输，测试套件重构。
- **2026-03-23** 🔧 命令路由重构为插件化，WhatsApp/微信媒体，统一的渠道登录 CLI。
- **2026-03-22** ⚡ 端到端流式传输，微信渠道，Anthropic 缓存优化，`/status` 命令。
- **2026-03-21** 🔒 用原生 `openai` + `anthropic` SDK 替换 `litellm`。详见 [提交](https://github.com/only27315/onebot/commit/3dfdab7)。
- **2026-03-20** 🧙 交互式设置向导 — 选择您的提供器和模型，自动补全，然后就可以使用了。
- **2026-03-19** 💬 Telegram 在负载下更可靠；飞书现在可以正确渲染代码块。
- **2026-03-18** 📷 Telegram 现在可以通过 URL 发送媒体。Cron 日程显示人类可读的详情。
- **2026-03-17** ✨ 飞书格式优化，Slack 完成后反应，自定义端点支持额外请求头，图片处理更可靠。
- **2026-03-16** 🚀 发布 **v0.1.4.post5** — 一个专注优化的版本，具有更强的可靠性和渠道支持，以及更可靠的日常体验。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post5)。
- **2026-03-15** 🧩 钉钉富媒体，更智能的内置技能，更清晰的模型兼容性。
- **2026-03-14** 💬 渠道插件，飞书回复，以及更可靠的 MCP、QQ 和媒体处理。
- **2026-03-13** 🌐 多提供器网络搜索，LangSmith，以及更广泛的可靠性改进。
- **2026-03-12** 🚀 火山引擎支持，Telegram 回复上下文，`/restart`，以及更可靠的记忆。
- **2026-03-11** 🔌 企业微信，Ollama，更清晰的发现机制，以及更安全的工具行为。
- **2026-03-10** 🧠 基于 token 的记忆，共享重试，以及更干净的网关和 Telegram 行为。
- **2026-03-09** 💬 Slack 线程优化和更好的飞书音频兼容性。
- **2026-03-08** 🚀 发布 **v0.1.4.post4** — 一个可靠性满满的版本，具有更安全的默认值、更好的多实例支持、更可靠的 MCP，以及主要的渠道和提供器改进。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post4)。
- **2026-03-07** 🚀 Azure OpenAI 提供商，WhatsApp 媒体，QQ 群聊，以及更多 Telegram/飞书优化。
- **2026-03-06** 🪄 更轻量的提供器，更智能的媒体处理，以及更可靠的记忆和 CLI 兼容性。
- **2026-03-05** ⚡️ Telegram 草稿流式传输，MCP SSE 支持，以及更广泛的渠道可靠性修复。
- **2026-03-04** 🛠️ 依赖清理，更安全的文件读取，以及又一轮测试和 Cron 修复。
- **2026-03-03** 🧠 更干净的用户消息合并，更安全的多模态保存，以及更强的 Cron 保护。
- **2026-03-02** 🛡️ 更安全的默认访问控制，更可靠的 Cron 重载，以及更干净的 Matrix 媒体处理。
- **2026-03-01** 🌐 代理支持，更智能的 Cron 提醒，以及飞书富文本解析改进。
- **2026-02-28** 🚀 发布 **v0.1.4.post3** — 更干净的上下文，加固的会话历史，以及更智能的代理。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post3)。
- **2026-02-27** 🧠 实验性思考模式支持，钉钉媒体消息，飞书和 QQ 渠道修复。
- **2026-02-26** 🛡️ 会话中毒修复，WhatsApp 去重，Windows 路径保护，Mistral 兼容性。
- **2026-02-25** 🧹 新 Matrix 渠道，更干净的会话上下文，自动工作区模板同步。
- **2026-02-24** 🚀 发布 **v0.1.4.post2** — 一个专注于可靠性的版本，具有重新设计的心跳、提示缓存优化，以及加固的提供器和渠道稳定性。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post2)。
- **2026-02-23** 🔧 虚拟工具调用心跳，提示缓存优化，Slack mrkdwn 修复。
- **2026-02-22** 🛡️ Slack 线程隔离，Discord 输入修复，代理可靠性改进。
- **2026-02-21** 🎉 发布 **v0.1.4.post1** — 新提供器、跨渠道媒体支持以及主要稳定性改进。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4.post1)。
- **2026-02-20** 🐦 飞书现在可以接收用户的多模态文件。底层记忆更可靠。
- **2026-02-19** ✨ Slack 现在可以发送文件，Discord 分割长消息，子代理在 CLI 模式下工作。
- **2026-02-18** ⚡️ onebot 现在支持火山引擎、MCP 自定义认证头和 Anthropic 提示缓存。
- **2026-02-17** 🎉 发布 **v0.1.4** — MCP 支持、进度流式传输、新提供器以及多项渠道改进。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.4)。
- **2026-02-16** 🦞 onebot 现在集成了 [ClawHub](https://clawhub.ai) 技能 — 搜索和安装公共代理技能。
- **2026-02-15** 🔑 onebot 现在支持 OpenAI Codex 提供商和 OAuth 登录支持。
- **2026-02-14** 🔌 onebot 现在支持 MCP！参见 [MCP 部分](#mcp-model-context-protocol)。
- **2026-02-13** 🎉 发布 **v0.1.3.post7** — 包括安全加固和多处改进。**请升级到最新版本以解决安全问题**。详见 [发布说明](https://github.com/only27315/onebot/releases/tag/v0.1.3.post7)。
- **2026-02-12** 🧠 重新设计的记忆系统 — 代码更少，更可靠。加入 [讨论](https://github.com/only27315/onebot/discussions/566)！
- **2026-02-11** ✨ 增强的 CLI 体验和新增 MiniMax 支持！
- **2026-02-10** 🎉 发布 **v0.1.3.post6** 与改进！查看更新 [说明](https://github.com/only27315/onebot/releases/tag/v0.1.3.post6) 和我们的 [路线图](https://github.com/only27315/onebot/discussions/431)。
- **2026-02-09** 💬 新增 Slack、Email 和 QQ 支持 — onebot 现在支持多个聊天平台！
- **2026-02-08** 🔧 重构提供器 — 现在添加新的 LLM 提供器只需 2 个简单步骤！查看[这里](#providers)。
- **2026-02-07** 🚀 发布 **v0.1.3.post5** 支持 Qwen 和几项关键改进！查看[这里](https://github.com/only27315/onebot/releases/tag/v0.1.3.post5)。
- **2026-02-06** ✨ 新增 Moonshot/Kimi 提供商、Discord 集成和增强的安全加固！
- **2026-02-05** ✨ 新增飞书渠道、DeepSeek 提供器和增强的定时任务支持！
- **2026-02-04** 🚀 发布 **v0.1.3.post4** 支持多提供器和 Docker！查看[这里](https://github.com/only27315/onebot/releases/tag/v0.1.3.post4)。
- **2026-02-03** ⚡ 集成 vLLM 支持本地 LLM，改进了自然语言任务调度！
- **2026-02-02** 🎉 onebot 正式发布！欢迎体验 🤖 onebot！

</details>


## 💡 核心特性

- **超轻量级**：小巧可读的核心，带来稳定的长期运行代理行为。
- **研究就绪**：代码库设计简洁，易于学习、修改和扩展。
- **实用主义**：内置聊天渠道、API、记忆、MCP 和部署路径。
- **可定制**：快速启动，然后通过代码库文档深入研究，而非面对庞杂的落地页。

## 📦 安装

> [!IMPORTANT]
> 如果您想要最新功能和新实验，请从源码安装。
>
> 如果您想要最稳定的日常体验，请从 PyPI 或使用 `uv` 安装。

**从源码安装**

```bash
git clone https://github.com/only27315/onebot.git
cd onebot
pip install -e .
```

**使用 `uv` 安装**

```bash
uv tool install onebot
```

**从 PyPI 安装**

```bash
pip install onebot
```

## 🚀 快速开始

**1. 初始化**

```bash
onebot onboard
```

**2. 配置**（`~/.onebot/config.json`）

在配置中配置以下**两个部分**（其他选项使用默认值）。将这些代码块添加或合并到您现有的配置中，而不是替换整个文件。

*设置您的 API 密钥*（例如 [OpenRouter](https://openrouter.ai/keys)，推荐全球用户使用）：

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-v1-xxx"
    }
  }
}
```

*设置您的模型*（可选择固定提供器 — 默认为自动检测）：

```json
{
  "agents": {
    "defaults": {
      "provider": "openrouter",
      "model": "anthropic/claude-opus-4-6"
    }
  }
}
```

**3. 开始聊天**

```bash
onebot agent
```


- 想要不同的 LLM 提供器、网络搜索、MCP、安全设置或更多配置选项？请查看 [配置](./docs/configuration.md)
- 想要在 Telegram、Discord、微信或飞书等聊天应用中运行 onebot？请查看 [聊天应用](./docs/chat-apps.md)
- 想要使用 Docker 或 Linux 服务部署？请查看 [部署](./docs/deployment.md)

## 🧪 WebUI（开发中）

> [!NOTE]
> WebUI 开发工作流目前需要从源码检出，尚未与官方打包版本一起发布。请参阅 [WebUI 文档](./webui/README.md) 获取完整的 WebUI 开发文档和构建步骤。

<p align="center">
  <img src="images/onebot_webui.png" alt="onebot webui preview" width="900">
</p>

**1. 在 `~/.onebot/config.json` 中启用 WebSocket 渠道**

```json
{ "channels": { "websocket": { "enabled": true } } }
```

**2. 启动网关**

```bash
onebot gateway
```

**3. 启动 webui 开发服务器**

```bash
cd webui
bun install
bun run dev
```

## 🏗️ 架构

<p align="center">
  <img src="images/onebot_arch.png" alt="onebot architecture" width="800">
</p>

🤖 onebot 通过围绕一个小型代理循环集中所有功能来保持轻量级：消息从聊天应用进入，LLM 决定何时需要工具，记忆或技能仅作为上下文被引入，而非成为繁重的编排层。这使得核心路径可读且易于扩展，同时仍允许您添加渠道、工具、记忆和部署选项，而不会将系统变成一个庞然大物。

## ✨ 功能展示

<table align="center">
  <tr align="center">
    <th><p align="center">📈 7×24 实时市场分析</p></th>
    <th><p align="center">🚀 全栈软件工程师</p></th>
    <th><p align="center">📅 智能日常管理器</p></th>
    <th><p align="center">📚 个人知识助手</p></th>
  </tr>
  <tr>
    <td align="center"><p align="center"></p></td>
    <td align="center"><p align="center"></p></td>
    <td align="center"><p align="center"></p></td>
    <td align="center"><p align="center"></p></td>
  </tr>
  <tr>
    <td align="center">发现 • 洞察 • 趋势</td>
    <td align="center">开发 • 部署 • 扩展</td>
    <td align="center">日程 • 自动化 • 整理</td>
    <td align="center">学习 • 记忆 • 推理</td>
  </tr>
</table>

## 📚 文档

浏览[代码库文档](./docs/README.md)获取最新功能和 GitHub 开发版本，或访问 [onebot.wiki](https://onebot.wiki/docs/latest/getting-started/onebot-overview) 获取稳定版本文档。

- 使用熟悉的聊天应用与 onebot 对话：[聊天应用](./docs/chat-apps.md)
- 配置提供器、网络搜索、MCP 和运行时行为：[配置](./docs/configuration.md)
- 将 onebot 与本地工具和自动化集成：[OpenAI 兼容 API](./docs/openai-api.md) · [Python SDK](./docs/python-sdk.md)
- 使用 Docker 或 Linux 服务部署 onebot：[部署](./docs/deployment.md)

## 🤝 贡献与路线图

欢迎提交 PR！代码库设计小巧可读。🤗

### 分支策略

| 分支 | 用途 |
|------|------|
| `main` | 稳定发布 — 错误修复和小型改进 |
| `nightly` | 实验性功能 — 新功能和破坏性变更 |


**路线图** — 选择一个项目并 [提交 PR](https://github.com/only27315/onebot/pulls)！

- **多模态** — 看和听（图像、语音、视频）
- **长期记忆** — 永不忘记重要的上下文
- **更好的推理** — 多步骤规划和反思
- **更多集成** — 日历等
- **自我改进** — 从反馈和错误中学习



## ⭐ Star 历史

<div align="center">
  <a href="https://star-history.com/#only27315/onebot&Date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=only27315/onebot&type=Date&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=only27315/onebot&type=Date" />
      <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=only27315/onebot&type=Date" style="border-radius: 15px; box-shadow: 0 0 30px rgba(0, 217, 255, 0.3);" />
    </picture>
  </a>
</div>

<p align="center">
  <em> 感谢您的关注 ✨</em><br><br>
  <img src="https://visitor-badge.laobi.icu/badge?page_id=only27315.onebot&style=for-the-badge&color=00d4ff" alt="Views">
</p>
