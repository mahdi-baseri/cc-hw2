import time
from pathlib import Path

from app.queue import clean_name, read_names, write_names


def join(path: str | Path, name: str) -> int:
    name = clean_name(name)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    names = read_names(path)
    time.sleep(0.01)
    names.append(name)
    write_names(path, names)
    return len(names)


def take(path: str | Path) -> str:
    path = Path(path)
    names = read_names(path)
    if not names:
        raise LookupError("empty")
    time.sleep(0.01)
    name = names.pop(0)
    write_names(path, names)
    return name
