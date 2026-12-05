import argparse
import gzip
import json
import tarfile
from pathlib import Path


def contains(stream, needle: bytes) -> bool:
    tail = b""
    while chunk := stream.read(1024 * 1024):
        data = tail + chunk
        if needle in data:
            return True
        tail = data[-max(len(needle) - 1, 0):]
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    parser.add_argument("--secret-file", required=True)
    parser.add_argument("--expect", choices=["present", "absent"], required=True)
    args = parser.parse_args()
    secret = Path(args.secret_file).read_bytes().strip()
    if not secret:
        raise SystemExit("empty test secret")
    matches = []
    with tarfile.open(args.archive, "r:*") as archive:
        for member in archive:
            if not member.isfile():
                continue
            stream = archive.extractfile(member)
            if stream is None:
                continue
            with stream:
                if member.name.endswith(("manifest.json", "index.json")):
                    content = stream.read()
                    print(member.name, json.dumps(json.loads(content), indent=2))
                    found = secret in content
                else:
                    prefix = stream.read(2)
                    stream.seek(0)
                    if prefix == b"\x1f\x8b":
                        with gzip.GzipFile(fileobj=stream) as decoded:
                            found = contains(decoded, secret)
                    else:
                        found = contains(stream, secret)
            if found:
                matches.append(member.name)
    print(json.dumps({"archive": args.archive, "matching_members": matches,
                      "secret_found": bool(matches)}, indent=2))
    if matches:
        print("Demo secret recovered:", secret.decode("utf-8"))
    return 0 if bool(matches) == (args.expect == "present") else 1


if __name__ == "__main__":
    raise SystemExit(main())
