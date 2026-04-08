#!/usr/bin/env python3
from __future__ import annotations

import asyncio
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from team_ai_mvp.services import board


CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
GRAY = "\033[90m"
RESET = "\033[0m"
CLEAR = "\033[H\033[J"


def header():
    print(f"\n{CLEAR}{CYAN}╔══════════════════════════════════════════════════════════════════════════════╗{RESET}")
    print(f"{CYAN}║                          Team AI Coding - Dashboard                          ║{RESET}")
    print(f"{CYAN}╚══════════════════════════════════════════════════════════════════════════════╝{RESET}")
    print(f"\n{GRAY}  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  Press Ctrl+C to exit{RESET}")


def bar(label: str, value: int, max_value: int, color: str = GREEN):
    width = 50
    filled = int(value / max_value * width) if max_value > 0 else 0
    bar = "█" * filled + "░" * (width - filled)
    return f"  {label:<12} {color}{bar}{RESET}  {value}/{max_value}"


def status_board(data):
    print(f"\n{CYAN}┌──────────────────────────────────────────────────────────────────────────────┐{RESET}")
    print(f"{CYAN}│  Team: {data['team']:<64} │{RESET}")
    print(f"{CYAN}│  Agents: {', '.join(data['agents']):<58} │{RESET}")
    print(f"{CYAN}├──────────────────────────────────────────────────────────────────────────────┤{RESET}")

    print(f"\n{GREEN}  📋 Tasks{RESET}")
    total = data["task_total"]
    print(bar("Pending", data["task_counts"]["pending"], total, YELLOW))
    print(bar("Running", data["task_counts"]["in_progress"], total, CYAN))
    print(bar("Done", data["task_counts"]["done"], total, GREEN))
    print(bar("Blocked", data["task_counts"]["blocked"], total, RED))

    print(f"\n{GREEN}  🚀 Runs{RESET}")
    total = data["run_total"]
    print(bar("Queued", data["run_counts"]["queued"], total, YELLOW))
    print(bar("Running", data["run_counts"]["running"], total, CYAN))
    print(bar("Completed", data["run_counts"]["completed"], total, GREEN))
    print(bar("Failed", data["run_counts"]["failed"], total, RED))

    print(f"\n{GREEN}  📬 Inbox{RESET}")
    for agent, count in data["inbox_counts"].items():
        print(f"  {agent:<12} {count} messages")

    print(f"\n{CYAN}└──────────────────────────────────────────────────────────────────────────────┘{RESET}")


async def live_dashboard(team_name: str, interval: int = 2):
    try:
        while True:
            data = board(team_name)
            header()
            status_board(data)
            await asyncio.sleep(interval)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}  Exiting dashboard{RESET}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <team_name> [interval]")
        sys.exit(1)
    team = sys.argv[1]
    interval = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    asyncio.run(live_dashboard(team, interval))
