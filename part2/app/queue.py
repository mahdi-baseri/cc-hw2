import fcntl
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path


def clean_name(name: str) -> str:
    if not isinstance(name, str) or "\n" in name or "\r" in name:
        raise ValueError("invalid name")
    name = name.strip()
    if not name or len(name) > 40:
        raise ValueError("invalid name")
    return name


@contextmanager
def locked(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def read_names(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []


def write_names(path: Path, names: list[str]) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as output:
            temporary = Path(output.name)
            output.writelines(name + "\n" for name in names)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def join(path: str | Path, name: str) -> int:
    name = clean_name(name)
    path = Path(path)
    with locked(path):
        names = read_names(path)
        names.append(name)
        write_names(path, names)
        return len(names)


def take(path: str | Path) -> str:
    path = Path(path)
    with locked(path):
        names = read_names(path)
        if not names:
            raise LookupError("empty")
        name = names.pop(0)
        write_names(path, names)
        return name
