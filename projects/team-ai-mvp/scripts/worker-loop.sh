#!/usr/bin/env bash
# Team AI MVP - Worker Loop

TEAM="$1"
AGENT="$2"
RUNNER="$3"
INTERVAL="${4:-10}"

echo "✨ Starting worker loop"
echo "Team: $TEAM"
echo "Agent: $AGENT"
echo "Runner: $RUNNER"
echo "Interval: ${INTERVAL}s"

while true; do
    TASK_ID=$(python3 app.py task list "$TEAM" | jq -r ".[] | select(.owner == \"$AGENT\" and .status == \"pending\") | .id" | head -1)

    if [ -z "$TASK_ID" ] || [ "$TASK_ID" = "null" ]; then
        echo "[$(date +%H:%M:%S)] No pending tasks for $AGENT, sleeping..."
        sleep "$INTERVAL"
        continue
    fi

    TASK_TITLE=$(python3 app.py task list "$TEAM" | jq -r ".[] | select(.id == \"$TASK_ID\") | .title")
    echo "[$(date +%H:%M:%S)] Picked up task: $TASK_ID | $TASK_TITLE"

    # create run
    RUN_ID=$(python3 app.py run create "$TEAM" "$TASK_ID" --agent "$AGENT" --runner "$RUNNER" --prompt "$TASK_TITLE" | jq -r ".id")
    echo "[$(date +%H:%M:%S)] Created run $RUN_ID"

    # execute
    python3 app.py run exec "$TEAM" "$RUN_ID"

    echo "[$(date +%H:%M:%S)] Task completed: $TASK_ID"
    echo "---"

    sleep 2
done
