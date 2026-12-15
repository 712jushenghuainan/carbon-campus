#!/usr/bin/env sh
set -eu

if [ ! -f .env ]; then
  echo "Copy .env.example to .env and set unique passwords first." >&2
  exit 1
fi

docker compose --env-file .env -f compose.yaml up --build -d
