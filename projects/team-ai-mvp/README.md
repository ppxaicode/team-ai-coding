# Team AI Coding MVP 0.2

可运行的团队式 AI 编程编排器。

## 现在的能力

✅ 团队/任务/消息/执行器四层结构全部通了

✅ 支持真实 coding agent 执行器，已接入：
- `acpx-codex`
- `acpx-claude`

✅ 完整 task 生命周期：
- `pending` → `in_progress` → `done` / `blocked`

✅ 完整 run 执行生命周期：
- `queued` → `running` → `completed` / `failed`

✅ 与 task 联动：
  - run 启动 → task 自动标记 in_progress
  - run 成功 → task 自动标记 done + 填入结果
  - run 失败 → task 自动标记 blocked

✅ 全部命令行操作，全部 JSON 输出

---

## 所有可用命令

```bash
# 团队
python3 app.py team init <name> [--agents ...]

# 任务
python3 app.py task create <team> <title> --owner <agent>
python3 app.py task list <team>
python3 app.py task update <team> <task_id> --status pending|in_progress|blocked|done [--result ...]

# 执行
python3 app.py run create <team> <task_id> --agent <agent> --runner acpx-codex|acpx-claude --prompt "任务描述"
python3 app.py run exec <team> <run_id>

# 消息
python3 app.py inbox send <team> <agent> <message>
python3 app.py inbox receive <team> <agent>

# 看板
python3 app.py board show <team>

# 演示
python3 app.py demo seed <team>
```

---

## 一个真实完整的工作流

```bash
# 1. 创建团队
python3 app.py team init dev-team --agents leader builder reviewer

# 2. 创建任务
python3 app.py task create dev-team "在 app.py 加一个 status 命令" --owner builder

# 3. 创建运行
python3 app.py run create dev-team <task-id> --agent builder --runner acpx-codex --prompt "修改 app.py，添加一个 status 命令，打印版本和当前团队总数"

# 4. 执行
python3 app.py run exec dev-team <run-id>

# 5. 看板
python3 app.py board show dev-team
```

---

## 目标

证明一件事：你可以用 CLI，把一个需求，拆解成多个 task，每个 task 分配给不同的 agent 并行执行，然后汇总出结果。

不需要浏览器，不需要漂亮 UI。
只需要命令行 + 文本 + 编排。

这才是产品的本质。
