import argparse
import html
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    source = Path("part2/site")
    destination = Path(args.output)
    shutil.copytree(source, destination, dirs_exist_ok=True)
    page = destination / "index.html"
    text = page.read_text(encoding="utf-8")
    if text.count("__VERSION__") != 1:
        raise ValueError("version placeholder must occur once")
    page.write_text(text.replace("__VERSION__", html.escape(args.version)), encoding="utf-8")


if __name__ == "__main__":
    main()
