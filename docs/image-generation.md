# Image Generation

onebot 可以通过 `generate_image` 工具生成和编辑图像。在 WebUI 中，用户可以从编辑器启用**图像生成**，选择宽高比，并在同一聊天中继续迭代生成的图像。

此功能默认禁用。在 `~/.onebot/config.json` 中启用它，配置支持的图像提供商，然后重启网关。

## 快速设置

OpenRouter 示例：

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "${OPENROUTER_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "openrouter",
      "model": "openai/gpt-5.4-image-2",
      "defaultAspectRatio": "1:1",
      "defaultImageSize": "1K"
    }
  }
}
```

AIHubMix 示例：

```json
{
  "providers": {
    "aihubmix": {
      "apiKey": "${AIHUBMIX_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "aihubmix",
      "model": "gpt-image-2-free",
      "defaultAspectRatio": "1:1",
      "defaultImageSize": "1K"
    }
  }
}
```

> [!TIP]
> 优先使用环境变量存储 API 密钥。onebot 在启动时从环境中解析 `${VAR_NAME}` 值。

## WebUI 使用

在 WebUI 编辑器中：

1. 点击**图像生成**。
2. 选择宽高比：`Auto`、`1:1`、`3:4`、`9:16`、`4:3` 或 `16:9`。
3. 描述你想要的图像或编辑。
4. 编辑现有图像时附加参考图像。

生成的图像作为助手媒体呈现在聊天中。后续提示如"让它更温暖"、"更改背景"或"尝试 16:9 版本"可以重用最近生成的产物。

WebUI 对用户隐藏提供商存储细节。代理在内部看到保存的产物路径，并可以将其作为 `reference_images` 传递回 `generate_image` 进行迭代编辑。

## 配置参考

| 选项 | 类型 | 默认值 | 描述 |
|--------|------|---------|-------------|
| `tools.imageGeneration.enabled` | boolean | `false` | 注册 `generate_image` 工具 |
| `tools.imageGeneration.provider` | string | `"openrouter"` | 图像提供商名称。目前支持 `openrouter` 和 `aihubmix` |
| `tools.imageGeneration.model` | string | `"openai/gpt-5.4-image-2"` | 提供商模型名称 |
| `tools.imageGeneration.defaultAspectRatio` | string | `"1:1"` | 当提示/工具调用未指定时的默认比例 |
| `tools.imageGeneration.defaultImageSize` | string | `"1K"` | 默认大小提示，例如 `1K`、`2K`、`4K` 或 `1024x1024` |
| `tools.imageGeneration.maxImagesPerTurn` | number | `4` | 一次工具调用接受的最大 `count`。有效范围：`1` 到 `8` |
| `tools.imageGeneration.saveDir` | string | `"generated"` | onebot 媒体目录下用于生成产物的相对目录 |

提供商设置重用普通提供商配置字段：

| 选项 | 描述 |
|--------|-------------|
| `providers.<name>.apiKey` | 提供商 API 密钥。优先使用 `${ENV_VAR}` |
| `providers.<name>.apiBase` | 可选的自定义基础 URL |
| `providers.<name>.extraHeaders` | 合并到提供商请求中的头部 |
| `providers.<name>.extraBody` | 合并到提供商请求体中的额外 JSON 字段 |

接受 camelCase 和 snake_case 配置键，但文档使用 camelCase 以匹配 `config.json`。

## 提供商说明

### OpenRouter

OpenRouter 使用聊天补全风格的图像响应。配置：

```json
{
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "openrouter",
      "model": "openai/gpt-5.4-image-2"
    }
  }
}
```

如果您需要参考图像编辑，请使用支持图像生成和图像编辑的模型。

### AIHubMix

AIHubMix `gpt-image-2-free` 通过 AIHubMix 的统一预测 API 支持。onebot 内部调用：

```text
/v1/models/openai/gpt-image-2-free/predictions
```

Configure:

```json
{
  "providers": {
    "aihubmix": {
      "apiKey": "${AIHUBMIX_API_KEY}",
      "extraBody": {
        "quality": "low"
      }
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "aihubmix",
      "model": "gpt-image-2-free"
    }
  }
}
```

`quality: low` 是可选的。它可以使免费图像模型更快且不太可能超时，但正确性上不是必需的。

## Artifacts

Generated images are stored under the active onebot instance's media directory:

```text
~/.onebot/media/generated/YYYY-MM-DD/img_<id>.<ext>
~/.onebot/media/generated/YYYY-MM-DD/img_<id>.json
```

For non-default config locations, the media directory is relative to the active config file's directory.

The JSON sidecar stores:

| Field | Meaning |
|-------|---------|
| `id` | Short generated image id, such as `img_ab12cd34ef56` |
| `path` | Local image path used internally for follow-up edits |
| `mime` | Detected image MIME type |
| `prompt` | Prompt used for the generation |
| `model` | Provider model |
| `provider` | Provider name |
| `source_images` | Reference image paths used for edits |
| `created_at` | Creation timestamp |

Do not paste base64 image payloads into chat. The agent should keep local artifact paths internal unless the user explicitly asks for debugging details.

## Prompting

Good image prompts include:

- Subject and scene.
- Composition, camera, or layout.
- Style, mood, lighting, and color palette.
- Exact text that must appear in the image, quoted.
- Constraints such as "keep the same character" or "preserve the logo".

Example:

```text
A minimal app icon for onebot: friendly robot head, rounded square, soft blue and white palette, clean vector style, no text
```

For edits, describe what should change and what must stay fixed:

```text
Use the reference image. Keep the same robot and composition, change the palette to warm orange, and add a subtle sunrise background.
```

## Troubleshooting

| Symptom | Check |
|---------|-------|
| `generate_image` is not available | Set `tools.imageGeneration.enabled` to `true` and restart the gateway |
| Missing API key error | Configure `providers.<provider>.apiKey`; if using `${VAR_NAME}`, confirm the environment variable is visible to the gateway process |
| `unsupported image generation provider` | Use `openrouter` or `aihubmix` |
| AIHubMix says `Incorrect model ID` | Use `model: "gpt-image-2-free"`; onebot expands it to the required `openai/gpt-image-2-free` model path internally |
| Generation times out | Try a smaller/default image size, set AIHubMix `extraBody.quality` to `"low"`, or retry later |
| Reference image rejected | Reference image paths must be inside the workspace or onebot media directory and must be valid image files |

