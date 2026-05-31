#!/usr/bin/env python3

import sys
import os
import subprocess
import json
import threading
import time
import itertools
import re
from colorama import Fore as f, Style as s
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from prompt_toolkit import prompt as pt_prompt
from prompt_toolkit.styles import Style as PtStyle

CONSOLE = Console()
SPINNER_STYLES = itertools.cycle(["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"])
r = f.RED
b = f.BLUE
c = f.CYAN
y = f.YELLOW
g = f.GREEN
w = f.WHITE
bk = f.MAGENTA
bl = s.BRIGHT
rs = s.RESET_ALL


def clear_screen():
    import os
    os.system("clear" if os.name == "posix" else "cls")


def print_banner():
    clear_screen()
    print(f"""{r}{bl}
 ██████  ██   ██  ██████  ███████ ████████ 
██       ██   ██ ██    ██ ██         ██    
██   ███ ███████ ██    ██ ███████    ██    
██    ██ ██   ██ ██    ██      ██    ██   - AI 
 ██████  ██   ██  ██████  ███████    ██    
                                           
                                           
{b}{bl}[+]{w}{bl} AI agent tool for {r}{bl}CTF
{b}{bl}[+]{w}{bl} Created with {b}{bl}Python programming{rs} by utilizing {g}{bl}Opencode
{b}{bl}[+]{w}{bl} Develop by {y}{bl}Bang yog
{b}{bl}[+]{w}{bl} https://github.com/YogaRmdn
""")


def run_opcode_json(message: str, session_id: str | None = None) -> str:
    cmd = ["opencode", "run", "--format", "json", "--dangerously-skip-permissions"]
    if session_id:
        cmd.extend(["--continue", "--session", session_id])
    cmd.append(message)

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=os.environ.copy(),
            cwd=os.getcwd(),
        )
    except FileNotFoundError:
        CONSOLE.print("[red]Error: 'opencode' tidak ditemukan di PATH[/red]")
        sys.exit(1)

    try:
        stdout_data, stderr_data = proc.communicate()
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        raise

    lines = stdout_data.splitlines()
    if stderr_data.strip():
        lines.append(f"__STDERR__:{stderr_data.strip()}")

    return "\n".join(lines)


def extract_session_id(raw: str) -> str | None:
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("__STDERR__:"):
            continue
        try:
            obj = json.loads(line)
            sid = obj.get("sessionID")
            if sid:
                return sid
        except json.JSONDecodeError:
            continue
    return None


def display_events(raw: str):
    texts = []
    for line in raw.splitlines():
        if not line.strip() or line.startswith("__STDERR__:"):
            continue
        try:
            ev = json.loads(line)
            etype = ev.get("type", "")
            part = ev.get("part", {})
            ptype = part.get("type", "")
            if etype == "text" or ptype == "text":
                text = part.get("text", ev.get("text", ""))
                if text.strip():
                    texts.append(text.strip())
        except json.JSONDecodeError:
            pass

    for text in texts:
        t = Text()
        last = 0
        for m in re.finditer(r'([A-Za-z]\w*\{[^}]*\})', text):
            start, end = m.start(), m.end()
            if start > last:
                t.append(text[last:start], style="white")
            t.append(text[start:end], style="bold red")
            last = end
        if last < len(text):
            t.append(text[last:], style="white")
        if not t:
            t = Text(text, style="white")

        CONSOLE.print(Panel(
            t,
            border_style="bright_black",
            box=box.ROUNDED,
            padding=(0, 1),
        ))


class Spinner:
    def __init__(self):
        self._running = False
        self._thread = None

    def _spin(self):
        while self._running:
            frame = next(SPINNER_STYLES)
            sys.stdout.write(f"\r{frame}")
            sys.stdout.flush()
            time.sleep(0.08)

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join()
        sys.stdout.write("\r \r")
        sys.stdout.flush()


def main():
    print_banner()
    session_id = None

    while True:
        try:
            message = pt_prompt(
                [("class:label", "Yourself> ")],
                style=PtStyle.from_dict({
                    "label": "bold cyan",
                }),
            ).strip()
        except KeyboardInterrupt:
            print("\nbye")
            break

        if not message:
            continue
        if message.lower() in ("exit", "quit", "q"):
            print("bye")
            break

        spinner = Spinner()
        try:
            spinner.start()
            raw = run_opcode_json(message, session_id=session_id)
        except KeyboardInterrupt:
            print("\rbye")
            break
        finally:
            spinner.stop()

        sid = extract_session_id(raw)
        if sid:
            session_id = sid

        print()
        CONSOLE.print(Text("Ghost>", style="bold red"))
        display_events(raw)
        print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\rbye")
