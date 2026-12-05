#!/usr/bin/env bash
set -euo pipefail
if [ "${GITHUB_ACTIONS:-}" != "true" ]; then
  echo "This script is for a disposable GitHub Actions runner."
  exit 1
fi
root="$(pwd)"
mkdir -p output/evidence
exec > >(tee output/evidence/docker-run.txt) 2>&1
printf 'User: %s Host: %s\n' "$(whoami)" "$(hostname)"
uname -a
docker version
docker compose version

docker pull gosonic/sonic:latest
docker image ls
docker image history gosonic/sonic:latest
docker image inspect gosonic/sonic:latest
port="$(docker image inspect gosonic/sonic:latest --format '{{json .Config.ExposedPorts}}' | python -c 'import json,sys; print(next(iter(json.load(sys.stdin))).split("/")[0])')"
docker run -d --name cc-hello -p "8080:$port" gosonic/sonic:latest
docker run -d --name cc-hello-second -p "8081:$port" gosonic/sonic:latest
for host_port in 8080 8081; do
  curl --retry 10 --retry-delay 1 --retry-connrefused --retry-all-errors -fsS "http://localhost:$host_port/" -o "output/evidence/sonic-$host_port.html"
done
docker logs cc-hello
docker ps
docker stop cc-hello cc-hello-second
docker rm cc-hello cc-hello-second
docker ps -a

bash part1/run_local.sh
image="ghcr.io/${OWNER,,}/cc-hello:slim"
docker tag slim "$image"
docker push "$image"
docker image rm "$image" slim
docker pull "$image"
docker run --rm "$image"

cd part2
python -m pip install -r requirements-dev.txt
pytest
printf 'APP_PORT=8000\n' > .env
docker compose -f compose.single.yaml up -d --build
curl --retry 10 --retry-delay 1 --retry-connrefused --retry-all-errors -fsS http://localhost:8000/health
curl -fsS -H 'Content-Type: application/json' -d '{"name":"Ali"}' http://localhost:8000/join
curl -fsS -H 'Content-Type: application/json' -d '{"name":"Sara"}' http://localhost:8000/join
curl -fsS -X POST http://localhost:8000/next
docker compose -f compose.single.yaml exec -T app cat /data/queue.txt
docker volume inspect hw2-evidence_queue-data
docker ps -a
docker stats --no-stream
docker compose -f compose.single.yaml rm -sf app
docker compose -f compose.single.yaml up -d app
docker compose -f compose.single.yaml exec -T app cat /data/queue.txt
curl --retry 10 --retry-delay 1 --retry-connrefused --retry-all-errors -fsS http://localhost:8000/health
curl -fsS -X POST http://localhost:8000/next
docker compose -f compose.single.yaml down

docker compose -f compose.yaml -f compose.race.yaml up -d --build --scale app=3
docker compose ps
python tools/concurrent_join.py --url http://localhost:8000 --drain > "$root/output/evidence/race-before.json" || true
cat "$root/output/evidence/race-before.json"
docker compose logs proxy
docker compose -f compose.yaml -f compose.race.yaml down
docker compose up -d --build --scale app=3
docker compose exec -T --index 1 app python -c "from pathlib import Path; Path('/data/queue.txt').write_text('')"
docker compose exec -T proxy nginx -s reload
docker compose ps
python tools/concurrent_join.py --url http://localhost:8000 --drain | tee "$root/output/evidence/race-after.json"
python tools/concurrent_next.py --url http://localhost:8000 | tee "$root/output/evidence/next-after.json"
docker compose logs proxy | tee "$root/output/evidence/proxy.log"
docker compose down
