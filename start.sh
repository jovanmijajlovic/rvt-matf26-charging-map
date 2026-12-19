#!/usr/bin/env bash

set -e
cd "$(dirname "$0")"

echo -e "\n================================"
echo " Starting up Charging Map Project"
echo -e "================================\n"

echo -e "==> Starting up MiniStack and StackDeck\n"

docker compose up -d --wait

if [ ! -d node_modules ]; then
  echo -e "\n==> NPM Install"
  ./bin/npm install
fi

echo -e "\n==> Deploying Lambda functions"
./bin/npm run deploy

echo -e "\n==> Starting initial synchronization of chargers"
./bin/npm run invoke -- syncChargers

echo -e "\n==> Acquiring API URL\n"
api=$(./bin/npm run --silent url | tr -d '\r' | awk '$1=="GET" {print $2; exit}')
echo "API: $api"

echo -e "\n==> Uploading website"
./bin/npm run upload -- "$api"