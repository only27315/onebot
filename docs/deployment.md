# Deployment

## Docker

> [!TIP]
> `-v ~/.onebot:/home/onebot/.onebot` 标志将你的本地配置目录挂载到容器中，因此你的配置和工作空间在容器重启后仍然保留。
> 容器以非 root 用户 `onebot`（UID 1000）运行，并从 `/home/onebot/.onebot` 读取配置。始终将你的主机配置目录挂载到 `/home/onebot/.onebot`，而不是 `/root/.onebot`。
> 如果你遇到**权限被拒绝**错误，首先在主机上修复所有权：`sudo chown -R 1000:1000 ~/.onebot`，或传递 `--user $(id -u):$(id -g)` 以匹配你的主机 UID。Podman 用户可以使用 `--userns=keep-id`。
>
> [!IMPORTANT]
> 官方 Docker 使用目前意味着使用包含的 `Dockerfile` 从本仓库构建。第三方命名空间下的 Docker Hub 镜像不由 only27315/onebot 维护或验证；除非你信任发布者，否则不要将 API 密钥或机器人令牌挂载到它们中。

### Docker Compose

```bash
docker compose run --rm onebot-cli onboard   # 首次设置
vim ~/.onebot/config.json                     # 添加 API 密钥
docker compose up -d onebot-gateway           # 启动网关
```

```bash
docker compose run --rm onebot-cli agent -m "Hello!"   # 运行 CLI
docker compose logs -f onebot-gateway                   # 查看日志
docker compose down                                      # 停止
```

### Docker

```bash
# 构建镜像
docker build -t onebot .

# 初始化配置（仅首次）
docker run -v ~/.onebot:/home/onebot/.onebot --rm onebot onboard

# 在主机上编辑配置以添加 API 密钥
vim ~/.onebot/config.json

# 运行网关（连接到已启用的渠道，例如飞书/微信）
docker run -v ~/.onebot:/home/onebot/.onebot -p 18790:18790 onebot gateway

# 或运行单个命令
docker run -v ~/.onebot:/home/onebot/.onebot --rm onebot agent -m "Hello!"
docker run -v ~/.onebot:/home/onebot/.onebot --rm onebot status
```

## Linux Service

将网关作为 systemd 用户服务运行，使其自动启动并在失败时重启。

**1. 找到 onebot 二进制路径：**

```bash
which onebot   # 例如 /home/user/.local/bin/onebot
```

**2. 创建服务文件** 在 `~/.config/systemd/user/onebot-gateway.service`（如果需要，替换 `ExecStart` 路径）：

```ini
[Unit]
Description=Onebot Gateway
After=network.target

[Service]
Type=simple
ExecStart=%h/.local/bin/onebot gateway
Restart=always
RestartSec=10
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=%h

[Install]
WantedBy=default.target
```

**3. 启用并启动：**

```bash
systemctl --user daemon-reload
systemctl --user enable --now onebot-gateway
```

**常用操作：**

```bash
systemctl --user status onebot-gateway        # 检查状态
systemctl --user restart onebot-gateway       # 配置更改后重启
journalctl --user -u onebot-gateway -f        # 跟踪日志
```

如果你编辑了 `.service` 文件本身，请在重启前运行 `systemctl --user daemon-reload`。

> **注意：** 用户服务仅在你登录时运行。要在注销后保持网关运行，请启用 lingering：
>
> ```bash
> loginctl enable-linger $USER
> ```

## macOS LaunchAgent

当你希望 `onebot gateway` 在登录后保持在线，而不保持终端打开时，使用 LaunchAgent。

**1. 获取绝对 `onebot` 路径：**

```bash
which onebot   # 例如 /Users/youruser/.local/bin/onebot
```

在 plist 中使用该确切路径。它保留你安装方法的 Python 环境。

**2. 创建 `~/Library/LaunchAgents/ai.onebot.gateway.plist`：**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>ai.onebot.gateway</string>

  <key>ProgramArguments</key>
  <array>
    <string>/Users/youruser/.local/bin/onebot</string>
    <string>gateway</string>
    <string>--workspace</string>
    <string>/Users/youruser/.onebot/workspace</string>
  </array>

  <key>WorkingDirectory</key>
  <string>/Users/youruser/.onebot/workspace</string>

  <key>RunAtLoad</key>
  <true/>

  <key>KeepAlive</key>
  <dict>
    <key>SuccessfulExit</key>
    <false/>
  </dict>

  <key>StandardOutPath</key>
  <string>/Users/youruser/.onebot/logs/gateway.log</string>

  <key>StandardErrorPath</key>
  <string>/Users/youruser/.onebot/logs/gateway.error.log</string>
</dict>
</plist>
```

**3. 加载并启动：**

```bash
mkdir -p ~/Library/LaunchAgents ~/.onebot/logs
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/ai.onebot.gateway.plist
launchctl enable gui/$(id -u)/ai.onebot.gateway
launchctl kickstart -k gui/$(id -u)/ai.onebot.gateway
```

**常用操作：**

```bash
launchctl list | grep ai.onebot.gateway
launchctl kickstart -k gui/$(id -u)/ai.onebot.gateway   # 重启
launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/ai.onebot.gateway.plist
```

编辑 plist 后，再次运行 `launchctl bootout ...` 和 `launchctl bootstrap ...`。

> **注意：** 如果启动失败并显示 "address already in use"，请先停止手动启动的 `onebot gateway` 进程。
