
#!/usr/bin/env python3

import subprocess
import sys

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
BIN_DIR = BASE_DIR / "bin"

COMMANDS = {
    "deploy": BIN_DIR / "deploy.sh",
    "start": BIN_DIR / "manage.sh",
    "stop": BIN_DIR / "manage.sh",
    "restart": BIN_DIR / "manage.sh",
    "status": BIN_DIR / "manage.sh",
    "reload": BIN_DIR / "manage.sh",
}


def main():
    """Manage deployment and production server services."""

    if len(sys.argv) < 2:
        print(
            "Usage: python server.py "
            "{deploy|start|stop|restart|status|reload} "
            "[service|all]"
        )
        return 1

    action = sys.argv[1]
    script = COMMANDS.get(action)

    if script is None:
        print(f"ERROR: Unknown command: {action}", file=sys.stderr)
        return 1

    if not script.is_file():
        print(f"ERROR: Script not found: {script}", file=sys.stderr)
        return 1

    arguments = [action]

    if action != "deploy":
        arguments.extend(sys.argv[2:])
    else:
        arguments = sys.argv[2:]

    try:
        result = subprocess.run(
            ["bash", str(script), *arguments],
            cwd=BASE_DIR,
            check=False,
        )

        return result.returncode

    except FileNotFoundError:
        print("ERROR: Bash is unavailable.", file=sys.stderr)
        return 1

    except OSError as exc:
        print(f"ERROR: Server operation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
