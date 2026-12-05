import argparse
import json
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def add(item):
    path, name, unsafe = item
    if unsafe:
        from experiments.queue_unlocked import join
    else:
        from app.queue import join
    return join(path, name)


def remove(item):
    path, unsafe = item
    if unsafe:
        from experiments.queue_unlocked import take
    else:
        from app.queue import take
    try:
        return take(path)
    except LookupError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unsafe", action="store_true")
    args = parser.parse_args()
    names = [f"student-{i:03d}" for i in range(200)]
    with tempfile.TemporaryDirectory() as directory:
        path = str(Path(directory) / "queue.txt")
        with ProcessPoolExecutor(max_workers=3) as pool:
            tickets = list(pool.map(add, [(path, name, args.unsafe) for name in names]))
            stored = Path(path).read_text(encoding="utf-8").splitlines()
            taken = list(pool.map(remove, [(path, args.unsafe)] * 200))
        values = [name for name in taken if name is not None]
        remaining = Path(path).read_text(encoding="utf-8").splitlines()
        report = {
            "mode": "unlocked" if args.unsafe else "locked",
            "execution": "3 local Python processes, not Docker",
            "sent": 200,
            "successful": len(tickets),
            "unique_tickets": len(set(tickets)),
            "stored_names": len(stored),
            "missing_after_join": len(list((Counter(names) - Counter(stored)).elements())),
            "taken": len(values),
            "unique_taken": len(set(values)),
            "remaining": len(remaining),
            "next_empty": remove((path, args.unsafe)) is None,
        }
        report["passed"] = (
            set(tickets) == set(range(1, 201))
            and Counter(stored) == Counter(names)
            and Counter(values) == Counter(names)
            and not remaining
            and report["next_empty"]
        )
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
