"""Start the whole application with one command, and stop it with Ctrl+C.

    uv run python start.py            live: posts and articles arrive now
    uv run python start.py --demo     offline: replays data/recording.jsonl

Before the first start, follow the "Install" part of README.md. The database and the queue
must be running, but not the API and the frontend of Docker, which use the same ports:

    docker compose stop api frontend
    docker compose up -d database kafka

The application is made of several independent programs. We could open one
terminal for each; this file simply starts them all together.
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PYTHON = sys.executable
PIPELINE = [PYTHON, "-m", "backend.run_pipeline"]

PROJECT_FOLDER = Path(__file__).resolve().parent
FRONTEND_FOLDER = PROJECT_FOLDER / "frontend"
INSTALL_COMMAND = "bun install --cwd frontend"
# The port is chosen in frontend/vite.config.ts.
SCREENS_ADDRESS = "http://127.0.0.1:5173"

# These programs run in both modes. `main` adds the screens and step 2.
PERMANENT_PROGRAMS = {
    "Step 3, group": [*PIPELINE, "group"],
    "Step 4, analyse": [*PIPELINE, "analyse"],
    "Step 6, store": [*PIPELINE, "store"],
    "API": [PYTHON, "-m", "uvicorn", "backend.main:app", "--port", "8000"],
}
SECONDS_BETWEEN_CHECKS = 1
SECONDS_TO_FINISH_CLEANLY = 15


def main() -> None:
    """Start every program, watch them, and stop them all at the end."""
    is_demo = read_demo_option()
    bun = shutil.which("bun")
    missing_part = describe_missing_part(bun, FRONTEND_FOLDER)
    if missing_part is not None:
        sys.exit(missing_part)

    commands = dict(PERMANENT_PROGRAMS)
    # "start" builds the screens from their source files, then serves them.
    commands["Screens"] = [bun, "run", f"--cwd={FRONTEND_FOLDER}", "start"]
    if is_demo:
        commands["Step 2, replay"] = [*PIPELINE, "replay"]
    else:
        commands["Step 2, collect"] = [*PIPELINE, "collect"]

    environment = build_environment(is_demo)
    programs = {
        name: subprocess.Popen(command, env=environment) for name, command in commands.items()
    }
    print(f"\nIn a few seconds, open {SCREENS_ADDRESS} in your browser.")
    print("Press Ctrl+C here to stop.\n")

    try:
        watch(programs)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        stop_all(programs)


def read_demo_option() -> bool:
    """Return True if the user typed `--demo`."""
    parser = argparse.ArgumentParser(description="Start the whole veille application.")
    parser.add_argument("--demo", action="store_true", help="replay the recording, offline")
    return parser.parse_args().demo


def describe_missing_part(bun: str | None, frontend_folder: Path) -> str | None:
    """Say what must be installed before the screens can start, or None if all is ready.

    `bun` is the full path of the program Bun, or None when it is not installed. We
    check before starting anything: the other programs would run for nothing.
    """
    if bun is None:
        return (
            "Bun is not installed, and the screens need it.\n"
            "Install it from https://bun.sh, open a new terminal, then type:\n"
            f"    {INSTALL_COMMAND}"
        )
    if not (frontend_folder / "node_modules").is_dir():
        return (
            "The libraries of the screens are not installed. In the project folder, type:\n"
            f"    {INSTALL_COMMAND}"
        )
    return None


def build_environment(is_demo: bool) -> dict[str, str]:
    """Return the environment variables given to every program."""
    environment = dict(os.environ)
    # Lets Python find the `backend` folder from any program.
    environment["PYTHONPATH"] = str(PROJECT_FOLDER)
    # French accents would otherwise be damaged in some Windows terminals.
    environment["PYTHONUTF8"] = "1"
    if is_demo:
        # Use the tone model already on this computer, without asking the internet.
        environment["HF_HUB_OFFLINE"] = "1"
    return environment


def watch(programs: dict[str, subprocess.Popen]) -> None:
    """Wait until Ctrl+C, and say it clearly when a program stops on its own."""
    running = dict(programs)
    while running:
        for name, program in list(running.items()):
            exit_code = program.poll()
            if exit_code is None:
                continue
            del running[name]
            # The replay is expected to end: it has sent everything.
            verdict = "finished" if exit_code == 0 else f"FAILED (code {exit_code}), see above"
            print(f"\n>>> {name}: {verdict}\n")
        time.sleep(SECONDS_BETWEEN_CHECKS)


def stop_all(programs: dict[str, subprocess.Popen]) -> None:
    """Let the programs finish their work, then force the ones that are too slow.

    Ctrl+C reaches every program of the terminal, not only this one, so they are
    already stopping when we arrive here.
    """
    deadline = time.monotonic() + SECONDS_TO_FINISH_CLEANLY
    for program in programs.values():
        seconds_left = max(0.1, deadline - time.monotonic())
        try:
            program.wait(timeout=seconds_left)
        except subprocess.TimeoutExpired:
            program.terminate()


if __name__ == "__main__":
    main()
