#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
printf 'User: %s Host: %s\n' "$(whoami)" "$(hostname)"
uname -a
docker version
docker compose version
docker build --progress=plain -f Dockerfile.before -t full-before .
docker run --rm full-before
docker build --progress=plain -t full .
cp app.py app.py.cache-backup
trap 'mv -f app.py.cache-backup app.py' EXIT
printf '\n# cache check\n' >> app.py
docker build --progress=plain -t full .
mv app.py.cache-backup app.py
trap - EXIT
docker build --progress=plain -f Dockerfile.slim -t slim .
docker run --rm slim
docker image ls
cd secrets
docker build -f Dockerfile.leaky -t secret-leaky .
docker run --rm secret-leaky
docker save -o leaky.tar secret-leaky
python ../../tools/inspect_layers.py leaky.tar --secret-file secret.txt --expect present
docker build --no-cache -f Dockerfile.secret --secret id=demo,src=secret.txt -t secret-safe .
docker run --rm secret-safe
docker save -o safe.tar secret-safe
python ../../tools/inspect_layers.py safe.tar --secret-file secret.txt --expect absent
docker image inspect secret-safe
docker image history --no-trunc secret-safe
