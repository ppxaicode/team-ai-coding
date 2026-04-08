from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

TaskStatus = Literal["pending", "in_progress", "blocked", "done"]


@dataclass
class Team:
    name: str
    description: str = ""
    created_at: str = ""
    agents: list[str] = field(default_factory=list)


@dataclass
class Task:
    id: str
    title: str
    owner: str
    status: TaskStatus = "pending"
    created_at: str = ""
    updated_at: str = ""
    summary: str = ""
    result: str = ""


@dataclass
class Message:
    id: str
    agent: str
    content: str
    created_at: str = ""


@dataclass
class Run:
    id: str
    task_id: str
    agent: str
    runner: str
    prompt: str
    status: Literal["queued", "running", "completed", "failed"] = "queued"
    created_at: str = ""
    started_at: str = ""
    finished_at: str = ""
    output: str = ""
    error: str = ""


@dataclass
class TeamState:
    team: Team
    tasks: list[Task] = field(default_factory=list)
    inbox: dict[str, list[Message]] = field(default_factory=dict)
    runs: list[Run] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "team": asdict(self.team),
            "tasks": [asdict(task) for task in self.tasks],
            "inbox": {
                agent: [asdict(msg) for msg in messages]
                for agent, messages in self.inbox.items()
            },
            "runs": [asdict(run) for run in self.runs],
        }
