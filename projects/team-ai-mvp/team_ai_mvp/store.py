from __future__ import annotations

import json
from pathlib import Path

from .models import Message, Run, Task, Team, TeamState

BASE_DIR = Path(__file__).resolve().parent.parent / "data"


def ensure_base_dir() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)


def team_path(team_name: str) -> Path:
    ensure_base_dir()
    return BASE_DIR / f"{team_name}.json"


def save_state(state: TeamState) -> Path:
    path = team_path(state.team.name)
    path.write_text(json.dumps(state.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_state(team_name: str) -> TeamState:
    path = team_path(team_name)
    if not path.exists():
        raise FileNotFoundError(f"team not found: {team_name}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    return TeamState(
        team=Team(**raw["team"]),
        tasks=[Task(**task) for task in raw.get("tasks", [])],
        inbox={
            agent: [Message(**msg) for msg in messages]
            for agent, messages in raw.get("inbox", {}).items()
        },
        runs=[Run(**run) for run in raw.get("runs", [])],
    )
