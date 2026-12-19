import time
import uuid
from pathlib import Path
import sys
import random
import threading
from deepagents.backends import FilesystemBackend
from deepagents.middleware.filesystem import FilesystemMiddleware
from langchain.agents import create_agent
from langchain.agents.middleware import (
    HostExecutionPolicy,
    HumanInTheLoopMiddleware,
    ShellToolMiddleware,
    TodoListMiddleware,
)
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from dotenv import load_dotenv
load_dotenv()

import os 

os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API")

MODEL = "google_genai:gemini-3.6-flash"

WORKDIR = Path.cwd() / "workspace"

DIM, GREEN, YELLOW, RED, BOLD, RESET = (
    "\033[2m", "\033[32m", "\033[33m", "\033[31m", "\033[1m", "\033[0m")

SYSTEM = f"""You are a coding agent in a terminal. Working directory: {WORKDIR}
- For any task with more than one step, call write_todos FIRST to plan.
- Keep exactly one todo in_progress. Mark it completed immediately when it is done,
  and send the full updated list every time.
- Read a file before editing it. Prefer edit_file over rewriting whole files.
- After changing code, run it (or its tests) with the shell tool and fix failures.
- Keep replies short. When finished, summarize in one or two sentences."""

agent = create_agent(
    model=MODEL,
    tools=[],  # every tool now comes from a middleware
    system_prompt=SYSTEM,
    middleware=[
        TodoListMiddleware(),
        FilesystemMiddleware(
            backend=FilesystemBackend(root_dir=str(WORKDIR), virtual_mode=True)),
        ShellToolMiddleware(workspace_root=str(WORKDIR),
                            execution_policy=HostExecutionPolicy()),
        HumanInTheLoopMiddleware(interrupt_on={"shell": True, "write_file": True,
                                               "edit_file": True}),
    ],
    checkpointer=InMemorySaver(),  # required for human-in-the-loop pauses
)

def text_of(content) -> str:
    if isinstance(content, str):
        return content

    result = ""
    for b in content:
        if isinstance(b, dict):
            result = result + b.get("text", "")
    return result

def show_todos(todos: list):
    icons = {"pending": "[ ]", "in_progress": "[~]", "completed": "[x]"}
    print(f"\n{BOLD}Todos{RESET}")
    for t in todos:
        color = (GREEN if t["status"] == "completed"
                 else YELLOW if t["status"] == "in_progress" else DIM)
        print(f"  {color}{icons[t['status']]} {t['content']}{RESET}")
    print()

class Renderer:
    """Prints only what is new in each state the agent returns."""

    def __init__(self):
        self.seen_ids: set = set()
        self.last_todos = None

    def render(self, state: dict):
        for msg in state.get("messages", []):
            
            if msg.id in self.seen_ids:
                continue
            self.seen_ids.add(msg.id)
            if msg.type == "ai":
                if text_of(msg.content).strip():
                    print(f"\n{text_of(msg.content)}")
                for call in msg.tool_calls:
                    if call["name"] != "write_todos":
                        print(f"{DIM}> {call['name']} {call['args']}{RESET}")
            elif msg.type == "tool" and msg.name != "write_todos":
                print(f"{DIM}{text_of(msg.content)[:600]}{RESET}")

        todos = state.get("todos")
        if todos and todos != self.last_todos:
            self.last_todos = [dict(t) for t in todos]
            show_todos(todos)


THINKING_WORDS = [
    "Pondering", "Cogitating", "Brewing", "Conjuring", "Tinkering", "Noodling",
    "Percolating", "Untangling", "Manifesting", "Reticulating splines",
    "Consulting the rubber duck", "Compiling thoughts", "Summoning semicolons",
    "Herding bytes", "Debugging reality", "Asking the oracle", "Warming up neurons",
    "Connecting the dots", "Sharpening pencils", "Feeding the hamsters",
]


class Spinner:
    """Animated 'agent is thinking' line with a random word that changes every ~2s."""

    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self):
        self._stop = threading.Event()
        self._thread = None
        # A real terminal can redraw one line with \r. IDE consoles (PyCharm "Run",
        # some notebooks) can't, so there we print a fresh line every few seconds.
        self._live = sys.stdout.isatty() and os.getenv("SPINNER") != "lines"

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def _spin(self):
        word = random.choice(THINKING_WORDS)
        began = time.time()
        i = 0
        while not self._stop.is_set():
            if i and i % 20 == 0:
                word = random.choice(THINKING_WORDS)
            frame = self.FRAMES[i % len(self.FRAMES)]
            secs = int(time.time() - began)
            if self._live:
                sys.stdout.write(
                    f"\r\033[2K\033[38;5;173m{frame}{RESET} {DIM}{word}… ({secs}s){RESET}")
                sys.stdout.flush()
            elif i % 30 == 0:
                print(f"{DIM}{frame} {word}… ({secs}s){RESET}", flush=True)
            time.sleep(0.1)
            i += 1

    def stop(self):
        if self._thread:
            self._stop.set()
            self._thread.join()
            self._thread = None
        if self._live:
            sys.stdout.write("\r\033[2K")   # wipe the spinner line
            sys.stdout.flush()


spinner = Spinner()


def ask_approval(request: dict) -> dict:
    args = request.get("args") or request.get("arguments") or {}
    print(f"\n{YELLOW}Approval needed: {request['name']}{RESET}")
    for k, v in args.items():
        print(f"  {k}: {str(v)[:400]}")
    ok = input(f"{YELLOW}Allow? (y/n): {RESET}").strip().lower() in ("y", "yes")
    if ok:
        return {"type": "approve"}
    return {"type": "reject", "message": "The user denied this action."}

def run_turn(user_input: str, config: dict, renderer: Renderer):
    payload = {"messages": [{"role": "user", "content": user_input}]}
    while True:
        spinner.start()
        try:
            state = agent.invoke(payload, config)   # runs until done or paused
        finally:
            spinner.stop()
        renderer.render(state)
        interrupts = state.get("__interrupt__")
        if not interrupts:
            return
        decisions = [ask_approval(r) for r in interrupts[0].value["action_requests"]]
        payload = Command(resume={"decisions": decisions})


def gradient(text: str) -> str:
    """Color each character along an orange -> peach ramp (256-color ANSI)."""
    ramp = [166, 172, 208, 209, 215, 216]
    out = ""
    for i, ch in enumerate(text):
        out += f"\033[1;38;5;{ramp[i * len(ramp) // max(len(text), 1)]}m{ch}"
    return out + RESET


def print_header():
    W = 60                                  # inner width
    border = "\033[38;5;173m"
    label = "\033[38;5;245m"
    folder = str(WORKDIR)
    if len(folder) > W - 9:
        folder = "…" + folder[-(W - 10):]

    def row(plain: str = "", styled: str | None = None):
        styled = plain if styled is None else styled
        pad = " " * max(0, W - len(plain))
        print(f"{border}│{RESET} {styled}{pad} {border}│{RESET}")

    def kv(key: str, value: str, color: str = ""):
        row(f"{key:<8}{value}", f"{label}{key:<8}{RESET}{color}{value}{RESET}")

    print()
    print(f"{border}╭{'─' * (W + 2)}╮{RESET}")
    row("✦  mini-claude", f"{border}✦{RESET}  {gradient('mini-claude')}")
    row("LangChain middleware coding agent",
        f"{DIM}LangChain middleware coding agent{RESET}")
    row()
    kv("model", MODEL, GREEN)
    kv("folder", folder)
    kv("tools", "todos · shell · filesystem ")
    kv("safety", "approval needed for shell and file changes", YELLOW)
    row()
    row("[ ] pending   [~] in progress   [x] completed",
        f"{DIM}[ ] pending{RESET}   {YELLOW}[~] in progress{RESET}   {GREEN}[x] completed{RESET}")
    print(f"{border}╰{'─' * (W + 2)}╯{RESET}")
    print(f"{DIM}  Type a task and press Enter  ·  'exit' to quit{RESET}")


def main():
    print_header()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    renderer = Renderer()
    while True:
        try:
            task = input(f"\n{GREEN}you > {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if task.lower() in ("exit", "quit"):
            break
        if task:
            run_turn(task, config, renderer)


if __name__ == "__main__":
    main()
