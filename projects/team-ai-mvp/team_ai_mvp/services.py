from __future__ import annotations

import asyncio
import json
import subprocess
from datetime import datetime
from typing import Literal
from uuid import uuid4

from .models import Message, Run, Task, Team, TeamState
from .store import load_state, save_state


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def init_team(name: str, description: str = "", agents: list[str] | None = None) -> TeamState:
    state = TeamState(
        team=Team(name=name, description=description, created_at=now_iso(), agents=agents or ["leader"]),
        tasks=[],
        inbox={},
        runs=[],
    )
    save_state(state)
    return state


def create_task(team_name: str, title: str, owner: str) -> Task:
    state = load_state(team_name)
    if owner not in state.team.agents:
        state.team.agents.append(owner)
    task = Task(
        id=uuid4().hex[:8],
        title=title,
        owner=owner,
        created_at=now_iso(),
        updated_at=now_iso(),
    )
    state.tasks.append(task)
    save_state(state)
    return task


def update_task_status(team_name: str, task_id: str, status: Literal["pending", "in_progress", "blocked", "done"], result: str | None = None) -> Task:
    state = load_state(team_name)
    for task in state.tasks:
        if task.id == task_id:
            task.status = status
            task.updated_at = now_iso()
            if result is not None:
                task.result = result
            save_state(state)
            return task
    raise ValueError(f"task not found: {task_id}")


def list_tasks(team_name: str) -> list[Task]:
    state = load_state(team_name)
    return state.tasks


def get_task(team_name: str, task_id: str) -> Task | None:
    state = load_state(team_name)
    for task in state.tasks:
        if task.id == task_id:
            return task
    return None


def find_task(team_name: str, owner: str, status: Literal["pending"]) -> Task | None:
    state = load_state(team_name)
    for task in state.tasks:
        if task.owner == owner and task.status == status:
            return task
    return None


def list_runs(team_name: str) -> list[Run]:
    state = load_state(team_name)
    return state.runs


def send_message(team_name: str, agent: str, content: str) -> Message:
    state = load_state(team_name)
    if agent not in state.team.agents:
        state.team.agents.append(agent)
    msg = Message(id=uuid4().hex[:8], agent=agent, content=content, created_at=now_iso())
    state.inbox.setdefault(agent, []).append(msg)
    save_state(state)
    return msg


def receive_messages(team_name: str, agent: str) -> list[Message]:
    state = load_state(team_name)
    messages = state.inbox.get(agent, [])
    state.inbox[agent] = []
    save_state(state)
    return messages


def create_run(team_name: str, task_id: str, agent: str, runner: str, prompt: str) -> Run:
    state = load_state(team_name)
    run = Run(
        id=uuid4().hex[:8],
        task_id=task_id,
        agent=agent,
        runner=runner,
        prompt=prompt,
        created_at=now_iso(),
    )
    state.runs.append(run)
    save_state(state)
    return run


def update_run(team_name: str, run_id: str, status: Literal["queued", "running", "completed", "failed"], output: str | None = None, error: str | None = None) -> Run:
    state = load_state(team_name)
    for run in state.runs:
        if run.id == run_id:
            run.status = status
            if status == "running":
                run.started_at = now_iso()
            if status in ("completed", "failed"):
                run.finished_at = now_iso()
            if output is not None:
                run.output = output
            if error is not None:
                run.error = error
            save_state(state)
            return run
    raise ValueError(f"run not found: {run_id}")


async def exec_runner(runner: str, prompt: str, workdir: str) -> tuple[int, str, str]:
    if runner == "acpx-codex":
        cmd = ["npx", "acpx@latest", "codex", "exec", prompt]
    elif runner == "acpx-claude":
        cmd = ["npx", "acpx@latest", "claude", prompt]
    else:
        cmd = ["echo", f"runner {runner} not implemented"]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    stdout, stderr = await proc.communicate()
    return proc.returncode, stdout, stderr


def board(team_name: str) -> dict:
    state = load_state(team_name)
    by_status: dict[str, int] = {"pending": 0, "in_progress": 0, "blocked": 0, "done": 0}
    for task in state.tasks:
        by_status[task.status] = by_status.get(task.status, 0) + 1

    run_status: dict[str, int] = {"queued": 0, "running": 0, "completed": 0, "failed": 0}
    for run in state.runs:
        run_status[run.status] = run_status.get(run.status, 0) + 1

    inbox_counts = {agent: len(messages) for agent, messages in state.inbox.items()}

    return {
        "team": state.team.name,
        "agents": state.team.agents,
        "task_counts": by_status,
        "task_total": len(state.tasks),
        "run_counts": run_status,
        "run_total": len(state.runs),
        "inbox_counts": inbox_counts,
    }


def seed_demo(team_name: str) -> TeamState:
    init_team(team_name, description="Team AI coding MVP demo", agents=["leader", "builder-1", "builder-2", "reviewer"])
    create_task(team_name, "在 services.py 添加一个 list_runs 方法", "builder-1")
    create_task(team_name, "在 app.py 暴露 run list 命令", "builder-2")
    create_task(team_name, "检查新增代码的变量命名风格", "reviewer")
    send_message(team_name, "leader", "任务已经分配好，等大家完成后汇总结果")
    send_message(team_name, "builder-1", "写完方法后加注释")
    send_message(team_name, "builder-2", "命令要支持 --status 过滤")
    send_message(team_name, "reviewer", "注意代码风格和错误处理")
    return load_state(team_name)
