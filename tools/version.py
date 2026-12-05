import subprocess
from datetime import datetime, timezone


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def main() -> None:
    sha = git("rev-parse", "HEAD")
    timestamp = int(git("show", "-s", "--format=%ct", "HEAD"))
    date = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y.%m.%d%H%M%S")
    print(f"version=v{date}-{sha}")


if __name__ == "__main__":
    main()
