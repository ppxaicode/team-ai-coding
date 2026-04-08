#!/usr/bin/env bash
# Team AI MVP - Full end-to-end demo workflow

set -e

echo "🦾 Team AI Coding - Full Demo Workflow"
echo "---"

# 1. Cleanup old demo
rm -f data/demo-flow.json
echo "✅ Cleaned old state"

# 2. Init team
python3 app.py team init demo-flow --agents leader builder-1 builder-2 reviewer > /dev/null
echo "✅ Created team demo-flow with 4 agents"

# 3. Create tasks
python3 app.py task create demo-flow "在 services.py 添加一个 list_runs 方法" --owner builder-1 > /dev/null
python3 app.py task create demo-flow "在 app.py 暴露 run list 命令" --owner builder-2 > /dev/null
python3 app.py task create demo-flow "检查新增代码的变量命名风格" --owner reviewer > /dev/null
echo "✅ Created 3 parallel tasks"

# 4. Send instructions
python3 app.py inbox send demo-flow leader "任务已经分配好，等大家完成后汇总结果" > /dev/null
python3 app.py inbox send demo-flow builder-1 "写完方法后加注释" > /dev/null
python3 app.py inbox send demo-flow builder-2 "命令要支持 --status 过滤" > /dev/null
python3 app.py inbox send demo-flow reviewer "注意代码风格和错误处理" > /dev/null
echo "✅ Sent instructions to all agents"

# 5. Show board
echo "---"
python3 app.py board show demo-flow

echo
echo "✅ Demo flow initialized. Now start workers in separate terminals:"
echo
echo "  # Terminal 1: Builder 1"
echo "  bash scripts/worker-loop.sh demo-flow builder-1 acpx-codex"
echo
echo "  # Terminal 2: Builder 2"
echo "  bash scripts/worker-loop.sh demo-flow builder-2 acpx-claude"
echo
echo "  # Terminal 3: Reviewer"
echo "  bash scripts/worker-loop.sh demo-flow reviewer acpx-codex"
echo
echo "🚀 All three workers will pull tasks in parallel automatically"
