import argparse
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--count", type=int, default=200)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("count must be positive")

    def post(route, payload=None):
        data = b"" if payload is None else json.dumps(payload).encode()
        request = Request(args.url.rstrip("/") + route, data=data, method="POST",
                          headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=60) as response:
                return response.status, response.read().decode("utf-8")
        except HTTPError as error:
            return error.code, error.read().decode("utf-8")
        except OSError as error:
            return 0, str(error)

    if post("/next") != (404, "empty"):
        raise SystemExit("Start with an empty, disposable test queue")
    names = [f"student-{i:03d}" for i in range(args.count)]
    for index, name in enumerate(names, 1):
        if post("/join", {"name": name}) != (200, str(index)):
            raise SystemExit("Failed to fill queue; do not retry automatically")
    with ThreadPoolExecutor(max_workers=min(200, args.count)) as pool:
        results = list(pool.map(lambda _: post("/next"), names))
    taken = [body for status, body in results if status == 200]
    errors = [(status, body) for status, body in results if status != 200]
    final = post("/next")
    report = {
        "sent": args.count, "successful": len(taken),
        "unique_names": len(set(taken)), "errors": errors,
        "missing_names": list((Counter(names) - Counter(taken)).elements()),
        "extra_names": list((Counter(taken) - Counter(names)).elements()),
        "final_next": final,
        "passed": not errors and Counter(taken) == Counter(names) and final == (404, "empty"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
