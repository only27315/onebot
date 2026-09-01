# onebot 中的记忆

onebot 的记忆建立在一个简单的信念之上：记忆应该感觉鲜活，但不应该感觉混乱。

好的记忆不是一堆笔记。它是一个安静的注意力系统。它注意到值得保留的东西，放手不再需要关注的东西，并将生活经验转化为平静、持久和有用的东西。

这就是 onebot 中记忆的形态。

## 设计

onebot 不将记忆视为一个巨大的文件。

它将记忆分离成多个层次，因为不同类型的记忆值得使用不同的工具：

- `session.messages` 保存活跃的短期对话。
- `memory/history.jsonl` 是压缩过去对话的运行档案。
- `SOUL.md`、`USER.md` 和 `memory/MEMORY.md` 是持久的知识文件。
- `GitStore` 记录这些持久文件如何随时间变化。

这使系统在当下保持轻盈，但随着时间推移能够进行反思。

## 流程

记忆在 onebot 中经历两个阶段。

### 阶段 1：整合器

当对话变得足够大以至于给上下文窗口带来压力时，onebot 不会试图永远携带每条旧消息。

相反，`整合器` 总结对话中最古老的安全片段，并将该摘要附加到 `memory/history.jsonl`。

该文件是：

- 仅追加
- 基于游标
- 优先优化机器消费，其次是人工检查

每行是一个 JSON 对象：

```json
{"cursor": 42, "timestamp": "2026-04-03 00:02", "content": "- User prefers dark mode\n- Decided to use PostgreSQL"}
```

这不是最终的记忆。它是构成最终记忆的材料。

### 阶段 2：梦境

`梦境` 是更慢、更深入思考的层次。它默认按 cron 计划运行，也可以手动触发。

梦境读取：

- `memory/history.jsonl` 中的新条目
- 当前的 `SOUL.md`
- 当前的 `USER.md`
- 当前的 `memory/MEMORY.md`

然后它分两个阶段工作：

1. 它研究什么是新的，什么是已知的。
2. 它通过手术式编辑长期文件，不是重写一切，而是通过做出最小的诚实改变来保持记忆连贯。

这就是为什么 onebot 的记忆不仅仅是档案。它是解释性的。

## 文件

```text
workspace/
├── SOUL.md              # 机器人的长期声音和沟通风格
├── USER.md              # 关于用户的稳定知识
└── memory/
    ├── MEMORY.md        # 项目事实、决策和持久上下文
    ├── history.jsonl    # 仅追加的历史摘要
    ├── .cursor          # 整合器写入游标
    ├── .dream_cursor    # 梦境消费游标
    └── .git/            # 长期记忆文件的版本历史
```

这些文件扮演不同的角色：

- `SOUL.md` 记住 onebot 应该听起来像什么。
- `USER.md` 记住用户是谁以及他们的偏好。
- `MEMORY.md` 记住关于工作本身的真实内容。
- `history.jsonl` 记住在过程中发生了什么。

## 为什么使用 `history.jsonl`

旧的 `HISTORY.md` 格式对于随意阅读很友好，但作为操作基础它太脆弱了。

`history.jsonl` 为 onebot 提供：

- 稳定的增量游标
- 更安全的机器解析
- 更简单的批处理
- 更清晰的迁移和压缩
- 原始历史和精选知识之间更好的边界

您仍然可以使用熟悉的工具搜索它：

```bash
# grep
grep -i "keyword" memory/history.jsonl

# jq
cat memory/history.jsonl | jq -r 'select(.content | test("keyword"; "i")) | .content' | tail -20

# Python
python -c "import json; [print(json.loads(l).get('content','')) for l in open('memory/history.jsonl','r',encoding='utf-8') if l.strip() and 'keyword' in l.lower()][-20:]"
```

这种差异既是哲学上的也是技术上的：

- `history.jsonl` 用于结构
- `SOUL.md`、`USER.md` 和 `MEMORY.md` 用于意义

## Commands

Memory is not hidden behind the curtain. Users can inspect and guide it.

| Command | What it does |
|---------|--------------|
| `/dream` | Run Dream immediately |
| `/dream-log` | Show the latest Dream memory change |
| `/dream-log <sha>` | Show a specific Dream change |
| `/dream-restore` | List recent Dream memory versions |
| `/dream-restore <sha>` | Restore memory to the state before a specific change |

These commands exist for a reason: automatic memory is powerful, but users should always retain the right to inspect, understand, and restore it.

## Versioned Memory

After Dream changes long-term memory files, onebot can record that change with `GitStore`.

This gives memory a history of its own:

- you can inspect what changed
- you can compare versions
- you can restore a previous state

That turns memory from a silent mutation into an auditable process.

## Configuration

Dream is configured under `agents.defaults.dream`:

```json
{
  "agents": {
    "defaults": {
      "dream": {
        "intervalH": 2,
        "modelOverride": null,
        "maxBatchSize": 20,
        "maxIterations": 10
      }
    }
  }
}
```

| Field | Meaning |
|-------|---------|
| `intervalH` | How often Dream runs, in hours |
| `modelOverride` | Optional Dream-specific model override |
| `maxBatchSize` | How many history entries Dream processes per run |
| `maxIterations` | The tool budget for Dream's editing phase |

In practical terms:

- `modelOverride: null` means Dream uses the same model as the main agent. Set it only if you want Dream to run on a different model.
- `maxBatchSize` controls how many new `history.jsonl` entries Dream consumes in one run. Larger batches catch up faster; smaller batches are lighter and steadier.
- `maxIterations` limits how many read/edit steps Dream can take while updating `SOUL.md`, `USER.md`, and `MEMORY.md`. It is a safety budget, not a quality score.
- `intervalH` is the normal way to configure Dream. Internally it runs as an `every` schedule, not as a cron expression.

Legacy note:

- Older source-based configs may still contain `dream.cron`. onebot continues to honor it for backward compatibility, but new configs should use `intervalH`.
- Older source-based configs may still contain `dream.model`. onebot continues to honor it for backward compatibility, but new configs should use `modelOverride`.

## In Practice

What this means in daily use is simple:

- conversations can stay fast without carrying infinite context
- durable facts can become clearer over time instead of noisier
- the user can inspect and restore memory when needed

Memory should not feel like a dump. It should feel like continuity.

That is what this design is trying to protect.
