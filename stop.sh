#!/usr/bin/env bash

set -e
cd "$(dirname "$0")"

echo -e "\n==> Shutting down MiniStack and StackDeck\n"
docker compose down