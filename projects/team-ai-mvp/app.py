from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from team_ai_mvp.services import (
    board,
    create_run,
    create_task,
    exec_runner,
    get_task,
    init_team,
    list_tasks,
    receive_messages,
    seed_demo,
    send_message,
    update_run,
    update_task_status,
)


def print_json(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_team(args):
    state = init_team(args.name, description=args.description, agents=args.agents)
    print_json(state.to_dict())


def cmd_task_create(args):
    task = create_task(args.team, args.title, args.owner)
    print_json(task.__dict__)


def cmd_task_list(args):
    tasks = [task.__dict__ for task in list_tasks(args.team)]
    print_json(tasks)


def cmd_task_update(args):
    task = update_task_status(args.team, args.id, args.status, result=args.result)
    print_json(task.__dict__)


def cmd_run_create(args):
    run = create_run(args.team, args.task_id, args.agent, args.runner, args.prompt)
    print_json(run.__dict__)


async def cmd_run_exec(args):
    run = update_run(args.team, args.id, "running")
    task = get_task(args.team, run.task_id)
    if task:
        update_task_status(args.team, task.id, "in_progress")
    workdir = str(Path(__file__).parent.absolute())
    code, stdout, stderr = await exec_runner(run.runner, run.prompt, workdir)
    if code == 0:
        update_run(args.team, args.id, "completed", output=stdout)
        if task:
            update_task_status(args.team, task.id, "done", result=stdout)
    else:
        update_run(args.team, args.id, "failed", error=stderr)
        if task:
            update_task_status(args.team, task.id, "blocked")
    print_json({"code": code, "stdout": stdout, "stderr": stderr})


def cmd_inbox_send(args):
    msg = send_message(args.team, args.agent, args.message)
    print_json(msg.__dict__)


def cmd_inbox_receive(args):
    msgs = [msg.__dict__ for msg in receive_messages(args.team, args.agent)]
    print_json(msgs)


def cmd_board_show(args):
    print_json(board(args.team))


def cmd_demo_seed(args):
    state = seed_demo(args.team)
    print_json(state.to_dict())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Team AI Coding MVP")
    sub = parser.add_subparsers(dest="resource", required=True)

    team = sub.add_parser("team")
    team_sub = team.add_subparsers(dest="action", required=True)
    team_init = team_sub.add_parser("init")
    team_init.add_argument("name")
    team_init.add_argument("--description", default="")
    team_init.add_argument("--agents", nargs="*", default=["leader"])
    team_init.set_defaults(func=cmd_team)

    task = sub.add_parser("task")
    task_sub = task.add_subparsers(dest="action", required=True)
    task_create = task_sub.add_parser("create")
    task_create.add_argument("team")
    task_create.add_argument("title")
    task_create.add_argument("--owner", required=True)
    task_create.set_defaults(func=cmd_task_create)
    task_list = task_sub.add_parser("list")
    task_list.add_argument("team")
    task_list.set_defaults(func=cmd_task_list)
    task_update = task_sub.add_parser("update")
    task_update.add_argument("team")
    task_update.add_argument("id")
    task_update.add_argument("--status", choices=["pending", "in_progress", "blocked", "done"], required=True)
    task_update.add_argument("--result")
    task_update.set_defaults(func=cmd_task_update)

    run = sub.add_parser("run")
    run_sub = run.add_subparsers(dest="action", required=True)
    run_create = run_sub.add_parser("create")
    run_create.add_argument("team")
    run_create.add_argument("task_id")
    run_create.add_argument("--agent", required=True)
    run_create.add_argument("--runner", choices=["acpx-codex", "acpx-claude"], required=True)
    run_create.add_argument("--prompt", required=True)
    run_create.set_defaults(func=cmd_run_create)
    run_exec = run_sub.add_parser("exec")
    run_exec.add_argument("team")
    run_exec.add_argument("id")
    run_exec.set_defaults(func=lambda args: asyncio.run(cmd_run_exec(args)))

    inbox = sub.add_parser("inbox")
    inbox_sub = inbox.add_subparsers(dest="action", required=True)
    inbox_send = inbox_sub.add_parser("send")
    inbox_send.add_argument("team")
    inbox_send.add_argument("agent")
    inbox_send.add_argument("message")
    inbox_send.set_defaults(func=cmd_inbox_send)
    inbox_receive = inbox_sub.add_parser("receive")
    inbox_receive.add_argument("team")
    inbox_receive.add_argument("agent")
    inbox_receive.set_defaults(func=cmd_inbox_receive)

    board_parser = sub.add_parser("board")
    board_sub = board_parser.add_subparsers(dest="action", required=True)
    board_show = board_sub.add_parser("show")
    board_show.add_argument("team")
    board_show.set_defaults(func=cmd_board_show)

    demo = sub.add_parser("demo")
    demo_sub = demo.add_subparsers(dest="action", required=True)
    demo_seed_parser = demo_sub.add_parser("seed")
    demo_seed_parser.add_argument("team")
    demo_seed_parser.set_defaults(func=cmd_demo_seed)

    return parser


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
